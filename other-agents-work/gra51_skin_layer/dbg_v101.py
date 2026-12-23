"""dbg_v101: larger combined dents (6, 8, 10 mm) on both sides of the hand at all deep spots, cloth = v16 final.
Cost curve for hand shape. Copies only, no assets changed."""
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
A = V[T[:, 0]]; E1 = V[T[:, 1]] - A; E2 = V[T[:, 2]] - A
def ray_hit(o, d, tmax=0.08):
    h = np.cross(d, E2); a = np.einsum('ij,ij->i', E1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0/np.where(ok, a, 1), 0)
    ss = o - A; u = f*np.einsum('ij,ij->i', ss, h)
    q = np.cross(ss, E1); v = f*(q @ d); t = f*np.einsum('ij,ij->i', E2, q)
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < tmax)
    k = np.where(m)[0]
    if not len(k): return None, None
    kk = k[np.argmin(t[k])]; return o + t[kk]*d, kk
spots = []
for j in np.argsort(s):
    if s[j] > -0.003: break
    if any(np.linalg.norm(CP[j] - CP[k]) < 0.015 for k in spots): continue
    spots.append(j)
centres = []
for j in spots:
    comp = L.face_comp[fi[j]]
    centres.append((CP[j], comp))
    ex = CP[j] - P[j]; ex /= np.linalg.norm(ex)
    hp, ht = ray_hit(P[j], -ex)
    if hp is not None: centres.append((hp, L.face_comp[ht]))
print('spots', len(spots), 'dent centres', len(centres), flush=True)
clear0 = s0 > -0.001
for R in (0.025,):
    for dent in (0.006, 0.008, 0.010):
        disp = np.zeros(len(V))
        for ctr, comp in centres:
            d = np.linalg.norm(V - ctr, axis=1)
            w = np.clip(1 - (d/R)**2, 0, 1)**2
            w[vl != comp] = 0
            disp = np.maximum(disp, w*dent)
        Vd = V - VN*disp[:, None]
        # check for skin inversion: hand triangle normal flips
        f0 = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
        f1 = np.cross(Vd[T[:, 1]]-Vd[T[:, 0]], Vd[T[:, 2]]-Vd[T[:, 0]])
        flips = int((np.einsum('ij,ij->i', f0, f1) < 0).sum())
        Ld = SkinLayer(Vd, T)
        sd = Ld.signed(P, method='rim')[0]
        k = np.argmin(sd)
        print('both dent %.0f mm R %.0f mm: hand verts moved %d, max skin move %.2f mm | dense deepest %.2f | deeper than 3 mm %d | inside %d | newly deeper than 3 mm that were clear originally %d | flipped hand tris %d | deepest at tri %d pos %s' % (
            dent*1000, R*1000, (disp > 1e-6).sum(), disp.max()*1000, -sd.min()*1000, (sd < -0.003).sum(), (sd < 0).sum(),
            ((sd < -0.003) & clear0).sum(), flips, SP.ti[k], P[k].round(3)), flush=True)
        np.savez(f'data/dbg_v101_both_d{int(dent*1000)}_R{int(R*1000)}.npz', V=Vd, T=T, V0=V, Jules_Hoodie_C0=C0, Jules_Hoodie_C=C, Jules_Hoodie_TC=TC)
