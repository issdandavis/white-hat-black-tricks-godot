"""GRA-51 anti-clip second skin layer: geometry helpers (numpy/scipy)."""
import numpy as np
try:
    from scipy.spatial import cKDTree
except ImportError:
    cKDTree = None

def weld(V, T, tol=1e-6):
    """Merge coincident vertices (UV seams) so normals/adjacency are continuous. Returns map old->new, VW, TW."""
    q = np.round(V / tol).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    VW = V[first]
    TW = inv[T]
    ok = (TW[:, 0] != TW[:, 1]) & (TW[:, 1] != TW[:, 2]) & (TW[:, 0] != TW[:, 2])
    return inv, VW, TW[ok]

def vertex_normals(V, T):
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    ln = np.linalg.norm(N, axis=1, keepdims=True)
    return N / np.maximum(ln, 1e-12)

def adjacency(n, T):
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = np.vstack([E, E[:, ::-1]])
    return E

def smooth_field(x, E, iters, lam=0.5):
    n = len(x)
    deg = np.bincount(E[:, 0], minlength=n).astype(float)
    deg[deg == 0] = 1
    for _ in range(iters):
        acc = np.zeros_like(x)
        np.add.at(acc, E[:, 0], x[E[:, 1]])
        avg = acc / deg.reshape((-1,) + (1,) * (x.ndim - 1))
        x = (1 - lam) * x + lam * avg
    return x

class Body:
    """Posed body surface with welded topology, outward vertex normals and a closest-point query."""
    def __init__(self, V, T):
        self.inv, self.V, self.T = weld(V.astype(np.float64), T)
        self.N = vertex_normals(self.V, self.T)
        self.tree = cKDTree(self.V)
    def query(self, P, k=6):
        """Signed distance of points P to the body (positive outside), plus outward direction and nearest vertex."""
        d, idx = self.tree.query(P, k=k)
        # nearest vertex whose... use closest among k candidates by true vertex distance; sign by vertex normal plane
        j = idx[:, 0]
        rel = P - self.V[j]
        s = np.einsum('ij,ij->i', rel, self.N[j])
        return s, self.N[j], j

def clip_stats(body, C, gap, mask=None):
    s, _, _ = body.query(C)
    if mask is not None:
        s = s[mask]
    pen = gap - s
    inside = pen > 1e-6
    return dict(n=int(len(s)), n_clip=int(inside.sum()), max_pen_mm=float(max(pen.max(), 0) * 1000) if len(s) else 0.0,
                mean_pen_mm=float(pen[inside].mean() * 1000) if inside.any() else 0.0,
                min_signed_mm=float(s.min() * 1000) if len(s) else 0.0)

def boundary_vertices(T):
    from collections import defaultdict
    cnt = defaultdict(int)
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            cnt[(min(a, b), max(a, b))] += 1
    bv = set()
    for (a, b), c in cnt.items():
        if c == 1:
            bv.add(a); bv.add(b)
    return np.array(sorted(bv), dtype=np.int64)

def classify(V, T, S, CP, rim_tol=0.0015):
    """Real contact candidates: returns mask of cloth points whose closest body point is NOT on an open rim
    (skin under clothes was deleted, so open rims give false 'inside' readings)."""
    bv = boundary_vertices(T)
    db, _ = cKDTree(V[bv]).query(CP)
    return db > rim_tol

def winding_number(Q, V, T, chunk=256):
    """Generalized winding number (robust inside/outside for open meshes). ~1 inside, ~0 outside."""
    A = V[T[:, 0]]; B = V[T[:, 1]]; C = V[T[:, 2]]
    out = np.empty(len(Q))
    for s0 in range(0, len(Q), chunk):
        q = Q[s0:s0 + chunk][:, None, :]
        a = A[None] - q; b = B[None] - q; c = C[None] - q
        la = np.linalg.norm(a, axis=2); lb = np.linalg.norm(b, axis=2); lc = np.linalg.norm(c, axis=2)
        num = np.einsum('ijk,ijk->ij', a, np.cross(b, c))
        den = la * lb * lc + np.einsum('ijk,ijk->ij', a, b) * lc + np.einsum('ijk,ijk->ij', b, c) * la + np.einsum('ijk,ijk->ij', c, a) * lb
        out[s0:s0 + chunk] = (2.0 * np.arctan2(num, den)).sum(1) / (4 * np.pi)
    return out

def components_of(n, T):
    parent = np.arange(n)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2])):
            ra, rb = find(a), find(b)
            if ra != rb: parent[ra] = rb
    roots = np.array([find(i) for i in range(n)])
    _, lab = np.unique(roots, return_inverse=True)
    return int(lab.max()) + 1, lab.reshape(-1)

def inside_components(Q, V, T, thr=0.5):
    """Per-component generalized winding number. Returns (inside mask, winning component id, |w|).
    Needed because the body is several open pieces (arms, hands, neck, head, mouth bag, eyes) and the
    mouth bag / eye shells have inward normals, which cancel in a whole-mesh winding number."""
    n, lab = components_of(len(V), T)
    best = np.zeros(len(Q)); who = np.full(len(Q), -1)
    for c in range(n):
        Tc = T[lab[T[:, 0]] == c]
        if len(Tc) < 20:
            continue
        w = np.abs(winding_number(Q, V, Tc))
        upd = w > best
        best[upd] = w[upd]; who[upd] = c
    return best > thr, who, best
