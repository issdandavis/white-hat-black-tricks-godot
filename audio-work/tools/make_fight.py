"""Cafe-steps fight sounds (Jules vs Tanner*, Pip*'s bag on the railing), Fable-style cartoony.
SOURCED (Kenney Impact Sounds, CC0) and layered with MADE (original) cartoon pieces: punches, hurt, blocks,
bonks, prop grab/smash, knockdown, kneel, plus whiffs, duel start, taunt, knighting with a baguette, pigeons, red face.
Plus moving-day couch sounds. Run: python3 make_fight.py -> ../sfx/fight/ , ../sfx/moving_day/"""
import os, json
import numpy as np
from toys import *
from kenney_src import kload, trim

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx")
LOG = []


def save(rel, x, src, **kw):
    write_ogg(os.path.join(BASE, rel + ".ogg"), finish(x, **kw), 6)
    LOG.append(("sfx/" + rel + ".ogg", 0, src))


def K(name, g=1.0, cut=None, dur=None):
    x = kload("impact", name)
    if cut:
        x = lp(x, cut, 1)
    if dur:
        x = x[: int(dur * SR)]
    return x * g


def mix(parts, tail=0.2):
    n = int((max(t + len(a) / SR for t, a, g in parts) + tail) * SR)
    out = np.zeros((n, 2))
    for t, a, g in parts:
        a = to_stereo(a) if a.ndim == 1 else a
        i = int(t * SR)
        k = min(len(a), n - i)
        out[i:i + k] += a[:k] * g
    return out


def pop(f=700, dur=0.12, vel=0.6):
    n = int(dur * SR)
    t = tarr(n)
    fr = f * (1 + 1.2 * np.exp(-t / 0.015))
    return np.sin(np.cumsum(TAU * fr / SR)) * np.exp(-t / 0.03) * vel


def twinkle(root=96, n=4, step=0.05, vel=0.35):
    parts = [(step * i, bell(float(mtof(root + [0, 4, 7, 12][i % 4])), 0.8, 0.25, 0.4, vel), 1.0) for i in range(n)]
    return mix(parts, 0.1)


def pigeons():
    dur = 1.9
    n = int(dur * SR)
    t = tarr(n)
    out = np.zeros((n, 2))
    r = np.random.default_rng(14)
    for b in range(9):
        t0 = r.uniform(0.0, 0.5)
        L_ = int(r.uniform(0.9, 1.4) * SR)
        tt = tarr(L_)
        rate = np.interp(tt, [0, L_ / SR], [r.uniform(14, 18), r.uniform(7, 9)])
        flap = (0.5 + 0.5 * np.sin(np.cumsum(TAU * rate / SR))) ** 2
        y = bp(noise(L_, 200 + b), 500, 4500, 2) * flap * np.exp(-tt / 0.7) * np.minimum(tt / 0.03, 1)
        place_ = int(t0 * SR)
        out[place_:place_ + L_] += pan(y, float(r.uniform(-0.9, 0.9)))[: n - place_] * 0.5
    return out


def kettle(dur=1.1):
    n = int(dur * SR)
    t = tarr(n)
    f = np.interp(t, [0, dur * 0.8, dur], [500, 1800, 2000])
    y = np.sin(np.cumsum(TAU * f / SR)) * 0.5 + 0.35 * bp(noise(n, 8), 3000, 9000, 2)
    return y * np.minimum(t / 0.1, 1) * np.minimum((dur - t) / 0.08, 1) * 0.6


def build():
    S = "Kenney Impact Sounds (CC0) layered with original cartoon sounds by MELON DIABLO"
    J = {}
    # whiffs
    for i, (a, b) in enumerate(((600, 3800), (500, 3000), (700, 4200)), 1):
        w = whoosh(0.28, a, b, 0.7, 40 + i)
        save(f"fight/whiff_{i}", mix([(0, w, 1.0), (0.12, slide_whistle(1200 + 150 * i, 1700 + 100 * i, 0.07, 0.15, False), 1.0)]), "original, MELON DIABLO", short_peak=-10)
    # light punches (Kenney medium + pop)
    for i in range(3):
        save(f"fight/punch_light_{i + 1}", mix([(0, trim(K(f"impactPunch_medium_00{i}"), -40), 1.0), (0.0, pop(800 + 80 * i, 0.1, 0.5), 1.0)]),
             f"Kenney Impact Sounds: impactPunch_medium_00{i}.ogg (CC0) + original 'pop' by MELON DIABLO", short_peak=-6)
    # heavy punches: Kenney heavy + boing + sparkle
    for i in range(3):
        save(f"fight/punch_heavy_{i + 1}", mix([(0, trim(K(f"impactPunch_heavy_00{i}"), -40), 1.0), (0.01, pop(450 - 30 * i, 0.2, 0.7), 1.0),
                                              (0.05, boing(200 + 30 * i, 0.5, 0.35), 1.0), (0.1, twinkle(96, 3, 0.05, 0.25), 1.0)]),
             f"Kenney Impact Sounds: impactPunch_heavy_00{i}.ogg (CC0) + original pop/boing/sparkle by MELON DIABLO", short_peak=-5, mode="peak")
    # hurt: Jules takes a hit
    for i in range(2):
        save(f"fight/hurt_oof_{i + 1}", mix([(0, trim(K(f"impactSoft_heavy_00{i}"), -40), 1.0), (0.02, tuba(36 - 2 * i, 0.14, 0.9), 0.8), (0.15, woodblock(700, 0.4), 1.0)]),
             f"Kenney Impact Sounds: impactSoft_heavy_00{i}.ogg (CC0) + original tuba 'oof' by MELON DIABLO", short_peak=-7)
    # block with the A-frame sign: wooden 'tonk' + tin ring + shield ping
    for i in range(2):
        save(f"fight/block_sign_shield_{i + 1}", mix([(0, trim(K(f"impactPlank_medium_00{i}"), -38, 0.05), 0.9), (0.0, trim(K(f"impactTin_medium_00{i}"), -40), 0.8),
                                                      (0.02, bell(float(mtof(86 + i * 2)), 0.9, 0.3, 0.4, 0.4), 1.0), (0.06, boing(500, 0.4, 0.2), 1.0)]),
             f"Kenney Impact Sounds: impactPlank_medium_00{i}.ogg + impactTin_medium_00{i}.ogg (CC0) + original ping/boing by MELON DIABLO", short_peak=-6, mode="peak")
    # comic bonk
    for i in range(2):
        save(f"fight/bonk_{i + 1}", mix([(0, trim(K(f"impactWood_heavy_00{i}"), -40), 1.0), (0.0, woodblock(900 - 100 * i, 0.9), 1.0), (0.03, boing(330 + 60 * i, 0.7, 0.5), 1.0),
                                         (0.25, twinkle(91, 4, 0.06, 0.3), 1.0)]),
             f"Kenney Impact Sounds: impactWood_heavy_00{i}.ogg (CC0) + original woodblock/boing/stars by MELON DIABLO", short_peak=-6, mode="peak")
    # prop grab / smash
    sc = bp(noise(int(0.4 * SR), 5), 300, 1800, 2) * np.sin(np.pi * tarr(int(0.4 * SR)) / 0.4) ** 1.5 * 0.5
    save("fight/prop_grab", mix([(0, sc, 1.0), (0.2, whoosh(0.2, 400, 2000, 0.4, 9), 1.0), (0.35, pop(1000, 0.1, 0.4), 1.0)]), "original, MELON DIABLO", short_peak=-10)
    save("fight/prop_smash_bonk", mix([(0, trim(K("impactWood_heavy_003"), -40), 1.0), (0.0, trim(K("impactPlank_medium_003"), -40), 0.9), (0.02, cymbal(0.8, 0.5, 0.2, 4000), 1.0),
                                      (0.05, boing(250, 0.9, 0.5), 1.0), (0.3, slide_whistle(1600, 300, 0.6, 0.4), 1.0), (0.9, twinkle(91, 5, 0.07, 0.3), 1.0)]),
         "Kenney Impact Sounds: impactWood_heavy_003.ogg + impactPlank_medium_003.ogg (CC0) + original cartoon sounds by MELON DIABLO", short_peak=-6, mode="peak")
    # knockdown: whump, whistle fall, clatter, stars
    save("fight/knockdown", mix([(0, trim(K("impactSoft_heavy_004"), -40), 1.0), (0.0, slide_whistle(1500, 250, 0.7, 0.4), 1.0), (0.55, trim(K("impactMetal_heavy_001"), -40), 0.6),
                                 (0.6, trim(K("impactTin_medium_001"), -40), 0.7), (0.62, timpani(70, 0.6, 0.7), 1.0), (1.0, twinkle(93, 6, 0.08, 0.3), 1.0)]),
         "Kenney Impact Sounds: impactSoft_heavy_004.ogg + impactMetal_heavy_001.ogg + impactTin_medium_001.ogg (CC0) + original cartoon sounds by MELON DIABLO", short_peak=-7, mode="peak")
    # yield: armor clank, sad trombone, knee thud
    save("fight/yield_kneel", mix([(0, trim(K("impactMetal_light_001"), -40), 0.9), (0.04, trim(K("impactTin_medium_002"), -40), 0.6), (0.4, muted_trombone(58, 0.25, 0.8, True), 0.8),
                                   (0.7, muted_trombone(55, 0.25, 0.8, True), 0.8), (1.0, muted_trombone(52, 0.7, 0.8, True, slide_to=46), 0.8),
                                   (0.3, trim(K("impactSoft_medium_001"), -40), 0.8)]),
         "Kenney Impact Sounds: impactMetal_light_001.ogg + impactTin_medium_002.ogg + impactSoft_medium_001.ogg (CC0) + original trombone by MELON DIABLO")
    # knighted with a baguette
    crunch = hp(noise(int(0.12 * SR), 3), 1500) * np.exp(-tarr(int(0.12 * SR)) / 0.025) * 0.6
    parts = [(0, harp_gliss([60, 64, 67, 72, 76, 79, 84], 0.06, 0.5, 70), 0.8)]
    for t, m, d in ((0.5, 72, 0.12), (0.66, 79, 0.9)):
        for add in (0, 4, 7):
            parts.append((t, brass(m + add - 12, d, 0.85), 0.35))
    parts += [(0.75, marimba(88, 0.4, 0.6), 0.8), (1.0, marimba(91, 0.4, 0.6), 0.8), (1.3, crunch, 1.0), (1.3, triangle(4000, 1.0, 0.4), 0.8)]
    save("fight/knighted_baguette", render_oneshot(parts, 0.6, (1.2, 0.01, 6500), 0.3), "original, MELON DIABLO")
    # duel start
    ms = trim(K("impactMetal_heavy_002"), -40)
    save("fight/duel_start", render_oneshot([(0, ms, 0.8), (0.02, bell(float(mtof(98)), 1.2, 0.4, 0.5, 0.5), 0.9),
                                            (0.35, brass(67, 0.12, 0.8), 0.5), (0.5, brass(67, 0.12, 0.8), 0.5), (0.65, brass(72, 0.5, 0.85), 0.5), (0.65, timpani(98, 0.6, 0.7), 0.7)], 0.5, (0.9, 0.008, 6500), 0.25),
         "Kenney Impact Sounds: impactMetal_heavy_002.ogg (CC0) + original fanfare by MELON DIABLO")
    # taunt flourish
    save("fight/taunt_flourish", render_oneshot([(0, brass(72, 0.1, 0.8), 0.5), (0.13, brass(76, 0.08, 0.8), 0.5), (0.24, brass(79, 0.4, 0.85), 0.5),
                                                (0.3, slide_whistle(900, 2000, 0.25, 0.25), 0.6), (0.5, triangle(4400, 0.8, 0.4), 0.7)], 0.4, (0.7, 0.008, 6000), 0.2), "original, MELON DIABLO")
    save("fight/pigeons_scatter", pigeons(), "original, MELON DIABLO")
    save("fight/red_faced_tanner", mix([(0, kettle(1.1), 1.0), (1.0, to_stereo(muted_trombone(50, 0.25, 0.8, True)), 0.7), (0.0, boing(300, 0.6, 0.15), 1.0)]), "original, MELON DIABLO")
    # moving day: Hercules' 13th labor sting (BRASS, not a choir) and couch creaks
    p = [(0, timpani(87, 1.2, 0.9), 0.9), (0.25, timpani(87, 1.0, 0.9), 0.9)]
    for t, m, d in ((0.5, 65, 0.15), (0.7, 65, 0.15), (0.9, 70, 0.25), (1.2, 72, 1.2)):
        for add in (0, 7, 12):
            p.append((t, brass(m + add - 12, d, 0.9), 0.35))
    p += [(1.2, cymbal(2.2, 0.6, 0.9, 5000), 0.7), (1.2, timpani(87, 1.3, 1.0), 0.9), (1.9, to_stereo(slide_whistle(2000, 900, 0.4, 0.2)), 1.0)]
    save("moving_day/couch_labor_sting", render_oneshot(p, 0.8, (1.4, 0.012, 6000), 0.3), "original, MELON DIABLO")
    for i, nm in enumerate(("creak1", "creak2", "creak3"), 1):
        c = trim(kload("rpg", nm), -40)
        save(f"moving_day/couch_creak_{i}", mix([(0, c, 0.9), (0.0, tuba(34 + i, 0.35, 0.6), 0.4)]),
             f"Kenney RPG Audio: {nm}.ogg (CC0) + original low tuba grunt by MELON DIABLO", short_peak=-10)
    json.dump(LOG, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fight_manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    build()
