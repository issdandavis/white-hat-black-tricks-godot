"""GRA-51 fast geometry: vectorized closest point on triangles, signed distance, tri-tri overlap.
Pure numpy + scipy.spatial.cKDTree (no Blender needed)."""
import numpy as np
from scipy.spatial import cKDTree

def closest_on_tris(P, A, B, C):
    """Closest point on triangle ABC for each point P (all (n,3)). Returns Q, region code."""
    AB = B - A; AC = C - A; AP = P - A
    d1 = np.einsum('ij,ij->i', AB, AP); d2 = np.einsum('ij,ij->i', AC, AP)
    BP = P - B
    d3 = np.einsum('ij,ij->i', AB, BP); d4 = np.einsum('ij,ij->i', AC, BP)
    CP = P - C
    d5 = np.einsum('ij,ij->i', AB, CP); d6 = np.einsum('ij,ij->i', AC, CP)
    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4
    # default: face interior
    den = va + vb + vc
    den = np.where(np.abs(den) < 1e-30, 1e-30, den)
    v = vb / den; w = vc / den
    Q = A + v[:, None] * AB + w[:, None] * AC
    reg = np.zeros(len(P), np.int8)
    def put(mask, pts, code):
        nonlocal Q, reg
        Q = np.where(mask[:, None], pts, Q); reg = np.where(mask, code, reg)
    # edge BC
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-30, 1e-30, (d4 - d3) + (d5 - d6))
    put(m, B + t[:, None] * (C - B), 5)
    # edge AC
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6)
    put(m, A + t[:, None] * AC, 6)
    # edge AB
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3)
    put(m, A + t[:, None] * AB, 4)
    # vertices
    put((d6 >= 0) & (d5 <= d6), C, 3)
    put((d3 >= 0) & (d4 <= d3), B, 2)
    put((d1 <= 0) & (d2 <= 0), A, 1)
    return Q, reg

class TriMesh:
    def __init__(self, V, T, k=16):
        self.V = np.asarray(V, np.float64); self.T = np.asarray(T, np.int64)
        self.A = self.V[self.T[:, 0]]; self.B = self.V[self.T[:, 1]]; self.C = self.V[self.T[:, 2]]
        fn = np.cross(self.B - self.A, self.C - self.A)
        self.FN = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-20)
        self.cent = (self.A + self.B + self.C) / 3
        self.rad = np.maximum.reduce([np.linalg.norm(self.A - self.cent, axis=1), np.linalg.norm(self.B - self.cent, axis=1), np.linalg.norm(self.C - self.cent, axis=1)])
        self.tree = cKDTree(self.cent)
        self.vtree = cKDTree(self.V)
        self.diam = 2 * self.rad.max()
        order = np.argsort(-self.rad)
        nbig = 0  # checking big triangles separately was slower
        self.big = order[:nbig]
        self.small = order[nbig:]
        self.rad_small_max = self.rad[self.small].max() if len(self.small) else 0.0
        self.small_tree = cKDTree(self.cent[self.small]) if len(self.small) else None
        self.k = k
        self.lo = np.minimum.reduce([self.A, self.B, self.C]); self.hi = np.maximum.reduce([self.A, self.B, self.C])

    def closest(self, P, k=None, far=None):
        """Returns dist, closest point Q, triangle index, region.
        far: if set (metres), points whose nearest VERTEX is farther than far + max triangle diameter
        are not searched exactly; they get the nearest-vertex distance (>= true distance) and region -1."""
        P = np.asarray(P, np.float64); n = len(P)
        if far is not None:
            dv, vi = self.vtree.query(P)
            near = dv <= far + self.diam
            out = (dv.copy(), self.V[vi].copy(), np.full(n, -1, np.int64), np.full(n, -1, np.int8))
            if near.any():
                r = self.closest(P[near], k=k)
                for a, b in zip(out, r): a[near] = b
            return out
        k = min(k or self.k, len(self.T))
        dc, cand = self.tree.query(P, k=k)
        best = np.full(n, np.inf); bQ = np.zeros((n, 3)); bT = np.zeros(n, np.int64); bR = np.zeros(n, np.int8)
        for j in range(k):
            t = cand[:, j]
            Q, reg = closest_on_tris(P, self.A[t], self.B[t], self.C[t])
            d = np.linalg.norm(P - Q, axis=1)
            m = d < best
            best[m] = d[m]; bQ[m] = Q[m]; bT[m] = t[m]; bR[m] = reg[m]
        # large triangles: check the biggest ones against every point (vectorised), so the
        # radius bound used for the remaining triangles is small and few points need a fallback
        if len(self.big):
            nb = len(self.big)
            CH = max(1, int(4e6 / nb))
            for s0 in range(0, n, CH):
                Pp = P[s0:s0 + CH]; m = len(Pp)
                Pr = np.repeat(Pp, nb, axis=0)
                tb = np.tile(self.big, m)
                Q, reg = closest_on_tris(Pr, self.A[tb], self.B[tb], self.C[tb])
                dd = np.linalg.norm(Pr - Q, axis=1).reshape(m, nb)
                j = dd.argmin(1); dm = dd[np.arange(m), j]
                sel = dm < best[s0:s0 + m]
                rows = np.arange(s0, s0 + m)[sel]
                best[rows] = dm[sel]
                bQ[rows] = Q.reshape(m, nb, 3)[np.arange(m), j][sel]
                bT[rows] = self.big[j[sel]]
                bR[rows] = reg.reshape(m, nb)[np.arange(m), j][sel]
        # safety: a remaining (smaller) triangle can only be closer if its centroid is within
        # best + its radius; if the k-th centroid is farther than that, candidates were enough
        kth = dc[:, -1]
        bad = np.where((kth - self.rad_small_max) < best - 1e-12)[0]
        if len(bad):
            allc = self.cent[self.small]
            for i in bad:
                lim = best[i] + self.rad_small_max
                loc = np.array(self.small_tree.query_ball_point(P[i], lim), np.int64)
                if not len(loc): continue
                ids = self.small[loc]
                Q, reg = closest_on_tris(np.repeat(P[i][None], len(ids), 0), self.A[ids], self.B[ids], self.C[ids])
                dd = np.linalg.norm(P[i] - Q, axis=1); j = dd.argmin()
                if dd[j] < best[i]:
                    best[i] = dd[j]; bQ[i] = Q[j]; bT[i] = ids[j]; bR[i] = reg[j]
        return best, bQ, bT, bR

def _seg_tri(p0, p1, A, B, C):
    """Moller-Trumbore segment/triangle test (vectorized)."""
    d = p1 - p0; e1 = B - A; e2 = C - A
    h = np.cross(d, e2); a = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0 / np.where(ok, a, 1), 0)
    s = p0 - A
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * np.einsum('ij,ij->i', d, q)
    t = f * np.einsum('ij,ij->i', e2, q)
    eps = 1e-9
    return ok & (u >= -eps) & (v >= -eps) & (u + v <= 1 + eps) & (t >= -eps) & (t <= 1 + eps)

def tri_tri(P, Q):
    """P, Q arrays (n,3,3). True where triangles intersect (including coplanar overlap approx via edges)."""
    hit = np.zeros(len(P), bool)
    for i in range(3):
        hit |= _seg_tri(P[:, i], P[:, (i + 1) % 3], Q[:, 0], Q[:, 1], Q[:, 2])
        hit |= _seg_tri(Q[:, i], Q[:, (i + 1) % 3], P[:, 0], P[:, 1], P[:, 2])
    return hit

def overlap_pairs(MA, MB, max_pairs=400000):
    """Intersecting triangle pairs between TriMesh MA and MB. Returns list of (a, b)."""
    cb = MB.tree
    rad_max_b = MB.rad.max()
    pairs_a = []; pairs_b = []
    # candidate search radius per A triangle
    r = MA.rad + rad_max_b
    CH = 2000
    for s0 in range(0, len(MA.T), CH):
        idx = np.arange(s0, min(s0 + CH, len(MA.T)))
        lst = cb.query_ball_point(MA.cent[idx], r[idx])
        la = [np.full(len(l), i, np.int64) for i, l in zip(idx, lst) if len(l)]
        if not la: continue
        ia = np.concatenate(la); ib = np.concatenate([np.asarray(l, np.int64) for l in lst if len(l)])
        # AABB reject
        m = np.all(MA.lo[ia] <= MB.hi[ib], 1) & np.all(MB.lo[ib] <= MA.hi[ia], 1)
        ia = ia[m]; ib = ib[m]
        if not len(ia): continue
        h = tri_tri(np.stack([MA.A[ia], MA.B[ia], MA.C[ia]], 1), np.stack([MB.A[ib], MB.B[ib], MB.C[ib]], 1))
        pairs_a.append(ia[h]); pairs_b.append(ib[h])
    if not pairs_a: return np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.concatenate(pairs_a), np.concatenate(pairs_b)
