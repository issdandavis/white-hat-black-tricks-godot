"""Fetch the US-101 corridor (Port Angeles -> Hoquiam, WA) from OpenStreetMap via the Overpass API.

Data: (c) OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright).
This module only downloads and caches raw responses under data/osm_us101/. region_sim uses them as a
statistical / structural reference to build a corridor profile; raw OSM geometry is never shipped into a game.

Politeness: one request at a time, >= MIN_GAP_S between network calls, identifying User-Agent, retries with
back-off, responses cached on disk by query hash (a re-run is offline once the cache is warm).
"""
import hashlib
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from .errors import EnvError, BadInput

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(HERE), "data", "osm_us101")
ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
USER_AGENT = "region-sim/1.1 (procedural-generation research; shared-tools; contact: project owner Issac Davis)"
MIN_GAP_S = 6.0
ATTRIBUTION = "(c) OpenStreetMap contributors, ODbL 1.0 - https://www.openstreetmap.org/copyright"

# search window for the 101 relation ways (Port Angeles in the NE, Hoquiam in the S)
BBOX_101 = (46.90, -124.55, 48.20, -123.35)
PORT_ANGELES = (48.1186, -123.4307)
HOQUIAM = (46.9809, -123.8891)
CHUNK_KM = 12.0
RADIUS_M = 4000          # corridor half-width: 4 km (8 km wide band)
THIN_M = 450.0           # polyline thinning for the around filter

_last_call = [0.0]


def cache_path(name, query, data_dir=None):
    h = hashlib.sha1(query.encode()).hexdigest()[:10]
    return os.path.join(data_dir or DATA_DIR, f"{name}_{h}.json")


def overpass(query, name, data_dir=None, offline=False, log=None, timeout=180, attempts=14):
    """Return parsed JSON for `query`, from the cache when present."""
    p = cache_path(name, query, data_dir)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    if offline:
        raise EnvError(f"offline and not cached: {os.path.basename(p)}")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    last = None
    for attempt in range(attempts):
        ep = ENDPOINTS[0] if attempt % 3 != 2 else ENDPOINTS[1 + (attempt // 3) % 2]
        gap = MIN_GAP_S - (time.time() - _last_call[0])
        if gap > 0:
            time.sleep(gap)
        _last_call[0] = time.time()
        req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": query}).encode(),
                                     headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
            doc = json.loads(raw.decode("utf-8"))
            if "elements" not in doc:
                raise ValueError("no elements in response")
            if doc.get("remark") and not doc["elements"]:
                raise ValueError("overpass remark: " + str(doc["remark"])[:120])
            doc["_region_sim"] = {"fetched": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "endpoint": ep, "name": name,
                                  "license": ATTRIBUTION}
            tmp = p + ".part"
            with open(tmp, "w") as f:
                json.dump(doc, f, separators=(",", ":"))
            os.replace(tmp, p)
            if log:
                log(f"  fetched {name} ({len(doc['elements'])} elements) from {ep.split('/')[2]}")
            return doc
        except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError) as e:
            last = e
            if log:
                log(f"  {name}: attempt {attempt + 1} via {ep.split('/')[2]} failed: {str(e)[:100]}")
            if attempt >= 6:
                time.sleep(min(40.0, 4.0 * (attempt - 5)))   # connection resets retry quickly; long back-off later
    raise EnvError(f"Overpass fetch failed for {name}: {last}")


def hav_m(a, b):
    r = 6371008.8
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dphi = p2 - p1
    dl = math.radians(b[1] - a[1])
    h = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def route_101(doc):
    """Ordered [(lat, lon)] along US 101 from Port Angeles to Hoquiam (shortest path over the 101 ways)."""
    import heapq
    adj = {}
    for el in doc["elements"]:
        g = el.get("geometry") or []
        pts = [(round(p["lat"], 6), round(p["lon"], 6)) for p in g]
        for a, b in zip(pts, pts[1:]):
            d = hav_m(a, b)
            adj.setdefault(a, []).append((b, d))
            adj.setdefault(b, []).append((a, d))
    if not adj:
        raise BadInput("no US 101 ways in the cached response")

    def nearest(pt):
        return min(adj, key=lambda q: (q[0] - pt[0]) ** 2 + ((q[1] - pt[1]) * 0.67) ** 2)
    src, dst = nearest(PORT_ANGELES), nearest(HOQUIAM)
    dist, prev = {src: 0.0}, {}
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18):
            continue
        if u == dst:
            break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    if dst not in dist:
        raise BadInput("US 101 ways do not connect Port Angeles to Hoquiam in the cached response")
    path, u = [dst], dst
    while u != src:
        u = prev[u]
        path.append(u)
    return path[::-1]


def polyline_length_m(pts):
    return sum(hav_m(a, b) for a, b in zip(pts, pts[1:]))


def thin(pts, step_m=THIN_M):
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        acc += hav_m(a, b)
        if acc >= step_m:
            out.append(b)
            acc = 0.0
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def chunks(pts, km=CHUNK_KM):
    """Split the route into pieces of about `km`, overlapping by one point."""
    out, cur, acc = [], [pts[0]], 0.0
    for a, b in zip(pts, pts[1:]):
        acc += hav_m(a, b)
        cur.append(b)
        if acc >= km * 1000.0:
            out.append(cur)
            cur, acc = [b], 0.0
    if len(cur) > 1:
        out.append(cur)
    return out


def _around(pts):
    return ",".join(f"{p[0]:.5f},{p[1]:.5f}" for p in thin(pts))


def chunk_queries(pts, radius=RADIUS_M):
    qs = []
    for k, ch in enumerate(chunks(pts)):
        a = _around(ch)
        q = f"""[out:json][timeout:170];
(
  way["highway"](around:{radius},{a});
);
out geom tags;"""
        qs.append((f"hwy_{k:02d}", q, ch))
    return qs


def extras_queries_for(a, radius=RADIUS_M):
    return f"""[out:json][timeout:170];
(
  way["waterway"~"^(river|canal)$"](around:{radius},{a});
  way["natural"="water"]["water"~"lake|reservoir"](around:{radius},{a});
  relation["natural"="water"]["water"~"lake|reservoir"](around:{radius},{a});
  node["place"~"^(city|town|village|hamlet|locality)$"](around:{radius},{a});
  nwr["amenity"="fuel"](around:{radius},{a});
  nwr["highway"="trailhead"](around:{radius},{a});
  nwr["tourism"~"^(camp_site|caravan_site|hotel|motel|guest_house|resort|chalet)$"](around:{radius},{a});
  nwr["leisure"~"^(resort)$"](around:{radius},{a});
);
out center tags;"""


def extras_queries(pts, radius=RADIUS_M):
    """Rivers/bridges' water, lakes, places, fuel/trailheads/resorts for the whole corridor, in chunks."""
    qs = []
    for k, ch in enumerate(chunks(pts, 30.0)):
        a = _around(ch)
        q = f"""[out:json][timeout:170];
(
  way["waterway"~"^(river|canal)$"](around:{radius},{a});
  way["natural"="water"]["water"~"lake|reservoir"](around:{radius},{a});
  relation["natural"="water"]["water"~"lake|reservoir"](around:{radius},{a});
  node["place"~"^(city|town|village|hamlet|locality)$"](around:{radius},{a});
  nwr["amenity"="fuel"](around:{radius},{a});
  nwr["highway"="trailhead"](around:{radius},{a});
  nwr["tourism"~"^(camp_site|caravan_site|hotel|motel|guest_house|resort|chalet)$"](around:{radius},{a});
  nwr["leisure"~"^(resort)$"](around:{radius},{a});
);
out center tags;"""
        qs.append((f"extra_{k:02d}", q, ch))
    return qs


Q_101 = f"""[out:json][timeout:120];
way["highway"]["ref"~"(^|;)US 101($|;)"]({BBOX_101[0]},{BBOX_101[1]},{BBOX_101[2]},{BBOX_101[3]});
out geom tags;"""

# spur routes named in the brief: SR 112 (Joyce / Neah Bay), SR 110 (La Push), SR 113 (Sappho-Clallam Bay)
Q_SPURS = """[out:json][timeout:120];
way["highway"]["ref"~"(^|;)(SR 112|SR 110|SR 113|SR 117|SR 109)($|;)"](47.85,-124.75,48.45,-123.4);
out geom tags;"""


def _query_for(name, ch, radius=RADIUS_M):
    a = _around(ch)
    if name.startswith("extra"):
        return extras_queries_for(a, radius)
    return f"""[out:json][timeout:170];
(
  way["highway"](around:{radius},{a});
);
out geom tags;"""


def fetch_split(name, q, ch, d, offline, log, depth=0):
    """Fetch one chunk (cached). The public servers drop many connections, so retry patiently; a chunk is only split
    in halves if the server says the query itself is too heavy (timeout / out-of-memory remark)."""
    try:
        return [overpass(q, name, d, offline, log, attempts=40)]
    except EnvError as e:
        heavy = "timeout" in str(e).lower() or "memory" in str(e).lower()
        if offline or not heavy or depth >= 3 or len(ch) < 20:
            raise
        mid = len(ch) // 2
        log(f"  {name}: query too heavy for the server, splitting into two halves")
        out = []
        for tag, part in (("a", ch[:mid + 1]), ("b", ch[mid:])):
            out += fetch_split(name + tag, _query_for(name, part), part, d, offline, log, depth + 1)
        return out


SPUR_AREAS = [
    # name, bbox (s, w, n, e), ref regex, radius m
    ("spur_joyce", (48.05, -123.85, 48.20, -123.40), "SR 112", 2500),
    ("spur_clallambay", (48.15, -124.45, 48.35, -123.85), "SR (112|113)", 2500),
    ("spur_neahbay", (48.30, -124.75, 48.45, -124.40), "SR 112", 2500),
    ("spur_lapush", (47.85, -124.65, 48.00, -124.30), "SR 110", 2500),
]


def spur_queries():
    out = []
    for name, bb, ref, rad in SPUR_AREAS:
        b = ",".join(str(x) for x in bb)
        out.append((name, f"""[out:json][timeout:170];
way["highway"]["ref"~"(^|;){ref}($|;)"]({b})->.s;
way["highway"](around.s:{rad})({b});
out geom tags;"""))
    return out


def fetch_spurs(data_dir=None, offline=False, log=print):
    d = data_dir or DATA_DIR
    for name, q in spur_queries():
        log(f"[osm] {name}")
        overpass(q, name, d, offline, log)


def fetch_all(data_dir=None, offline=False, log=print, only=None):
    """Download everything (cached). Returns the paths. Safe to re-run; resumes from the cache."""
    d = data_dir or DATA_DIR
    log(f"[osm] cache dir {d}")
    doc = overpass(Q_101, "us101_ways", d, offline, log)
    pts = route_101(doc)
    km = polyline_length_m(pts) / 1000.0
    log(f"[osm] US 101 route Port Angeles -> Hoquiam: {len(pts)} points, {km:.1f} km")
    with open(os.path.join(d, "route_us101.json"), "w") as f:
        json.dump({"license": ATTRIBUTION, "points": pts, "length_km": round(km, 2)}, f)
    qs = chunk_queries(pts) + extras_queries(pts)
    for n, (name, q, ch) in enumerate(qs, 1):
        if only and not name.startswith(only):
            continue
        log(f"[osm] ({n}/{len(qs)}) {name}")
        fetch_split(name, q, ch, d, offline, log)
    fetch_spurs(d, offline, log)
    write_notices(d)
    return d


def write_notices(d):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "LICENSE_OSM.md"), "w") as f:
        f.write("# OpenStreetMap data (cached)\n\n"
                "(c) OpenStreetMap contributors. The data is available under the Open Database License (ODbL 1.0):\n"
                "https://www.openstreetmap.org/copyright and https://opendatacommons.org/licenses/odbl/1-0/\n\n"
                "These files are raw Overpass API responses for a corridor about 4 km either side of US 101 from Port\n"
                "Angeles to Hoquiam, WA (plus SR 112/110/113 spurs). region_sim uses them **only as a statistical and\n"
                "structural reference** (junction spacing, road-class mix, dead-end ratios...) to build the corridor\n"
                "profile `region_sim/profiles/olympic_101.json`. The generator produces original, invented road\n"
                "networks; raw OSM geometry is not shipped into the game. If you redistribute this folder, keep this\n"
                "notice (share-alike applies to the database).\n")
