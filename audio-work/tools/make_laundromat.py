"""Harbor Coin Laundry interior bed (under Jules's apartment). 40 s seamless loop, stereo.
Washers left, dryers right, buzzing ceiling lights. Playful touches: the dryer clunks fall into a goofy
little beat, one washer goes 'glorp', and a coin rattles down the change machine once per loop.
Run: python3 make_laundromat.py -> ../ambience/amb_laundromat_interior.ogg  (original, made by MELON DIABLO)"""
import os
import numpy as np
from synthlib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ambience")
L = int(40.0 * SR)
n_ = np.arange(L)
t = n_ / SR


def cyc(k, ph=0.0):
    return np.sin(TAU * k * n_ / L + ph)


def cadd(buf, t0, sig, gain=1.0, p=0.0):
    s = pan(sig, p) if sig.ndim == 1 else sig
    idx = (int(t0 * SR) + np.arange(len(s))) % L
    buf[idx] += s * gain


def clunk(seed, f=None):
    r = np.random.default_rng(seed)
    n = int(0.25 * SR)
    tt = tarr(n)
    f = f or r.uniform(1800, 3200)
    y = np.sin(TAU * 140 * tt) * np.exp(-tt / 0.03) * 0.8          # thud on the drum
    y += np.sin(TAU * f * tt) * np.exp(-tt / 0.05) * 0.35          # zipper/button 'tink'
    y += np.sin(TAU * f * 1.51 * tt) * np.exp(-tt / 0.03) * 0.2
    return y


def glorp():
    n = int(0.5 * SR)
    tt = tarr(n)
    f = 180 + 260 * (tt / 0.5) ** 0.6 * (1 + 0.2 * np.sin(TAU * 18 * tt))
    y = np.sin(np.cumsum(TAU * f / SR)) * np.sin(np.pi * tt / 0.5) ** 1.5
    return lp(y, 1200, 2)


def coins():
    out = np.zeros(int(1.2 * SR))
    r = np.random.default_rng(3)
    tt0 = 0.0
    for i in range(9):
        tt0 += 0.04 + 0.11 * np.exp(-i / 3) * r.uniform(0.6, 1.0)
        k = int(0.08 * SR)
        tt = tarr(k)
        f = r.uniform(3500, 6000)
        s = (np.sin(TAU * f * tt) + 0.6 * np.sin(TAU * f * 1.37 * tt)) * np.exp(-tt / 0.02) * (0.9 ** i)
        i0 = int(tt0 * SR)
        out[i0:i0 + k] += s[: len(out) - i0]
    return out


chans = []
for c in range(2):
    s = 500 + c
    room = fft_noise(L, 40, 400, s, slope=-3) * 0.12
    hum = 0.03 * np.sin(TAU * 120 * t + c) + 0.012 * np.sin(TAU * 240 * t) + 0.006 * np.sin(TAU * 360 * t + 1)
    buzz = fft_noise(L, 2000, 6000, s + 2, slope=-3) * 0.006 * (0.7 + 0.3 * cyc(20, c))
    # washers (left): swishy agitation, 0.6 Hz back-and-forth (24 cycles per loop)
    wash = fft_noise(L, 150, 1500, s + 4, slope=-4) * np.clip(0.4 + 0.6 * cyc(24, 0.0), 0, 1) ** 2 * 0.5
    motor = 0.02 * np.sin(TAU * 310 * t) * np.clip(cyc(24, 0.0), 0, 1)
    # dryers (right): low tumbling rumble at ~0.75 Hz (30 per loop)
    tumble = fft_noise(L, 60, 700, s + 6, slope=-4) * (0.6 + 0.4 * cyc(30, 1.0)) * 0.55
    wl, wr = (1.0, 0.45) if c == 0 else (0.45, 1.0)
    chans.append(room + hum + buzz + (wash + motor) * wl + tumble * wr)
x = np.stack(chans, axis=1)
# dryer clunks: on a loose 'boom-tink, boom-boom-tink' beat (period = one drum turn, 30 per loop)
turn = 40.0 / 30
r = np.random.default_rng(9)
for k in range(30):
    if r.random() < 0.7:
        cadd(x, k * turn + 0.05 * r.random(), clunk(k), 0.10 * r.uniform(0.6, 1.0), 0.55)
    if k % 2 == 1 and r.random() < 0.6:
        cadd(x, k * turn + turn / 2, clunk(100 + k, 2600), 0.07, 0.6)
cadd(x, 13.0, glorp(), 0.05, -0.6)
cadd(x, 31.5, glorp(), 0.04, -0.5)
cadd(x, 22.0, coins(), 0.05, 0.25)
x = mid(hp(tile3(x) + reverb(tile3(x), 0.7, 0.01, 5000) * 0.8, 30, 2))   # small tiled room (wraps at the loop point)

x = x * 10 ** ((-26 - lufs(x)) / 20)
x = limiter(x, -3.0, wrap=True)
print("  laundromat LUFS", round(lufs(x), 1))
write_ogg(os.path.join(OUT, "amb_laundromat_interior.ogg"), x, 6)
