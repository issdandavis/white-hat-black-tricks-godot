"""Analyse cached OpenStreetMap roads around US 101 (Port Angeles -> Hoquiam) and build a corridor profile.

Stdlib only. Input: the raw Overpass responses cached by osm_fetch (data/osm_us101/). Output: a statistics dict
(`analyze`) and a compact generator profile (`build_profile`) that region_sim's branch-road agent and the town
presets read. The raw OSM geometry stays in the cache: the profile holds only numbers (spacings, shares, ratios).

Data: (c) OpenStreetMap contributors, ODbL 1.0. Used as a statistical / structural reference only.
"""
import glob
import json
import math
import os
import re

from .errors import BadInput

LAT0, LON0 = 47.6, -124.0
KX = 111320.0 * math.cos(math.radians(LAT0))
KY = 110574.0

ROAD_CLASSES = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "service",
                "track", "living_street", "motorway_link", "trunk_link", "primary_link", "secondary_link",
                "tertiary_link"}
LINK = {"motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
FOREST_RE = re.compile(r"(^|\b)(FR|NF|USFS|NFD)[ -]?\d|forest|\bspur\b|mainline|\bDNR\b|\bC[- ]?line\b|logging|timber",
                       re.I)

# town name -> (lat, lon, analysis radius in m, archetype). Centres are replaced by OSM place nodes when found.
TOWNS = {
    "Port Angeles": (48.1186, -123.4307, 2600, "grid_city"),
    "Lake Crescent": (48.0530, -123.8160, 1100, "lake_resort"),
    "Sappho": (48.0690, -124.2090, 500, "crossing_hamlet"),
    "Forks": (47.9504, -124.3855, 1800, "highway_strip"),
    "Beaver": (48.0, -124.2, 0, ""),   # placeholder removed below if absent
    "Kalaloch": (47.6130, -124.3770, 700, "coast_stop"),
    "Queets": (47.5330, -124.3290, 500, "crossing_hamlet"),
    "Amanda Park": (47.4660, -123.8790, 900, "lake_hamlet"),
    "Humptulips": (47.2370, -123.9570, 600, "crossing_hamlet"),
    "Hoquiam": (46.9809, -123.8891, 2200, "river_mill_town"),
}
SPUR_TOWNS = {
    "Joyce": (48.1300, -123.7660, 900, "highway_strip"),
    "Clallam Bay": (48.2530, -124.2630, 900, "coast_strip"),
    "Neah Bay": (48.3680, -124.6140, 1200, "coast_village"),
    "La Push": (47.9140, -124.6350, 700, "coast_village"),
}
TOWNS.pop("Beaver")
TOWNS["Beaver"] = (48.0030, -124.2700, 400, "crossing_hamlet")


def proj(lat, lon):
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def quantiles(vals, qs=(0.1, 0.25, 0.5, 0.75, 0.9)):
    v = sorted(vals)
    if not v:
        return {f"p{int(q * 100)}": None for q in qs} | {"n": 0}
    out = {}
    for q in qs:
        k = (len(v) - 1) * q
        lo, hi = int(math.floor(k)), int(math.ceil(k))
        out[f"p{int(q * 100)}"] = round(v[lo] + (v[hi] - v[lo]) * (k - lo), 3)
    out["n"] = len(v)
    out["mean"] = round(sum(v) / len(v), 3)
    return out


class Corpus:
    """Roads, water and places from the cache, projected to local metres."""

    def __init__(self, data_dir):
        self.dir = data_dir
        rp = os.path.join(data_dir, "route_us101.json")
        if not os.path.exists(rp):
            raise BadInput(f"no cached route in {data_dir}: run `region-sim corridor fetch` first")
        self.route_ll = [tuple(p) for p in json.load(open(rp))["points"]]
        self.route = [proj(*p) for p in self.route_ll]
        self.station = [0.0]
        for a, b in zip(self.route, self.route[1:]):
            self.station.append(self.station[-1] + dist(a, b))
        self.length_m = self.station[-1]
        self.ways = {}
        self.spur_ways = {}
        self.extras = []
        self.hw_files = sorted(glob.glob(os.path.join(data_dir, "hwy_*.json")))
        for f in self.hw_files:
            for el in json.load(open(f))["elements"]:
                if el.get("type") == "way" and el.get("geometry"):
                    self.ways[el["id"]] = el
        for f in sorted(glob.glob(os.path.join(data_dir, "spur_*.json"))):
            if os.path.basename(f).startswith("spur_routes"):
                continue
            for el in json.load(open(f))["elements"]:
                if el.get("type") == "way" and el.get("geometry"):
                    self.spur_ways[el["id"]] = el
        for f in sorted(glob.glob(os.path.join(data_dir, "extra_*.json"))):
            self.extras.extend(json.load(open(f))["elements"])
        p101 = sorted(glob.glob(os.path.join(data_dir, "us101_ways_*.json")))
        self.ways101 = {}
        if p101:
            for el in json.load(open(p101[0]))["elements"]:
                if el.get("type") == "way" and el.get("geometry"):
                    self.ways101[el["id"]] = el
        if not self.ways:
            raise BadInput(f"no cached corridor roads (hwy_*.json) in {data_dir}")
        self._index_route()

    # ---- route index (grid hash over route vertices)
    def _index_route(self):
        self.cell = 300.0
        self.rg = {}
        for k, (x, y) in enumerate(self.route):
            self.rg.setdefault((int(x // self.cell), int(y // self.cell)), []).append(k)

    def locate(self, xy, max_d=6000.0):
        """(station_m, offset_m, route_index) of the nearest route vertex; None if farther than max_d."""
        cx, cy = int(xy[0] // self.cell), int(xy[1] // self.cell)
        best = None
        r = 1
        while r * self.cell <= max_d + self.cell:
            for gx in range(cx - r, cx + r + 1):
                for gy in range(cy - r, cy + r + 1):
                    if max(abs(gx - cx), abs(gy - cy)) != r and r > 1:
                        continue
                    for k in self.rg.get((gx, gy), ()):
                        d = dist(self.route[k], xy)
                        if best is None or d < best[1]:
                            best = (k, d)
            if best is not None and best[1] <= r * self.cell:
                break
            r += 1
        if best is None or best[1] > max_d:
            return None
        return self.station[best[0]], best[1], best[0]

    def places(self):
        out = {}
        for el in self.extras:
            t = el.get("tags", {})
            if el.get("type") == "node" and "place" in t and t.get("name"):
                out.setdefault(t["name"], (el["lat"], el["lon"], t["place"]))
        return out


def way_class(tags):
    h = tags.get("highway", "")
    ref = tags.get("ref", "")
    if re.search(r"(^|;)US 101($|;)", ref):
        return "us101"
    if h in LINK:
        return "link"
    if h == "service":
        sv = tags.get("service", "")
        if sv == "driveway":
            return "driveway"
        if sv in ("parking_aisle", "drive-through", "emergency_access"):
            return "parking"
        return "service"
    if h in ("motorway", "trunk"):
        return "trunk"
    if h in ROAD_CLASSES:
        return h
    return ""


def is_forest_road(tags):
    t = " ".join(tags.get(k, "") for k in ("name", "ref", "operator", "description", "access"))
    if tags.get("highway") == "track":
        return True
    if tags.get("highway") in ("unclassified", "service") and (FOREST_RE.search(t) or
                                                              tags.get("surface") in ("gravel", "dirt", "ground", "unpaved")):
        return FOREST_RE.search(t) is not None or tags.get("highway") == "unclassified"
    return False


class Graph:
    """Road graph: vertices are rounded lat/lon keys shared between ways (OSM nodes)."""

    def __init__(self, ways, classes=None):
        self.xy = {}
        self.adj = {}      # v -> {w: (length_m, class, way_id)}
        self.cls_len = {}
        self.bridges = []
        for wid, el in ways.items():
            tags = el.get("tags", {})
            c = way_class(tags)
            if not c or c == "parking":
                continue
            if classes is not None and c not in classes:
                continue
            g = el["geometry"]
            keys = [(round(p["lat"], 6), round(p["lon"], 6)) for p in g]
            pts = [proj(*k) for k in keys]
            for k, pt in zip(keys, pts):
                self.xy[k] = pt
            bridge = tags.get("bridge") not in (None, "no")
            tot = 0.0
            for (a, pa), (b, pb) in zip(zip(keys, pts), zip(keys[1:], pts[1:])):
                if a == b:
                    continue
                d = dist(pa, pb)
                tot += d
                self.adj.setdefault(a, {})[b] = (d, c, wid)
                self.adj.setdefault(b, {})[a] = (d, c, wid)
            self.cls_len[c] = self.cls_len.get(c, 0.0) + tot
            if bridge:
                self.bridges.append({"way": wid, "class": c, "len_m": tot, "xy": pts[len(pts) // 2],
                                     "name": tags.get("name", ""), "layer": tags.get("layer", ""),
                                     "tunnel": tags.get("tunnel", "")})

    def deg(self, v):
        return len(self.adj.get(v, ()))


def _forest_share(lst):
    return None


def components(G, start_v, blocked, cap_m=5000.0):
    """BFS (Dijkstra by length) from start_v over non-blocked vertices up to cap_m path length."""
    import heapq
    seen = {start_v: 0.0}
    pq = [(0.0, start_v)]
    edges = set()
    attach = 0
    total = 0.0
    classes = {}
    touched_blocked = set()
    while pq:
        d, u = heapq.heappop(pq)
        if d > seen.get(u, 1e18):
            continue
        for v, (w, c, wid) in G.adj.get(u, {}).items():
            if v in blocked:
                if u != start_v or True:
                    touched_blocked.add(v)
                continue
            e = (u, v) if u < v else (v, u)
            nd = d + w
            if nd > cap_m + w:
                continue
            if e not in edges:
                edges.add(e)
                total += w
                classes[c] = classes.get(c, 0.0) + w
            if nd <= cap_m and nd < seen.get(v, 1e18):
                seen[v] = nd
                heapq.heappush(pq, (nd, v))
    return {"verts": seen, "total_m": total, "classes": classes, "touched": touched_blocked,
            "capped": any(d >= cap_m * 0.97 for d in seen.values())}


def _bearing_mod90(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def grid_alignment(G, verts, center, radius):
    """Mean resultant length of length-weighted exp(i*4*theta): 1 = perfect right-angle grid, ~0 = random."""
    sx = sy = tot = 0.0
    for u in verts:
        for v, (w, c, wid) in G.adj[u].items():
            if u < v and c not in ("driveway", "parking"):
                th = math.atan2(G.xy[v][1] - G.xy[u][1], G.xy[v][0] - G.xy[u][0])
                sx += w * math.cos(4 * th)
                sy += w * math.sin(4 * th)
                tot += w
    if tot == 0:
        return 0.0, 0.0
    ang = math.degrees(math.atan2(sy, sx) / 4.0) % 90.0
    return math.hypot(sx, sy) / tot, ang


def town_metrics(G, center_xy, radius, hw_bearing_deg=None, name=""):
    vs = [v for v, p in G.xy.items() if v in G.adj and dist(p, center_xy) <= radius]
    vset = set(vs)
    if len(vs) < 3:
        return {"name": name, "empty": True}
    deg = {}
    elen = {}
    cls_len = {}
    for u in vs:
        k = 0
        for v, (w, c, wid) in G.adj[u].items():
            if c == "parking" or v not in vset:
                continue
            k += 1
            if u < v:
                cls_len[c] = cls_len.get(c, 0.0) + w
        deg[u] = k
    nodes = [u for u in vs if deg[u] != 2 and deg[u] > 0]
    n3 = sum(1 for u in nodes if deg[u] == 3)
    n4 = sum(1 for u in nodes if deg[u] >= 4)
    n1 = sum(1 for u in nodes if deg[u] == 1)
    road_km = sum(cls_len.values()) / 1000.0
    nondrive = {c: l for c, l in cls_len.items() if c != "driveway"}
    area_km2 = math.pi * (radius / 1000.0) ** 2
    # block size: lengths of chains between nodes (non-driveway)
    seen = set()
    chains = []
    for u in nodes:
        for v, (w, c, wid) in G.adj[u].items():
            if v not in vset or c in ("parking", "driveway"):
                continue
            e = (u, v) if u < v else (v, u)
            if e in seen:
                continue
            seen.add(e)
            tot, prev, cur = w, u, v
            while deg.get(cur, 0) == 2:
                nxt = [x for x in G.adj[cur] if x != prev and x in vset and G.adj[cur][x][1] != "parking"]
                if not nxt:
                    break
                tot += G.adj[cur][nxt[0]][0]
                seen.add((cur, nxt[0]) if cur < nxt[0] else (nxt[0], cur))
                prev, cur = cur, nxt[0]
            chains.append(tot)
    E = len(chains)
    V = len([u for u in nodes])
    # connected components for cyclomatic number
    comp = 0
    mark = set()
    for u in vs:
        if u in mark or deg[u] == 0:
            continue
        comp += 1
        st = [u]
        mark.add(u)
        while st:
            a = st.pop()
            for b in G.adj[a]:
                if b in vset and b not in mark:
                    mark.add(b)
                    st.append(b)
    cyc = max(0, E - V + comp)
    al, ang = grid_alignment(G, vs, center_xy, radius)
    rel = None
    if hw_bearing_deg is not None:
        rel = abs(((ang - hw_bearing_deg + 45.0) % 90.0) - 45.0)
    return {
        "name": name, "radius_m": radius, "road_km": round(road_km, 2), "area_km2": round(area_km2, 2),
        "road_km_per_km2": round(road_km / area_km2, 2),
        "junctions_per_km2": round((n3 + n4) / area_km2, 1),
        "dead_ends_per_km2": round(n1 / area_km2, 1),
        "t_junction_share": round(n3 / max(1, n3 + n4), 3),
        "x_junction_share": round(n4 / max(1, n3 + n4), 3),
        "dead_end_share": round(n1 / max(1, len(nodes)), 3),
        "loop_ratio": round(cyc / max(1, E), 3),
        "chains": E,
        "block_len_m": quantiles(chains, (0.25, 0.5, 0.75)),
        "grid_alignment": round(al, 3), "grid_angle_deg": round(ang, 1),
        "grid_vs_highway_deg": None if rel is None else round(rel, 1),
        "class_share": {c: round(l / max(1.0, sum(cls_len.values())), 3) for c, l in sorted(cls_len.items(),
                                                                                           key=lambda t: -t[1])},
        "driveway_share": round(cls_len.get("driveway", 0.0) / max(1.0, sum(cls_len.values())), 3),
    }


# ---------------------------------------------------------------------------------------------- analysis
def _local_bearing(C, k, span=6):
    a = C.route[max(0, k - span)]
    b = C.route[min(len(C.route) - 1, k + span)]
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180.0


def _side(C, k, p):
    a = C.route[max(0, k - 1)]
    b = C.route[min(len(C.route) - 1, k + 1)]
    cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    return "L" if cr > 0 else "R"


def resolve_towns(C):
    pl = C.places()
    towns = {}
    for name, (lat, lon, rad, arch) in TOWNS.items():
        if name in pl:
            lat, lon = pl[name][0], pl[name][1]
        loc = C.locate(proj(lat, lon), 8000.0)
        towns[name] = {"name": name, "lat": lat, "lon": lon, "xy": proj(lat, lon), "radius_m": rad, "archetype": arch,
                       "station_m": None if loc is None else loc[0], "offset_m": None if loc is None else loc[1],
                       "osm_place": name in pl, "spur": False}
    for name, (lat, lon, rad, arch) in SPUR_TOWNS.items():
        if name in pl:
            lat, lon = pl[name][0], pl[name][1]
        towns[name] = {"name": name, "lat": lat, "lon": lon, "xy": proj(lat, lon), "radius_m": rad,
                       "archetype": arch, "station_m": None, "offset_m": None, "osm_place": name in pl, "spur": True}
    return towns


def analyze(C, progress=None):
    """Statistics of the corridor. Pure function of the cached data (deterministic)."""
    say = progress or (lambda *_: None)
    all_ways = dict(C.ways)
    G = Graph(all_ways)
    blocked = set()
    for wid, el in all_ways.items():
        if way_class(el.get("tags", {})) == "us101":
            for p in el["geometry"]:
                blocked.add((round(p["lat"], 6), round(p["lon"], 6)))
    route_keys = [(round(a, 6), round(b, 6)) for a, b in C.route_ll]
    towns = resolve_towns(C)
    main_towns = sorted([t for t in towns.values() if not t["spur"] and t["station_m"] is not None],
                        key=lambda t: t["station_m"])
    # town extents along the route (station intervals)
    for t in main_towns:
        t["s0"] = max(0.0, t["station_m"] - t["radius_m"])
        t["s1"] = min(C.length_m, t["station_m"] + t["radius_m"])
    for first in main_towns[:1]:
        first["s0"] = 0.0

    def context(s):
        best = None
        for t in main_towns:
            if t["s0"] <= s <= t["s1"]:
                return "town", t["name"]
            d = t["s0"] - s if s < t["s0"] else s - t["s1"]
            if best is None or d < best[0]:
                best = (d, t["name"])
        return ("approach" if best and best[0] <= 2000.0 else "open"), (best[1] if best else "")

    fuel = []
    trailheads = []
    lodging = []
    lakes = []
    for el in C.extras:
        t = el.get("tags", {})
        c = el.get("center") or ({"lat": el.get("lat"), "lon": el.get("lon")} if "lat" in el else None)
        if not c or c.get("lat") is None:
            continue
        xy = proj(c["lat"], c["lon"])
        if t.get("amenity") == "fuel":
            fuel.append((xy, t.get("name", ""), t.get("brand", "")))
        elif t.get("highway") == "trailhead":
            trailheads.append((xy, t.get("name", "")))
        elif t.get("tourism") or t.get("leisure") == "resort":
            lodging.append((xy, t.get("name", ""), t.get("tourism", t.get("leisure"))))
        elif t.get("natural") == "water" and el.get("type") in ("way", "relation"):
            lakes.append((xy, t.get("name", ""), el.get("id")))

    def near_any(pts, xy, r):
        return any(dist(p[0], xy) <= r for p in pts)

    # ---- attachments of side roads to US 101
    say("attachments")
    attach = []
    route_set = {}
    for i, k in enumerate(route_keys):
        route_set.setdefault(k, i)
    for k, i in route_set.items():
        if k not in G.adj:
            continue
        for nb, (w, c, wid) in G.adj[k].items():
            if nb in blocked or c in ("parking", "link", "us101"):
                continue
            attach.append({"i": i, "station_m": C.station[i], "nb": nb, "class": c, "way": wid,
                           "side": _side(C, i, G.xy[nb]), "xy": G.xy[nb], "tags": all_ways.get(wid, {}).get("tags", {})})
    attach.sort(key=lambda a: (a["station_m"], a["side"]))
    # merge attachments of one junction (same side within 25 m of route)
    merged = []
    for a in attach:
        if merged and merged[-1]["side"] == a["side"] and a["station_m"] - merged[-1]["station_m"] < 25.0:
            if a["class"] != "driveway" and merged[-1]["class"] == "driveway":
                merged[-1] = a
            continue
        merged.append(a)
    attach = merged
    for a in attach:
        a["ctx"], a["town"] = context(a["station_m"])

    say("branch components", len(attach))
    for a in attach:
        if a["ctx"] == "town":
            continue
        comp = components(G, a["nb"], blocked)
        verts = comp["verts"]
        pts = [G.xy[v] for v in verts]
        origin = C.route[a["i"]]
        a["total_m"] = comp["total_m"] + dist(origin, G.xy[a["nb"]])
        a["reach_m"] = max((dist(origin, p) for p in pts), default=0.0)
        a["dead_ends"] = sum(1 for v in verts if G.deg(v) == 1)
        a["loops_back"] = len(comp["touched"]) >= 2
        a["capped"] = comp["capped"]
        a["classes"] = comp["classes"]
        wl = sum(comp["classes"].values()) or 1.0
        forest_len = comp["classes"].get("track", 0.0)
        a["forest_share"] = forest_len / wl
        a["forest_tag"] = is_forest_road(a["tags"])
        a["near_trailhead"] = near_any(trailheads, (0, 0), -1) or any(
            any(dist(th[0], p) <= 200.0 for p in pts) for th in trailheads)
        a["near_lodging"] = any(any(dist(lo[0], p) <= 200.0 for p in pts) for lo in lodging)
        a["kind"] = classify_branch(a)

    # ---- spacing statistics
    say("spacing")
    rural = [a for a in attach if a["ctx"] != "town"]

    def gaps_of(sts, lo, hi):
        pts = [lo] + [s for s in sts if lo < s < hi] + [hi]
        return [(b - a) / 1000.0 for a, b in zip(pts, pts[1:])], pts

    nondrive = sorted({round(a["station_m"], 0) for a in attach if a["class"] != "driveway" and a["ctx"] != "town"})
    anyroad = sorted({round(a["station_m"], 0) for a in attach if a["ctx"] != "town"})
    # open-road intervals = stations outside towns
    intervals = []
    prev = 0.0
    for t in main_towns:
        if t["s0"] > prev:
            intervals.append((prev, t["s0"]))
        prev = max(prev, t["s1"])
    if prev < C.length_m:
        intervals.append((prev, C.length_m))
    gap_nd, gap_any = [], []
    gap_ctx = {"approach": [], "open": []}            # any side road (driveways included)
    gap_ctx_nd = {"approach": [], "open": []}         # without driveways
    open_len = 0.0
    for lo, hi in intervals:
        g, pts_nd = gaps_of(nondrive, lo, hi)
        gap_nd += g
        ga, pts_any = gaps_of(anyroad, lo, hi)
        gap_any += ga
        open_len += hi - lo
        for pts, dst in ((pts_any, gap_ctx), (pts_nd, gap_ctx_nd)):
            for a_, b_ in zip(pts, pts[1:]):
                mid = (a_ + b_) / 2
                cx = context(mid)[0]
                dst["open" if cx == "town" else cx].append((b_ - a_) / 1000.0)
    junctions_between = [(gaps_of([a["station_m"] for a in rural if a["class"] != "driveway"], lo, hi)[1])
                         for lo, hi in intervals]
    in_town_sp = {}
    for t in main_towns:
        sts = sorted(a["station_m"] for a in attach if a["ctx"] == "town" and a["town"] == t["name"]
                     and a["class"] not in ("driveway", "parking") and t["s0"] <= a["station_m"] <= t["s1"])
        g = [(b - a) / 1000.0 for a, b in zip(sts, sts[1:])]
        in_town_sp[t["name"]] = {"junctions": len(sts), "extent_km": round((t["s1"] - t["s0"]) / 1000.0, 2),
                                 "per_km": round(len(sts) / max(0.1, (t["s1"] - t["s0"]) / 1000.0), 2),
                                 "spacing_km": quantiles(g, (0.25, 0.5, 0.75))}

    def nothing(gaps):
        tot = sum(gaps) or 1.0
        return {"n": len(gaps), "longest_km": round(max(gaps, default=0.0), 2),
                **{f"share_in_gaps_ge_{x}km": round(sum(g for g in gaps if g >= x) / tot, 3) for x in (1, 2, 3, 5)},
                **{f"count_ge_{x}km": sum(1 for g in gaps if g >= x) for x in (1, 2, 3, 5)}}

    # ---- branch kinds
    kinds = {}
    for a in rural:
        kinds.setdefault(a["kind"], []).append(a)
    nbr = max(1, len(rural))
    branch = {}
    for kd, lst in sorted(kinds.items()):
        tot = [a["total_m"] for a in lst]
        ds = [a["reach_m"] for a in lst]
        branch[kd] = {
            "count": len(lst), "share": round(len(lst) / nbr, 3),
            "total_len_m": quantiles(tot, (0.1, 0.25, 0.5, 0.75, 0.9)),
            "reach_m": quantiles(ds, (0.1, 0.25, 0.5, 0.75, 0.9)),
            "dead_end_share": round(sum(1 for a in lst if not a["loops_back"] and a["dead_ends"] >= 1) / len(lst), 3),
            "loop_share": round(sum(1 for a in lst if a["loops_back"]) / len(lst), 3),
            "fork_share": round(sum(1 for a in lst if a["dead_ends"] >= 2) / len(lst), 3),
            "side_left_share": round(sum(1 for a in lst if a["side"] == "L") / len(lst), 3),
            "class": {c: sum(1 for a in lst if a["class"] == c) for c in sorted({a["class"] for a in lst})},
        }
    drive_clusters = _driveway_clusters(attach)

    # ---- context-specific kind mix (open vs approach)
    mix_ctx = {}
    for cx in ("open", "approach"):
        lst = [a for a in rural if a["ctx"] == cx]
        mix_ctx[cx] = {kd: round(sum(1 for a in lst if a["kind"] == kd) / max(1, len(lst)), 3)
                       for kd in sorted({a["kind"] for a in rural})}
        mix_ctx[cx]["n"] = len(lst)

    # ---- per-town grids
    say("towns")
    Gs = G
    spur_G = None
    if C.spur_ways:
        spur_G = Graph({**all_ways, **C.spur_ways})
    town_stats = {}
    for name, t in towns.items():
        g = spur_G if (t["spur"] and spur_G) else Gs
        hb = None
        if t["station_m"] is not None:
            loc = C.locate(t["xy"], 8000.0)
            if loc:
                hb = _local_bearing(C, loc[2], 12)
        center = t["xy"]
        if t["station_m"] is not None and t["offset_m"] is not None and t["offset_m"] > 400.0:
            # the place node sits off 101 (e.g. a river-side centre): analyse around the route point
            center = C.route[C.locate(t["xy"], 8000.0)[2]]
        tm = town_metrics(g, center, t["radius_m"] or 800, hb, name)
        tm["archetype"] = t["archetype"]
        tm["on_101"] = not t["spur"]
        tm["centre_offset_from_101_m"] = None if t["offset_m"] is None else round(t["offset_m"], 0)
        if name in in_town_sp:
            tm["highway_frontage"] = in_town_sp[name]
        town_stats[name] = tm

    # ---- bridges and river crossings
    say("bridges")
    br101 = []
    for wid, el in all_ways.items():
        tg = el.get("tags", {})
        if way_class(tg) == "us101" and tg.get("bridge") not in (None, "no"):
            mid = el["geometry"][len(el["geometry"]) // 2]
            loc = C.locate(proj(mid["lat"], mid["lon"]), 60.0)
            if loc:
                ln = sum(dist(proj(a["lat"], a["lon"]), proj(b["lat"], b["lon"]))
                         for a, b in zip(el["geometry"], el["geometry"][1:]))
                br101.append({"station_km": round(loc[0] / 1000.0, 2), "len_m": round(ln, 0), "name": tg.get("name", "")})
    br101.sort(key=lambda b: b["station_km"])
    # merge twin carriageways / split bridge ways within 80 m
    mb = []
    for b in br101:
        if mb and abs(mb[-1]["station_km"] - b["station_km"]) < 0.08:
            mb[-1]["len_m"] = max(mb[-1]["len_m"], b["len_m"])
            mb[-1]["name"] = mb[-1]["name"] or b["name"]
            continue
        mb.append(dict(b))
    br101 = mb
    crossings = []
    for el in C.extras:
        t = el.get("tags", {})
        if el.get("type") == "way" and t.get("waterway") in ("river", "canal") and el.get("geometry") is None:
            continue
    cross = _river_crossings(C)
    side_bridges = [b for b in G.bridges if b["class"] not in ("us101",)]
    corridor_road_km = sum(G.cls_len.values()) / 1000.0

    # ---- corridor segments between towns
    say("segments")
    seg = []
    for a, b in zip(main_towns, main_towns[1:]):
        lo, hi = a["s1"], b["s0"]
        if hi - lo < 400:
            continue
        sub = [x for x in rural if lo <= x["station_m"] <= hi]
        nd = sorted(x["station_m"] for x in sub if x["class"] != "driveway")
        gg = [(q - p) / 1000.0 for p, q in zip([lo] + nd, nd + [hi])]
        fuel_n = sum(1 for f in fuel if (lambda L: L and lo <= L[0] <= hi and L[1] <= 400)(C.locate(f[0], 400.0)))
        seg.append({
            "from": a["name"], "to": b["name"], "km": round((hi - lo) / 1000.0, 1),
            "side_roads": len(sub), "side_roads_no_driveways": len(nd),
            "junctions_per_10km": round(len(nd) / max(0.1, (hi - lo) / 10000.0), 1),
            "driveways": sum(1 for x in sub if x["class"] == "driveway"),
            "longest_gap_km": round(max(gg, default=0.0), 2),
            "median_gap_km": round(sorted(gg)[len(gg) // 2], 2) if gg else None,
            "forest_roads": sum(1 for x in sub if x["kind"] == "logging_spur"),
            "trail_roads": sum(1 for x in sub if x["kind"] == "trailhead_road"),
            "resort": sum(1 for x in sub if x["kind"] == "resort_lane"),
            "fuel_stops": fuel_n,
            "bridges": sum(1 for br in br101 if lo / 1000.0 <= br["station_km"] <= hi / 1000.0),
        })
    # ---- services
    svc = _services(C, fuel, lodging, trailheads, lakes, main_towns)

    # ---- band densities (rural)
    band = {}
    seenw = set()
    cls_rural = {}
    for wid, el in all_ways.items():
        c = way_class(el.get("tags", {}))
        if not c or c in ("parking",):
            continue
        g = el["geometry"]
        mid = g[len(g) // 2]
        xy = proj(mid["lat"], mid["lon"])
        loc = C.locate(xy, RADIUS_BAND)
        if not loc:
            continue
        if context(loc[0])[0] == "town":
            continue
        ln = sum(dist(proj(a["lat"], a["lon"]), proj(b["lat"], b["lon"])) for a, b in zip(g, g[1:]))
        cls_rural[c] = cls_rural.get(c, 0.0) + ln
    rural_km = sum(l for c, l in cls_rural.items() if c != "us101") / 1000.0
    open_km = open_len / 1000.0
    area = max(1.0, open_km * 2 * RADIUS_BAND / 1000.0)
    band = {
        "open_route_km": round(open_km, 1), "band_half_width_km": RADIUS_BAND / 1000.0, "band_area_km2": round(area, 0),
        "class_km": {c: round(l / 1000.0, 1) for c, l in sorted(cls_rural.items(), key=lambda t: -t[1])},
        "class_share_ex101": {c: round(l / 1000.0 / max(0.1, rural_km), 3) for c, l in sorted(cls_rural.items(),
                                                                                         key=lambda t: -t[1]) if c != "us101"},
        "side_road_km_per_km2": round(rural_km / area, 3),
        "forest_road_km_per_km2": round(sum(l for c, l in cls_rural.items() if c in ("track",)) / 1000.0 / area, 3),
        "side_road_km_per_route_km": round(rural_km / max(0.1, open_km), 2),
    }
    return {
        "source": "OpenStreetMap contributors, ODbL 1.0 (Overpass API), cached in data/osm_us101/",
        "route_km": round(C.length_m / 1000.0, 1), "ways_in_corridor": len(all_ways), "road_km_in_corridor": round(corridor_road_km, 0),
        "towns": {n: {k: v for k, v in t.items() if k not in ("xy",)} for n, t in towns.items()},
        "junction_spacing_open_km": {"non_driveway": quantiles(gap_nd, (0.1, 0.25, 0.5, 0.75, 0.9)),
                                      "any_side_road": quantiles(gap_any, (0.1, 0.25, 0.5, 0.75, 0.9)),
                                      "approach": quantiles(gap_ctx["approach"], GQ),
                                      "open": quantiles(gap_ctx["open"], GQ),
                                      "approach_non_driveway": quantiles(gap_ctx_nd["approach"], GQ),
                                      "open_non_driveway": quantiles(gap_ctx_nd["open"], GQ)},
        "nothing_stretches_non_driveway": nothing(gap_nd),
        "nothing_stretches_any_road": nothing(gap_any),
        "side_roads_open": len(rural), "side_roads_per_10km_open": round(len(rural) / max(0.1, open_km / 10.0), 1),
        "branch_kinds": branch, "branch_mix_by_context": mix_ctx, "driveway_clusters": drive_clusters,
        "towns_metrics": town_stats, "segments": seg,
        "bridges_us101": {"n": len(br101), "per_100km": round(len(br101) / (C.length_m / 100000.0), 1),
                          "len_m": quantiles([b["len_m"] for b in br101], (0.25, 0.5, 0.75)), "list": br101},
        "river_crossings_us101": cross,
        "side_road_bridges": {"n": len(side_bridges), "per_100_road_km": round(100.0 * len(side_bridges) / max(1.0, corridor_road_km), 2)},
        "services": svc, "band": band,
        "attachments_sample": [{k: (round(v, 1) if isinstance(v, float) else v) for k, v in a.items()
                                if k in ("station_m", "class", "kind", "side", "ctx", "town", "total_m", "reach_m",
                                         "dead_ends", "loops_back")} for a in attach if a["ctx"] != "town"],
        "attachments_town": sum(1 for a in attach if a["ctx"] == "town"),
    }


RADIUS_BAND = 4000.0
GQ = (0.1, 0.25, 0.5, 0.75, 0.9, 0.95)


def classify_branch(a):
    c = a["class"]
    tot = a["total_m"]
    if c in ("secondary", "primary", "trunk", "tertiary") or a["reach_m"] >= 4800.0:
        return "connector"
    forest = a["forest_tag"] or a["forest_share"] > 0.5
    if (not forest) and tot >= 700.0 and (a["loops_back"] or a["dead_ends"] >= 3) and c in (
            "residential", "living_street", "service", "unclassified"):
        return "subdivision"
    if a["near_trailhead"] and c != "driveway":
        return "trailhead_road"
    if a["near_lodging"] and tot <= 4000.0 and c != "driveway":
        return "resort_lane"
    if forest and tot >= 300.0:
        return "logging_spur"
    if c == "driveway" or tot < 220.0:
        return "driveway"
    return "farm_lane"


def _driveway_clusters(attach):
    """Groups of driveway/short-lane attachments within 250 m of each other along the route (rural-residential)."""
    pts = sorted(a["station_m"] for a in attach if a["ctx"] != "town" and a["kind"] == "driveway")
    clusters, cur = [], []
    for s in pts:
        if cur and s - cur[-1] > 250.0:
            clusters.append(cur)
            cur = []
        cur.append(s)
    if cur:
        clusters.append(cur)
    sizes = [len(c) for c in clusters]
    spans = [c[-1] - c[0] for c in clusters if len(c) > 1]
    gaps = [(b[0] - a[-1]) / 1000.0 for a, b in zip(clusters, clusters[1:])]
    return {"clusters": len(clusters), "size": quantiles(sizes, (0.25, 0.5, 0.75, 0.9)),
            "span_m": quantiles(spans, (0.25, 0.5, 0.75)), "gap_between_km": quantiles(gaps, (0.25, 0.5, 0.75))}


def _river_crossings(C):
    out = []
    for el in C.extras:
        t = el.get("tags", {})
        if t.get("waterway") not in ("river", "canal"):
            continue
        g = el.get("geometry")
        if not g:
            continue
        best = None
        for p in g:
            loc = C.locate(proj(p["lat"], p["lon"]), 45.0)
            if loc and (best is None or loc[1] < best[1]):
                best = loc
        if best:
            out.append({"name": t.get("name", ""), "station_km": round(best[0] / 1000.0, 2)})
    out.sort(key=lambda r: r["station_km"])
    merged = []
    for r in out:
        if merged and abs(merged[-1]["station_km"] - r["station_km"]) < 0.15 and (merged[-1]["name"] == r["name"] or not r["name"]):
            continue
        merged.append(r)
    return {"n": len(merged), "per_100km": round(len(merged) / (C.length_m / 100000.0), 1), "list": merged}


def _services(C, fuel, lodging, trailheads, lakes, main_towns):
    def stations(items, maxoff):
        out = []
        for it in items:
            loc = C.locate(it[0], maxoff)
            if loc:
                out.append((loc[0], loc[1], it[1] if len(it) > 1 else ""))
        out.sort()
        return out
    f = stations(fuel, 500.0)

    def in_town(s):
        return any(t["s0"] <= s <= t["s1"] for t in main_towns)
    f_open = [x for x in f if not in_town(x[0])]
    gaps_all = [(b[0] - a[0]) / 1000.0 for a, b in zip(f, f[1:])]
    # fuel stops grouped (<300 m apart = one stop)
    grouped = []
    for x in f:
        if grouped and x[0] - grouped[-1][0] < 300.0:
            continue
        grouped.append(x)
    gaps_g = [(b[0] - a[0]) / 1000.0 for a, b in zip(grouped, grouped[1:])]
    lod = stations(lodging, 1200.0)
    clusters = []
    for x in lod:
        if clusters and x[0] - clusters[-1][-1][0] < 1500.0:
            clusters[-1].append(x)
        else:
            clusters.append([x])
    th = stations(trailheads, 4000.0)
    pl = []
    for el in C.extras:
        t = el.get("tags", {})
        if el.get("type") == "node" and t.get("place") in ("hamlet", "village", "locality") and t.get("name"):
            loc = C.locate(proj(el["lat"], el["lon"]), 1800.0)
            if loc and not in_town(loc[0]):
                pl.append((loc[0], t["name"]))
    pl.sort()
    hm = []
    for x in pl:
        if hm and x[0] - hm[-1][0] < 2500.0:
            continue
        hm.append(x)
    return {
        "hamlets_outside_towns": {"n": len(hm), "per_100km": round(len(hm) / (C.length_m / 100000.0), 1),
                                  "names": [h[1] for h in hm]},
        "fuel": {"n": len(f), "stops_grouped": len(grouped), "per_100km": round(len(grouped) / (C.length_m / 100000.0), 1),
                 "outside_towns": len(f_open), "gap_km": quantiles(gaps_g, (0.1, 0.25, 0.5, 0.75, 0.9)),
                 "stations_km": [round(x[0] / 1000.0, 1) for x in grouped]},
        "lodging_clusters": {"n": len(clusters), "sizes": [len(c) for c in clusters],
                             "at_km": [round(c[0][0] / 1000.0, 1) for c in clusters],
                             "names": [next((q[2] for q in c if q[2]), "") for c in clusters]},
        "trailheads": {"n": len(th), "per_100km": round(len(th) / (C.length_m / 100000.0), 1),
                       "offset_km": quantiles([x[1] / 1000.0 for x in th], (0.25, 0.5, 0.75)),
                       "at_km": [round(x[0] / 1000.0, 1) for x in th]},
        "lakes_touching": len({x[2] for x in lakes if C.locate(x[0], 1500.0)}),
    }


# ---------------------------------------------------------------------------------------------- profile
ARCH_TOWNS = {   # preset -> towns whose measured street patterns are averaged
    "grid_city": ["Port Angeles"],
    "highway_strip": ["Forks", "Joyce"],
    "lake_hamlet": ["Amanda Park"],
    "river_mill_town": ["Hoquiam"],
    "crossing_hamlet": ["Sappho", "Beaver", "Queets", "Humptulips", "Kalaloch"],
}
KIND_MAP = {"big_city": "grid_city", "college_town": "river_mill_town", "crossroads": "highway_strip",
            "river_highway_town": "highway_strip", "logging_town": "crossing_hamlet", "fishing_hamlet": "lake_hamlet"}
FALLBACK_KIND = {   # used only when the cache holds too few examples of a kind
    "driveway": (50, 70, 120, 175, 190), "farm_lane": (380, 450, 610, 1700, 2800),
    "logging_spur": (700, 1000, 1130, 1700, 4000), "trailhead_road": (300, 500, 900, 1500, 2500),
    "resort_lane": (200, 300, 500, 900, 1500), "connector": (800, 1500, 2500, 4000, 5000),
    "subdivision": (700, 900, 1300, 2000, 3000)}
QK = ("p10", "p25", "p50", "p75", "p90")


def _q5(q, scale=1.0, fallback=None):
    if q and q.get("p10") is not None and all(q.get(k) is not None for k in QK):
        v = [float(q[k]) * scale for k in QK]
        for i in range(1, 5):          # keep monotone and strictly positive
            v[i] = max(v[i], v[i - 1] * 1.0001 + 1e-6)
        return {k: round(x, 3) for k, x in zip(QK, v)}
    return {k: float(x) for k, x in zip(QK, fallback)}


def _mean(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 3) if vals else None


def build_profile(stats, id_="olympic_101"):
    gs = stats["junction_spacing_open_km"]
    gap_open = _q5(gs["open"], 1000.0, (55, 135, 263, 713, 2500))
    gap_app = _q5(gs["approach"], 1000.0, (28, 39, 87, 195, 383))
    p95 = (gs["open"].get("p95") or gs["open"].get("p90") or 2.5) * 1000.0
    mixes = {}
    for ctx in ("open", "approach"):
        m = {k: v for k, v in stats["branch_mix_by_context"].get(ctx, {}).items() if k != "n" and v > 0}
        if not m:
            m = {k: v for k, v in stats["branch_mix_by_context"]["open"].items() if k != "n" and v > 0}
        tot = sum(m.values()) or 1.0
        mixes[ctx] = {k: round(v / tot, 4) for k, v in sorted(m.items())}
        diff = round(1.0 - sum(mixes[ctx].values()), 4)
        k0 = max(mixes[ctx], key=mixes[ctx].get)
        mixes[ctx][k0] = round(mixes[ctx][k0] + diff, 4)
    kinds = {}
    for kd in sorted(set(mixes["open"]) | set(mixes["approach"])):
        b = stats["branch_kinds"].get(kd)
        if b and b["count"] >= 3:
            kinds[kd] = {"length_m": _q5(b["total_len_m"], 1.0, FALLBACK_KIND[kd]), "reach_m": _q5(b["reach_m"], 1.0, FALLBACK_KIND[kd]),
                         "dead_end_share": b["dead_end_share"], "loop_share": b["loop_share"], "fork_share": b["fork_share"],
                         "side_left_share": b["side_left_share"], "n_measured": b["count"]}
        else:
            f = FALLBACK_KIND[kd]
            kinds[kd] = {"length_m": {k: float(x) for k, x in zip(QK, f)}, "reach_m": {k: float(x) * 0.6 for k, x in zip(QK, f)},
                         "dead_end_share": 0.9, "loop_share": 0.05, "fork_share": 0.3, "side_left_share": 0.5,
                         "n_measured": b["count"] if b else 0, "note": "too few measured examples; default shape"}
    svc = stats.get("services", {})
    fuel_gap = _q5(svc.get("fuel", {}).get("gap_km"), 1.0, (8, 14, 28, 45, 70))
    ham = svc.get("hamlets_outside_towns", {})
    tm = stats["towns_metrics"]
    presets = {}
    for arch, names in ARCH_TOWNS.items():
        ms = [tm[n] for n in names if n in tm and not tm[n].get("empty") and (tm[n].get("chains") or 0) >= 10]
        if not ms:
            continue
        pr = {"measured_on": [m["name"] for m in ms],
              "block_m": _mean([(m["block_len_m"] or {}).get("p50") for m in ms]),
              "block_m_p25_p75": [_mean([(m["block_len_m"] or {}).get("p25") for m in ms]),
                                  _mean([(m["block_len_m"] or {}).get("p75") for m in ms])],
              "t_junction_share": _mean([m["t_junction_share"] for m in ms]),
              "x_junction_share": _mean([m["x_junction_share"] for m in ms]),
              "dead_end_share": _mean([m["dead_end_share"] for m in ms]),
              "loop_ratio": _mean([m["loop_ratio"] for m in ms]),
              "grid_alignment": _mean([m["grid_alignment"] for m in ms]),
              "grid_vs_highway_deg": _mean([m.get("grid_vs_highway_deg") for m in ms]),
              "junctions_per_km2": _mean([m["junctions_per_km2"] for m in ms]),
              "road_km_per_km2": _mean([m["road_km_per_km2"] for m in ms]),
              "driveway_share": _mean([m["driveway_share"] for m in ms]),
              "class_share": ms[0]["class_share"] if len(ms) == 1 else None}
        fr = [m.get("highway_frontage") for m in ms if m.get("highway_frontage")]
        if fr:
            pr["highway_junctions_per_km"] = _mean([f["per_km"] for f in fr])
            pr["highway_junction_spacing_km_p50"] = _mean([f["spacing_km"].get("p50") for f in fr])
        presets[arch] = pr
    lo_h = 5
    cm = presets.get("crossing_hamlet", {}).get("road_km_per_km2")
    cells = [lo_h, 9]
    prof = {
        "schema": "region-sim-corridor/1", "id": id_,
        "name": "US 101, Port Angeles to Hoquiam (Olympic Peninsula, WA)",
        "license": "Statistics derived from OpenStreetMap data, (c) OpenStreetMap contributors, ODbL 1.0 "
                   "(https://www.openstreetmap.org/copyright). The profile holds numbers only, no OSM geometry.",
        "built_from": {"route_km": stats["route_km"], "ways": stats["ways_in_corridor"],
                       "road_km": stats["road_km_in_corridor"], "side_roads_open": stats["side_roads_open"],
                       "tool": "region-sim corridor build-profile"},
        "highway": {
            "gap_m": {"open": gap_open, "approach": gap_app}, "gap_max_m": round(max(p95, gap_open["p90"] * 1.2), 1),
            "kind_mix": mixes, "kinds": kinds,
            "gas_stop": {"gap_km": fuel_gap, "per_100km": svc.get("fuel", {}).get("per_100km")},
            "hamlet": {"per_100km": ham.get("per_100km", 5.0), "cells": cells},
            "trailheads_per_100km": svc.get("trailheads", {}).get("per_100km"),
            "bridges_per_100km": stats["bridges_us101"]["per_100km"],
            "river_crossings_per_100km": stats["river_crossings_us101"]["per_100km"],
            "side_roads_per_10km_open": stats["side_roads_per_10km_open"],
            "macro_compress": 8.0,
            "macro_compress_note": "gas stops and hamlets use real spacing divided by this (a 3 km map link stands for ~24 km "
                                   "of real highway); junction-level spacing (side roads) is real scale",
        },
        "town_presets": presets, "settlement_kind_map": KIND_MAP,
        "targets": {
            "gap_m_open": {k: gap_open[k] for k in ("p25", "p50", "p75")},
            "kind_share_open": mixes["open"],
            "dead_end_share_all": round(sum(k["dead_end_share"] * mixes["open"].get(n, 0.0) for n, k in kinds.items()), 3),
            "nothing_share_ge_3km": stats["nothing_stretches_any_road"].get("share_in_gaps_ge_3km"),
        },
    }
    return prof
