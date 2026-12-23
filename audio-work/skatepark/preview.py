from sklib import *
import soundfile as sf, subprocess
def L(n): return read_any(f'out/{n}.ogg')
def cut(x, t0, t1, fi=0.05, fo=0.3):
    y = x[int(t0*SR):int(t1*SR)].copy(); return fade(y, fi, fo)
def cat(parts, gap=0.35, x=0.0):
    out = []
    for p in parts:
        out.append(p); out.append(np.zeros((int(gap*SR), 2)))
    return np.concatenate(out)
def lvl(x, target):
    return gain_db(x, target - lufs(x))
parts = []
# rolls
parts.append(cut(L('skate_roll_concrete_loop'), 0, 5.0, 0.1, 0.4))
parts.append(cut(L('skate_roll_wood_loop'), 0, 5.0, 0.1, 0.4))
parts.append(np.zeros((int(0.3*SR),2)))
for n in ['skate_push_01','skate_push_02','skate_push_03','skate_push_04']:
    parts += [L(n), np.zeros((int(0.3*SR),2))]
for n in ['skate_ollie_pop_01','skate_ollie_pop_02','skate_ollie_pop_03']:
    parts += [L(n), np.zeros((int(0.45*SR),2))]
for n in ['skate_land_concrete_01','skate_land_concrete_02','skate_land_concrete_03','skate_land_wood_01','skate_land_wood_02']:
    parts += [L(n), np.zeros((int(0.4*SR),2))]
parts.append(np.zeros((int(0.3*SR),2)))
parts.append(cut(L('skate_grind_metal_loop'), 0, 4.5, 0.05, 0.3))
parts.append(cut(L('skate_grind_stone_loop'), 0, 4.0, 0.05, 0.3))
for n in ['skate_grind_lock_01','skate_grind_lock_02']:
    parts += [L(n), np.zeros((int(0.5*SR),2))]
for n in ['skate_bail_01','skate_bail_02','skate_bail_03']:
    parts += [L(n), np.zeros((int(0.35*SR),2))]
parts.append(np.zeros((int(0.4*SR),2)))
for n in ['skate_combo_01','skate_combo_02','skate_combo_03','skate_combo_04']:
    parts += [L(n)[:int(0.75*SR)], np.zeros((int(0.05*SR),2))]
parts += [L('skate_combo_bank'), np.zeros((int(0.3*SR),2)), L('skate_combo_drop'), np.zeros((int(0.6*SR),2))]
# ambience sweep morning -> afternoon -> dusk, equal-power crossfades
def sweep():
    m = L('amb_harbor_skatepark_morning'); a = L('amb_harbor_skatepark_afternoon'); d = L('amb_harbor_skatepark_dusk')
    seg_len = int(9*SR); X = int(3*SR)
    t = np.linspace(0, 1, X)[:, None]
    fo = np.cos(t*np.pi/2); fi = np.sin(t*np.pi/2)
    p1 = m[:seg_len+X]; p2 = a[int(2*SR):int(2*SR)+seg_len+X]; p3 = d[int(4*SR):int(4*SR)+seg_len+X]
    o = np.concatenate([p1[:seg_len], p1[seg_len:seg_len+X]*fo + p2[:X]*fi, p2[X:seg_len], p2[seg_len:seg_len+X]*fo + p3[:X]*fi, p3[X:seg_len+X]])
    return fade(o, 1.0, 1.5)
parts.append(lvl(sweep(), -20.0))
parts.append(np.zeros((int(0.6*SR),2)))
# music excerpt ~22 s from the top, fade out
mu = L('mus_skatepark_day_loop')
parts.append(fade(mu[:int(22*SR)].copy(), 0.05, 2.5))
prev = np.concatenate(parts)
prev = normalize_lufs(prev, -17.0, -1.6)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
def limit(x, ceil_db=-2.6):
    c = 10**(ceil_db/20)
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    pk = np.maximum.reduce([up[i::4][:len(x)] for i in range(4)])
    need = np.minimum(1.0, c/(pk+1e-12))
    L = int(0.0015*SR)
    g = minimum_filter1d(need, 2*L+1, mode='nearest')
    g = np.minimum(uniform_filter1d(g, int(0.06*SR), mode='nearest'), g)
    return x*g[:,None]
for _ in range(3): prev = limit(prev)
sf.write('/tmp/skate_prev.wav', prev, SR, subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/skate_prev.wav','-c:a','libmp3lame','-b:a','192k','-ar','44100','../previews/skatepark_audio_preview.mp3'], check=True)
print('preview %.1f s' % (len(prev)/SR), 'lufs %.1f' % lufs(prev))
