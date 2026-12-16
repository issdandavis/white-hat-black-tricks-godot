"""The region simulation: terrain phase (day 0), founding (day 0), then N days of city growth."""
import math
import time

from . import city as C
from . import profiles as P
from . import residents as RS
from . import terrain as T
from .errors import BadInput
from .grid import Neigh, sub_rng, clamp
from .policy import RulePolicy
from .roads import RoadNet, STREET, ARTERIAL, HIGHWAY, CAPACITY

JOB_KINDS = [k for k, v in P.JOBS.items() if v > 0]


class Region:
    def __init__(self, seed=7, size=160, cell=32.0, days=30, satellites=4, policy=None, progress=None,
                 corridor_profile=None):
        if not isinstance(seed, int) or isinstance(seed, bool):
            raise BadInput("seed must be an integer")
        if not (48 <= size <= 512):
            raise BadInput("size must be between 48 and 512 cells")
        if not (8.0 <= cell <= 128.0):
            raise BadInput("cell must be between 8 and 128 metres")
        if not (0 <= days <= 365):
            raise BadInput("days must be between 0 and 365")
        if not (2 <= satellites <= 4):
            raise BadInput("satellites must be 2, 3 or 4")
        self.seed, self.W, self.H, self.cell, self.days, self.n_sat = seed, size, size, float(cell), days, satellites
        self.policy = policy or RulePolicy()
        self.cprofile = None
        if corridor_profile:
            from .cprofile import CorridorProfile
            self.cprofile = corridor_profile if isinstance(corridor_profile, CorridorProfile) else CorridorProfile.load(corridor_profile)
        self.branches = []
        self.branch_cells = set()
        self.branch_summary = None
        self.neigh = Neigh(size, size)
        self.ox = -size * self.cell / 2.0
        self.oz = -size * self.cell / 2.0
        self.decisions = []
        self.events = []
        self.day_log = []
        self.progress = progress or (lambda msg: None)
        self.timing = {}

    # ---------------------------------------------------------------- coords
    def xz(self, i):
        return (self.ox + (i % self.W + 0.5) * self.cell, self.oz + (i // self.W + 0.5) * self.cell)

    def cell_at(self, x, z):
        c = int((x - self.ox) // self.cell)
        r = int((z - self.oz) // self.cell)
        if 0 <= c < self.W and 0 <= r < self.H:
            return r * self.W + c
        return -1

    # ---------------------------------------------------------------- markets (Stronghold stockpile)
    def recompute_markets(self):
        if getattr(self, "_market_ver", -1) == self.roads.version:
            return
        comp = {}
        cid = 0
        for s in self.settlements:
            st = s["cell"]
            if st in comp or not self.roads.adj.get(st):
                continue
            stack = [st]
            comp[st] = cid
            while stack:
                i = stack.pop()
                for j in self.roads.adj.get(i, {}):
                    if j not in comp:
                        comp[j] = cid
                        stack.append(j)
            cid += 1
        old = getattr(self, "stock", None)
        old_of = getattr(self, "market_of", None)
        new_of = []
        for s in self.settlements:
            m = comp.get(s["cell"])
            if m is None:
                m = cid
                cid += 1
            new_of.append(m)
        stock = {}
        for idx, m in enumerate(new_of):
            st = stock.setdefault(m, {k: 0.0 for k in P.START_STOCK})
            if old is None:
                for k, v in P.START_STOCK.items():
                    st[k] += v * 0.5
        if old is not None:
            moved = set()
            for idx, m in enumerate(new_of):
                om = old_of[idx]
                if om in moved:
                    continue
                moved.add(om)
                for k, v in old[om].items():
                    stock[m][k] += v
        self.stock, self.market_of = stock, new_of
        self._market_ver = self.roads.version

    def market_stock(self, owner_idx):
        return self.stock[self.market_of[owner_idx]]

    # ---------------------------------------------------------------- run
    def run(self):
        t0 = time.time()
        T.run_terrain_agents(self, self.policy, self.decisions)
        self.timing["terrain_s"] = round(time.time() - t0, 2)
        self.progress(f"terrain done: {len(self.rivers)} waterways, {len(self.lakes)} lakes")
        n = self.W * self.H
        self.zone = [None] * n
        self.level = [0] * n
        self.homestead_cells = set()
        self.owner = [-1] * n
        self.zoned_day = [-1] * n
        self.zone_total = {}
        self.roads = RoadNet(self)
        self.links = []
        self.load = {}
        self.crowding = {}
        self.residents = []
        self.next_rid = 0
        t1 = time.time()
        C.found_settlements(self, P.profiles_for(self.n_sat), self.policy, self.decisions)
        self.cells_of = [[] for _ in self.settlements]
        C.lay_highways(self, self.policy, self.decisions)
        C.lay_streets(self, self.policy, self.decisions)
        if self.cprofile:
            from .branch import lay_branches
            lay_branches(self, self.cprofile, self.policy, self.decisions)
            self.progress(f"branch roads: {len(self.branches)} ({self.cprofile.id})")
        self.recompute_markets()
        self.found_zones()
        self.timing["founding_s"] = round(time.time() - t1, 2)
        self.progress("founding done: " + ", ".join(s["name"] for s in self.settlements))
        self.snapshot_day(0, actions=[], unmet=[{} for _ in self.settlements])
        t2 = time.time()
        for day in range(1, self.days + 1):
            self.step(day)
            if day % 5 == 0 or day == self.days:
                self.progress(f"day {day}: population {len(self.residents)}")
        self.timing["days_s"] = round(time.time() - t2, 2)
        self.timing["total_s"] = round(time.time() - t0, 2)
        return self

    # ---------------------------------------------------------------- founding
    def found_zones(self):
        for s in self.settlements:
            w_res = s["districts"].get("residential", 0.3)
            res_cells = max(2, math.ceil(s["start_residents"] / P.HOMES_PER_LEVEL))
            plan = []
            # founders need homes first, then the town's trade districts
            for kind, w in sorted(s["districts"].items(), key=lambda t: (t[0] != "residential", -t[1], t[0])):
                want = res_cells if kind == "residential" else max(1 if w >= 0.08 else 0, int(round(w / w_res * res_cells * 0.7)))
                plan.append((kind, want))
            for kind, want in plan:
                got, tries = 0, 0
                while got < want and tries < want + 4:
                    tries += 1
                    blocks, _n = C.zone_candidates(self, s, kind, k=1)
                    if not blocks:
                        if not self.extend_for(s, rule_only=True) and not self.founding_lane(s):
                            break
                        continue
                    cells = blocks[0][1][: max(1, want - got)]
                    C.zone_block(self, s, kind, cells, 0)
                    for i in cells:
                        self.level[i] = 1
                    got += len(cells)
            homes = [i for i in self.cells_of[s["idx"]] if self.zone[i] == "residential"]
            if not homes:
                homes = self.homesteads(s, max(2, math.ceil(s["start_residents"] / P.HOMES_PER_LEVEL)))
            for k in range(s["start_residents"]):
                if not homes:
                    break
                self.add_resident(homes[k % len(homes)], s["idx"], 0)
            self.decisions.append({"day": 0, "agent": f"founders:{s['id']}", "role": "founding",
                                   "choice": ",".join(f"{k}:{w}" for k, w in plan), "source": "rule",
                                   "reason": "founding plan from the settlement profile"})

    def homesteads(self, s, want):
        """Cramped-site fallback: rural homesteads on the gentlest free cells beside any road
        (highways included), within a slightly wider ring. Logged as its own decision."""
        ring = C.disc(self, s["cell"], s["radius"] + 3)
        cand = [i for i in ring if not self.water[i] and not self.ocean[i] and self.roads.kind[i] == 0
                and self.zone[i] is None and self.slope[i] <= 0.4
                and any(self.roads.kind[j] for j, _d in self.neigh.n8[i])]
        cand.sort(key=lambda i: (round(self.slope[i] * 20), C.cdist(self, i, s["cell"]), i))
        cells = cand[:want]
        if cells:
            C.zone_block(self, s, "residential", cells, 0)
            for i in cells:
                self.level[i] = 1
                self.homestead_cells.add(i)
            self.decisions.append({"day": 0, "agent": f"founders:{s['id']}", "role": "founding",
                                   "choice": f"homesteads_{len(cells)}", "source": "rule",
                                   "reason": "no street frontage left: founders settle as roadside homesteads"})
        return cells

    def founding_lane(self, s):
        """Last resort for a cramped site: lay a short street from the flattest free cell near the
        centre to the nearest road, so the founders get frontage. Used once per settlement."""
        if s.get("_lane"):
            return False
        s["_lane"] = True
        cand = [i for i in C.disc(self, s["cell"], s["radius"]) if C.buildable(self, i)]
        if not cand:
            return False
        cand.sort(key=lambda i: (round(self.slope[i] * 20), C.cdist(self, i, s["cell"]), i))
        start = cand[0]
        targets = [i for i in range(self.W * self.H) if self.roads.kind[i]]
        if not targets:
            return False
        path = self.roads.route(start, targets, STREET)
        if not path or len(path) < 2:
            # start already sits next to a road cell: hook it on directly
            near = [j for j, _d in self.neigh.n8[start] if self.roads.kind[j]]
            if not near:
                return False
            path = [start, near[0]]
        self.roads.add_path(path, STREET)
        self.decisions.append({"day": 0, "agent": f"founders:{s['id']}", "role": "founding",
                               "choice": f"lane_{start}", "source": "rule",
                               "reason": f"cramped site: founding lane of {len(path)} cells to the nearest road"})
        return True

    def add_resident(self, home, town, day):
        r = RS.Resident(self.next_rid, home, town, day)
        self.next_rid += 1
        self.residents.append(r)
        return r

    # ---------------------------------------------------------------- helpers
    def homes_of(self, idx):
        return [i for i in self.cells_of[idx] if self.zone[i] == "residential" and self.level[i] > 0]

    def occupancy(self):
        occ = {}
        for r in self.residents:
            occ[r.home] = occ.get(r.home, 0) + 1
        return occ

    def vacancies(self, idx, occ):
        out = []
        for i in self.homes_of(idx):
            cap = self.level[i] * P.HOMES_PER_LEVEL
            if occ.get(i, 0) < cap:
                out.append((cap - occ.get(i, 0), i))
        return out

    # ---------------------------------------------------------------- one day
    def step(self, day):
        rng = sub_rng(self.seed, f"day{day}")
        self.recompute_markets()
        access = self.roads.access_map()
        fields = {}
        for kind in P.ZONE_KINDS:
            src = sorted({access[i] for s in self.settlements for i in self.cells_of[s["idx"]]
                          if self.zone[i] == kind and self.level[i] > 0 and access[i] >= 0})
            if src:
                fields[kind] = self.roads.field(src, limit=RS.COMMUTE_REACH)[0]
        self.match_jobs(access, fields)
        unmet = RS.live_day(self, day, rng, fields, access)
        self.traffic(day, access)
        self.economy(day)
        waitlist = self.migrate(day, rng)
        actions = []
        for s in self.settlements:
            self.demand(s, unmet[s["idx"]], waitlist.get(s["idx"], 0))
            actions += self.mayor(s, day)
        self.build(day)
        actions += self.road_engineer(day)
        for s in self.settlements:
            s["radius"] = min(s["radius_cells"] * 2.2, s["radius_cells"] + math.sqrt(self.pop(s["idx"])) / 2.0)
        self.snapshot_day(day, actions, unmet)

    def pop(self, idx):
        return sum(1 for r in self.residents if r.town == idx)

    def match_jobs(self, access, fields):
        taken = {}
        for r in self.residents:
            if r.job >= 0:
                taken[r.job] = taken.get(r.job, 0) + 1
        vac_by_kind = {}
        for s in self.settlements:
            for i in self.cells_of[s["idx"]]:
                k = self.zone[i]
                if k in P.JOBS and P.JOBS[k] > 0 and self.level[i] > 0:
                    free = P.JOBS[k] * self.level[i] - taken.get(i, 0)
                    if free > 0:
                        vac_by_kind.setdefault(k, []).append([i, free])
        for r in self.residents:
            if r.job >= 0:
                continue
            a = access[r.home]
            if a < 0:
                continue
            best = None
            home_prof = self.settlements[r.town]["districts"]
            for k, cells in vac_by_kind.items():
                if not any(c[1] > 0 for c in cells):
                    continue
                f = fields.get(k)
                d = f.get(a) if f else None
                if d is None:
                    continue
                d = d * (0.8 if k in home_prof else 1.0)
                if best is None or d < best[0] or (d == best[0] and k < best[1]):
                    best = (d, k)
            if best is None:
                continue
            k = best[1]
            cells = [c for c in vac_by_kind[k] if c[1] > 0]
            hx, hz = r.home % self.W, r.home // self.W
            cells.sort(key=lambda c: ((c[0] % self.W - hx) ** 2 + (c[0] // self.W - hz) ** 2, c[0]))
            c = cells[0]
            c[1] -= 1
            r.job, r.job_kind, r.persona = c[0], k, RS.PERSONAS.get(k, "worker")

    def traffic(self, day, access):
        if getattr(self, "_hub_ver", -1) != self.roads.version:
            self.hub_fields = []
            for s in self.settlements:
                a = access[s["cell"]] if access[s["cell"]] >= 0 else s["cell"]
                self.hub_fields.append(self.roads.field([a]))
            self._hub_ver = self.roads.version
        load = {}
        if day % 7 in (5, 6):
            self.load = load
            return
        pairs = {}
        for r in self.residents:
            if r.job < 0:
                continue
            jt = self.owner[r.job] if self.owner[r.job] >= 0 else r.town
            key = (access[r.home], access[r.job], r.town, jt)
            pairs[key] = pairs.get(key, 0) + 1
        for (ah, aj, th, tj), cnt in sorted(pairs.items()):
            if ah < 0 or aj < 0:
                continue
            self._walk(self.hub_fields[th][1], ah, cnt, load)
            self._walk(self.hub_fields[tj][1], aj, cnt, load)
            if th != tj:
                self._walk(self.hub_fields[tj][1], self.settlements[th]["cell"], cnt, load)
        self.load = load

    @staticmethod
    def _walk(parent, start, cnt, load):
        i, guard = start, 0
        while i is not None and i != -1 and guard < 5000:
            load[i] = load.get(i, 0.0) + cnt
            i = parent.get(i)
            guard += 1

    def economy(self, day):
        prod = [dict() for _ in self.settlements]
        cons = [dict() for _ in self.settlements]
        for s in self.settlements:
            idx = s["idx"]
            st = self.market_stock(idx)
            for i in self.cells_of[idx]:
                k, lv = self.zone[i], self.level[i]
                if lv <= 0 or k not in P.PRODUCES:
                    continue
                for res, amt in P.PRODUCES[k].items():
                    a = amt * lv
                    if k == "logging":
                        f = C.mean_over(self, self.forest, i, 1.5)
                        a *= f
                        for j in C.disc(self, i, 1.5):
                            self.forest[j] = max(0.0, self.forest[j] - 0.012 * lv)
                    st[res] = st.get(res, 0.0) + a
                    prod[idx][res] = prod[idx].get(res, 0.0) + a
            people = [r for r in self.residents if r.town == idx]
            food = P.RESIDENT_FOOD * len(people)
            fuel = P.COMMUTE_FUEL * sum(1 for r in people if r.job >= 0)
            for res, a in (("food", food), ("fuel", fuel)):
                st[res] = st.get(res, 0.0) - a
                cons[idx][res] = cons[idx].get(res, 0.0) + a
            s["shortage"] = [k for k in ("food", "fuel") if st.get(k, 0.0) < 0]
            for k in ("food", "fuel"):
                if st.get(k, 0.0) < 0:
                    st[k] = 0.0
        for i in range(len(self.forest)):        # slow regrowth on untouched woodland
            if 0.05 < self.forest[i] < 1.0 and self.zone[i] is None:
                self.forest[i] = min(1.0, self.forest[i] + 0.002)
        for s in self.settlements:
            s["produced"], s["consumed"] = prod[s["idx"]], cons[s["idx"]]

    def migrate(self, day, rng):
        occ = self.occupancy()
        homes_cap = {}
        for s in self.settlements:
            homes_cap[s["idx"]] = sum(self.level[i] * P.HOMES_PER_LEVEL for i in self.homes_of(s["idx"]))
        self.crowding = {i: occ[i] / max(1, self.level[i] * P.HOMES_PER_LEVEL) for i in occ}
        for s in self.settlements:
            people = [r for r in self.residents if r.town == s["idx"]]
            mood = sum(r.mood() for r in people) / max(1, len(people))
            emp = sum(1 for r in people if r.job >= 0) / max(1, len(people))
            crowd_share = sum(1 for r in people if self.crowding.get(r.home, 1.0) > 1.0) / max(1, len(people))
            target = 48.0 + 0.3 * mood + 30.0 * (emp - 0.8) - 15.0 * crowd_share
            if s.get("shortage"):
                target -= 18.0 * len(s["shortage"])
            if day % 7 in (5, 6) and self.zone_total.get("rodeo", 0) and "rodeo" in s["districts"]:
                target += 8.0
            s["popularity"] = round(clamp(s["popularity"] + (target - s["popularity"]) * 0.3, 0.0, 100.0), 2)
            s["mood"] = round(mood, 2)
            s["employment"] = round(emp, 3)
        leaving = []
        for r in self.residents:
            if r.bad_days >= 3:
                leaving.append(r)
        waitlist = {}
        for r in leaving:
            here = self.settlements[r.town]
            best = None
            for s in self.settlements:
                if s["idx"] == r.town or self.market_of[s["idx"]] != self.market_of[r.town]:
                    continue
                vac = self.vacancies(s["idx"], occ)
                if vac and s["popularity"] > here["popularity"] + 3 and (best is None or s["popularity"] > best[0]["popularity"]):
                    best = (s, vac)
            if best:
                s, vac = best
                vac.sort(key=lambda t: (-t[0], t[1]))
                occ[r.home] -= 1
                r.home, r.town, r.job, r.job_kind, r.bad_days = vac[0][1], s["idx"], -1, None, 0
                occ[r.home] = occ.get(r.home, 0) + 1
                r.needs = {k: 30.0 for k in RS.NEEDS}
                self.events.append({"day": day, "type": "moved", "from": here["id"], "to": s["id"], "resident": r.id})
            else:
                occ[r.home] -= 1
                self.residents.remove(r)
                self.events.append({"day": day, "type": "left_region", "from": here["id"], "resident": r.id})
        for s in self.settlements:
            idx = s["idx"]
            pop_v = s["popularity"]
            if pop_v > 55:
                want = 1 + int((pop_v - 55) / 10) + (3 if s["tier"] == "core" else 0) + (3 if s["kind"] == "big_city" else 0)
                vac = self.vacancies(idx, occ)
                vac.sort(key=lambda t: (-t[0], t[1]))
                arrived = 0
                for free, cell in vac:
                    for _ in range(free):
                        if arrived >= want:
                            break
                        r = self.add_resident(cell, idx, day)
                        if s["id"] == "harbor_end" and rng.random() < 0.4:
                            r.persona = "student"
                        occ[cell] = occ.get(cell, 0) + 1
                        arrived += 1
                waitlist[idx] = want - arrived
                if arrived:
                    self.events.append({"day": day, "type": "arrived", "to": s["id"], "count": arrived})
            elif pop_v < 38:
                people = sorted((r for r in self.residents if r.town == idx), key=lambda r: (r.mood(), r.id))
                if people:
                    self.residents.remove(people[0])
                    self.events.append({"day": day, "type": "left_region", "from": s["id"], "resident": people[0].id,
                                        "why": "low popularity"})
        return waitlist

    def demand(self, s, unmet, waitlist):
        idx = s["idx"]
        occ = self.occupancy()
        homes = sum(self.level[i] * P.HOMES_PER_LEVEL for i in self.homes_of(idx))
        people = [r for r in self.residents if r.town == idx]
        jobs = sum(P.JOBS.get(self.zone[i], 0) * self.level[i] for i in self.cells_of[idx])
        filled = sum(1 for r in self.residents if r.job >= 0 and self.owner[r.job] == idx)
        unemployed = sum(1 for r in people if r.job < 0)
        vacant = max(0, homes - len(people))
        dev = {}
        for i in self.cells_of[idx]:
            dev[self.zone[i]] = dev.get(self.zone[i], 0) + 1
        total = sum(dev.values()) or 1
        dist = s["districts"]
        allowed = set(dist) | {"park", "civic", "commercial"}
        dem = {k: 0.0 for k in allowed}
        dem["residential"] = max(0.0, ((jobs - filled) * 0.5 + waitlist + max(0.0, s["popularity"] - 50) / 6.0 - vacant)
                                 / P.HOMES_PER_LEVEL)
        job_w = {k: w for k, w in dist.items() if P.JOBS.get(k, 0) > 0}
        jw = sum(job_w.values()) or 1.0
        for k, w in dist.items():
            if k == "residential":
                continue
            dem[k] += max(0.0, w * total * 1.1 - dev.get(k, 0)) * 0.5
            if k in job_w and unemployed:
                dem[k] += unemployed * (w / jw) / max(1, P.JOBS[k])
        hunger, fun, social = unmet.get("hunger", 0), unmet.get("fun", 0), unmet.get("social", 0)
        for k, v in (("commercial", hunger * 0.5 + social * 0.3), ("park", fun * 0.3 + social * 0.2)):
            dem[k] = dem.get(k, 0.0) + v / 4.0
        for k in ("downtown", "rodeo", "roadside"):
            if k in dem:
                dem[k] += (fun if k != "roadside" else hunger) * 0.15 / 4.0
        st = self.market_stock(idx)
        pop_all = max(1, len(self.residents))
        short = {"wood": st.get("wood", 0) < 30 + pop_all * 0.05, "food": st.get("food", 0) < pop_all * 1.0,
                 "goods": st.get("goods", 0) < 20, "fuel": st.get("fuel", 0) < pop_all * 0.3,
                 "stone": st.get("stone", 0) < 15}
        for res, kinds in (("wood", ["logging"]), ("food", ["farm", "harbor"]), ("goods", ["industrial"]),
                           ("fuel", ["roadside"]), ("stone", ["industrial"])):
            if short[res]:
                for k in kinds:
                    if k in dist:
                        dem[k] = dem.get(k, 0.0) + 2.0
        pending = {}
        for i in self.cells_of[idx]:
            if self.level[i] == 0:
                pending[self.zone[i]] = pending.get(self.zone[i], 0) + 1
        for k in list(dem):
            dem[k] = round(max(0.0, dem[k] - pending.get(k, 0)), 3)
        s["demand"] = dem
        s["unmet"] = dict(unmet)
        s["stats"] = {"population": len(people), "homes": homes, "vacant_homes": vacant, "jobs": jobs,
                      "jobs_filled": filled, "unemployed": unemployed, "cells": dict(sorted(dev.items()))}
        s["shortages"] = sorted(k for k, v in short.items() if v)

    def mayor(self, s, day):
        dem = s["demand"]
        total = sum(dem.values())
        n_act = 0 if total < 0.5 else min(3, 1 + int(total / 3.0))
        acts = []
        for _ in range(n_act):
            kinds = sorted((k for k, v in dem.items() if v >= 0.3), key=lambda k: (-dem[k], k))[:3]
            opts = []
            starved = 0
            for k in kinds:
                blocks, ncand = C.zone_candidates(self, s, k, k=2)
                if not blocks:
                    starved += 1
                for v, cells in blocks:
                    x, z = self.xz(cells[0])
                    opts.append({"id": f"{k}@{cells[0]}", "kind": k, "cells": cells,
                                 "score": round(dem[k] * (0.6 + 0.4 * clamp(v / 2.5, 0.0, 1.0)), 4),
                                 "summary": f"zone {len(cells)} {k} cell(s) at ({x:.0f},{z:.0f}); demand {dem[k]:.1f}"})
            s["frontier"] = starved
            if not opts:
                break
            ctx = {"day": day, "settlement": s["name"], "kind": s["kind"], "mood": s.get("mood"),
                   "popularity": s["popularity"], "demand": {k: round(v, 1) for k, v in dem.items() if v > 0},
                   "shortages": s.get("shortages", []), "faction": s["faction"]}
            d = self.policy.choose(f"mayor:{s['id']}", ctx, [{k: v for k, v in o.items() if k != "cells"} for o in opts])
            o = [o for o in opts if o["id"] == d["choice"]][0]
            C.zone_block(self, s, o["kind"], o["cells"], day)
            dem[o["kind"]] = max(0.0, dem[o["kind"]] - len(o["cells"]))
            rec = {"day": day, "agent": f"mayor:{s['id']}", "role": "mayor", "choice": d["choice"],
                   "source": d["source"], "reason": d["reason"], "kind": o["kind"], "cells": len(o["cells"])}
            self.decisions.append(rec)
            acts.append(rec)
        return acts

    def build(self, day):
        for s in self.settlements:
            idx = s["idx"]
            cap = 2 + self.pop(idx) // 12 + (3 if s["tier"] == "core" else 0)
            done = 0
            pending = sorted((i for i in self.cells_of[idx] if self.level[i] == 0), key=lambda i: (self.zoned_day[i], i))
            stalled = 0
            for i in pending:
                if done >= cap:
                    break
                if C.develop(self, i):
                    done += 1
                else:
                    stalled += 1
            dem = s.get("demand", {})
            occ = self.occupancy()
            homes = sum(self.level[i] * P.HOMES_PER_LEVEL for i in self.homes_of(idx))
            full = homes > 0 and sum(occ.get(i, 0) for i in self.homes_of(idx)) >= 0.9 * homes
            ups = sorted((i for i in self.cells_of[idx] if 0 < self.level[i] < 3 and
                          ((self.zone[i] == "residential" and full) or dem.get(self.zone[i], 0) > 1.5)),
                         key=lambda i: (C.cdist(self, i, s["cell"]), i))
            for i in ups:
                if done >= cap:
                    break
                if C.develop(self, i):
                    done += 1
                else:
                    stalled += 1
            if stalled:
                self.events.append({"day": day, "type": "construction_stalled", "town": s["id"], "cells": stalled,
                                    "why": "not enough wood/stone in the stockpile"})

    def extend_for(self, s, rule_only=False, day=0):
        opts = self.extension_options(s)
        if not opts:
            return False
        o = opts[0] if rule_only else None
        if o is None:
            return False
        self.roads.add_path(o["cells"], STREET)
        return True

    def extension_options(self, s, k=3):
        W = self.W
        road_cells = [i for i in C.disc(self, s["cell"], s["radius"]) if self.roads.kind[i] in (STREET, ARTERIAL)]
        cand = []
        for i in road_cells:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cells = [i]
                c, r = i % W, i // W
                ok = True
                for step in range(1, 5):
                    cc, rr = c + dx * step, r + dy * step
                    if not (0 <= cc < W and 0 <= rr < self.H):
                        ok = False
                        break
                    j = rr * W + cc
                    if self.water[j] or self.slope[j] > 0.3 or self.roads.kind[j] or self.zone[j] is not None:
                        ok = False if step < 3 else ok
                        break
                    cells.append(j)
                if not ok or len(cells) < 3:
                    continue
                gain = set()
                for j in cells[1:]:
                    for q, _d in self.neigh.n8[j]:
                        if C.buildable(self, q) and not C.frontage(self, q):
                            gain.add(q)
                if len(gain) >= 3:
                    dcen = C.cdist(self, cells[-1], s["cell"]) / max(1.0, s["radius"])
                    cand.append((len(gain) * (1.2 - 0.5 * dcen), cells))
        cand.sort(key=lambda t: (-t[0], t[1][0], t[1][-1]))
        out, used = [], set()
        for v, cells in cand:
            if cells[-1] in used:
                continue
            used.update(cells)
            x, z = self.xz(cells[-1])
            out.append({"id": f"extend_{s['id']}_{cells[0]}_{cells[-1]}", "cells": cells, "score": round(v / 10.0, 4),
                        "summary": f"extend a street {len(cells) - 1} cells toward ({x:.0f},{z:.0f}) in {s['name']}"})
            if len(out) >= k:
                break
        return out

    def road_engineer(self, day):
        opts = []
        cong = []
        for i, ld in self.load.items():
            k = self.roads.kind[i]
            if k in (STREET, ARTERIAL):
                ratio = ld / CAPACITY[k]
                if ratio > 1.0:
                    cong.append((ratio, i))
        cong.sort(key=lambda t: (-t[0], t[1]))
        for ratio, i in cong[:3]:
            k = self.roads.kind[i]
            x, z = self.xz(i)
            opts.append({"id": f"upgrade_{i}", "cell": i, "score": round(min(3.0, ratio), 4),
                         "summary": f"upgrade the {'street' if k == STREET else 'arterial'} at ({x:.0f},{z:.0f}); "
                                    f"traffic {ratio:.1f}x capacity"})
        for s in self.settlements:
            if s.get("frontier", 0) or self.frontier_cells(s) < 6:
                for o in self.extension_options(s, k=2):
                    o["score"] = round(o["score"] + 0.5, 4)
                    opts.append(o)
        if not opts:
            return []
        opts.append({"id": "hold", "score": 0.05, "summary": "no road work today"})
        acts = []
        for _ in range(2):
            live = [o for o in opts if o.get("_done") is None]
            if len(live) <= 1:
                break
            d = self.policy.choose("road_engineer", {"day": day, "congested_cells": len(cong),
                                                     "residents": len(self.residents)},
                                   [{k: v for k, v in o.items() if k not in ("cells", "cell", "_done")} for o in live])
            o = [o for o in live if o["id"] == d["choice"]][0]
            o["_done"] = True
            rec = {"day": day, "agent": "road_engineer", "role": "road_engineer", "choice": d["choice"],
                   "source": d["source"], "reason": d["reason"]}
            if o["id"] == "hold":
                self.decisions.append(rec)
                break
            if o["id"].startswith("upgrade_"):
                c = o["cell"]
                target = ARTERIAL if self.roads.kind[c] == STREET else ARTERIAL
                self.roads.upgrade(c, target)
                for j in list(self.roads.adj.get(c, {})):
                    self.roads.upgrade(j, target)
            else:
                self.roads.add_path(o["cells"], STREET)
            self.decisions.append(rec)
            acts.append(rec)
        return acts

    def frontier_cells(self, s):
        return sum(1 for i in C.disc(self, s["cell"], s["radius"]) if C.buildable(self, i) and C.frontage(self, i))

    # ---------------------------------------------------------------- logging
    def snapshot_day(self, day, actions, unmet):
        towns = {}
        for s in self.settlements:
            idx = s["idx"]
            people = [r for r in self.residents if r.town == idx]
            dev = {}
            for i in self.cells_of[idx]:
                if self.level[i] > 0:
                    dev[self.zone[i]] = dev.get(self.zone[i], 0) + self.level[i]
            towns[s["id"]] = {"population": len(people), "popularity": s["popularity"], "mood": s.get("mood"),
                              "employment": s.get("employment"), "zoned_cells": len(self.cells_of[idx]),
                              "built_levels": dict(sorted(dev.items())),
                              "demand": {k: v for k, v in sorted(s.get("demand", {}).items()) if v > 0},
                              "unmet_needs": dict(sorted(unmet[idx].items())) if unmet else {},
                              "shortages": s.get("shortages", []),
                              "produced": {k: round(v, 1) for k, v in sorted(s.get("produced", {}).items())},
                              "consumed": {k: round(v, 1) for k, v in sorted(s.get("consumed", {}).items())}}
        cong = sorted(((v / CAPACITY[self.roads.kind[i]], i) for i, v in self.load.items() if self.roads.kind[i]),
                      reverse=True)[:3]
        stock = {}
        for m, st in sorted(self.stock.items()):
            for k, v in st.items():
                stock[k] = round(stock.get(k, 0.0) + v, 1)
        self.day_log.append({
            "day": day, "population": len(self.residents), "towns": towns, "stockpile": stock,
            "road_cells": sum(1 for k in self.roads.kind if k),
            "road_cells_by_kind": {n: sum(1 for k in self.roads.kind if k == v) for n, v in
                                   (("street", STREET), ("arterial", ARTERIAL), ("highway", HIGHWAY))},
            "top_congestion": [{"xz": [round(c, 1) for c in self.xz(i)], "ratio": round(r, 2)} for r, i in cong],
            "actions": [{k: a[k] for k in ("agent", "choice", "source")} for a in actions],
            "events": [e for e in self.events if e["day"] == day][:40],
        })
