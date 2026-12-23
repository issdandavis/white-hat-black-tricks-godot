"""UI / CampusOS / small gameplay SFX. Run: python3 gen_sfx.py"""
import os, sys
import numpy as np
from synthlib import *
from gen_music import epiano, pad_voice, sub_bass, lead_blip, arp_voice, render_oneshot

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx")
R = np.random.default_rng(2026)
SFX = {}


def reg(name, peak_db, fn):
    SFX[name] = (peak_db, fn)


def tone(f, dur, tc, wave="sine", f_end=None, gain=1.0, attack=0.001):
    n = int(dur * SR)
    t = tarr(n)
    fr = f if f_end is None else f * (f_end / f) ** (t / dur)
    if wave == "sine":
        y = sine(fr, n)
    elif wave == "tri":
        y = tri(fr, n)
    elif wave == "square":
        y = square(fr, n, 0.5)
    else:
        y = saw(fr, n)
    return y * perc_env(dur, tc, attack) * gain


def sweep_noise(dur, f0, f1, q_oct=1.0, seed=1, gain=1.0, shape="sin"):
    """Band-passed noise whose centre sweeps f0->f1 (block-wise biquad)."""
    n = int(dur * SR)
    t = tarr(n)
    x = noise(n, seed)
    fc = f0 * (f1 / f0) ** (t / dur)
    y = tv_lowpass(x, fc, 1.6, 64, 2) - tv_lowpass(x, fc * 0.45, 1.0, 64, 2)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2 if shape == "sin" else np.exp(-t / (dur / 3))
    return y * env * gain


# ----------------------------------------------------------------- keyboard
def key_click(freq=170, seed=1, bright=1.0, thock=1.0, dur=0.1):
    n = int(dur * SR)
    t = tarr(n)
    r = np.random.default_rng(seed)
    clk = bp(noise(n, seed), 2200 * bright, 7500 * bright, 2) * np.exp(-t / 0.0028)
    clk2 = bp(noise(n, seed + 50), 900, 3000, 2) * np.exp(-t / 0.008) * 0.45
    th = np.sin(TAU * freq * (1 - 0.35 * (1 - np.exp(-t / 0.015))) * t) * np.exp(-t / 0.02) * thock
    # tiny key-up tick
    up = np.zeros(n)
    k = int(0.055 * SR) + int(r.integers(0, 200))
    m = n - k
    up[k:] = bp(noise(m, seed + 99), 3000, 8000, 2) * np.exp(-tarr(m) / 0.0018) * 0.22
    y = clk * 0.9 + clk2 + th * 0.85 + up
    return y


def key_enter():
    base = key_click(120, 71, 0.8, 1.5, 0.16)
    n = len(base)
    t = tarr(n)
    ping = np.sin(TAU * 3100 * t) * np.exp(-t / 0.012) * 0.07
    return base + ping


def key_backspace():
    return key_click(210, 33, 1.15, 0.8, 0.09)


def terminal_tick():
    n = int(0.05 * SR)
    t = tarr(n)
    return (np.sin(TAU * 1900 * t) + 0.3 * np.sin(TAU * 3800 * t)) * np.exp(-t / 0.006) * np.minimum(t / 0.0006, 1) \
        + 0.1 * hp(noise(n, 5), 4000) * np.exp(-t / 0.002)


def type_burst():
    dur = 1.35
    n = int(dur * SR)
    y = np.zeros(n)
    t = 0.0
    r = np.random.default_rng(12)
    i = 0
    while t < dur - 0.2:
        c = key_click(float(r.choice([150, 165, 180, 200])), int(r.integers(1, 9999)), float(r.uniform(0.85, 1.2)))
        a = int(t * SR)
        k = min(len(c), n - a)
        y[a:a + k] += c[:k] * float(r.uniform(0.6, 1.0))
        t += float(r.choice([0.045, 0.06, 0.075, 0.09, 0.13, 0.05, 0.07, 0.2 if i % 7 == 6 else 0.06]))
        i += 1
    return y


# ----------------------------------------------------------------- CampusOS system
def boot():
    parts = []
    # power-on relay + low swell
    parts.append((0.0, tone(70, 1.8, 0.5, "sine", 55, 0.6, 0.15), 0.8))
    parts.append((0.0, key_click(120, 5, 0.8, 1.2, 0.12), 0.7))
    # POST data ticks
    r = np.random.default_rng(3)
    for i in range(14):
        parts.append((0.05 + i * 0.045 + float(r.uniform(0, 0.02)), tone(float(r.choice([1800, 2400, 3200, 4000])), 0.03, 0.006, "sine", gain=0.25), 1.0))
    # chime: Cmaj9 rising arpeggio, bell + epiano, then pad swell
    seq = [(0.55, 72), (0.70, 76), (0.85, 79), (1.00, 83), (1.22, 86)]
    for s, m in seq:
        parts.append((s, bell(float(mtof(m)), 2.2, 0.85, 0.7, 0.55), 1.0))
        parts.append((s, epiano(m - 12, 0.6, 0.55), 0.55))
    for m in (60, 64, 67, 71, 74):
        parts.append((0.55, pad_voice(m, 1.3, 0.35, 1.5, 2400, vel=0.5), 0.7))
    parts.append((0.55, sub_bass(36, 1.2, 0.7), 0.7))
    return render_oneshot(parts, 1.2, (1.8, 0.012, 6500), 0.45)


def shutdown():
    parts = []
    for s, m in [(0.0, 79), (0.17, 76), (0.34, 72), (0.55, 67)]:
        parts.append((s, bell(float(mtof(m)), 1.5, 0.6, 0.6, 0.55), 1.0))
        parts.append((s, epiano(m - 12, 0.4, 0.5), 0.5))
    for m in (55, 60, 64):
        parts.append((0.0, pad_voice(m, 0.8, 0.1, 1.1, 1500, vel=0.4), 0.6))
    parts.append((0.55, tone(80, 1.0, 0.25, "sine", 40, 0.7), 0.7))
    # tail of POST ticks, descending
    for i in range(6):
        parts.append((0.9 + i * 0.06, tone(3000 - i * 330, 0.03, 0.006, "sine", gain=0.2), 1.0))
    return render_oneshot(parts, 0.6, (1.5, 0.01, 4500), 0.4)


def notification():
    parts = [(0.0, bell(float(mtof(81)), 1.4, 0.45, 0.8, 0.7), 1.0),
             (0.13, bell(float(mtof(88)), 1.6, 0.55, 0.8, 0.7), 1.0)]
    return render_oneshot(parts, 0.3, (1.2, 0.008, 7000), 0.35)


def toast():
    n = int(0.16 * SR)
    t = tarr(n)
    f = 380 * (900 / 380) ** np.minimum(t / 0.07, 1)
    y = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / 0.05) * np.minimum(t / 0.002, 1)
    y += 0.3 * np.sin(TAU * np.cumsum(2 * f) / SR) * np.exp(-t / 0.03)
    return y


def login_success():
    parts = []
    for i, m in enumerate([72, 76, 79, 84]):
        parts.append((i * 0.075, epiano(m, 0.3, 0.8), 0.8))
        parts.append((i * 0.075, bell(float(mtof(m + 12)), 1.0, 0.45, 0.6, 0.3), 0.8))
    parts.append((0.0, sub_bass(36, 0.5, 0.6), 0.6))
    return render_oneshot(parts, 0.4, (1.2, 0.01, 7000), 0.35)


def login_fail():
    parts = []
    for i, f in enumerate([196.0, 146.8]):
        n = int(0.16 * SR)
        y = square(f, n, 0.5) * 0.5 + saw(f * 1.01, n) * 0.5
        y = lp(y, 1200, 2) * perc_env(0.16, 0.12, 0.002)
        parts.append((i * 0.19, y, 1.0))
    parts.append((0.0, tone(90, 0.3, 0.07, "sine", 55, 0.9), 0.8))
    return render_oneshot(parts, 0.15, (0.8, 0.005, 3000), 0.25)


def alert_intrusion():
    parts = []
    for i in range(4):
        for j, f in enumerate([932.0, 698.5]):
            n = int(0.1 * SR)
            y = square(f, n, 0.4) * 0.4 + tri(f * 2, n) * 0.2
            y = lp(y, 5500, 2) * perc_env(0.1, 0.14, 0.001)
            parts.append((i * 0.33 + j * 0.11, y, 0.8))
    parts.append((0.0, tone(60, 1.3, 0.5, "sine", gain=0.5), 0.7))
    return render_oneshot(parts, 0.3, (0.9, 0.006, 4000), 0.3)


def check_pass():
    parts = [(0.0, bell(float(mtof(88)), 0.9, 0.22, 0.7, 0.7), 1.0),
             (0.075, bell(float(mtof(93)), 1.1, 0.3, 0.8, 0.7), 1.0)]
    return render_oneshot(parts, 0.2, (0.9, 0.006, 8000), 0.25)


def check_fail():
    n = int(0.3 * SR)
    t = tarr(n)
    y = (saw(185, n) * 0.5 + saw(196.0 * 0.97, n) * 0.5)
    y = lp(y, 1500, 2) * perc_env(0.3, 0.1, 0.002)
    th = tone(140, 0.25, 0.05, "sine", 70, 0.9)
    out = np.zeros(n)
    out += y * 0.6
    out[: len(th)] += th
    return out


def submit_upload():
    parts = [(0.0, sweep_noise(0.7, 500, 6000, seed=4, gain=0.5), 0.9)]
    r = np.random.default_rng(8)
    for i in range(18):
        f = 1000 + 2200 * (i / 18) + float(r.uniform(-200, 200))
        parts.append((0.02 + i * 0.034, tone(f, 0.03, 0.007, "sine", gain=0.35), 1.0))
    parts.append((0.78, bell(float(mtof(91)), 0.8, 0.25, 0.6, 0.5), 0.9))
    return render_oneshot(parts, 0.2, (0.8, 0.006, 6000), 0.2)


def window_open():
    parts = [(0.0, sweep_noise(0.22, 700, 3500, seed=9, gain=0.5), 0.9),
             (0.0, key_click(190, 22, 1.0, 0.7, 0.08), 0.6),
             (0.16, tone(1568, 0.12, 0.03, "sine", gain=0.3), 0.8)]
    return render_oneshot(parts, 0.1)


def window_close():
    parts = [(0.0, sweep_noise(0.22, 3200, 600, seed=10, gain=0.5), 0.9),
             (0.0, tone(1175, 0.1, 0.025, "sine", gain=0.3), 0.8),
             (0.17, key_click(160, 24, 0.9, 0.9, 0.08), 0.6)]
    return render_oneshot(parts, 0.1)


def menu_move():
    n = int(0.05 * SR)
    t = tarr(n)
    return (np.sin(TAU * 1100 * t) + 0.25 * np.sin(TAU * 2200 * t)) * np.exp(-t / 0.011) * np.minimum(t / 0.0008, 1)


def menu_select():
    parts = [(0.0, tone(784, 0.08, 0.03, "tri", gain=0.8), 1.0),
             (0.055, tone(1175, 0.16, 0.06, "tri", gain=0.8), 1.0),
             (0.055, tone(2350, 0.1, 0.03, "sine", gain=0.2), 1.0)]
    return render_oneshot(parts, 0.05)


def push_thump():
    y = kick(0.28, 95, 52, 0.07, 0.12, 0.2, 1.0)
    n = len(y)
    t = tarr(n)
    y += 0.35 * lp(noise(n, 31), 900, 2) * np.exp(-t / 0.03)
    return y


reg("ui_campusos_boot", -4.0, boot)
reg("ui_campusos_shutdown", -5.0, shutdown)
for i, (fq, sd, br) in enumerate([(165, 11, 1.0), (180, 12, 1.1), (155, 13, 0.92), (195, 14, 1.05)], 1):
    reg(f"ui_key_click_{i}", -16.0, (lambda fq=fq, sd=sd, br=br: key_click(fq, sd, br)))
reg("ui_key_enter", -13.0, key_enter)
reg("ui_key_backspace", -15.0, key_backspace)
reg("ui_terminal_tick", -17.0, terminal_tick)
reg("ui_terminal_type_burst", -14.0, type_burst)
reg("ui_notification", -7.0, notification)
reg("ui_toast", -11.0, toast)
reg("ui_login_success", -6.0, login_success)
reg("ui_login_fail", -7.0, login_fail)
reg("ui_alert_intrusion", -7.0, alert_intrusion)
reg("ui_check_pass", -9.0, check_pass)
reg("ui_check_fail", -9.0, check_fail)
reg("ui_submit_upload", -9.0, submit_upload)
reg("ui_window_open", -10.0, window_open)
reg("ui_window_close", -10.0, window_close)
reg("ui_menu_move", -15.0, menu_move)
reg("ui_menu_select", -10.0, menu_select)
reg("sfx_push_thump", -6.0, push_thump)

if __name__ == "__main__":
    only = sys.argv[1:]
    for name, (peak, fn) in SFX.items():
        if only and name not in only:
            continue
        x = fn()
        x = peak_norm(hp(x, 25, 1), peak)
        pk = np.max(np.abs(x))
        a_ = np.max(np.abs(x), axis=1) if x.ndim == 2 else np.abs(x)
        idx = np.where(a_ > pk * 10 ** (-42 / 20))[0]
        x = x[: min(len(x), idx[-1] + int(0.08 * SR))]       # drop the near-silent reverb tail
        x = fade(x, 0.0005, min(0.09, 0.3 * len(x) / SR))
        write_ogg(os.path.join(OUT, name + ".ogg"), x, 6)
