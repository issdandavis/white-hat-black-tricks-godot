"""Terrain: seeded base heightmap + terrain agent roles (ridge shaper, rain eroder, lake keeper,
river carver, forest warden). Hydrology uses Priority-Flood depression filling (Barnes et al. 2014),
D8 steepest-descent flow directions and flow accumulation; erosion is a particle (droplet) model in the
style of H. T. Beyer's 2015 thesis. All randomness comes from per-subsystem seeded streams."""
import heapq
import math

from .grid import ValueNoise, sub_rng, smoothstep, clamp

OCEAN, LAKE, RIVER, STREAM = 1, 2, 3, 4

RIDGE_OPTIONS = [("gentle", 0.7, "rolling foothills, peak about 500 m"),
                 ("cascade", 1.0, "Cascade-style ridges, peak about 800 m"),
                 ("alpine", 1.35, "sharp alpine wall, peak over 1000 m")]
EROSION_OPTIONS = [("light", 0.5, "few gullies, crisp ridges"),
                   ("medium", 1.0, "carved gullies, softer hills"),
                   ("heavy", 1.6, "deep gullies and alluvial fans")]
LAKE_OPTIONS = [("few", 2.5, 4.0, "only big deep basins stay lakes"),
                ("some", 1.5, 2.5, "medium basins become lakes"),
                ("many", 0.8, 1.2, "most closed basins become lakes and ponds")]
RIVER_OPTIONS = [("sparse", 0.009, "one main river, few creeks"),
                 ("normal", 0.005, "main river plus creeks in most valleys"),
                 ("dense", 0.003, "creeks everywhere, many bridges needed")]
FOREST_OPTIONS = [("sparse", 0.7, "open valleys, scattered woods"),
                  ("normal", 1.0, "PNW woods on slopes and valley floors"),
                  ("old_growth", 1.3, "dense old-growth forest, great for logging")]
RIDGE_PREF, EROSION_PREF, LAKE_PREF, RIVER_PREF, FOREST_PREF = "cascade", "medium", "some", "normal", "normal"


def _opts(table, pref, extra=None):
    out = []
    for row in table:
        oid, summary = row[0], row[-1]
        out.append({"id": oid, "summary": summary, "score": 1.0 if oid == pref else 0.5})
    if extra and extra in [o["id"] for o in out]:
        pass
    return out


def build_base(R):
    """Base fields: coastline with a harbor bay to the south, mountains inland, a main valley to the bay."""
    W, H = R.W, R.H
    rng = sub_rng(R.seed, "base")
    nz = ValueNoise(rng)
    bay_u = 0.35 + 0.3 * rng.random()
    src_u = 0.2 + 0.6 * rng.random()
    mtn_u = 0.12 if rng.random() < 0.5 else 0.88
    R.meta_terrain = {"bay_u": round(bay_u, 4), "valley_head_u": round(src_u, 4), "mountain_flank_u": mtn_u}
    coast_v = []
    for c in range(W):
        u = (c + 0.5) / W
        cv = 0.80 + 0.10 * (nz.fbm(u * 3.0, 7.7, 3) - 0.5)
        cv -= 0.075 * math.exp(-((u - bay_u) / 0.06) ** 2)
        coast_v.append(cv)
    R.coast_v = coast_v
    cvb = coast_v[min(W - 1, int(bay_u * W))]
    n = W * H
    land, mountain, valley, ocean_elev = [0.0] * n, [0.0] * n, [0.0] * n, [None] * n
    span_m = H * R.cell
    amp = 820.0 * clamp(span_m / 5000.0, 0.35, 1.3)     # keep slopes plausible on small test maps
    for r in range(H):
        v = (r + 0.5) / H
        t = clamp(v / max(cvb, 1e-6), 0.0, 1.0)
        line_u = src_u + (bay_u - src_u) * smoothstep(0.0, 1.0, t) + 0.10 * (nz.fbm(v * 2.5, 3.3, 3) - 0.5)
        for c in range(W):
            i = r * W + c
            u = (c + 0.5) / W
            cv = coast_v[c]
            if v > cv:
                dist_m = (v - cv) * span_m
                ocean_elev[i] = -4.0 - min(60.0, dist_m * 0.05) + 2.0 * (nz.noise(u * 20, v * 20) - 0.5)
                continue
            inland = (cv - v) / cv
            wu = u + 0.04 * (nz.noise(u * 6.0 + 40.0, v * 6.0) - 0.5)
            wv = v + 0.04 * (nz.noise(u * 6.0, v * 6.0 + 40.0) - 0.5)
            land[i] = (3.0 + inland * 90.0 + (nz.fbm(wu * 5.0, wv * 5.0, 4) - 0.5) * 40.0 * (0.3 + inland)
                       + (nz.fbm(wu * 13.0 + 7.0, wv * 13.0, 3) - 0.5) * 22.0 * smoothstep(0.02, 0.2, inland))
            flank = 0.55 + 0.45 * smoothstep(0.0, 1.0, 1.0 - abs(u - mtn_u) * 1.4)
            mask = smoothstep(0.30, 0.92, inland) * flank
            mountain[i] = nz.ridged(wu * 3.0 + 11.0, wv * 3.0 + 3.0, 4, gain=0.45) * mask * amp
            d = abs(u - line_u)
            valley[i] = math.exp(-(d / 0.085) ** 2) * (1.0 - 0.5 * smoothstep(0.85, 1.0, inland))
    R.base = {"land": land, "mountain": mountain, "valley": valley, "ocean_elev": ocean_elev}


def compose(R, ridge_mult):
    b = R.base
    W, H = R.W, R.H
    h = [0.0] * (W * H)
    for i in range(W * H):
        oe = b["ocean_elev"][i]
        if oe is not None:
            h[i] = oe
            continue
        e = b["land"][i] + b["mountain"][i] * ridge_mult
        inland = e / 900.0
        floor = 2.0 + min(1.0, inland) * 45.0
        vf = b["valley"][i] * 0.85
        e = e * (1.0 - vf) + floor * vf
        h[i] = max(0.8, e)
    R.h = h
    R.ocean = [b["ocean_elev"][i] is not None for i in range(W * H)]


def erode(R, strength):
    """Particle hydraulic erosion (droplets), heights normalised by cell size so slopes are dimensionless."""
    W, H, cell = R.W, R.H, R.cell
    rng = sub_rng(R.seed, "erosion")
    hn = [x / cell for x in R.h]
    land_idx = [i for i in range(W * H) if not R.ocean[i] and R.h[i] > 2.0]
    if not land_idx:
        return 0
    drops = int(len(land_idx) * 0.9 * strength)
    inertia, cap_k, min_slope, dep_k, ero_k, evap, grav, life = 0.05, 4.0, 0.01, 0.3, 0.3, 0.02, 4.0, 30
    max_step = 0.6 / cell
    moved = 0.0

    def hgt(x, y):
        ci, ri = int(x), int(y)
        fx, fy = x - ci, y - ri
        i = ri * W + ci
        a, b2, c2, d = hn[i], hn[i + 1], hn[i + W], hn[i + W + 1]
        gx = (b2 - a) * (1 - fy) + (d - c2) * fy
        gy = (c2 - a) * (1 - fx) + (d - b2) * fx
        return a * (1 - fx) * (1 - fy) + b2 * fx * (1 - fy) + c2 * (1 - fx) * fy + d * fx * fy, gx, gy

    def add(x, y, amt):
        ci, ri = int(x), int(y)
        fx, fy = x - ci, y - ri
        i = ri * W + ci
        hn[i] += amt * (1 - fx) * (1 - fy)
        hn[i + 1] += amt * fx * (1 - fy)
        hn[i + W] += amt * (1 - fx) * fy
        hn[i + W + 1] += amt * fx * fy

    for _ in range(drops):
        s = land_idx[rng.randrange(len(land_idx))]
        x = (s % W) + rng.random() * 0.98
        y = (s // W) + rng.random() * 0.98
        if x >= W - 1 or y >= H - 1:
            continue
        dx = dy = 0.0
        speed, water, sed = 1.0, 1.0, 0.0
        for _step in range(life):
            hh, gx, gy = hgt(x, y)
            dx = dx * inertia - gx * (1 - inertia)
            dy = dy * inertia - gy * (1 - inertia)
            ln = math.hypot(dx, dy)
            if ln < 1e-9:
                break
            dx, dy = dx / ln, dy / ln
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx >= W - 1 or ny >= H - 1:
                break
            nh = hgt(nx, ny)[0]
            dh = nh - hh
            cap = max(-dh, min_slope) * speed * water * cap_k
            if sed > cap or dh > 0:
                amt = min(dh, sed) if dh > 0 else (sed - cap) * dep_k
                sed -= amt
                add(x, y, amt)
            else:
                amt = min((cap - sed) * ero_k, -dh, max_step)
                add(x, y, -amt)
                sed += amt
                moved += amt
            speed = math.sqrt(max(0.0, speed * speed - dh * grav))
            water *= (1 - evap)
            x, y = nx, ny
            if R.ocean[int(y) * W + int(x)]:
                break
    for i in range(W * H):
        if not R.ocean[i]:
            R.h[i] = max(0.5, hn[i] * cell)
    return round(moved * cell, 1)


def priority_flood(R, eps=0.01):
    """Barnes et al. Priority-Flood + epsilon: returns filled heights that drain to the ocean or map edge."""
    W, H = R.W, R.H
    n = W * H
    filled = [0.0] * n
    seen = [False] * n
    pq = []
    for i in range(n):
        if R.ocean[i] or R.neigh.on_edge(i):
            seen[i] = True
            filled[i] = R.h[i]
            pq.append((R.h[i], i))
    heapq.heapify(pq)
    while pq:
        z, i = heapq.heappop(pq)
        for j, _d in R.neigh.n8[i]:
            if not seen[j]:
                seen[j] = True
                fz = max(R.h[j], z + eps)
                filled[j] = fz
                heapq.heappush(pq, (fz, j))
    return filled


def keep_lakes(R, filled, min_depth, min_cells):
    """Closed basins deeper than min_depth and at least min_cells big become lakes; the rest are filled in."""
    W, H = R.W, R.H
    n = W * H
    wet = [(not R.ocean[i]) and filled[i] - R.h[i] > 0.05 for i in range(n)]
    comp = [-1] * n
    lakes = []
    for s in range(n):
        if not wet[s] or comp[s] >= 0:
            continue
        stack, cells = [s], []
        comp[s] = len(lakes)
        while stack:
            i = stack.pop()
            cells.append(i)
            for j, _d in R.neigh.n8[i]:
                if wet[j] and comp[j] < 0:
                    comp[j] = len(lakes)
                    stack.append(j)
        depth = max(filled[i] - R.h[i] for i in cells)
        lakes.append({"cells": cells, "depth": depth})
    R.lake = [False] * n
    R.lake_level = {}
    kept = []
    for lk in lakes:
        if lk["depth"] >= min_depth and len(lk["cells"]) >= min_cells:
            level = max(filled[i] for i in lk["cells"])
            for i in lk["cells"]:
                R.lake[i] = True
                R.lake_level[i] = level
            kept.append({"cells": sorted(lk["cells"]), "level": round(level, 2), "depth": round(lk["depth"], 2)})
        else:
            for i in lk["cells"]:
                R.h[i] = filled[i]
    return kept


def flow(R, filled):
    """D8 steepest descent on the filled surface + rain-weighted flow accumulation."""
    W, H = R.W, R.H
    n = W * H
    down = [-1] * n
    for i in range(n):
        if R.ocean[i]:
            continue
        best, bj = 0.0, -1
        fi = filled[i]
        for j, d in R.neigh.n8[i]:
            s = (fi - filled[j]) / d
            if s > best:
                best, bj = s, j
        down[i] = bj
    order = sorted(range(n), key=lambda i: (-filled[i], i))
    acc = [0.0] * n
    for i in order:
        if R.ocean[i]:
            continue
        acc[i] += 1.0 + max(0.0, R.h[i]) / 300.0
        j = down[i]
        if j >= 0:
            acc[j] += acc[i]
    R.down, R.acc, R.flow_order = down, acc, order


def carve_rivers(R, frac):
    n = R.W * R.H
    land_cells = sum(1 for i in range(n) if not R.ocean[i])
    ts = max(10.0, land_cells * frac)
    tr = ts * 6.0
    R.t_stream, R.t_river = ts, tr
    water = [0] * n
    for i in range(n):
        if R.ocean[i]:
            water[i] = OCEAN
        elif R.lake[i]:
            water[i] = LAKE
        elif R.acc[i] >= tr:
            water[i] = RIVER
        elif R.acc[i] >= ts:
            water[i] = STREAM
    for i in R.flow_order:
        if water[i] in (RIVER, STREAM):
            depth = min(14.0, 1.0 + 1.6 * math.log2(R.acc[i] / ts + 1.0))
            R.h[i] = max(0.3, R.h[i] - depth)
    for i in R.flow_order:
        if water[i] in (RIVER, STREAM):
            j = R.down[i]
            if j >= 0 and not R.ocean[j] and not R.lake[j]:
                R.h[j] = min(R.h[j], R.h[i] - 0.02)
    for i in range(n):
        if water[i] == RIVER and R.acc[i] >= tr * 4:
            for j, _d in R.neigh.n8[i]:
                if water[j] == 0:
                    R.h[j] = min(R.h[j], (R.h[j] + R.h[i]) / 2.0 + 1.0)
    R.water = water
    R.rivers = trace_rivers(R)


def trace_rivers(R):
    W = R.W
    n = W * R.H
    wet = [R.water[i] in (RIVER, STREAM) for i in range(n)]
    has_up = [False] * n
    for i in range(n):
        if wet[i] and R.down[i] >= 0:
            has_up[R.down[i]] = True
    used = [False] * n
    heads = sorted((i for i in range(n) if wet[i] and not has_up[i]), key=lambda i: (-R.acc[i], i))
    heads.sort(key=lambda i: -R.h[i])
    out = []
    for hd in heads:
        pts, widths, cells = [], [], []
        i, end = hd, "edge"
        while True:
            cells.append(i)
            pts.append(R.xz(i))
            widths.append(river_width(R, i))
            if used[i]:
                end = "river"
                break
            used[i] = True
            j = R.down[i]
            if j < 0:
                end = "edge"
                break
            if R.ocean[j] or R.lake[j]:
                cells.append(j)
                pts.append(R.xz(j))
                widths.append(river_width(R, i))
                end = "ocean" if R.ocean[j] else "lake"
                break
            if not wet[j]:
                end = "dry"
                break
            i = j
        if len(pts) >= 2:
            kind = "river" if max(R.acc[c] for c in cells if not R.ocean[c]) >= R.t_river else "stream"
            length = sum(math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1))
            out.append({"id": f"w{len(out):03d}", "kind": kind, "points": [[round(x, 1), round(z, 1)] for x, z in pts],
                        "widths": [round(w, 1) for w in widths], "ends_in": end, "length_m": round(length, 1),
                        "cells": cells})
    return out


def river_width(R, i):
    a = R.acc[i]
    if a >= R.t_river:
        return clamp(4.0 + 7.0 * math.sqrt(a / R.t_river), 4.0, 70.0)
    return clamp(1.5 + 2.5 * a / R.t_river * 6.0 / 6.0, 1.5, 4.0)


def grow_forest(R, mult):
    W, H = R.W, R.H
    n = W * H
    rng = sub_rng(R.seed, "forest")
    nz = ValueNoise(rng)
    src = [i for i in range(n) if R.water[i] in (LAKE, RIVER, STREAM)]
    from .grid import bfs_distance
    dw = bfs_distance(W, H, src, neigh=R.neigh)
    dens = [0.0] * n
    for i in range(n):
        if R.water[i]:
            continue
        h = R.h[i]
        c, r = i % W, i // W
        moist = math.exp(-min(dw[i], 60) / 7.0)
        suit = smoothstep(4.0, 30.0, h) * (1.0 - smoothstep(700.0, 950.0, h))
        val = R.base["valley"][i] * 0.25
        f = (0.35 + 0.65 * moist + val) * suit * (0.55 + 0.9 * nz.fbm(c / W * 6.0, r / H * 6.0, 4)) * mult
        dens[i] = clamp(f, 0.0, 1.0)
    R.forest = dens


def slope_field(R):
    W, H, cell = R.W, R.H, R.cell
    s = [0.0] * (W * H)
    for i in range(W * H):
        hi = R.h[i]
        m = 0.0
        for j, d in R.neigh.n8[i]:
            g = abs(R.h[j] - hi) / (d * cell)
            if g > m:
                m = g
        s[i] = m
    R.slope = s


def run_terrain_agents(R, policy, log):
    """The five terrain roles act in order; each picks its option through the policy."""
    build_base(R)

    def decide(role, options, ctx):
        d = policy.choose(role, dict(ctx, day=0), options)
        log.append({"day": 0, "agent": role, "role": role, "choice": d["choice"], "source": d["source"],
                    "reason": d["reason"]})
        return d["choice"]

    km = round(R.W * R.cell / 1000.0, 2)
    pick = decide("ridge_shaper", _opts(RIDGE_OPTIONS, RIDGE_PREF), {"map_km": km})
    mult = dict((o[0], o[1]) for o in RIDGE_OPTIONS)[pick]
    compose(R, mult)
    peak = max(R.h)
    pick_e = decide("rain_eroder", _opts(EROSION_OPTIONS, EROSION_PREF), {"peak_m": round(peak, 1), "map_km": km})
    moved = erode(R, dict((o[0], o[1]) for o in EROSION_OPTIONS)[pick_e])
    filled = priority_flood(R)
    basins = sum(1 for i in range(R.W * R.H) if not R.ocean[i] and filled[i] - R.h[i] > 0.5)
    pick_l = decide("lake_keeper", [{"id": o[0], "summary": o[3], "score": 1.0 if o[0] == LAKE_PREF else 0.5}
                                    for o in LAKE_OPTIONS], {"basin_cells": basins})
    lk = [o for o in LAKE_OPTIONS if o[0] == pick_l][0]
    min_cells = max(2, int(round(lk[2] * (R.W * R.H) / 6400.0)))
    R.lakes = keep_lakes(R, filled, lk[1], min_cells)
    filled = priority_flood(R)
    flow(R, filled)
    pick_r = decide("river_carver", _opts(RIVER_OPTIONS, RIVER_PREF), {"lakes": len(R.lakes)})
    carve_rivers(R, dict((o[0], o[1]) for o in RIVER_OPTIONS)[pick_r])
    pick_f = decide("forest_warden", _opts(FOREST_OPTIONS, FOREST_PREF),
                    {"rivers": sum(1 for r in R.rivers if r["kind"] == "river"),
                     "streams": sum(1 for r in R.rivers if r["kind"] == "stream")})
    grow_forest(R, dict((o[0], o[1]) for o in FOREST_OPTIONS)[pick_f])
    slope_field(R)
    R.terrain_choices = {"ridge": pick, "erosion": pick_e, "lakes": pick_l, "rivers": pick_r, "forest": pick_f,
                         "eroded_m3_proxy": moved}
