"""Gesture-wheel sounds (from Peyton's first-playable brief): Thumbs Up, Point & Laugh, Victory Pose,
Heroic Salute, Dramatic Bow, Shrug, plus the wheel's own open/close/tick/select and the NPC reactions
(rapport up / meh). Playful, Fable-style, short. Everything is original.
Run: python3 make_gestures.py -> ../sfx/gestures/"""
import os
from toys import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx", "gestures")


def w(name, x, **kw):
    write_ogg(os.path.join(OUT, name + ".ogg"), finish(x, **kw), 6)


def thumbs_up():
    p = []
    put(p, 0.00, pluck(72, 0.6, 0.8, 0.8, 1), 0.9)
    put(p, 0.09, pluck(79, 0.8, 0.85, 0.8, 2), 0.9)
    put(p, 0.09, marimba(91, 0.5, 0.6), 0.7)
    put(p, 0.16, bell(float(mtof(103)), 1.0, 0.3, 0.4, 0.5), 0.8)
    return render_oneshot(p, 0.5, (0.8, 0.008, 7000), 0.25)


def point_laugh():
    p = []
    for i, (t, m, d) in enumerate(((0.0, 71, 0.09), (0.14, 69, 0.09), (0.28, 67, 0.09), (0.42, 65, 0.22))):
        put(p, t, kazoo(m, d, 0.7), 0.8)
        put(p, t, marimba(m + 12, 0.25, 0.4), 0.5)
    put(p, 0.75, slide_whistle(1400, 500, 0.45, 0.4), 0.7)
    put(p, 1.18, woodblock(1100, 0.5), 0.8)
    return render_oneshot(p, 0.3, (0.6, 0.006, 6000), 0.15)


def victory_pose():
    p = []
    for t, m, d in ((0.0, 67, 0.12), (0.17, 67, 0.12), (0.34, 67, 0.12), (0.52, 72, 0.9)):
        for add in (0, 4, 7):
            put(p, t, brass(m + add - 5, d, 0.85), 0.35)
    put(p, 0.52, timpani(98, 1.0, 0.9), 0.8)
    put(p, 0.52, cymbal(1.5, 0.6), 0.7)
    put(p, 0.52, triangle(3300, 1.2, 0.5), 0.5)
    return render_oneshot(p, 0.8, (1.2, 0.01, 6000), 0.3)


def heroic_salute():
    p = []
    put(p, 0.0, snare_roll(0.5, 0.15, 0.8, 5), 0.7)
    for t, m, d in ((0.55, 72, 0.14), (0.72, 79, 0.9)):
        for add in (0, 7):
            put(p, t, brass(m + add - 12, d, 0.85), 0.4)
    put(p, 0.72, timpani(98, 0.9, 0.8), 0.7)
    put(p, 0.75, triangle(4200, 1.0, 0.5), 0.5)
    return render_oneshot(p, 0.6, (1.0, 0.01, 6000), 0.3)


def dramatic_bow():
    p = []
    put(p, 0.0, harp_gliss([55, 59, 62, 64, 67, 71, 74, 76, 79, 83, 86, 91], 0.055, 0.5, 20), 0.8)
    for m in (60, 64, 67, 72):
        put(p, 0.35, pad_voice_swell(m, 1.1), 0.5)
    put(p, 0.35, cymbal(2.0, 0.35, 0.9, 6500), 0.6)
    put(p, 1.35, pluck(60, 1.0, 0.9, 0.7, 5), 0.6)
    put(p, 1.35, pluck(67, 1.0, 0.9, 0.7, 6), 0.6)
    put(p, 1.35, timpani(110, 1.0, 0.6), 0.6)
    put(p, 1.4, bell(float(mtof(96)), 1.6, 0.5, 0.5, 0.5), 0.7)
    return render_oneshot(p, 0.6, (1.4, 0.012, 6500), 0.3)


def pad_voice_swell(m, dur):
    from music_core import pad_voice
    return pad_voice(m, dur, 0.5, 0.9, 2600, vel=0.5)


def shrug():
    p = []
    put(p, 0.0, muted_trombone(62, 0.28, 0.8, True), 0.9)
    put(p, 0.36, muted_trombone(59, 0.5, 0.8, True, slide_to=56), 0.9)
    put(p, 1.0, marimba(86, 0.3, 0.5), 0.6)
    put(p, 1.1, marimba(79, 0.3, 0.4), 0.5)
    return render_oneshot(p, 0.4, (0.6, 0.006, 5000), 0.2)


def fart_disqualified():
    n = int(0.55 * SR)
    t = tarr(n)
    f = np.interp(t, [0, 0.12, 0.45, 0.55], [90, 150, 70, 45]) * (1 + 0.08 * np.sin(TAU * 32 * t))
    y = (saw(f, n) + 0.4 * square(f * 1.01, n, 0.3)) * (0.6 + 0.4 * np.sign(np.sin(TAU * 55 * t)) ** 2)
    y = lp(y, 900, 2) * np.minimum(t / 0.02, 1) * np.minimum((0.55 - t) / 0.05, 1)
    p = [(0.0, y, 1.0)]
    n2 = int(0.5 * SR)
    t2 = tarr(n2)
    buzz = square(110, n2, 0.5) * 0.4 + square(113, n2, 0.5) * 0.4
    put(p, 0.75, lp(buzz, 1400, 2) * np.minimum(t2 / 0.003, 1) * np.minimum((0.5 - t2) / 0.02, 1), 0.7)   # game-show 'bzzt'
    put(p, 1.35, muted_trombone(55, 0.3, 0.8, True), 0.8)
    put(p, 1.7, muted_trombone(51, 0.7, 0.8, True, slide_to=45), 0.8)
    return render_oneshot(p, 0.4, (0.5, 0.005, 4500), 0.1)


def wheel_open():
    p = [(0.0, whoosh(0.22, 400, 3000, 0.5, 4), 0.9), (0.12, marimba(79, 0.3, 0.5), 0.8), (0.19, marimba(86, 0.4, 0.5), 0.8)]
    return render_oneshot(p, 0.2)


def wheel_close():
    p = [(0.0, whoosh(0.2, 3000, 400, 0.5, 5), 0.9), (0.0, marimba(86, 0.3, 0.4), 0.7), (0.07, marimba(79, 0.3, 0.4), 0.7)]
    return render_oneshot(p, 0.2)


def wheel_tick():
    return to_stereo(marimba(88, 0.12, 0.7))


def wheel_select():
    p = [(0.0, pluck(76, 0.5, 0.8, 0.8, 9), 0.9), (0.06, pluck(83, 0.6, 0.8, 0.8, 10), 0.9), (0.06, bell(float(mtof(95)), 0.8, 0.25, 0.4, 0.5), 0.6)]
    return render_oneshot(p, 0.2, (0.5, 0.005, 7000), 0.15)


def reaction_delighted():
    p = [(0.07 * i, pluck(m, 1.0, 0.7, 0.8, 30 + i), 0.9) for i, m in enumerate((72, 76, 79, 84, 88))]
    put(p, 0.4, bell(float(mtof(100)), 1.5, 0.5, 0.5, 0.5), 0.8)
    put(p, 0.4, slide_whistle(900, 1800, 0.3, 0.25), 0.6)
    return render_oneshot(p, 0.4, (0.9, 0.008, 7000), 0.25)


def reaction_meh():
    p = [(0.0, tuba(41, 0.25, 0.9), 0.9), (0.28, tuba(38, 0.45, 0.9), 0.9), (0.9, woodblock(800, 0.5), 0.7)]
    return render_oneshot(p, 0.2, (0.4, 0.005, 3500), 0.1)


JOBS = (("gesture_thumbs_up", thumbs_up, {}), ("gesture_point_laugh", point_laugh, {}), ("gesture_victory_pose", victory_pose, {}),
        ("gesture_heroic_salute", heroic_salute, {}), ("gesture_dramatic_bow", dramatic_bow, {}), ("gesture_shrug", shrug, {}),
        ("gesture_fart_disqualified", fart_disqualified, {}),
        ("wheel_open", wheel_open, {}), ("wheel_close", wheel_close, {}), ("wheel_tick", wheel_tick, dict(short_peak=-14)),
        ("wheel_select", wheel_select, {}),
        ("reaction_delighted", reaction_delighted, {}), ("reaction_meh", reaction_meh, {}))

if __name__ == "__main__":
    for name, fn, kw in JOBS:
        w(name, fn(), **kw)
