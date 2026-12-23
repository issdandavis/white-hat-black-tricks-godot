"""Ambience beds (seamless loops). Run: python3 gen_ambience.py [harbor_waterfront|campusos_room|campus_quad_day]
Noise is shaped in the frequency domain (circular) and all modulators use whole cycles per loop,
so the loop point is exact. Target about -26 LUFS (beds sit under music/SFX)."""
import os, sys
import numpy as np
from synthlib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ambience")


def circ_add(buf, start, sig, gain=1.0):
    L = len(buf)
    idx = (start + np.arange(len(sig))) % L
    if buf.ndim == 1:
        buf[idx] += sig * gain
    else:
        s = to_stereo(sig) if sig.ndim == 1 else sig
        buf[idx] += s * gain


def cyc(L, k, ph=0.0):
    return np.sin(TAU * k * np.arange(L) / L + ph)


def finalize_amb(x, name, target=-26.0):
    x = hp(x, 30, 2)
    cur = lufs(x)
    x = x * 10 ** ((target - cur) / 20)
    x = limiter(x, -3.0, wrap=True)
    jump = np.max(np.abs(x[0] - x[-1]))
    typ = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
    print(f"  {name}: LUFS {lufs(x):.1f}  peak {20*np.log10(np.max(np.abs(x))):.1f}  seam {jump:.4f} (p99 step {typ:.4f})")
    return x


def gull(dur=0.9, f0=1500, seed=1):
    n = int(dur * SR)
    t = tarr(n)
    u = t / dur
    f = f0 * (1 + 0.55 * np.sin(np.pi * u) * (1 - 0.4 * u)) * (1 + 0.04 * np.sin(TAU * 38 * t))
    ph = np.cumsum(TAU * f / SR)
    y = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.25 * lp(noise(n, seed), 6000)
    env = np.sin(np.pi * u) ** 0.7 * (0.6 + 0.4 * np.sin(TAU * 7 * t))
    return bp(y, 600, 7000, 2) * env


def bird(f0, f1, dur=0.12, nsyl=3, gap=0.07, seed=1, trem=0.0):
    out = []
    for i in range(nsyl):
        n = int(dur * SR)
        t = tarr(n)
        u = t / dur
        f = f0 + (f1 - f0) * u ** 1.5 + 150 * np.sin(TAU * 20 * t)
        y = np.sin(np.cumsum(TAU * f / SR)) + 0.2 * np.sin(np.cumsum(TAU * 2 * f / SR))
        y *= np.sin(np.pi * u) ** 0.8
        out.append(y)
        out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


def harbor_waterfront():
    L = int(round(28.0 * SR))
    ch = []
    for c in range(2):
        seed = 100 + c
        base = fft_noise(L, 60, 2500, seed, slope=-4)
        # wave sets: slow swells (3 per loop) + faster surge (7 per loop), shaped so crests are noisy
        sw = np.clip(0.55 + 0.45 * cyc(L, 3, 0.3 * c) + 0.2 * cyc(L, 7, 1.0 + c), 0, None) ** 2
        wash = base * sw
        foam = fft_noise(L, 2500, 9000, seed + 7, slope=-6) * np.clip(cyc(L, 3, 0.3 * c + 0.9) * 0.5 + 0.35, 0, 1) ** 3 * 0.4
        wind = fft_noise(L, 80, 700, seed + 20, slope=-3) * (0.5 + 0.5 * np.clip(cyc(L, 2, 2.0 + c), -1, 1)) * 0.5
        lap = fft_noise(L, 600, 3500, seed + 33, slope=-3) * np.clip(cyc(L, 17, c) * cyc(L, 5, 0.5), 0, 1) * 0.12  # small slaps on pilings
        ch.append(wash + foam + wind + lap)
    x = np.stack(ch, axis=1)
    # gulls (far), a couple of buoy bell strikes, one distant ferry horn
    for (t0, pn, f0, g) in [(2.3, -0.6, 1650, 0.05), (2.95, -0.55, 1500, 0.04), (13.4, 0.5, 1800, 0.045), (21.2, 0.2, 1550, 0.035), (21.7, 0.25, 1650, 0.03)]:
        gl = gull(0.8, f0, int(t0 * 10))
        circ_add(x, int(t0 * SR), reverb(pan(gl, pn), 1.4, 0.03, 4500) * 6 + pan(gl, pn) * 0.6, g * 3)
    for (t0, p) in [(7.2, -0.3), (10.8, -0.3), (17.6, -0.3), (24.4, -0.3)]:
        b = bell(float(mtof(63 + (0 if t0 < 15 else 2))), 5.0, 1.8, 0.2, 1.0)
        circ_add(x, int(t0 * SR), reverb(pan(b, p), 2.0, 0.04, 3500) * 6 * 0.03 + pan(b, p) * 0.018)
    horn = np.zeros(int(4.2 * SR))
    tt = tarr(len(horn))
    for k, a in [(1, 1), (2, 0.6), (3, 0.5), (4, 0.25)]:
        horn += a * np.sin(TAU * 98 * k * tt)
    horn *= np.minimum(tt / 0.7, 1) * np.exp(-np.clip(tt - 1.8, 0, None) / 0.6)
    horn = lp(horn, 600, 2)
    circ_add(x, int(15.0 * SR), reverb(pan(horn, 0.4), 2.5, 0.05, 2500) * 6 * 0.05 + pan(horn, 0.4) * 0.03)
    return finalize_amb(x, "harbor_waterfront", -26.0)


def campusos_room():
    L = int(round(20.0 * SR))
    t = tarr(L)
    n = np.arange(L)
    # fan: pink-ish noise band + blade-pass tone (integer cycles/loop), PSU hum 60 Hz + harmonics
    chans = []
    for c in range(2):
        fan = fft_noise(L, 120, 3500, 40 + c, slope=-4) * 0.8
        fan2 = fft_noise(L, 3500, 12000, 48 + c, slope=-6) * 0.12
        blade = 0.05 * np.sin(TAU * 140 * n / SR * (1 + 0.0) + c) * (0.8 + 0.2 * cyc(L, 4))
        hum = 0.05 * np.sin(TAU * 60 * t) + 0.035 * np.sin(TAU * 120 * t + 1) + 0.02 * np.sin(TAU * 180 * t + 2) + 0.01 * np.sin(TAU * 240 * t)
        whine = 0.006 * np.sin(TAU * 7200 * t) * (0.5 + 0.5 * cyc(L, 3, 1.0))  # faint coil whine
        room = fft_noise(L, 40, 300, 60 + c, slope=0) * 0.12
        chans.append(fan * (0.9 + 0.1 * cyc(L, 5, c)) + fan2 + blade + hum + whine + room)
    x = np.stack(chans, axis=1)
    r = np.random.default_rng(5)
    # drive ticks / relay clicks, sparse
    for _ in range(14):
        t0 = int(r.integers(0, L))
        k = int(r.uniform(0.002, 0.006) * SR)
        c = (bp(noise(k, int(r.integers(0, 1e6))), 1500, 6000, 2) * np.exp(-np.arange(k) / (k / 3))) * float(r.uniform(0.08, 0.25))
        circ_add(x, t0, pan(c, float(r.uniform(-0.6, 0.6))))
    # a quiet 3-chirp "network activity" every ~7 s, far
    for t0 in (3.0, 10.2, 16.7):
        for i in range(3):
            c = np.sin(TAU * (1800 + 400 * i) * tarr(int(0.02 * SR))) * np.hanning(int(0.02 * SR)) * 0.035
            circ_add(x, int((t0 + i * 0.05) * SR), pan(c, 0.5))
    return finalize_amb(x, "campusos_room", -30.0)


def campus_quad_day():
    L = int(round(26.0 * SR))
    chans = []
    for c in range(2):
        s = 200 + c
        leaves = fft_noise(L, 1500, 9000, s, slope=-5) * np.clip(0.5 + 0.5 * cyc(L, 4, 0.8 * c), 0, 1) ** 1.5 * 0.45
        wind = fft_noise(L, 100, 900, s + 5, slope=-3) * (0.55 + 0.45 * cyc(L, 3, 2.0 + c)) * 0.55
        # distant crowd murmur: band noise with syllabic modulation (a sum of slow, non-harmonic rates)
        murm = fft_noise(L, 200, 1800, s + 9, slope=-3)
        mod = np.clip(0.5 + 0.35 * cyc(L, 23, c) + 0.25 * cyc(L, 41, 1.0 + c) + 0.15 * cyc(L, 61, 2.0), 0, 1)
        murm = murm * mod * (0.4 + 0.3 * (1 + cyc(L, 2, 3.0)) / 2) * 0.35
        traffic = fft_noise(L, 50, 400, s + 14, slope=-6) * 0.25 * (0.7 + 0.3 * cyc(L, 2, c))
        chans.append(leaves + wind + murm + traffic)
    x = np.stack(chans, axis=1)
    r = np.random.default_rng(17)
    species = [(3600, 4600, 0.1, 3), (2800, 3500, 0.14, 2), (4800, 3900, 0.07, 5), (2300, 3000, 0.2, 2)]
    for i in range(11):
        f0, f1, d, ns = species[i % len(species)]
        b = bird(f0 * float(r.uniform(0.95, 1.06)), f1, d, ns + int(r.integers(0, 2)), 0.06)
        p = float(r.uniform(-0.85, 0.85))
        circ_add(x, int(r.uniform(0, 26.0) * SR), pan(b, p), float(r.uniform(0.03, 0.08)))
    # a bike bell and a skateboard roll-by (very faint), plus the college bell (distant)
    circ_add(x, int(8.0 * SR), pan(bell(2600, 1.0, 0.35, 0.3, 1.0), 0.6) * 0.01)
    k = int(2.2 * SR)
    roll = fft_noise(k, 300, 3000, 77, slope=-3) * np.sin(np.pi * np.arange(k) / k) ** 2 * 0.05
    roll *= 0.6 + 0.4 * np.sin(TAU * 22 * tarr(k))
    circ_add(x, int(17.5 * SR), pan(roll, -0.2) * 1.0)
    return finalize_amb(x, "campus_quad_day", -26.0)


if __name__ == "__main__":
    which = sys.argv[1:] or ["harbor_waterfront", "campusos_room", "campus_quad_day"]
    for w in which:
        print("==", w)
        write_ogg(os.path.join(OUT, "amb_" + w + ".ogg"), globals()[w](), 6)
