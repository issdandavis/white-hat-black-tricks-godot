"""Labelled micro-path reference sheet (design study). Map data (c) OpenStreetMap contributors, ODbL. Not shipped."""
import json, collections, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import matplotlib.patheffects as pe
from osm_lib import *
S = json.load(open("micropath_stats.json"))
PANELS = [
 ("pa_downtown", "PORT ANGELES - downtown, Front / First St + Peabody Creek ravine",
  ["East Front Street", "West Front Street", "Front Street", "East 1st Street", "West 1st Street", "North Lincoln Street", "South Lincoln Street", "North Oak Street", "North Laurel Street"]),
 ("pa_101_lauridsen", "PORT ANGELES - Lauridsen Blvd / US-101 edge, Peabody Creek trails",
  ["East Lauridsen Boulevard", "West Lauridsen Boulevard", "East 8th Street", "South Race Street", "South Lincoln Street", "Park Avenue"]),
 ("sea_queen_anne", "SEATTLE - Queen Anne south slope: street-end stairways",
  ["Queen Anne Avenue North", "West Highland Drive", "Galer Street", "West Galer Street", "Taylor Avenue North"]),
 ("sea_capitol_howe", "SEATTLE - Eastlake / Capitol Hill: Howe + Blaine St stairs",
  ["Eastlake Avenue East", "Lakeview Boulevard East", "Boylston Avenue East", "Harvard Avenue East", "10th Avenue East"]),
 ("sea_beacon_hill", "SEATTLE - N Beacon Hill: stairs + dead ends at the greenbelt",
  ["Beacon Avenue South", "12th Avenue South", "15th Avenue South", "South Holgate Street", "South Massachusetts Street"]),
]
COL = {"arterial": ("#5b5f66", 3.2), "street": ("#8a8f96", 2.0), "service": ("#b9bcc0", 0.9), "alley": ("#9b4fd0", 1.8),
       "sidewalk": ("#1aa6b7", 0.8), "crossing": ("#1aa6b7", 0.8), "path": ("#2e8b3a", 1.6), "steps": ("#e0262b", 3.4)}
halo = [pe.withStroke(linewidth=3.2, foreground="white")]
fig = plt.figure(figsize=(24, 16.6), dpi=100, facecolor="#f4f2ec")
fig.text(0.012, 0.975, "Port Angeles + Seattle: unconventional walking routes (micro-paths) reference sheet", fontsize=25, weight="bold", color="#1c1d20")
fig.text(0.012, 0.952, "Graphy 2 design study for Harbor Valley, Dec 10 2026.  Map data (c) OpenStreetMap contributors (ODbL), reference only, not shipped.  Each panel ~1.2-1.7 km wide, north up.",
         fontsize=13, color="#4a4c50")
for i, (name, title, majors) in enumerate(PANELS):
    ax = fig.add_axes([0.012 + (i % 3) * 0.33, 0.485 - (i // 3) * 0.465, 0.315, 0.415])
    bounds, nodes, ntags, ways = load(f"osm_cache/{name}.osm"); P = proj(bounds)
    x0, y0 = P(bounds[0], bounds[1]); x1, y1 = P(bounds[2], bounds[3])
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal", adjustable="datalim"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_facecolor("#fbfaf7")
    deg = collections.Counter(); labels = {}
    for wid, nd, t in ways:
        pts = [P(*nodes[x]) for x in nd if x in nodes]
        if len(pts) < 2: continue
        if t.get("natural") in ("wood", "scrub") or t.get("leisure") == "park" or t.get("landuse") in ("forest",):
            if nd[0] == nd[-1]: ax.add_patch(Polygon(pts, closed=True, fc="#cfe6c4", ec="none", zorder=0))
        elif t.get("natural") == "water" and nd[0] == nd[-1]:
            ax.add_patch(Polygon(pts, closed=True, fc="#b9d8ee", ec="none", zorder=0))
        elif t.get("building") and nd[0] == nd[-1]:
            ax.add_patch(Polygon(pts, closed=True, fc="#d9d6cf", ec="#bdb9b0", lw=0.3, zorder=1))
        elif t.get("waterway") in ("stream", "river", "ditch", "canal"):
            xs, ys = zip(*pts); ax.plot(xs, ys, color="#2f7fd0", lw=2.2, zorder=2, solid_capstyle="round")
            if t.get("name"): labels.setdefault(("w", t["name"]), (pts, "#1d5fa8"))
        elif t.get("railway") in ("rail", "abandoned", "disused"):
            xs, ys = zip(*pts); ax.plot(xs, ys, color="#3a3a3a", lw=1.0, ls=(0, (4, 2)), zorder=2)
        c = classify(t)
        if c:
            for x in nd: deg[x] += 1
            col, lw = COL[c]; xs, ys = zip(*pts)
            ax.plot(xs, ys, color=col, lw=lw, zorder={"steps": 7, "path": 6, "alley": 5, "sidewalk": 4, "crossing": 4}.get(c, 3),
                    ls=(0, (3, 1.6)) if c == "path" and t.get("surface") in ("dirt", "ground", "gravel", "unpaved", "earth") else "-",
                    solid_capstyle="round")
            nm = t.get("name")
            if nm and c in ("arterial", "street") and nm in majors: labels.setdefault(("s", nm), (pts, "#222"))
            if c == "steps" and nm: labels.setdefault(("st", nm), (pts, "#b3141a"))
            if c == "path" and nm and len(nm) < 40: labels.setdefault(("p", nm), (pts, "#1f6b2a"))
    # dead ends (street / alley tips touching nothing else)
    de = 0
    for wid, nd, t in ways:
        if classify(t) not in ("street", "alley", "arterial"): continue
        for e in (nd[0], nd[-1]):
            if e in nodes and bounds[0] < nodes[e][0] < bounds[2] and bounds[1] < nodes[e][1] < bounds[3] and deg[e] == 1:
                x, y = P(*nodes[e]); ax.plot(x, y, marker="X", ms=9, mfc="#ffcc40", mec="#1c1d20", mew=1.2, zorder=9); de += 1
    for nid, t in ntags.items():
        if t.get("highway") in ("turning_circle", "turning_loop") and nid in nodes:
            x, y = P(*nodes[nid]); ax.plot(x, y, "o", ms=8, mfc="none", mec="#1c1d20", mew=1.4, zorder=9)
    # labels: longest few of each kind, placed at the polyline middle inside the view
    placed = []
    for (kind, nm), (pts, col) in sorted(labels.items(), key=lambda kv: -length(kv[1][0]))[:16]:
        mxg, myg = (x1 - x0) * 0.08, (y1 - y0) * 0.07
        inside = [p for p in pts if x0 + mxg < p[0] < x1 - mxg and y0 + myg < p[1] < y1 - myg * 0.6]
        if len(inside) < 2: continue
        mx, my = inside[len(inside) // 2]
        if any(math.dist((mx, my), q) < 120 for q in placed): continue
        placed.append((mx, my))
        a, b = inside[max(0, len(inside) // 2 - 1)], inside[min(len(inside) - 1, len(inside) // 2 + 1)]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        short = nm.replace("Street", "St").replace("Avenue", "Ave").replace("Boulevard", "Blvd").replace("North", "N").replace("South", "S").replace("East", "E").replace("West", "W")
        if kind == "st": short += " stairs"
        ax.text(mx, my, short, fontsize=11 if kind in ("s", "w") else 10.5, color=col, weight="bold", rotation=ang,
                ha="center", va="center", path_effects=halo, zorder=12, rotation_mode="anchor", clip_on=True)
    st = S[name]; lm = st["length_m"]
    ax.set_title(title, fontsize=14.5, weight="bold", loc="left", color="#1c1d20", pad=8, backgroundcolor="#f4f2ec")
    box = (f"stairs {lm.get('steps', 0)} m ({st['count'].get('steps', 0)} flights)   alleys {lm.get('alley', 0)/1000:.1f} km   "
           f"footpaths {lm.get('path', 0)/1000:.1f} km   sidewalks {lm.get('sidewalk', 0)/1000:.1f} km   dead-end tips {de}")
    ax.text(0.01, 0.012, box, transform=ax.transAxes, fontsize=10.5, color="#1c1d20", path_effects=halo, zorder=13)
    # 200 m scale bar
    sx, sy = x1 - 260, y0 + 60
    ax.plot([sx, sx + 200], [sy, sy], color="#1c1d20", lw=3, zorder=13); ax.text(sx + 100, sy + 22, "200 m", ha="center", fontsize=10, path_effects=halo, zorder=13)
    for s in ax.spines.values(): s.set_color("#9a968d")
# legend / findings panel
ax = fig.add_axes([0.672, 0.02, 0.315, 0.415]); ax.axis("off")
items = [("steps", "public stairway (often a street that turns into stairs)"), ("alley", "alley (service=alley): mid-block lane"),
         ("path", "footpath / trail (dashed = dirt or gravel)"), ("sidewalk", "mapped sidewalk"), ("street", "residential street"),
         ("arterial", "arterial / highway"), ("service", "driveway / parking aisle")]
for k, (c, label) in enumerate(items):
    col, lw = COL[c]; y = 0.95 - k * 0.058
    ax.plot([0.02, 0.11], [y, y], color=col, lw=lw + 1, ls=(0, (3, 1.6)) if c == "path" else "-", transform=ax.transAxes)
    ax.text(0.13, y, label, fontsize=13, va="center", transform=ax.transAxes)
y = 0.95 - 7 * 0.058
ax.plot(0.065, y, marker="X", ms=12, mfc="#ffcc40", mec="#1c1d20", mew=1.2, transform=ax.transAxes); ax.text(0.13, y, "dead end: street or alley tip that joins nothing", fontsize=13, va="center", transform=ax.transAxes)
y -= 0.058
ax.plot(0.065, y, "o", ms=11, mfc="none", mec="#1c1d20", mew=1.4, transform=ax.transAxes); ax.text(0.13, y, "mapped turning circle", fontsize=13, va="center", transform=ax.transAxes)
y -= 0.058
ax.plot([0.02, 0.11], [y, y], color="#2f7fd0", lw=3, transform=ax.transAxes); ax.text(0.13, y, "creek / stream", fontsize=13, va="center", transform=ax.transAxes)
find = ["WHAT WE BORROW (built into Harbor Valley):",
        "1  Seattle stairs continue the street they are named for (Galer St 118 steps,",
        "    E Blaine St 201, E Howe St): build a street-end stair up the campus bench.",
        "2  Port Angeles is alley-gridded: 18.9 km of alleys in the downtown box.",
        "    Give Main St a mid-block alley cut-through.",
        "3  Many streets stop at ravines and slopes (PA: E 3rd, W 5th; Beacon Hill: S Walker):",
        "    a dead-end barrier with a dirt desire path past it into the woods.",
        "4  PA sidewalks are patchy (9.7 km mapped vs 58 km on Queen Anne): a sidewalk",
        "    that ends at a curb ramp and gravel shoulder along the road.",
        "5  Peabody Creek cuts a wooded ravine right behind downtown with trails:",
        "    a between-buildings path dropping to our creek footbridge."]
for k, line in enumerate(find):
    ax.text(0.0, 0.33 - k * 0.032, line, fontsize=12.2 if k else 13.5, weight="bold" if k == 0 else "normal", color="#1c1d20", transform=ax.transAxes)
fig.savefig("pa_seattle_micropaths_sheet.png", dpi=100, facecolor=fig.get_facecolor()); print("saved")
