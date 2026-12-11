"""Ingest ElevenLabs paid-plan generations (pack audio) into per-line files  ../voice/elevenlabs/<speaker>/<id>.ogg
Usage: /workspace/voice-venv/bin/python el_split.py <status_file> [...]   (files saved from creative_get_flow_run_status)
 1. each finished generation is matched to a pack by its prompt text (the status file carries the first ~200 characters), the mp3 is downloaded to _raw/
 2. one-line packs: whole clip, trimmed.  multi-line packs: every line ends with the v4 tag [long pause] (~1 s gap), the N-1 longest pauses are the cut points
 3. each line: trim, 6 ms in / 40 ms out, townsfolk get the same light room/outdoor acoustic as the Kokoro lines (cast.json), levelled to -18 LUFS
 4. lines that could not be located reliably are NOT written (the Kokoro render in voice/lines/ stays as the fallback) and are listed in _split_report.json
Records: _packs_gen.json (pack -> generation id, credits), _split_report.json."""
import os, sys, re, json, subprocess, difflib, csv, time
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(__file__))
from voice_common import A, level_clip
from synthlib import SR, write_ogg
import make_lines as ML
D = os.path.join(A, "voice", "elevenlabs"); RAW = os.path.join(D, "_raw"); os.makedirs(RAW, exist_ok=True)
packs = {p["pack"]: p for p in json.load(open(os.path.join(D, "_packs.json")))}
GENF = os.path.join(D, "_packs_gen.json"); gen = json.load(open(GENF)) if os.path.exists(GENF) else {}
REPF = os.path.join(D, "_split_report.json"); rep = json.load(open(REPF)) if os.path.exists(REPF) else {}
cast = json.load(open(os.path.join(A, "voice", "cast.json")))
MAIN = {"jules", "theo", "tanner", "pip", "mara", "dean", "gus", "izack", "herald"}
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def n2w(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + n2w(n % 100))
    if 1900 <= n < 2100 and n % 100: return n2w(n // 100) + " " + (("oh " + ONES[n % 100]) if n % 100 < 10 else n2w(n % 100))
    return n2w(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + n2w(n % 1000))
def toks(t):
    t = t.lower().replace("’", "'").replace("-", " ")
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = re.sub(r"\b(\d+)\b", lambda m: n2w(int(m.group(1))), t)
    t = re.sub(r"[^a-z' ]", " ", t)
    return t.split()

def urls_from(files):
    m, dec = {}, json.JSONDecoder()
    for f in files:
        t = open(f).read(); i = t.find("{")
        while 0 <= i < len(t):
            try: d, j = dec.raw_decode(t, i)
            except ValueError: i = t.find("{", i + 1); continue
            if isinstance(d, dict):
                for g in d.get("generations", []):
                    if g.get("content_url"):
                        m[g["id"]] = dict(url=g["content_url"], prompt=g.get("prompt", ""), credits=(g.get("price") or {}).get("credits"), session=d.get("session_id"), flow=d.get("flow_id"))
            i = t.find("{", j)
    return m

def pack_for(prompt):
    p = prompt.strip()
    for k, v in packs.items():
        txt = open(os.path.join(D, "_packs", k + ".txt"), encoding="utf-8").read().strip()
        if txt.startswith(p[:150]) and len(p) >= min(len(txt), 40): return k
    return None

_m = None
def whisper():
    global _m
    if _m is None:
        from faster_whisper import WhisperModel
        _m = WhisperModel("small.en", device="cpu", compute_type="int8")
    return _m

def load(mp3):
    wav = mp3 + ".44k.wav"
    if not os.path.exists(wav): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", wav], check=True)
    x, _ = sf.read(wav); return x

def quiet_point(x, t0, t1):
    a, b = int(max(t0, 0) * SR), int(min(t1, len(x) / SR) * SR)
    if b - a < int(0.02 * SR): return (a + b) // 2
    w = int(0.010 * SR); seg = x[a:b]
    e = np.sqrt(np.convolve(seg ** 2, np.ones(w) / w, "valid")); return a + int(np.argmin(e)) + w // 2

def pauses(x, min_len=0.15):
    """quietest point (samples) and length (s) of every silent run of at least min_len seconds"""
    hop = int(0.010 * SR); n10 = len(x) // hop
    rms = np.sqrt(np.mean(x[: n10 * hop].reshape(n10, hop) ** 2, axis=1)) + 1e-9
    thr = max(np.percentile(rms, 12) * 2.5, rms.max() * 10 ** (-42 / 20))
    quiet = rms < thr; out = []; i = 0
    while i < n10:
        if quiet[i]:
            j = i
            while j < n10 and quiet[j]: j += 1
            if (j - i) * 0.01 >= min_len: out.append(((i + int(np.argmin(rms[i:j]))) * hop, (j - i) * 0.01))
            i = j
        else: i += 1
    return out, rms

def weight(line):
    t = re.sub(r"\[[^\]]*\]", "", line)
    return len(re.findall(r"[A-Za-z0-9']", t)) + 5 * len(re.findall(r"[.,!?;:\u2026]|\.\.\.", t))

def fuzzy_cuts(x, pk, min_len=0.22, gap=0.7, sigma=1.6):
    """Fallback when the model rendered some [long pause] tags shorter than 0.5 s: choose the N-1 cuts among all pauses >= min_len by dynamic programming,
    cost = squared distance from the position predicted by cumulative text weight (in sigma units) minus a reward for a longer pause.
    Used for EVERY multi-line pack since v2: picking the N-1 longest pauses mis-cut packs where a line has its own '...' hesitation (off-by-one cuts, found by the small.en referee)."""
    N = len(pk["ids"]); cand, _ = pauses(x, min_len)
    if len(cand) < N - 1: return None
    w = np.array([weight(l) for l in re.split(r"\s*\[long pause\]\s*", open(os.path.join(D, "_packs", pk["pack"] + ".txt"), encoding="utf-8").read().strip()) if l.strip()], float)
    if len(w) != N: return None
    tot = len(x) / SR; speech = tot - (N - 1) * gap
    exp = [(w[: k + 1].sum() / w.sum()) * speech + k * gap + gap / 2 for k in range(N - 1)]
    T = [c / SR for c, _ in cand]; L = [l for _, l in cand]; M = len(cand)
    INF = 1e18; best = [[INF] * M for _ in range(N - 1)]; back = [[-1] * M for _ in range(N - 1)]
    for j in range(M): best[0][j] = ((T[j] - exp[0]) / sigma) ** 2 - 5 * min(L[j], 1.2)
    for k in range(1, N - 1):
        for j in range(M):
            c = ((T[j] - exp[k]) / sigma) ** 2 - 5 * min(L[j], 1.2)
            for i in range(j):
                if best[k - 1][i] + c < best[k][j]: best[k][j] = best[k - 1][i] + c; back[k][j] = i
    j = int(np.argmin(best[N - 2])); out = []
    for k in range(N - 2, -1, -1): out.append(cand[j]); j = back[k][j]
    return out[::-1]

def asr_cuts(x, pk):
    """ASR-guided cuts for packs where the pause-position DP picked a wrong pause: transcribe the whole pack with word timestamps (small.en, float32),
    align the heard words to the expected words of each line, and cut at the quietest 10 ms between the last matched word of one line and the first
    matched word of the next.  Returns {id: (start, end)} or None."""
    from faster_whisper import WhisperModel
    global _m
    if _m is None or getattr(_m, "_ct", "") != "float32":
        _m = WhisperModel("small.en", device="cpu", compute_type="float32"); _m._ct = "float32"
    y = x.astype(np.float32); y = y / (np.abs(y).max() + 1e-9) * 0.8
    segs, _ = _m.transcribe(__import__("scipy.signal", fromlist=["resample_poly"]).resample_poly(y, 160, 441).astype(np.float32), language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    hw = []
    for sg in segs:
        for w in sg.words:
            for t in toks(w.word): hw.append((t, w.start, w.end))
    lines = [l for l in re.split(r"\s*\[long pause\]\s*", open(os.path.join(D, "_packs", pk["pack"] + ".txt"), encoding="utf-8").read().strip()) if l.strip()]
    ids = pk["ids"]
    if len(lines) != len(ids): return None
    et, owner = [], []
    for k, l in enumerate(lines):
        for t in toks(l): et.append(t); owner.append(k)
    sm = difflib.SequenceMatcher(None, et, [h[0] for h in hw], autojunk=False)
    match = {}
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): match[a + i] = b + i
    cuts = []
    for k in range(len(ids) - 1):
        left = [i for i in match if owner[i] == k]; right = [i for i in match if owner[i] == k + 1]
        if not left or not right: return None
        t0 = hw[match[max(left)]][2]; t1 = hw[match[min(right)]][1]
        if t1 <= t0: t1 = t0 + 0.05
        cuts.append(quiet_point(x, t0, t1))
    if any(b <= a for a, b in zip(cuts, cuts[1:])): return None
    pts = [0] + cuts + [len(x)]
    return {rid: (pts[i], pts[i + 1]) for i, rid in enumerate(ids)}

def split_pack(x, pk):
    """Cut a multi-line pack at the deliberate pauses: every line in a pack prompt ends with the v4 tag [long pause], which the model renders as a
    ~1 s gap (the ordinary pauses inside a line are 0.1-0.35 s).  The N-1 longest pauses (>= 0.5 s) are the line boundaries; each cut sits at the
    quietest 10 ms of its pause.  If fewer than N-1 long pauses are found the pack is not split (lines fall back to Kokoro) and is reported.
    Each output line is re-checked afterwards with a speech recogniser (qa_asr.py)."""
    ids = pk["ids"]
    if len(ids) == 1: return {ids[0]: (0, len(x))}, {}
    N = len(ids)
    if pk["pack"] in ASR_PACKS:
        r = asr_cuts(x, pk)
        if r: return r, {}
    sel = fuzzy_cuts(x, pk)
    if sel is None: return {}, {rid: f"fewer than {N-1} pauses found" for rid in ids}
    pts = [0] + [c for c, L in sel] + [len(x)]
    return {rid: (pts[i], pts[i + 1]) for i, rid in enumerate(ids)}, {}

def finish(seg, speaker, rid):
    a = np.abs(seg); idx = np.flatnonzero(a > a.max() * 10 ** (-48 / 20))
    y = seg[max(0, idx[0] - int(0.012 * SR)): idx[-1] + int(0.050 * SR)].copy()
    if speaker in MAIN:
        x = np.stack([y, y], 1)
        fi, fo = int(0.006 * SR), int(0.040 * SR)
        x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        x = np.concatenate([np.zeros((int(0.010 * SR), 2)), x, np.zeros((int(0.02 * SR), 2))])
        return level_clip(x, -18.0, -1.5)
    return ML.finish_clip(ML.tidy(y), cast[speaker]["room"], ML.seed_of(rid) % 1000)

ASR_PACKS = set()
if __name__ == "__main__":
    if "--asr" in sys.argv:
        i = sys.argv.index("--asr"); ASR_PACKS = set(sys.argv[i + 1].split(",")); del sys.argv[i:i + 2]      # --asr pack_022,pack_030 : ASR-guided cuts for those packs (and re-split even if done)
        _r = json.load(open(REPF))
        for _k in ASR_PACKS: _r.get(_k, {})["done"] = False
        json.dump(_r, open(REPF, "w"), indent=1); rep.update(_r)
    urls = urls_from([f for f in sys.argv[1:] if not f.startswith("--")])
    for gid, u in urls.items():
        pk = pack_for(u["prompt"])
        if not pk: print("no pack for generation", gid, u["prompt"][:60]); continue
        if pk in gen and gen[pk]["generation_id"] != gid: print("!! pack", pk, "already has generation", gen[pk]["generation_id"], "- ignoring", gid); continue
        raw = os.path.join(RAW, gid + ".mp3")
        if not os.path.exists(raw) or os.path.getsize(raw) < 2000:
            ok = False
            for _try in range(6):
                r = subprocess.run(["curl", "-s", "-m", "120", "-o", raw, u["url"]])
                if r.returncode == 0 and os.path.getsize(raw) > 1000: ok = True; break
                time.sleep(2 + 2 * _try)
            if not ok: print("  DOWNLOAD FAILED", pk); continue
        gen[pk] = dict(generation_id=gid, credits=u["credits"], session_id=u["session"], flow_id=u["flow"], voice=packs[pk]["voice"], voice_id=packs[pk]["voice_id"], model="eleven_v4", take=1)
        json.dump(gen, open(GENF, "w"), indent=1)
        if pk in rep and rep[pk].get("done"): continue
        x = load(raw)
        cuts, notes = split_pack(x, packs[pk])
        wrote = []
        for rid, (s, e) in cuts.items():
            spk = packs[pk]["speaker"]
            xo = finish(x[s:e], spk, rid)
            os.makedirs(os.path.join(D, spk), exist_ok=True)
            write_ogg(os.path.join(D, spk, rid + ".ogg"), xo); wrote.append((rid, round(len(xo) / SR, 2)))
        rep[pk] = dict(done=True, generation_id=gid, wrote=wrote, unlocated=notes, audio_secs=round(len(x) / SR, 1))
        json.dump(rep, open(REPF, "w"), indent=1)
        print(f"{pk} {packs[pk]['speaker']:8s} {len(wrote)}/{len(packs[pk]['ids'])} lines  {len(x)/SR:5.1f}s", "UNLOCATED: " + "; ".join(f"{k} {v}" for k, v in notes.items()) if notes else "", flush=True)
