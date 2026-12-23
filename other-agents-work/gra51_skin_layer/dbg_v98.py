"""dbg_v98: are the opposing-exit samples near the deepest spot on the inner vs outer cloth shell,
or on two sides of the hand? Classify each sample's triangle by shell side (paired through shell),
and compare exit directions and positions."""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
L = SkinLayer(V, T)
inv, CW0 = weld_pos(C0); TW = inv[TC]
pair = pair_through_shell(CW0, TW)
# shell side per welded vertex: propagate labels across adjacency but not across pairs
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
nW = len(CW0)
# adjacency of welded mesh
Ea = np.concatenate([TW[:, [0, 1]], TW[:, [1, 2]], TW[:, [2, 0]]])
# split shell: remove edges? Instead: two-colour triangles by normal orientation consistency across shared edges is hard on closed shell.
# Approach: for each triangle, decide side by comparing its normal with the direction to the nearest paired vertex of its vertices.
CWn = np.zeros_like(CW0); CWn[inv] = C
tn = np.cross(C[TC[:, 1]] - C[TC[:, 0]], C[TC[:, 2]] - C[TC[:, 0]])
tn /= np.linalg.norm(tn, axis=1, keepdims=True) + 1e-15
cen = C[TC].mean(1)
# paired point: average of pair of the triangle's welded verts
pw = pair[inv[TC]]
pp = CWn[pw].mean(1)
side = np.sign(np.einsum('ij,ij->i', tn, cen - pp))  # normal pointing away from the paired (other-side) surface => consistent orientation label
print('side label counts', np.unique(side, return_counts=True))
SP = Samples(C, TC, 6)
P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
j = np.argmin(s)
ex = CP[j]-P[j]; ex /= np.linalg.norm(ex)
near = np.where((np.linalg.norm(P - P[j], axis=1) < 0.010) & (s < -0.006))[0]
near = near[np.argsort(s[near])]
print('deepest tri', SP.ti[j], 'side', side[SP.ti[j]])
for k in near:
    e = CP[k]-P[k]; e /= np.linalg.norm(e)
    ang = np.degrees(np.arccos(np.clip(e@ex, -1, 1)))
    # distance between sample and the other shell: distance from P[k] to paired surface approx
    print('tri %5d side %+d s %6.2f pos %s dist %.1f exit %s angle %3.0f  tri-normal %s  normal.exit %.2f' % (
        SP.ti[k], side[SP.ti[k]], s[k]*1000, P[k].round(4), np.linalg.norm(P[k]-P[j])*1000, e.round(2), ang, tn[SP.ti[k]].round(2), tn[SP.ti[k]] @ e))
# group stats
for sd in (-1, 1):
    m = near[side[SP.ti[near]] == sd]
    if len(m):
        E = CP[m]-P[m]; E /= np.linalg.norm(E, axis=1, keepdims=True)
        print('side %+d: %d samples, mean exit %s, depth range %.2f..%.2f' % (sd, len(m), E.mean(0).round(2), -s[m].max()*1000, -s[m].min()*1000))
# Are the two groups separated along the cloth normal? project positions onto deepest triangle normal
nrm = tn[SP.ti[j]]
for sd in (-1, 1):
    m = near[side[SP.ti[near]] == sd]
    if len(m):
        proj = (P[m]-P[j]) @ nrm * 1000
        print('side %+d projection on deepest-tri normal (mm):' % sd, np.round(np.sort(proj), 1))
