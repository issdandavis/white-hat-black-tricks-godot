import json, collections, sys
from osm_lib import *
out = {}
for n in ["pa_downtown", "pa_101_lauridsen", "sea_queen_anne", "sea_capitol_howe", "sea_beacon_hill"]:
    bounds, nodes, ntags, ways = load(f"osm_cache/{n}.osm"); P = proj(bounds)
    inside = lambda ll: bounds[0] <= ll[0] <= bounds[2] and bounds[1] <= ll[1] <= bounds[3]
    L = collections.Counter(); C = collections.Counter(); named_steps = []; named_paths = []
    deg = collections.Counter(); car_ends = []
    for wid, nd, t in ways:
        c = classify(t)
        if not c: continue
        pts = [P(*nodes[x]) for x in nd if x in nodes]
        if len(pts) < 2: continue
        L[c] += length(pts); C[c] += 1
        if c == "steps":
            named_steps.append((t.get("name", ""), round(length(pts)), t.get("step_count", ""), t.get("handrail", ""), t.get("incline", "")))
        if c == "path" and t.get("name"): named_paths.append((t.get("name"), t.get("highway"), round(length(pts)), t.get("surface", "")))
        for x in nd: deg[x] += 1
        deg[nd[0]] += 0
    # dead ends: endpoints of car streets (street/service/alley) that touch no other highway way, inside bbox
    for wid, nd, t in ways:
        c = classify(t)
        if c not in ("street", "alley", "arterial"): continue
        for e in (nd[0], nd[-1]):
            if e in nodes and inside(nodes[e]) and deg[e] == 1: car_ends.append((t.get("name", ""), c))
    ftn = collections.Counter(tuple(sorted(v.items()))[0] if False else (v.get("barrier") or v.get("highway") or ("noexit" if v.get("noexit") else None)) for v in ntags.values())
    ftn.pop(None, None)
    out[n] = {"length_m": {k: round(v) for k, v in L.items()}, "count": dict(C), "dead_end_street_tips": len(car_ends),
              "dead_end_names": collections.Counter(x[0] for x in car_ends).most_common(12), "steps": sorted(named_steps, key=lambda s: -s[1])[:12],
              "named_paths": sorted(set(named_paths), key=lambda s: -s[2])[:10], "point_features": dict(ftn.most_common(12))}
json.dump(out, open("micropath_stats.json", "w"), indent=1)
for k, v in out.items(): print("=====", k); print(json.dumps(v)[:1500])
