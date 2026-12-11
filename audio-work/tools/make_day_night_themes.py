"""Day and night walking-around themes for Harbor End / Harbor State.

They share one whistleable hook (the "Tide Clock" tune) in G major, so the switch
from day to night still feels like the same town. Day is a bright Fable-tavern
jaunt (lute, recorder, light percussion). Night is the same tune, slower and
sparser: soft keys, gentle bass, a few starry chimes. Cozy and safe, never grim.
No choirs, no horror stingers, no drones.

Lengths are matched (~71.1 s). Loops are sample-exact (circular buffers + wrapped
reverb). Target -14 LUFS, -1.5 dBFS ceiling.

Run: python3 make_day_night_themes.py [day|night|sting|preview|all]
  -> ../music/harbor_day_theme.ogg
  -> ../music/harbor_night_theme.ogg
  -> ../music/harbor_sunset_sting.ogg
  -> ../previews/day_night_preview.mp3

Original, made by MELON DIABLO for Issac Davis.
"""
import os, sys, subprocess, tempfile
import numpy as np
import soundfile as sf
from synthlib import *
from music_core import Track, humanize, epiano, pad_voice, sub_bass
from make_block_theme import pluck, flute, woodblock

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.path.join(HERE, "..", "music")
PREV = os.path.join(HERE, "..", "previews")

# Day 32 bars @ 108 BPM and night 24 bars @ 81 BPM land on the same sample count
# (3,136,000 samples = 71.111... s at 44.1 kHz), so the preview slices line up
# and the two loops feel like a pair.
DAY_BPM, DAY_BARS = 108, 32
NIGHT_BPM, NIGHT_BARS = 81, 24


# --------------------------------------------------------------------------- instruments
def recorder(m, gate, vel=0.7, scoop=True):
    """Breathy recorder / tin whistle: almost a sine, a little air, gentle vibrato."""
    f = float(mtof(m))
    env = adsr(gate, 0.018 if scoop else 0.012, 0.25, 0.82, 0.12)
    n = len(env)
    t = tarr(n)
    # tiny upward scoop into the note, then steady
    start = 0.97 if scoop else 1.0
    glide = start + (1 - start) * np.minimum(t / 0.045, 1)
    vib = 1 + 0.005 * np.sin(TAU * 5.4 * t) * np.minimum(np.maximum(t - 0.12, 0) / 0.25, 1)
    ph = np.cumsum(TAU * f * glide * vib / SR)
    y = np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)
    # a hint of even-harmonic "wood" and a little breath
    y += 0.05 * np.sin(4 * ph) * np.exp(-t / 0.3)
    breath = bp(noise(n, int(m * 11 + 3)), max(f * 0.8, 400), min(f * 6, 10000), 1) * 0.07
    y = (y + breath) * env * vel
    # soft low-pass so it never gets shrill on the high D/E
    y = lp(y, min(6500, f * 8), 2)
    return y


def lute_bass(m, gate, vel=0.9):
    """Warm plucked bass (more 'acoustic' than a synth sub)."""
    f = float(mtof(m))
    env = adsr(gate, 0.006, 0.18, 0.55, 0.14)
    n = len(env)
    t = tarr(n)
    y = np.sin(TAU * f * t) + 0.28 * np.sin(TAU * 2 * f * t) * np.exp(-t / 0.18)
    y += 0.08 * np.sin(TAU * 3 * f * t) * np.exp(-t / 0.08)
    click = hp(noise(n, int(m + 20)), 1500) * np.exp(-t / 0.004) * 0.12
    y = (y + click) * env * vel
    return sat(y, 1.2)


def bodhran(dur=0.28, f=86, vel=0.8, seed=1):
    """Soft hand-drum: low thud + a little skin slap. Not an electronic kick."""
    n = int(dur * SR)
    t = tarr(n)
    fr = f * (1 + 0.55 * np.exp(-t / 0.018))
    y = np.sin(np.cumsum(TAU * fr / SR)) * np.exp(-t / 0.09)
    y += 0.45 * lp(noise(n, seed), 700, 2) * np.exp(-t / 0.022)
    y += 0.15 * bp(noise(n, seed + 3), 1200, 4000, 2) * np.exp(-t / 0.008)
    return y * vel * np.minimum(t / 0.0015, 1)


def tambourine(dur=0.22, vel=0.5, seed=2):
    n = int(dur * SR)
    t = tarr(n)
    jingles = np.zeros(n)
    for k, f0 in enumerate((4200, 5300, 6400, 7800)):
        jingles += np.sin(TAU * f0 * t + k) * np.exp(-t / 0.07) * (0.5 + 0.5 * (k % 2))
    hiss = bp(noise(n, seed), 4000, 12000, 2) * np.exp(-t / 0.05)
    return (0.35 * jingles + 0.8 * hiss) * vel * np.minimum(t / 0.001, 1)


def chime(m, dur=2.4, vel=0.5, tc=1.3):
    """Single starry chime (short, decaying — not a drone)."""
    return bell(float(mtof(m)), dur=dur, tc=tc, bright=0.45, gain=vel)


def qa(x, name, loop=True):
    pk = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
    lu = lufs(x)
    msg = f"  QA {name}: {len(x)/SR:.3f}s  {x.shape[1]}ch  LUFS {lu:.2f}  peak {pk:.2f} dBFS"
    if loop:
        step = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
        jump = np.max(np.abs(x[0] - x[-1]))
        ratio = jump / max(step, 1e-9)
        msg += f"  seam {ratio:.2f}x (jump {jump:.4f}, p99 step {step:.4f})"
        if ratio > 1.5:
            msg += "  ** SEAM WARM **"
        if pk > -1.4:
            msg += "  ** PEAK HIGH **"
    print(msg)
    return lu, pk


# --------------------------------------------------------------------------- shared tune
# The hook: four bars in G major, meant to be whistled on a walk to class.
#  "G-A-B-D, A-G-E-D,  G-B-D-E-D-B,  A — G"
# Numbers are 16th-note steps and lengths.
HOOK = [
    [(0, 67, 2), (2, 69, 2), (4, 71, 2), (6, 74, 6), (14, 71, 2)],
    [(0, 69, 2), (2, 67, 2), (4, 64, 4), (8, 62, 8)],
    [(0, 67, 2), (4, 71, 2), (8, 74, 2), (10, 76, 2), (12, 74, 2), (14, 71, 2)],
    [(0, 69, 6), (6, 71, 2), (8, 67, 8)],
]
# A cheerful climb that answers the hook, still in the same key.
BRIDGE = [
    [(0, 76, 4), (4, 74, 4), (8, 71, 4), (12, 69, 4)],
    [(0, 67, 4), (4, 69, 4), (8, 71, 4), (12, 74, 4)],
    [(0, 76, 4), (4, 79, 4), (8, 76, 4), (12, 74, 4)],
    [(0, 71, 4), (4, 69, 4), (8, 67, 8)],
]
# Chord book: (bass MIDI, triad/extensions for lute and pads)
CH = {
    "G":     (43, [55, 59, 62]),
    "Gmaj7": (43, [55, 59, 62, 66]),
    "C":     (36, [52, 55, 60]),
    "Cmaj7": (36, [52, 55, 59, 60]),
    "D":     (38, [50, 54, 57]),
    "D7":    (38, [50, 54, 57, 60]),
    "Dsus":  (38, [50, 55, 57]),
    "Em":    (40, [52, 55, 59]),
    "Em7":   (40, [52, 55, 59, 62]),
    "Am":    (33, [52, 57, 60]),
    "Am7":   (33, [52, 55, 57, 60]),
}


def add_melody(T, layer, voice, bars, start_bar, melody, vel=0.7, pan=-0.15, swing=0.0):
    r = T.r
    for i, phrase in enumerate(melody):
        b = start_bar + i
        if b >= bars:
            return
        for st, m, ln in phrase:
            tt = T.t(b, st, swing) + humanize(r, 5)
            T.layer(layer).add(tt, voice(m, ln * T.step * 0.92, vel), pan)


# =========================================================================== DAY
def harbor_day():
    T = Track("harbor_day_theme", DAY_BPM, DAY_BARS, seed=21)
    r = T.r
    sw = 0.18
    # 32-bar form: hook, hook fuller, bridge, hook with a soft landing so the
    # loop-back feels fresh (the "pleasant to leave on" lesson).
    prog = (
        ["G", "C", "G", "D"] * 2 +          # 0-7   hook, light
        ["G", "C", "G", "D"] +              # 8-11  hook, fuller
        ["G", "C", "D7", "G"] +             # 12-15 hook, tiny lift
        ["Em", "C", "G", "D"] +             # 16-19 bridge
        ["Am", "Em", "C", "D"] +            # 20-23 climb back
        ["G", "C", "G", "D"] +              # 24-27 hook return
        ["G", "C", "D", "G"]                # 28-31 soft landing
    )
    assert len(prog) == DAY_BARS
    kicks = []
    for b, name in enumerate(prog):
        root, tones = CH[name]
        thin = b < 8 or b >= 28          # intro and coda stay lighter
        # --- lute: bass-note feel is in a separate bass layer; here the chords
        # off-beat "chops" on 2 and 4, plus a rolling arpeggio on the ands
        chops = (4, 12)
        for st in chops:
            for i, m in enumerate(tones):
                tt = T.t(b, st, sw) + i * 0.008 + humanize(r, 4)
                T.layer("lute").add(tt, pluck(m + 12, T.step * 3.2, 0.5 if thin else 0.62,
                                              0.48, b * 17 + st + i), (i - 1) * 0.4)
        # light rolling 8ths on later hook statements
        if 8 <= b < 28:
            for st in (2, 6, 10, 14):
                m = tones[(st // 2) % len(tones)] + 12
                T.layer("lute").add(T.t(b, st, sw) + humanize(r, 4),
                                    pluck(m, T.step * 1.6, 0.28, 0.55, 400 + b * 5 + st), 0.35)
        # --- bass: roots on 1, fifth (or walking tone) on 3
        T.layer("bass").add(T.t(b, 0, sw), lute_bass(root, T.step * 7.2, 0.9), 0.0)
        fifth = root + (7 if (root + 7) <= 50 else -5)
        walk = fifth if b % 4 != 3 else root + 2   # approaching the next chord
        T.layer("bass").add(T.t(b, 8, sw) + humanize(r, 3), lute_bass(walk, T.step * 6.5, 0.75), 0.0)
        if not thin and b % 2 == 1:
            T.layer("bass").add(T.t(b, 12, sw), lute_bass(root, T.step * 3.2, 0.55), 0.0)
        # --- percussion
        kicks.append(T.t(b, 0, sw))
        T.layer("perc").add(T.t(b, 0, sw), bodhran(0.3, 84, 0.75 if not thin else 0.55, seed=b + 1), 0.0)
        if not thin:
            T.layer("perc").add(T.t(b, 8, sw) + 0.004, bodhran(0.22, 90, 0.45, seed=b + 40), 0.0)
        # woodblock answers, sparingly (not a horse joke every bar)
        if b % 4 == 1 or b % 8 == 6:
            T.layer("perc").add(T.t(b, 6, sw), woodblock(1250, 0.4), 0.25)
            T.layer("perc").add(T.t(b, 14, sw), woodblock(980, 0.32), -0.2)
        # shaker 8ths; tambourine on 2 and 4 once the arrangement opens up
        for st in range(0, 16, 2):
            v = 0.32 if st % 4 == 0 else 0.20
            if thin:
                v *= 0.65
            T.layer("shaker").add(T.t(b, st, sw) + humanize(r, 3),
                                  hat(0.06, 0.02, v, seed=st + b * 3, lo=5500), 0.2)
        if b >= 8 and b < 28:
            T.layer("shaker").add(T.t(b, 4, sw), tambourine(0.2, 0.35, seed=b * 9), 0.4)
            T.layer("shaker").add(T.t(b, 12, sw), tambourine(0.2, 0.28, seed=b * 9 + 1), -0.3)
        # a little high lute sparkle on the last bar of each 8, not a brass fanfare
        if b % 8 == 7:
            for i, m in enumerate((71, 74, 79)):
                T.layer("sparkle").add(T.t(b, 10 + i * 2, sw),
                                       chime(m + 12, 1.1, 0.35, 0.4), (i - 1) * 0.3)

    # --- the hook, four times, with the bridge in the middle
    # 0-3 light whistle, 4-7 same, 8-15 fuller (whistle + a quiet flute octave),
    # 16-23 bridge, 24-27 hook return, 28-31 half-hook then rest
    add_melody(T, "lead", recorder, DAY_BARS, 0, HOOK, vel=0.68, pan=-0.12, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 4, HOOK, vel=0.70, pan=-0.10, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 8, HOOK, vel=0.74, pan=-0.08, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 12, HOOK, vel=0.74, pan=-0.08, swing=sw)
    add_melody(T, "octave", flute, DAY_BARS, 8, HOOK, vel=0.32, pan=0.35, swing=sw)
    add_melody(T, "octave", flute, DAY_BARS, 12, HOOK, vel=0.32, pan=0.35, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 16, BRIDGE, vel=0.70, pan=-0.05, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 20, BRIDGE, vel=0.68, pan=-0.05, swing=sw)
    add_melody(T, "lead", recorder, DAY_BARS, 24, HOOK, vel=0.72, pan=-0.10, swing=sw)
    # coda: first two bars of the hook, then a held G
    add_melody(T, "lead", recorder, DAY_BARS, 28, HOOK[:2], vel=0.58, pan=-0.12, swing=sw)
    T.layer("lead").add(T.t(30, 0, sw), recorder(67, 14 * T.step, 0.55, scoop=False), -0.1)

    # a very light pad under the later half so the town feels sunny, not empty
    for b in range(8, 28, 2):
        root, tones = CH[prog[b]]
        for m in tones[:3]:
            T.layer("pad").add(T.t(b, 0), pad_voice(m + 12, 2 * 16 * T.step - 0.8,
                                                    0.8, 1.2, 2200, vel=0.35), 0.0)

    duck = duck_curve(T.L, kicks, 0.14, 0.12)
    mixes = {
        "lead":    dict(lvl=-22, rev=0.28, dly=0.10),
        "octave":  dict(lvl=-30, rev=0.35, dly=0.18),
        "lute":    dict(lvl=-26, rev=0.18, duck=True),
        "bass":    dict(lvl=-25),
        "perc":    dict(lvl=-27, rev=0.10),
        "shaker":  dict(lvl=-37, rev=0.06),
        "sparkle": dict(lvl=-33, rev=0.40),
        "pad":     dict(lvl=-34, rev=0.30, duck=True),
    }
    x = T.render(mixes, dly_time=T.step * 3, dly_fb=0.28, rev=(1.9, 0.016, 5500),
                 wobble=False, duck=duck)
    x = lp(x, 12000, 2)
    x = sat(x * 0.95, 1.08)
    x = master(x, -14.0, -2.0, wrap=True)
    qa(x, "harbor_day_theme", loop=True)
    return x


# =========================================================================== NIGHT
def harbor_night():
    T = Track("harbor_night_theme", NIGHT_BPM, NIGHT_BARS, seed=22)
    r = T.r
    # Same hook, warmer chords, 24 bars (slower tempo keeps the same length).
    # Soft landing in the last four bars so the loop eases back in.
    prog = (
        ["Gmaj7", "Cmaj7", "Gmaj7", "Dsus"] +   # 0-3   hook, quiet
        ["Gmaj7", "Cmaj7", "Gmaj7", "D"] +      # 4-7   hook
        ["Gmaj7", "Cmaj7", "Em7", "Dsus"] +     # 8-11  hook, a little fuller
        ["Em7", "Cmaj7", "Gmaj7", "D"] +        # 12-15 a soft turn (cousin of the bridge)
        ["Gmaj7", "Cmaj7", "Gmaj7", "Dsus"] +   # 16-19 hook return
        ["Gmaj7", "Cmaj7", "Dsus", "Gmaj7"]     # 20-23 rest
    )
    assert len(prog) == NIGHT_BARS
    for b, name in enumerate(prog):
        root, tones = CH[name]
        # long, gentle bass notes (whole-bar, with a lift into the next chord)
        T.layer("bass").add(T.t(b, 0), sub_bass(root, 15 * T.step, 0.8, 1.3), 0.0)
        if b % 2 == 1:
            T.layer("bass").add(T.t(b, 12), sub_bass(root + 7, 3.5 * T.step, 0.45, 1.3), 0.0)
        # soft keys: a slow broken chord, not a groove
        spread = [0, 3, 8, 11]
        for i, m in enumerate(tones):
            st = spread[i % len(spread)]
            T.layer("keys").add(T.t(b, st) + humanize(r, 8),
                                epiano(m + 12, 14 * T.step, 0.55 - 0.05 * i, 0.7),
                                (i / max(len(tones) - 1, 1)) * 1.2 - 0.6)
        # warm pad, one per bar, mid-range (no low drone)
        for m in tones[:3]:
            T.layer("pad").add(T.t(b, 0), pad_voice(m + 12, 16 * T.step + 0.4,
                                                    0.9, 1.6, 1600, vel=0.38),
                               float(r.uniform(-0.35, 0.35)))
        # starry chimes: only on a few bars, on real chord tones, decaying away
        if b in (0, 4, 8, 12, 16, 20):
            top = [74, 79, 83][b // 8 % 3]     # D5, G5, B5
            T.layer("chimes").add(T.t(b, 0), chime(top, 2.8, 0.42, 1.5), -0.4)
        if b in (3, 7, 11, 15, 19):
            T.layer("chimes").add(T.t(b, 8), chime(71, 2.2, 0.30, 1.2), 0.45)  # B4
        # the very softest tick, once a bar, like a distant Tide Clock — not a beat
        if b % 2 == 0:
            T.layer("tick").add(T.t(b, 0), chime(67, 1.2, 0.16, 0.5), 0.0)

    # hook on soft keys (the same notes as day), doubled with a very quiet recorder
    def soft_key(m, gate, vel=0.7, scoop=False):
        return epiano(m, min(gate, 1.8), vel, 0.65)

    add_melody(T, "hook", soft_key, NIGHT_BARS, 0, HOOK, vel=0.70, pan=0.12)
    add_melody(T, "hook", soft_key, NIGHT_BARS, 4, HOOK, vel=0.72, pan=0.10)
    add_melody(T, "hook", soft_key, NIGHT_BARS, 8, HOOK, vel=0.74, pan=0.08)
    add_melody(T, "hook", soft_key, NIGHT_BARS, 16, HOOK, vel=0.68, pan=0.10)
    # quiet recorder in the middle statement only, so night stays mostly keys + chimes
    add_melody(T, "whistle", recorder, NIGHT_BARS, 8, HOOK, vel=0.38, pan=-0.25)
    # a hint of the bridge, played as chimes rather than a busy lead
    for i, phrase in enumerate(BRIDGE):
        b = 12 + i
        for st, m, ln in phrase:
            if st % 4 == 0:      # half as many notes: dreamy, not busy
                T.layer("chimes").add(T.t(b, st), chime(m + 12, 1.8, 0.28, 0.9), 0.25)
    # coda: first two bars of the hook, then a long G
    add_melody(T, "hook", soft_key, NIGHT_BARS, 20, HOOK[:2], vel=0.55, pan=0.1)
    T.layer("hook").add(T.t(22, 0), epiano(67, 14 * T.step, 0.5, 0.55), 0.0)
    T.layer("chimes").add(T.t(22, 0), chime(79, 3.0, 0.35, 1.6), -0.2)

    # a little night air (band-limited, looping, not a drone)
    n = T.L
    air_l = fft_noise(n, 400, 4000, seed=19, slope=-6) * 0.02
    air_r = fft_noise(n, 400, 4000, seed=20, slope=-6) * 0.02
    T.layer("air").add(0, np.stack([air_l, air_r], axis=1))

    mixes = {
        "hook":    dict(lvl=-23, rev=0.40, dly=0.22),
        "whistle": dict(lvl=-32, rev=0.45, dly=0.28),
        "keys":    dict(lvl=-27, rev=0.35),
        "bass":    dict(lvl=-26),
        "pad":     dict(lvl=-30, rev=0.45),
        "chimes":  dict(lvl=-31, rev=0.55, dly=0.30),
        "tick":    dict(lvl=-40, rev=0.30),
        "air":     dict(lvl=-44),
    }
    x = T.render(mixes, dly_time=T.step * 3, dly_fb=0.38, rev=(3.0, 0.03, 4200),
                 wobble=False)
    x = lp(x, 10000, 2)
    x = sat(x * 0.95, 1.05)
    x = master(x, -14.0, -2.0, wrap=True)
    qa(x, "harbor_night_theme", loop=True)
    return x


# =========================================================================== SUNSET STING
def harbor_sunset():
    """One-shot: the hook's first climb, then the notes settle into a warm G chord
    with chimes — day handing the tune to night. About 8 seconds, no choir."""
    step = 60.0 / DAY_BPM / 4
    parts = []
    # whistle the opening G-A-B-D, a little slower each note
    times = [0.00, 0.22, 0.46, 0.72]
    notes = [67, 69, 71, 74]
    durs  = [0.28, 0.28, 0.32, 1.10]
    for t, m, d in zip(times, notes, durs):
        parts.append((t, recorder(m, d, 0.7), 1.0))
    # lute answers underneath
    for i, m in enumerate([55, 59, 62, 67]):
        parts.append((0.05 + i * 0.12, pluck(m, 1.4, 0.55, 0.4, 80 + i), 0.7))
    # the held D blooms into a G major 9 (G B D A), soft keys + chimes
    bloom = 1.55
    for i, m in enumerate([43, 55, 59, 62, 69, 74]):
        parts.append((bloom + i * 0.07, epiano(m + (12 if m >= 55 else 0), 2.4, 0.55, 0.6), 0.8))
    for i, m in enumerate([74, 79, 83, 86]):
        parts.append((bloom + 0.15 + i * 0.18, chime(m, 3.0, 0.4, 1.5), 0.9))
    parts.append((bloom, sub_bass(43, 2.8, 0.7, 1.3), 0.7))
    # a last quiet whistle G, as if someone is still humming on the way home
    parts.append((3.4, recorder(67, 2.4, 0.4, scoop=False), 0.8))

    end = max(s + (len(a) if a.ndim == 1 else len(a)) / SR for s, a, g in parts) + 1.8
    n = int(end * SR)
    dry = np.zeros((n, 2))
    for s, a, g in parts:
        a = to_stereo(a) if a.ndim == 1 else a
        i = int(s * SR)
        k = min(len(a), n - i)
        dry[i:i + k] += a[:k] * g
    out = dry + reverb(dry, 2.4, 0.02, 5000) * 2.2
    out = hp(out, 30, 2)
    # trim near-silent tail, fade, loudness a touch quieter than the loops
    a = np.max(np.abs(out), axis=1)
    idx = np.where(a > a.max() * 10 ** (-45 / 20))[0]
    out = out[: min(len(out), idx[-1] + int(0.15 * SR))]
    out = fade(out, 0.005, 0.45)
    out = master(out, -16.0, -1.5, passes=3)
    qa(out, "harbor_sunset_sting", loop=False)
    return out


def write_loop(name, x):
    path = os.path.join(MUSIC, name + ".ogg")
    write_ogg(path, x, 6)
    return path


# =========================================================================== PREVIEW
def make_preview():
    """About 60 s: ~25 s of day, the sunset sting, ~25 s of night.
    Built with ffmpeg's concat filter, then set to -16 LUFS."""
    day, _ = sf.read(os.path.join(MUSIC, "harbor_day_theme.ogg"))
    night, _ = sf.read(os.path.join(MUSIC, "harbor_night_theme.ogg"))
    sting, _ = sf.read(os.path.join(MUSIC, "harbor_sunset_sting.ogg"))
    day, night, sting = to_stereo(day), to_stereo(night), to_stereo(sting)

    def slice_fade(x, dur, fin, fout, start=0.0):
        s = int(start * SR)
        n = int(dur * SR)
        y = x[s:s + n].copy()
        if len(y) < n:  # wrap if needed
            y = np.concatenate([y, x[: n - len(y)]], axis=0)
        a, b = int(fin * SR), int(fout * SR)
        y[:a] *= np.linspace(0, 1, a)[:, None]
        y[-b:] *= np.linspace(1, 0, b)[:, None]
        return y

    d = slice_fade(day, 26.7, 0.7, 1.4, start=0.0)
    n = slice_fade(night, 26.7, 1.0, 1.6, start=0.0)
    s = sting.copy()
    s = fade(s, 0.05, 0.35)

    os.makedirs(PREV, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        p_d, p_s, p_n = [os.path.join(td, f) for f in ("d.wav", "s.wav", "n.wav")]
        sf.write(p_d, d.astype(np.float32), SR, subtype="PCM_24")
        sf.write(p_s, s.astype(np.float32), SR, subtype="PCM_24")
        sf.write(p_n, n.astype(np.float32), SR, subtype="PCM_24")
        raw = os.path.join(td, "raw.wav")
        # concat filter (not the concat demuxer): day | sting | night
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", p_d, "-i", p_s, "-i", p_n,
            "-filter_complex",
            "[0:a]asetpts=PTS-STARTPTS[a0];"
            "[1:a]asetpts=PTS-STARTPTS[a1];"
            "[2:a]asetpts=PTS-STARTPTS[a2];"
            "[a0][a1][a2]concat=n=3:v=0:a=1[out]",
            "-map", "[out]", raw,
        ], check=True)
        x, sr = sf.read(raw)
        x = to_stereo(x) if x.ndim == 1 else x
        x = fade(x, 0.01, 0.6)
        x = x * 10 ** ((-16.0 - lufs(x)) / 20)
        x = limiter(x, -1.5)
        mid = os.path.join(td, "norm.wav")
        sf.write(mid, x.astype(np.float32), SR, subtype="PCM_24")
        outp = os.path.join(PREV, "day_night_preview.mp3")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", mid,
            "-c:a", "libmp3lame", "-b:a", "192k",
            "-metadata", "title=Harbor End — day and night themes (MELON DIABLO)",
            outp,
        ], check=True)
    t_sting = len(d) / SR
    t_night = t_sting + len(s) / SR
    print(f"  preview {len(x)/SR:.1f}s  LUFS {lufs(x):.2f}  peak {20*np.log10(np.max(np.abs(x))):.2f} dBFS")
    print(f"    0:00  harbor_day_theme (first {len(d)/SR:.1f} s)")
    print(f"    {t_sting:.1f}  harbor_sunset_sting")
    print(f"    {t_night:.1f}  harbor_night_theme (first {len(n)/SR:.1f} s)")
    return outp


if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    if "all" in which:
        which = ["day", "night", "sting", "preview"]
    if "day" in which:
        print("== harbor_day_theme")
        write_loop("harbor_day_theme", harbor_day())
    if "night" in which:
        print("== harbor_night_theme")
        write_loop("harbor_night_theme", harbor_night())
    if "sting" in which:
        print("== harbor_sunset_sting")
        write_loop("harbor_sunset_sting", harbor_sunset())
    if "preview" in which:
        print("== day_night_preview")
        make_preview()
