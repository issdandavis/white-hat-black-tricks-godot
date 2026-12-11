"""Reference district query (same maths as scripts/wk_district_map.gd). Graphy 2 World Graphics Kit, ours.
python3 district_query.py X Z   -> dominant id + weights"""
import json, math, os, sys
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
_MAP = None
def load(path=None):
    global _MAP
    if _MAP is None or path: _MAP = json.load(open(path or os.path.join(KIT, "districts", "district_map.json")))
    return _MAP
def _smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def edge_distance(d, x, z):
    s = d["shape"]; cx, cz = s["centre_xz"]; rx, rz = s["radii_xz"]; a = math.radians(-s.get("rot_deg", 0.0))
    px, pz = x - cx, z - cz; lx = px * math.cos(a) - pz * math.sin(a); lz = px * math.sin(a) + pz * math.cos(a)
    r = math.hypot(lx / rx, lz / rz)
    if r < 1e-6: return -min(rx, rz)
    return (r - 1.0) * math.hypot(lx, lz) / r
def query(x, z, m=None):
    m = m or load(); w = {}
    for d in m["districts"]:
        e = edge_distance(d, x, z); v = d.get("priority", 1.0) * _smooth(0.5 - e / d["blend_m"])
        if v > 0: w[d["id"]] = v
    tot = sum(w.values()); w0 = max(0.0, 1.0 - tot); w[m["fallback"]["id"]] = w0; tot += w0
    w = {k: v / tot for k, v in w.items() if v > 0}
    return max(w, key=w.get), w
if __name__ == "__main__":
    x, z = float(sys.argv[1]), float(sys.argv[2]); dom, w = query(x, z)
    print(dom, {k: round(v, 3) for k, v in sorted(w.items(), key=lambda kv: -kv[1])})
