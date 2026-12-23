import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
L = SkinLayer(V, T)
tn = np.cross(C[TC[:, 1]] - C[TC[:, 0]], C[TC[:, 2]] - C[TC[:, 0]])
tn /= np.linalg.norm(tn, axis=1, keepdims=True) + 1e-15
SP = Samples(C, TC, 6); P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
for spot_tri in (2234, 2226, 5016, 2264):
    cand = np.where(SP.ti == spot_tri)[0]
    j = cand[np.argmin(s[cand])]
    ex = CP[j]-P[j]; ex /= np.linalg.norm(ex)
    nrm = tn[SP.ti[j]]
    near = np.where((np.linalg.norm(P - P[j], axis=1) < 0.010) & (s < -0.005))[0]
    proj = (P[near]-P[j]) @ nrm * 1000
    E = CP[near]-P[near]; E /= np.linalg.norm(E, axis=1, keepdims=True)
    ang = np.degrees(np.arccos(np.clip(E @ ex, -1, 1)))
    print('\n== spot tri %d depth %.2f' % (spot_tri, -s[j]*1000))
    for nm, m in (('aligned <60', ang < 60), ('mid 60-120', (ang >= 60) & (ang <= 120)), ('opposed >120', ang > 120)):
        if not m.any(): continue
        k = near[m]
        # outward normal of the body at the closest point
        print('  %s: n=%d  shellA %d shellB %d  body comps %s  closest-pt centroid %s  body pseudonormal at closest pts mean %s  depth %.2f..%.2f' % (
            nm, len(k), (proj[m] > -2).sum(), (proj[m] <= -2).sum(), np.unique(L.face_comp[fi[k]]).tolist(),
            CP[k].mean(0).round(4), N[k].mean(0).round(2), -s[k].max()*1000, -s[k].min()*1000))
    # exit direction clusters by sign of dot with exit
