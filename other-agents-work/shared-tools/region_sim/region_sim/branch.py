"""Branch-road agent: fills the highway links between towns with the side roads a real rural highway has.

Reads a corridor profile (cprofile.CorridorProfile; numbers measured from OpenStreetMap around US 101 in WA). For each
highway link it
  1. asks the policy which *plan* to follow (a rule/LLM decision: profile mix, working forest, rural homes, scenic),
  2. draws junction spacing from the profile's measured gap distribution, in the open and on a town's approach,
  3. lays logging spurs, farm lanes, driveway clusters, trailhead roads, a resort lane at a lake, a connector loop,
  4. places gas stops and crossing hamlets at the measured rates.
Branch lanes are a separate layer (R.branches): never in the traffic network, never in water, never through zoned
cells. Roadside features (gas stop, hamlet, resort cluster) use short real streets so residents can reach them.
Deterministic by seed.
"""
import math

from .city import disc, buildable, cdist
from .grid import sub_rng, DIRS8
from .policy import RulePolicy
from .roads import STREET, HIGHWAY

BRANCH_WIDTH_M = {"driveway": 4.0, "farm_lane": 5.0, "logging_spur": 5.5, "trailhead_road": 5.0, "resort_lane": 6.0,
                  "connector": 6.5, "subdivision": 6.0, "gas_stop": 6.0, "hamlet_street": 7.0}

PLANS = {
    "olympic": {"summary": "follow the measured corridor mix (what US 101 really has)", "mult": {}},
    "working_forest": {"summary": "timber country: more logging spurs, fewer driveways",
                       "mult": {"logging_spur": 2.2, "driveway": 0.6, "farm_lane": 0.6}},
    "rural_homes": {"summary": "farms and rural homes along the road: more lanes and driveway clusters",
                    "mult": {"farm_lane": 1.8, "driveway": 1.5, "logging_spur": 0.4}},
    "scenic": {"summary": "lakes, rivers and trails: more trailhead and resort roads",
               "mult": {"trailhead_road": 3.0, "resort_lane": 3.0, "logging_spur": 0.7}},
}


class FixedPlanPolicy(RulePolicy):
    """Rule policy that always picks one branch plan (tests; reproduces the pure profile mix)."""
    name = "rule-fixed-plan"

    def __init__(self, plan="olympic"):
        super().__init__()
        self.plan = plan

    def describe(self):
        return {"policy": "rule", "fixed_branch_plan": self.plan}

    def choose(self, role, context, options):
        ids = [o["id"] for o in options]
        if role.startswith("branch_engineer") and self.plan in ids:
            self.stats["decisions"] += 1
            return {"choice": self.plan, "source": "rule", "reason": f"fixed plan {self.plan}"}
        return super().choose(role, context, options)


def _step_len(R, a, b):
    d = math.sqrt(2.0) if (a % R.W != b % R.W and a // R.W != b // R.W) else 1.0
    return d * R.cell


def path_len_m(R, cells):
    return sum(_step_len(R, a, b) for a, b in zip(cells, cells[1:]))


class Brancher:
    def __init__(self, R, prof, policy, log):
        self.R, self.prof, self.policy, self.log = R, prof, policy, log
        n = R.W * R.H
        self.blocked = bytearray(n)           # cells a new lane may not use (water, steep, zoned, town cores, roads)
        self.lane = bytearray(n)              # branch cells already laid
        self.near_lake = None
        R.branches = []
        R.branch_cells = set()
        self._init_blocked()

    # ------------------------------------------------------------------ setup
    def _init_blocked(self):
        R = self.R
        for i in range(R.W * R.H):
            if R.water[i] or R.ocean[i] or R.slope[i] > 0.34 or R.zone[i] is not None or R.roads.kind[i]:
                self.blocked[i] = 1
        for s in R.settlements:     # keep town cores to their own street layouts
            for i in disc(R, s["cell"], s["radius"] * 0.9):
                self.blocked[i] = 1

    def lake_dist(self, i):
        """Chebyshev distance in cells from i to the nearest lake cell (cached BFS)."""
        if self.near_lake is None:
            R = self.R
            from .grid import bfs_distance
            src = [j for j in range(R.W * R.H) if R.water[j] == 2]
            self.near_lake = bfs_distance(R.W, R.H, src, neigh=R.neigh) if src else None
        return 999 if self.near_lake is None else self.near_lake[i]

    # ------------------------------------------------------------------ geometry helpers
    def free(self, i, start_ok=()):
        R = self.R
        if self.blocked[i] or self.lane[i]:
            return False
        for j, _d in R.neigh.n8[i]:
            if R.water[j] == 2 and False:
                return False
        return True

    def touches_other(self, i, own, ignore_hw=False):
        """Does cell i touch a road/lane cell that is not part of this branch? (ignore_hw: the highway it leaves is fine)"""
        R = self.R
        for j, _d in R.neigh.n8[i]:
            if j in own:
                continue
            if self.lane[j]:
                return True
            k = R.roads.kind[j]
            if k and not (ignore_hw and k == HIGHWAY):
                return True
        return False

    def walk(self, rng, start, heading, length_cells, kind, own=None, allow_touch=1):
        """Lay a lane from `start` (a free cell beside the highway) by stepping 8-connected cells; returns the cell list.
        heading: unit vector (dx, dy). Logging spurs follow contours and climb slowly; lanes run straighter."""
        R = self.R
        W = R.W
        own = set(own or [start])
        path = [start]
        hx, hy = heading
        wob = {"driveway": 0.15, "farm_lane": 0.25, "logging_spur": 0.55, "trailhead_road": 0.45,
               "resort_lane": 0.3, "connector": 0.3, "subdivision": 0.3}.get(kind, 0.3)
        cur = start
        for step in range(int(length_cells)):
            best, bv = None, None
            for j, d in R.neigh.n8[cur]:
                if j in own or not self.free(j):
                    continue
                dx, dy = (j % W) - (cur % W), (j // W) - (cur // W)
                n = math.hypot(dx, dy)
                align = (dx * hx + dy * hy) / n
                if align < -0.2:
                    continue
                cost = (1.0 - align) * 1.5 + abs(R.h[j] - R.h[cur]) / R.cell * 6.0 + R.slope[j] * 2.0
                if kind == "logging_spur":
                    cost += (1.0 - R.forest[j]) * 0.8 - (0.15 if R.h[j] > R.h[cur] else 0.0)
                # contact with other roads: only allowed at the very end of a loop
                if self.touches_other(j, own, ignore_hw=bool(allow_touch and step < 2)):
                    continue
                cost += rng.random() * wob
                if bv is None or cost < bv:
                    best, bv = j, cost
            if best is None:
                break
            dx, dy = (best % W) - (cur % W), (best // W) - (cur // W)
            n = math.hypot(dx, dy)
            # heading drifts toward the step taken (lanes bend slowly)
            hx, hy = hx * 0.7 + dx / n * 0.3, hy * 0.7 + dy / n * 0.3
            m = math.hypot(hx, hy) or 1.0
            hx, hy = hx / m, hy / m
            path.append(best)
            own.add(best)
            cur = best
        return path

    def commit(self, kind, cells, link, station_m, parent=None, **extra):
        R = self.R
        for i in cells:
            self.lane[i] = 1
            R.branch_cells.add(i)
        bid = f"b{len(R.branches):03d}"
        rec = {"id": bid, "kind": kind, "link": link, "station_m": round(station_m, 1), "cells": list(cells),
               "length_m": round(path_len_m(R, cells), 1), "parent": parent}
        rec.update(extra)
        R.branches.append(rec)
        return rec

    # ------------------------------------------------------------------ plan decision
    def link_context(self, cells):
        R = self.R
        n = max(1, len(cells))
        forest = sum(R.forest[i] for i in cells) / n
        flat = 1.0 - min(1.0, sum(R.slope[i] for i in cells) / n / 0.15)
        lake = sum(1 for i in cells[::3] if self.lake_dist(i) <= 8) / max(1, len(cells[::3]))
        river = sum(1 for i in cells[::3] if any(R.water[j] in (3,) for j, _d in R.neigh.n8[i])) / max(1, len(cells[::3]))
        return forest, flat, lake, river

    def choose_plan(self, link):
        forest, flat, lake, river = self.link_context(link["cells"])
        scores = {"olympic": 1.0,
                  "working_forest": 0.5 + 1.2 * forest,
                  "rural_homes": 0.5 + 1.2 * flat * (1.0 - forest),
                  "scenic": 0.4 + 1.6 * lake + 0.6 * river}
        opts = [{"id": k, "summary": f"{PLANS[k]['summary']}", "score": round(scores[k], 3)} for k in PLANS]
        a, b = link["from"], link["to"]
        d = self.policy.choose(f"branch_engineer:{link['name']}", {
            "day": 0, "link": link["name"], "from": a, "to": b, "km": round(path_len_m(self.R, link["cells"]) / 1000.0, 2),
            "forest": round(forest, 2), "flat": round(flat, 2), "lake_share": round(lake, 2), "river_share": round(river, 2)},
            opts)
        self.log.append({"day": 0, "agent": f"branch_engineer:{link['name']}", "role": "branch_engineer", "choice": d["choice"],
                         "source": d["source"], "reason": d["reason"]})
        return d["choice"]

    # ------------------------------------------------------------------ lane placement
    def perp_candidates(self, cells, k, side):
        """Cells beside highway cell k on the given side (+1 / -1), best-aligned first."""
        R = self.R
        W = R.W
        a, b = cells[max(0, k - 1)], cells[min(len(cells) - 1, k + 1)]
        dx, dy = (b % W) - (a % W), (b // W) - (a // W)
        n = math.hypot(dx, dy) or 1.0
        px, py = -dy / n * side, dx / n * side
        c0 = cells[k]
        out = []
        for j, _d in R.neigh.n8[c0]:
            jx, jy = (j % W) - (c0 % W), (j // W) - (c0 // W)
            al = (jx * px + jy * py) / math.hypot(jx, jy)
            if al > 0.35:
                out.append((-al + R.slope[j], j, (px, py)))
        out.sort()
        return [(j, h) for _s, j, h in out]

    def try_lane(self, rng, link, cells, k, kind, side, station_m, length_cells, parent=None, heading=None):
        hw_cell = cells[k]
        for start, hd in self.perp_candidates(cells, k, side):
            if not self.free(start) or self.touches_other(start, {hw_cell}, ignore_hw=True):
                continue
            hd = heading or hd
            lane = self.walk(rng, start, hd, length_cells, kind, own={hw_cell, start})
            return [hw_cell] + lane
        return None

    def lay_kind(self, rng, link, cells, k, kind, station_m, ctx):
        """Place one branch of `kind` at highway index k. Returns the record or None."""
        R, P = self.R, self.prof
        spec = P.hw["kinds"].get(kind, P.hw["kinds"]["driveway"])
        lm = P.sample(rng, spec["length_m"], hi=float(spec["length_m"]["p90"]) * 1.4)
        lc = max(1 if kind == "driveway" else 2, int(round(lm / R.cell)))
        lc = min(lc, 70)
        left = float(spec.get("side_left_share", 0.5))
        side = 1 if rng.random() < left else -1
        for sd in (side, -side):
            if kind == "resort_lane":
                lk = self.lake_dist(cells[k])
                if lk > 12:
                    return None
                hd = self._toward_lake(cells[k])
                path = self.try_lane(rng, link, cells, k, kind, sd, station_m, max(lc, lk + 1), heading=hd)
                if path and len(path) >= 3:
                    return self._finish(rng, link, kind, path, station_m, ctx, cells, k)
                continue
            if kind == "connector":
                path = self._loop(rng, cells, k, sd, lc)
                if path:
                    return self._finish(rng, link, kind, path, station_m, ctx, cells, k, loop=True)
                kind = "farm_lane"
                continue
            if kind == "trailhead_road":
                hd = self._uphill(cells[k])
                path = self.try_lane(rng, link, cells, k, kind, sd, station_m, lc, heading=hd)
            else:
                path = self.try_lane(rng, link, cells, k, kind, sd, station_m, lc)
            if path and len(path) >= (2 if kind == "driveway" else 3):
                return self._finish(rng, link, kind, path, station_m, ctx, cells, k)
        return None

    def _toward_lake(self, cell):
        R = self.R
        best, bd = None, None
        for j in disc(R, cell, 13):
            if R.water[j] == 2:
                d = cdist(R, cell, j)
                if bd is None or d < bd:
                    best, bd = j, d
        if best is None:
            return None
        dx, dy = (best % R.W) - (cell % R.W), (best // R.W) - (cell // R.W)
        n = math.hypot(dx, dy) or 1.0
        return dx / n, dy / n

    def _uphill(self, cell):
        R = self.R
        W = R.W
        gx = gy = 0.0
        for j in disc(R, cell, 6):
            dh = R.h[j] - R.h[cell]
            dx, dy = (j % W) - (cell % W), (j // W) - (cell // W)
            gx += dh * dx
            gy += dh * dy
        n = math.hypot(gx, gy)
        return None if n < 1e-6 else (gx / n, gy / n)

    def _loop(self, rng, cells, k, side, length_cells):
        """A connector that leaves the highway and rejoins it further along (a county-road shortcut)."""
        R = self.R
        span = max(6, length_cells // 2)
        k2 = k + span
        if k2 >= len(cells) - 2:
            return None
        starts = [s for s, _h in self.perp_candidates(cells, k, side) if self.free(s)]
        ends = [s for s, _h in self.perp_candidates(cells, k2, side) if self.free(s)]
        if not starts or not ends:
            return None
        s, e = starts[0], ends[0]
        p = R.roads.route(s, [e], STREET, max_cost=R.cell * span * 14)
        if not p or len(p) < 4:
            return None
        if any(self.blocked[i] or self.lane[i] for i in p):
            return None
        own = {cells[k], cells[k2]}
        if any(self.touches_other(i, own | set(p)) for i in p[1:-1]):
            return None
        # a loop must stay off the highway in between: lanes bulge away from it
        if min(cdist(R, p[len(p) // 2], cells[j]) for j in range(k, k2 + 1)) < 2.0:
            return None
        return [cells[k]] + p + [cells[k2]]

    def _finish(self, rng, link, kind, path, station_m, ctx, cells, k, loop=False):
        R, P = self.R, self.prof
        spec = P.hw["kinds"].get(kind, {})
        rec = self.commit(kind, path, link["name"], station_m, loop=loop, dead_end=not loop, ctx=ctx)
        if kind == "logging_spur" and len(path) >= 8 and rng.random() < float(spec.get("fork_share", 0.3)):
            mid = len(path) // 2
            hx = (path[mid] % R.W) - (path[mid - 1] % R.W)
            hy = (path[mid] // R.W) - (path[mid - 1] // R.W)
            ang = math.radians(rng.choice((-1, 1)) * rng.uniform(35, 75))
            ca, sa = math.cos(ang), math.sin(ang)
            hd = (hx * ca - hy * sa, hx * sa + hy * ca)
            n = math.hypot(*hd) or 1.0
            lane = self.walk(rng, path[mid], (hd[0] / n, hd[1] / n), int(len(path) * rng.uniform(0.35, 0.7)),
                             "logging_spur", own=set(path[mid - 1:mid + 2]), allow_touch=1)
            if len(lane) >= 3:
                self.commit("logging_spur", lane, link["name"], station_m, parent=rec["id"], loop=False, dead_end=True,
                            ctx=ctx, fork=True)
        if kind == "trailhead_road":
            rec["feature"] = "trailhead"
        elif kind == "resort_lane":
            rec["feature"] = "lake_resort"
            self.resort_cluster(rng, rec)
        elif kind == "farm_lane":
            rec["feature"] = "farmstead"
        return rec

    # ------------------------------------------------------------------ roadside features (real streets + zones)
    def nearest_town(self, cell):
        R = self.R
        return min(R.settlements, key=lambda s: (cdist(R, cell, s["cell"]), s["idx"]))

    def feature_site(self, cells, k, side, n_stub):
        """A short STREET stub leaving highway index k on `side`; returns stub cells (excluding the highway cell) or None."""
        R = self.R
        for start, hd in self.perp_candidates(cells, k, side):
            if not self.free(start) or R.slope[start] > 0.2 or self.touches_other(start, {cells[k]}, ignore_hw=True):
                continue
            stub = [start]
            cur = start
            for _ in range(n_stub - 1):
                nxt = None
                for j, _d in R.neigh.n8[cur]:
                    dx, dy = (j % R.W) - (cur % R.W), (j // R.W) - (cur // R.W)
                    n = math.hypot(dx, dy)
                    if (dx * hd[0] + dy * hd[1]) / n > 0.6 and self.free(j) and R.slope[j] <= 0.2 and \
                            not self.touches_other(j, set(stub) | {cells[k]}, ignore_hw=len(stub) < 2):
                        nxt = j
                        break
                if nxt is None:
                    break
                stub.append(nxt)
                cur = nxt
            return stub
        return None

    def _zone_beside(self, stub, kinds, owner, exclude=()):
        """Zone cells (level 1) on free land next to the stub, in the order of `kinds`."""
        from .city import zone_block
        R = self.R
        cand = []
        seen = set(stub) | set(exclude)
        for c in stub:
            for j, d in R.neigh.n8[c]:
                if j not in seen and self.free(j) and R.slope[j] <= 0.22:
                    seen.add(j)
                    cand.append((d, R.slope[j], j))
        cand.sort()
        placed = []
        for kind in kinds:
            if not cand:
                break
            _d, _s, j = cand.pop(0)
            zone_block(R, owner, kind, [j], 0)
            R.level[j] = 1
            self.blocked[j] = 1
            placed.append((kind, j))
        return placed

    def build_feature(self, name, cells, k, side, stub_n, kinds):
        R = self.R
        stub = self.feature_site(cells, k, side, stub_n)
        if not stub or len(stub) < max(1, stub_n - 1):
            return None
        owner = self.nearest_town(stub[0])
        R.roads.add_path([cells[k]] + stub, STREET)
        for c in stub:
            self.blocked[c] = 1
            self.lane[c] = 1
        zs = self._zone_beside(stub, kinds, owner)
        return {"stub": stub, "zones": zs, "town": owner["id"]}

    def resort_cluster(self, rng, rec):
        """A lake resort: the first cells of the resort lane become a real street with cabins, a lodge and a lawn."""
        R = self.R
        path = rec["cells"]
        stub = path[1:4]
        if len(stub) < 2 or any(R.roads.kind[c] for c in stub):
            return
        owner = self.nearest_town(stub[0])
        R.roads.add_path(path[:4], STREET)
        for c in stub:
            self.blocked[c] = 1
        zs = self._zone_beside(stub, ["commercial", "residential", "residential", "park"], owner, exclude=path)
        rec["zones"] = [(z, c) for z, c in zs]
        rec["street_cells"] = len(stub)
        rec["town"] = owner["id"]

    def macro_sites(self, rng, link, cells, cum, ctx_at):
        """Gas stops and crossing hamlets at the profile's measured spacing (in 'macro_compress' real km per map km)."""
        R, P = self.R, self.prof
        comp = float(P.hw.get("macro_compress", 8.0))
        out = []
        total = cum[-1]
        gas = P.hw.get("gas_stop")
        if gas:
            q = {k: gas["gap_km"][k] * 1000.0 / comp for k in ("p10", "p25", "p50", "p75", "p90")}
            s = P.sample(rng, q) * rng.uniform(0.3, 0.9)
            while s < total:
                out.append(("gas", s))
                s += P.sample(rng, q)
        ham = P.hw.get("hamlet")
        if ham:
            exp = ham["per_100km"] / 100.0 * (total / 1000.0) * comp
            n = int(exp) + (1 if rng.random() < exp - int(exp) else 0)
            for _ in range(n):
                out.append(("hamlet", rng.uniform(0.15, 0.85) * total))
        out.sort(key=lambda t: t[1])
        done = []
        for kind, s in out:
            k = next((i for i, c in enumerate(cum) if c >= s), len(cum) - 1)
            ok = False
            for dk in (0, 2, -2, 4, -4, 6, -6, 9, -9):
                kk = k + dk
                if not (2 <= kk < len(cells) - 2) or ctx_at(kk) == "town":
                    continue
                if any(abs(kk - j) < 7 for j in done):
                    continue
                side = rng.choice((1, -1))
                stub_n = 2 if kind == "gas" else int(self._between(rng, ham.get("cells", [6, 10])) // 2 + 1) if ham else 3
                kinds = ["roadside", "roadside"] if kind == "gas" else self._hamlet_kinds(rng, ham)
                for sd in (side, -side):
                    f = self.build_feature(kind, cells, kk, sd, stub_n, kinds)
                    if f:
                        self.commit("gas_stop" if kind == "gas" else "hamlet_street", [cells[kk]] + f["stub"], link["name"],
                                    cum[kk], loop=False, dead_end=True, ctx=ctx_at(kk),
                                    feature="gas_stop" if kind == "gas" else "hamlet",
                                    zones=[(z, c) for z, c in f["zones"]], town=f["town"], street=True)
                        done.append(kk)
                        ok = True
                        break
                if ok:
                    break

    @staticmethod
    def _between(rng, lohi):
        lo, hi = lohi
        return rng.randint(int(lo), int(hi))

    def _hamlet_kinds(self, rng, ham):
        n = self._between(rng, (ham or {}).get("cells", [6, 10]))
        kinds = ["commercial", "residential", "residential"]
        while len(kinds) < n:
            kinds.append(rng.choice(["residential", "residential", "residential", "commercial", "roadside", "civic"]))
        return kinds[:n]

    # ------------------------------------------------------------------ one link
    def ctx_fn(self, cells):
        R = self.R
        sett = R.settlements

        def ctx_at(k):
            best = None
            for s in sett:
                d = cdist(R, cells[k], s["cell"]) - s["radius"]
                if best is None or d < best:
                    best = d
            if best is None:
                return "open"
            if best < 0.0:
                return "town"
            ap = max(500.0, 3.0 * R.cell * max(s["radius"] for s in sett) * 0.6) / R.cell
            return "approach" if best <= ap else "open"
        return ctx_at

    def pick_kind(self, rng, k, cells, ctx, mult):
        R, P = self.R, self.prof
        w = P.kind_weights(ctx)
        i = cells[k]
        f_here = sum(R.forest[j] for j in disc(R, i, 4)) / max(1, len(disc(R, i, 4)))
        flat_here = 1.0 - min(1.0, sum(R.slope[j] for j in disc(R, i, 3)) / max(1, len(disc(R, i, 3))) / 0.18)
        lk = self.lake_dist(i)
        for kind in list(w):
            m = mult.get(kind, 1.0)
            if kind == "logging_spur":
                m *= 0.05 if f_here < 0.2 else (0.4 + 1.8 * f_here)
            elif kind == "farm_lane":
                m *= 0.1 + 1.4 * flat_here
            elif kind == "resort_lane":
                m *= 0.0 if lk > 10 else 6.0
            elif kind == "trailhead_road":
                m *= 0.2 + 0.8 * (1.0 - flat_here) + 0.6 * f_here
            elif kind == "subdivision":
                m *= 0.2 + flat_here
            w[kind] *= m
        tot = sum(w.values())
        if tot <= 0:
            return "driveway"
        u = rng.random() * tot
        for kind in sorted(w):
            u -= w[kind]
            if u <= 0:
                return kind
        return sorted(w)[-1]

    def lay_link(self, link):
        R, P = self.R, self.prof
        cells = link["cells"]
        if len(cells) < 6:
            return
        rng = sub_rng(R.seed, f"branch:{link['name']}")
        plan = self.choose_plan(link)
        mult = PLANS[plan]["mult"]
        cum = [0.0]
        for a, b in zip(cells, cells[1:]):
            cum.append(cum[-1] + _step_len(R, a, b))
        ctx_at = self.ctx_fn(cells)
        n_before = len(R.branches)
        s = P.gap_m(rng, "open") * rng.uniform(0.2, 1.0)
        last_k = -99
        stations = []
        while True:
            k = next((i for i, c in enumerate(cum) if c >= s), None)
            if k is None or k >= len(cells) - 2:
                break
            ctx = ctx_at(k)
            if ctx != "town" and k - last_k >= 2 and 1 <= k:
                kind = self.pick_kind(rng, k, cells, ctx, mult)
                rec = self.lay_kind(rng, link, cells, k, kind, cum[k], ctx)
                if rec:
                    stations.append(cum[k])
                    last_k = k
            s += P.gap_m(rng, ctx if ctx != "town" else "approach")
        self.macro_sites(rng, link, cells, cum, ctx_at)
        link["branch_plan"] = plan
        link["branch_junctions"] = stations
        link["branch_count"] = len(R.branches) - n_before

    def run(self):
        for link in self.R.links:
            if link.get("kind") in ("highway", "interstate") and link.get("cells"):
                self.lay_link(link)
        return self.R.branches


def lay_branches(R, prof, policy, log):
    """Entry point used by sim.Region.run()."""
    b = Brancher(R, prof, policy, log)
    out = b.run()
    kinds = {}
    for r in out:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    R.branch_summary = {"profile": prof.id, "branches": len(out), "kinds": kinds,
                        "plans": {l["name"]: l.get("branch_plan") for l in R.links if l.get("branch_plan")}}
    return out
