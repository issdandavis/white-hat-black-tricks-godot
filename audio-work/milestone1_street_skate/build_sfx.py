"""Milestone 1 street-skate one-shots, all from real CC0 Freesound recordings."""
import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf, json
SRC = {}
def rel(x): return x / (np.sqrt(np.mean(x**2)) + 1e-12)
def mix_at(base, add, t, g_db):
    n = max(len(base), int(round(t*SR))+len(add))
    b = np.zeros((n,2)); b[:len(base)] += base
    s = int(round(t*SR)); b[s:s+len(add)] += gain_db(add, g_db)
    return b
def peak_norm(x): return x / (np.abs(x).max() + 1e-12)
def fin(x, name, target=-18.5, fout=0.03, src=None):
    x = trim_onset(x, -32, 0.0015)
    x = trim_tail(x, -55, post=0.02)
    x = fade(x, 0.0012, fout)
    x = hp(x, 35)
    x = normalize_lufs(x, target, -1.8)
    sf.write(f'work/{name}.wav', x, SR, subtype='FLOAT')
    SRC[name] = src
    print(name, '%.2fs' % (len(x)/SR), '%.1f LUFS' % lufs(x))

asph = sf.read('work/skate_roll_asphalt_loop.wav', dtype='float64')[0]
def rollout(t0, dur, fout):
    r = asph[int(t0*SR):int((t0+dur)*SR)].copy()
    r = fade(r, 0.03, fout)
    return rel(r)

# ---------------- curb drops: real street-skateboarding jump landings (fs845526, C-V, CC0)
# 01: land at ~15.27 with its small rebound ~15.42, rolling away on the street
c1 = seg(845526, 15.20, 16.55)
c1 = hp(c1, 40)
fin(c1, 'skate_curb_drop_01', -18.5, 0.08, [845526])
# 02: land at ~35.81 with rebound ~35.95
c2 = seg(845526, 35.73, 37.05)
c2 = hp(c2, 40)
fin(c2, 'skate_curb_drop_02', -18.5, 0.08, [845526])

# ---------------- stair clatters
# 01: fs533978 '17 stair' (kaekhor) rapid step-down burst 7.88-8.55 then rolling out
s1 = seg(533978, 7.84, 9.45)
s1 = hp(s1, 45)
fin(s1, 'skate_stair_clatter_01', -18.5, 0.08, [533978])
# 02: fs533978 step-by-step descent 25.9-28.1
s2 = seg(533978, 25.86, 28.35)
s2 = hp(s2, 45)
fin(s2, 'skate_stair_clatter_02', -18.5, 0.08, [533978])

# ---------------- board toss-down: real board dropped on concrete (fs717547 nico-audio; fs515233 nolimitkid) + short asphalt roll-out
d1 = seg(717547, 0.0, 0.70)          # drop + two small deck bounces
d1 = trim_onset(d1, -35, 0.0015)
d1 = peak_norm(hp(d1, 40))
t1 = mix_at(d1, rollout(0.6, 0.55, 0.35), 0.42, -11)
fin(t1, 'skate_board_toss_01', -18.5, 0.06, [717547, 398883, 845526])
d2 = seg(515233, 0.50, 1.05)         # single crisp deck slap
d2 = trim_onset(d2, -35, 0.0015)
d2 = peak_norm(hp(d2, 40))
t2 = mix_at(d2, rollout(2.4, 0.6, 0.38), 0.30, -10)
fin(t2, 'skate_board_toss_02', -18.5, 0.06, [515233, 398883, 845526])

# ---------------- board pick-up: tail-pop flick (ollie tail snap) + hand catch on the deck
# 01: tail snap fs540777 (~13.12) + catch fs495817 (~5.32, short woody hand/deck contact)
p1a = trim_onset(seg(540777, 13.08, 13.42), -30, 0.0015); p1a = peak_norm(hp(p1a, 50))
p1b = trim_onset(seg(495817, 5.30, 5.62), -30, 0.0015); p1b = peak_norm(hp(p1b, 60))
p1b = fade(p1b, 0.001, 0.08)
q1 = mix_at(p1a, p1b, 0.20, -1.5)
fin(q1, 'skate_board_pickup_01', -18.5, 0.04, [540777, 495817])
# 02: tail snap fs515229 + catch fs495817 (~6.72)
o2 = seg(515229, 0.0, 3.0)
fin_tmp = trim_onset(o2, -30, 0.0015)
p2a = fin_tmp[:int(0.34*SR)]; p2a = peak_norm(hp(p2a, 50)); p2a = fade(p2a, 0.001, 0.06)
p2b = trim_onset(seg(495817, 6.70, 7.05), -30, 0.0015); p2b = peak_norm(hp(p2b, 60))
p2b = fade(p2b, 0.001, 0.08)
q2 = mix_at(p2a, p2b, 0.19, -1.0)
fin(q2, 'skate_board_pickup_02', -18.5, 0.04, [515229, 495817])
json.dump(SRC, open('work/sfx_sources.json','w'), indent=1)
