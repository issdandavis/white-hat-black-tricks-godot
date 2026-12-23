"""Road network on the cell grid: A*/Dijkstra routing over terrain, edges with a hierarchy
(1 street, 2 arterial, 3 highway), access nodes, travel-time fields and polyline export."""
import heapq
import math

from .grid import dijkstra

STREET, ARTERIAL, HIGHWAY = 1, 2, 3
KIND_NAME = {STREET: "street", ARTERIAL: "arterial", HIGHWAY: "highway"}
SPEED = {STREET: 1.0, ARTERIAL: 1.6, HIGHWAY: 3.0}          # relative; 1.0 = ~30 km/h town street
CAPACITY = {STREET: 25.0, ARTERIAL: 70.0, HIGHWAY: 260.0}   # resident-agent trips per day per cell
WIDTH_M = {STREET: 7.0, ARTERIAL: 11.0, HIGHWAY: 15.0}
LANES = {STREET: 2, ARTERIAL: 4, HIGHWAY: 4}


class RoadNet:
    def __init__(self, R):
        self.R = R
        n = R.W * R.H
        self.kind = [0] * n
        self.edges = {}          # (a, b) a<b -> kind
        self.adj = {}            # i -> {j: kind}
        self.version = 0
        self.names = {}
        self.via_highway = [False] * n   # cell was laid as highway (keeps roadside zoning eligible)

    # ---------------------------------------------------------------- building
    def add_edge(self, a, b, kind):
        if a == b:
            return
        k = (a, b) if a < b else (b, a)
        old = self.edges.get(k, 0)
        if kind > old:
            self.edges[k] = kind
            self.adj.setdefault(a, {})[b] = kind
            self.adj.setdefault(b, {})[a] = kind
            for c in (a, b):
                if kind > self.kind[c]:
                    self.kind[c] = kind
                if kind == HIGHWAY:
                    self.via_highway[c] = True
            self.version += 1

    def add_path(self, cells, kind):
        for a, b in zip(cells, cells[1:]):
            self.add_edge(a, b, kind)

    def set_kind(self, cells, kind):
        """Re-class edges touching only these cells (e.g. highway through a town becomes its main street)."""
        cs = set(cells)
        for (a, b), k in list(self.edges.items()):
            if a in cs and b in cs and k != kind:
                self.edges[(a, b)] = kind
                self.adj[a][b] = kind
                self.adj[b][a] = kind
        for c in cs:
            self.kind[c] = max(self.adj.get(c, {}).values(), default=0)
        self.version += 1

    def upgrade(self, cell, kind):
        changed = False
        for j, k in list(self.adj.get(cell, {}).items()):
            if k < kind and self.kind[j] >= kind - 1:
                kk = (cell, j) if cell < j else (j, cell)
                self.edges[kk] = kind
                self.adj[cell][j] = kind
                self.adj[j][cell] = kind
                changed = True
        if changed:
            for c in [cell] + list(self.adj.get(cell, {})):
                self.kind[c] = max(self.adj.get(c, {}).values(), default=0)
            self.version += 1
        return changed

    # ---------------------------------------------------------------- routing
    def step_cost(self, i, j, d, kind):
        R = self.R
        if R.ocean[j]:
            return None
        run = d * R.cell
        grade = abs(R.h[j] - R.h[i]) / run
        max_grade = {HIGHWAY: 0.07, ARTERIAL: 0.10, STREET: 0.14}[kind]
        c = run * (1.0 + (grade / max_grade) ** 2 * 3.0)
        if grade > max_grade * 2.2:
            c *= 6.0
        w = R.water[j]
        if w == 2:
            c += 2500.0
        elif w == 3:
            c += 350.0
        elif w == 4:
            c += 90.0
        if self.kind[j] > 0:
            c *= 0.4
        elif R.zone[j] is not None:
            c += 400.0
        return c

    def route(self, start, targets, kind, max_cost=None):
        """Cheapest path from start to any target cell (A* with euclid heuristic to the nearest target)."""
        R = self.R
        tset = set(targets)
        if start in tset:
            return [start]
        W = R.W
        tl = [(t % W, t // W) for t in tset]
        few = len(tl) <= 4
        hmul = 0.4 * R.cell

        def heur(i):
            if not few:
                return 0.0
            c, r = i % W, i // W
            return min(math.hypot(c - tc, r - tr) for tc, tr in tl) * hmul
        g = {start: 0.0}
        parent = {start: -1}
        pq = [(heur(start), 0.0, start)]
        while pq:
            f, gi, i = heapq.heappop(pq)
            if gi > g.get(i, float("inf")):
                continue
            if i in tset:
                path = []
                while i != -1:
                    path.append(i)
                    i = parent[i]
                return self.smooth(path[::-1], kind)
            if max_cost is not None and gi > max_cost:
                return None
            for j, d in R.neigh.n8[i]:
                c = self.step_cost(i, j, d, kind)
                if c is None:
                    continue
                ng = gi + c
                if ng < g.get(j, float("inf")):
                    g[j] = ng
                    parent[j] = i
                    heapq.heappush(pq, (ng + heur(j), ng, j))
        return None

    def smooth(self, path, kind, slack=1.25):
        """Drop zig-zag cells: if a cell's neighbours on the path touch each other, cut the corner when the
        shortcut costs at most `slack` x the detour (keeps switchbacks that really save grade)."""
        W = self.R.W
        changed = True
        while changed and len(path) > 2:
            changed = False
            out = [path[0]]
            k = 1
            while k < len(path) - 1:
                a, b, c = out[-1], path[k], path[k + 1]
                if abs(a % W - c % W) <= 1 and abs(a // W - c // W) <= 1 and a != c:
                    d = math.sqrt(2.0) if (a % W != c % W and a // W != c // W) else 1.0
                    cut = self.step_cost(a, c, d, kind)
                    det = self.path_cost([a, b, c], kind)
                    if cut is not None and cut <= det * slack:
                        changed = True
                        k += 1
                        continue
                elif a == c:
                    changed = True
                    k += 2
                    continue
                out.append(b)
                k += 1
            out.extend(path[k:])
            path = out
        return path

    def path_cost(self, path, kind):
        tot = 0.0
        for a, b in zip(path, path[1:]):
            d = math.sqrt(2.0) if (a % self.R.W != b % self.R.W and a // self.R.W != b // self.R.W) else 1.0
            c = self.step_cost(a, b, d, kind)
            tot += c if c is not None else 1e9
        return tot

    # ---------------------------------------------------------------- travel
    def node_adj(self, i):
        cell = self.R.cell
        W = self.R.W
        for j, k in self.adj.get(i, {}).items():
            d = math.sqrt(2.0) if (i % W != j % W and i // W != j // W) else 1.0
            yield j, d * cell / SPEED[k]

    def access_map(self):
        """For every land cell, the adjacent (or same) road cell used to enter the network; -1 if none."""
        R = self.R
        acc = [-1] * (R.W * R.H)
        for i in range(R.W * R.H):
            if self.kind[i]:
                acc[i] = i
                continue
            best, bk = -1, 0
            for j, _d in R.neigh.n8[i]:
                k = self.kind[j]
                if k and (k < HIGHWAY) and (best < 0 or k > bk or (k == bk and j < best)):
                    best, bk = j, k
            acc[i] = best
        return acc

    def field(self, sources, limit=None):
        return dijkstra(self.node_adj, {s: 0.0 for s in sources}, limit=limit)

    # ---------------------------------------------------------------- export
    def polylines(self):
        """Chains of edges of one kind between junctions: [{kind, cells}] (deterministic order)."""
        out = []
        by_kind = {}
        for (a, b), k in sorted(self.edges.items()):
            by_kind.setdefault(k, []).append((a, b))
        for k in sorted(by_kind, reverse=True):
            adj = {}
            for a, b in by_kind[k]:
                adj.setdefault(a, []).append(b)
                adj.setdefault(b, []).append(a)
            for v in adj:
                adj[v].sort()
            used = set()

            def walk(a, b):
                chain = [a, b]
                used.add((min(a, b), max(a, b)))
                prev, cur = a, b
                while len(adj[cur]) == 2:
                    nxt = adj[cur][0] if adj[cur][0] != prev else adj[cur][1]
                    e = (min(cur, nxt), max(cur, nxt))
                    if e in used:
                        break
                    used.add(e)
                    chain.append(nxt)
                    prev, cur = cur, nxt
                return chain
            for v in sorted(adj):
                if len(adj[v]) != 2:
                    for w in adj[v]:
                        if (min(v, w), max(v, w)) not in used:
                            out.append({"kind": k, "cells": walk(v, w)})
            for v in sorted(adj):
                for w in adj[v]:
                    if (min(v, w), max(v, w)) not in used:
                        out.append({"kind": k, "cells": walk(v, w)})
        return out
