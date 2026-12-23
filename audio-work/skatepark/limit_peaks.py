"""Final true-peak safety: lookahead limiter (4x oversampled detection) to <= -1.8 dBTP, then export ogg q6."""
from sklib import *
import soundfile as sf, glob, os
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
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
for f in sorted(glob.glob('work/skate_*.wav') + glob.glob('work/amb_*.wav') + glob.glob('work/mus_*.wav')):
    n = os.path.basename(f)[:-4]
    x, sr = sf.read(f, dtype='float64')
    if n.startswith('mus_'):
        xp = np.concatenate([x[-SR:], x, x[:SR]]); xp = hp(xp, 30)[SR:-SR]; x = normalize_lufs(xp, -17.0, -1.6)  # circular pad keeps loop seam intact
    t0 = tp_db(x)
    if t0 > -1.8:
        for _ in range(4):
            x = limit(x, -1.9)
            if tp_db(x) <= -1.8: break
    sf.write(f, x, SR, subtype='FLOAT')
    write_ogg(f'out/{n}.ogg', x, 6)
    print(n, 'tp before %.2f' % t0, 'after %.2f' % tp_db(x), 'lufs %.1f' % lufs(x))
