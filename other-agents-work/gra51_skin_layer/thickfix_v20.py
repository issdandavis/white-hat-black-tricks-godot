"""thickfix_v20: restore the ~4 mm shell thickness of a simulated hoodie.
Each welded shell pair is reset to its rest separation along the pair axis, keeping the pair midpoint,
then welded copies are averaged back. usage: thickfix_v20.py sim.npz frame_index out.npz"""
import numpy as np, sys
sys.path.insert(0, '.')
from solve11 import pair_through_shell
from solve13 import weld_pos
Z = np.load(sys.argv[1]); k = int(sys.argv[2]); out = sys.argv[3]
C0 = Z['C0']; TC = Z['TC']; C = Z['frames'][k].copy()
inv, CW0 = weld_pos(C0); pair = pair_through_shell(CW0, inv[TC])
CW = np.zeros_like(CW0); CW[inv] = C
th0 = CW0 - CW0[pair]
valid = (pair != np.arange(len(pair)))
# iterate: set each paired point to midpoint +/- half rest offset (in current pair direction? use rest offset vector rotated?)
for it in range(30):
    mid = 0.5 * (CW + CW[pair])
    cur = CW - CW[pair]
    lc = np.linalg.norm(cur, axis=1); lr = np.linalg.norm(th0, axis=1)
    dirn = np.where(lc[:, None] > 1e-9, cur / np.maximum(lc[:, None], 1e-12), th0 / np.maximum(lr[:, None], 1e-12))
    tgt = mid + 0.5 * lr[:, None] * dirn
    new = CW.copy(); new[valid] = tgt[valid]
    CW = 0.5 * CW + 0.5 * new
Cn = CW[inv]
S = np.load('data/snapcopy_v16_final.npz')
np.savez(out, V0=S['V0'], V=S['V'], T=S['T'], Jules_Hoodie_C0=C0, Jules_Hoodie_C=Cn, Jules_Hoodie_TC=TC)
print('saved', out)
