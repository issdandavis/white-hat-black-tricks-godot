"""dbg_v96: (a) local cross-section thickness of the hand at the deepest spots, to see if samples sit
near the middle of the finger/hand between opposite surfaces; (b) test: move the hand skin inward
(smooth dent, a few mm) near each deepest spot, cloth fixed, and measure dense depth."""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
n = len(V)
rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
nc, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
L = SkinLayer(V, T)
SP = Samples(C, TC, 6)
P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
A = V[T[:, 0]]; E1 = V[T[:, 1]] - A; E2 = V[T[:, 2]] - A
def ray(o, d, tmax=0.08):
    h = np.cross(d, E2); a = np.einsum('ij,ij->i', E1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0/np.where(ok, a, 1), 0)
    ss = o - A; u = f*np.einsum('ij,ij->i', ss, h)
    q = np.cross(ss, E1); v = f*(q @ d); t = f*np.einsum('ij,ij->i', E2, q)
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < tmax)
    ts = np.sort(t[m]); return ts

spots = []
for j in np.argsort(s):
    if s[j] > -0.005: break
    if any(np.linalg.norm(P[j]-P[k]) < 0.012 for k in spots): continue
    spots.append(j)
    if len(spots) == 4: break

# vertex normals
fn = np.cross(E1, E2)
VN = np.zeros_like(V)
for k in range(3): np.add.at(VN, T[:, k], fn)
VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-15

for j in spots:
    p = P[j]; ex = CP[j]-p; ex /= np.linalg.norm(ex)
    fa = ray(p, ex); fb = ray(p, -ex)
    print('\n== tri %d pos %s depth %.2f: surface along exit %.1f mm, opposite %.1f mm, chord %.1f mm; sample is %.0f%% of the way from the exit surface to the opposite surface' % (
        SP.ti[j], p.round(3), -s[j]*1000, fa[0]*1000, fb[0]*1000, (fa[0]+fb[0])*1000, 100*fa[0]/(fa[0]+fb[0])))
    comp = L.face_comp[fi[j]]
    for dent in (0.001, 0.002, 0.003, 0.004):
        for R in (0.012, 0.02):
            # move hand vertices near the closest surface point inward (against outward normal), smooth falloff
            d = np.linalg.norm(V - CP[j], axis=1)
            w = np.clip(1 - (d/R)**2, 0, 1)**2
            w[L.lab[L.inv] != comp] = 0
            Vd = V - VN * (w*dent)[:, None]
            Ld = SkinLayer(Vd, T)
            # recompute only samples near the spot plus global deepest check on all samples within 60 mm of hands is costly; do all samples
            sd = Ld.signed(P, method='rim')[0]
            moved = (w > 0).sum()
            print('   dent %.0f mm R %.0f mm (%d hand verts moved, max skin move %.2f mm): deepest all samples %.2f mm; this spot %.2f mm; newly deeper than 3 mm that were clear: %d' % (
                dent*1000, R*1000, moved, (w*dent).max()*1000, -sd.min()*1000, -sd[j]*1000, ((sd < -0.003) & (s > -0.001)).sum()))
