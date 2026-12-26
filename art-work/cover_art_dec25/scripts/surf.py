import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

class Surf:
    def __init__(self, V, T):
        self.V = np.asarray(V, dtype=np.float64)
        self.T = [tuple(int(i) for i in t) for t in T]
        self.bvh = BVHTree.FromPolygons([Vector(v) for v in self.V], self.T, all_triangles=True)
        N = np.zeros_like(self.V)
        A = np.zeros(len(self.T))
        for k, (a, b, c) in enumerate(self.T):
            n = np.cross(self.V[b] - self.V[a], self.V[c] - self.V[a])
            A[k] = 0.5 * np.linalg.norm(n)
            N[a] += n; N[b] += n; N[c] += n
        ln = np.linalg.norm(N, axis=1, keepdims=True); ln[ln == 0] = 1
        self.N = N / ln
        self.A = A
        self.cdf = np.cumsum(A) / max(A.sum(), 1e-12)

    def sample(self, rng, mask=None, tries=400):
        for _ in range(tries):
            ti = int(np.searchsorted(self.cdf, rng.random()))
            ti = min(ti, len(self.T) - 1)
            a, b, c = self.T[ti]
            u, v = rng.random(), rng.random()
            if u + v > 1: u, v = 1 - u, 1 - v
            p = self.V[a] + u * (self.V[b] - self.V[a]) + v * (self.V[c] - self.V[a])
            n = self.N[a] + u * (self.N[b] - self.N[a]) + v * (self.N[c] - self.N[a])
            n /= (np.linalg.norm(n) + 1e-12)
            if mask is None or mask(p, n):
                return p, n
        return None

    def closest(self, p):
        loc, nor, idx, dist = self.bvh.find_nearest(Vector(np.asarray(p, dtype=np.float64)))
        if loc is None:
            return np.array(p), np.array([0, 0, 1.0]), 0.0
        return np.array(loc), np.array(nor), dist

def tangent(d, n):
    t = d - n * np.dot(d, n)
    l = np.linalg.norm(t)
    return t / l if l > 1e-9 else t

def trace_on_surface(surf, root, dir_fn, length, npts, offset_fn, center=None, lift_fn=None, stop_fn=None):
    """Walk along a surface. dir_fn(p, i) returns desired direction (world).
    offset_fn(s) returns offset along normal at fraction s."""
    pts = []
    p = root.copy()
    step = length / (npts - 1)
    prev_d = None
    for i in range(npts):
        loc, nor, dist = surf.closest(p)
        s = i / (npts - 1)
        off = offset_fn(s)
        if lift_fn is not None:
            off = off + lift_fn(s)
        pts.append(loc + nor * off)
        if stop_fn is not None and i > 1 and stop_fn(loc):
            break
        d = np.asarray(dir_fn(loc, s), dtype=np.float64)
        t = tangent(d, nor)
        if np.linalg.norm(t) < 1e-9:
            t = prev_d if prev_d is not None else np.array([0, 0, -1.0])
        if prev_d is not None:
            t = 0.6 * t + 0.4 * prev_d
            t = tangent(t, nor)
            t /= (np.linalg.norm(t) + 1e-12)
        prev_d = t
        p = loc + t * step
    return np.array(pts)
