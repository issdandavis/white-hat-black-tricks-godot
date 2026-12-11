"""voicelib: a tiny formant-syllable voice synth ("Sims / Animal Crossing"-style babble). Nothing is sampled: every
sound is a buzzing glottal pulse run through vowel resonators, with little noise bursts for consonants.
Each character is a Voice(...) parameter set (pitch, speed, vocal-tract size, vibrato, growl, nasal, wiggle...)."""
import numpy as np
from scipy.signal import lfilter
from synthlib import SR, hp, lp, bp

VOWELS = {  # F1, F2, F3 (Hz, adult male-ish; Voice.formant scales them)
    "a": (730, 1090, 2440), "e": (530, 1840, 2480), "i": (300, 2290, 3010), "o": (570, 840, 2410),
    "u": (320, 870, 2240), "ae": (660, 1720, 2410), "uh": (640, 1190, 2390), "ee": (270, 2200, 2900),
    "ow": (500, 1000, 2300), "m": (270, 1250, 2300),
}


class Voice:
    def __init__(self, f0=140, rate=6.0, formant=1.0, jitter_st=1.5, quant=1, vib=0.0, vib_hz=5.5, growl=0.0,
                 nasal=0.0, breath=0.05, stacc=1.0, vowels=("a", "e", "o", "uh", "i", "u"), plos=0.35, fric=0.2,
                 nas_on=0.15, end_drop=3.0, arc=0.0, lilt=0.0, accent_every=0, accent=1.25, glide=0.0,
                 hold_last=1.0, drive=0.0, bright=1.0, seed=0, desc=""):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})


def _res(x, f, bw):
    r = np.exp(-np.pi * bw / SR)
    return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r], x)


def _source(P, f0t, rng, growl, n):
    ph = np.cumsum(f0t / SR)
    p = ph % 1.0
    oq = 0.4
    g = np.where(p < oq, np.sin(np.pi * p / oq) ** 2, 0.0)
    g = g - g.mean()
    g += P.breath * rng.standard_normal(n) * 0.4
    if growl > 0:
        fg = 38 + 18 * rng.random()
        g *= 1 - growl * (0.5 + 0.5 * np.sin(2 * np.pi * fg * np.arange(n) / SR + rng.random() * 6))
        g += growl * 0.25 * rng.standard_normal(n) * np.abs(g)
    return g


def syllable(P, rng, vowel, f0a, f0b, dur, onset="none", accent=1.0, growl=None, hold=False):
    """One syllable. f0a->f0b pitch glide in Hz. Returns mono float array."""
    n = max(int(dur * SR), 64)
    t = np.arange(n) / SR
    f0t = np.linspace(f0a, f0b, n) * (1 + 0.004 * rng.standard_normal())
    if P.vib > 0:
        env_v = np.clip((t - 0.06) / 0.12, 0, 1)
        f0t = f0t * 2 ** (P.vib * env_v * np.sin(2 * np.pi * P.vib_hz * t + rng.random() * 6) / 12)
    f0t = f0t * (1 + 0.006 * np.cumsum(rng.standard_normal(n)) / np.sqrt(n))  # slow drift for life
    g = _source(P, f0t, rng, P.growl if growl is None else growl, n)
    F = VOWELS[vowel]
    sc = P.formant
    y = (_res(g, F[0] * sc, 90) * 1.0 + _res(g, F[1] * sc, 120) * 0.75 * P.bright + _res(g, F[2] * sc, 180) * 0.35 * P.bright)
    if P.nasal > 0:
        y = y * (1 - 0.4 * P.nasal) + _res(g, 1000, 60) * 0.9 * P.nasal + _res(g, 260, 50) * 0.8 * P.nasal
    # onset consonant
    nc = 0
    if onset in ("p", "t", "k"):
        nc = int(0.016 * SR)
        lo = {"p": 600, "t": 3500, "k": 1800}[onset]
        c = hp(rng.standard_normal(nc), lo) * np.exp(-np.arange(nc) / (nc * 0.35)) * 1.1
        y = np.concatenate([np.zeros(int(0.012 * SR)), y])
        y[int(0.012 * SR): int(0.012 * SR) + nc] += c * 0.5
        n_extra = int(0.012 * SR)
    elif onset in ("s", "sh", "f"):
        nc = int(0.05 * SR)
        lo = {"s": 5200, "sh": 2800, "f": 3500}[onset]
        c = hp(rng.standard_normal(nc), lo) * np.sin(np.pi * np.arange(nc) / nc) ** 1.5 * 0.33
        y = np.concatenate([c, y * 1.0])
        y[nc:] *= 1.0
        n_extra = 0
    elif onset in ("m", "n"):
        nn = int(0.05 * SR)
        gm = _source(P, np.full(nn, f0a), rng, 0.0, nn)
        c = (_res(gm, 270, 60) * 0.9 + _res(gm, 1200, 200) * 0.2) * np.linspace(0.5, 1, nn)
        y = np.concatenate([c, y])
        n_extra = 0
    elif onset in ("l", "w", "y"):
        ng = int(0.05 * SR)
        F0v = {"l": (360, 1300, 2600), "w": (300, 700, 2200), "y": (280, 2100, 3000)}[onset]
        gseg = g[:ng] if len(g) >= ng else np.pad(g, (0, ng - len(g)))
        cons = _res(gseg, F0v[0] * sc, 90) + _res(gseg, F0v[1] * sc, 120) * 0.75 + _res(gseg, F0v[2] * sc, 180) * 0.3
        w = np.linspace(0, 1, ng)
        y[:ng] = cons * (1 - w) + y[:ng] * w
        n_extra = 0
    else:
        n_extra = 0
    m = len(y)
    a = int(rng.uniform(0.008, 0.016) * SR)
    r = int(min(0.04, dur * 0.35) * SR)
    env = np.ones(m)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r) ** 1.5
    # gentle body: swell in the middle, as real syllables do
    env *= 0.8 + 0.2 * np.sin(np.pi * np.linspace(0, 1, m))
    if P.stacc < 1.0:   # staccato: end the voiced part early with a quick fade
        cut = int(m * (0.35 + 0.65 * P.stacc))
        f = min(int(0.012 * SR), max(m - cut, 1))
        env[cut:] = 0.0
        env[max(cut - f, 0):cut] *= np.linspace(1, 0, min(f, cut))
    y = y * env * accent
    if P.drive > 0:
        y = np.tanh(y * (1 + 3 * P.drive)) / (1 + 0.5 * P.drive)
    return y


def _pitch_st(P, st):
    st = st
    if P.quant:
        st = np.round(st)
    return P.f0 * 2 ** (st / 12)


def line(P, rng, n_syl, kind="statement", extra_pause=()):
    """A babble line: kind in statement | question | exclaim | tease | short."""
    pieces, times = [], 0.0
    words, rem = [], n_syl
    while rem > 0:
        w = int(min(rem, rng.choice([1, 2, 2, 3])))
        words.append(w)
        rem -= w
    total = n_syl
    k = 0
    out = []
    pos = 0
    avg = 1.0 / P.rate
    for wi, w in enumerate(words):
        for j in range(w):
            u = k / max(total - 1, 1)
            # contour in semitones
            if kind == "question":
                c = 0.5 * np.sin(np.pi * u) + 4.0 * max(0, (u - 0.7) / 0.3) ** 1.5
            elif kind == "exclaim":
                c = 3.0 * np.sin(np.pi * min(u * 1.2, 1)) + 2.0 - 3.0 * u ** 3
            elif kind == "tease":
                c = 1.5 * np.sin(2 * np.pi * u) + 3.0 * u
            else:
                c = 1.0 + 1.5 * np.sin(np.pi * u) - P.end_drop * u ** 2
            c += P.arc * np.sin(np.pi * u) + P.lilt * (1 if k % 2 == 0 else -1)
            c += rng.normal(0, P.jitter_st)
            last = k == total - 1
            d = avg * rng.uniform(0.7, 1.35)
            if last and P.hold_last > 1:
                d *= P.hold_last
            f_a = _pitch_st(P, c)
            drift = (P.glide if P.glide else (-1.0 if last else rng.normal(0, 0.6)))
            if kind == "question" and last:
                drift = 3.0
            f_b = f_a * 2 ** (drift / 12)
            vowel = P.vowels[int(rng.integers(0, len(P.vowels)))]
            ons = "none"
            r = rng.random()
            if r < P.plos:
                ons = rng.choice(["p", "t", "k"])
            elif r < P.plos + P.fric:
                ons = rng.choice(["s", "sh", "f"])
            elif r < P.plos + P.fric + P.nas_on:
                ons = rng.choice(["m", "n", "l", "w", "y"])
            acc = P.accent if (P.accent_every and k % P.accent_every == 0) else 1.0
            out.append(syllable(P, rng, vowel, f_a, f_b, d, ons, acc))
            k += 1
        # gap between "words"
        gap = rng.uniform(0.02, 0.07) * (1.6 if wi in extra_pause else 1.0)
        out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


# ------------------------------------------------------------------ barks
def _one(P, rng, vowel, st0, st1, dur, onset="none", accent=1.0, growl=None, breath=None):
    f_a, f_b = _pitch_st_raw(P, st0), _pitch_st_raw(P, st1)
    if breath is not None:
        old = P.breath
        P.breath = breath
        y = syllable(P, rng, vowel, f_a, f_b, dur, onset, accent, growl)
        P.breath = old
        return y
    return syllable(P, rng, vowel, f_a, f_b, dur, onset, accent, growl)


def _pitch_st_raw(P, st):
    return P.f0 * 2 ** (st / 12)


def bark_happy(P, rng, v=0):
    if v == 0:   # "ya-HAY!"
        s = [_one(P, rng, "a", 2, 5, 0.11, "y"), _one(P, rng, "e", 7, 9, 0.2, "none", 1.2)]
    else:        # "wa-hoo-hoo!"
        s = [_one(P, rng, "a", 3, 6, 0.1, "w"), _one(P, rng, "u", 7, 10, 0.12, "none", 1.1), _one(P, rng, "u", 9, 12, 0.22, "none", 1.25)]
    return np.concatenate([x for y in s for x in (y, np.zeros(int(0.03 * SR)))])


def bark_surprised(P, rng, v=0):
    if v == 0:   # "oh!"
        return _one(P, rng, "o", 1, 9, 0.26, "none", 1.25, breath=0.1)
    # "uh-OH!" (down, then up and sharp)
    return np.concatenate([_one(P, rng, "uh", 3, 1, 0.1), np.zeros(int(0.05 * SR)), _one(P, rng, "o", 4, 10, 0.3, "none", 1.3)])


def bark_annoyed(P, rng, v=0):
    if v == 0:   # "ugh"
        return _one(P, rng, "uh", 0, -6, 0.45, "none", 1.1, growl=min(0.9, P.growl + 0.4))
    # "tch... hmph"
    tch = hp(rng.standard_normal(int(0.03 * SR)), 2500) * np.exp(-np.arange(int(0.03 * SR)) / (0.008 * SR)) * 0.9
    hm = _one(P, rng, "m", 0, -3, 0.32, "none", 1.0, breath=0.12)
    br = hp(rng.standard_normal(int(0.1 * SR)), 1800) * np.sin(np.pi * np.arange(int(0.1 * SR)) / int(0.1 * SR)) * 0.3
    return np.concatenate([tch, np.zeros(int(0.12 * SR)), br, hm])


def bark_laugh(P, rng, v=0):
    parts = []
    if v == 0:   # "ha ha ha ha ha"
        n, per, st0, dec, vow = int(rng.integers(5, 8)), 0.15, 3.0, 0.8, "a"
    else:        # shorter "heh heh heh"
        n, per, st0, dec, vow = int(rng.integers(3, 5)), 0.2, 1.0, 0.6, "e"
    amp = 1.0
    for i in range(n):
        d = per * rng.uniform(0.85, 1.1)
        y = _one(P, rng, vow, st0 - i * dec, st0 - i * dec - 1.0, d * 0.75, "none", amp, breath=0.15)
        h = hp(rng.standard_normal(int(0.02 * SR)), 1500) * 0.25
        y = np.concatenate([h, y])
        y = np.concatenate([y, np.zeros(max(int(d * 0.35 * SR), 1))])
        parts.append(y)
        amp *= 0.9
    return np.concatenate(parts)


def bark_hmm(P, rng, v=0):
    if v == 0:   # "hm-HM?" rising question
        return np.concatenate([_one(P, rng, "m", -1, -2, 0.22, "none", 1.0, breath=0.08), np.zeros(int(0.06 * SR)),
                               _one(P, rng, "m", 1, 5, 0.38, "none", 1.1, breath=0.08)])
    # "hmmmm" thinking: slow wobble
    return _one(P, rng, "m", 2, -1, 0.75, "none", 1.0, breath=0.06)


BARKS = {"happy": bark_happy, "surprised": bark_surprised, "annoyed": bark_annoyed, "laugh": bark_laugh, "hmm": bark_hmm}
