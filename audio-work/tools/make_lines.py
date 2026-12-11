"""Real-speech voice lines from ONE editable script:  voice/lines.csv  (+ voice/cast.json for who sounds like what).
  /workspace/voice-venv/bin/python make_lines.py                 # render every new/changed line (cached by content hash)
  /workspace/voice-venv/bin/python make_lines.py --only jules,mara   # just these speakers
  /workspace/voice-venv/bin/python make_lines.py --ids vo_tk_knight_03,npc_maya_bump_1
  /workspace/voice-venv/bin/python make_lines.py --force         # re-render everything
  /workspace/voice-venv/bin/python make_lines.py --shard 0/2     # for running 2 processes at once
Output:  voice/lines/<speaker>/<id>.ogg  (44.1 kHz stereo, about -18 LUFS, light room, 6 ms fade in / 30 ms fade out)
         voice/overheard/<group>.ogg     (rows that share a 'group' are also joined into a two-person scene)
         voice/lines_manifest.json       (id, text, what a speech recogniser heard, match score, voice, speed)
How it sounds: Kokoro-82M (Apache-2.0, offline, kokoro-onnx) speaks the REAL text. Speed varies per line by mood and a small random
amount (stable per id); no pitch shifting, no splicing. A subtle room is added (outdoor / room / hall by cast entry) with a light
high-pass and presence lift. faster-whisper base.en (QA only) must transcribe each line back to the intended text; otherwise the line
is retried at other speeds and the best take kept. Lines that still do not match are flagged in the manifest (status 'CHECK')."""
import csv, hashlib, json, os, re, sys, difflib
import numpy as np
from scipy.signal import resample_poly
from voice_common import A, MODEL_DIR, level_clip
from synthlib import SR, hp, lp, bp, reverb, write_ogg

LINES = os.path.join(A, "voice", "lines.csv")
CASTF = os.path.join(A, "voice", "cast.json")
MANI = os.path.join(A, "voice", "lines_manifest.json")
REV = "lines-r1"      # bump to force a re-render of everything when the processing changes

DEFAULT_CAST = {
 # main cast (voices as chosen for the spoken samples; Gus kept slow and low as New Bot 1 suggested)
 "jules":  dict(voice="am_liam",   lang="en-us", speed=1.00, room="room"),
 "mara":   dict(voice="af_nova",   lang="en-us", speed=1.02, room="room"),
 "izack":  dict(voice="am_michael",lang="en-us", speed=0.96, room="room"),
 "gus":    dict(voice="am_onyx",   lang="en-us", speed=0.88, room="outdoor"),
 "theo":   dict(voice="bm_fable",  lang="en-gb", speed=0.97, room="outdoor"),
 "dean":   dict(voice="bm_daniel", lang="en-gb", speed=0.95, room="hall"),
 "tanner": dict(voice="am_adam",   lang="en-us", speed=1.03, room="outdoor"),
 "pip":    dict(voice="af_sky",    lang="en-us", speed=1.04, room="outdoor"),
 "herald": dict(voice="bm_george", lang="en-gb", speed=0.93, room="hall"),     # HERALD and COURT
 # townsfolk (placeholder cast)
 "maya": dict(voice="af_bella",    lang="en-us", speed=1.07, room="outdoor"),
 "priya":dict(voice="af_heart",    lang="en-us", speed=1.00, room="outdoor"),
 "june": dict(voice="af_river",    lang="en-us", speed=0.95, room="outdoor"),
 "ruby": dict(voice="af_aoede",    lang="en-us", speed=1.00, room="outdoor"),
 "kai":  dict(voice="am_puck",     lang="en-us", speed=0.95, room="outdoor"),
 "omar": dict(voice="am_eric",     lang="en-us", speed=1.02, room="outdoor"),
 "felix":dict(voice="am_fenrir",   lang="en-us", speed=1.05, room="outdoor"),
 "leo":  dict(voice="am_echo",     lang="en-us", speed=1.08, room="outdoor"),
 "ottilie": dict(voice="bf_isabella", lang="en-gb", speed=0.90, room="outdoor"),
 "hale": dict(voice="bm_lewis",    lang="en-gb", speed=0.90, room="outdoor"),
 "barista": dict(voice="af_sarah", lang="en-us", speed=1.06, room="room"),
 "rider":dict(voice="af_nicole",   lang="en-us", speed=0.97, room="outdoor"),
}
ROOMS = {  # decay s, predelay s, damp Hz, wet level (relative to dry), low cut Hz
 "room":    (0.35, 0.010, 4500, 0.10, 85),
 "outdoor": (0.55, 0.022, 3200, 0.08, 95),
 "hall":    (1.30, 0.018, 3800, 0.17, 80),
}
MOOD_SPEED = {"happy": 1.05, "surprised": 1.07, "annoyed": 1.00, "hmm": 0.92, "laugh": 1.03, "speak": 1.00}

_k = _asr = None
def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    return _k
def asr():
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel("base.en", device="cpu", compute_type="int8")
    return _asr

NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
       "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen", "20": "twenty"}
def norm(t):
    t = t.lower().replace("’", "'").replace("-", " ")
    t = re.sub(r"\b(\d+)\b", lambda m: NUM.get(m.group(1), m.group(1)), t)
    t = t.replace("n p c", "npc").replace("ten fifteen", "ten fifteen")
    t = re.sub(r"[^a-z' ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()
def wer(ref, hyp):
    r, h = norm(ref).split(), norm(hyp).split()
    if not r: return 0.0
    sm = difflib.SequenceMatcher(None, r, h)
    match = sum(b.size for b in sm.get_matching_blocks())
    return 1.0 - match / len(r)
def score(ref, hyp):
    a, b = norm(ref).replace(" ", ""), norm(hyp).replace(" ", "")
    return difflib.SequenceMatcher(None, a, b).ratio()

def say(text, cast, speed):
    s, sr = kokoro().create(text, voice=cast["voice"], speed=float(speed), lang=cast["lang"])
    s = np.asarray(s, dtype=np.float64)
    g = np.gcd(sr, SR); return resample_poly(s, SR // g, sr // g)

def heard(x):
    y = resample_poly(x, 160, 441).astype(np.float32)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.8
    segs, _ = asr().transcribe(y, language="en", beam_size=5, condition_on_previous_text=False)
    return " ".join(s.text.strip() for s in segs)

def tidy(x, floor=0.015):
    a = np.abs(x); idx = np.flatnonzero(a > floor * a.max())
    y = x[max(0, idx[0] - int(0.010 * SR)): idx[-1] + int(0.040 * SR)].copy()
    fi, fo = min(int(0.006 * SR), len(y) // 4), min(int(0.030 * SR), len(y) // 3)
    y[:fi] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi)); y[-fo:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo))
    return y

def acoustics(y, room, seed):
    dec, pre, damp, wet, lc = ROOMS[room]
    d = hp(y, lc, 2)
    d = d + 0.25 * bp(d, 2200, 4200, 1)           # light presence so it carries outdoors
    pad = np.concatenate([d, np.zeros(int(dec * 1.6 * SR))])
    w = reverb(pad, decay=dec, predelay=pre, damp=damp, seed=seed)
    w = hp(w, 160, 2)
    out = np.stack([pad, pad], 1) + w * wet * 3.0
    return out

def finish_clip(y, room, seed):
    x = acoustics(y, room, seed)
    # trim reverb tail where it is below -50 dB of peak, then fade it
    a = np.max(np.abs(x), axis=1); idx = np.flatnonzero(a > a.max() * 10 ** (-50 / 20))
    x = x[: idx[-1] + int(0.02 * SR)]
    fo = min(int(0.060 * SR), len(x) // 3); x[-fo:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo)))[:, None]
    x = np.concatenate([np.zeros((int(0.010 * SR), 2)), x])
    return level_clip(x, -18.0, ceiling_db=-1.5)

def seed_of(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

def render_row(r, cast):
    sd = seed_of(r["id"]); rng = np.random.default_rng(sd)
    base = cast["speed"] * MOOD_SPEED.get(r["mood"], 1.0) * (1 + rng.uniform(-0.04, 0.04))
    # very short lines read better a touch slower
    if len(r["text"].split()) <= 3: base *= 0.96
    best = None
    for k, mult in enumerate([1.0, 0.94, 1.06, 0.88]):
        x = say(r["text"], cast, base * mult)
        h = heard(x)
        sc, w = score(r["text"], h), wer(r["text"], h)
        if best is None or sc > best[0]:
            best = (sc, w, h, base * mult, x)
        if w <= 0.20 or sc >= 0.93: break
    sc, w, h, sp, x = best
    return tidy(x), dict(heard=h, score=round(sc, 3), wer=round(w, 3), speed=round(sp, 3), status="ok" if (w <= 0.34 or sc >= 0.90) else "CHECK")

def main():
    args = sys.argv[1:]
    def opt(n): return args[args.index(n) + 1] if n in args else None
    force = "--force" in args
    only = set(opt("--only").split(",")) if opt("--only") else None
    ids = set(opt("--ids").split(",")) if opt("--ids") else None
    shard = tuple(map(int, opt("--shard").split("/"))) if opt("--shard") else (0, 1)
    if not os.path.exists(CASTF):
        json.dump(DEFAULT_CAST, open(CASTF, "w"), indent=1)
    CAST = json.load(open(CASTF))
    rows = list(csv.DictReader(open(LINES, encoding="utf-8")))
    mani = json.load(open(MANI)) if os.path.exists(MANI) else {}
    todo = []
    for n, r in enumerate(rows):
        if n % shard[1] != shard[0]: continue
        if only and r["speaker"] not in only: continue
        if ids and r["id"] not in ids: continue
        if r["speaker"] not in CAST: print("!! no cast entry for speaker", r["speaker"], "(row", r["id"] + ")"); continue
        h = hashlib.md5(json.dumps([REV, r["text"], r["mood"], CAST[r["speaker"]]], sort_keys=True).encode()).hexdigest()
        path = os.path.join(A, "voice", "lines", r["speaker"], r["id"] + ".ogg")
        if not force and os.path.exists(path) and mani.get(r["id"], {}).get("hash") == h: continue
        todo.append((r, h, path))
    print(f"{len(todo)} of {len(rows)} lines to render")
    for r, h, path in todo:
        cast = CAST[r["speaker"]]
        y, info = render_row(r, cast)
        x = finish_clip(y, cast["room"], seed_of(r["id"]) % 1000)
        write_ogg(path, x)
        # re-read the manifest so parallel shards do not overwrite each other
        m2 = json.load(open(MANI)) if os.path.exists(MANI) else {}
        m2[r["id"]] = dict(hash=h, speaker=r["speaker"], voice=cast["voice"], text=r["text"], file=os.path.relpath(path, A),
                           dur=round(len(x) / SR, 2), status_src=r["status"], **info)
        tmpf = MANI + f".{os.getpid()}.tmp"; json.dump(m2, open(tmpf, "w"), indent=0); os.replace(tmpf, MANI)
        flag = "" if info["status"] == "ok" else "  <-- CHECK"
        print(f"  {r['id']:34s} {cast['voice']:11s} sp {info['speed']:.2f} {len(x)/SR:5.2f}s score {info['score']:.2f} | {info['heard'][:60]}{flag}", flush=True)
    # overheard scenes
    import soundfile as sf
    groups = {}
    for r in rows:
        if r.get("group"): groups.setdefault(r["group"], []).append(r)
    for g, rs in groups.items():
        files = [os.path.join(A, "voice", "lines", r["speaker"], r["id"] + ".ogg") for r in rs]
        if not all(os.path.exists(f) for f in files): continue
        out = os.path.join(A, "voice", "overheard", g + ".ogg")
        stamp = max(os.path.getmtime(f) for f in files)
        if not force and os.path.exists(out) and os.path.getmtime(out) >= stamp: continue
        parts = []
        for i, f in enumerate(files):
            x, _ = sf.read(f)
            if i: parts.append(np.zeros((int((0.30 + 0.12 * (i % 2)) * SR), 2)))
            parts.append(x)
        write_ogg(out, level_clip(np.concatenate(parts), -18.0, -1.5))
        print("  scene", g, f"{sum(len(p) for p in parts)/SR:.1f}s")

if __name__ == "__main__":
    main()
