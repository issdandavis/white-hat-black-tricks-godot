"""Babble voices v3: Sims-style gibberish spoken DIRECTLY by Kokoro, so there are no splices at all.

Why v3: the v2 grain-splice babble had hard step discontinuities at grain joins and at every file start/end
(measured in review_audio.py / speech_metrics.py), plus pitch jumps between grains cut from different places.
Now each line is a short string of made-up words (rare syllable combinations that are not English words),
spoken in one pass by the character's Kokoro voice. Kokoro supplies natural pitch contour, coarticulation and
phrase-final rise/drop from the punctuation (? ! . ,). Personality comes from the voice, speed, word length,
which sounds are used (soft m/n/l for lazy voices, crisp t/k/p for brisk ones) and the phrasing.

Every candidate line is run through faster-whisper; a line is rejected if the recogniser confidently hears a
real English word (wordfreq Zipf >= 3). Barks are Kokoro saying interjections (ooh, hah, ugh, hmm, ha-ha-ha),
trimmed and given proper fades (v2's fades were applied to the silence padding, so they did nothing).

Needs the voice venv:  /workspace/voice-venv/bin/python make_voices.py [who ...]
Older sets are kept: voice/babble_synth_v1/ (formant synth) and voice/babble_grain_v2/ (grain splice).
"""
import os, sys, json, re
import numpy as np
from scipy.signal import resample_poly
from voice_common import *

OUT = os.path.join(A, "voice", "babble_nonsense_v3")
BARK_DIR = os.path.join(SCRATCH, "babble_v3_barks")
os.makedirs(BARK_DIR, exist_ok=True)

SOFT = dict(on="mmmnnnlllwwdbvzhyr", )
CAST = {
    # voice, lang, speed range, onsets, vowels, words-per-sentence style, syllables per word
    "jules": dict(voice="am_liam", lang="en-us", speed=(1.08, 1.16), on="mmnnllwwdhyvbz", vo=["u", "o", "uh", "e", "a", "oo"], syl=(2, 3), style="flow", seed=1),
    "mara": dict(voice="af_nova", lang="en-us", speed=(1.22, 1.32), on="tktkpsfnlmdv", vo=["i", "e", "a", "ee", "ay", "o"], syl=(2, 2), style="flow", seed=2),
    "izack": dict(voice="am_michael", lang="en-us", speed=(0.84, 0.92), on="mmnnllwwvdh", vo=["o", "u", "ah", "oo", "oh", "e"], syl=(2, 3), style="flow", seed=3),
    "gus": dict(voice="am_onyx", lang="en-us", speed=(0.80, 0.88), on="bgdrmnvwh", vo=["ah", "oh", "ow", "oo", "uh", "o"], syl=(2, 3), style="flow", seed=4),
    "theo": dict(voice="bm_fable", lang="en-gb", speed=(0.98, 1.08), on="vlmnbdrsfy", vo=["ee", "ay", "oh", "i", "ah", "e"], syl=(2, 3), style="bard", seed=5),
    "dean": dict(voice="bm_daniel", lang="en-gb", speed=(0.88, 0.96), on="tkpdgbsn", vo=["e", "a", "i", "uh", "o"], syl=(2, 2), style="clipped", seed=6),
    "tanner": dict(voice="am_adam", lang="en-us", speed=(0.94, 1.02), on="bgdkhmnrw", vo=["uh", "ah", "o", "oh", "a", "ow"], syl=(2, 3), style="flow", seed=7),
    "pip": dict(voice="af_sky", lang="en-us", speed=(1.20, 1.30), on="pmnbdlwyfs", vo=["ee", "i", "e", "ay", "a"], syl=(2, 2), style="flow", seed=8),
    "townsfolk_a": dict(voice="am_echo", lang="en-us", speed=(0.98, 1.06), on="mnldbwhzvgr", vo=["a", "o", "u", "e", "uh", "ah"], syl=(2, 3), style="flow", seed=11),
    "townsfolk_b": dict(voice="af_jessica", lang="en-us", speed=(1.06, 1.14), on="mnlwvdbhzyf", vo=["e", "a", "i", "o", "ee", "oo"], syl=(2, 3), style="flow", seed=12),
    "townsfolk_c": dict(voice="af_kore", lang="en-us", speed=(1.12, 1.22), on="pmnbdwyfsl", vo=["i", "ee", "e", "a", "ay"], syl=(2, 2), style="flow", seed=13),
    "townsfolk_d": dict(voice="bm_george", lang="en-gb", speed=(0.86, 0.94), on="mnlwvdbhgr", vo=["o", "u", "ah", "e", "oo", "uh"], syl=(2, 3), style="flow", seed=14),
}

# (words, kind, comma_after_word or -1)
LINES_MAIN = [(4, "s", 2), (3, "q", -1), (6, "s", 3), (2, "e", -1), (1, "s", -1)]
LINES_TOWN = [(4, "s", 2), (3, "q", -1), (2, "e", -1)]

BARK_PROMPTS = {
    "happy":     ["Ooh!", "Hah!", "Ah-ha!", "Ooh, hah!", "Hoo hoo!", "Ah!"],
    "surprised": ["Oh!", "Ooh!", "Huh?", "Oh-oh!", "Wha?", "Ah!"],
    "annoyed":   ["Ugh.", "Ugh!", "Hmph.", "Nnh.", "Ugh, ugh.", "Hnngh."],
    "laugh":     ["Ha ha ha ha ha!", "Ha ha ha ha!", "Heh heh heh heh.", "Hahaha!", "Ha! Ha! Ha!"],
    "hmm":       ["Hmm.", "Hmmm.", "Hmm?", "Mm.", "Hmmmm.", "Mm-hm."],
}

_K, _ASR, _ZIPF = None, None, None


def kokoro():
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    return _K


def asr():
    global _ASR
    if _ASR is None:
        from faster_whisper import WhisperModel
        _ASR = WhisperModel("tiny.en", compute_type="int8")
    return _ASR


def zipf(w):
    global _ZIPF
    if _ZIPF is None:
        from wordfreq import zipf_frequency
        _ZIPF = zipf_frequency
    return _ZIPF(w, "en")


VOWEL_OK = set("aeiou")


def make_word(P, rng):
    for _ in range(80):
        n = int(rng.integers(P["syl"][0], P["syl"][1] + 1))
        w = "".join(P["on"][int(rng.integers(0, len(P["on"])))] + P["vo"][int(rng.integers(0, len(P["vo"])))] for _ in range(n))
        if zipf(w) < 1.6:
            return w
    return w


def make_text(P, rng, nw, kind, comma):
    ws = [make_word(P, rng) for _ in range(nw)]
    if P["style"] == "clipped" and nw > 1:   # short stiff chunks, a full stop after each pair
        chunks = [" ".join(ws[i:i + 2]) for i in range(0, nw, 2)]
        s = ". ".join(chunks)
    elif P["style"] == "bard":
        s = " ".join(ws[:comma]) + ", " + " ".join(ws[comma:]) if 0 < comma < nw else " ".join(ws)
    else:
        s = " ".join(ws[:comma]) + ", " + " ".join(ws[comma:]) if 0 < comma < nw else " ".join(ws)
    end = {"s": ".", "q": "?", "e": "!"}[kind]
    if P["style"] == "bard" and kind == "s":
        end = "!"
    return s + end


def say(text, voice, speed, lang):
    s, sr = kokoro().create(text, voice=voice, speed=float(speed), lang=lang)
    s = np.asarray(s, dtype=np.float64)
    if sr != SR:
        g = np.gcd(sr, SR)
        s = resample_poly(s, SR // g, sr // g)
    return s


def leak_check(x):
    """Return (confident_real_words, all_text). x is mono 44.1k."""
    y = resample_poly(x, 160, 441).astype(np.float32)
    if np.max(np.abs(y)) > 0:
        y = y / np.max(np.abs(y)) * 0.8
    segs, _ = asr().transcribe(y, language="en", beam_size=1, condition_on_previous_text=False, word_timestamps=True)
    bad, texts = [], []
    for s in segs:
        texts.append(s.text.strip())
        for w in (s.words or []):
            tok = re.sub(r"[^a-z]", "", w.word.lower())
            if len(tok) >= 3 and zipf(tok) >= 3.0 and w.probability >= 0.50:
                bad.append((tok, round(w.probability, 2)))
    return bad, " ".join(t for t in texts if t)


def tidy_clip(mono, pre=0.012, post=0.030, floor=0.02):
    """Trim silence, apply fades to the AUDIO (not the padding), then pad."""
    a = np.abs(mono)
    idx = np.flatnonzero(a > floor * (a.max() + 1e-12))
    y = mono[max(0, idx[0] - int(0.006 * SR)): idx[-1] + int(0.025 * SR)].copy()
    fi, fo = int(0.006 * SR), int(0.030 * SR)
    fi, fo = min(fi, len(y) // 4), min(fo, len(y) // 3)
    y[:fi] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi))
    y[-fo:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo))
    return np.concatenate([np.zeros(int(pre * SR)), y, np.zeros(int(post * SR))])


def write_clip(path, mono):
    y = tidy_clip(mono)
    x = np.stack([y, y], 1)
    x = level_clip(x, -18.0, ceiling_db=-1.5)
    write_ogg(path, x)
    return len(x) / SR


def speak_line(P, rng, who, i, nw, kind, comma):
    tries = []
    for attempt in range(10):
        text = make_text(P, rng, nw, kind, comma)
        sp = float(rng.uniform(*P["speed"]))
        x = say(text, P["voice"], sp, P["lang"])
        dur = len(x) / SR
        if not (0.30 <= dur <= 4.6):
            tries.append((text, "dur %.2f" % dur)); continue
        bad, heard = leak_check(x)
        if bad:
            tries.append((text, f"heard {bad}")); continue
        return x, text, heard, attempt + 1
    raise RuntimeError(f"{who} line {i}: no clean take in 10 tries: {tries[-3:]}")


def bark_takes(who, P):
    out = {}
    for mood, prompts in BARK_PROMPTS.items():
        takes = []
        for pi, text in enumerate(prompts):
            for sp in (P["speed"][0], 1.0, P["speed"][1]):
                path = os.path.join(BARK_DIR, f"{who}_{mood}_{pi}_{sp:.2f}.npy")
                if os.path.exists(path):
                    x = np.load(path)
                else:
                    x = say(text, P["voice"], sp, P["lang"]); np.save(path, x)
                a = np.abs(x)
                if a.max() < 1e-4:
                    continue
                idx = np.flatnonzero(a > 0.03 * a.max())
                d = (idx[-1] - idx[0]) / SR
                if 0.10 <= d <= (1.8 if mood == "laugh" else 1.1):
                    takes.append((text, sp, x))
        out[mood] = takes
    return out


def pick(mood, takes, rng, n):
    if not takes:
        return []
    order = list(range(len(takes)))
    if mood == "laugh":      # prefer the longer, multi-"ha" takes
        order.sort(key=lambda i: -len(takes[i][2]))
        order = order[: max(n + 2, len(order) // 2)]
    rng.shuffle(order)
    chosen = []
    for i in order:
        if all(takes[i][0] != takes[j][0] for j in chosen):
            chosen.append(i)
        if len(chosen) == n:
            break
    while len(chosen) < n:
        chosen.append(order[len(chosen) % len(order)])
    return [takes[i] for i in chosen]


def render(who, P):
    rng = np.random.default_rng(3000 + P["seed"])
    d = os.path.join(OUT, who)
    os.makedirs(d, exist_ok=True)
    plans = LINES_TOWN if who.startswith("townsfolk") else LINES_MAIN
    n_bark = 1 if who.startswith("townsfolk") else 2
    rows = []
    for i, (nw, kind, comma) in enumerate(plans, 1):
        x, text, heard, tries = speak_line(P, rng, who, i, nw, kind, comma)
        dur = write_clip(os.path.join(d, f"speak_{i}.ogg"), x)
        rows.append([f"voice/babble_nonsense_v3/{who}/speak_{i}.ogg", dur, f"Kokoro nonsense: {text}"])
        print(f"    {who} speak_{i}: '{text}'  ({tries} take{'s' if tries > 1 else ''}; recogniser heard: '{heard}')")
    takes = bark_takes(who, P)
    for mood in ("happy", "surprised", "annoyed", "laugh", "hmm"):
        for v, (text, sp, x) in enumerate(pick(mood, takes[mood], rng, n_bark), 1):
            dur = write_clip(os.path.join(d, f"bark_{mood}_{v}.ogg"), x)
            rows.append([f"voice/babble_nonsense_v3/{who}/bark_{mood}_{v}.ogg", dur, f"Kokoro interjection '{text}'"])
    return rows


if __name__ == "__main__":
    who = sys.argv[1:] or list(CAST)
    for w in who:
        print(f"  {w} ({CAST[w]['voice']})")
        render(w, CAST[w])
