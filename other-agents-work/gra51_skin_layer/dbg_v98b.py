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
A = V[T[:, 0]]; E1 = V[T[:, 1]] - A; E2 = V[T[:, 2]] - A
def ray(o, d, tmax=0.08):
    h = np.cross(d, E2); a = np.einsum('ij,ij->i', E1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0/np.where(ok, a, 1), 0)
    ss = o - A; u = f*np.einsum('ij,ij->i', ss, h)
    q = np.cross(ss, E1); v = f*(q @ d); t = f*np.einsum('ij,ij->i', E2, q)
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < tmax)
    k = np.where(m)[0]
    if not len(k): return None, None
    kk = k[np.argmin(t[k])]; return t[kk], kk
for spot_tri in (2234, 2226, 5016, 2264):
    cand = np.where(SP.ti == spot_tri)[0]
    j = cand[np.argmin(s[cand])]
    ex = CP[j]-P[j]; ex /= np.linalg.norm(ex)
    nrm = tn[SP.ti[j]]
    near = np.where((np.linalg.norm(P - P[j], axis=1) < 0.010) & (s < -0.005))[0]
    proj = (P[near]-P[j]) @ nrm * 1000
    print('\n== spot tri %d depth %.2f exit %s; cloth normal %s' % (spot_tri, -s[j]*1000, ex.round(2), nrm.round(2)))
    for grp, m in (('shell A (proj ~0)', near[proj > -2.0]), ('shell B (proj ~-4)', near[proj <= -2.0])):
        if not len(m): continue
        E = CP[m]-P[m]; E /= np.linalg.norm(E, axis=1, keepdims=True)
        angs = np.degrees(np.arccos(np.clip(E @ ex, -1, 1)))
        # which hand surface does each exit point to: hit point along exit, and hit along -exit
        hits = []
        for k in m:
            e = CP[k]-P[k]; e /= np.linalg.norm(e)
            t1, f1 = ray(P[k], e); hits.append(CP[k])
        hits = np.array(hits)
        print('  %s: n=%d depth %.2f..%.2f, angles to deepest exit min/median/max %.0f/%.0f/%.0f, mean exit %s, exit-hit points centroid %s, sample centroid %s' % (
            grp, len(m), -s[m].max()*1000, -s[m].min()*1000, angs.min(), np.median(angs), angs.max(), E.mean(0).round(2), hits.mean(0).round(4), P[m].mean(0).round(4)))
    # hand surface points: closest points of the two groups
