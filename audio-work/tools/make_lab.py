"""Python-lab sounds (CampusOS on Jules's PC), playful: NEW ARTIFACT ACQUIRED (sci-fi meets Greek myth),
lab pass, lab fail (funny, not harsh), per-check soft ding/dunk, the Oracle-of-Delphi hint, and 'CampusOS is offline'.
Original. Run: python3 make_lab.py -> ../sfx/lab/"""
import os
from toys import *
from music_core import arp_voice, pad_voice

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx", "lab")


def w(name, x, **kw):
    write_ogg(os.path.join(OUT, name + ".ogg"), finish(x, **kw), 6)


def artifact():
    p = []
    # sci-fi rising shimmer
    for i, m in enumerate((60, 64, 67, 71, 74, 79, 83, 86, 91)):
        put(p, 0.06 * i, arp_voice(m + 12, 0.1, 0.9, 5000, 1.4), 0.7)
        put(p, 0.06 * i, bell(float(mtof(m + 24)), 0.9, 0.3, 0.5, 0.3), 0.8)
    put(p, 0.0, whoosh(0.7, 300, 6000, 0.4, 12), 0.8)
    # harp swirl + brass "ta-da", Greek-style
    put(p, 0.7, harp_gliss([57, 60, 64, 67, 72, 76, 79, 84], 0.06, 0.5, 90), 0.7)
    for t, m, d in ((1.2, 72, 0.15), (1.38, 76, 0.15), (1.56, 79, 1.2)):
        for add in (0, 4, 7):
            put(p, t, brass(m + add - 12, d, 0.85), 0.33)
    put(p, 1.56, timpani(98, 1.2, 0.8), 0.7)
    put(p, 1.56, cymbal(1.8, 0.4, 0.6), 0.6)
    put(p, 1.6, triangle(3900, 1.8, 0.45), 0.6)
    for k, m in enumerate((96, 100, 103, 108)):
        put(p, 2.0 + 0.1 * k, bell(float(mtof(m)), 1.4, 0.4, 0.5, 0.3), 0.8)
    return render_oneshot(p, 1.0, (1.6, 0.012, 6500), 0.3)


def lab_pass():
    p = []
    for i, m in enumerate((72, 76, 79, 84, 88)):
        put(p, 0.075 * i, marimba(m, 0.5, 0.8), 0.8)
        put(p, 0.075 * i, pluck(m - 12, 0.6, 0.6, 0.7, 40 + i), 0.5)
    put(p, 0.4, triangle(4000, 1.2, 0.5), 0.7)
    put(p, 0.42, slide_whistle(700, 1700, 0.28, 0.3), 0.6)
    return render_oneshot(p, 0.4, (0.9, 0.008, 7000), 0.25)


def lab_fail():
    p = []
    for t, m, d in ((0.0, 62, 0.3), (0.42, 61, 0.3), (0.84, 60, 0.3)):
        put(p, t, muted_trombone(m, d, 0.8, True), 0.9)
    put(p, 1.26, muted_trombone(59, 0.9, 0.8, True, slide_to=50), 0.9)
    put(p, 1.0, boing(260, 0.6, 0.2), 0.7)
    put(p, 2.3, marimba(86, 0.4, 0.5), 0.5)      # a polite little "plink" as the last word
    return render_oneshot(p, 0.4, (0.5, 0.006, 4500), 0.15)


def check_pass_soft():
    p = [(0.0, marimba(88, 0.4, 0.7), 1.0), (0.07, marimba(95, 0.5, 0.6), 1.0)]
    return render_oneshot(p, 0.15, (0.4, 0.004, 7000), 0.15)


def check_fail_soft():
    p = [(0.0, marimba(55, 0.35, 0.9), 1.0), (0.13, marimba(52, 0.4, 0.9), 1.0), (0.0, woodblock(700, 0.4), 0.8)]
    return render_oneshot(p, 0.1, (0.3, 0.004, 4500), 0.1)


def hint_oracle():
    p = []
    put(p, 0.0, harp_gliss([69, 72, 76, 81, 84, 88, 93], 0.07, 0.45, 110), 0.7)
    for m in (64, 69, 72):
        put(p, 0.1, pad_voice(m, 1.0, 0.45, 1.0, 3000, vel=0.45), 0.5)
    put(p, 0.5, flute(88, 0.9, 0.5), 0.5)       # airy 'ooooh' of the Oracle
    for k, m in enumerate((100, 105)):
        put(p, 0.9 + 0.15 * k, bell(float(mtof(m)), 1.4, 0.4, 0.5, 0.3), 0.8)
    return render_oneshot(p, 0.6, (1.6, 0.012, 6500), 0.35)


def offline():
    p = []
    put(p, 0.0, slide_whistle(900, 300, 0.45, 0.4), 0.8)
    put(p, 0.55, slide_whistle(700, 220, 0.5, 0.4), 0.8)
    put(p, 0.0, tuba(43, 0.4, 0.7), 0.5)
    put(p, 0.55, tuba(38, 0.5, 0.7), 0.5)
    put(p, 1.25, woodblock(600, 0.6), 0.8)
    return render_oneshot(p, 0.2, (0.4, 0.004, 4500), 0.1)


JOBS = (("lab_artifact_acquired", artifact, {}), ("lab_pass", lab_pass, {}), ("lab_fail_funny", lab_fail, {}),
        ("lab_check_pass_soft", check_pass_soft, dict(short_peak=-10, mode="peak")),
        ("lab_check_fail_soft", check_fail_soft, dict(short_peak=-10, mode="peak")),
        ("lab_hint_oracle", hint_oracle, {}), ("lab_offline_deflate", offline, {}))

if __name__ == "__main__":
    for n, f, kw in JOBS:
        w(n, f(), **kw)
