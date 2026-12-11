"""Babble voices: Sims / Animal Crossing-style mumbled gibberish for each character.

Method (v2, after Issac heard v1 and said the formant synth sounded like a robot):
  1. Speak a few varied sentences in that character's Kokoro voice (Apache-2.0, offline).
  2. Slice the speech at natural energy valleys into syllable-sized grains (about 0.08–0.25 s).
  3. Reassemble the grains in a new order, with short crossfades, word-like grouping, pauses, and a
     gentle phrase-final pitch drop or rise that matches the person. Adjacent source grains are never
     kept in their original order, so no real word should survive.
  4. Emotion barks come from the same voice saying interjections (ooh, hah, ugh, hmm, ha-ha-ha).

The old formant-synth set is kept in ../voice/babble_synth_v1/ (useful for a robot or computer character).
This script writes the same file names into ../voice/babble/.

Needs the voice venv:  /workspace/voice-venv/bin/python make_voices.py [who ...]
"""
import os, sys, json
import numpy as np
from scipy.ndimage import uniform_filter1d, minimum_filter1d
from scipy.signal import resample_poly
from voice_common import *

# --------------------------------------------------------------------------- voices
# Each person keeps the spoken-sample Kokoro voice (or a fitting one for extras).
# Speed, pauses and end-pitch are what give them their personality — no heavy processing.
CAST = {
    "jules": dict(voice="am_liam", lang="en-us", speed=(1.00, 1.08), pitch_st=0.0,
                  pause_syl=(0.012, 0.028), pause_word=(0.030, 0.065), pause_mid=0.22,
                  end_drop=-2.2, end_rise=3.2, lilt=0.3, hold_last=1.0, clip_tail=0.0,
                  grain=(0.09, 0.21), seed=1),
    "mara": dict(voice="af_nova", lang="en-us", speed=(1.10, 1.18), pitch_st=0.3,
                 pause_syl=(0.008, 0.020), pause_word=(0.025, 0.055), pause_mid=0.16,
                 end_drop=-0.8, end_rise=3.8, lilt=1.4, hold_last=1.0, clip_tail=0.0,
                 grain=(0.08, 0.18), seed=2),
    "izack": dict(voice="am_michael", lang="en-us", speed=(0.82, 0.90), pitch_st=-0.2,
                  pause_syl=(0.018, 0.040), pause_word=(0.090, 0.170), pause_mid=0.30,
                  end_drop=-3.4, end_rise=2.4, lilt=0.2, hold_last=1.12, clip_tail=0.0,
                  grain=(0.11, 0.25), seed=3),
    "gus": dict(voice="am_onyx", lang="en-us", speed=(0.80, 0.88), pitch_st=-0.3,
                pause_syl=(0.020, 0.045), pause_word=(0.100, 0.200), pause_mid=0.34,
                end_drop=-4.8, end_rise=2.0, lilt=0.2, hold_last=1.18, clip_tail=0.0,
                grain=(0.12, 0.25), seed=4),
    "theo": dict(voice="bm_fable", lang="en-gb", speed=(0.98, 1.06), pitch_st=0.25,
                 pause_syl=(0.014, 0.030), pause_word=(0.028, 0.060), pause_mid=0.24,
                 end_drop=2.4, end_rise=4.0, lilt=0.6, hold_last=1.22, clip_tail=0.0,
                 grain=(0.10, 0.23), seed=5),
    "dean": dict(voice="bm_daniel", lang="en-gb", speed=(0.88, 0.94), pitch_st=-0.15,
                 pause_syl=(0.025, 0.050), pause_word=(0.050, 0.100), pause_mid=0.26,
                 end_drop=-3.0, end_rise=2.2, lilt=0.0, hold_last=1.0, clip_tail=0.28,
                 grain=(0.08, 0.16), seed=6),
    "tanner": dict(voice="am_adam", lang="en-us", speed=(0.94, 1.02), pitch_st=-0.25,
                   pause_syl=(0.016, 0.035), pause_word=(0.080, 0.150), pause_mid=0.24,
                   end_drop=-3.6, end_rise=2.0, lilt=0.2, hold_last=1.08, clip_tail=0.0,
                   grain=(0.10, 0.22), seed=7),
    "pip": dict(voice="af_sky", lang="en-us", speed=(1.12, 1.20), pitch_st=1.5,
                pause_syl=(0.010, 0.024), pause_word=(0.040, 0.085), pause_mid=0.16,
                end_drop=1.2, end_rise=4.0, lilt=0.8, hold_last=1.0, clip_tail=0.0,
                grain=(0.08, 0.16), seed=8),
    "townsfolk_a": dict(voice="am_echo", lang="en-us", speed=(0.96, 1.04), pitch_st=0.0,
                        pause_syl=(0.014, 0.030), pause_word=(0.035, 0.075), pause_mid=0.22,
                        end_drop=-2.4, end_rise=3.0, lilt=0.3, hold_last=1.0, clip_tail=0.0,
                        grain=(0.09, 0.21), seed=11),
    "townsfolk_b": dict(voice="af_jessica", lang="en-us", speed=(1.04, 1.12), pitch_st=0.2,
                        pause_syl=(0.010, 0.024), pause_word=(0.030, 0.065), pause_mid=0.18,
                        end_drop=-1.6, end_rise=3.4, lilt=0.7, hold_last=1.0, clip_tail=0.0,
                        grain=(0.08, 0.19), seed=12),
    "townsfolk_c": dict(voice="af_kore", lang="en-us", speed=(1.08, 1.16), pitch_st=0.7,
                        pause_syl=(0.010, 0.022), pause_word=(0.028, 0.060), pause_mid=0.16,
                        end_drop=0.4, end_rise=3.6, lilt=0.6, hold_last=1.0, clip_tail=0.0,
                        grain=(0.08, 0.17), seed=13),
    "townsfolk_d": dict(voice="bm_george", lang="en-gb", speed=(0.86, 0.94), pitch_st=-0.35,
                        pause_syl=(0.018, 0.040), pause_word=(0.090, 0.170), pause_mid=0.28,
                        end_drop=-3.2, end_rise=2.2, lilt=0.2, hold_last=1.10, clip_tail=0.0,
                        grain=(0.11, 0.25), seed=14),
}

# Varied English, spoken only to harvest natural syllables. Grains are shuffled so the words do not survive.
PASSAGES = [
    "So I told him the library closes at midnight, and he said that is more of a suggestion. "
    "Did you see the line at the coffee window this morning? It went all the way past the bike rack.",
    "I have a quiz on Thursday and an essay on Friday and honestly I have no plan at all. "
    "Anyway the pigeon just took half my sandwich and walked off like it paid for it.",
    "We should get the group together on Saturday, maybe the pizza place by the harbor, if the bus shows up. "
    "Wait, is that the new professor? No, that is just a guy carrying a very large plant.",
    "Around the harbor the water moves slowly under the wooden pier, and a little boat bumps the post again. "
    "Please bring back my charger this time. Do you want to sit on the lawn or by the fountain?",
    "The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs. "
    "How vexingly quick daft zebras jump. Bright nights, cool days, quiet rooms, warm soup.",
]

BARK_PROMPTS = {
    "happy":     ["Ooh!", "Hah!", "Ah-ha!", "Ooh, hah!", "Hoo hoo!", "Ah!"],
    "surprised": ["Oh!", "Ooh!", "Huh?", "Oh-oh!", "Wha?", "Ah!"],
    "annoyed":   ["Ugh.", "Ugh!", "Hmph.", "Nnh.", "Ugh, ugh.", "Hnngh."],
    "laugh":     ["Ha ha ha ha ha!", "Ha ha ha ha!", "Heh heh heh heh.", "Hahaha!", "Ha! Ha! Ha!"],
    "hmm":       ["Hmm.", "Hmmm.", "Hmm?", "Mm.", "Hmmmm.", "Mm-hm."],
}

LINES_MAIN = [
    # (n_syllables, kind, mid_pause_after_word)
    (11, "statement", -1),
    (7,  "question",  -1),
    (13, "statement",  3),
    (5,  "exclaim",   -1),
    (3,  "short",     -1),
]
LINES_TOWN = [
    (10, "statement", -1),
    (6,  "question",  -1),
    (5,  "exclaim",   -1),
]

OUT = os.path.join(A, "voice", "babble_grain_v2")
SRC_DIR = os.path.join(SCRATCH, "babble_src_v2")
os.makedirs(SRC_DIR, exist_ok=True)
_KOKORO = None


def kokoro():
    global _KOKORO
    if _KOKORO is None:
        from kokoro_onnx import Kokoro
        _KOKORO = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"),
                         os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    return _KOKORO


def say(text, voice, speed, lang):
    s, sr = kokoro().create(text, voice=voice, speed=float(speed), lang=lang)
    return np.asarray(s, dtype=np.float64), int(sr)


def to_441(mono, sr_in):
    if sr_in == SR:
        return np.asarray(mono, dtype=np.float64)
    g = np.gcd(sr_in, SR)
    return resample_poly(np.asarray(mono, dtype=np.float64), SR // g, sr_in // g)


def shift_st(x, st):
    """Gentle resample pitch shift. Small shifts only, so it still sounds like the same person."""
    if abs(st) < 0.05:
        return x
    ratio = 2.0 ** (st / 12.0)
    n_out = max(16, int(round(len(x) / ratio)))
    return np.interp(np.linspace(0, len(x) - 1, n_out), np.arange(len(x)), x)


def stretch(x, factor):
    """Change length only, by resampling and then shifting pitch back. Gentle factors only (0.85–1.2)."""
    if abs(factor - 1) < 0.03:
        return x
    y = np.interp(np.linspace(0, len(x) - 1, max(16, int(round(len(x) * factor)))), np.arange(len(x)), x)
    # the interp above also shifts pitch by 1/factor; put pitch back
    return shift_st(y, 12 * np.log2(factor))


def env_rms(x, win_s=0.016):
    w = max(32, int(win_s * SR) // 2 * 2 + 1)
    return np.sqrt(np.maximum(uniform_filter1d(x * x, w, mode="nearest"), 0))


def nearest_zc(x, i, rad=0.003):
    r = int(rad * SR)
    lo, hi = max(1, i - r), min(len(x) - 1, i + r)
    seg = x[lo:hi]
    zc = np.where(seg[:-1] * seg[1:] <= 0)[0]
    if len(zc) == 0:
        return i
    return lo + zc[np.argmin(np.abs(zc - (i - lo)))]


def speech_regions(x, env=None):
    env = env if env is not None else env_rms(x)
    mx, floor = np.percentile(env, 92), np.percentile(env, 8)
    thr = floor + 0.10 * max(mx - floor, 1e-9)
    mask = env > thr
    # close holes < 50 ms, drop blips < 60 ms
    hole, blip = int(0.050 * SR), int(0.060 * SR)
    k, n = 0, len(mask)
    regions = []
    while k < n:
        if not mask[k]:
            k += 1
            continue
        j = k
        while j < n and mask[j]:
            j += 1
        # absorb a short following hole plus the next blob
        while j < n and (not mask[j]) and (j - (j and np.flatnonzero(mask[:j])[-1] if False else j)) < hole:
            # simpler: peek ahead
            look = min(n, j + hole)
            if mask[j:look].any():
                nxt = j + int(np.argmax(mask[j:look]))
                # find end of next blob
                e = nxt
                while e < n and mask[e]:
                    e += 1
                j = e
            else:
                break
        if j - k >= blip:
            regions.append((k, j))
        k = j
    # trim to first/last real energy
    out = []
    for a, b in regions:
        if not np.any(env[a:b] > thr):
            continue
        a2 = a + int(np.argmax(env[a:b] > thr))
        b2 = a + (b - a - int(np.argmax(env[a:b][::-1] > thr)))
        if b2 - a2 >= blip:
            out.append((a2, b2))
    return out, thr


def valleys(env, regions, min_gap_s=0.050):
    # local minima of a slightly smoother envelope
    sm = uniform_filter1d(env, int(0.012 * SR) // 2 * 2 + 1, mode="nearest")
    win = int(0.030 * SR)
    ismin = sm == minimum_filter1d(sm, win, mode="nearest")
    min_gap = int(min_gap_s * SR)
    pts = []
    for a, b in regions:
        idxs = np.flatnonzero(ismin[a:b]) + a
        last = -10**9
        for i in idxs:
            if i - last < min_gap:
                continue
            # only fairly deep valleys (not flat peaks)
            loc = sm[max(a, i - win): min(b, i + win)]
            if sm[i] <= 0.78 * (loc.max() + 1e-12):
                pts.append(i)
                last = i
    return pts


def slice_grains(x, grain=(0.08, 0.25)):
    """Cut x at natural energy valleys into grains of grain[0]..grain[1] seconds."""
    env = env_rms(x)
    regions, thr = speech_regions(x, env)
    vals = valleys(env, regions)
    mn, mx = int(grain[0] * SR), int(grain[1] * SR)
    grains = []
    meta = []  # (src_start_sample,)
    for a, b in regions:
        pos = a
        while pos < b:
            lo = pos + mn
            hi = min(b, pos + mx)
            if lo >= b:
                if b - pos >= int(0.055 * SR):
                    cut = nearest_zc(x, b)
                    grains.append(x[pos:cut].copy())
                    meta.append(pos)
                elif grains:
                    # glue a short leftover onto the previous grain if they were adjacent
                    grains[-1] = np.concatenate([grains[-1], x[pos:b]])
                break
            cands = [v for v in vals if lo <= v <= hi]
            if cands:
                cut = min(cands, key=lambda v: env[v])
            else:
                cut = lo + int(np.argmin(env[lo:hi]))
            cut = nearest_zc(x, cut)
            if cut <= pos + int(0.05 * SR):
                cut = min(b, pos + mn)
                cut = nearest_zc(x, cut)
            grains.append(x[pos:cut].copy())
            meta.append(pos)
            pos = cut
    # drop nearly silent leftover grains
    # Split any isolated whole word (silence on both sides) at its midpoint so a full word never ships as one grain.
    split_g, split_m = [], []
    for g, m in zip(grains, meta):
        pre = env[max(0, m - int(0.04 * SR)): m]
        end = m + len(g)
        post = env[end: min(len(env), end + int(0.04 * SR))]
        isolated = (len(pre) == 0 or float(np.mean(pre)) < thr) and (len(post) == 0 or float(np.mean(post)) < thr)
        if isolated and len(g) >= int(0.12 * SR):
            mid = nearest_zc(g, len(g) // 2)
            mid = max(int(0.05 * SR), min(len(g) - int(0.05 * SR), mid))
            split_g.extend([g[:mid], g[mid:]])
            split_m.extend([m, m + mid])
        else:
            split_g.append(g)
            split_m.append(m)
    kept, kept_m = [], []
    peak = max((np.max(np.abs(g)) for g in split_g), default=1.0)
    hard_max = int(min(grain[1], 0.16) * SR)  # never keep a grain long enough to hold a short English word
    for g, m in zip(split_g, split_m):
        if np.max(np.abs(g)) <= 0.08 * peak or len(g) < int(0.055 * SR):
            continue
        if len(g) > hard_max:
            mid = nearest_zc(g, hard_max)
            mid = max(int(0.06 * SR), min(len(g) - int(0.04 * SR), mid))
            pieces = [(g[:mid], m), (g[mid:], m + mid)]
        else:
            pieces = [(g, m)]
        for gg, mm in pieces:
            if len(gg) < int(0.055 * SR):
                continue
            f = min(int(0.004 * SR), len(gg) // 8)
            gg = gg.copy()
            gg[:f] *= np.linspace(0, 1, f)
            gg[-f:] *= np.linspace(1, 0, f)
            kept.append(gg)
            kept_m.append(mm)
    return kept, kept_m


def xfade_concat(parts, xf_s=0.010):
    """Concatenate with a short equal-power crossfade."""
    xf = int(xf_s * SR)
    out = parts[0].copy()
    for p in parts[1:]:
        n = min(xf, len(out) // 3, len(p) // 3)
        if n < 4:
            out = np.concatenate([out, p])
            continue
        t = np.linspace(0, np.pi / 2, n)
        out = np.concatenate([out[:-n], out[-n:] * np.cos(t) + p[:n] * np.sin(t), p[n:]])
    return out


def apply_clip_tail(g, frac):
    if frac <= 0:
        return g
    keep = max(int(len(g) * (1 - frac)), int(0.05 * SR))
    fade = min(int(0.022 * SR), keep // 3)
    y = g[: keep + fade].copy() if keep + fade <= len(g) else g.copy()
    y[-fade:] *= np.linspace(1, 0, fade)
    return y


def pick_grains(rng, grains, meta, n, min_src_gap=0.55, last_src=None):
    """Pick n grains whose source starts are not next to each other (so words break)."""
    gap = int(min_src_gap * SR)
    avail = list(range(len(grains)))
    out_i = []
    prev = last_src if last_src is not None else -10**9
    for _ in range(n):
        ok = [i for i in avail if abs(meta[i] - prev) >= gap]
        if not ok:
            ok = list(avail) if avail else list(range(len(grains)))
        # prefer mid-energy grains (not the very quiet tails, not shouts only)
        i = int(ok[int(rng.integers(0, len(ok)))])
        out_i.append(i)
        if i in avail:
            avail.remove(i)
        prev = meta[i]
    return out_i


def contour_sts(kind, n, P, rng):
    """Per-grain pitch offset in semitones."""
    st = []
    for k in range(n):
        u = k / max(n - 1, 1)
        if kind == "question":
            c = 0.4 * np.sin(np.pi * u) + P["end_rise"] * max(0.0, (u - 0.55) / 0.45) ** 1.2
        elif kind == "exclaim":
            c = 1.6 + 1.8 * np.sin(np.pi * min(u * 1.15, 1)) - 1.2 * u ** 2
        elif kind == "short":
            c = 0.4 - 0.6 * u
        else:
            c = 0.5 * np.sin(np.pi * u) + P["end_drop"] * (u ** 2)
        c += P["lilt"] * (1 if k % 2 == 0 else -0.7)
        c += rng.normal(0, 0.15)
        st.append(float(np.clip(c + P["pitch_st"], -6.5, 6.5)))
    return st


def word_groups(n, rng):
    groups, rem = [], n
    while rem > 0:
        w = int(min(rem, rng.choice([1, 2, 2, 3, 3] if rem > 2 else [1, 2, rem])))
        if rem - w == 1:
            w = rem  # don't leave a stray 1 if we can avoid a dangling syllable after a 3
        groups.append(w)
        rem -= w
    return groups


def assemble_line(P, rng, grains, meta, n_syl, kind, mid_at):
    idxs = pick_grains(rng, grains, meta, n_syl)
    sts = contour_sts(kind, n_syl, P, rng)
    groups = word_groups(n_syl, rng)
    parts = []
    k = 0
    for gi, w in enumerate(groups):
        word = []
        for _ in range(w):
            g = grains[idxs[k]]
            # drop a sliver of the onset so leftover whole-syllable words break
            nibble = int(0.012 * SR)
            if len(g) > nibble + int(0.06 * SR):
                g = g[nibble:].copy()
            g = apply_clip_tail(g, P["clip_tail"])
            if kind == "exclaim":
                g = g * rng.uniform(1.05, 1.18)
            if k == n_syl - 1 and P["hold_last"] > 1.02:
                g = stretch(g, P["hold_last"])
            g = shift_st(g, sts[k])
            word.append(g)
            k += 1
        chunk = xfade_concat(word, xf_s=0.014)
        parts.append(chunk)
        if gi < len(groups) - 1:
            pause = P["pause_mid"] if gi == mid_at else rng.uniform(*P["pause_word"])
            parts.append(np.zeros(int(pause * SR)))
        # tiny intra-word already handled by xfade; between syllables in a word we used xfade
        # also a tiny syllable rest is already in pause_syl? we xfade instead for flow
    y = xfade_concat([p for p in parts if len(p)], xf_s=0.006)
    # if we inserted zeros, xfade_concat with silence is ok (fade to quiet)
    # but zeros in the list with xfade would shorten pauses; rebuild more carefully:
    return _join_with_pauses(parts, xf_s=0.012)


def _join_with_pauses(parts, xf_s=0.008):
    out = np.zeros(0)
    xf = int(xf_s * SR)
    for p in parts:
        if len(p) == 0:
            continue
        if len(out) == 0:
            out = p.copy()
            continue
        # if either side is near-silent, just concatenate (it's a pause)
        if np.max(np.abs(out[-xf:])) < 1e-4 or np.max(np.abs(p[: min(len(p), xf)])) < 1e-4:
            out = np.concatenate([out, p])
        else:
            out = xfade_concat([out, p], xf_s)
    return out


def trim_sil(x, floor=0.02, pad=0.01, tail=0.03):
    a = np.abs(x)
    thr = floor * (np.max(a) + 1e-12)
    idx = np.flatnonzero(a > thr)
    if len(idx) == 0:
        return x
    lo = max(0, idx[0] - int(pad * SR))
    hi = min(len(x), idx[-1] + int(tail * SR))
    return x[lo:hi]


# --------------------------------------------------------------------------- source + barks
def source_path(who, pi, speed):
    return os.path.join(SRC_DIR, f"{who}_p{pi}_s{speed:.2f}.wav")


def load_or_make_source(who, P):
    voices = []
    for pi, text in enumerate(PASSAGES):
        for speed in P["speed"]:
            path = source_path(who, pi, speed)
            if os.path.exists(path):
                x, sr = sf.read(path)
                if x.ndim > 1:
                    x = x.mean(1)
                if sr != SR:
                    x = to_441(x, sr)
            else:
                raw, sr = say(text, P["voice"], speed, P["lang"])
                x = to_441(raw, sr)
                sf.write(path, x.astype(np.float32), SR)
            voices.append(x)
    # slice each take with this character's grain size, then pool
    all_g, all_m, offset = [], [], 0
    for x in voices:
        g, m = slice_grains(x, P["grain"])
        all_g.extend(g)
        all_m.extend([offset + t for t in m])
        offset += len(x) + SR  # keep takes far apart so min_src_gap never joins across takes by accident
    return all_g, all_m


def load_or_make_barks(who, P):
    """One or more takes of each interjection, trimmed. Returns dict mood -> list of arrays."""
    out = {}
    for mood, prompts in BARK_PROMPTS.items():
        takes = []
        for pi, text in enumerate(prompts):
            for sp in (P["speed"][0], 1.0, P["speed"][-1]):
                path = os.path.join(SRC_DIR, f"{who}_bark_{mood}_{pi}_s{sp:.2f}.wav")
                if os.path.exists(path):
                    x, sr = sf.read(path)
                    if x.ndim > 1:
                        x = x.mean(1)
                    if sr != SR:
                        x = to_441(x, sr)
                else:
                    raw, sr = say(text, P["voice"], sp, P["lang"])
                    x = to_441(raw, sr)
                    sf.write(path, x.astype(np.float32), SR)
                y = trim_sil(x, floor=0.04, pad=0.008, tail=0.06)
                # reject empties and overlong "I will now say ugh" mistakes
                if 0.08 <= len(y) / SR <= (1.8 if mood == "laugh" else 1.15):
                    # gentle character pitch, nothing else
                    y = shift_st(y, P["pitch_st"])
                    takes.append(y)
        out[mood] = takes
    return out


def pick_barks(mood, takes, rng, n, P):
    """Pick n distinct-enough barks. For laugh, prefer the longer 'ha ha ha' takes."""
    if not takes:
        return []
    scored = sorted(takes, key=lambda y: (-(len(y) / SR) if mood == "laugh" else -np.max(np.abs(y))))
    # shuffle among the better half so we don't always pick the same
    top = scored[: max(2, len(scored) * 2 // 3)]
    rng.shuffle(top)
    # ensure variety: avoid two almost-identical lengths
    chosen = []
    for y in top:
        if all(abs(len(y) - len(c)) > 0.05 * SR for c in chosen):
            chosen.append(y)
        if len(chosen) >= n:
            break
    while len(chosen) < n:
        y = takes[int(rng.integers(0, len(takes)))].copy()
        # tiny pitch variety so two versions differ
        y = shift_st(y, rng.uniform(-0.4, 0.4))
        chosen.append(y)
    return chosen[:n]


def write_clip(path, mono):
    y = trim_sil(mono, floor=0.025, pad=0.012, tail=0.040)
    y = np.concatenate([np.zeros(int(0.01 * SR)), y, np.zeros(int(0.025 * SR))])
    x = np.stack([y, y], 1)
    x = fade_edges(x, 0.005, 0.025)
    x = level_clip(x, -18.0, ceiling_db=-1.5)
    write_ogg(path, x)
    return len(x) / SR


def render(who, P):
    rng = np.random.default_rng(2000 + P["seed"])
    print(f"  slicing source for {who} ({P['voice']})...")
    grains, meta = load_or_make_source(who, P)
    print(f"    {len(grains)} grains, median {np.median([len(g)/SR for g in grains])*1000:.0f} ms")
    if len(grains) < 20:
        raise RuntimeError(f"{who}: only {len(grains)} grains, need more source")
    barks = load_or_make_barks(who, P)
    d = os.path.join(OUT, who)
    os.makedirs(d, exist_ok=True)
    plans = LINES_TOWN if who.startswith("townsfolk") else LINES_MAIN
    n_bark = 1 if who.startswith("townsfolk") else 2
    rows = []
    for i, (ns, kind, mid) in enumerate(plans, 1):
        y = assemble_line(P, rng, grains, meta, ns, kind, mid)
        dur = write_clip(os.path.join(d, f"speak_{i}.ogg"), y)
        rows.append([f"voice/babble_grain_v2/{who}/speak_{i}.ogg", dur, f"kokoro-sliced {kind}"])
    for mood in ("happy", "surprised", "annoyed", "laugh", "hmm"):
        picks = pick_barks(mood, barks.get(mood, []), rng, n_bark, P)
        if len(picks) < n_bark:
            print(f"    WARN {who} {mood}: only {len(picks)} takes")
        for v, y in enumerate(picks, 1):
            dur = write_clip(os.path.join(d, f"bark_{mood}_{v}.ogg"), y)
            rows.append([f"voice/babble_grain_v2/{who}/bark_{mood}_{v}.ogg", dur, f"kokoro interjection {mood}"])
    return rows


if __name__ == "__main__":
    who = sys.argv[1:] or list(CAST)
    all_rows = []
    for w in who:
        all_rows.extend(render(w, CAST[w]))
    man = os.path.join(A, "tools", "voices_babble_grain_v2_manifest.json")
    # merge with existing if we rendered a subset
    prev = {}
    if os.path.exists(man):
        for rel, dur, src in json.load(open(man)):
            prev[rel] = [rel, dur, src]
    for rel, dur, src in all_rows:
        prev[rel] = [rel, dur, src]
    json.dump(list(prev.values()), open(man, "w"), indent=1)
    print("wrote", len(all_rows), "files")
