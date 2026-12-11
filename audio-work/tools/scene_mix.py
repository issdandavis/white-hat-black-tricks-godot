"""Assemble scenes -> scenes/<id>/ (full mix mp3 -16 LUFS + ogg -18 LUFS, dry stem, lines/, timing.json, lipflap.json, script .md).
Run: /workspace/voice-venv/bin/python tools/scene_mix.py [scene_id ...]
Dialogue: raw per-line wavs from voice/scenes/_work/<scene>_<NN>.wav, gained per pack to -20 LUFS (keeps whispers/shouts relative), placed on a timeline with
per-row gaps (negative = interruption/overlap), SFX/ambience from audio-work, small stage pan per speaker, light synthetic room send."""
import os, sys, re, json, subprocess, hashlib
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(__file__))
from synthlib import SR, master, write_ogg, reverb, fft_noise, limiter, lp, hp
from voice_common import level_clip, measure_lufs
from scene_specs import SCENES
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(A, "voice", "scenes"); WORK = os.path.join(D, "_work"); OUT = os.path.join(A, "scenes")
PACKS = {p["pack"]: p for p in json.load(open(os.path.join(D, "_packs.json")))}
ID2PACK = {i: p["pack"] for p in PACKS.values() for i in p["ids"]}
NAME = dict(jules="Jules", mara="Mara", theo="Theo", gus="Gus", tanner="Tanner", pip="Pip", maya="Student (Maya voice)", felix="Student (Felix voice)", kai="Student (Kai voice)",
            benji="Benji", rafa="Rafa", trey="Smug customer", izack="Prof. Thorne", omar="Student (Omar voice)", dean="The Dean", herald="Herald / COURT", ottilie="Ottilie")
PAN = dict(jules=0.0, mara=-0.30, theo=0.30, gus=0.10, tanner=0.30, pip=-0.30, maya=-0.55, felix=0.55, kai=0.65, benji=0.30, rafa=0.45, trey=-0.35, izack=0.10,
           omar=-0.5, dean=0.05, herald=-0.35, ottilie=0.6)
RT = dict(moving_day_couch=0.7, bag_on_the_railing=0.45, cafe_counter=0.6, izack_office_hours=0.9, the_hearing=1.5, tabletop_night=0.8)
SPEECH_LUFS = -20.0

def stereo(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def rd(path):
    x, sr = sf.read(os.path.join(A, path)); assert sr == SR, path
    return stereo(x).astype(np.float64)
def pan_st(mono, p):
    a = (p + 1) * np.pi / 4; return np.stack([mono * np.cos(a) * np.sqrt(2), mono * np.sin(a) * np.sqrt(2)], 1)
def fade_io(x, fi=0.006, fo=0.04):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR); k = (slice(None), None) if x.ndim == 2 else (slice(None),); x[:a] *= np.linspace(0, 1, a)[k]; x[-b:] *= np.linspace(1, 0, b)[k]; return x
def seeded(*s): return int(hashlib.md5("|".join(map(str, s)).encode()).hexdigest()[:8], 16)

def pack_gains():
    g = {}
    for pk, P in PACKS.items():
        xs = [sf.read(os.path.join(WORK, i + ".wav"))[0] for i in P["ids"] if os.path.exists(os.path.join(WORK, i + ".wav"))]
        if not xs: continue
        cat = np.concatenate([np.concatenate([x, np.zeros(int(0.25 * SR))]) for x in xs])
        g[pk] = SPEECH_LUFS - pyln.Meter(SR).integrated_loudness(np.stack([cat, cat], 1))
    return g

def sfx_load(path, gain_db):
    x = rd(path); pk = np.abs(x).max() + 1e-9
    return x / pk * 10 ** ((-6.0 + gain_db) / 20)

def bed_load(spec, n):
    if spec["path"] == "ROOM":
        s = seeded("room", n % 997)
        x = np.stack([fft_noise(n, 70, 1400, s, -1.0), fft_noise(n, 70, 1400, s + 1, -1.0)], 1)
        # slow breathing modulation, very gentle
        t = np.arange(n) / SR; x *= (1 + 0.12 * np.sin(2 * np.pi * 0.07 * t))[:, None]
    else:
        b = rd(spec["path"]); off = int(5.0 * SR) % len(b); b = np.concatenate([b[off:], b[:off]])
        reps = int(np.ceil(n / len(b))) + 1; x = np.concatenate([b] * reps)[:n]
        xf = int(0.5 * SR)       # loop seam: not needed for <=56 s loops that cover the scene; guard anyway
    m = pyln.Meter(SR).integrated_loudness(x[: min(len(x), 30 * SR)])
    x = x * 10 ** ((spec["gain"] - m) / 20)
    x = fade_io(x, spec.get("fi", 1.0), spec.get("fo", 3.0)) if False else x
    a, b2 = int(spec.get("fi", 1.0) * SR), int(spec.get("fo", 3.0) * SR)
    x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b2:] *= np.linspace(1, 0, b2)[:, None]
    return x

def render(sid, light=False):
    S = SCENES[sid]; gains = pack_gains(); cur = 0.35; events = []; sfx = []; n = 0
    lines = []; prev_end = cur; last_spk = None
    for r in S["rows"]:
        t = r["t"]
        if t == "L":
            n += 1; lid = "%s_%02d" % (sid, n); w = os.path.join(WORK, lid + ".wav")
            if not os.path.exists(w): raise SystemExit("missing line " + lid)
            x, _ = sf.read(w); x = x * 10 ** (gains[ID2PACK[lid]] / 20)
            pk = np.abs(x).max()
            if pk > 0.7: x = x * 0.7 / pk        # keep peaks sane before the master
            x = fade_io(np.stack([x, x], 1))[:, 0]
            start = max(0.0, cur + r["gap"]); end = start + len(x) / SR
            lines.append(dict(id=lid, n=n, spk=r["spk"], text=r["text"], src=r["src"], start=start, end=end, x=x))
            cur = end
        elif t == "H": cur += r["sec"]
        elif t == "S":
            at = cur + r["gap"]; x = sfx_load(r["path"], r["gain"]); dur = len(x) / SR
            sfx.append(dict(path=r["path"], t=at, dur=dur, gain=r["gain"], x=x))
            hold = r["hold"] if r["hold"] is not None else (0.0 if dur <= 0.6 else min(0.5 * dur, 1.0))
            cur = max(cur, at + hold) if hold > 0 else max(cur, at) if r["gap"] > 0 else cur
        elif t == "STEPS":
            at = cur + r["gap"]; files = sorted(os.listdir(os.path.join(A, "sfx", "footsteps", r["kind"])))
            for k in range(r["n"]):
                f = files[(k * 3 + seeded(sid, at) % 5) % len(files)]
                x = sfx_load("sfx/footsteps/%s/%s" % (r["kind"], f), r["gain"] + (k % 2) * -1.5)
                sfx.append(dict(path="sfx/footsteps/%s/%s" % (r["kind"], f), t=at + k * r["iv"], dur=len(x) / SR, gain=r["gain"], x=x))
            cur = max(cur, at + r["n"] * r["iv"] * 0.9)
    total = cur + 1.0; N = int(total * SR)
    if light: return dict(S=S, lines=lines, sfx=sfx, total=total, N=N)
    dry = np.zeros((N, 2)); wet_in = np.zeros(N); mix = np.zeros((N, 2))
    for L in lines:
        i = int(L["start"] * SR); e = i + len(L["x"])
        dry[i:e] += np.stack([L["x"], L["x"]], 1)
        mix[i:e] += pan_st(L["x"], PAN.get(L["spk"], 0.0)) * 0.92
        wet_in[i:e] += L["x"]
    rv = reverb(wet_in, decay=RT[sid], predelay=0.012, damp=4500, seed=seeded(sid) % 99)[:N] * S["room"] * 6.0
    mix += rv
    for s in sfx:
        i = int(s["t"] * SR); e = min(i + len(s["x"]), N); mix[i:e] += s["x"][: e - i]
    for b in S["beds"]: mix += bed_load(b, N)
    return dict(S=S, lines=lines, sfx=sfx, dry=dry, mix=mix, total=total)

def mp3_16(mix, path, title):
    tmp = os.path.join(D, "_tmp_mp3.wav")
    def enc(g=0.0):
        sf.write(tmp, (mix * 10 ** (g / 20)).astype(np.float32), SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libmp3lame", "-b:a", "192k", "-metadata", "title=" + title, "-metadata", "artist=MELON DIABLO (audio-work)", path], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, tmp + ".dec.wav"], check=True)
        x, _ = sf.read(tmp + ".dec.wav"); return pyln.Meter(SR).integrated_loudness(x), 20 * np.log10(np.abs(x).max())
    L, pk = enc()
    if abs(L + 16) > 0.08 and pk + (-16 - L) < -1.6: L, pk = enc(-16 - L)
    for f in (tmp, tmp + ".dec.wav"):
        if os.path.exists(f): os.remove(f)
    return L, pk

def lipflap(x, fps=25):
    h = int(SR / fps); n = len(x) // h
    e = np.sqrt(np.mean(x[: n * h].reshape(n, h) ** 2, axis=1)); e = np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1)
    return [round(float(v), 2) for v in e]

def export(sid, R):
    S = R["S"]; od = os.path.join(OUT, sid); ld = os.path.join(od, "lines"); os.makedirs(ld, exist_ok=True)
    mix = R["mix"]; N = len(mix)
    mm = master(mix, -18.0, -1.5, passes=4); a = int(0.25 * SR); mm[:a] *= np.linspace(0, 1, a)[:, None]; b = int(1.2 * SR); mm[-b:] *= np.linspace(1, 0, b)[:, None]
    write_ogg(os.path.join(od, sid + "_full.ogg"), mm)
    mp3 = os.path.join(od, sid + "_full.mp3"); m16 = master(mix, -16.0, -1.5, passes=4); m16[:a] *= np.linspace(0, 1, a)[:, None]; m16[-b:] *= np.linspace(1, 0, b)[:, None]; L, pk = mp3_16(m16, mp3, S["title"])
    dry = master(R["dry"], -18.0, -1.5, passes=4); write_ogg(os.path.join(od, sid + "_dry_dialogue.ogg"), dry)
    tim = []; flap = {}
    gdry = 10 ** ((-18.0 - pyln.Meter(SR).integrated_loudness(R["dry"])) / 20)
    for Ln in R["lines"]:
        fn = "lines/%02d_%s.ogg" % (Ln["n"], Ln["spk"]); x = np.stack([Ln["x"], Ln["x"]], 1)
        xo = level_clip(fade_io(x, 0.006, 0.04), -18.0, -1.5); write_ogg(os.path.join(od, fn), xo)
        plain = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", Ln["text"])).strip()
        tim.append(dict(id=Ln["id"], index=Ln["n"], speaker=Ln["spk"], character=NAME[Ln["spk"]], text=plain, tagged=Ln["text"], start=round(Ln["start"], 3), end=round(Ln["end"], 3),
                        duration=round(Ln["end"] - Ln["start"], 3), file=fn, source=Ln["src"], stem_gain_db=round(20 * np.log10(gdry), 2)))
        flap[Ln["id"]] = dict(fps=25, start=round(Ln["start"], 3), env=lipflap(Ln["x"]))
    J = dict(scene=sid, title=S["title"], duration=round(R["total"], 2), sample_rate=SR,
             files=dict(full_mp3=sid + "_full.mp3", full_ogg=sid + "_full.ogg", dry_stem=sid + "_dry_dialogue.ogg", lipflap=sid + "_lipflap.json", script=sid + "_script.md"),
             note="start/end are seconds on the shared timeline of the full mix and the dry stem. Lines may overlap where a speaker is interrupted (end > next start). draft lines are connective writing for Issac to review.",
             lines=tim, sfx_cues=[dict(t=round(s["t"], 3), file=s["path"]) for s in R["sfx"] if "footsteps" not in s["path"]], draft_notes=S["draft"], sources=S["sources"])
    json.dump(J, open(os.path.join(od, sid + "_timing.json"), "w"), indent=1)
    json.dump(flap, open(os.path.join(od, sid + "_lipflap.json"), "w"))
    write_script(sid, R, od)
    print(f"{sid}: {R['total']:.1f}s  mp3 {L:.2f} LUFS peak {pk:.2f}  ogg {pyln.Meter(SR).integrated_loudness(mm):.2f} LUFS  {len(R['lines'])} lines")
    return dict(dur=R["total"], mp3_lufs=L, mp3_peak=pk)

def write_script(sid, R, od):
    S = R["S"]; ev = []
    for Ln in R["lines"]: ev.append((Ln["start"], "L", Ln))
    for s in R["sfx"]:
        if "footsteps" not in s["path"]: ev.append((s["t"], "S", s))
    ev.sort(key=lambda e: e[0])
    out = [f"# {S['title']} (scene `{sid}`)", "", f"**Length:** about {R['total']/60:.1f} min ({R['total']:.0f} s). **Cast:** " + ", ".join(sorted({NAME[l['spk']] for l in R['lines']})) + ".", "",
           f"**Sources:** {S['sources']}", "", f"> **Draft marker.** {S['draft']}", ">", "> Lines tagged **draft** below are connective writing added for this scene (not in the design docs): **DRAFT for Issac to review**. Lines tagged `doc` come from `docs/writing/` unchanged; `build` lines are already in the Godot build.", "",
           "| t (s) | speaker | line | source |", "|---:|---|---|---|"]
    for t, k, o in ev:
        if k == "L":
            plain = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", o["text"])).strip(); tags = " ".join("*" + m + "*" for m in re.findall(r"\[([^\]]*)\]", o["text"])[:1])
            out.append(f"| {o['start']:.1f} | {NAME[o['spk']]} | {plain} {tags} | {o['src'].upper() if o['src']=='draft' else o['src']} |")
        else:
            out.append(f"| {t:.1f} | *SFX* | `{o['path']}` | |")
    out += ["", "Acting tags (italic) are the ElevenLabs eleven_v4 delivery directions sent with each line. Timings are the actual positions in the mix."]
    open(os.path.join(od, sid + "_script.md"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__":
    ids = sys.argv[1:] or list(SCENES)
    res = {}
    for sid in ids: res[sid] = export(sid, render(sid))
    json.dump(res, open(os.path.join(D, "_mix_report.json"), "w"), indent=1)
