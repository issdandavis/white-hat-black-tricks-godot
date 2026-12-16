"""City agent roles: site scouts, the highway department, street layout, mayors (zoning) and the road
engineer. Zoning follows Cities: Skylines rules of thumb: zone only within one cell (32 m ~ 4 x 8 m tiles)
of a street or arterial, never along a highway; density levels 1-3; RCI-style demand."""
import math

from . import profiles as P
from .grid import bfs_distance, clamp
from .roads import STREET, ARTERIAL, HIGHWAY, KIND_NAME

MAX_SLOPE_ZONE = 0.22


# ------------------------------------------------------------------------------------------ helpers
def buildable(R, i):
    return R.water[i] == 0 and R.slope[i] <= MAX_SLOPE_ZONE and R.roads.kind[i] == 0 and R.zone[i] is None and i not in R.branch_cells


def cdist(R, a, b):
    W = R.W
    return math.hypot(a % W - b % W, a // W - b // W)


def disc(R, centre, radius):
    W, H = R.W, R.H
    c0, r0 = centre % W, centre // W
    rr = int(math.ceil(radius))
    out = []
    for r in range(max(0, r0 - rr), min(H, r0 + rr + 1)):
        for c in range(max(0, c0 - rr), min(W, c0 + rr + 1)):
            if (c - c0) ** 2 + (r - r0) ** 2 <= radius * radius:
                out.append(r * W + c)
    return out


def mean_over(R, arr, centre, radius):
    cells = disc(R, centre, radius)
    return sum(arr[i] for i in cells) / max(1, len(cells))


# ------------------------------------------------------------------------------------------ site scouts
def _site_features(R):
    if getattr(R, "_feat", None):
        return R._feat
    W, H = R.W, R.H
    n = W * H
    dc = bfs_distance(W, H, [i for i in range(n) if R.ocean[i]], neigh=R.neigh)
    big = [i for i in range(n) if R.water[i] == 3]
    dr = bfs_distance(W, H, big, neigh=R.neigh)
    anyw = [i for i in range(n) if R.water[i] in (3, 4)]
    dw = bfs_distance(W, H, anyw, neigh=R.neigh)
    mouths = []
    for i in big:
        if any(R.ocean[j] for j, _d in R.neigh.n8[i]):
            mouths.append((i, R.acc[i]))
    R._feat = {"d_coast": dc, "d_river": dr, "d_water": dw, "mouths": mouths,
               "max_mouth": max([a for _i, a in mouths], default=1.0)}
    return R._feat


def site_score(R, prof, i, placed, relax=0):
    """Kind-specific site suitability (higher is better); None = not allowed."""
    if R.water[i] or R.ocean[i]:
        return None
    f = _site_features(R)
    W = R.W
    span = float(max(R.W, R.H))
    flat = 1.0 - clamp(mean_over(R, R.slope, i, 2.5) / 0.18, 0.0, 1.0)
    h = R.h[i]
    dists = {p["id"]: cdist(R, i, p["cell"]) / span for p in placed}
    near = min(dists.values()) if dists else 1.0
    if near < (0.16 if prof["tier"] == "satellite" else 0.11):
        return None
    k = prof["kind"]
    pen = [0.0]

    def bad(hard=False):
        """A broken rule rejects the site, unless relaxed (relax 1: soft rules, relax 2: all) -> a penalty."""
        if relax >= (2 if hard else 1):
            pen[0] -= 2.0
            return False
        return True
    # every town needs room: enough dry, gentle ground near its centre for the founders' blocks
    room = sum(1 for j in disc(R, i, 4) if not R.water[j] and not R.ocean[j] and R.slope[j] <= MAX_SLOPE_ZONE)
    if room < 14 and bad(hard=True):
        return None
    v = _kind_score(R, prof, k, i, f, span, flat, h, dists, near, bad)
    if v is None:
        return None
    return v + pen[0] + 0.4 * clamp(room / 40.0, 0.0, 1.0)


def _kind_score(R, prof, k, i, f, span, flat, h, dists, near, bad):
    if k == "college_town":
        if (not (1 <= f["d_coast"][i] <= 3)) and bad():
            return None
        near_m = [a for j, a in f["mouths"] if cdist(R, i, j) <= 5.0]
        mouth = (max(near_m) / f["max_mouth"]) if near_m else 0.0
        bay = sum(1 for j in disc(R, i, 6) if R.ocean[j]) / max(1, len(disc(R, i, 6)))
        shelter = 1.0 - abs(bay - 0.35) * 2.0
        return 3.0 * mouth + 1.0 * shelter + 1.2 * flat - h / 60.0
    if k == "big_city":
        dh = dists.get("harbor_end", 0.3)
        if (f["d_coast"][i] < 0.12 * span or f["d_river"][i] > 3) and bad():
            return None
        near = [R.acc[j] for j in disc(R, i, 3) if R.water[j] == 3]
        river = math.log(max(near, default=1.0)) / math.log(max(2.0, f["max_mouth"]))
        want = 1.0 - clamp(abs(dh - 0.26) / 0.12, 0.0, 1.0)
        return 2.0 * river + 1.5 * want + 2.0 * flat - h / 150.0
    if k == "crossroads":
        if (f["d_coast"][i] < 0.15 * span) and bad():
            return None
        dry = clamp(f["d_water"][i] / 3.0, 0.0, 1.0)
        dh, ds = dists.get("harbor_end", 0.4), dists.get("spirewater", 0.4)
        mid = 1.0 - clamp(abs(dh - 0.42) / 0.2, 0.0, 1.0)
        return 1.2 * dry + 1.5 * mid + 2.0 * flat + 0.6 * clamp(ds / 0.3, 0.0, 1.0) - h / 400.0
    if k == "river_highway_town":
        if flat < 0.3 and bad(hard=True):
            return None
        if (f["d_water"][i] > 2 or f["d_coast"][i] < 0.22 * span) and bad():
            return None
        far = clamp(min(dists.get("harbor_end", 1), dists.get("spirewater", 1)) / 0.45, 0.0, 1.0)
        acc = clamp(math.log10(max(1.0, R.acc[i])) / 3.0, 0.0, 1.0)
        midh = 1.0 - clamp(abs(h - 140.0) / 200.0, 0.0, 1.0)
        return 2.0 * far + 1.0 * acc + 2.0 * flat + 0.8 * midh
    if k == "logging_town":
        if flat < 0.2 and bad(hard=True):
            return None
        if f["d_coast"][i] < 0.3 * span and bad():
            return None
        forest = mean_over(R, R.forest, i, 5)
        far = clamp(near / 0.25, 0.0, 1.0)
        elev = 1.0 - clamp(abs(h - 260.0) / 250.0, 0.0, 1.0)
        return 3.0 * forest + 1.0 * far + 2.0 * flat + 0.8 * elev
    if k == "fishing_hamlet":
        wet = 1.0 - clamp(min(f["d_coast"][i], f["d_river"][i]) / 3.0, 0.0, 1.0)
        if (wet <= 0) and bad():
            return None
        dh = dists.get("harbor_end", 0.3)
        want = 1.0 - clamp(abs(dh - 0.22) / 0.12, 0.0, 1.0)
        return 2.0 * wet + 1.5 * want + 1.0 * flat - h / 80.0
    return flat


def scout_options(R, prof, placed, k=5):
    W, H = R.W, R.H
    stride = 2 if W * H > 4000 else 1
    cand = []
    margin = max(2, int(prof["radius_cells"] * 0.5))
    for r in range(margin, H - margin, stride):
        for c in range(margin, W - margin, stride):
            i = r * W + c
            s = site_score(R, prof, i, placed)
            if s is not None:
                cand.append((s, i))
    for relax in (1, 2):   # nothing fits: soft rules, then all rules, become penalties
        if cand:
            break
        for r in range(margin, H - margin, stride):
            for c in range(margin, W - margin, stride):
                i = r * W + c
                s = site_score(R, prof, i, placed, relax=relax)
                if s is not None:
                    cand.append((s, i))
    cand.sort(key=lambda t: (-t[0], t[1]))
    picks = []
    sep = max(3.0, prof["radius_cells"] * 0.8)
    for s, i in cand:
        if all(cdist(R, i, j) >= sep for _s, j in picks):
            picks.append((s, i))
        if len(picks) >= k:
            break
    opts = []
    for s, i in picks:
        x, z = R.xz(i)
        opts.append({"id": f"site_{i}", "cell": i, "score": round(s, 4),
                     "summary": f"({x:.0f},{z:.0f}) elev {R.h[i]:.0f} m, slope {R.slope[i]:.2f}, "
                                f"forest {R.forest[i]:.2f}, near water {R.water[i] or _site_features(R)['d_water'][i]}"})
    return opts


def found_settlements(R, profs, policy, log):
    placed = []
    for prof in profs:
        opts = scout_options(R, prof, placed)
        if not opts:
            raise RuntimeError(f"no site for {prof['name']}")
        d = policy.choose(f"site_scout:{prof['id']}", {"day": 0, "settlement": prof["name"], "kind": prof["kind"],
                                                       "role": prof["role"]}, opts)
        cell = [o for o in opts if o["id"] == d["choice"]][0]["cell"]
        log.append({"day": 0, "agent": f"site_scout:{prof['id']}", "role": "site_scout", "choice": d["choice"],
                    "source": d["source"], "reason": d["reason"]})
        s = dict(prof)
        s.update(cell=cell, idx=len(placed), popularity=60.0, radius=float(prof["radius_cells"]),
                 demand={}, unmet={}, frontier=0, produced={}, consumed={}, history=[])
        placed.append(s)
    R.settlements = placed


# ------------------------------------------------------------------------------------------ highways
def lay_highways(R, policy, log):
    S = R.settlements
    net = R.roads
    by_id = {s["id"]: s for s in S}
    cores = [s for s in S if s["tier"] == "core"]
    if len(cores) >= 2:
        p = net.route(cores[0]["cell"], [cores[1]["cell"]], HIGHWAY)
        if p:
            net.add_path(p, HIGHWAY)
            R.links.append({"from": cores[0]["id"], "to": cores[1]["id"], "kind": "highway", "cells": p,
                            "name": "Route 9"})
    route_no = 10
    for s in S:
        if s["tier"] == "core":
            continue
        opts = []
        tgt = by_id.get(s["link_to"])
        if tgt is not None and (tgt["tier"] == "core" or any(l["to"] == tgt["id"] or l["from"] == tgt["id"] for l in R.links)):
            p = net.route(s["cell"], [tgt["cell"]], HIGHWAY)
            if p:
                opts.append({"id": f"direct_{tgt['id']}", "path": p, "to": tgt["id"],
                             "summary": f"new highway straight to {tgt['name']} ({len(p)} cells)"})
        hw = [i for i, k in enumerate(net.kind) if k == HIGHWAY]
        if hw:
            p = net.route(s["cell"], hw, HIGHWAY)
            if p:
                joined = _nearest_settlement(R, p[-1], exclude=s["id"])
                opts.append({"id": "join_nearest", "path": p, "to": joined["id"],
                             "summary": f"join the nearest highway ({len(p)} cells), near {joined['name']}"})
        if not opts:
            log.append({"day": 0, "agent": "highway_dept", "role": "highway_dept", "choice": "none",
                        "source": "rule", "reason": f"{s['name']} cannot be reached"})
            continue
        costs = [net.path_cost(o["path"], HIGHWAY) for o in opts]
        lo = min(costs)
        for o, c in zip(opts, costs):
            o["score"] = round((lo + 1.0) / (c + 1.0), 4)
            o["summary"] += f", cost {c / 1000.0:.1f}k"
        d = policy.choose(f"highway_dept:{s['id']}", {"day": 0, "settlement": s["name"], "kind": s["kind"]},
                          [{k: v for k, v in o.items() if k != "path"} for o in opts])
        o = [o for o in opts if o["id"] == d["choice"]][0]
        net.add_path(o["path"], HIGHWAY)
        R.links.append({"from": s["id"], "to": o["to"], "kind": "highway", "cells": o["path"],
                        "name": f"Route {route_no}"})
        route_no += 1
        log.append({"day": 0, "agent": f"highway_dept:{s['id']}", "role": "highway_dept", "choice": d["choice"],
                    "source": d["source"], "reason": d["reason"]})
    # the crossroads also gets the interstate to the outside world (that is what makes it a crossroads)
    for s in S:
        if s["kind"] == "crossroads":
            W, H = R.W, R.H
            edge = [i for i in range(W * H) if (i // W == 0 or i % W in (0, W - 1)) and not R.water[i]]
            p = net.route(s["cell"], edge, HIGHWAY)
            if p:
                net.add_path(p, HIGHWAY)
                R.links.append({"from": s["id"], "to": "outside", "kind": "interstate", "cells": p,
                                "name": "Interstate 5X (to the outside world)"})


def _nearest_settlement(R, cell, exclude=None):
    """Nearest *linked* settlement (a core, or one that already has a highway link) other than `exclude`."""
    linked = {l["from"] for l in R.links} | {l["to"] for l in R.links}
    pool = [s for s in R.settlements if s["id"] != exclude and (s["tier"] == "core" or s["id"] in linked)]
    return min(pool or R.settlements, key=lambda s: (cdist(R, cell, s["cell"]), s["idx"]))


# ------------------------------------------------------------------------------------------ street layout
def _hw_dir(R, s):
    W = R.W
    cells = [i for i in disc(R, s["cell"], s["radius"]) if R.roads.via_highway[i]]
    if len(cells) >= 2:
        a = min(cells, key=lambda i: (i % W, i // W))
        b = max(cells, key=lambda i: (i % W, i // W))
        dx, dy = b % W - a % W, b // W - a // W
        ln = math.hypot(dx, dy) or 1.0
        return dx / ln, dy / ln
    return 1.0, 0.0


def _line(R, start, dx, dy, length, kind, allow_bridge=False):
    """Lay a straight road from start in direction (dx,dy); stops at ocean/lake/steep ground."""
    W, H = R.W, R.H
    c0, r0 = start % W, start // W
    prev = start
    laid = [start]
    for k in range(1, int(length) + 1):
        c, r = int(round(c0 + dx * k)), int(round(r0 + dy * k))
        if not (0 <= c < W and 0 <= r < H):
            break
        i = r * W + c
        if i == prev:
            continue
        w = R.water[i]
        if w in (1, 2) or (w == 3 and not allow_bridge) or R.slope[i] > 0.35:
            break
        R.roads.add_edge(prev, i, kind)
        laid.append(i)
        prev = i
    return laid


LAYOUT_FIT = {
    "grid": lambda flat, hw: 0.6 + 1.0 * flat,
    "radial": lambda flat, hw: 0.8 + 0.4 * flat,
    "organic": lambda flat, hw: 1.3 - 0.6 * flat,
    "strip": lambda flat, hw: 0.6 + 1.0 * hw,
    "main_street": lambda flat, hw: 0.7 + 0.8 * hw + 0.2 * flat,
}
LAYOUT_TEXT = {"grid": "a street grid (flat ground)", "radial": "spokes from a central square",
               "organic": "streets that follow the hills", "strip": "a highway strip with short side streets",
               "main_street": "one Main Street along the highway with cross streets"}


def lay_streets(R, policy, log):
    for s in R.settlements:
        flat = 1.0 - clamp(mean_over(R, R.slope, s["cell"], s["radius"]) / 0.15, 0.0, 1.0)
        hw = 1.0 if any(R.roads.via_highway[i] for i in disc(R, s["cell"], 2.5)) else 0.0
        opts = [{"id": l, "summary": LAYOUT_TEXT[l], "score": round(LAYOUT_FIT[l](flat, hw) + (0.3 if n == 0 else 0), 4)}
                for n, l in enumerate(s["layout"])]
        cp = getattr(R, "cprofile", None)
        if cp is not None:
            arch, preset = cp.preset_for(s["kind"])
            if preset is not None:
                from .presets import PRESET_TEXT
                opts.append({"id": f"olympic_{arch}", "summary": PRESET_TEXT.get(arch, arch), "score": 1.9})
        d = policy.choose(f"street_layout:{s['id']}", {"day": 0, "settlement": s["name"], "flatness": round(flat, 2),
                                                        "on_highway": bool(hw)}, opts)
        s["layout_style"] = d["choice"]
        log.append({"day": 0, "agent": f"street_layout:{s['id']}", "role": "street_layout", "choice": d["choice"],
                    "source": d["source"], "reason": d["reason"]})
        apply_layout(R, s, d["choice"])
        front = sum(1 for i in disc(R, s["cell"], s["radius"]) if buildable(R, i) and frontage(R, i))
        if front < 8 and d["choice"] != "organic":
            apply_layout(R, s, "organic")       # rough ground: let streets follow the hills too
            s["layout_style"] = d["choice"] + "+organic"
        # a highway running through town acts as the main street (GTA's Route 1 through Paleto Bay)
        town = [i for i in disc(R, s["cell"], s["radius"] * 0.6) if R.roads.kind[i] == HIGHWAY]
        if town:
            R.roads.set_kind(town, ARTERIAL)


def apply_layout(R, s, style):
    if style.startswith("olympic_"):
        from .presets import apply_preset
        arch = style[len("olympic_"):]
        apply_preset(R, s, arch, R.cprofile.towns.get(arch))
        if R.roads.kind[s["cell"]] == 0:
            hw = [i for i, k in enumerate(R.roads.kind) if k]
            p = R.roads.route(s["cell"], hw, ARTERIAL) if hw else None
            if p:
                R.roads.add_path(p, ARTERIAL)
        return
    c = s["cell"]
    rad = s["radius"]
    W = R.W
    hx, hy = _hw_dir(R, s)
    px, py = -hy, hx
    if style == "grid":
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            _line(R, c, dx, dy, rad, ARTERIAL, allow_bridge=True)
        sp = 3
        for k in range(-int(rad * 0.6), int(rad * 0.6) + 1, sp):
            if k == 0:
                continue
            for base, d in (((c % W) + k, (0, 1)), ((c // W) + k, (1, 0))):
                if d == (0, 1):
                    st = (c // W) * W + max(0, min(W - 1, base))
                else:
                    st = max(0, min(R.H - 1, base)) * W + c % W
                if R.water[st] == 0:
                    _line(R, st, d[0], d[1], rad * 0.6, STREET)
                    _line(R, st, -d[0], -d[1], rad * 0.6, STREET)
    elif style == "radial":
        for a in range(8):
            ang = a * math.pi / 4
            _line(R, c, math.cos(ang), math.sin(ang), rad, ARTERIAL if a % 2 == 0 else STREET, allow_bridge=True)
        ring = []
        for a in range(24):
            ang = a * 2 * math.pi / 24
            cc, rr = int(round(c % W + math.cos(ang) * rad * 0.5)), int(round(c // W + math.sin(ang) * rad * 0.5))
            if 0 <= cc < W and 0 <= rr < R.H:
                ring.append(rr * W + cc)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if R.water[a] == 0 and R.water[b] == 0:
                p = R.roads.route(a, [b], STREET, max_cost=R.cell * 20)
                if p:
                    R.roads.add_path(p, STREET)
    elif style == "organic":
        ends = []
        for a in range(5):
            ang = a * 2 * math.pi / 5 + 0.4
            cc = int(round(c % W + math.cos(ang) * rad * 0.8))
            rr = int(round(c // W + math.sin(ang) * rad * 0.8))
            if 0 <= cc < W and 0 <= rr < R.H and R.water[rr * W + cc] == 0:
                p = R.roads.route(c, [rr * W + cc], ARTERIAL if a < 2 else STREET, max_cost=R.cell * rad * 6)
                if p:
                    R.roads.add_path(p, ARTERIAL if a < 2 else STREET)
                    ends.append(p[len(p) // 2])
        for a, b in zip(ends, ends[1:]):
            p = R.roads.route(a, [b], STREET, max_cost=R.cell * rad * 4)
            if p:
                R.roads.add_path(p, STREET)
    elif style in ("strip", "main_street"):
        main = _line(R, c, hx, hy, rad, ARTERIAL, allow_bridge=True) + _line(R, c, -hx, -hy, rad, ARTERIAL, allow_bridge=True)
        step = 2 if style == "strip" else 3
        ln = 2 if style == "strip" else 3
        for k, cell in enumerate(sorted(set(main))):
            if k % step == 0:
                _line(R, cell, px, py, ln, STREET)
                _line(R, cell, -px, -py, ln, STREET)
        if style == "main_street":
            back = int(round(c % W + px * 2)), int(round(c // W + py * 2))
            if 0 <= back[0] < W and 0 <= back[1] < R.H:
                b = back[1] * W + back[0]
                if R.water[b] == 0:
                    _line(R, b, hx, hy, rad * 0.7, STREET)
                    _line(R, b, -hx, -hy, rad * 0.7, STREET)
    if R.roads.kind[c] == 0:      # make sure the centre is on the network
        hw = [i for i, k in enumerate(R.roads.kind) if k]
        if hw:
            p = R.roads.route(c, hw, ARTERIAL)
            if p:
                R.roads.add_path(p, ARTERIAL)


# ------------------------------------------------------------------------------------------ zoning
def frontage(R, i):
    """Zoning needs a street/arterial within one cell (no zoning along highways)."""
    best = 0
    for j, _d in R.neigh.n8[i]:
        k = R.roads.kind[j]
        if k in (STREET, ARTERIAL) and k > best:
            best = k
    return best


def count_near(R, i, rad, pred):
    return sum(1 for j in disc(R, i, rad) if pred(j))


def suitability(R, s, kind, i):
    """Higher = better spot for this zone kind in settlement s; None = not allowed."""
    fr = frontage(R, i)
    if not fr:
        return None
    d = cdist(R, i, s["cell"]) / max(1.0, s["radius"])
    if d > 1.0:
        return None
    feat = _site_features(R)
    sl = R.slope[i]
    near_water = feat["d_water"][i] <= 1 or feat["d_coast"][i] <= 1
    zone = R.zone
    base = 1.0 - sl * 4.0
    if kind == "residential":
        v = base + 0.6 * (1 - d) + (0.3 if fr == STREET else 0.0)
        v += 0.1 * count_near(R, i, 3, lambda j: zone[j] == "park")
        v -= 0.25 * count_near(R, i, 2, lambda j: zone[j] == "industrial")
        v -= 0.4 if near_water and feat["d_water"][i] == 0 else 0.0
        return v
    if kind == "commercial":
        load = R.load.get(i, 0.0)
        return base + 1.0 * (1 - d) + (0.6 if fr == ARTERIAL else 0.0) + min(0.5, load / 60.0)
    if kind == "downtown":
        if d > 0.55:
            return None
        return base + 1.8 * (1 - d) + (0.5 if fr == ARTERIAL else 0.0) + 0.1 * count_near(R, i, 1, lambda j: zone[j] == "downtown")
    if kind == "industrial":
        hw = 1.0 if any(R.roads.via_highway[j] for j in disc(R, i, 3)) else 0.0
        bad = count_near(R, i, 2, lambda j: zone[j] in ("residential", "campus", "downtown"))
        return base + 0.8 * hw + 0.5 * d - 0.2 * bad - sl * 4.0
    if kind == "harbor":
        if feat["d_coast"][i] > 1 and not (feat["d_river"][i] <= 1):
            return None
        return base + 1.0 + 0.3 * (1 - d) + 0.2 * count_near(R, i, 1, lambda j: zone[j] == "harbor")
    if kind == "campus":
        hill = clamp((R.h[i] - R.h[s["cell"]]) / 25.0, 0.0, 1.0)
        adj = count_near(R, i, 1.5, lambda j: zone[j] == "campus")
        return base + 0.6 * hill + 0.5 * min(adj, 3) + 0.3 * (1 - d)
    if kind == "park":
        return base + (0.6 if near_water else 0.0) + 0.6 * R.forest[i] + 0.1 * count_near(R, i, 2, lambda j: zone[j] == "residential")
    if kind == "farm":
        if sl > 0.08:
            return None
        return 1.2 - sl * 6.0 + 0.6 * (1.0 if feat["d_water"][i] <= 4 else 0.0) + 0.5 * d
    if kind == "logging":
        f = mean_over(R, R.forest, i, 2)
        if f < 0.25:
            return None
        return base + 2.0 * f + 0.3 * d
    if kind == "roadside":
        hw = any(R.roads.via_highway[j] for j, _d in R.neigh.n8[i])
        if not hw:
            return None
        return base + 1.5 + 0.5 * (1 - d)
    if kind == "rodeo":
        if R.zone_total.get("rodeo", 0) >= 6 or sl > 0.08:
            return None
        return 1.0 - sl * 5 + (0.6 if feat["d_water"][i] <= 2 else 0.0) + 0.8 * min(3, count_near(R, i, 1.5, lambda j: zone[j] == "rodeo"))
    if kind == "civic":
        res = count_near(R, i, 4, lambda j: zone[j] == "residential")
        civ = count_near(R, i, 6, lambda j: zone[j] == "civic")
        return base + 0.6 * (1 - d) + 0.1 * res - 0.6 * civ
    return None


def zone_candidates(R, s, kind, k=3):
    cells = [i for i in disc(R, s["cell"], s["radius"]) if buildable(R, i)]
    scored = []
    for i in cells:
        v = suitability(R, s, kind, i)
        if v is not None:
            scored.append((v, i))
    scored.sort(key=lambda t: (-t[0], t[1]))
    blocks, taken = [], set()
    for v, i in scored:
        if i in taken:
            continue
        block = [i]
        for j, _d in R.neigh.n8[i]:
            if len(block) >= 3:
                break
            if j not in taken and buildable(R, j) and suitability(R, s, kind, j) is not None:
                block.append(j)
        for b in block:
            taken.add(b)
            for j, _d in R.neigh.n8[b]:
                taken.add(j)
        blocks.append((v, block))
        if len(blocks) >= k:
            break
    return blocks, len(scored)


def zone_block(R, s, kind, cells, day):
    for i in cells:
        R.zone[i] = kind
        R.level[i] = 0
        R.owner[i] = s["idx"]
        R.zoned_day[i] = day
        R.zone_total[kind] = R.zone_total.get(kind, 0) + 1
        R.cells_of[s["idx"]].append(i)


def develop(R, i):
    """One building level, paid from the market stockpile (Stronghold: builders need wood and stone)."""
    st = R.market_stock(R.owner[i])
    if any(st.get(r, 0.0) < c for r, c in P.BUILD_COST.items()):
        return False
    for r, c in P.BUILD_COST.items():
        st[r] -= c
    R.level[i] += 1
    return True


def kind_cells(R, s, kind, developed=True):
    return [i for i in R.cells_of[s["idx"]] if R.zone[i] == kind and (R.level[i] > 0 or not developed)]
