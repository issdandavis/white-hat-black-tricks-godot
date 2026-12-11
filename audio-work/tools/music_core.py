"""Music loops for White Hat, Black Tricks. Run: python3 gen_music.py [campus_day|campusos_tension|night_town|stingers]
All loops are sample-exact seamless (see synthlib header). Target -14 LUFS, -1 dBFS ceiling."""
import sys, os
import numpy as np
from synthlib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music")


# ------------------------------------------------------------------ instruments
def epiano(m, gate, vel=0.8, bright=1.0):
    """FM electric piano (Rhodes-ish): body + short tine."""
    f = float(mtof(m))
    env = adsr(gate, 0.002, 2.4, 0.18, 0.5)
    n = len(env)
    t = tarr(n)
    idx = (0.35 + 0.9 * vel) * bright * np.exp(-t / 0.7)
    tine = 1.3 * vel * np.exp(-t / 0.035)
    mod = np.sin(TAU * f * t) * idx + np.sin(TAU * f * 14 * t) * tine * 0.12
    y = np.sin(TAU * f * t + mod) + 0.12 * np.sin(TAU * 2 * f * t) * np.exp(-t / 0.5)
    return y * env * (0.35 + 0.65 * vel)


def soft_pluck(m, gate, vel=0.8):
    """Mellow triangle+sine pluck for lo-fi melody (slow vibrato after onset)."""
    f = float(mtof(m))
    env = adsr(gate, 0.006, 0.6, 0.45, 0.35)
    n = len(env)
    t = tarr(n)
    vib = 1 + 0.004 * np.sin(TAU * 5.2 * t) * np.minimum(t / 0.4, 1)
    y = 0.7 * tri(f * vib, n) + 0.35 * np.sin(TAU * 2 * f * vib * t) * np.exp(-t / 0.25)
    y = tv_lowpass(y, 1400 + 3500 * vel * np.exp(-t / 0.25), 0.9, 128)
    return y * env * vel


def sub_bass(m, gate, vel=0.9, drive=1.8):
    f = float(mtof(m))
    env = adsr(gate, 0.006, 0.4, 0.8, 0.12)
    n = len(env)
    t = tarr(n)
    y = np.sin(TAU * f * t) + 0.28 * np.sin(TAU * 2 * f * t) + 0.08 * np.sin(TAU * 3 * f * t)
    return sat(y * 0.8, drive) * env * vel


def saw_bass(m, gate, vel=0.9, cutoff=420):
    f = float(mtof(m))
    env = adsr(gate, 0.004, 0.25, 0.7, 0.06)
    n = len(env)
    t = tarr(n)
    y = saw(f, n) * 0.6 + square(f / 2, n) * 0.5 + np.sin(TAU * f / 2 * t) * 0.6
    y = tv_lowpass(y, cutoff * (0.7 + 0.8 * np.exp(-t / 0.08)), 1.2, 64)
    return sat(y, 1.5) * env * vel


def pad_voice(m, gate, att=0.9, rel=1.4, cutoff=1800, detune=(-9, 0, 9), cut_lfo=None, vel=0.6):
    """Detuned saw pad with slow filter."""
    f = float(mtof(m))
    env = adsr(gate, att, 1.0, 0.85, rel)
    n = len(env)
    y = np.zeros(n)
    for c in detune:
        y += saw(f * 2 ** (c / 1200), n, ph0=np.random.default_rng(int(m * 10 + c + 100)).random())
    y /= len(detune)
    fc = cutoff if cut_lfo is None else cutoff * cut_lfo(n)
    y = tv_lowpass(y, fc, 0.7, 256, 1)
    return y * env * vel


def arp_voice(m, gate, vel=0.8, cutoff=3200, res=2.2):
    f = float(mtof(m))
    env = adsr(gate, 0.002, 0.12, 0.0, 0.05)
    n = len(env)
    t = tarr(n)
    y = saw(f, n) * 0.7 + square(f * 1.0005, n, 0.35) * 0.4
    y = tv_lowpass(y, 350 + cutoff * vel * np.exp(-t / 0.075), res, 32, 1)
    return y * env * (0.5 + 0.5 * vel)


def lead_blip(m, gate, vel=0.7):
    f = float(mtof(m))
    env = adsr(gate, 0.003, 0.15, 0.3, 0.2)
    n = len(env)
    t = tarr(n)
    y = square(f, n, 0.25) * 0.5 + np.sin(TAU * f * 2 * t) * 0.3 * np.exp(-t / 0.1)
    y = lp(y, 5200, 2)
    return y * env * vel


def bell_note(m, gate=0.1, vel=0.7, tc=1.1):
    return bell(float(mtof(m)), dur=2.8, tc=tc, bright=0.8) * vel


def vinyl(L, seed=21, gain=1.0):
    """Circular vinyl crackle + hiss (periodic by construction)."""
    r = np.random.default_rng(seed)
    hiss = fft_noise(L, 4000, 14000, seed) * 0.015
    out = hiss.copy()
    n_pops = int(L / SR * 9)
    for _ in range(n_pops):
        s = r.integers(0, L)
        amp = r.uniform(0.15, 1.0) ** 3 * 0.35
        w = int(r.uniform(0.0006, 0.003) * SR)
        pop = (r.standard_normal(w) * np.exp(-np.arange(w) / (w / 4))) * amp
        idx = (s + np.arange(w)) % L
        out[idx] += pop
    for _ in range(int(L / SR * 70)):  # micro dust
        s = r.integers(0, L)
        out[s] += r.standard_normal() * 0.025
    return out * gain


# ------------------------------------------------------------------ chord data
def swing_t(step, step_dur, swing=0.0):
    """Seconds for a 16th step with swing applied to odd steps."""
    return (step + (swing if step % 2 == 1 else 0.0)) * step_dur


def humanize(r, ms=7.0):
    return r.normal(0, ms / 1000.0)


class Track:
    def __init__(self, name, bpm, bars, seed=1):
        self.name, self.bpm, self.bars = name, bpm, bars
        self.step = 60.0 / bpm / 4
        self.L = int(round(bars * 16 * self.step * SR))
        self.layers = {}
        self.r = np.random.default_rng(seed)

    def layer(self, name):
        if name not in self.layers:
            self.layers[name] = Layer(self.L)
        return self.layers[name]

    def t(self, bar, step, swing=0.0):
        return (bar * 16 + step) * self.step + (swing * self.step if step % 2 == 1 else 0.0)

    def render(self, mixes, dly_time, dly_fb=0.38, rev=(2.2, 0.02, 4500), wobble=True, wob_depth=0.9,
               target=-14.0, duck=None):
        """mixes: {layer: dict(g=gain, rev=send, dly=send, duck=bool)}"""
        dry = np.zeros((self.L, 2))
        rv = np.zeros((self.L, 2))
        dl = np.zeros((self.L, 2))
        for name, lay in self.layers.items():
            m = mixes.get(name, dict(g=1.0))
            rms = np.sqrt((lay.buf ** 2).mean()) + 1e-12
            if "lvl" in m:      # absolute target RMS (dBFS) for the layer, before sends/master
                b = lay.buf * 10 ** ((m["lvl"] - 20 * np.log10(rms)) / 20)
            else:
                b = lay.buf * m.get("g", 1.0)
            if os.environ.get("DBG"):
                print(f"    layer {name:8s} rms {20*np.log10(np.sqrt((b**2).mean())+1e-12):6.1f} dB  peak {20*np.log10(np.abs(b).max()+1e-12):6.1f}")
            if duck is not None and m.get("duck", False):
                b = b * duck[:, None]
            dry += b
            rv += b * m.get("rev", 0.0)
            dl += b * m.get("dly", 0.0)
        d3, r3, l3 = tile3(dry), tile3(rv), tile3(dl)
        wet = reverb(r3, *rev) + delay_pp(l3, dly_time, dly_fb)
        mix = d3 + wet
        mix = hp(mix, 28, 2)
        if wobble:
            mix = tape_wobble(mix, 2, 9, wob_depth)
        return mid(mix)


def finalize(x, name, target=-14.0, lowpass_hz=None, saturation=1.0):
    if lowpass_hz:
        x = lp(x, lowpass_hz, 2)
    x = sat(x * 0.9, saturation) if saturation else x
    x = master(x, target, -2.0, wrap=True)
    L = len(x)
    # report loop seam smoothness: jump across the wrap vs typical sample step
    jump = np.max(np.abs(x[0] - x[-1]))
    typ = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
    print(f"  {name}: LUFS {lufs(x):.2f}  peak {20*np.log10(np.max(np.abs(x))):.2f} dBFS  seam jump {jump:.4f} (p99 step {typ:.4f})")
    return x


# ================================================================== 1. CAMPUS DAY (lo-fi)
def campus_day():
    bpm, bars = 82, 16
    T = Track("campus_day", bpm, bars, seed=42)
    sw = 0.32  # swing amount on odd 16ths
    r = T.r
    # (bass root, upper voicing)
    C = {
        "Cmaj9": (36, [52, 55, 59, 62]), "Am9": (33, [52, 55, 59, 60]), "Dm9": (38, [53, 57, 60, 64]),
        "G13": (31, [53, 59, 62, 64]), "Em7": (40, [55, 59, 62, 64]), "Fmaj9": (41, [57, 60, 64, 67]),
        "Fm9": (41, [56, 60, 63, 67]),
    }
    prog = ["Cmaj9", "Am9", "Dm9", "G13", "Cmaj9", "Em7", "Fmaj9", "Fm9",
            "Am9", "Dm9", "G13", "Cmaj9", "Fmaj9", "Em7", "Dm9", "G13"]
    # melody per bar: (step, midi, len)
    mel = [
        [(0, 76, 3), (4, 79, 2), (8, 74, 4)], [(2, 72, 2), (6, 76, 2), (10, 74, 3)],
        [(0, 77, 3), (4, 76, 2), (8, 74, 2), (12, 72, 3)], [(0, 71, 6), (10, 74, 2), (12, 77, 3)],
        [(0, 79, 3), (4, 76, 2), (8, 72, 3), (12, 76, 2)], [(2, 74, 2), (6, 71, 2), (8, 76, 6)],
        [(0, 81, 4), (6, 79, 2), (8, 77, 3), (12, 76, 2)], [(0, 75, 4), (6, 72, 2), (8, 68, 3), (12, 67, 4)],
        [(0, 72, 4), (6, 76, 2), (8, 79, 4)], [(0, 77, 2), (4, 74, 2), (8, 76, 3), (12, 77, 2)],
        [(0, 74, 3), (4, 77, 3), (8, 76, 2), (10, 74, 2), (12, 71, 3)], [(0, 72, 8), (10, 76, 2), (12, 79, 3)],
        [(0, 81, 3), (4, 79, 2), (8, 81, 2), (10, 77, 4)], [(0, 76, 4), (6, 79, 2), (8, 76, 2), (12, 74, 3)],
        [(0, 77, 2), (4, 76, 2), (8, 74, 2), (12, 72, 2)], [(0, 71, 4), (6, 74, 2), (8, 67, 8)],
    ]
    mel_on = [False, False, True, True, True, True, True, True, True, True, True, True, True, True, True, True]
    kicks = []
    for b in range(bars):
        name = prog[b]
        root, up = C[name]
        # --- keys: comp rhythm: hit on 1 (long), and offbeat stabs; roll voicing slightly
        pats = [[(0, 6, 1.0), (7, 3, 0.7), (11, 4, 0.6)], [(0, 5, 1.0), (6, 3, 0.65), (10, 6, 0.7)]]
        pat = pats[(b // 2) % 2] if b % 4 != 3 else [(0, 8, 0.95), (10, 5, 0.65)]
        for st, ln, vel in pat:
            t0 = T.t(b, st, sw)
            for i, m in enumerate(up):
                tt = t0 + i * 0.012 + humanize(r, 5)
                v = np.clip(vel * (0.8 + 0.1 * r.random()), 0.1, 1) * 0.75
                note = epiano(m, ln * T.step * 0.95, v, 1.0)
                T.layer("keys").add(tt, note, pan_pos(i, len(up)) * 0.5)
        # --- bass
        bp_ = [(0, 5, 0.95), (6, 2, 0.7), (10, 4, 0.85)] if b % 2 == 0 else [(0, 6, 0.95), (8, 2, 0.7), (12, 3, 0.8)]
        for j, (st, ln, vel) in enumerate(bp_):
            m = root + (12 if (j == 1 and b % 4 == 1) else 0)
            if j == 2 and b % 4 == 3:
                m = root + 7
            T.layer("bass").add(T.t(b, st, sw) + humanize(r, 4), sub_bass(m, ln * T.step * 0.9, vel), 0.0)
        # --- drums
        for st in (0, 10) if b % 4 != 3 else (0, 6, 10):
            kicks.append(T.t(b, st, sw))
            T.layer("drums").add(T.t(b, st, sw) + humanize(r, 6), kick(0.5, 105, 48, 0.1, 0.28, 0.12, 0.95), 0.0)
        if b % 8 == 7:
            T.layer("drums").add(T.t(b, 15, sw), kick(0.3, 105, 48, 0.1, 0.18, 0.08, 0.6))
        for st in (4, 12):
            T.layer("drums").add(T.t(b, st, sw) + 0.004 + humanize(r, 6), snare(0.35, 185, 0.11, 0.7, 4500, seed=b + 1), 0.05)
        if b % 4 == 3:
            T.layer("drums").add(T.t(b, 14, sw), snare(0.2, 200, 0.05, 0.28, 4000, seed=99), 0.0)
        for st in range(0, 16, 2):
            v = (0.55 if st % 4 == 0 else 0.33) * (0.85 + 0.3 * r.random())
            T.layer("hats").add(T.t(b, st, sw) + humanize(r, 5), hat(0.07, 0.016, v, seed=st + b * 17), 0.25)
        if b % 2 == 1:
            T.layer("hats").add(T.t(b, 15, sw), hat(0.06, 0.012, 0.22, seed=300 + b), 0.3)
        if b % 4 == 3:
            T.layer("hats").add(T.t(b, 14, sw), hat(0.25, 0.07, 0.35, seed=400 + b), 0.3)
        # --- melody
        if mel_on[b]:
            for st, m, ln in mel[b]:
                tt = T.t(b, st, sw) + humanize(r, 8)
                note = soft_pluck(m, ln * T.step * 0.9, 0.55 + 0.3 * r.random())
                T.layer("lead").add(tt, note, 0.18)
    # --- soft pad under everything (2 bars per chord)
    for b in range(0, bars, 2):
        root, up = C[prog[b]]
        for m in up[:3]:
            T.layer("pad").add(T.t(b, 0), pad_voice(m + 12, 2 * 16 * T.step - 1.0, 1.4, 1.8, 1300, vel=0.5), 0.0)
    # --- texture
    v = vinyl(T.L, seed=5)
    T.layer("vinyl").add(0, np.stack([v, np.roll(v, 3001)], axis=1))
    duck = duck_curve(T.L, kicks, 0.22, 0.14)
    mixes = {
        "keys": dict(lvl=-21, rev=0.28, dly=0.07, duck=True), "bass": dict(lvl=-25),
        "drums": dict(lvl=-23, rev=0.06), "hats": dict(lvl=-37, rev=0.04),
        "lead": dict(lvl=-27, rev=0.35, dly=0.25), "pad": dict(lvl=-32, rev=0.4, duck=True),
        "vinyl": dict(lvl=-44),
    }
    x = T.render(mixes, dly_time=T.step * 6, dly_fb=0.32, rev=(2.4, 0.02, 4200), wobble=True, wob_depth=1.1, duck=duck)
    # lo-fi tone: roll off top end, slight low-mid warmth
    x = lp(x, 9500, 2)
    x = finalize(x, "campus_day", -14.0, saturation=1.25)
    return x


def pan_pos(i, n):
    return (i / max(n - 1, 1)) * 2 - 1


# ================================================================== 2. CAMPUSOS TENSION
def campusos_tension():
    bpm, bars = 100, 16
    T = Track("campusos_tension", bpm, bars, seed=7)
    r = T.r
    # E minor world.  Chords: (bass root, chord tones for arp (low->high), pad notes)
    CH = {
        "Em": (28, [52, 55, 59, 64, 67, 71], [52, 59, 64, 67]),
        "Cmaj7": (36, [48, 55, 59, 64, 67, 71], [55, 59, 64, 67]),
        "Am7": (33, [45, 52, 55, 60, 64, 67], [52, 55, 60, 64]),
        "Bsus": (35, [47, 54, 59, 61, 66, 71], [54, 59, 61, 66]),   # B7sus-ish, unresolved
    }
    prog = ["Em", "Em", "Cmaj7", "Cmaj7", "Am7", "Am7", "Bsus", "Bsus"] * 2
    # 16-step arp contour, indexes into the 6 chord tones
    arp_a = [0, 3, 1, 4, 2, 5, 3, 1, 0, 3, 2, 4, 1, 5, 4, 2]
    arp_b = [0, 2, 4, 5, 4, 2, 0, 3, 1, 3, 5, 3, 1, 4, 2, 4]
    accent = [1.0, .45, .6, .45, .8, .45, .6, .45] * 2
    kicks = []
    for b in range(bars):
        name = prog[b]
        root, tones, padn = CH[name]
        section2 = b >= 8
        # --- arp (16ths)
        pat = arp_a if (b % 2 == 0) else arp_b
        for st in range(16):
            if (not section2) and b < 2 and st % 2 == 1:
                continue  # intro: 8th-note arp only
            vel = accent[st] * (0.9 if section2 else 0.75)
            m = tones[pat[st]] + (12 if (b % 4 == 3 and st >= 12) else 0)
            cut = 2600 + 1400 * (b % 8) / 8.0
            T.layer("arp").add(T.t(b, st) + humanize(r, 2), arp_voice(m, T.step * 0.8, vel, cut, 1.8),
                               ((st % 4) - 1.5) * 0.28)
        # --- bass: driving 8ths, dropout in the last bar of each 8
        for st in range(0, 16, 2):
            if b % 8 == 7 and st >= 8:
                continue
            m = root + (12 if st in (6, 14) and b % 2 == 1 else 0)
            v = 0.9 if st % 4 == 0 else 0.62
            T.layer("bass").add(T.t(b, st), saw_bass(m, T.step * 1.6, v, 380 + 160 * (b % 8) / 8), 0.0)
        # --- drums: heartbeat kick + sparse snare/clap, ticky hats
        kk = (0, 6, 10) if b % 4 != 3 else (0, 6, 10, 14)
        if section2:
            kk = (0, 4, 8, 12) if b % 4 != 3 else (0, 4, 8, 12, 14)
        for st in kk:
            kicks.append(T.t(b, st))
            T.layer("drums").add(T.t(b, st), kick(0.4, 140, 50, 0.07, 0.2, 0.3, 0.9 if st == 0 else 0.75), 0.0)
        T.layer("drums").add(T.t(b, 8) + 0.002, clap(0.7, seed=b + 11), 0.0)
        if section2:
            T.layer("drums").add(T.t(b, 4), rim(0.28), -0.2)
            T.layer("drums").add(T.t(b, 12), rim(0.28), 0.2)
        for st in range(16):
            if st % 2 == 0 and not section2:
                v = 0.3
            else:
                v = 0.2 if st % 4 == 2 else 0.12
            if st % 2 == 1 and not section2 and b < 4:
                continue
            T.layer("hats").add(T.t(b, st), hat(0.05, 0.011, v * (0.8 + 0.4 * r.random()), seed=st * 3 + b), 0.15)
        if b % 2 == 1:
            T.layer("hats").add(T.t(b, 14), hat(0.2, 0.06, 0.3, seed=800 + b), -0.2)
        # --- data blips (random pings, delayed)
        for _ in range(2 if b % 2 else 1):
            st = int(r.integers(0, 16))
            m = int(r.choice(tones)) + 24
            T.layer("blip").add(T.t(b, st), lead_blip(m, T.step * 0.5, 0.45), float(r.uniform(-0.7, 0.7)))
        # --- lead motif bars (section 2): a short minor line
    motif = {  # bar -> list of (step, midi, len)
        8: [(0, 76, 3), (4, 74, 2), (6, 71, 6)], 10: [(0, 72, 3), (4, 76, 2), (6, 74, 6)],
        12: [(0, 69, 3), (4, 72, 2), (6, 71, 4), (12, 64, 2)], 14: [(0, 71, 2), (3, 73, 2), (6, 75, 2), (8, 78, 5)],
    }
    for b, notes in motif.items():
        for st, m, ln in notes:
            T.layer("lead").add(T.t(b, st), lead_blip(m, ln * T.step * 0.9, 0.55), 0.1)
    # --- pads: slow filter (cycle spans 8 bars -> loops cleanly because each pad note starts at bar 0/8 etc.)
    for b in range(0, bars, 2):
        root, tones, padn = CH[prog[b]]
        dur = 2 * 16 * T.step
        for m in padn:
            lfo = lambda n, ph=b: 0.7 + 0.5 * (0.5 - 0.5 * np.cos(TAU * np.arange(n) / n))
            T.layer("pad").add(T.t(b, 0), pad_voice(m, dur - 0.8, 0.9, 1.6, 1500, cut_lfo=lfo, vel=0.42),
                               float(r.uniform(-0.5, 0.5)))
        T.layer("pad").add(T.t(b, 0), sub_bass(root, dur, 0.5), 0.0)
    # --- noisy air texture w/ slow swell (periodic)
    n = T.L
    t = tarr(n)
    air = fft_noise(n, 400, 7000, seed=3, slope=-3) * 0.05 * (0.6 + 0.4 * np.sin(TAU * 2 * np.arange(n) / n))
    air2 = fft_noise(n, 400, 7000, seed=4, slope=-3) * 0.05 * (0.6 + 0.4 * np.sin(TAU * 2 * np.arange(n) / n + 1))
    T.layer("air").add(0, np.stack([air, air2], axis=1))
    duck = duck_curve(T.L, kicks, 0.3, 0.12)
    mixes = {
        "arp": dict(lvl=-24, rev=0.18, dly=0.24, duck=True), "bass": dict(lvl=-25, duck=True),
        "drums": dict(lvl=-24, rev=0.1), "hats": dict(lvl=-38, rev=0.05),
        "blip": dict(lvl=-35, rev=0.3, dly=0.45), "lead": dict(lvl=-30, rev=0.35, dly=0.3),
        "pad": dict(lvl=-30, rev=0.32, duck=True), "air": dict(lvl=-42),
    }
    x = T.render(mixes, dly_time=T.step * 3, dly_fb=0.42, rev=(2.8, 0.02, 3800), wobble=False, duck=duck)
    x = finalize(x, "campusos_tension", -14.0, saturation=1.3)
    return x


# ================================================================== 3. NIGHT TOWN
def night_town():
    bpm, bars = 72, 16
    T = Track("night_town", bpm, bars, seed=99)
    r = T.r
    CH = {
        "Dm9": (38, [50, 53, 57, 60, 64], [62, 65, 69, 72]),
        "Bbmaj9": (34, [50, 53, 58, 62, 65], [58, 62, 65, 69]),
        "Fmaj9": (41, [48, 52, 57, 60, 64], [57, 60, 64, 67]),
        "Am7": (33, [48, 52, 55, 59, 64], [57, 60, 64, 67]),
        "Gm9": (43, [50, 53, 58, 60, 62], [58, 62, 65, 69]),
        "Csus": (36, [48, 55, 57, 62, 64], [55, 60, 62, 67]),
    }
    prog = ["Dm9", "Bbmaj9", "Fmaj9", "Am7"] * 3 + ["Dm9", "Gm9", "Fmaj9", "Csus"]
    bell_pat = [0, 2, 4, 3, 1, 3, 2, 4]  # per 8th
    for b in range(bars):
        name = prog[b]
        root, tones, padn = CH[name]
        # bell arpeggio (8ths) with gaps
        for i in range(8):
            if (b % 4 == 0 and i == 5) or (b % 8 == 7 and i > 3) or (b < 2 and i % 2):
                continue
            m = tones[bell_pat[i] % len(tones)] + 24
            T.layer("bells").add(T.t(b, i * 2) + humanize(r, 6), bell_note(m, vel=0.38 + 0.2 * (i % 4 == 0)), ((i % 4) - 1.5) * 0.4)
        # bass: one long note a bar, octave pickup on the 4
        T.layer("bass").add(T.t(b, 0), sub_bass(root, 14 * T.step, 0.95, 1.4), 0.0)
        if b % 2 == 1:
            T.layer("bass").add(T.t(b, 12), sub_bass(root + 7, 3 * T.step, 0.6, 1.4), 0.0)
        # soft half-time drums
        T.layer("drums").add(T.t(b, 0), kick(0.55, 90, 42, 0.12, 0.35, 0.05, 0.8), 0.0)
        if b % 2 == 1 or b >= 4:
            T.layer("drums").add(T.t(b, 10), kick(0.4, 90, 42, 0.12, 0.2, 0.04, 0.45), 0.0)
        T.layer("drums").add(T.t(b, 8) + 0.003, snare(0.4, 170, 0.14, 0.4, 3000, seed=b + 5), 0.0)
        if b >= 4:
            for st in range(0, 16, 2):
                T.layer("hats").add(T.t(b, st) + humanize(r, 4), hat(0.06, 0.012, 0.18 if st % 4 == 0 else 0.1, seed=st + b * 5, lo=8000), 0.35)
        if b % 4 == 3:
            T.layer("hats").add(T.t(b, 14), hat(0.35, 0.09, 0.2, seed=700 + b, lo=6000), -0.3)
    # pads: 4 notes, 2 voices spread, whole bar
    for b in range(bars):
        root, tones, padn = CH[prog[b]]
        if b % 2 == 0 or prog[b] != prog[b - 1]:
            pass
    for b in range(0, bars):
        root, tones, padn = CH[prog[b]]
        for i, m in enumerate(padn):
            lfo = lambda n: 0.75 + 0.35 * np.sin(TAU * 1 * np.arange(n) / n - 1.0)
            T.layer("pad").add(T.t(b, 0), widen(pad_voice(m, 16 * T.step + 0.5, 0.7, 1.6, 1600, cut_lfo=lfo, vel=0.4), 0.2 + 0.05 * i, 3.5), 0.0)
    # Tide Clock: low distant bell on bar 1 and bar 9
    for b in (0, 8):
        T.layer("tide").add(T.t(b, 0), bell(float(mtof(38 - 12 + 12)), dur=6.0, tc=2.4, bright=0.35, gain=0.7), 0.0)
    # night air
    n = T.L
    ar = fft_noise(n, 300, 5000, seed=13, slope=-6) * 0.025
    al = fft_noise(n, 300, 5000, seed=14, slope=-6) * 0.025
    T.layer("air").add(0, np.stack([ar, al], axis=1))
    kicks = [T.t(b, 0) for b in range(bars)]
    duck = duck_curve(T.L, kicks, 0.18, 0.2)
    mixes = {
        "bells": dict(lvl=-29, rev=0.55, dly=0.5), "bass": dict(lvl=-25),
        "drums": dict(lvl=-26, rev=0.2), "hats": dict(lvl=-40, rev=0.1),
        "pad": dict(lvl=-27, rev=0.4, duck=True), "tide": dict(lvl=-40, rev=0.5), "air": dict(lvl=-42),
    }
    x = T.render(mixes, dly_time=T.step * 3, dly_fb=0.45, rev=(3.4, 0.03, 4200), wobble=True, wob_depth=0.7, duck=duck)
    x = finalize(x, "night_town", -14.0, saturation=1.1)
    return x


# ================================================================== STINGERS
def render_oneshot(parts, tail=2.5, rev=None, rev_send=0.3, target_peak=-3.0):
    """parts: list of (start_s, mono_or_stereo array, gain). Returns stereo with optional reverb."""
    end = max(s + len(a) / SR for s, a, g in parts) + tail
    n = int(end * SR)
    dry = np.zeros((n, 2))
    for s, a, g in parts:
        a = to_stereo(a) if a.ndim == 1 else a
        i = int(s * SR)
        k = min(len(a), n - i)
        dry[i:i + k] += a[:k] * g
    out = dry
    if rev:
        out = dry + reverb(dry, *rev) * rev_send * 8
    return out


def stingers():
    outs = {}
    # discovery: evidence found. Mysterious rising bell figure, resolves up
    notes = [(0.00, 69), (0.16, 72), (0.32, 76), (0.48, 79), (0.80, 83)]
    parts = [(s, bell(float(mtof(m)), 2.6, 1.0, 0.8, 0.5), 1.0) for s, m in notes]
    parts.append((0.0, pad_voice(57, 1.8, 0.35, 1.6, 1500, vel=0.4), 0.8))
    parts.append((0.0, pad_voice(64, 1.8, 0.35, 1.6, 1500, vel=0.4), 0.8))
    parts.append((0.0, sub_bass(45, 1.5, 0.7), 0.7))
    x = render_oneshot(parts, 1.5, (2.2, 0.01, 6000), 0.5)
    outs["stinger_discovery"] = x
    # mission complete: warm major resolution w/ epiano + pad + soft kick
    ch = [57, 60, 64, 67, 71]
    parts = []
    for i, m in enumerate(ch):
        parts.append((i * 0.07, epiano(m, 1.8, 0.8), 0.9))
    parts.append((0.0, sub_bass(41, 2.0, 0.8), 0.9))
    parts.append((0.0, kick(0.5, 100, 48, 0.1, 0.3, 0.1, 0.8), 0.8))
    for i, m in enumerate([72, 76, 79, 84]):
        parts.append((0.45 + i * 0.12, bell(float(mtof(m)), 2.2, 0.8, 0.7, 0.45), 1.0))
    for m in (60, 64, 67, 71):
        parts.append((0.0, pad_voice(m, 2.2, 0.25, 1.8, 2200, vel=0.4), 0.7))
    outs["stinger_mission_complete"] = render_oneshot(parts, 1.8, (2.4, 0.015, 5500), 0.45)
    # alert / caught: dissonant swell + low hit + tritone pulses
    parts = []
    for m in (45, 51, 57, 63):
        parts.append((0.0, pad_voice(m, 1.3, 0.12, 1.6, 900, detune=(-18, 0, 18), vel=0.55), 0.9))
    n = int(2.2 * SR)
    t = tarr(n)
    swell = bp(noise(n, 77), 200, 2500, 2) * (t / 2.2) ** 2 * 0.5
    parts.append((0.0, swell, 0.8))
    parts.append((1.15, kick(0.9, 80, 32, 0.3, 0.6, 0.35, 1.0), 1.0))
    parts.append((1.15, sub_bass(28, 1.5, 0.9), 0.9))
    for i in range(3):
        parts.append((0.0 + i * 0.4, lead_blip(81 if i % 2 == 0 else 75, 0.15, 0.4), 0.7))
    outs["stinger_alert_caught"] = render_oneshot(parts, 2.0, (2.6, 0.01, 3500), 0.5)
    # access granted: bright digital fanfare for hack/lab success
    parts = []
    for i, m in enumerate([64, 67, 71, 76, 79, 83]):
        parts.append((i * 0.075, arp_voice(m + 12 * (i > 3), 0.2, 0.95, 4500, 1.5), 0.9))
        parts.append((i * 0.075, bell(float(mtof(m + 12)), 1.6, 0.7, 0.8, 0.3), 1.0))
    for m in (52, 59, 64, 67):
        parts.append((0.45, pad_voice(m, 1.0, 0.1, 1.4, 2800, vel=0.5), 0.8))
    parts.append((0.45, sub_bass(40, 1.1, 0.8), 0.8))
    outs["stinger_access_granted"] = render_oneshot(parts, 1.4, (1.8, 0.01, 6000), 0.4)
    for name, x in outs.items():
        x = trim_silence(x, -55, 0.05)
        x = master(x, -15.0, -1.5, passes=3)
        # fade tail
        x = fade(x, 0.002, 0.25)
        write_ogg(os.path.join(OUT, name + ".ogg"), x, 6)


# ================================================================== main
def save_loop(name, x):
    p = os.path.join(OUT, name + ".ogg")
    write_ogg(p, x, 6)


if __name__ == "__main__":
    which = sys.argv[1:] or ["campus_day", "campusos_tension", "night_town", "stingers"]
    for w in which:
        print("==", w)
        if w == "stingers":
            stingers()
        else:
            save_loop(w, globals()[w]())
