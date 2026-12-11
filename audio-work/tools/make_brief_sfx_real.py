"""Brief SFX v3 — REAL RECORDINGS first (Issac: the synthesized versions sounded fake/beepy).
Cardboard, tape, can, fizz, sofa springs, cushions, sword, metal pipes, steam, thunder, horns and the sad trombone are edited from CC0 recordings:
  * Kenney packs (CC0): RPG Audio, Impact Sounds, Interface Sounds, Sci-Fi Sounds, Casino Audio   (third_party/kenney/*.zip)
  * freesound.org sounds whose own page says Creative Commons 0 (third_party/freesound_cc0/fs<ID>.mp3; ids, authors, pages in fs_sources.json)
Synthesis is kept ONLY for musical stingers (trivia correct/streak, fanfare, shimmer, the voyage brass phrase) and the hologram sparkles.
Every output's sources go to tools/brief_sfx_manifest.json -> LICENSES.md (make_license_log.py).
Run:  python3 make_brief_sfx_real.py          -> ../sfx/* (29 files) + ../previews/brief_sfx_preview_v3.mp3
      python3 make_brief_sfx_real.py sfx | preview"""
import os, sys, json, subprocess, tempfile
import numpy as np, soundfile as sf
import make_brief_sfx as B
from make_brief_sfx import *            # synth helpers, stingers, mix/place/save, LOG, make_preview pieces
from kenney_src import kload, trim
from synthlib import SR, lp, hp, to_stereo, reverb, write_ogg

FS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "freesound_cc0")
FSLOG = json.load(open(os.path.join(FS, "fs_sources.json")))
ARCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "archive", "brief_sfx_v2_synth")
def OLD(rel):
    """the synthesized v2 version (archived), used as a musical/sparkle layer so re-runs never stack on their own output"""
    return sf.read(os.path.join(ARCH, rel + ".ogg"))[0]
_cache = {}
def _fs(fid):
    if fid not in _cache:
        wav = f"/tmp/_fs{fid}.wav"
        if not os.path.exists(wav):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(FS, f"fs{fid}.mp3"), "-ar", str(SR), "-ac", "2", wav], check=True)
        y = sf.read(wav)[0].mean(1)          # mono-sum: the freesound stereo layers cost up to -2.5 LU in mono (comb filtering) in the first build
        _cache[fid] = np.stack([y, y], 1)
    return _cache[fid]
USED = {}
def R(fid, a=0.0, b=None, g=1.0, lo=None, hi=None, rate=1.0, norm=-3.0):
    """Slice [a,b] s of freesound id, optional filters and speed/pitch change, peak-normalised to `norm` dBFS then scaled by g."""
    x = _fs(fid)
    x = x[int(a * SR): int(b * SR) if b else None].copy()
    if rate != 1.0:
        n = int(len(x) / rate); idx = np.linspace(0, len(x) - 1, n)
        x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    if hi: x = lp(x, hi, 2)
    if lo: x = hp(x, lo, 2)
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (norm / 20)
    k = min(int(0.004 * SR), len(x) // 6); x[:k] *= np.linspace(0, 1, k)[:, None]
    k = min(int(0.02 * SR), len(x) // 4); x[-k:] *= np.linspace(1, 0, k)[:, None]
    USED.setdefault(fid, FSLOG[str(fid)])
    return x * g
def src_str(*fids, kenney="", extra=""):
    bits = []
    for f in fids:
        e = FSLOG[str(f)]
        bits.append(f"freesound #{f} '{e['title']}' by {e['user']} (CC0)")
    s = "; ".join(bits)
    if kenney: s += ("; " if s else "") + "Kenney " + kenney + " (CC0)"
    if extra: s += "; " + extra
    return s
def KK(pack, name, dur=None, cut=None, g=1.0):
    return B.K(pack, name, dur, cut) * g

# ------------------------------------------------------------------ cardboard boxes (all real)
def boxes():
    # pick up: hand slide on cardboard + a little cloth/flap
    p = [(0.0, R(459432, 0.07, 0.62, 1.0, lo=150), 1.0), (0.05, KK("rpg", "cloth1", g=0.5), 0.6), (0.30, R(575290, 0.0, 0.2, 0.25, hi=2500), 0.5)]
    save("boxes/box_pickup_1", mix(p, 0.06), src_str(459432, 575290, kenney="RPG Audio cloth1.ogg"), short_peak=-7, mode="peak")
    p = [(0.0, R(235807, 0.10, 0.50, 1.0, lo=150), 1.0), (0.04, KK("rpg", "cloth2", g=0.5), 0.6)]
    save("boxes/box_pickup_2", mix(p, 0.06), src_str(235807, kenney="RPG Audio cloth2.ogg"), short_peak=-7, mode="peak")
    # set down: real box drops
    p = [(0.0, R(575290, 0.0, 0.48, 1.0, lo=60), 1.0), (0.0, KK("impact", "impactSoft_medium_000", 0.35, 900, 0.5), 0.6)]
    save("boxes/box_set_down_1", mix(p, 0.06), src_str(575290, kenney="Impact Sounds impactSoft_medium_000.ogg"), short_peak=-7, mode="peak")
    p = [(0.0, R(500283, 0.0, 0.5, 1.0, lo=60), 1.0), (0.01, R(346169, 0.54, 0.9, 0.5, hi=5000), 0.7)]
    save("boxes/box_set_down_2", mix(p, 0.06), src_str(500283, 346169), short_peak=-7, mode="peak")
    # slide
    p = [(0.0, R(459432, 0.08, 1.05, 1.0, lo=120), 1.0), (0.80, KK("impact", "impactSoft_medium_001", 0.3, 800, 0.45), 0.5)]
    save("boxes/box_slide", mix(p, 0.06), src_str(459432, kenney="Impact Sounds impactSoft_medium_001.ogg"), short_peak=-7, mode="peak")
    # tape rip (real packing tape)
    p = [(0.0, R(273450, 0.0, 0.95, 1.0, lo=200), 1.0), (0.0, R(151446, 0.07, 0.6, 0.35, lo=300, hi=9000), 0.7)]
    save("boxes/box_tape_rip", mix(p, 0.06), src_str(273450, 151446), short_peak=-7, mode="peak")
    # stack topple: a cascade of real box drops, crunch, and the last thud
    p = [(0.00, R(364932, 0.0, 0.5, 0.5, lo=100), 0.7),
         (0.20, R(500283, 0.0, 0.5, 0.9), 0.9),
         (0.45, R(346169, 0.54, 1.1, 1.0), 1.0),
         (0.80, R(411678, 2.50, 3.10, 0.9), 0.9),
         (1.10, R(563736, 0.0, 0.5, 0.8), 0.8),
         (1.40, R(575290, 0.0, 0.5, 0.9), 0.9),
         (0.15, KK("rpg", "creak2", g=0.4), 0.5)]
    save("boxes/box_stack_topple", mix(p, 0.15), src_str(364932, 500283, 346169, 411678, 563736, 575290, kenney="RPG Audio creak2.ogg"))
    # comic collapse: slower crumple + soft whump + a spring boing + a short sad-horn wah
    p = [(0.0, R(563736, 0.0, 0.52, 1.0), 1.0), (0.12, R(678536, 0.0, 0.9, 0.8), 0.8),
         (0.55, KK("impact", "impactSoft_heavy_002", 0.5, 700, 0.6), 0.6),
         (0.85, R(510496, 2.0, 3.0, 0.45, hi=7000, norm=-6), 0.6),
         (1.15, R(362206, 0.30, 1.3, 0.45, norm=-8), 0.5)]
    save("boxes/box_collapse_comic", mix(p, 0.2), src_str(563736, 678536, 510496, 362206, kenney="Impact Sounds impactSoft_heavy_002.ogg"))

# ------------------------------------------------------------------ hearing
def hearing():
    # thunder: a real thunder clap; a light triangle 'wink' on top so it reads as a gag, not a scare
    th = R(436790, 0.0, 2.4, 1.0, hi=7500, norm=-2)
    p = [(0.0, th, 1.0), (1.55, B.triangle(3200, 1.0, 0.35), 0.5), (1.6, B.chime(79, 1.2, 0.2, 0.8), 0.4)]
    x = mix(p, 0.2)
    save("hearing/hearing_thunderclap", x + reverb(x, 1.2, 0.02, 3500) * 0.5,
         src_str(436790, extra="short original triangle/bell wink by MELON DIABLO (the gag)"))
    # toupee lift: cloth + flutter of wings (a flap) + a small spring boing
    p = [(0.0, KK("rpg", "cloth2", g=0.7), 0.8), (0.06, R(877979, 0.10, 0.95, 1.0, lo=250), 1.0), (0.12, KK("rpg", "cloth4", g=0.5), 0.5),
         (0.55, R(510496, 2.0, 2.7, 0.4, hi=6000, norm=-6, rate=1.25), 0.45)]
    save("hearing/hearing_toupee_lift", mix(p, 0.1), src_str(877979, 510496, kenney="RPG Audio cloth2.ogg, cloth4.ogg"))
    # radiator: pipe clanks + real steam
    p = [(0.00, R(164572, 0.0, 0.7, 1.0, lo=80), 1.0), (0.18, KK("rpg", "metalPot1", g=0.6), 0.6),
         (0.36, KK("impact", "impactMetal_medium_002", g=0.7), 0.7), (0.55, KK("rpg", "metalPot3", g=0.5), 0.5),
         (0.20, R(234782, 0.45, 1.40, 0.9, lo=800, hi=9000), 0.7), (0.9, R(523065, 0.85, 1.9, 0.6, lo=400, hi=9000), 0.5)]
    save("hearing/hearing_radiator_clank", mix(p, 0.15), src_str(164572, 234782, 523065, kenney="RPG Audio metalPot1/3, Impact Sounds impactMetal_medium_002"))

# ------------------------------------------------------------------ hologram + trivia: sci-fi/UI from Kenney, stingers stay musical
def evidence_and_trivia():
    # replace the non-musical ones with Kenney-led versions, keeping the synth sparkle underneath
    # (the holo_* sparkles are layered on top of Kenney sci-fi/interface sounds, so they sit in a real 'device' sound)
    ha = [(0.0, KK("scifi", "forceField_001", g=0.55), 0.8), (0.0, KK("interface", "maximize_006", g=0.5), 0.7)]
    old = OLD("evidence/holo_appear")
    save("evidence/holo_appear", mix(ha + [(0.0, old, 0.6)], 0.1), "Kenney Sci-Fi Sounds forceField_001, Interface Sounds maximize_006 (CC0) + original synth sparkle by MELON DIABLO")
    for nm, k1, d1, k2, d2 in (("holo_flip", "switch_003", None, "maximize_003", None), ("holo_slide", "scroll_004", 0.45, "minimize_004", None)):
        old = OLD(f"evidence/{nm}")
        save(f"evidence/{nm}", mix([(0.0, KK("interface", k1, d1, g=0.7), 0.8), (0.0, KK("interface", k2, d2, g=0.5), 0.6), (0.0, old, 0.4)], 0.05),
             f"Kenney Interface Sounds {k1}, {k2} (CC0) + original synth sparkle by MELON DIABLO", short_peak=-7, mode="peak", fade_out=0.08)
    old = OLD("evidence/holo_slam_objection")
    save("evidence/holo_slam_objection", mix([(0.0, KK("impact", "impactMetal_heavy_001", g=0.8), 0.9), (0.0, KK("scifi", "forceField_003", g=0.6), 0.6),
                                              (0.03, KK("impact", "impactPlank_medium_003", g=0.6), 0.5), (0.0, old, 0.5)], 0.2),
         "Kenney Impact Sounds impactMetal_heavy_001, impactPlank_medium_003 + Sci-Fi forceField_003 (CC0) + original synth stinger by MELON DIABLO")
    # trivia: wrong = real sad trombone (+ buzzer); buzz-in = real game-show buzzer; correct/streak stay musical (synth)
    save("trivia/trivia_wrong_funny", mix([(0.0, R(259290, 0.40, 0.75, 0.5, norm=-8), 0.5), (0.12, R(175409, 0.22, 1.95, 1.0, norm=-3), 1.0)], 0.1),
         src_str(259290, 175409))
    save("trivia/trivia_buzzer_in", mix([(0.0, R(164089, 0.28, 0.60, 1.0, norm=-3), 1.0)], 0.04), src_str(164089), short_peak=-7, mode="peak", fade_out=0.06)

# ------------------------------------------------------------------ voyage: keep the brass phrase; real gull, waves, ferry horn
def voyage():
    p = [(0.0, R(587098, 0.5, 4.1, 0.6, hi=6000, norm=-8), 0.8)]
    for t, m, d in ((0.25, 67, 0.22), (0.50, 62, 0.22), (0.75, 67, 0.35), (1.15, 74, 0.9)):
        for add in (0, 7):
            p.append((t, brass(m + add - 12, d, 0.85), 0.33))
    p.append((0.75, recorder(79, 0.4, 0.55), 0.6)); p.append((1.15, recorder(86, 0.9, 0.6), 0.6)); p.append((1.15, timpani(98, 0.8, 0.7), 0.5))
    p.append((1.55, R(263786, 0.0, 0.4, 0.8, lo=500, norm=-6), 0.7))
    p.append((1.95, R(263786, 0.0, 0.4, 0.5, lo=500, norm=-8, rate=0.92), 0.55))
    p.append((2.35, R(261847, 0.0, 1.4, 0.35, hi=4000, norm=-8), 0.5))          # ferry horn: the boat
    p.append((2.75, timpani(70, 0.5, 0.9), 0.7))                                  # the city-bus punchline: pothole
    p.append((2.75, R(500283, 0.0, 0.4, 0.7, lo=60, hi=3000, norm=-6), 0.6))
    p.append((2.82, boing(140, 0.4, 0.4), 0.35))
    x = render_oneshot(p, 0.6, (1.6, 0.03, 4500), 0.35)
    save("voyage/gus_voyage_sting", x, src_str(587098, 263786, 261847, 500283, extra="brass/recorder/timpani phrase by MELON DIABLO (synth, musical)"))

# ------------------------------------------------------------------ soda: real can, real fizz
def soda():
    save("soda/soda_can_crack", mix([(0.0, R(703669, 0.0, 0.40, 1.0, lo=100, hi=9000), 1.0)], 0.05), src_str(703669), short_peak=-7, mode="peak")
    save("soda/soda_fizz", mix([(0.0, R(411218, 0.82, 2.60, 1.0, lo=300, hi=9000), 1.0), (0.0, R(187355, 0.6, 2.4, 0.5, lo=300, hi=9000, norm=-6), 0.6)], 0.1), src_str(411218, 187355))
    save("soda/soda_crack_and_fizz", mix([(0.0, R(689705, 0.45, 2.30, 1.0, lo=100, hi=9000), 1.0), (0.05, R(703669, 0.0, 0.4, 0.5, lo=200), 0.5)], 0.1), src_str(689705, 703669))
    # shimmer: the musical chimes (synth) over a real fizz bed
    old = OLD("soda/soda_offering_shimmer")
    save("soda/soda_offering_shimmer", mix([(0.0, R(411218, 0.8, 3.0, 0.5, lo=600, hi=10000, norm=-10), 0.5), (0.0, old, 0.9)], 0.2),
         src_str(411218, extra="chime shimmer by MELON DIABLO (synth, musical)"))
    # thunder approval: real thunder + the can + a chime
    old = OLD("soda/soda_thunder_approval")
    x = mix([(0.0, R(436794, 0.0, 1.6, 0.9, hi=7000, norm=-3), 1.0), (0.55, R(703669, 0.0, 0.4, 0.5), 0.5), (0.9, B.chime(84, 1.0, 0.2, 0.8), 0.35)], 0.2)
    save("soda/soda_thunder_approval", x + reverb(x, 1.0, 0.02, 4000) * 0.4, src_str(436794, 703669, extra="bell wink by MELON DIABLO"))

# ------------------------------------------------------------------ the couch
def excalibur():
    x = mix([(0.0, R(581594, 0.28, 1.26, 1.0, lo=250), 1.0), (0.05, R(107589, 0.0, 0.65, 0.7, lo=250), 0.7), (0.45, B.triangle(4200, 0.9, 0.2), 0.3)], 0.2)
    save("excalibur/sofa_sword_shing", x + reverb(x, 1.0, 0.015, 6000) * 0.5, src_str(581594, 107589, extra="small triangle ring by MELON DIABLO"))
    # fanfare stays musical
    # spring boing: leather couch stress + real spring boings
    p = [(0.0, R(501015, 0.42, 1.0, 0.7, lo=150), 0.7), (0.20, R(510496, 2.0, 3.35, 1.0, hi=8000, norm=-3), 1.0), (0.55, R(361374, 0.88, 1.5, 0.5, hi=8000, norm=-6), 0.5)]
    save("excalibur/sofa_spring_boing", mix(p, 0.1), src_str(501015, 510496, 361374))
    # cushion poof: pillow hit + cushion impact + a puff of air
    p = [(0.0, R(872227, 0.0, 0.4, 1.0, lo=50), 1.0), (0.02, R(593948, 0.10, 0.7, 0.7, lo=60, hi=6000), 0.7), (0.05, R(398077, 1.0, 1.5, 0.35, lo=500, hi=9000, norm=-9), 0.4)]
    save("excalibur/sofa_cushion_poof", mix(p, 0.08), src_str(872227, 593948, 398077), short_peak=-7, mode="peak")

KEEP_SYNTH = ["trivia/trivia_correct", "trivia/trivia_streak", "excalibur/sofa_heroic_fanfare"]   # musical stingers: unchanged synth from v2 (still in sfx/)

if __name__ == "__main__":
    which = sys.argv[1:] or ["all"]
    if "all" in which: which = ["sfx", "preview"]
    if "sfx" in which:
        B.LOG.clear()
        boxes(); hearing(); evidence_and_trivia(); voyage(); soda(); excalibur()
        old = {r[0]: r for r in json.load(open(os.path.join(ARCH, "brief_sfx_manifest.json")))}
        for rel in KEEP_SYNTH:
            B.LOG.append(old["sfx/" + rel + ".ogg"])
        man = os.path.join(B.HERE, "brief_sfx_manifest.json")
        json.dump(B.LOG, open(man, "w"), indent=1)
        print(f"  wrote {man} ({len(B.LOG)} files)")
    if "preview" in which:
        B.make_preview("brief_sfx_preview_v3.mp3")
