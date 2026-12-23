import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf, glob, os
from scipy.ndimage import minimum_filter1d, uniform_filter1d
def tp_db(x):
    return 20*np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
def limit(x, ceil_db=-1.8, look_ms=1.5, rel_ms=60):
    c = 10**(ceil_db/20)
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)
    pk = np.maximum.reduce([up[i::4][:len(x)] for i in range(4)])
    need = np.minimum(1.0, c / (pk + 1e-12))
    L = int(look_ms*SR/1000)
    g = minimum_filter1d(need, size=2*L+1, mode='nearest')
    g = uniform_filter1d(g, size=int(rel_ms*SR/1000), mode='nearest')
    g = np.minimum(g, minimum_filter1d(need, size=2*L+1, mode='nearest'))
    return x * g[:, None]
names = ['skate_roll_asphalt_loop','skate_curb_drop_01','skate_curb_drop_02','skate_stair_clatter_01','skate_stair_clatter_02',
         'skate_board_toss_01','skate_board_toss_02','skate_board_pickup_01','skate_board_pickup_02','amb_cafe_row_front_st_loop','sfx_campus_class_bell']
os.makedirs('out', exist_ok=True)
for n in names:
    x, sr = sf.read(f'work/{n}.wav', dtype='float64'); assert sr == SR
    t0 = tp_db(x)
    if t0 > -1.8:
        for _ in range(4):
            x = limit(x, -1.9)
            if tp_db(x) <= -1.8: break
        sf.write(f'work/{n}.wav', x, SR, subtype='FLOAT')
    write_ogg(f'out/{n}.ogg', x, 6)
    print(n, 'tp before %.2f' % t0, 'after %.2f' % tp_db(x), 'lufs %.1f' % lufs(x))
