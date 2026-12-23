"""Skate SFX one-shots + grind loops, all from real CC0 Freesound recordings."""
from sklib import *
import soundfile as sf, json
OUT = {}
SRC = {}
def rd(n): return sf.read(f'cand/{n}.wav', dtype='float64')[0]
def env_gate(x, thresh_db=-50, pre=0.0015, post=0.03, hold=0.08):
    x = trim_onset(x, thresh_db, pre)
    return x
def fin(x, name, target=-18.0, fout=0.025, fin_=0.0015):
    x = trim_onset(x, -30, 0.002)
    x = trim_tail(x, -58, post=0.02)
    x = fade(x, fin_, fout)
    x = hp(x, 40)
    x = normalize_lufs(x, target, -1.8)
    sf.write(f'work/{name}.wav', x, SR, subtype='FLOAT')
    OUT[name] = x
    return x
def mix_at(base, add, t, g_db):
    n = max(len(base), int(t*SR)+len(add))
    b = np.zeros((n,2)); b[:len(base)] += base
    s = int(t*SR); b[s:s+len(add)] += gain_db(add, g_db)
    return b
def rel(x):
    """level relative normalisation helper: return x scaled to rms 1"""
    return x / (np.sqrt(np.mean(x**2)) + 1e-12)

roll_c = sf.read('work/skate_roll_concrete_loop.wav')[0]

# ---------------- pushes: real shoe-sole scuff (fs170499) + wheel surge from real concrete roll (fs243765)
def surge(t0, dur=0.75):
    s = roll_c[int(t0*SR):int((t0+dur)*SR)].copy()
    n = len(s); e = np.ones(n)
    a = int(0.28*SR); e[:a] = np.linspace(0.15, 1.0, a)**1.5
    r = int(0.3*SR); e[-r:] *= np.linspace(1, 0, r)
    return s * e[:, None]
for k, (sc, t0, gd) in enumerate([('push_scuff_d', 0.5, -7), ('push_scuff_a', 2.0, -7), ('push_scuff_e', 3.6, -7), ('push_scuff_b', 4.8, -8)], 1):
    s = rd(sc); s = trim_onset(s, -40, 0.002)
    x = mix_at(rel(s), rel(surge(t0)), 0.06, gd)
    x = shelf(x, 5000, -2.5, 'high')
    fin(x, f'skate_push_{k:02d}')
    SRC[f'skate_push_{k:02d}'] = [170499, 243765]

# ---------------- ollies
fin(rd('ollie_a')[:int(0.62*SR)], 'skate_ollie_pop_01'); SRC['skate_ollie_pop_01'] = [540777]
_c = OUT['skate_ollie_pop_01']; _c = _c[int(0.075*SR):].copy(); _c[:int(0.002*SR)] *= np.linspace(0,1,int(0.002*SR))[:,None]; _c = normalize_lufs(_c, -18.0, -1.8); sf.write('work/skate_ollie_pop_01.wav', _c, SR, subtype='FLOAT'); OUT['skate_ollie_pop_01']=_c
fin(rd('ollie_e'), 'skate_ollie_pop_02'); SRC['skate_ollie_pop_02'] = [515229]
_c = OUT['skate_ollie_pop_02']; _c = _c[int(0.075*SR):].copy(); _c[:int(0.002*SR)] *= np.linspace(0,1,int(0.002*SR))[:,None]; _c = normalize_lufs(_c, -18.0, -1.8); sf.write('work/skate_ollie_pop_02.wav', _c, SR, subtype='FLOAT'); OUT['skate_ollie_pop_02']=_c
fin(rd('ollie_c'), 'skate_ollie_pop_03'); SRC['skate_ollie_pop_03'] = [348321]

# ---------------- landings concrete
for k, (c, src) in enumerate([('land_c', 478164), ('land_d', 515233), ('land_e', 515233)], 1):
    fin(rd(c), f'skate_land_concrete_{k:02d}'); SRC[f'skate_land_concrete_{k:02d}'] = [src]
_c = OUT['skate_land_concrete_01']; _c = _c[int(0.137*SR):].copy(); _c[:int(0.002*SR)] *= np.linspace(0,1,int(0.002*SR))[:,None]; _c = normalize_lufs(_c, -18.0, -1.8); sf.write('work/skate_land_concrete_01.wav', _c, SR, subtype='FLOAT'); OUT['skate_land_concrete_01']=_c
# ---------------- landings wood
for k, (c, src) in enumerate([('landw_d', 196702), ('landw_c', 435213)], 1):
    fin(rd(c), f'skate_land_wood_{k:02d}'); SRC[f'skate_land_wood_{k:02d}'] = [src]
_c = OUT['skate_land_wood_01']; _c = _c[int(0.085*SR):].copy(); _c[:int(0.002*SR)] *= np.linspace(0,1,int(0.002*SR))[:,None]; _c = normalize_lufs(_c, -18.0, -1.8); sf.write('work/skate_land_wood_01.wav', _c, SR, subtype='FLOAT'); OUT['skate_land_wood_01']=_c

# ---------------- grind lock-ins
lk = rd('lock_m'); lk = lk[:int(0.33*SR)].copy(); lk[-int(0.04*SR):] *= np.linspace(1,0,int(0.04*SR))[:,None]
fin(lk, 'skate_grind_lock_01'); SRC['skate_grind_lock_01'] = [655371]
lk = rd('lock_s'); lk = lk[:int(0.27*SR)].copy(); lk[-int(0.05*SR):] *= np.linspace(1,0,int(0.05*SR))[:,None]
fin(lk, 'skate_grind_lock_02'); SRC['skate_grind_lock_02'] = [655372]

# ---------------- bails: board crash/clatter + body fall thud
for k, (bc, body, srcs, gb) in enumerate([('bail_a', 'body_a', [669937, 614064], -3), ('bail_b', 'body_b', [669936, 673424], -3), ('bail_c', 'body_c', [740121, 346695], -4)], 1):
    a = trim_onset(rd(bc), -40, 0.002); b = trim_onset(rd(body), -40, 0.002)
    x = mix_at(rel(a), rel(b), 0.09, gb)
    fin(x, f'skate_bail_{k:02d}', fout=0.05); SRC[f'skate_bail_{k:02d}'] = srcs

# ---------------- grind loops
L = int(4.0*SR); X = int(0.25*SR)
m = seg(845524, 4.55, 7.75) if True else None
m = hp(m, 60); m = flatten(m, 0.3, 0.7, 6)
lm = xloop(m, int(2.95*SR), X)
# extend to ~4 s by crossfading loop with itself
lm2 = xfade_concat([lm, lm], X)[:L]
lm2 = xloop(np.concatenate([lm2, lm[:X+10]]), L, X) if len(lm2) >= L else lm2
st = seg(655372, 19.62, 21.25)
st = hp(st, 50); st = flatten(st, 0.15, 0.9, 10)
from scipy.signal import resample_poly
st = resample_poly(st, 100, 88, axis=0)   # ~12% slower/lower: heavier stone scrape
Ls = int(3.2*SR)
st = xfade_concat([st, st, st], int(0.15*SR))
ls2 = xloop(st, Ls, int(0.18*SR))
for name, y, src in [('skate_grind_metal_loop', lm2, 845524), ('skate_grind_stone_loop', ls2, 655372)]:
    y = normalize_lufs(y, -19.0)
    sf.write(f'work/{name}.wav', y, SR, subtype='FLOAT'); OUT[name] = y; SRC[name] = [src]
json.dump(SRC, open('work/sfx_sources.json', 'w'), indent=1)
for n, x in OUT.items(): print(n, '%.2f s' % (len(x)/SR), 'lufs %.1f' % lufs(x))
