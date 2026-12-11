"""Harbor End block theme: a playful, bouncy, slightly ridiculous loop (Fable-style mock-heroic).
Plucked strings, a tuba-ish 'oom-pah' bass, a whistly flute tune, glockenspiel, woodblock,
and a little brass 'ta-da!' at the end of each 8 bars. 112 BPM, F major, 16 bars, seamless loop.
Run: python3 make_block_theme.py  ->  ../music/harbor_end_jaunt.ogg   (original, made by MELON DIABLO)"""
import os
import numpy as np
from scipy.signal import lfilter
from synthlib import *
from music_core import Track, finalize, humanize

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music")


def pluck(m, dur=0.6, vel=0.8, bright=0.5, seed=0):
    """Karplus-Strong plucked string (pizzicato)."""
    f = float(mtof(m))
    N = max(int(SR / f), 2)
    n = int(dur * SR)
    exc = np.zeros(n)
    r = np.random.default_rng(seed)
    burst = r.uniform(-1, 1, N)
    burst = lp(burst, 1500 + 6000 * bright, 1)
    exc[:N] = burst
    g = 0.996 - 0.02 * (1 - bright)
    a = np.zeros(N + 2); a[0] = 1; a[N] = -g * 0.5; a[N + 1] = -g * 0.5
    y = lfilter([1.0], a, exc)
    y *= np.exp(-tarr(n) / (0.25 + 0.2 * bright))
    y[-200:] *= np.linspace(1, 0, 200)
    return y * vel


def tuba(m, gate, vel=0.8):
    f = float(mtof(m))
    env = adsr(gate, 0.02, 0.15, 0.6, 0.08)
    n = len(env)
    t = tarr(n)
    y = saw(f, n) * 0.6 + square(f, n, 0.5) * 0.3 + np.sin(TAU * f * t) * 0.6
    y = tv_lowpass(y, 300 + 900 * vel * np.minimum(t / 0.04, 1) * np.exp(-t / 0.2), 1.0, 64)
    return sat(y, 1.3) * env * vel


def flute(m, gate, vel=0.7):
    f = float(mtof(m))
    env = adsr(gate, 0.03, 0.2, 0.8, 0.09)
    n = len(env)
    t = tarr(n)
    vib = 1 + 0.006 * np.sin(TAU * 5.5 * t) * np.minimum(t / 0.25, 1)
    ph = np.cumsum(TAU * f * vib / SR)
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = bp(noise(n, int(m * 7)), f, min(f * 4, 15000), 1) * 0.08
    # little upward 'scoop' into each note: cheeky
    y = y * env + breath * env
    return y * vel


def brass(m, gate, vel=0.8):
    f = float(mtof(m))
    env = adsr(gate, 0.03, 0.2, 0.75, 0.15)
    n = len(env)
    t = tarr(n)
    y = sum(saw(f * 2 ** (c / 1200), n) for c in (-6, 0, 6)) / 3
    y = tv_lowpass(y, 500 + 3500 * vel * np.minimum(t / 0.06, 1) * (0.6 + 0.4 * np.exp(-t / 0.3)), 0.9, 64)
    return y * env * vel


def woodblock(f=1100, gain=1.0):
    n = int(0.08 * SR)
    t = tarr(n)
    return (np.sin(TAU * f * t) + 0.5 * np.sin(TAU * f * 2.7 * t)) * np.exp(-t / 0.012) * gain


def main():
    T = Track("harbor_end_jaunt", 112, 16, seed=12)
    r = T.r
    CH = {"F": (41, [53, 57, 60]), "Dm": (38, [50, 53, 57]), "Bb": (34, [50, 53, 58]), "C": (36, [48, 52, 55]),
          "Am": (33, [48, 52, 57]), "Gm": (43, [50, 55, 58]), "G7": (43, [50, 53, 59]), "C7": (36, [46, 52, 55])}
    prog = [["F"], ["Dm"], ["Bb"], ["C"], ["F"], ["Am"], ["Bb", "C"], ["F"],
            ["Bb"], ["F"], ["Gm"], ["C"], ["Dm"], ["Bb"], ["G7"], ["C7"]]
    mel = [
        [(0, 72, 2), (2, 77, 2), (4, 81, 4), (10, 79, 2), (12, 77, 2)],
        [(0, 74, 2), (2, 77, 2), (4, 81, 2), (6, 86, 4), (12, 84, 4)],
        [(0, 82, 3), (4, 81, 1), (5, 79, 1), (6, 77, 4), (12, 74, 2), (14, 77, 2)],
        [(0, 79, 6), (8, 72, 2), (10, 74, 2), (12, 76, 2), (14, 79, 2)],
        [(0, 81, 2), (2, 79, 2), (4, 81, 2), (6, 84, 6), (12, 81, 4)],
        [(0, 76, 2), (2, 81, 2), (4, 84, 4), (8, 88, 2), (10, 84, 2), (12, 81, 4)],
        [(0, 82, 2), (2, 86, 2), (4, 82, 2), (8, 79, 2), (10, 84, 2), (12, 79, 2)],
        [(0, 77, 4), (6, 72, 1), (8, 77, 4)],
        [(0, 74, 2), (4, 74, 2), (6, 77, 2), (8, 82, 6)],
        [(0, 81, 2), (2, 77, 2), (4, 72, 4), (10, 77, 2), (12, 81, 4)],
        [(0, 79, 2), (2, 82, 2), (4, 86, 2), (6, 82, 2), (8, 79, 4), (14, 74, 2)],
        [(0, 76, 8), (12, 72, 2), (14, 74, 2)],
        [(0, 77, 2), (2, 74, 2), (4, 77, 2), (6, 81, 2), (8, 86, 6)],
        [(0, 84, 2), (2, 82, 2), (4, 81, 2), (6, 79, 2), (8, 77, 4)],
        [(0, 79, 2), (2, 83, 2), (4, 86, 4), (10, 83, 2), (12, 79, 4)],
        [(0, 82, 2), (2, 79, 2), (4, 76, 2), (6, 72, 2)],
    ]
    for b in range(16):
        chords = prog[b]
        for half, name in enumerate(chords):
            root, tri_ = CH[name]
            span = 16 // len(chords)
            s0 = half * span
            # oom-pah: tuba on the beat (root, then fifth), pizz chords on the off-beats
            for k, st in enumerate(range(s0, s0 + span, 8)):
                m = root if k % 2 == 0 else root + 7 - (12 if root + 7 > 45 else 0)
                T.layer("bass").add(T.t(b, st) + humanize(r, 4), tuba(m, T.step * 2.5, 0.85), 0.0)
            for st in range(s0 + 4, s0 + span, 8):
                for i, m in enumerate(tri_):
                    T.layer("pizz").add(T.t(b, st) + i * 0.006 + humanize(r, 4), pluck(m + 12, 0.5, 0.55, 0.45, b * 31 + st + i), (i - 1) * 0.5)
            for st in range(s0 + 2, s0 + span, 4):  # light off-beat plucks (bounce)
                T.layer("pizz").add(T.t(b, st), pluck(tri_[(st // 4) % 3] + 24, 0.3, 0.25, 0.6, 900 + b * 7 + st), 0.35)
        # melody: flute; glockenspiel doubles it in the second half
        for st, m, ln in mel[b]:
            tt = T.t(b, st) + humanize(r, 6)
            T.layer("flute").add(tt, flute(m, ln * T.step * 0.88, 0.7), -0.1)
            if b >= 8:
                T.layer("glock").add(tt, bell(float(mtof(m + 12)), 1.2, 0.35, 0.4, 0.5), 0.3)
        # percussion: woodblock 'clip-clop' (knightly horse joke) + soft kick on 1, shaker 8ths
        for st in (0, 3, 8, 11) if b % 2 == 0 else (0, 3, 8, 10, 12):
            T.layer("perc").add(T.t(b, st), woodblock(1250 if st % 8 == 0 else 950, 0.5), -0.3 if st % 8 == 0 else 0.3)
        T.layer("perc").add(T.t(b, 0), kick(0.35, 110, 55, 0.08, 0.15, 0.1, 0.6), 0.0)
        for st in range(0, 16, 2):
            T.layer("shaker").add(T.t(b, st), hat(0.06, 0.02, 0.4 if st % 4 == 2 else 0.25, seed=st + b * 3, lo=5000), 0.2)
    # mock-heroic brass "ta-da!" at the end of each 8-bar phrase (bars 8 and 16)
    for b, root in ((7, 65), (15, 60)):
        for st, iv, ln in ((10, 0, 1), (11, 0, 1), (12, 7, 4)):
            for add in (0, 4, 7):
                T.layer("brass").add(T.t(b, st), brass(root + iv + add - 12, ln * T.step * 0.9, 0.8), (add - 3) * 0.1)
        T.layer("perc").add(T.t(b, 12), hat(0.6, 0.18, 0.22, seed=4242, lo=4000), 0.4)  # cymbal-ish splash
    mixes = {"bass": dict(lvl=-24), "pizz": dict(lvl=-25, rev=0.2), "flute": dict(lvl=-22, rev=0.3, dly=0.08),
             "glock": dict(lvl=-31, rev=0.35), "perc": dict(lvl=-27, rev=0.12), "shaker": dict(lvl=-38),
             "brass": dict(lvl=-33, rev=0.3)}
    x = T.render(mixes, dly_time=T.step * 3, dly_fb=0.25, rev=(1.8, 0.015, 6000), wobble=False)
    x = finalize(x, "harbor_end_jaunt", -14.0, saturation=1.1)
    write_ogg(os.path.join(OUT, "harbor_end_jaunt.ogg"), x, 6)


if __name__ == "__main__":
    main()
