"""Remaining first-playable sounds from Peyton's gameplay brief.
Original synth, with a few Kenney CC0 layers on cardboard, cloth, and metal (logged in the manifest).
Playful Fable tone. No choirs, no horror stingers, no drones.
Run: python3 make_brief_sfx.py  ->  ../sfx/boxes, hearing, evidence, trivia, voyage, soda, excalibur
     python3 make_brief_sfx.py preview  ->  ../previews/brief_sfx_preview_v2.mp3
"""
import os, sys, json, subprocess, tempfile
import numpy as np
import soundfile as sf
from synthlib import *
from toys import *
from music_core import epiano, pad_voice, sub_bass, arp_voice
from make_block_theme import pluck, brass, flute
from make_day_night_themes import recorder, chime
from kenney_src import kload, trim

from scipy.signal import resample_poly

# --- review fixes (Dec 5): see review_audio.py findings ---------------------------------------------------
# 1. chime(): the shared FM bell aliased above Nyquist for high notes (alias error only -33..-35 dB under the
#    signal for MIDI 98/100). Render it at 4x the sample rate and decimate.
# 2. Layers that stop before the end of a sound (cymbal, triangle, ...) were cut off dead, leaving ticks at
#    e.g. 2.05 s in the thunderclap. mix()/place() now give every layer a short fade in and out.
# 3. save() band-limits to 12.5 kHz (the FM/triangle partials and white-noise hiss near 13-20 kHz were harsh).
def chime(m, dur=2.4, vel=0.5, tc=1.3, os_=4):
    f = float(mtof(m)); sr = SR * os_; n = int(dur * sr); t = np.arange(n) / sr
    idx = 2.2 * 0.45 * np.exp(-t / (tc * 0.5))
    y = np.sin(TAU * f * t + idx * np.sin(TAU * f * 3.5 * t))
    y += 0.4 * np.sin(TAU * f * 2.0 * t) * np.exp(-t / (tc * 0.6))
    y += 0.25 * np.sin(TAU * f * 5.04 * t) * np.exp(-t / (tc * 0.3))
    y *= np.exp(-t / tc) * np.minimum(t / 0.001, 1)
    k = int(0.01 * sr); y[-k:] *= np.linspace(1, 0, k)
    return resample_poly(y, 1, os_) * vel


def _edge_fades(a, tail_s=0.03, head_s=0.0005):
    a = a.copy()
    n = len(a)
    k = min(int(tail_s * SR), n // 4)
    h = min(int(head_s * SR), n // 8)
    shp = (lambda m: (np.linspace(1, 0, m) if a.ndim == 1 else np.linspace(1, 0, m)[:, None]))
    if k > 1:
        w = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
        a[-k:] *= w if a.ndim == 1 else w[:, None]
    if h > 1:
        w = np.linspace(0, 1, h)
        a[:h] *= w if a.ndim == 1 else w[:, None]
    return a


def triangle(f=3500, dur=1.5, vel=0.5):
    """toys.triangle without the partials above ~10.5 kHz (they rang for a second as thin whistle tones)."""
    n = int(dur * SR); t = tarr(n)
    y = np.sin(TAU * f * t)
    for r, a in ((2.7, 0.5), (4.1, 0.3)):
        if f * r < 10500:
            y = y + a * np.sin(TAU * f * r * t)
    return y * np.exp(-t / 0.6) * np.minimum(t / 0.0006, 1) * vel


HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "..", "sfx")
PREV = os.path.join(HERE, "..", "previews")
LOG = []


def mix(parts, tail=0.25):
    end = max(t + (len(a) if a.ndim == 1 else len(a)) / SR for t, a, g in parts) + tail
    n = int(end * SR)
    out = np.zeros((n, 2))
    for t, a, g in parts:
        a = _edge_fades(to_stereo(a) if a.ndim == 1 else a)
        i = int(t * SR)
        k = min(len(a), n - i)
        if k > 0:
            out[i:i + k] += a[:k] * g
    return out


def place(buf, t0, sig, g=1.0, p=None):
    a = pan(sig, p) if (sig.ndim == 1 and p is not None) else (to_stereo(sig) if sig.ndim == 1 else sig)
    a = _edge_fades(a)
    i = int(t0 * SR)
    k = min(len(a), len(buf) - i)
    if k > 0:
        buf[i:i + k] += a[:k] * g


def save(rel, x, src, **kw):
    kw.setdefault("long_lufs", -18.0)
    kw.setdefault("ceil", -2.0)
    x = lp(to_stereo(x) if x.ndim == 1 else x, 12500, 4)
    fi = int(0.0015 * SR)
    x = x.copy(); x[:fi] *= np.linspace(0, 1, fi)[:, None]
    y = finish(x, **kw)
    path = os.path.join(SFX, rel + ".ogg")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_ogg(path, y, 6)
    LOG.append(("sfx/" + rel + ".ogg", round(len(y) / SR, 3), src))
    return y


def K(pack, name, dur=None, cut=None):
    x = kload(pack, name)
    if cut:
        x = lp(x, cut, 1)
    if dur:
        x = x[: int(dur * SR)]
    return trim(x, -42)


# ---------------------------------------------------------------- cardboard / paper / tape
def rustle(dur, seed=1, lo=600, hi=4500, nclicks=None):
    n = int(dur * SR)
    t = tarr(n)
    r = np.random.default_rng(seed)
    y = bp(noise(n, seed), lo, hi, 2) * (0.5 + 0.5 * np.sin(np.pi * np.clip(t / dur, 0, 1)))
    clicks = np.zeros(n)
    for _ in range(nclicks if nclicks is not None else int(dur * 50)):
        i = int(r.integers(0, max(n - 80, 1)))
        w = int(r.uniform(0.001, 0.01) * SR)
        w = min(w, n - i)
        clicks[i:i + w] += r.uniform(0.25, 1.0) * np.exp(-np.arange(w) / max(w / 3, 1)) * (1 if r.random() > 0.5 else -1)
    return y * 0.45 + bp(clicks, 900, 9000, 1) * 0.9


def tape_rip(dur=0.85, seed=7):
    n = int(dur * SR)
    t = tarr(n)
    # a tearing band of noise that climbs, then a last sticky snap
    fc = np.interp(t, [0, dur * 0.7, dur], [1500, 5500, 2500])
    y = tv_lowpass(noise(n, seed), fc, 1.1, 64, 2) - tv_lowpass(noise(n, seed + 1), fc * 0.4, 1.0, 64, 2)
    y *= np.minimum(t / 0.02, 1) * np.minimum((dur - t) / 0.04, 1)
    # zipper-like amplitude chatter
    y *= 0.55 + 0.45 * (np.sin(TAU * np.cumsum(np.interp(t, [0, dur], [28, 90])) / SR) > 0)
    snap_n = int(0.08 * SR)
    snap = bp(noise(snap_n, seed + 3), 2000, 9000, 2) * np.exp(-tarr(snap_n) / 0.012)
    y[-snap_n:] += snap * 0.8
    return y


def aluminum_ping(f=2400, dur=0.35, vel=0.8):
    n = int(dur * SR)
    t = tarr(n)
    y = np.sin(TAU * f * t) * np.exp(-t / 0.08)
    y += 0.5 * np.sin(TAU * f * 1.67 * t) * np.exp(-t / 0.05)
    y += 0.3 * np.sin(TAU * f * 2.3 * t) * np.exp(-t / 0.03)
    y += 0.2 * hp(noise(n, 4), 4000) * np.exp(-t / 0.006)
    return y * vel * np.minimum(t / 0.0006, 1)


def fizz(dur=1.6, seed=11):
    n = int(dur * SR)
    t = tarr(n)
    r = np.random.default_rng(seed)
    y = bp(noise(n, seed), 2500, 11000, 2)
    # bubble pops
    pops = np.zeros(n)
    t0 = 0.0
    k = 0
    while t0 < dur - 0.02:
        i = int(t0 * SR)
        w = int(r.uniform(0.004, 0.02) * SR)
        f = r.uniform(800, 2400)
        tt = tarr(w)
        pops[i:i + w] += np.sin(TAU * f * tt) * np.exp(-tt / 0.008) * r.uniform(0.2, 0.8)
        t0 += r.uniform(0.012, 0.05)
        k += 1
    env = np.minimum(t / 0.05, 1) * np.exp(-t / (dur * 0.55))
    return (y * 0.45 + pops * 0.9) * env


def seagull(dur=0.7, f0=1650, seed=1):
    n = int(dur * SR)
    t = tarr(n)
    u = t / dur
    f = f0 * (1 + 0.55 * np.sin(np.pi * u) * (1 - 0.35 * u)) * (1 + 0.03 * np.sin(TAU * 36 * t))
    ph = np.cumsum(TAU * f / SR)
    y = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    env = np.sin(np.pi * u) ** 0.7
    return bp(y, 700, 7000, 2) * env


def waves(dur=2.4, seed=2):
    n = int(dur * SR)
    t = tarr(n)
    swell = np.sin(np.pi * t / dur) ** 1.2
    y = bp(noise(n, seed), 80, 900, 2) * swell
    foam = bp(noise(n, seed + 1), 2000, 7000, 2) * (swell ** 2) * 0.35
    return y * 0.8 + foam


def sword_shing(dur=1.1):
    n = int(dur * SR)
    t = tarr(n)
    # scrape then a long bright ring
    scrape = whoosh(0.22, 800, 7000, 0.8, 21)
    ring = np.sin(TAU * 2489 * t) * np.exp(-t / 0.35)
    ring += 0.6 * np.sin(TAU * 3729 * t) * np.exp(-t / 0.25)
    ring += 0.35 * np.sin(TAU * 4978 * t) * np.exp(-t / 0.18)
    ring += 0.2 * np.sin(TAU * 1480 * t) * np.exp(-t / 0.4)
    ring *= np.minimum(t / 0.002, 1)
    out = np.zeros(n)
    out[: len(scrape)] += scrape
    out += ring * 0.7
    return out


def fabric_flutter(dur=0.6, seed=8):
    n = int(dur * SR)
    t = tarr(n)
    y = np.zeros(n)
    r = np.random.default_rng(seed)
    t0 = 0.0
    while t0 < dur - 0.03:
        w = int(r.uniform(0.03, 0.07) * SR)
        i = int(t0 * SR)
        sl = bp(noise(w, int(r.integers(1, 9999))), 400, 3500, 2) * np.sin(np.pi * np.arange(w) / w) ** 2
        y[i:i + w] += sl[: max(0, n - i)] * r.uniform(0.5, 1.0)
        t0 += r.uniform(0.04, 0.08)
    return y


# ======================================================================== 1. BOXES
def boxes():
    O = "original, MELON DIABLO"
    Kc = "Kenney RPG Audio / Impact Sounds (CC0), layered with original cardboard rustle by MELON DIABLO"

    # pickup: rustle + a lift whoosh + light cardboard flap
    for i, seed in enumerate((11, 17), 1):
        p = [(0.0, rustle(0.35, seed), 1.0),
             (0.05, K("rpg", f"cloth{i}"), 0.55),
             (0.08, whoosh(0.28, 400, 2200, 0.45, seed), 0.8),
             (0.18, rustle(0.2, seed + 3, 800, 5000, 12), 0.7)]
        save(f"boxes/box_pickup_{i}", mix(p, 0.08),
             f"Kenney RPG Audio: cloth{i}.ogg (CC0) + original rustle/whoosh by MELON DIABLO", short_peak=-7, mode="peak")

    # set down: soft thud + cardboard + a little creak of the flaps
    for i, (soft, book) in enumerate((("impactSoft_medium_000", "bookPlace1"),
                                      ("impactSoft_medium_002", "bookPlace2")), 1):
        p = [(0.0, rustle(0.2, 20 + i, 500, 3000, 10), 0.8),
             (0.12, K("impact", soft, 0.4, 900), 0.9),
             (0.12, K("rpg", book), 0.5),
             (0.14, lp(K("impact", f"impactPlank_medium_00{i}"), 800), 0.25)]
        save(f"boxes/box_set_down_{i}", mix(p, 0.1),
             f"{Kc} ({soft}.ogg, {book}.ogg, impactPlank_medium_00{i}.ogg + original rustle)",
             short_peak=-7, mode="peak")

    # slide: friction, then a short stop-thud
    p = [(0.0, rustle(0.7, 31, 300, 2500, 40), 1.0),
         (0.0, whoosh(0.7, 200, 1400, 0.5, 31), 0.7),
         (0.62, K("impact", "impactSoft_medium_001", 0.3, 700), 0.7),
         (0.62, rustle(0.15, 32, 800, 4000, 8), 0.6)]
    save("boxes/box_slide", mix(p, 0.08),
         "Kenney Impact Sounds: impactSoft_medium_001.ogg (CC0) + original slide rustle by MELON DIABLO", short_peak=-7, mode="peak")

    # tape rip
    p = [(0.0, tape_rip(0.9, 7), 1.0),
         (0.0, rustle(0.3, 8, 1000, 5000, 8), 0.4),
         (0.02, aluminum_ping(3100, 0.15, 0.25), 0.5)]  # sticky start
    save("boxes/box_tape_rip", mix(p, 0.1), O, short_peak=-7, mode="peak")

    # stack topple: teeter, then a comic cascade of boxes + a little slide whistle
    p = [(0.0, rustle(0.25, 40), 0.7)]
    p.append((0.15, K("rpg", "creak2"), 0.45))
    times = (0.45, 0.62, 0.78, 0.95, 1.15)
    for k, t in enumerate(times):
        p.append((t, K("impact", f"impactSoft_medium_00{k % 5}", 0.35), 0.7 * (1 - 0.08 * k)))
        p.append((t, K("impact", f"impactPlank_medium_00{k % 5}", 0.3), 0.35))
        p.append((t, rustle(0.2, 50 + k), 0.6))
    p.append((0.4, slide_whistle(900, 280, 0.9, 0.4), 0.7))
    p.append((1.2, boing(180, 0.5, 0.35), 0.6))
    p.append((1.35, rustle(0.4, 60), 0.5))
    save("boxes/box_stack_topple", mix(p, 0.2),
         f"{Kc} (impactSoft_medium, impactPlank_medium, creak2.ogg + original rustle/whistle/boing)")

    # comic collapse: slow crumple, air escaping, a sad little poof and a bonk
    p = [(0.0, rustle(1.1, 70, 400, 2800, 70), 1.0),
         (0.2, whoosh(0.9, 800, 200, 0.45, 71), 0.8),
         (0.5, K("impact", "impactSoft_heavy_002", 0.5, 600), 0.5),
         (0.85, K("rpg", "cloth3"), 0.6),
         (1.0, boing(140, 0.7, 0.4), 0.7),
         (1.05, muted_trombone(50, 0.35, 0.5, True, slide_to=43), 0.45),
         (1.2, rustle(0.35, 72, 600, 2500, 20), 0.5)]
    save("boxes/box_collapse_comic", mix(p, 0.2),
         f"{Kc} (impactSoft_heavy_002.ogg, cloth3.ogg + original crumple/boing/trombone)")


# ======================================================================== 2. HEARING
def hearing():
    O = "original, MELON DIABLO"
    # Comedic thunder: a booming crack and a short rumble, then a tiny triangle
    # "ping" so it reads as a gag, not a scare. No choir, no horror riser.
    rum_n = int(2.2 * SR)
    t = tarr(rum_n)
    rumble = lp(noise(rum_n, 5), 180, 3) * (np.exp(-t / 0.55) * np.minimum(t / 0.04, 1))
    rumble += lp(noise(rum_n, 6), 80, 2) * 0.5 * np.exp(-t / 0.7)
    crack = bp(noise(int(0.25 * SR), 7), 200, 1800, 2) * np.exp(-tarr(int(0.25 * SR)) / 0.04)
    p = [(0.00, crack, 0.9),
         (0.02, timpani(73, 1.4, 1.0), 1.0),
         (0.08, timpani(49, 1.8, 0.9), 0.9),
         (0.00, rumble, 0.85),
         (0.15, lp(cymbal(1.4, 0.35, 0.5, 4000), 6500, 2), 0.4),
         (0.85, triangle(3200, 1.2, 0.45), 0.6),   # the gag wink
         (0.90, chime(79, 1.4, 0.25, 0.8), 0.5)]
    save("hearing/hearing_thunderclap", mix(p, 0.3) + reverb(mix(p, 0.3), 1.6, 0.02, 3500) * 1.8,
         O + " (comedic tribunal thunder: timpani, short rumble, a little triangle wink — not a horror sting)")

    # toupee lift: whoosh, flap, wig flutter
    p = [(0.00, whoosh(0.35, 400, 4500, 0.7, 9), 1.0),
         (0.08, K("rpg", "cloth2"), 0.7),
         (0.12, fabric_flutter(0.55, 8), 1.0),
         (0.18, K("rpg", "cloth4"), 0.45),
         (0.22, slide_whistle(1400, 2200, 0.2, 0.22, False), 0.6),
         (0.45, boing(420, 0.35, 0.3), 0.5),
         (0.50, rustle(0.25, 90, 800, 5000, 16), 0.5)]
    save("hearing/hearing_toupee_lift", mix(p, 0.15),
         "Kenney RPG Audio: cloth2.ogg, cloth4.ogg (CC0) + original whoosh/flutter/boing by MELON DIABLO")

    # radiator clank: pipes, steam, a comic little whistle ("it's the radiator")
    steam = bp(noise(int(1.4 * SR), 12), 2500, 9000, 2) * np.minimum(tarr(int(1.4 * SR)) / 0.08, 1) * np.exp(-tarr(int(1.4 * SR)) / 0.7)
    p = [(0.00, K("impact", "impactMetal_medium_000"), 0.8),
         (0.16, K("rpg", "metalPot1"), 0.7),
         (0.34, K("impact", "impactMetal_medium_002"), 0.75),
         (0.52, K("rpg", "metalPot3"), 0.55),
         (0.70, K("impact", "impactMetal_light_001"), 0.6),
         (0.05, steam, 0.55),
         (0.85, slide_whistle(700, 1400, 0.35, 0.28, True), 0.55),  # escaping steam, clearly plumbing
         (1.15, aluminum_ping(1800, 0.3, 0.3), 0.4)]
    save("hearing/hearing_radiator_clank", mix(p, 0.15),
         "Kenney Impact Sounds impactMetal_medium/light + Kenney RPG Audio metalPot1/3 (CC0) + original steam/whistle by MELON DIABLO")


# ======================================================================== 3. HOLOGRAM + TRIVIA
def evidence_and_trivia():
    O = "original, MELON DIABLO"

    # appear: rising shimmer + a bright major arpeggio (sci-fi, cheerful, not noir)
    p = [(0.0, whoosh(0.45, 300, 5000, 0.55, 14), 0.8)]
    for i, m in enumerate((67, 71, 74, 79, 83, 86)):
        p.append((0.05 + i * 0.05, arp_voice(m, 0.12, 0.85, 4800, 1.3), 0.7))
        p.append((0.05 + i * 0.05, chime(m + 12, 1.0, 0.28, 0.5), 0.7))
    p.append((0.4, triangle(4000, 1.0, 0.4), 0.5))
    save("evidence/holo_appear", render_oneshot(p, 0.5, (1.1, 0.01, 7000), 0.3), O)

    # flip: short digital page-turn
    p = [(0.0, whoosh(0.18, 1200, 5000, 0.55, 15), 0.9),
         (0.04, whoosh(0.16, 4000, 800, 0.4, 16), 0.7),
         (0.10, chime(88, 0.7, 0.4, 0.35), 0.8),
         (0.16, chime(95, 0.8, 0.35, 0.4), 0.7)]
    save("evidence/holo_flip", render_oneshot(p, 0.12, (0.35, 0.004, 7500), 0.12), O, short_peak=-7, mode="peak", fade_out=0.08, tail_db=-32)

    # slide: a card skating into place
    p = [(0.0, whoosh(0.4, 500, 3500, 0.6, 18), 0.9),
         (0.28, marimba(76, 0.3, 0.55), 0.7),
         (0.36, marimba(83, 0.4, 0.55), 0.7),
         (0.36, aluminum_ping(2600, 0.2, 0.25), 0.4)]
    save("evidence/holo_slide", render_oneshot(p, 0.12, (0.4, 0.005, 6500), 0.12), O, short_peak=-7, mode="peak", fade_out=0.08, tail_db=-32)

    # slam-down "objection!" — a stamp and a bright da-da-DUM, tribunal-funny, not grim
    p = [(0.0, whoosh(0.12, 200, 2000, 0.4, 19), 0.6)]
    # the stamp
    p.append((0.08, timpani(98, 0.5, 0.85), 0.8))
    p.append((0.08, lp(noise(int(0.12 * SR), 20), 600, 2) * np.exp(-tarr(int(0.12 * SR)) / 0.03), 0.7))
    for t, m, d in ((0.18, 67, 0.10), (0.30, 67, 0.10), (0.42, 74, 0.7)):
        for add in (0, 4, 7):
            p.append((t, brass(m + add - 12, d, 0.85), 0.35))
    p.append((0.42, triangle(3600, 1.2, 0.5), 0.6))
    p.append((0.42, chime(98, 1.4, 0.35, 0.6), 0.6))
    save("evidence/holo_slam_objection", render_oneshot(p, 0.5, (1.0, 0.01, 6500), 0.28), O)

    # trivia correct
    p = [(0.00, marimba(76, 0.35, 0.8), 0.9),
         (0.11, marimba(83, 0.35, 0.8), 0.9),
         (0.22, marimba(88, 0.5, 0.85), 0.9),
         (0.22, chime(100, 1.0, 0.4, 0.5), 0.7),
         (0.22, triangle(4200, 0.9, 0.4), 0.5)]
    save("trivia/trivia_correct", render_oneshot(p, 0.3, (0.7, 0.008, 7500), 0.22), O)

    # wrong, but funny (not a harsh buzzer)
    p = [(0.0, muted_trombone(58, 0.22, 0.8, True), 0.9),
         (0.28, muted_trombone(55, 0.25, 0.8, True), 0.9),
         (0.55, muted_trombone(50, 0.7, 0.8, True, slide_to=43), 0.9),
         (0.7, boing(200, 0.45, 0.35), 0.6),
         (1.15, marimba(62, 0.3, 0.45), 0.5)]
    save("trivia/trivia_wrong_funny", render_oneshot(p, 0.3, (0.5, 0.006, 4500), 0.15), O)

    # streak: four rising dings plus a little sparkle
    p = []
    for i, m in enumerate((74, 78, 81, 86, 93)):
        p.append((0.11 * i, marimba(m, 0.35, 0.75), 0.9))
        p.append((0.11 * i, chime(m + 12, 0.8, 0.3, 0.4), 0.6))
    p.append((0.48, harp_gliss([74, 78, 81, 86, 90, 93], 0.04, 0.4, 3), 0.6))
    p.append((0.48, triangle(4300, 1.1, 0.45), 0.5))
    save("trivia/trivia_streak", render_oneshot(p, 0.4, (0.9, 0.01, 7500), 0.25), O)

    # buzzer-in: playful lock-in, not a fail buzz
    click = bp(noise(int(0.05 * SR), 22), 1500, 6000, 2) * np.exp(-tarr(int(0.05 * SR)) / 0.008)
    p = [(0.0, click, 0.9),
         (0.04, marimba(84, 0.2, 0.7), 0.7),
         (0.04, aluminum_ping(2000, 0.2, 0.5), 0.6),
         (0.12, kazoo(67, 0.18, 0.35), 0.35)]  # a tiny cheeky honk
    save("trivia/trivia_buzzer_in", render_oneshot(p, 0.08, (0.25, 0.004, 6000), 0.1), O, short_peak=-7, mode="peak", fade_out=0.06, tail_db=-32)


# ======================================================================== 4. GUS VOYAGE
def voyage():
    O = "original, MELON DIABLO (instrumental only)"
    p = []
    # waves under a short heroic phrase, recorder + brass, then a seagull, then a pothole
    p.append((0.0, waves(3.6, 2), 0.7))
    # "heave-ho" brass: G D G, then a fifth
    for t, m, d in ((0.25, 67, 0.22), (0.50, 62, 0.22), (0.75, 67, 0.35), (1.15, 74, 0.9)):
        for add in (0, 7):
            p.append((t, brass(m + add - 12, d, 0.85), 0.35))
    p.append((0.75, recorder(79, 0.4, 0.55), 0.7))
    p.append((1.15, recorder(86, 0.9, 0.6), 0.7))
    p.append((1.15, timpani(98, 0.8, 0.7), 0.6))
    p.append((1.7, seagull(0.7, 1700, 1), 0.8))
    p.append((2.15, seagull(0.55, 1500, 2), 0.6))
    # the city-bus punchline: pothole
    p.append((2.55, timpani(70, 0.5, 0.9), 0.8))
    p.append((2.55, lp(noise(int(0.2 * SR), 3), 400, 2) * np.exp(-tarr(int(0.2 * SR)) / 0.04), 0.7))
    p.append((2.62, boing(140, 0.4, 0.4), 0.5))
    p.append((2.70, muted_trombone(48, 0.45, 0.5, True), 0.4))
    save("voyage/gus_voyage_sting", render_oneshot(p, 0.6, (1.6, 0.03, 4500), 0.35), O)


# ======================================================================== 5. SODA OFFERING
def soda():
    O = "original, MELON DIABLO"
    # can crack
    tab = aluminum_ping(3400, 0.2, 0.7)
    crack = bp(noise(int(0.08 * SR), 24), 1500, 7000, 2) * np.exp(-tarr(int(0.08 * SR)) / 0.01)
    p = [(0.0, tab, 1.0), (0.06, crack, 0.9), (0.07, aluminum_ping(2100, 0.25, 0.5), 0.6)]
    save("soda/soda_can_crack", mix(p, 0.08), O, short_peak=-7, mode="peak")

    save("soda/soda_fizz", to_stereo(fizz(1.8, 11)), O)

    # crack + fizz together, handy for the handoff
    p = [(0.0, tab, 1.0), (0.06, crack, 0.9), (0.08, fizz(1.7, 11), 0.85)]
    save("soda/soda_crack_and_fizz", mix(p, 0.1), O)

    # holy "ahh": instrumental shimmer only — harp, bells, a warm pad. No choir, no voices.
    p = [(0.0, harp_gliss([55, 59, 62, 67, 71, 74, 79, 83, 86], 0.07, 0.55, 5), 0.85)]
    for m in (55, 59, 62, 67, 71):
        p.append((0.2, pad_voice(m, 1.8, 0.5, 1.4, 2400, vel=0.4), 0.55))
    for i, m in enumerate((79, 83, 86, 91, 98)):
        p.append((0.4 + i * 0.12, chime(m, 2.2, 0.4, 1.1), 0.8))
    p.append((0.6, triangle(3600, 2.0, 0.4), 0.5))
    p.append((0.6, epiano(67, 2.0, 0.45, 0.5), 0.5))
    save("soda/soda_offering_shimmer", render_oneshot(p, 0.8, (2.0, 0.02, 6500), 0.4),
         O + " (instrumental shimmer only: harp, bells, pad — no choir, no voices)")

    # tiny thunder of approval: a cute, short rumble and a timpani, not a scare
    rum_n = int(1.1 * SR)
    t = tarr(rum_n)
    rumble = lp(noise(rum_n, 28), 140, 3) * np.exp(-t / 0.35) * np.minimum(t / 0.03, 1)
    p = [(0.0, timpani(87, 1.0, 0.85), 0.9),
         (0.05, rumble, 0.7),
         (0.15, chime(91, 1.3, 0.35, 0.8), 0.6),
         (0.15, triangle(3000, 1.0, 0.35), 0.45)]
    save("soda/soda_thunder_approval", mix(p, 0.25) + reverb(mix(p, 0.25), 1.2, 0.02, 4000) * 1.4,
         O + " (tiny, friendly rumble — not a horror sting)")


# ======================================================================== 6. EXCALIBUR SOFA
def excalibur():
    O = "original, MELON DIABLO"
    # sword-from-stone shing, with a little Kenney metal ring under it
    p = [(0.0, sword_shing(1.2), 1.0),
         (0.05, K("impact", "impactMetal_light_002"), 0.4),
         (0.08, chime(98, 1.4, 0.3, 0.6), 0.5)]
    save("excalibur/sofa_sword_shing", mix(p, 0.2) + reverb(mix(p, 0.2), 1.2, 0.015, 6000) * 1.5,
         "original sword scrape/ring by MELON DIABLO, lightly layered with Kenney Impact Sounds impactMetal_light_002.ogg (CC0)")

    # heroic fanfare, then the couch reminds you it is still a couch
    p = []
    for t, m, d in ((0.0, 67, 0.12), (0.16, 67, 0.12), (0.32, 74, 0.22), (0.58, 79, 0.9)):
        for add in (0, 4, 7):
            p.append((t, brass(m + add - 12, d, 0.85), 0.35))
    p.append((0.58, timpani(98, 0.9, 0.8), 0.7))
    p.append((0.58, triangle(3800, 1.3, 0.45), 0.5))
    p.append((0.58, recorder(91, 0.8, 0.45), 0.5))
    save("excalibur/sofa_heroic_fanfare", render_oneshot(p, 0.5, (1.2, 0.012, 6000), 0.3), O)

    # couch-spring boing (a few springs)
    p = [(0.00, boing(220, 0.7, 0.8), 1.0),
         (0.08, boing(330, 0.55, 0.5), 0.8),
         (0.18, boing(180, 0.8, 0.55), 0.7),
         (0.15, K("rpg", "creak1"), 0.35)]
    save("excalibur/sofa_spring_boing", mix(p, 0.15),
         "original boings by MELON DIABLO, lightly layered with Kenney RPG Audio creak1.ogg (CC0)",
         short_peak=-8, mode="peak")

    # cushion poof
    air = bp(noise(int(0.5 * SR), 33), 200, 2500, 2) * np.sin(np.pi * tarr(int(0.5 * SR)) / 0.5) ** 1.5
    p = [(0.0, air, 1.0),
         (0.02, K("rpg", "cloth1"), 0.8),
         (0.06, K("rpg", "cloth3"), 0.5),
         (0.08, rustle(0.25, 34, 400, 2500, 14), 0.6)]
    save("excalibur/sofa_cushion_poof", mix(p, 0.1),
         "Kenney RPG Audio: cloth1.ogg, cloth3.ogg (CC0) + original air/cushion rustle by MELON DIABLO",
         short_peak=-7, mode="peak")


# ======================================================================== PREVIEW
def make_preview(name="brief_sfx_preview_v2.mp3"):
    """A listen-through of the new brief sounds, built with ffmpeg's concat filter, then set to -16 LUFS."""
    clips = [
        "boxes/box_pickup_1", "boxes/box_set_down_1", "boxes/box_slide", "boxes/box_tape_rip",
        "boxes/box_stack_topple", "boxes/box_collapse_comic",
        "hearing/hearing_thunderclap", "hearing/hearing_toupee_lift", "hearing/hearing_radiator_clank",
        "evidence/holo_appear", "evidence/holo_flip", "evidence/holo_slide", "evidence/holo_slam_objection",
        "trivia/trivia_correct", "trivia/trivia_wrong_funny", "trivia/trivia_streak", "trivia/trivia_buzzer_in",
        "voyage/gus_voyage_sting",
        "soda/soda_crack_and_fizz", "soda/soda_offering_shimmer", "soda/soda_thunder_approval",
        "excalibur/sofa_sword_shing", "excalibur/sofa_heroic_fanfare", "excalibur/sofa_spring_boing",
        "excalibur/sofa_cushion_poof",
    ]
    gap = 0.28  # seconds of silence between clips

    def load(rel):
        x, sr = sf.read(os.path.join(SFX, rel + ".ogg"))
        assert sr == SR
        return to_stereo(x) if x.ndim == 1 else x

    os.makedirs(PREV, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        wavs = []
        # lead-in silence
        z = np.zeros((int(0.3 * SR), 2))
        p0 = os.path.join(td, "00_pad.wav")
        sf.write(p0, z.astype(np.float32), SR, subtype="PCM_24")
        wavs.append(p0)
        t = 0.3
        marks = []
        for i, rel in enumerate(clips, 1):
            x = fade(load(rel), 0.004, 0.04)
            wp = os.path.join(td, f"{i:02d}.wav")
            sf.write(wp, x.astype(np.float32), SR, subtype="PCM_24")
            wavs.append(wp)
            marks.append((t, rel))
            t += len(x) / SR
            g = np.zeros((int(gap * SR), 2))
            gp = os.path.join(td, f"{i:02d}g.wav")
            sf.write(gp, g.astype(np.float32), SR, subtype="PCM_24")
            wavs.append(gp)
            t += gap
        # concat filter: all inputs in order
        n = len(wavs)
        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for w in wavs:
            args += ["-i", w]
        labels = "".join(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}];" for i in range(n))
        cats = "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
        raw = os.path.join(td, "raw.wav")
        args += ["-filter_complex", labels + cats, "-map", "[out]", raw]
        subprocess.run(args, check=True)
        x, sr = sf.read(raw)
        x = to_stereo(x) if x.ndim == 1 else x
        x = fade(x, 0.01, 0.5)
        x = master(x, -16.0, -2.5, passes=4)
        mid = os.path.join(td, "norm.wav")
        outp = os.path.join(PREV, name)
        for attempt in range(2):          # encode, decode what a player will hear, and nudge the gain once if the mp3 reads off -16 LUFS
            sf.write(mid, x.astype(np.float32), SR, subtype="PCM_24")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mid, "-c:a", "libmp3lame", "-b:a", "192k",
                            "-metadata", "title=Harbor End - first-playable brief sounds (MELON DIABLO)", outp], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", outp, os.path.join(td, "dec.wav")], check=True)
            d, _ = sf.read(os.path.join(td, "dec.wav")); d = to_stereo(d) if d.ndim == 1 else d
            err = -16.0 - lufs(d)
            if abs(err) < 0.08 or attempt: break
            x = x * 10 ** (min(err, 0.6) / 20)
        print(f"  decoded mp3: LUFS {lufs(d):.2f}")
    print(f"  preview {len(x)/SR:.1f}s  LUFS {lufs(x):.2f}  peak {20*np.log10(np.max(np.abs(x))):.2f} dBFS")
    for tt, rel in marks:
        print(f"    {int(tt//60)}:{tt%60:04.1f}  {rel}")
    return outp


if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    if "all" in which:
        which = ["sfx", "preview"]
    if "sfx" in which:
        boxes()
        hearing()
        evidence_and_trivia()
        voyage()
        soda()
        excalibur()
        man = os.path.join(HERE, "brief_sfx_manifest.json")
        json.dump(LOG, open(man, "w"), indent=1)
        print(f"  wrote {man} ({len(LOG)} files)")
    if "preview" in which:
        make_preview()
