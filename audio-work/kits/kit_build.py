"""Ori Fernhollow character kit: voice lines (ElevenLabs eleven_v4, Sheldon), footsteps (CC0 layers + code jingle), signature motif (code).
Run: /workspace/voice-venv/bin/python kit_build.py  -> orie_fernhollow/out/*.ogg"""
import os, sys, re, json, subprocess
import numpy as np, soundfile as sf
T = "/workspace/college-hacker-game/audio-work/tools"; sys.path.insert(0, T)
from synthlib import *
from voice_common import level_clip, measure_lufs
from kenney_src import kload, trim as ktrim
from make_block_theme import brass
K = os.path.dirname(os.path.abspath(__file__)) + "/orie_fernhollow"; OUT = os.path.join(K, "out"); os.makedirs(OUT, exist_ok=True)
FS = "/workspace/college-hacker-game/audio-work/third_party/freesound_cc0"
lines = [l for l in re.split(r"\s*\[long pause\]\s*", open(f"{K}/_packs/kit_01.txt").read().strip()) if l.strip()]
ids = json.load(open(f"{K}/_packs.json"))[0]["ids"]
def stereo(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def edges(x, thr_db=-50, head=0.015, tail=0.12):
    a = np.max(np.abs(x), 1); idx = np.flatnonzero(a > a.max() * 10 ** (thr_db / 20))
    s = max(0, idx[0] - int(head * SR)); e = min(len(x), idx[-1] + int(tail * SR)); return x[s:e]
def fades(x, fi=0.005, fo=0.03):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
manifest = []
# ---------------- voice
for rid, tg in zip(ids, lines):
    x = stereo(sf.read(f"{K}/_work/{rid}.wav")[0])
    x = edges(x)
    if rid == "orie_react_hit_01":   # the take said "Oof!" twice; drop the first one (cut in the pause after it, ~0.5 s)
        x = x[int(0.50 * SR):]
    x = edges(x); x = fades(x)
    x = level_clip(x, -18.0, -1.5)
    write_ogg(f"{OUT}/{rid}.ogg", x, 6)
    plain = re.sub(r"\[[^\]]*\]", "", tg).strip()
    manifest.append(dict(file=rid + ".ogg", kind="voice", tagged=tg.replace("[long pause]", "").strip(), text=plain))
def squash(x, thr_db=-14.0, ratio=4.0):
    """Gentle peak compression relative to the clip peak (per-sample, stereo-linked)."""
    a = np.max(np.abs(x), 1); pk = a.max() + 1e-12
    db = 20 * np.log10(a / pk + 1e-9); over = np.maximum(db - thr_db, 0)
    g = 10 ** (-(over - over / ratio) / 20)
    w = int(0.001 * SR); g = np.convolve(g, np.ones(w) / w, "same")
    return x * g[:, None]
# ---------------- footsteps: CC0 pavement step + satchel/cape cloth + small code-made scroll-buckle jingle
def fs_load(i):
    x, sr = sf.read(f"{K}/_src/fs{i}.mp3"); x = stereo(x)
    if sr != SR:
        from scipy.signal import resample_poly; g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g, axis=0)
    return x
def jingle(seed):
    r = np.random.default_rng(seed); n = int(0.16 * SR); y = np.zeros(n)
    for k in range(3):
        f = r.uniform(3800, 6200); d = int(r.uniform(0, 0.05) * SR); m = n - d; t = tarr(m)
        y[d:] += np.sin(TAU * f * t) * np.exp(-t / r.uniform(0.015, 0.03)) * r.uniform(0.3, 0.6)
    return hp(y, 2500, 2)
grass = fs_load(521587); _c = fs_load(494797); cloth = _c[int(0.02*SR):int(0.24*SR)].copy(); cloth *= np.linspace(1, 0, len(cloth))[:, None]
GRASS_T = [0.11, 2.28, 3.06]          # isolated steps in freesound #521587 (hiking boot on grass)
steps_src = []
for i in range(5):                    # Kenney Impact Sounds concrete footsteps (CC0): crisp sole on paving
    steps_src.append(ktrim(kload("impact", f"footstep_concrete_00{i}")))
for t0 in GRASS_T:                    # freesound CC0 grass/boot step: softer scuff for the cobbles
    steps_src.append(grass[int((t0 - 0.03) * SR): int((t0 + 0.24) * SR)])
pick = [0, 1, 2, 5, 6, 7]
for j, si in enumerate(pick[:6]):
    step = steps_src[si].copy(); step = step / (np.abs(step).max() + 1e-9)
    cl = cloth.copy(); cl = cl / (np.abs(cl).max() + 1e-9) * 0.16
    jg = jingle(10 + j) * 0.05
    n = max(len(step), len(cl) + int(.02 * SR), int(.05 * SR) + len(jg))
    buf = np.zeros((n, 2)); buf[:len(step)] += step
    c0 = int(0.02 * SR); buf[c0:c0 + len(cl)] += cl[: n - c0]
    j0 = int(0.035 * SR); buf[j0:j0 + len(jg)] += stereo(jg)[: n - j0]
    buf = edges(buf, -55, 0.003, 0.03); buf = fades(buf, 0.001, 0.02)
    buf = squash(buf)                      # tame the click transient so the step can reach -18 LUFS under the -1.5 dBTP ceiling
    buf = level_clip(buf, -18.0, -1.5)
    nm = f"orie_footstep_{j+1:02d}.ogg"; write_ogg(f"{OUT}/{nm}", buf, 6)
    manifest.append(dict(file=nm, kind="footstep", src=(f"Kenney Impact Sounds footstep_concrete_00{si} (CC0)" if si < 5 else f"freesound #521587 hiking boot footstep on grass (CC0), step at {GRASS_T[si-5]} s") + "; freesound #494797 jacket/cloth rustle (CC0); code-made buckle jingle"))
# ---------------- signature motif: original 3 s 'town crier' fanfare (toy brass + glockenspiel bells + light snare roll)
def motif():
    L = 3.3; buf = np.zeros((int(L * SR), 2))
    def put(t0, sig, g=1.0, p=0.0):
        s = stereo(pan(sig, p) if sig.ndim == 1 else sig); i = int(t0 * SR); k = min(len(s), len(buf) - i); buf[i:i + k] += s[:k] * g
    beat = 60 / 138
    # call: pickup + rising fifth, playful leap up a fourth, answer falling, final chord-ish sparkle
    seq = [(0.0, 67, 0.5), (0.5, 72, 0.5), (1.0, 74, 0.5), (1.5, 79, 1.0), (2.5, 76, 0.5), (3.0, 74, 0.5), (3.5, 72, 1.5)]
    for b, m, d in seq:
        put(b * beat, brass(m, d * beat * 0.9, 0.75), 0.55, -0.15)
        put(b * beat, bell(float(mtof(m + 12)), dur=min(1.2, d * beat + 0.6), tc=0.35, bright=0.6), 0.22, 0.25)
    # snare-roll flourish before the last note (toy drum, not a drone)
    for k in range(6):
        put((3.0 + k * 0.08) * beat, snare(0.08, gain=0.25 * (0.5 + k / 10), seed=k), 1.0, 0.0)
    put(3.5 * beat, bell(float(mtof(84)), dur=1.6, tc=0.6, bright=0.5), 0.25, 0.3)
    put(3.5 * beat, brass(60, 1.4 * beat, 0.6), 0.3, 0.0)
    wet = reverb(buf, decay=0.9, seed=5); buf = buf + 0.18 * wet[:len(buf)]
    return buf
mo = motif(); mo = edges(mo, -60, 0.005, 0.05); mo = fades(mo, 0.003, 0.25)
mo = level_clip(mo, -18.0, -1.5)
write_ogg(f"{OUT}/orie_motif_town_crier.ogg", mo, 6)
manifest.append(dict(file="orie_motif_town_crier.ogg", kind="motif", src="original, made from code (synth brass, bells, toy snare), not borrowed from any tune"))
json.dump(manifest, open(f"{K}/_manifest.json", "w"), indent=1)
print(len(manifest), "files")
