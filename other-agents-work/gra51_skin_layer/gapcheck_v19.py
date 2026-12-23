"""gapcheck_v19: room on each side of the pierced part. From deep samples cast rays along both exit
directions; list body hits (exit surface, far side of same part, next part beyond)."""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
C = D['Jules_Hoodie|idle'][54].astype(float); TC = D['Jules_Hoodie|tris']
L = SkinLayer(V, T)
n = len(V)
rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
nc, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tlab = lab[T[:, 0]]
A = V[T[:, 0]]; E1 = V[T[:, 1]] - A; E2 = V[T[:, 2]] - A
def ray(o, d, tmax=0.08):
    h = np.cross(d, E2); a = np.einsum('ij,ij->i', E1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0/np.where(ok, a, 1), 0)
    s = o - A; u = f*np.einsum('ij,ij->i', s, h)
    q = np.cross(s, E1); v = f*(q @ d); t = f*np.einsum('ij,ij->i', E2, q)
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < tmax)
    return sorted([(t[k], k) for k in np.where(m)[0]])
SP = Samples(C, TC, 6); P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
d = s < -0.003
idx = np.where(d)[0]
Q = P[d]
cl = fcluster(linkage(Q, method='single'), 0.025, criterion='distance')
for c in range(1, cl.max()+1):
    m = np.where(cl == c)[0]
    j = m[np.argmin(s[idx[m]])]
    o = Q[j]; e = CP[idx[j]] - o; e /= np.linalg.norm(e)
    print('cluster %d deepest %.2f mm at %s exit %s body comp %d' % (c, -s[idx[j]]*1000, np.round(o, 3), np.round(e, 2), tlab[fi[idx[j]]]))
    for name, dr in (('+exit', e), ('-exit', -e)):
        hits = ray(o, dr)
        print('   ', name, [(round(t*1000, 1), int(tlab[k])) for t, k in hits[:5]])
    # fan: for directions perpendicular to finger axis? just report nearest other body surface in horizontal plane
    best = []
    for az in np.linspace(0, 2*np.pi, 24, endpoint=False):
        for elv in (-0.5, 0, 0.5):
            dr = np.array([np.cos(az), np.sin(az), elv]); dr /= np.linalg.norm(dr)
            hits = ray(o, dr)
            # find hits after leaving: first exit then re-entry of another part
            best.append((dr, [(round(t*1000, 1), int(tlab[k])) for t, k in hits[:4]]))
    # print directions where the second hit (next surface) is far or absent
    for dr, hh in best:
        print('      dir', np.round(dr, 2), hh)
