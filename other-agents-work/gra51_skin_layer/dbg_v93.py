"""dbg_v93: are the deepest v16 cloth spots trapped between two body surfaces?
Cast rays from each deepest sample along +exit and -exit (and a fan of directions) onto the body mesh,
record hit distance and body component. Also: for the exit direction, is the hit the near surface of the
hand (expected ~depth) and is there a surface behind; and check the gap between hand and torso/hip."""
import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

snap = sys.argv[1]
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load(snap); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
L = SkinLayer(V, T)
n = len(V)
rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
nc, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tlab = lab[T[:, 0]]

A = V[T[:, 0]]; E1 = V[T[:, 1]] - A; E2 = V[T[:, 2]] - A
def ray(o, d, tmax=0.08):
    """Moller-Trumbore, all hits along +d, returns sorted list of (t, tri)"""
    h = np.cross(d, E2); a = np.einsum('ij,ij->i', E1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0/np.where(ok, a, 1), 0)
    s = o - A; u = f*np.einsum('ij,ij->i', s, h)
    q = np.cross(s, E1); v = f*(q @ d); t = f*np.einsum('ij,ij->i', E2, q)
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < tmax)
    return sorted([(t[k], k) for k in np.where(m)[0]])

SP = Samples(C, TC, 6)
P = SP.points(C)
s, CP, fi, N, dd = L.signed(P, method='rim')
deep = np.where(s < -0.005)[0]
seen = []
spots = []
for j in deep[np.argsort(s[deep])]:
    if any(np.linalg.norm(P[j] - q) < 0.012 for q in seen): continue
    seen.append(P[j]); spots.append(j)
    if len(spots) >= 5: break

def fib(nn=200):
    i = np.arange(nn) + 0.5; phi = np.arccos(1 - 2*i/nn); th = np.pi*(1+5**0.5)*i
    return np.c_[np.cos(th)*np.sin(phi), np.sin(th)*np.sin(phi), np.cos(phi)]
dirs = fib(300)

for j in spots:
    p = P[j]; ex = CP[j] - p; ex /= np.linalg.norm(ex)
    print('\n== tri %d pos %s depth %.2f mm exit %s closest-body comp %d' % (SP.ti[j], p.round(3), -s[j]*1000, ex.round(2), tlab[fi[j]]))
    for name, d in (('+exit', ex), ('-exit', -ex)):
        hits = ray(p, d)
        print('  ray %s hits:' % name, [(round(t*1000, 1), 'tri%d comp%d' % (k, tlab[k])) for t, k in hits[:4]])
    # for every direction, distance to first exit from the body (the ray leaves the solid at first hit if inside)
    first = []
    for d in dirs:
        h = ray(p, d, 0.06)
        first.append(h[0][0]*1000 if h else np.nan)
    first = np.array(first)
    k = np.nanargmin(first)
    print('  shortest way to a body surface over 300 dirs: %.2f mm dir %s' % (first[k], dirs[k].round(2)))
    print('  first-hit distance pct [min 10 50 90 max]:', np.round(np.nanpercentile(first, [0, 10, 50, 90, 100]), 1))
    # components within 30 mm of the sample
    vt = cKDTree(V); idx = np.array(vt.query_ball_point(p, 0.03))
    comps = {}
    for kk in idx:
        comps.setdefault(int(lab[kk]), []).append(np.linalg.norm(V[kk] - p))
    print('  body comps with verts within 30 mm (comp, nverts, min dist mm):', [(kk, len(v), round(min(v)*1000, 1)) for kk, v in comps.items()])
