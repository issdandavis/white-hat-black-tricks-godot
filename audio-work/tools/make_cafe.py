"""Mara's cafe interior (Cafe Row Coffee): 48 s seamless loop, stereo.
Cozy and a little tavern-y: indistinct chatter from about eight 'talkers' (made from buzzing voices run
through vowel filters, so it sounds like people but has no words), an espresso grinder, a steam wand that
gurgles and toots, cups and spoons clinking, the till, a quiet fridge hum, and a faint lute tune
playing on a little shelf radio. No sudden sounds, so it stays calm enough to sit under dialogue.
Run: python3 make_cafe.py -> ../ambience/amb_cafe_interior.ogg   (original, made by MELON DIABLO)"""
import os
import numpy as np
from scipy.signal import sosfilt, butter
from synthlib import *
from make_block_theme import pluck

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ambience")
LOOP = 48.0
L = int(LOOP * SR)
R = np.random.default_rng(77)


def cadd(buf, t0, sig, gain=1.0, p=0.0):
    s = pan(sig, p) if sig.ndim == 1 else sig
    idx = (int(round(t0 * SR)) + np.arange(len(s))) % L
    np.add.at(buf, idx, s * gain)


def formant(x, f, q=7.0):
    w = f / (SR / 2)
    sos = butter(2, [w * (1 - 0.5 / q * 2), min(w * (1 + 0.5 / q * 2), 0.95)], btype="band", output="sos")
    return sosfilt(sos, x)


VOWELS = [(730, 1090), (660, 1720), (270, 2290), (570, 840), (300, 870), (530, 1840), (400, 1900), (450, 1100)]


def talker(seed, dur_total, f0_base, level):
    """A stream of mumbled syllables with pauses; returns array of length L (circular)."""
    r = np.random.default_rng(seed)
    out = np.zeros(L)
    t = r.uniform(0, 1.5)
    while t < dur_total:
        phrase = int(r.integers(3, 9))
        for _ in range(phrase):
            d = r.uniform(0.09, 0.22)
            n = int(d * SR)
            f0 = f0_base * (1 + r.uniform(-0.18, 0.2))
            f = f0 * (1 + 0.1 * np.sin(np.linspace(0, np.pi, n)) * r.uniform(-1, 1))
            ph = np.cumsum(f / SR)
            glottal = (ph % 1.0)
            src = np.where(glottal < 0.35, np.sin(np.pi * glottal / 0.35) ** 2, 0.0) - 0.15
            src += 0.05 * r.standard_normal(n)
            f1, f2 = VOWELS[int(r.integers(0, len(VOWELS)))]
            y = formant(src, f1, 5) * 1.0 + formant(src, f2, 6) * 0.6
            consonant = r.random() < 0.4
            if consonant:
                c = hp(r.standard_normal(min(n, int(0.04 * SR))), 3500) * 0.6
                y[: len(c)] += c * np.hanning(len(c) * 2)[: len(c)]
            env = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.2
            y *= env * r.uniform(0.5, 1.0)
            idx = (int(t * SR) + np.arange(n)) % L
            np.add.at(out, idx, y)
            t += d + r.uniform(0.0, 0.06)
        t += r.uniform(0.5, 2.8)    # pause between phrases
    return out / (np.std(out) + 1e-9) * level


def clink(f, tc=0.18, gain=1.0):
    n = int(0.6 * SR)
    t = tarr(n)
    y = np.sin(TAU * f * t) * np.exp(-t / tc) + 0.6 * np.sin(TAU * f * 2.32 * t) * np.exp(-t / (tc * 0.5)) \
        + 0.35 * np.sin(TAU * f * 3.9 * t) * np.exp(-t / (tc * 0.3))
    y += 0.4 * hp(noise(n, int(f)), 4000) * np.exp(-t / 0.004)
    return y * gain * np.minimum(t / 0.0006, 1)


def grinder(dur=2.2, seed=5):
    n = int(dur * SR)
    t = tarr(n)
    env = np.minimum(t / 0.25, 1) * np.minimum((dur - t) / 0.35, 1)
    wobble = 1 + 0.03 * np.sin(TAU * 7 * t)
    ph = np.cumsum(TAU * 190 * wobble / SR)
    motor = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)) * 0.25
    crunch = bp(noise(n, seed), 700, 5500, 2) * (0.6 + 0.4 * np.sin(TAU * 31 * t + 1))
    return (motor + crunch * 0.9) * env


def steam(dur=3.2, seed=6):
    n = int(dur * SR)
    t = tarr(n)
    env = np.minimum(t / 0.4, 1) * np.minimum((dur - t) / 0.6, 1)
    hiss = bp(noise(n, seed), 3500, 11000, 2) * (0.8 + 0.2 * np.sin(TAU * 11 * t))
    gur_rate = np.interp(t, [0, dur], [5, 11])
    gurgle = lp(noise(n, seed + 1), 450, 2) * (0.5 + 0.5 * np.sin(np.cumsum(TAU * gur_rate / SR))) * 1.2
    y = (hiss * 0.8 + gurgle) * env
    # the cheeky 'toot' as the milk heats: a tiny cartoon whistle at the end
    toot_n = int(0.25 * SR)
    tt = tarr(toot_n)
    toot = np.sin(TAU * np.cumsum(np.interp(tt, [0, 0.25], [900, 1250])) / SR) * np.sin(np.pi * tt / 0.25) ** 2 * 0.25
    y[int((dur - 0.9) * SR): int((dur - 0.9) * SR) + toot_n] += toot
    return y


def till():
    n = int(1.4 * SR)
    t = tarr(n)
    y = np.zeros(n)
    for k in range(6):          # ratchet
        a = int((0.03 * k) * SR)
        m = int(0.02 * SR)
        y[a:a + m] += bp(noise(m, k + 40), 1500, 6000, 2) * np.exp(-np.arange(m) / (0.004 * SR)) * 0.5
    y += np.sin(TAU * 2637 * t) * np.exp(-t / 0.5) * np.where(t > 0.22, 1, 0) * np.minimum((t - 0.22).clip(0) / 0.001, 1) * 0.5
    y += np.sin(TAU * 3951 * t) * np.exp(-t / 0.3) * np.where(t > 0.22, 1, 0) * 0.25
    drawer = hp(noise(int(0.25 * SR), 8), 200) * np.exp(-tarr(int(0.25 * SR)) / 0.05) * 0.4
    y[int(0.5 * SR): int(0.5 * SR) + len(drawer)] += lp(drawer, 1500)
    return y


def chair():
    n = int(0.45 * SR)
    t = tarr(n)
    y = bp(noise(n, 12), 300, 1800, 2) * (0.5 + 0.5 * np.sin(TAU * 17 * t)) * np.sin(np.pi * t / 0.45) ** 1.5
    return y * 0.5


def lute_tune():
    """A tiny tavern-ish tune: 16 bars of 3/4? No: 4/4, 90 bpm, plucked, in D dorian (4 repeats fit the 48 s loop exactly)."""
    bpm = 80
    beat = 60 / bpm
    buf = np.zeros((L, 2))
    mel = [(0, 62), (1, 65), (1.5, 67), (2, 69), (3, 67), (4, 65), (5, 62), (6, 64), (6.5, 65), (7, 62),
           (8, 69), (9, 72), (9.5, 71), (10, 69), (11, 67), (12, 65), (13, 67), (14, 64), (14.5, 62), (15, 62)]
    bass = [(0, 50), (2, 57), (4, 53), (6, 57), (8, 50), (10, 57), (12, 53), (14, 55)]
    for rep in range(int(LOOP / (16 * beat)) + 1):
        base_t = rep * 16 * beat
        if base_t >= LOOP:
            break
        for b, m in mel:
            cadd(buf, base_t + b * beat, pluck(m, 0.9, 0.7, 0.55, int(m + b * 7)), 0.8, -0.3)
        for b, m in bass:
            cadd(buf, base_t + b * beat, pluck(m, 1.2, 0.8, 0.3, int(m + 100 + b)), 0.8, 0.2)
        for b in range(0, 16, 2):   # drone fifth
            cadd(buf, base_t + b * beat, pluck(50 + 7 * ((b // 2) % 2), 0.5, 0.25, 0.3, 500 + b), 0.35, 0.1)
    return bp(buf, 250, 3800, 2)   # played through a small shelf radio


def build():
    # LOOP/(16*beat) = 48 / 10.67 = 4.5 -> cut to fit; the half repeat is hidden under the chatter
    chat = np.zeros((L, 2))
    for i in range(8):
        tk = talker(300 + i, LOOP, [115, 210, 135, 190, 120, 230, 150, 175][i], 1.0)
        pos = [-0.85, -0.5, -0.2, 0.15, 0.45, 0.7, 0.95, -0.05][i]
        chat += pan(tk, pos) * (0.7 + 0.3 * R.random())
    # chatter swells and settles (3 swells per loop)
    swell = 0.88 + 0.12 * np.sin(TAU * 3 * np.arange(L) / L)
    chat = lp(chat, 4200, 2) * swell[:, None]
    chat = chat * 0.5
    # room tone: warm low air + fridge hum + faint kitchen fan
    room = np.stack([fft_noise(L, 50, 500, 71, slope=-3) * 0.06, fft_noise(L, 50, 500, 72, slope=-3) * 0.06], axis=1)
    hum = 0.012 * np.sin(TAU * 60 * np.arange(L) / SR) + 0.006 * np.sin(TAU * 120 * np.arange(L) / SR)
    x = chat + room + hum[:, None]
    # espresso machine area: right-back. grinder + steam, a few times per loop
    for t0, which in ((3.5, "g"), (6.2, "s"), (17.0, "g"), (19.8, "s"), (31.0, "g"), (33.5, "s"), (42.0, "s")):
        sig = grinder(2.0 + R.random() * 0.6, int(t0 * 10)) if which == "g" else steam(2.6 + R.random() * 0.8, int(t0 * 10))
        cadd(x, t0, sig, 0.10 if which == "g" else 0.07, 0.65)
    # cups, spoons, saucers around the room
    for k in range(34):
        f = float(R.choice([2300, 2700, 3100, 3600, 4200]))
        cadd(x, R.uniform(0, LOOP), clink(f, float(R.uniform(0.08, 0.25))), float(R.uniform(0.008, 0.03)), float(R.uniform(-0.9, 0.9)))
    for t0 in (10.0, 27.0, 39.0):
        cadd(x, t0, chair(), 0.05, float(R.uniform(-0.8, 0.8)))
    cadd(x, 14.0, till(), 0.055, 0.35)
    cadd(x, 37.0, till(), 0.05, 0.35)
    # tavern lute on a shelf radio, left-front, very quiet
    cadd(x, 0.0, lute_tune(), 0.045, -0.45) if False else None
    lt = lute_tune()
    x += lt * 0.05
    # warm small room reverb, wrapped
    x3 = tile3(x)
    x3 = x3 + reverb(x3, 0.6, 0.012, 4500) * 0.9
    x = mid(hp(x3, 35, 2))
    x = x * 10 ** ((-26 - lufs(x)) / 20)
    x = limiter(x, -3.0, wrap=True)
    step = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
    print("  cafe LUFS", round(lufs(x), 1), "peak", round(20 * np.log10(np.abs(x).max()), 1), "seam", round(np.max(np.abs(x[0] - x[-1])) / step, 2), "x")
    return x


if __name__ == "__main__":
    write_ogg(os.path.join(OUT, "amb_cafe_interior.ogg"), build(), 6)
