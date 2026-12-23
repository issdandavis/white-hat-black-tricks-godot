"""measure_frames: dense metrics for simulation frames. usage: measure_frames.py sim.npz"""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos
Z = np.load(sys.argv[1]); C0 = Z['C0']; TC = Z['TC']; V = Z['V']; T = Z['T']
L = SkinLayer(V, T)
inv, CW0 = weld_pos(C0); pair = pair_through_shell(CW0, inv[TC])
th0 = np.linalg.norm(CW0 - CW0[pair], axis=1)
pm = (pair != np.arange(len(pair))) & (th0 > 0.0025) & (th0 < 0.0055)
E = np.concatenate([TC[:, [0, 1]], TC[:, [1, 2]], TC[:, [2, 0]]])
el0 = np.linalg.norm(C0[E[:, 0]] - C0[E[:, 1]], axis=1)
fn0 = np.cross(C0[TC[:, 1]] - C0[TC[:, 0]], C0[TC[:, 2]] - C0[TC[:, 0]])
SP = Samples(C0, TC, 6)
s0 = L.signed(SP.points(C0), method='rim')[0]; clear0 = s0 > -0.001
pins = Z['pins'] if 'pins' in Z.files else np.array([], int)
Fr = Z['frames']
for k in list(range(len(Fr))) if len(sys.argv) < 3 else [int(x) for x in sys.argv[2].split(',')]:
    C = Fr[k]
    s = L.signed(SP.points(C), method='rim')[0]
    CWn = np.zeros_like(CW0); CWn[inv] = C
    th = np.linalg.norm(CWn - CWn[pair], axis=1)
    el = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1); r = el / np.maximum(el0, 1e-9)
    fn = np.cross(C[TC[:, 1]] - C[TC[:, 0]], C[TC[:, 2]] - C[TC[:, 0]])
    mv = np.linalg.norm(C - C0, axis=1) * 1000
    print('frame %2d depth %6.2f inside %5d deep3 %5d newly_deep %4d | thick change pct[1 50 99] %s | stretch pct[0.1 1 99 99.9] %s | flipped %d | move pct[50 90 99 max] %s | pinned max move %.2f' % (
        k+1, max(0, -s.min()*1000), (s < 0).sum(), (s < -0.003).sum(), (clear0 & (s < -0.003)).sum(),
        np.round(np.percentile(np.abs(th[pm]-th0[pm])*1000, [1, 50, 99]), 2), np.round(np.percentile(r, [0.1, 1, 99, 99.9]), 3),
        int((np.einsum('ij,ij->i', fn, fn0) < 0).sum()), np.round(np.percentile(mv, [50, 90, 99, 100]), 2), mv[pins].max() if len(pins) else 0), flush=True)
