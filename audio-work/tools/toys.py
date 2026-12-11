"""Cartoon/orchestra-toy instrument kit for the playful stings (all synthesized, original)."""
import numpy as np
from synthlib import *
from make_block_theme import pluck, brass, flute, tuba, woodblock
from music_core import render_oneshot


def marimba(m, dur=0.6, vel=0.8):
    f = float(mtof(m))
    n = int(dur * SR)
    t = tarr(n)
    y = np.sin(TAU * f * t) * np.exp(-t / 0.22) + 0.35 * np.sin(TAU * f * 3.99 * t) * np.exp(-t / 0.05) + 0.1 * np.sin(TAU * f * 9.8 * t) * np.exp(-t / 0.02)
    y *= np.minimum(t / 0.001, 1)
    y[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return y * vel


def kazoo(m, gate, vel=0.7):
    f = float(mtof(m))
    env = adsr(gate, 0.01, 0.1, 0.9, 0.04)
    n = len(env)
    t = tarr(n)
    vib = 1 + 0.01 * np.sin(TAU * 6 * t)
    y = saw(f * vib, n) + 0.5 * square(f * vib, n, 0.3)
    y = bp(y, 600, 3200, 2) * 2 + 0.3 * hp(noise(n, int(m)), 2500) * 0.3     # nasal buzz
    return y * env * vel


def muted_trombone(m, gate, vel=0.8, wah=True, slide_to=None):
    f0 = float(mtof(m))
    env = adsr(gate, 0.03, 0.2, 0.8, 0.12)
    n = len(env)
    t = tarr(n)
    fr = f0 if slide_to is None else f0 * (float(mtof(slide_to)) / f0) ** np.clip(t / gate, 0, 1)
    vib = 1 + 0.008 * np.sin(TAU * 5.5 * t) * np.minimum(t / 0.3, 1)
    y = saw(fr * vib, n) + 0.3 * square(fr * vib, n, 0.5)
    cut = 450 + 1500 * (0.5 - 0.5 * np.cos(TAU * np.minimum(t / max(gate, 0.1), 1))) if wah else 900
    y = tv_lowpass(y, cut, 2.2, 64, 2)
    return y * env * vel


def slide_whistle(f0, f1, dur, vel=0.5, wob=True):
    n = int(dur * SR)
    t = tarr(n)
    f = f0 * (f1 / f0) ** (t / dur)
    if wob:
        f = f * (1 + 0.015 * np.sin(TAU * 7 * t))
    y = np.sin(np.cumsum(TAU * f / SR)) + 0.1 * np.sin(np.cumsum(TAU * 2 * f / SR))
    env = np.minimum(t / 0.02, 1) * np.minimum((dur - t) / 0.04, 1)
    return y * env * vel


def timpani(f=110, dur=1.0, vel=0.9):
    n = int(dur * SR)
    t = tarr(n)
    fr = f * (1 + 0.35 * np.exp(-t / 0.03))
    y = np.sin(np.cumsum(TAU * fr / SR)) * np.exp(-t / 0.35)
    y += 0.4 * np.sin(np.cumsum(TAU * fr * 1.5 / SR)) * np.exp(-t / 0.15)
    y += 0.25 * lp(noise(n, 61), 800, 2) * np.exp(-t / 0.02)
    return y * vel


def cymbal(dur=1.6, vel=0.5, tc=0.45, lo=5500):
    n = int(dur * SR)
    t = tarr(n)
    y = hp(noise(n, 77), lo, 2) * np.exp(-t / tc) * np.minimum(t / 0.002, 1)
    return y * vel


def triangle(f=3500, dur=1.5, vel=0.5):
    n = int(dur * SR)
    t = tarr(n)
    y = (np.sin(TAU * f * t) + 0.5 * np.sin(TAU * f * 2.7 * t) + 0.3 * np.sin(TAU * f * 4.1 * t)) * np.exp(-t / 0.6) * np.minimum(t / 0.0006, 1)
    return y * vel


def snare_roll(dur=0.6, v0=0.2, v1=0.9, seed=1):
    out = np.zeros(int((dur + 0.3) * SR))
    t = 0.0
    k = 0
    while t < dur:
        s = snare(0.12, 220, 0.04, v0 + (v1 - v0) * (t / dur), 6500, seed + k)
        i = int(t * SR)
        out[i:i + len(s)] += s[: len(out) - i]
        t += 0.055 - 0.02 * (t / dur)
        k += 1
    return out


def boing(f0=260, dur=0.6, vel=0.7):
    n = int(dur * SR)
    t = tarr(n)
    f = f0 * (1 + 0.7 * np.sin(TAU * 9 * t) * np.exp(-t / 0.15)) * (1 + 0.4 * np.exp(-t / 0.08))
    y = np.sin(np.cumsum(TAU * f / SR)) + 0.3 * np.sin(np.cumsum(TAU * 2 * f / SR))
    return y * np.exp(-t / 0.22) * np.minimum(t / 0.002, 1) * vel


def whoosh(dur=0.25, f0=500, f1=3500, vel=0.6, seed=3):
    n = int(dur * SR)
    t = tarr(n)
    x = noise(n, seed)
    fc = f0 * (f1 / f0) ** (t / dur)
    y = tv_lowpass(x, fc, 1.2, 64, 2) - tv_lowpass(x, fc * 0.4, 1.0, 64, 2)
    return y * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * vel


def harp_gliss(notes, step=0.05, vel=0.5, seed=0):
    out = np.zeros((int((len(notes) * step + 1.6) * SR),))
    for k, m in enumerate(notes):
        p = pluck(m, 1.4, vel, 0.7, seed + k)
        i = int(k * step * SR)
        out[i:i + len(p)] += p[: len(out) - i]
    return out


def put(parts, t, sig, g=1.0):
    parts.append((t, sig, g))


def finish(x, long_lufs=-18.0, ceil=-2.0, short_peak=-8.0, tail_db=-40, fade_out=0.15, mode="auto"):
    """Trim silent tail, then loudness-match (>=0.8 s: LUFS, else: peak), limit."""
    x = hp(to_stereo(x) if x.ndim == 1 else x, 35, 1)
    a = np.max(np.abs(x), axis=1)
    idx = np.where(a > a.max() * 10 ** (tail_db / 20))[0]
    x = x[: min(len(x), idx[-1] + int(0.06 * SR))]
    x = fade(x, 0.0008, min(fade_out, 0.3 * len(x) / SR))
    if mode == "auto" and len(x) / SR >= 0.8:
        x = master(x, long_lufs, ceil, passes=3)
    else:
        x = peak_norm(x, short_peak)
    return x
