"""Footsteps and doors for the Harbor End block.
SOURCED (Kenney, CC0): concrete / wood / carpet footsteps, apartment + cafe door bodies, door knock.
MADE (original): tile, metal-stair and wood-stair footsteps, the cafe bell (and its toy-trumpet joke version),
the laundromat glass door.
Run: python3 make_footsteps_doors.py -> ../sfx/footsteps/<surface>/..., ../sfx/doors/...
Every file: 44.1 kHz stereo .ogg. Footsteps peak -16 dBFS, doors peak -9 dBFS."""
import os
import numpy as np
from synthlib import *
from kenney_src import kload, trim
from make_block_theme import brass

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx")
LOG = []


def save(rel, x, peak_db, src, fade_out=0.02):
    x = peak_norm(hp(x, 40, 1), peak_db)
    x = fade(x, 0.0005, fade_out)
    write_ogg(os.path.join(BASE, rel), x, 6)
    LOG.append((rel, len(x) / SR, src))


def place(buf, t0, sig, g=1.0, p=0.0):
    s = pan(sig, p) if sig.ndim == 1 else sig
    i = int(t0 * SR)
    k = min(len(s), len(buf) - i)
    buf[i:i + k] += s[:k] * g


# ---------------------------------------------------------------- made footsteps
def tile_step(seed):
    r = np.random.default_rng(seed)
    n = int(0.16 * SR)
    t = tarr(n)
    heel = bp(noise(n, seed), 1500, 6500, 2) * np.exp(-t / 0.004)
    click = np.sin(TAU * r.uniform(2400, 3200) * t) * np.exp(-t / 0.006) * 0.35
    body = np.sin(TAU * r.uniform(150, 190) * t) * np.exp(-t / 0.02) * 0.5
    y = heel + click + body
    y2 = np.zeros(n + int(0.05 * SR))
    y2[: n] += y
    # little toe tap 60 ms later
    tt = int(r.uniform(0.045, 0.07) * SR)
    y2[tt: tt + n] += (bp(noise(n, seed + 9), 1800, 6000, 2) * np.exp(-t / 0.003) * 0.4)[: len(y2) - tt]
    return reverb(to_stereo(y2), 0.25, 0.004, 6000) * 2 + to_stereo(y2)


def metal_stair_step(seed):
    r = np.random.default_rng(seed)
    n = int(0.9 * SR)
    t = tarr(n)
    hit = bp(noise(n, seed), 800, 5000, 2) * np.exp(-t / 0.006) * 0.8
    base = float(r.uniform(420, 560))
    ring = (np.sin(TAU * base * t) + 0.6 * np.sin(TAU * base * 2.76 * t) + 0.4 * np.sin(TAU * base * 5.4 * t)) * np.exp(-t / 0.2) * 0.35
    thud = np.sin(TAU * 110 * t) * np.exp(-t / 0.03) * 0.7
    y = hit + ring + thud
    return reverb(to_stereo(y), 0.5, 0.006, 5000) * 1.5 + to_stereo(y)


def wood_stair_step(seed, heavy):
    base = kload("impact", f"footstep_wood_00{seed % 5}")
    th = kload("impact", f"impactPlank_medium_00{seed % 5}")
    th = lp(th, 600, 2)[: int(0.35 * SR)]
    out = np.zeros((int(0.5 * SR), 2))
    place(out, 0, base, 1.0)
    place(out, 0.0, th * 0.5, 1.0)
    return out


# ---------------------------------------------------------------- made door pieces
def bell_cafe(variant=0):
    """Little shop bell on a spring: bright, short, a few jingles."""
    n = int(1.6 * SR)
    out = np.zeros((n, 2))
    r = np.random.default_rng(31 + variant)
    notes = [3135.96, 3951.07, 4698.6, 3520.0]
    t0 = 0.0
    for k in range(5 + variant):
        f = notes[int(r.integers(0, len(notes)))] * r.uniform(0.99, 1.01)
        m = int(0.7 * SR)
        tt = tarr(m)
        y = (np.sin(TAU * f * tt) + 0.5 * np.sin(TAU * f * 2.4 * tt) + 0.3 * np.sin(TAU * f * 3.7 * tt)) * np.exp(-tt / (0.22 - 0.02 * k))
        y *= np.minimum(tt / 0.0008, 1)
        place(out, t0, y, 0.7 * 0.8 ** k, r.uniform(-0.3, 0.3))
        t0 += r.uniform(0.04, 0.09)
    return out


def trumpet_tada():
    out = np.zeros((int(1.8 * SR), 2))
    for st, m, ln in ((0.0, 72, 0.1), (0.14, 79, 0.9)):
        for add in (0, 4, 7):
            place(out, st, brass(m + add - 12, ln, 0.8), 0.4, (add - 3) * 0.08)
    place(out, 0.14, bell(float(mtof(103)), 1.2, 0.4, 0.5), 0.12, 0.3)
    return reverb(out, 0.8, 0.01, 5000) * 1.5 + out


def glass_door(opening=True, seed=1):
    out = np.zeros((int(1.4 * SR), 2))
    # push-bar clack, soft rubber seal, glass rattle, then the two-tone electronic door chime
    place(out, 0.0, kload("rpg", "metalClick")[: int(0.15 * SR)], 0.6, -0.2)
    seal = bp(noise(int(0.5 * SR), seed), 150, 1400, 2) * np.sin(np.pi * tarr(int(0.5 * SR)) / 0.5) ** 2 * 0.35
    place(out, 0.04, seal, 1.0, 0.0)
    gl = kload("impact", "impactGlass_light_000")
    gl = lp(gl, 5000, 1)
    for k in range(3):
        place(out, 0.1 + k * 0.045, gl[: int(0.15 * SR)], 0.14 * 0.7 ** k, 0.3)
    if opening:
        for st, f in ((0.35, 1318.5), (0.60, 987.8)):
            m = int(0.45 * SR)
            tt = tarr(m)
            y = (np.sin(TAU * f * tt) + 0.2 * np.sin(TAU * f * 3 * tt)) * np.exp(-tt / 0.12) * np.minimum(tt / 0.003, 1)
            place(out, st, y, 0.25, 0.0)
    else:
        th = np.sin(TAU * 85 * tarr(int(0.25 * SR))) * np.exp(-tarr(int(0.25 * SR)) / 0.05)
        place(out, 0.45, th, 0.5)
        place(out, 0.45, gl[: int(0.15 * SR)], 0.12, 0.3)
    return out


def main():
    # ---- footsteps: sourced (Kenney CC0)
    for surf, pack_names, pk in (("concrete", [f"footstep_concrete_00{i}" for i in range(5)], -16),
                                 ("wood", [f"footstep_wood_00{i}" for i in range(5)], -16),
                                 ("carpet", [f"footstep_carpet_00{i}" for i in range(5)], -18)):
        for i, nm in enumerate(pack_names, 1):
            save(f"footsteps/{surf}/footstep_{surf}_{i:02d}.ogg", trim(kload("impact", nm)), pk,
                 f"Kenney Impact Sounds: {nm}.ogg (CC0), trimmed, level-matched", 0.01)
    # ---- footsteps: made
    for i in range(1, 6):
        save(f"footsteps/tile/footstep_tile_{i:02d}.ogg", trim(tile_step(i * 11)), -16, "original, MELON DIABLO", 0.02)
    for i in range(1, 6):
        save(f"footsteps/metal_stairs/footstep_metal_stairs_{i:02d}.ogg", trim(metal_stair_step(i * 13), -50), -14, "original, MELON DIABLO", 0.1)
    for i in range(5):
        save(f"footsteps/wood_stairs/footstep_wood_stairs_{i + 1:02d}.ogg", trim(wood_stair_step(i, True), -48), -14,
             f"Kenney Impact Sounds footstep_wood_00{i} + impactPlank_medium_00{i} (CC0), layered", 0.05)
    # ---- doors
    # apartment door (wood, latch): Kenney RPG Audio door clips + latch
    for i, (op, cl) in enumerate((("doorOpen_1", "doorClose_2"), ("doorOpen_2", "doorClose_3")), 1):
        o = trim(kload("rpg", op), -40)
        o = o[: int(1.0 * SR)]
        save(f"doors/door_apartment_open_{i}.ogg", o, -9, f"Kenney RPG Audio: {op}.ogg (CC0), trimmed", 0.1)
        c = kload("rpg", cl)
        c = np.concatenate([c, np.zeros((int(0.02 * SR), 2))])
        l = kload("rpg", "metalLatch")[: int(0.15 * SR)]
        out = np.zeros((len(c) + int(0.1 * SR), 2))
        place(out, 0, c, 1.0)
        place(out, 0.52 if i == 1 else 0.48, l, 0.35)
        save(f"doors/door_apartment_close_{i}.ogg", trim(out, -42), -9, f"Kenney RPG Audio: {cl}.ogg + metalLatch.ogg (CC0), layered", 0.1)
    save("doors/door_apartment_creaky.ogg", trim(kload("rpg", "creak2"), -40), -12, "Kenney RPG Audio: creak2.ogg (CC0), trimmed (for the 'old building' joke)", 0.1)
    # knock (Theo* upstairs / anyone at the door): 3 wood knocks
    k = np.zeros((int(1.1 * SR), 2))
    for j, (t0, nm, g) in enumerate(((0.0, "impactWood_light_000", 1.0), (0.22, "impactWood_light_001", 0.9), (0.40, "impactWood_light_002", 1.0))):
        place(k, t0, kload("impact", nm), g)
    save("doors/door_knock.ogg", trim(k, -40), -9, "Kenney Impact Sounds: impactWood_light_000/001/002.ogg (CC0), arranged as a knock", 0.1)
    # cafe door with bell
    for i, (op, cl) in enumerate((("doorOpen_1", "doorClose_1"), ("doorOpen_2", "doorClose_4")), 1):
        o = kload("rpg", op)[: int(0.9 * SR)]
        out = np.zeros((int(2.0 * SR), 2))
        place(out, 0, lp(o, 6000, 1), 0.7)
        place(out, 0.05, bell_cafe(i - 1), 0.8)
        save(f"doors/door_cafe_open_{i}.ogg", trim(out, -42), -9, f"Kenney RPG Audio: {op}.ogg (CC0) + original bell by MELON DIABLO", 0.15)
        c = kload("rpg", cl)
        out = np.zeros((int(1.6 * SR), 2))
        place(out, 0, lp(c, 6000, 1), 0.7)
        place(out, 0.2, bell_cafe(i - 1)[: int(0.8 * SR)], 0.45)
        save(f"doors/door_cafe_close_{i}.ogg", trim(out, -42), -9, f"Kenney RPG Audio: {cl}.ogg (CC0) + original bell by MELON DIABLO", 0.12)
    save("doors/door_cafe_bell_tada.ogg", trim(trumpet_tada(), -45), -10, "original, MELON DIABLO (joke version: bell is a tiny toy trumpet 'ta-da')", 0.2)
    # laundromat glass door
    save("doors/door_laundromat_open.ogg", trim(glass_door(True, 3), -42), -9, "original sounds by MELON DIABLO layered with Kenney RPG Audio metalClick.ogg + Kenney Impact Sounds impactGlass_light_000.ogg (CC0)", 0.1)
    save("doors/door_laundromat_close.ogg", trim(glass_door(False, 4), -42), -9, "original sounds by MELON DIABLO layered with Kenney RPG Audio metalClick.ogg + Kenney Impact Sounds impactGlass_light_000.ogg (CC0)", 0.1)
    import json
    json.dump([("sfx/" + a, round(b, 3), c) for a, b, c in LOG], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "footsteps_doors_manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
