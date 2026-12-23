"""dbg_v97: inward hand-skin dents at ALL deep contact spots at once (cloth = v16 final, fixed),
then optionally add the best cloth-only small move. Measures dense depth. Nothing is written to assets."""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
L = SkinLayer(V, T)
SP = Samples(C, TC, 6)
P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
s0 = L.signed(SP.points(C0), method='rim')[0]
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
VN = np.zeros_like(V)
for k in range(3): np.add.at(VN, T[:, k], fn)
VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-15
vl = L.lab[L.inv]

# contact spots: cluster samples deeper than 3 mm
spots = []
for j in np.argsort(s):
    if s[j] > -0.003: break
    if any(np.linalg.norm(CP[j] - CP[k]) < 0.015 for k in spots): continue
    spots.append(j)
print('deep contact spots (samples deeper than 3 mm, clustered by closest body point 15 mm):', len(spots))
for j in spots:
    print('   tri %d depth %.2f pos %s comp %d' % (SP.ti[j], -s[j]*1000, P[j].round(3), L.face_comp[fi[j]]))

def dent_body(dent, R, spot_ids):
    disp = np.zeros(len(V))
    for j in spot_ids:
        d = np.linalg.norm(V - CP[j], axis=1)
        w = np.clip(1 - (d/R)**2, 0, 1)**2
        w[vl != L.face_comp[fi[j]]] = 0
        disp = np.maximum(disp, w*dent)
    return V - VN*disp[:, None], disp

for R in (0.015, 0.025):
    for dent in (0.002, 0.003, 0.004, 0.006):
        Vd, disp = dent_body(dent, R, spots)
        Ld = SkinLayer(Vd, T)
        sd = Ld.signed(P, method='rim')[0]
        print('all-spot dent %.0f mm R %.0f mm: hand verts moved %d, max skin move %.2f mm | dense deepest %.2f (v16 %.2f) | samples deeper than 3 mm %d | deeper than 0: %d | newly deeper than 3 mm that were clear originally %d' % (
            dent*1000, R*1000, (disp > 1e-6).sum(), disp.max()*1000, -sd.min()*1000, -s.min()*1000, (sd < -0.003).sum(), (sd < 0).sum(), ((sd < -0.003) & (s0 > -0.001)).sum()), flush=True)
        if dent == 0.004 and R == 0.025:
            np.savez('data/dbg_v97_dent4_body.npz', V=Vd, T=T, V0=V, Jules_Hoodie_C0=C0, Jules_Hoodie_C=C, Jules_Hoodie_TC=TC)
