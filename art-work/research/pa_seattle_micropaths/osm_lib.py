import xml.etree.ElementTree as ET, math
def load(path):
    r = ET.parse(path).getroot(); b = r.find("bounds")
    bounds = tuple(float(b.get(k)) for k in ("minlon", "minlat", "maxlon", "maxlat"))
    nodes = {}; ntags = {}
    for n in r.iter("node"):
        nodes[n.get("id")] = (float(n.get("lon")), float(n.get("lat")))
        t = {c.get("k"): c.get("v") for c in n.findall("tag")}
        if t: ntags[n.get("id")] = t
    ways = []
    for w in r.iter("way"):
        t = {c.get("k"): c.get("v") for c in w.findall("tag")}
        nd = [x.get("ref") for x in w.findall("nd")]
        ways.append((w.get("id"), nd, t))
    return bounds, nodes, ntags, ways
def proj(bounds):
    lon0 = (bounds[0] + bounds[2]) / 2; lat0 = (bounds[1] + bounds[3]) / 2
    kx = 111320 * math.cos(math.radians(lat0)); ky = 110540
    return lambda lon, lat: ((lon - lon0) * kx, (lat - lat0) * ky)
def length(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
CAR = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service",
       "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link"}
def classify(t):
    h = t.get("highway")
    if not h: return None
    if h == "steps": return "steps"
    if h == "footway" and t.get("footway") == "sidewalk": return "sidewalk"
    if h == "footway" and t.get("footway") == "crossing": return "crossing"
    if h in ("footway", "pedestrian", "path", "cycleway", "bridleway", "track"): return "path"
    if h == "service" and t.get("service") == "alley": return "alley"
    if h == "service": return "service"
    if h in ("primary", "secondary", "trunk", "primary_link", "secondary_link", "trunk_link", "motorway"): return "arterial"
    if h in CAR: return "street"
    return None
