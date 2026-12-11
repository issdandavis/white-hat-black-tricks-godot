"""Crowd walla beds (3 seamless loops): campus quad by day, night street, cafe murmur layer.
v4 METHOD (current): overlapping REAL-WORD conversations. Every talker is one Kokoro voice chaining whole, unscrambled
NPC lines from voice/lines/ (placeholder townsfolk lines, already speech-recognition checked) and voice/overheard/ snippets,
each pushed back with a low-pass, level drop and room reverb so only snatches are intelligible (Bully / GTA street walla).
The old grain-scramble beds are kept in ../ambience/archive/ (v3 text below describes that older method).
Old method: "scrambled TTS babble". Speech from Kokoro-82M (Apache-2.0, offline) in ~14 different voices is chopped into
110-240 ms grains (shorter than a word), shuffled at random and overlapped, so it keeps the rhythm, pitch and
warmth of people talking but no word is understandable. Every 'talker' gets its own pan, distance (low-pass),
and talk/pause rhythm. Laughs are the original formant laughs from voicelib.py (original, made by code).
All loops are built in a circular buffer; reverb runs on a 3x tiled copy and the middle is kept, so the
loop point is sample-exact. Needs the voice venv for the first run (speech source is cached in the scratch folder).
Run: /workspace/voice-venv/bin/python make_crowd.py   -> ../ambience/amb_crowd_*.ogg"""
import os, sys
import numpy as np
from scipy.signal import resample_poly
from voice_common import *
from synthlib import tile3, mid, hp, lp, bp, reverb, lufs, fft_noise, pan, write_ogg
from voicelib import Voice, BARKS

OUT = os.path.join(A, "ambience")
CACHE = os.path.join(SCRATCH, "crowd_source.npz")
TEXT = ("So I told him the library closes at midnight, and he said that is more of a suggestion. "
        "Did you see the line at the coffee window this morning? It went all the way past the bike rack. "
        "I have a quiz on Thursday and an essay on Friday and honestly I have no plan at all. "
        "Anyway the pigeon just took half my sandwich and walked off like it paid for it. "
        "We should get the group together on Saturday, maybe the pizza place by the harbor, if the bus shows up. "
        "Wait, is that the new professor? No, that is just a guy carrying a very large plant. "
        "I swear this campus has more stairs than a castle, and fewer elevators than a village. "
        "She said the thing about the exam was a joke, but nobody could tell which part. "
        "Okay okay, you can borrow my charger, just please bring it back this time. "
        "Do you want to sit on the lawn or by the fountain? The fountain is making a weird noise again. ")
VOICES = ["am_adam", "am_echo", "am_eric", "am_liam", "am_michael", "am_onyx", "af_bella", "af_heart", "af_jessica",
          "af_nicole", "af_sarah", "af_sky", "bf_emma", "bm_lewis", "af_nova", "bm_daniel"]


def load_source():
    """-> {speaker: [mono 44.1k clips]} of whole real-word lines (townsfolk only: no main characters in the walla)."""
    import soundfile as sf, csv, glob
    rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(A, "voice", "lines.csv")))}
    pool = {}
    fin = os.path.join(A, "voice", "lines_final.csv")      # final picks (ElevenLabs paid-plan files, Kokoro only as fallback); falls back to the Kokoro folder
    if os.path.exists(fin):
        paths = [os.path.join(A, r["path"]) for r in csv.DictReader(open(fin, encoding="utf-8")) if r["path"] and r["id"].startswith("npc_")]
    else:
        paths = sorted(glob.glob(os.path.join(A, "voice", "lines", "*", "npc_*.ogg")))
    for pth in sorted(paths):
        lid = os.path.splitext(os.path.basename(pth))[0]
        r = rows.get(lid)
        if not r or "frat" in r["speaker"] or "bump" in lid or "greet" in lid:     # bump/greet barks are for the player, not the background
            continue
        x, sr = sf.read(pth); x = x.mean(1) if x.ndim == 2 else x
        pool.setdefault(r["speaker"], []).append(x)
    for pth in sorted(glob.glob(os.path.join(A, "voice", "overheard", "*.ogg"))):       # whole two-person snippets are the best walla
        x, sr = sf.read(pth); x = x.mean(1) if x.ndim == 2 else x
        pool.setdefault("_snips", []).append(x)
    return pool


def load_source_grain():
    if os.path.exists(CACHE):
        z = np.load(CACHE)
        return [z[k] for k in z.files]
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    out = []
    for i, v in enumerate(VOICES):
        lang = "en-gb" if v.startswith("b") else "en-us"
        s, sr = k.create(TEXT, voice=v, speed=[0.95, 1.05, 1.15][i % 3], lang=lang)
        s = resample_poly(np.asarray(s, dtype=np.float64), 147, 80)   # 24k -> 44.1k
        out.append(s)
    np.savez(CACHE, *out)
    return out


def talker(src, L, r, t_on, t_off, grain=(0.11, 0.24), pitch_var=0.05):
    """Scrambled-grain babble stream, circular, length L, with talk bursts (t_on) and pauses (t_off) in seconds."""
    env = np.abs(src)
    ok = np.where(uniform_rms(src) > 0.02)[0]
    out = np.zeros(L)
    t = r.uniform(0, t_off[1])
    while t < L / SR:
        burst = r.uniform(*t_on)
        tt = t
        while tt < t + burst:
            g = r.uniform(*grain)
            n = int(g * SR)
            st = int(ok[r.integers(0, len(ok))])
            st = min(st, len(src) - n * 2)
            seg = src[st: st + int(n * (1 + r.uniform(-pitch_var, pitch_var)))]
            if len(seg) != n:
                seg = np.interp(np.linspace(0, len(seg) - 1, n), np.arange(len(seg)), seg)
            seg = seg * np.hanning(n)
            idx = (int(tt * SR) + np.arange(n)) % L
            np.add.at(out, idx, seg)
            tt += g * 0.5
        t = tt + r.uniform(*t_off)
    return out


def talker_real(clips, L, r, t_on, t_off, gap=(0.25, 0.7)):
    """One talker: chains 1-3 whole lines (burst) then pauses; circular over L samples. Lines are never cut or scrambled."""
    out = np.zeros(L)
    t = r.uniform(0, t_off[1])
    while t < L / SR:
        for _ in range(int(r.integers(1, 4))):
            c = clips[int(r.integers(0, len(clips)))]
            idx = (int(t * SR) + np.arange(len(c))) % L
            np.add.at(out, idx, c)
            t += len(c) / SR + r.uniform(*gap)
            if r.random() < 0.35:
                break
        t += r.uniform(*t_off)
    return out * 0.3          # keep the same headroom the grain beds had, so laughs/air layers sit right


def uniform_rms(x, win=1024):
    from scipy.ndimage import uniform_filter1d
    return np.sqrt(np.maximum(uniform_filter1d(x * x, win), 0))


def add_laugh(buf, L, t0, P, r, v, gain, pan_p, lpf, rev=None):
    y = BARKS["laugh"](P, r, v)
    y = bp(y, 250, lpf, 2) if lpf else y
    s = pan(y * gain, pan_p)
    idx = (int(t0 * SR) + np.arange(len(s))) % L
    np.add.at(buf, idx, s)


def finish(buf, L, rev_decay, rev_send, rev_damp, target, name, hp_fc=110, lp_fc=7000):
    x3 = tile3(buf)
    wet = reverb(x3, decay=rev_decay, predelay=0.02, damp=rev_damp, seed=21)
    x3 = x3 + wet * rev_send
    x3 = hp(x3, hp_fc, 2)
    x3 = lp(x3, lp_fc, 4)
    x = mid(x3)
    cur = lufs(x)
    x = x * 10 ** ((target - cur) / 20)
    write_ogg(os.path.join(OUT, name), x)
    return x


LAUGHER = [Voice(f0=f, rate=6, formant=fm, jitter_st=1.0, quant=0, breath=0.12, vowels=("a",), seed=s)
           for f, fm, s in [(125, 0.95, 31), (200, 1.08, 32), (240, 1.18, 33), (150, 1.0, 34), (100, 0.9, 35)]]


def talkers(srcs, L, r, n, dist_lp, level, on, off, grain=(0.11, 0.24), pan_w=0.9):
    buf = np.zeros((L, 2))
    names = [k for k in srcs] if isinstance(srcs, dict) else None
    for i in range(n):
        if names:
            key = names[i % len(names)] if r.random() < 0.8 else "_snips"
            if key not in srcs: key = names[0]
            y = talker_real(srcs[key], L, r, on, off)
        else:
            s = srcs[int(r.integers(0, len(srcs)))]
            y = talker(s, L, r, on, off, grain)
        d = r.uniform(0, 1)                         # 0 near .. 1 far
        fc = dist_lp[0] + (dist_lp[1] - dist_lp[0]) * d
        y = lp(y, fc, 2) * level * (1.0 - 0.6 * d) * r.uniform(0.7, 1.2)
        # slow level wander so it breathes
        t = np.arange(L) / SR
        y *= 1 + 0.25 * np.sin(2 * np.pi * (1 + int(r.integers(0, 4))) / (L / SR) * t + r.random() * 6)
        buf += pan(y, r.uniform(-pan_w, pan_w))
    return buf


def make_day(srcs):
    r = np.random.default_rng(501)
    LOOP = 56.0; L = int(LOOP * SR)
    buf = talkers(srcs, L, r, 22, (2600, 5200), 0.55, (1.5, 6.0), (0.4, 2.8))
    for t0, v, vi in zip(np.linspace(4, 52, 7) + r.uniform(-2, 2, 7), [0, 1, 0, 0, 1, 0, 0], r.integers(0, 5, 7)):
        add_laugh(buf, L, t0, LAUGHER[int(vi)], r, v, r.uniform(0.04, 0.09), r.uniform(-0.9, 0.9), 3800)
    return finish(buf, L, 0.9, 1.2, 4200, -27.0, "amb_crowd_campus_day.ogg", 120, 6500)


def make_night(srcs):
    r = np.random.default_rng(502)
    LOOP = 64.0; L = int(LOOP * SR)
    buf = np.zeros((L, 2))
    t = np.arange(L) / SR
    # a few passersby: pairs of talkers walking past (fade up, sweep across, fade away) at ~9 s each
    starts = [5, 19, 33.5, 47, 58]
    for k, t0 in enumerate(starts):
        dur = r.uniform(8, 11)
        n = int(dur * SR)
        c = 0.5 * (1 - np.cos(2 * np.pi * np.arange(n) / n)) ** 1.4
        direction = 1 if k % 2 == 0 else -1
        pp = direction * np.linspace(-0.9, 0.9, n)
        for who in range(int(r.integers(1, 3))):
            if isinstance(srcs, dict):
                key = list(srcs)[int(r.integers(0, len(srcs)))]
                y = talker_real(srcs[key], n, r, (0.5, 1.5), (0.2, 0.8))
            else:
                s = srcs[int(r.integers(0, len(srcs)))]
                y = talker(s, n, r, (1.2, 3.5), (0.5, 1.6), grain=(0.07, 0.14))
            y = lp(y, r.uniform(2300, 3300), 2) * c * 0.8
            a = (pp + 1) * np.pi / 4
            st = np.stack([y * np.cos(a), y * np.sin(a)], 1)
            idx = (int(t0 * SR) + np.arange(n)) % L
            np.add.at(buf, idx, st)
    # distant laughter, far and washed out
    for t0, v, vi, pp in [(14, 0, 0, -0.7), (41, 1, 2, 0.6), (26, 1, 3, 0.2)]:
        add_laugh(buf, L, t0, LAUGHER[vi], r, v, 0.035, pp, 2200)
    # faint town air so the gaps are not dead silent (wind in wires + far traffic hush)
    swell = 0.5 + 0.4 * np.sin(2 * np.pi * 3 * t / LOOP + 1)
    buf += pan(lp(fft_noise(L, 40, 1500, seed=9, slope=-2.0), 600, 3) * swell * 0.006, -0.2) \
        + pan(lp(fft_noise(L, 40, 1500, seed=10, slope=-2.0), 600, 3) * swell * 0.006, 0.2)
    return finish(buf, L, 1.8, 1.0, 3000, -29.0, "amb_crowd_night_street.ogg", 90, 5200)


def make_cafe(srcs):
    r = np.random.default_rng(503)
    LOOP = 48.0; L = int(LOOP * SR)       # same length as amb_cafe_interior.ogg so the two stay in sync
    buf = talkers(srcs, L, r, 11, (1900, 3600), 0.65, (1.5, 5.0), (0.5, 2.5), grain=(0.12, 0.26), pan_w=0.8)
    for t0, vi, pp in [(17.0, 1, 0.5), (36.5, 0, -0.6)]:
        add_laugh(buf, L, t0, LAUGHER[vi], r, 1, 0.035, pp, 2600)
    return finish(buf, L, 0.55, 1.4, 3000, -29.0, "amb_crowd_cafe_murmur.ogg", 140, 4200)


if __name__ == "__main__":
    srcs = load_source_grain() if "--grain" in sys.argv else load_source()
    sys.argv = [a for a in sys.argv if a != "--grain"]
    for name, fn in [("day", make_day), ("night", make_night), ("cafe", make_cafe)]:
        if len(sys.argv) == 1 or name in sys.argv[1:]:
            fn(srcs)
