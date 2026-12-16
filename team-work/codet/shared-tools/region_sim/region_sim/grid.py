"""Flat-list grids, neighbour tables, seeded value noise and small helpers (stdlib only)."""
import heapq
import math
import random

SQRT2 = math.sqrt(2.0)
# (dc, dr, length in cells); order fixed -> deterministic tie-breaks
DIRS8 = [(1, 0, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (0, -1, 1.0),
         (1, 1, SQRT2), (-1, 1, SQRT2), (-1, -1, SQRT2), (1, -1, SQRT2)]
DIRS4 = [(1, 0, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (0, -1, 1.0)]


def sub_rng(seed, name):
    """Independent deterministic stream per subsystem (str seeds hash with SHA-512 in CPython 3)."""
    return random.Random(f"region-sim:{seed}:{name}")


class Neigh:
    """Precomputed neighbour lists for a w x h grid."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.n8 = []
        self.n4 = []
        for r in range(h):
            for c in range(w):
                l8, l4 = [], []
                for dc, dr, d in DIRS8:
                    cc, rr = c + dc, r + dr
                    if 0 <= cc < w and 0 <= rr < h:
                        l8.append((rr * w + cc, d))
                        if d == 1.0:
                            l4.append(rr * w + cc)
                self.n8.append(tuple(l8))
                self.n4.append(tuple(l4))

    def on_edge(self, i):
        c, r = i % self.w, i // self.w
        return c == 0 or r == 0 or c == self.w - 1 or r == self.h - 1


def smooth(t):
    return t * t * (3.0 - 2.0 * t)


def smoothstep(e0, e1, x):
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return smooth(t)


class ValueNoise:
    """2D lattice value noise with fBm and ridged variants; seeded, platform independent."""

    def __init__(self, rng, size=256):
        self.size = size
        self.vals = [rng.random() for _ in range(size)]
        perm = list(range(size))
        rng.shuffle(perm)
        self.perm = perm + perm

    def _v(self, xi, yi):
        p = self.perm
        return self.vals[p[(p[xi % self.size] + yi) % self.size]]

    def noise(self, x, y):
        xi, yi = math.floor(x), math.floor(y)
        fx, fy = smooth(x - xi), smooth(y - yi)
        a, b = self._v(xi, yi), self._v(xi + 1, yi)
        c, d = self._v(xi, yi + 1), self._v(xi + 1, yi + 1)
        return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy

    def fbm(self, x, y, octaves=5, lac=2.0, gain=0.5):
        amp, freq, tot, norm = 1.0, 1.0, 0.0, 0.0
        for o in range(octaves):
            tot += amp * self.noise(x * freq + o * 17.3, y * freq + o * 9.1)
            norm += amp
            amp *= gain
            freq *= lac
        return tot / norm

    def ridged(self, x, y, octaves=5, lac=2.0, gain=0.5):
        amp, freq, tot, norm = 1.0, 1.0, 0.0, 0.0
        for o in range(octaves):
            n = 1.0 - abs(2.0 * self.noise(x * freq + o * 31.7, y * freq + o * 5.3) - 1.0)
            tot += amp * n * n
            norm += amp
            amp *= gain
            freq *= lac
        return tot / norm


def bfs_distance(w, h, sources, passable=None, neigh=None):
    """4-connected BFS distance (cells) from source indices; unreachable = large."""
    INF = 10 ** 9
    dist = [INF] * (w * h)
    q = list(sources)
    for s in q:
        dist[s] = 0
    nb = neigh.n4 if neigh else Neigh(w, h).n4
    head = 0
    while head < len(q):
        i = q[head]
        head += 1
        nd = dist[i] + 1
        for j in nb[i]:
            if dist[j] > nd and (passable is None or passable(j)):
                dist[j] = nd
                q.append(j)
    return dist


def dijkstra(adj_fn, sources, limit=None):
    """Generic Dijkstra. adj_fn(i) yields (j, cost). sources: {i: start_cost}. Returns (dist, parent) dicts."""
    dist, parent = {}, {}
    pq = []
    for s, c0 in sorted(sources.items()):
        dist[s] = c0
        parent[s] = -1
        pq.append((c0, s))
    heapq.heapify(pq)
    while pq:
        d, i = heapq.heappop(pq)
        if d > dist.get(i, float("inf")):
            continue
        if limit is not None and d > limit:
            break
        for j, c in adj_fn(i):
            nd = d + c
            if nd < dist.get(j, float("inf")):
                dist[j] = nd
                parent[j] = i
                heapq.heappush(pq, (nd, j))
    return dist, parent


def clamp(x, a, b):
    return a if x < a else b if x > b else x
