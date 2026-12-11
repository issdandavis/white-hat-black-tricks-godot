"""Last-bus stop set (Cafe Row stop), playful version. Run: python3 make_bus_stop.py
 -> ../sfx/bus/bus_idle_loop.ogg      seamless engine idle (has mid-range rumble so laptop speakers can hear it)
 -> ../sfx/bus/bus_arrive.ogg         pull in + comic 'toot-toot' + mock-heroic 'da-da-DAAA!' stop chime + 'PSSHHT' brakes + doors open
 -> ../sfx/bus/bus_depart.ogg         doors close + two-note chime + engine revs + drives off
All original, made by MELON DIABLO for Issac Davis."""
import os
import numpy as np
from synthlib import *
from make_block_theme import brass

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx", "bus")


def engine(rate_hz, n, seed=1, rough=1.0):
    """Diesel: a pulse each firing, rate can change over time (array). Mid harmonics for small speakers."""
    rate = np.broadcast_to(np.asarray(rate_hz, float), (n,))
    ph = np.cumsum(rate / SR)
    r = np.random.default_rng(seed)
    pulses = np.zeros(n)
    idx = np.where(np.diff(np.floor(ph)) > 0)[0]
    pulses[idx] = 1.0 + 0.25 * rough * r.standard_normal(len(idx))
    body = bp(pulses, 40, 140, 2) * 4 + bp(pulses, 140, 600, 2) * 2.2 + bp(pulses, 600, 2200, 2) * 0.5
    clatter = hp(noise(n, seed + 3), 1500) * 0.04 * rough
    fan = bp(noise(n, seed + 5), 200, 1200, 1) * 0.08
    return body + clatter + fan


def air_hiss(dur, tc=0.25, lo=2500, hi=11000, seed=7, attack=0.004):
    n = int(dur * SR)
    t = tarr(n)
    return bp(noise(n, seed), lo, hi, 2) * np.exp(-t / tc) * np.minimum(t / attack, 1)


def door_thunk(seed=1):
    n = int(0.3 * SR)
    t = tarr(n)
    return np.sin(TAU * 95 * t) * np.exp(-t / 0.05) + 0.4 * bp(noise(n, seed), 300, 2000, 2) * np.exp(-t / 0.03)


def honk(dur=0.18):
    n = int(dur * SR)
    t = tarr(n)
    y = square(349, n, 0.45) * 0.5 + square(440, n, 0.45) * 0.5   # cheap two-tone car-horn chord
    y = lp(y, 2500, 2) * np.minimum(t / 0.01, 1) * np.minimum((dur - t) / 0.02, 1)
    return y


def place(buf, t0, sig, gain=1.0, p=0.0):
    s = pan(sig, p) if sig.ndim == 1 else sig
    i = int(t0 * SR)
    k = min(len(s), len(buf) - i)
    buf[i:i + k] += s[:k] * gain


def idle_loop():
    L = int(12.0 * SR)
    # whole number of pulses per loop: 28 Hz * 12 s = 336, with a slow periodic wobble (2 cycles per loop)
    rate = 28.0 + 0.6 * np.sin(TAU * 2 * np.arange(L) / L)
    x3 = engine(np.tile(rate, 3), 3 * L, seed=4)
    rattle = np.zeros(3 * L)
    mono = x3[L:2 * L]
    st = np.stack([mono, np.roll(mono, 220)], axis=1)   # slight width
    st = hp(st, 30, 2)
    st = st * 10 ** ((-20 - lufs(st)) / 20)
    jump = np.max(np.abs(st[0] - st[-1]))
    print("  idle seam", round(jump, 4))
    return limiter(st, -3.0, wrap=True)


def arrive():
    dur = 8.5
    n = int(dur * SR)
    out = np.zeros((n, 2))
    t = tarr(n)
    rate = np.interp(t, [0, 2.5, 4.0, dur], [55, 36, 28, 28])
    loud = np.interp(t, [0, 0.6, 3.0, 4.0, dur], [0.0, 1.0, 0.8, 0.6, 0.6])
    pos = np.interp(t, [0, 3.5], [-0.9, 0.0])
    eng = engine(rate, n, seed=9) * loud
    out += np.stack([eng * np.cos((pos + 1) * np.pi / 4), eng * np.sin((pos + 1) * np.pi / 4)], axis=1) * 0.5
    # soft brake squeal (comic little 'eee')
    sq = np.sin(TAU * np.cumsum(np.interp(t[: int(1.2 * SR)], [0, 1.2], [2100, 1700])) / SR)
    sq *= np.sin(np.pi * np.arange(len(sq)) / len(sq)) ** 2 * 0.05
    place(out, 2.6, sq, 1.0, -0.1)
    place(out, 0.9, honk(0.14), 0.25, -0.6)        # toot
    place(out, 1.12, honk(0.22), 0.25, -0.5)       # toot!
    place(out, 4.0, air_hiss(1.3, 0.35, seed=11), 0.5, 0.0)   # PSSHHT
    place(out, 4.0, door_thunk(2), 0.0)
    # mock-heroic stop chime: da-da-DAAA (C, C, G) on a little brass section
    for st, m, ln in ((4.7, 72, 0.12), (4.86, 72, 0.12), (5.02, 79, 0.7)):
        for add in (0, 4, 7):
            place(out, st, brass(m + add - 12, ln, 0.85), 0.35, (add - 3) * 0.12)
    place(out, 5.0, bell(float(mtof(91)), 1.5, 0.5, 0.6), 0.12, 0.3)
    # doors fold open: hiss + thunk
    place(out, 6.0, air_hiss(0.6, 0.2, 1500, 8000, seed=13), 0.35, 0.2)
    place(out, 6.45, door_thunk(5), 0.6, 0.2)
    out = out + reverb(out, 1.0, 0.02, 5000) * 1.5
    return out


def depart():
    dur = 7.5
    n = int(dur * SR)
    out = np.zeros((n, 2))
    t = tarr(n)
    for st, m in ((0.0, 79), (0.2, 72)):        # ding-dong, doors closing
        place(out, st, bell(float(mtof(m)), 1.0, 0.35, 0.5), 0.3, 0.1)
    place(out, 0.5, air_hiss(0.5, 0.15, 1500, 8000, seed=17), 0.35, 0.2)
    place(out, 0.95, door_thunk(8), 0.7, 0.2)
    place(out, 1.4, air_hiss(0.4, 0.1, seed=19), 0.3)   # brake release 'pfft'
    rate = np.interp(t, [0, 1.6, 2.4, 4.5, dur], [28, 28, 52, 64, 60])
    loud = np.interp(t, [0, 1.6, 2.6, 4.5, dur], [0.6, 0.6, 1.0, 0.6, 0.0])
    pos = np.interp(t, [0, 2.0, dur], [0.0, 0.0, 0.95])
    eng = engine(rate, n, seed=21) * loud
    eng = lp(eng, 2500, 1)
    out += np.stack([eng * np.cos((pos + 1) * np.pi / 4), eng * np.sin((pos + 1) * np.pi / 4)], axis=1) * 0.5
    out = out + reverb(out, 1.0, 0.02, 5000) * 1.5
    return out


if __name__ == "__main__":
    write_ogg(os.path.join(OUT, "bus_idle_loop.ogg"), idle_loop(), 6)
    for name, fn in (("bus_arrive", arrive), ("bus_depart", depart)):
        x = fn()
        x = master(x, -18.0, -2.0, passes=3)
        x = fade(x, 0.005, 0.4)
        write_ogg(os.path.join(OUT, name + ".ogg"), x, 6)
