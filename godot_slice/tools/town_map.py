#!/usr/bin/env python3
"""Harbor End town map: ONE source of truth.

Writes:
  scripts/town_data.gd          (consts the Godot TownBuilder reads)
  docs/harbor_end_map.png       (top-down map)
  docs/harbor_end_map_ascii.txt (ASCII map)

Coordinates are Godot metres: +x east, +z SOUTH (north = up on the map = -z).
The existing Cafe Row block sits at the origin (x -40..40, z -22..21).
Everything is original and fictional; Bullworth was only a layout guide.
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- districts (map colours + blurbs) ----------------
DISTRICTS = [
    # name, x1, z1, x2, z2, colour, chunk, blurb   (drawn in this order: later ones on top)
    ["Ferry Landing (harbor + waterfront)", -255, 9, 165, 160, "#7fe7e0", "waterfront", "Shore Drive, the boardwalk and seawall, the pier with the Tide Clock, the ferry slip, the fish bar, kayak rentals, the Harbor Transit depot and the Tideline skate spot."],
    ["Cedar Spur Yards (industrial + tech edge)", -350, -252, -255, 56, "#c9b6ff", "yards", "Warehouses, a salvage yard, loading docks, an old rail spur (long grind rails), and KettleCloud DC-1, a little server building that hosts HarborNet (fictional)."],
    ["Larkspur Heights (residential hill)", -232, -248, -75, -15, "#b9f27c", "heights", "Stepped streets of houses on a hill, a cul-de-sac, and Hilltop Park with a basketball court. Retaining walls are ledges."],
    ["College Hill (Harbor State College)", -40, -292, 165, -150, "#8fd3ff", "college", "Harbor State's campus sits on a low hill: Learning Commons, the shabby Annex B, the Rec Center, the brand-new Cedar Hall dorms, a parking deck. Hill Stairs drop down to downtown."],
    ["Old Mill Square (downtown)", 45, -112, 165, 54, "#ffd36b", "downtown", "Civic Hall, the Lyric theater, the old video store (now a vape-and-phone shop), Night Owl Diner, the library. The plaza is the town's skate spot."],
    ["Cafe Row", -40, -22, 42, 22, "#f6a37a", "caferow", "The first zone: Harbor Coin Laundry, Jules's apartment, Cafe Row Coffee, the last-bus stop."],
]

# ---------------- roads: [x1, z1, x2, z2, width, name] (axis aligned, y from ground) ----------------
ROADS = [
    [-263, 4.5, 154.5, 4.5, 9, "Front St"],          # Cafe Row's street, now runs the length of town
    [150, 4.5, 150, -254.5, 9, "College Ave"],
    [154.5, -250, -267.5, -250, 9, "Ridge Rd"],
    [-263, -254.5, -263, 61.5, 9, "Yard Rd"],
    [-267.5, 57, 154.5, 57, 9, "Shore Dr"],
    [-63, 4.5, -63, 57, 9, "Ferry Way"],
    [45, -110, 45, 57, 7, "Dock Rd"],
    [95, 4.5, 95, -110, 7, "Pine St"],
    [45, -55, 150, -55, 7, "Mill St"],
    [45, -110, 150, -110, 7, "Upper St"],
    [-150, 4.5, -150, -250, 7, "Larkspur Ave"],
    [-150, -95, -95, -95, 6, "Larkspur Ct"],
]

# ---------------- raised ground ----------------
# platforms: [x1, z1, x2, z2, top_y, colour, name]
PLATFORMS = [
    [-40, -292, 165, -150, 6.0, "#9fd8a8", "College Hill"],
    # Larkspur Heights terraces (split around the Larkspur Ave corridor x -156..-144)
    [-232, -130, -156, -60, 2.5, "#a8e08a", "Heights T2 W"], [-144, -130, -75, -60, 2.5, "#a8e08a", "Heights T2 E"], [-156, -122, -144, -68, 2.5, "#a8e08a", "Heights T2 C"],
    [-232, -200, -156, -130, 5.0, "#b5e894", "Heights T3 W"], [-144, -200, -75, -130, 5.0, "#b5e894", "Heights T3 E"], [-156, -192, -144, -138, 5.0, "#b5e894", "Heights T3 C"],
    [-232, -240, -156, -200, 2.5, "#a8e08a", "Heights T4 W"], [-144, -240, -75, -200, 2.5, "#a8e08a", "Heights T4 E"], [-156, -232, -144, -208, 2.5, "#a8e08a", "Heights T4 C"],
    # waterfront boardwalk + pier
    [-262, 64, 160, 78, 0.4, "#d9b38c", "Boardwalk"],
    [-156, 78, -144, 152, 0.6, "#d9b38c", "Pier"],
    # Yards loading docks
    [-292, -38, -270, -6, 1.2, "#b9b2c9", "Loading dock"],
    [-292, -178, -284, -122, 1.2, "#b9b2c9", "Salvage dock"],
]
# ramps: [x1, z1, x2, z2, y_start, y_end, axis] ; axis "z-": y_start at z2 (south edge) rising to y_end at z1 (north)
#                                                   "x-": y_start at x2 (east edge) to y_end at x1 (west)
RAMPS = [
    [140, -150, 162, -110, 0.0, 6.0, "z-", "College Ave ramp"],
    [-80, -262, -40, -238, 0.0, 6.0, "x+", "Ridge Rd ramp"],      # x+: y_start at x1 (west) rising to y_end at x2 (east)
    [-156, -68, -144, -52, 0.0, 2.5, "z-", "Larkspur ramp 1"],
    [-156, -138, -144, -122, 2.5, 5.0, "z-", "Larkspur ramp 2"],
    [-156, -208, -144, -192, 5.0, 2.5, "z-", "Larkspur ramp 3"],
    [-156, -248, -144, -232, 2.5, 0.0, "z-", "Larkspur ramp 4"],
    [-262, 58, -246, 64, 0.0, 0.4, "z+", "Boardwalk ramp W"],     # z+: y_start at z1 (north) to y_end at z2 (south)
    [-70, 61.5, -56, 64, 0.0, 0.4, "z+", "Boardwalk ramp"],
    [40, 61.5, 50, 64, 0.0, 0.4, "z+", "Boardwalk ramp E"],
    [-156, 74, -144, 78, 0.4, 0.6, "z+", "Pier ramp"],
]
# stairs (visual steps + smooth collider): [x1, x2, z_top, z_bottom, y_top, y_bottom, name]
STAIRS = [
    [52, 68, -150, -130, 6.0, 0.0, "Hill Stairs"],
    [-120, -112, -130, -122, 5.0, 2.5, "Heights steps"],
]

def ramp_y(r, x, z):
    x1, z1, x2, z2, a, b, ax = r[:7]
    if ax == "z-":
        t = (z2 - z) / (z2 - z1)
    elif ax == "z+":
        t = (z - z1) / (z2 - z1)
    elif ax == "x+":
        t = (x - x1) / (x2 - x1)
    else:
        t = (x2 - x) / (x2 - x1)
    return a + (b - a) * max(0.0, min(1.0, t))

def ground_y(x, z):
    for r in RAMPS:
        if r[0] <= x <= r[2] and r[1] <= z <= r[3]:
            return ramp_y(r, x, z)
    for s in STAIRS:
        if s[0] <= x <= s[1] and s[2] <= z <= s[3]:
            t = (z - s[2]) / (s[3] - s[2])
            return s[4] + (s[5] - s[4]) * t
    y = 0.0
    for p in PLATFORMS:
        if p[0] <= x <= p[2] and p[1] <= z <= p[3]:
            y = max(y, p[4])
    return y

# ---------------- buildings: [chunk, cx, cz, w, d, h, colour, label, neon, face] ----------------
# face = side the sign faces: n/s/e/w. Ground y comes from ground_y().
B = []
def bld(chunk, cx, cz, w, d, h, col, label="", neon="#ff40bf", face="s"):
    B.append([chunk, cx, cz, w, d, h, col, label, neon, face])

# downtown, north of Front St
bld("downtown", 110, -16, 20, 14, 9, "#c58bf0", "THE LYRIC", "#ffcc40", "s")
bld("downtown", 133, -16, 12, 12, 5, "#7fb8ff", "VAPE + PHONE\n(used to be VIDEO VAULT)", "#b3ff33", "s")
bld("downtown", 125, -40, 18, 12, 5, "#ff9a7a", "NIGHT OWL DINER", "#33f2ff", "n")
bld("downtown", 106, -40, 10, 12, 6, "#ffd36b", "SPINS records", "#ff40bf", "n")
bld("downtown", 70, -84, 30, 20, 12, "#f4f0ff", "CIVIC HALL", "#33f2ff", "s")
bld("downtown", 122, -84, 26, 20, 9, "#9fe3c6", "PUBLIC LIBRARY", "#ffcc40", "s")
bld("downtown", 54, -68, 6, 10, 7, "#ffb3d9", "", "#ff40bf", "e")
# downtown south of Front St
bld("downtown", 62, 18, 14, 12, 6, "#ffe0a3", "HARBOR BAKERY", "#ff40bf", "n")
bld("downtown", 80, 18, 12, 12, 8, "#a3d8ff", "APTS", "#33f2ff", "n")
bld("downtown", 62, 40, 14, 12, 7, "#d6b3ff", "", "#33f2ff", "n")
# Cafe Row's west neighbours on Front St
bld("waterfront", -30, 30, 12, 10, 6, "#ffcf9e", "LAUNDRY TOO\n(Dot's cousin)", "#33f2ff", "n")
bld("waterfront", -95, 22, 16, 12, 9, "#b3e0ff", "HARBOR VIEW APTS", "#ffcc40", "n")
bld("waterfront", -120, 40, 14, 12, 6, "#ffd1e8", "", "#ff40bf", "n")
bld("waterfront", -190, 22, 18, 12, 5, "#fff0a8", "FUEL + SNAX", "#ff40bf", "n")
bld("waterfront", -225, 34, 22, 14, 7, "#a8f0ff", "SPUR LABS coworking", "#b3ff33", "n")
# waterfront, on the boardwalk
bld("waterfront", -120, 70.5, 9, 7, 4, "#ffffff", "GULL & GALLEY fish bar", "#33f2ff", "n")
bld("waterfront", -40, 70.5, 8, 6, 3.5, "#ffe066", "KAYAKS", "#ff40bf", "n")
bld("waterfront", -205, 70.5, 8, 6, 3.5, "#9fe3ff", "BAIT + TACKLE", "#ffcc40", "n")
bld("waterfront", 20, 70.5, 10, 6, 4, "#ffb3c6", "HARBOR ICE CREAM", "#b3ff33", "n")
# Larkspur Heights houses (small boxes on terraces)
HOUSE_COLS = ["#ffd9e6", "#d9f2ff", "#fff2bf", "#e6ffd9", "#efe0ff", "#ffe6cc"]
k = 0
for z in [-35, -82, -110, -150, -180, -222]:
    for x in [-215, -192, -169, -131, -108, -86]:
        if z in (-150, -180) and x in (-108, -86):
            continue  # Hilltop Park
        if z == -110 and x in (-131, -108):
            continue  # cul-de-sac turning circle
        bld("heights", x, z, 13, 11, 4.5 + (k % 3) * 0.8, HOUSE_COLS[k % len(HOUSE_COLS)], "", "#ffcc40", "e" if x < -150 else "w")
        k += 1
# College Hill (plateau y=6)
bld("college", 40, -200, 40, 24, 10, "#f7fbff", "LEARNING COMMONS", "#33f2ff", "s")
bld("college", 112, -176, 18, 14, 6, "#9a92ad", "ANNEX B\n(temporary since 1979)", "#b3ff33", "s")
bld("college", -12, -186, 26, 22, 9, "#ffd0b3", "REC CENTER", "#ff40bf", "e")
bld("college", 60, -274, 32, 14, 18, "#ffffff", "CEDAR HALL dorms\n(opening this fall!)", "#ffcc40", "s")
bld("college", 126, -274, 30, 20, 8, "#d0d4e0", "PARKING", "#33f2ff", "s")
bld("college", 0, -274, 20, 14, 7, "#bfe6ff", "MAKER LAB", "#ff40bf", "s")
# Cedar Spur Yards
bld("yards", -315, -200, 46, 30, 10, "#c9c2d9", "WAREHOUSE 3", "#ffcc40", "e")
bld("yards", -315, -150, 46, 30, 12, "#b8c7d9", "HARBOR SALVAGE", "#ff40bf", "e")
bld("yards", -315, -78, 40, 26, 8, "#e6f2ff", "KETTLECLOUD DC-1\nHarborNet node (sandbox)", "#33f2ff", "e")
bld("yards", -315, -22, 40, 30, 9, "#d9c9b3", "SPUR FREIGHT", "#ffcc40", "e")
bld("yards", -215, -15, 30, 16, 6, "#c2f0e0", "FOOD TRUCK LOT", "#b3ff33", "s")
# transit depot (shed over Ferry Way: buses leave/enter here)
DEPOT = [-63, 25, 18, 26, 6.5]   # cx, cz, w, d, h

# ---------------- skate + route features ----------------
# rails: [x1, y1, z1, x2, y2, z2] absolute (ground + height already added)
RAILS = []
# ledges (grindable + climbable boxes): [cx, cz, w, d, h, colour]
LEDGES = []
# quarter pipes: [cx, cz, width, height, face]  (face = direction a rider rolls toward to go up it)
QPIPES = []
def rail(x1, z1, x2, z2, h=0.55, y1=None, y2=None):
    a = ground_y(x1, z1) if y1 is None else y1
    b = ground_y(x2, z2) if y2 is None else y2
    RAILS.append([x1, a + h, z1, x2, b + h, z2])
def ledge(cx, cz, w, d, h, col="#f4f0ff"):
    LEDGES.append([cx, cz, w, d, h, col])

# Mill Square plaza (downtown skate spot): x 52..90, z -50..-6
ledge(60, -20, 10, 1.2, 0.5); ledge(80, -20, 10, 1.2, 0.5); ledge(70, -40, 18, 1.4, 0.45)
ledge(57, -33, 1.2, 8, 0.6); ledge(86, -33, 1.2, 8, 0.6)
ledge(70, -30, 6, 6, 0.25, "#ffd36b")    # manual pad
rail(62, -10, 78, -10, 0.55); rail(64, -46, 76, -46, 0.4)
# Hill Stairs: handrails both sides + a centre hubba ledge
rail(52.5, -150, 52.5, -130, 0.9); rail(67.5, -150, 67.5, -130, 0.9); rail(60, -150, 60, -130, 0.6)
# College quad ledges
ledge(80, -165, 14, 1.2, 0.5); ledge(80, -230, 14, 1.2, 0.5); ledge(100, -200, 1.2, 14, 0.5)
# Tideline skate spot (south of Front St, east of the bakery)
QPIPES += [[108, 22, 12, 1.8, "s"], [108, 46, 12, 1.8, "n"]]
ledge(124, 34, 10, 2.4, 0.5, "#ffd36b"); rail(98, 34, 116, 34, 0.5); rail(132, 26, 132, 44, 0.45)
# Cedar Spur rail spur: two long rails along x=-282 (tracks), just proud of the ground
rail(-283, -240, -283, 50, 0.18); rail(-281.5, -240, -281.5, 50, 0.18)
# shipping containers (climbable)
for i, (cx, cz) in enumerate([(-300, 30), (-300, 37), (-308, 30), (-300, 30.0)]):
    pass
CONTAINERS = [[-302, 26, 12, 2.6, 2.6, "#ff7a59"], [-302, 32, 12, 2.6, 2.6, "#4fb3ff"], [-302, 29, 12, 2.6, 2.6, "#b3ff33", 2.6],
              [-318, 26, 12, 2.6, 2.6, "#ffcc40"], [-240, -40, 12, 2.6, 2.6, "#ff40bf"]]
# seawall railing (vault/grind) and pier rails
rail(-262, 77.6, 160, 77.6, 1.0)
rail(-155.6, 78, -155.6, 152, 1.0); rail(-144.4, 78, -144.4, 152, 1.0)

# ---------------- bus loop (one line, all districts) ----------------
BUS_LOOP = [[-13, 2.6], [152.25, 2.6], [152.25, -252.25], [-265.25, -252.25], [-265.25, 59.25], [-60.75, 59.25], [-60.75, 2.6]]   # Dec 11 systems pass: right-hand lanes (Front St stays a one-way with a kerbside bus lane)
BUS_STOPS = [   # name, x, z (on the loop), sidewalk spot x, z
    ["Cafe Row", -13, 2.6, -13.5, -2.5],
    ["Old Mill Square", 100, 2.6, 100, -2.0],
    ["College Hill", 152.25, -200, 157.5, -200],   # Dec 11: northbound right lane, shelter on the east kerb (mid-block crosswalk to campus)
    ["Larkspur Heights", -140, -252.25, -140, -257.0],   # Dec 11: westbound right lane, shelter on the north kerb, east of the Larkspur Ave junction
    ["Cedar Spur Yards", -265.25, -60, -270.0, -60],   # Dec 11: southbound right lane, shelter on the west kerb
    ["Ferry Landing", -150, 59.25, -150, 63.5],
]

# ---------------- town spots for town NPCs ----------------
# name: [x, z, hidden, use(face_x, face_z, act)]  y from ground_y
SPOTS = {
    "plaza_bench": [66, -26, False, [70, -30, "sit"]],
    "plaza_ledge": [70, -36, False, [70, -40, "watch"]],
    "diner_booth": [125, -32.5, False, [125, -40, "gesture"]],
    "diner_inside": [125, -40, True, None],
    "lyric_marquee": [110, -7.5, False, [110, -16, "watch"]],
    "video_store": [133, -8.5, False, [133, -16, "gesture"]],
    "civic_steps": [70, -72.5, False, [70, -60, "gesture"]],
    "library_desk": [122, -72.5, False, [122, -84, "watch"]],
    "bakery_counter": [62, 10.5, False, [62, 18, "gesture"]],
    "quad_bench": [80, -168, False, [80, -200, "sit"]],
    "commons_steps": [40, -186, False, [40, -200, "gesture"]],
    "annex_door": [112, -167.5, False, [112, -176, "gesture"]],
    "dorm_lobby": [60, -265.5, False, [60, -274, "watch"]],
    "dorm_inside": [60, -274, True, None],
    "maker_lab": [0, -265.5, False, [0, -274, "gesture"]],
    "rec_center": [2.5, -186, False, [-12, -186, "watch"]],
    "hoops": [-97, -165, False, [-97, -180, "gesture"]],
    "porch_a": [-183, -35, False, [-192, -35, "sit"]],
    "porch_b": [-98, -82, False, [-86, -82, "sit"]],
    "home_a": [-192, -35, True, None],
    "home_b": [-86, -82, True, None],
    "ct_mailbox": [-104, -99.4, False, [-104, -101, "gesture"]],
    "yard_dock": [-288, -22, False, [-315, -22, "gesture"]],
    "dc_gate": [-292, -78, False, [-315, -78, "watch"]],
    "salvage_pile": [-288, -150, False, [-315, -150, "gesture"]],
    "food_trucks": [-215, -5, False, [-215, -15, "gesture"]],
    "spur_labs": [-225, 25, False, [-225, 34, "watch"]],
    "fish_bar": [-120, 65.5, False, [-120, 70.5, "gesture"]],
    "kayak_hut": [-40, 66, False, [-40, 70.5, "gesture"]],
    "pier_end": [-150, 146, False, [-150, 160, "watch"]],
    "boardwalk_bench": [-80, 72, False, [-80, 90, "sit"]],
    "ferry_slip": [-152, 140, False, [-166, 140, "watch"]],
    "tideline_spot": [116, 34, False, [108, 34, "watch"]],
    "ice_cream": [20, 66, False, [20, 70.5, "gesture"]],
    "depot_office": [-52, 25, False, [-63, 25, "gesture"]],
    "depot_inside": [-52, 30, True, None],
    "town_edge_w": [-345, 4.5, True, None],
    "town_edge_e": [162, -2, True, None],
}

# ---------------- NPC walking graph (sidewalk lanes, NE side of every road) ----------------
def build_graph():
    nodes, edges = [], set()
    def node(x, z):
        for i, (nx, nz) in enumerate(nodes):
            if abs(nx - x) < 1.0 and abs(nz - z) < 1.0:
                return i
        nodes.append((x, z))
        return len(nodes) - 1
    hs = [r for r in ROADS if r[1] == r[3]]
    vs = [r for r in ROADS if r[0] == r[2]]
    def off(r): return r[4] / 2 + 1.5
    for r in hs:
        z0, o = r[1], off(r)
        xa, xb = sorted([r[0], r[2]])
        pts = {xa: None, xb: None}
        for v in vs:
            za, zb = sorted([v[1], v[3]])
            if xa - 1 <= v[0] <= xb + 1 and za - 6 <= z0 <= zb + 6:
                pts[v[0] + off(v)] = None
        x = xa
        while x < xb:
            pts[x] = None
            x += 30
        xs = sorted(pts)
        ids = [node(x, z0 - o) for x in xs]
        for a, b in zip(ids, ids[1:]):
            if a != b: edges.add((min(a, b), max(a, b)))
    for v in vs:
        x0, o = v[0], off(v)
        za, zb = sorted([v[1], v[3]])
        pts = {za: None, zb: None}
        for h in hs:
            xa, xb = sorted([h[0], h[2]])
            if xa - 6 <= x0 <= xb + 6 and za - 1 <= h[1] <= zb + 1:
                pts[h[1] - off(h)] = None
        z = za
        while z < zb:
            pts[z] = None
            z += 30
        zs = sorted(pts)
        ids = [node(x0 + o, z) for z in zs]
        for a, b in zip(ids, ids[1:]):
            if a != b: edges.add((min(a, b), max(a, b)))
    # hill stairs: Upper St (z=-110) up to the quad
    a = node(60, -114.5); b = node(60, -156)
    edges.add((min(a, b), max(a, b)))
    # connect the stairs nodes onto the lanes they sit beside
    def nearest(i):
        best, bd = None, 1e9
        for j, (x, z) in enumerate(nodes):
            if j == i: continue
            d = math.hypot(x - nodes[i][0], z - nodes[i][1])
            if d < bd: best, bd = j, d
        return best
    for i in (a, b):
        j = nearest(i)
        edges.add((min(i, j), max(i, j)))
    # boardwalk + pier lane
    bw = [node(x, 71) for x in (-250, -200, -150, -100, -60, -20, 20, 60, 100, 150)]
    for p, q in zip(bw, bw[1:]): edges.add((min(p, q), max(p, q)))
    pier = [node(-150, 71), node(-150, 110), node(-150, 146)]
    for p, q in zip(pier, pier[1:]): edges.add((min(p, q), max(p, q)))
    for i in (bw[0], bw[3], bw[4], bw[6], bw[-1]):
        j = min((j for j in range(len(nodes)) if abs(nodes[j][1] - (57 - 6)) < 1.0),
                key=lambda j: abs(nodes[j][0] - nodes[i][0]))
        edges.add((min(i, j), max(i, j)))
    return nodes, sorted(edges)

NODES, EDGES = build_graph()

# ---------------- outputs ----------------
def gd_val(v):
    if isinstance(v, bool): return "true" if v else "false"
    if v is None: return "null"
    if isinstance(v, (int, float)): return repr(round(float(v), 3))
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, (list, tuple)): return "[" + ", ".join(gd_val(x) for x in v) + "]"
    if isinstance(v, dict): return "{" + ", ".join(f"{json.dumps(k)}: {gd_val(x)}" for k, x in v.items()) + "}"
    raise TypeError(v)

def write_gd():
    out = ["class_name TownData", "extends RefCounted",
           "## GENERATED by tools/town_map.py: edit that file and re-run it, not this one.",
           "## Harbor End town map (original). +x east, +z south. Metres.", ""]
    for name, val in [("DISTRICTS", DISTRICTS), ("ROADS", ROADS), ("PLATFORMS", PLATFORMS), ("RAMPS", RAMPS),
                      ("STAIRS", STAIRS), ("BUILDINGS", B), ("DEPOT", DEPOT), ("RAILS", RAILS), ("LEDGES", LEDGES),
                      ("QPIPES", QPIPES), ("CONTAINERS", CONTAINERS), ("BUS_LOOP", BUS_LOOP), ("BUS_STOPS", BUS_STOPS),
                      ("SPOTS", SPOTS), ("GRAPH_NODES", [list(n) for n in NODES]), ("GRAPH_EDGES", [list(e) for e in EDGES])]:
        out.append(f"const {name} := {gd_val(val)}")
        out.append("")
    out.append("""static func ramp_y(r: Array, x: float, z: float) -> float:
	var t := 0.0
	match str(r[6]):
		"z-": t = (r[3] - z) / (r[3] - r[1])
		"z+": t = (z - r[1]) / (r[3] - r[1])
		"x+": t = (x - r[0]) / (r[2] - r[0])
		_: t = (r[2] - x) / (r[2] - r[0])
	return lerpf(r[4], r[5], clampf(t, 0.0, 1.0))

## Height of the walkable ground at (x, z): ramps, then stairs, then the highest platform.
static func ground_y(x: float, z: float) -> float:
	for r in RAMPS:
		if x >= r[0] and x <= r[2] and z >= r[1] and z <= r[3]:
			return ramp_y(r, x, z)
	for s in STAIRS:
		if x >= s[0] and x <= s[1] and z >= s[2] and z <= s[3]:
			return lerpf(s[4], s[5], (z - s[2]) / (s[3] - s[2]))
	var y := 0.0
	for p in PLATFORMS:
		if x >= p[0] and x <= p[2] and z >= p[1] and z <= p[3]:
			y = maxf(y, p[4])
	return y
""")
    path = os.path.join(ROOT, "scripts", "town_data.gd")
    open(path, "w").write("\n".join(out))
    print("wrote", path)

def write_png():
    S = 2.0  # px per metre
    X0, X1, Z0, Z1 = -360, 175, -300, 165
    W, H = int((X1 - X0) * S), int((Z1 - Z0) * S)
    pad_top = 70
    img = Image.new("RGB", (W, H + pad_top + 150), "#1b1036")
    d = ImageDraw.Draw(img)
    def P(x, z): return ((x - X0) * S, (z - Z0) * S + pad_top)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
        ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except OSError:
        f = fs = ft = ImageFont.load_default()
    # land, water
    d.rectangle([P(X0, Z0), P(X1, 78)], fill="#8fd98f")
    d.rectangle([P(X0, 78), P(X1, Z1)], fill="#3fa9e0")
    for dist in DISTRICTS:
        x1, z1, x2, z2, col = dist[1], dist[2], dist[3], min(dist[4], 78), dist[5]
        d.rectangle([P(x1, z1), P(x2, z2)], fill=col, outline="#2a1a55", width=2)
    for p in PLATFORMS:
        d.rectangle([P(p[0], p[1]), P(p[2], p[3])], outline="#2a1a55", width=1, fill=p[5])
    for r in RAMPS:
        d.rectangle([P(r[0], r[1]), P(r[2], r[3])], fill="#e9e3f5", outline="#5a4a85")
    for r in ROADS:
        w = r[4] / 2
        x1, x2 = sorted([r[0], r[2]]); z1, z2 = sorted([r[1], r[3]])
        d.rectangle([P(x1 - (w if x1 == x2 else 0), z1 - (w if z1 == z2 else 0)), P(x2 + (w if x1 == x2 else 0), z2 + (w if z1 == z2 else 0))], fill="#3a3352")
    pts = [P(x, z) for x, z in BUS_LOOP] + [P(*BUS_LOOP[0])]
    d.line(pts, fill="#ffcc33", width=4)
    for b in B:
        _, cx, cz, w, dd, h, col, label, neon, face = b
        d.rectangle([P(cx - w / 2, cz - dd / 2), P(cx + w / 2, cz + dd / 2)], fill=col, outline="#2a1a55")
    dx, dz, dw, ddp, _ = DEPOT
    d.rectangle([P(dx - dw / 2, dz - ddp / 2), P(dx + dw / 2, dz + ddp / 2)], outline="#ffcc33", width=3)
    # Cafe Row block buildings (from world_builder, roughly)
    for (x1, z1, x2, z2, col) in [(-6, -14, 6, -4, "#61c7db"), (10, -12, 20, -4, "#f5856b"), (-27.5, -13, -20.5, -3, "#99bff2"),
                                   (24.5, -13, 31.5, -3, "#e680b3"), (-20, 13, -12, 21, "#8c73e6"), (-9.5, 13, -2.5, 21, "#f2a659"), (13.5, 13, 22.5, 21, "#59b3a6")]:
        d.rectangle([P(x1, z1), P(x2, z2)], fill=col, outline="#2a1a55")
    for r in RAILS:
        d.line([P(r[0], r[2]), P(r[3], r[5])], fill="#ff3d6e", width=3)
    for l in LEDGES:
        d.rectangle([P(l[0] - l[2] / 2, l[1] - l[3] / 2), P(l[0] + l[2] / 2, l[1] + l[3] / 2)], outline="#ff3d6e", width=2)
    for q in QPIPES:
        d.rectangle([P(q[0] - q[2] / 2, q[1] - 2), P(q[0] + q[2] / 2, q[1] + 2)], fill="#ff3d6e")
    for s in BUS_STOPS:
        x, y = P(s[1], s[2])
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill="#ffcc33", outline="#1b1036", width=2)
        d.text((x + 10, y - 22), "BUS: " + s[0], fill="#1b1036", font=fs, stroke_width=2, stroke_fill="#fff6c8")
    for dist in DISTRICTS:
        cx = (dist[1] + dist[3]) / 2; cz = (dist[2] + min(dist[4], 78)) / 2
        name = dist[0].split(" (")[0]
        x, y = P(cx, cz)
        tw = d.textlength(name, font=f)
        d.text((x - tw / 2, y - 8), name, fill="#ffffff", font=f, stroke_width=3, stroke_fill="#2a1a55")
    for r in ROADS:
        x, y = P((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
        d.text((x + 4, y + 4), r[5], fill="#fff6c8", font=fs, stroke_width=2, stroke_fill="#3a3352")
    x, y = P(-150, 152); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill="#ffffff"); d.text((x + 8, y - 6), "Tide Clock", fill="#ffffff", font=fs)
    d.text((14, 14), "HARBOR END: original small-town map for Harbor State (greybox v1)", fill="#ffffff", font=ft)
    d.text((14, 46), "north is up · 1 grid square = 50 m · whole town ≈ 0.5 km × 0.45 km · skate across in about a minute", fill="#cfc6ff", font=fs)
    for gx in range(-350, 176, 50):
        d.line([P(gx, Z0), P(gx, Z1)], fill=(255, 255, 255), width=1) if False else None
    # legend
    ly = H + pad_top + 14
    items = [("#ffcc33", "Harbor Transit loop (one line, every district; last bus leaves Cafe Row 23:45)"),
             ("#ff3d6e", "HarborNet route edges: rails / ledges you can grind, climb or vault"),
             ("#e9e3f5", "ramps (roads that climb the hills)"), ("#3a3352", "streets"), ("#3fa9e0", "the harbor")]
    for i, (c, t) in enumerate(items):
        d.rectangle([14, ly + i * 24, 34, ly + i * 24 + 16], fill=c, outline="#ffffff")
        d.text((44, ly + i * 24), t, fill="#ffffff", font=fs)
    out = os.path.join(ROOT, "docs", "harbor_end_map.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)

def write_ascii():
    cols, rows = 107, 47  # 5 m per char wide, 10 m per row
    X0, Z0 = -355, -300
    grid = [[" "] * cols for _ in range(rows)]
    def put(x, z, ch, force=True):
        c = int((x - X0) / 5); r = int((z - Z0) / 10)
        if 0 <= c < cols and 0 <= r < rows and (force or grid[r][c] == " "):
            grid[r][c] = ch
    for r in range(rows):
        for c in range(cols):
            x, z = X0 + c * 5 + 2.5, Z0 + r * 10 + 5
            if z > 78:
                grid[r][c] = "~"
            else:
                ch = "."
                for dist in DISTRICTS:
                    if dist[1] <= x <= dist[3] and dist[2] <= z <= dist[4]:
                        ch = {"caferow": "c", "downtown": "d", "college": "h", "heights": "l", "yards": "y", "waterfront": "w"}[dist[6]]
                grid[r][c] = ch
    for b in B:
        put(b[1], b[2], "#")
    for rd in ROADS:
        x1, x2 = sorted([rd[0], rd[2]]); z1, z2 = sorted([rd[1], rd[3]])
        if z1 == z2:
            x = x1
            while x <= x2: put(x, z1, "="); x += 5
        else:
            z = z1
            while z <= z2: put(x1, z, "|"); z += 10
    for p in PLATFORMS[-4:-2]:
        z = p[1]
        while z <= p[3]: put((p[0] + p[2]) / 2, z, "+"); z += 10
    for s in BUS_STOPS:
        put(s[1], s[2], "B")
    put(-150, 150, "T"); put(-63, 25, "D"); put(70, -28, "S"); put(60, -140, "S"); put(108, 34, "S"); put(0, -8, "*")
    lines = ["".join(r) for r in grid]
    legend = """
HARBOR END (north up; 1 char = 5 m across, 1 row = 10 m down)
  c Cafe Row (first zone, * = Jules's laundromat + apartment)   d Old Mill Square downtown
  h College Hill / Harbor State College (raised 6 m)              l Larkspur Heights (terraced hill)
  y Cedar Spur Yards (industrial + KettleCloud DC-1)              w Ferry Landing waterfront   ~ harbor
  = | streets   # buildings   B bus stops on the Harbor Transit loop   D bus depot   T Tide Clock (pier)   S skate spots
"""
    out = os.path.join(ROOT, "docs", "harbor_end_map_ascii.txt")
    open(out, "w").write("\n".join(lines) + "\n" + legend)
    print("wrote", out)
    return "\n".join(lines) + "\n" + legend

def loop_length():
    L = 0.0
    pts = BUS_LOOP + [BUS_LOOP[0]]
    for (a, b), (c, d2) in zip(pts, pts[1:]):
        L += math.hypot(c - a, d2 - b)
    return L

if __name__ == "__main__":
    write_gd()
    write_png()
    write_ascii()
    print("bus loop length %.0f m, %d buildings, %d rails, %d ledges, %d graph nodes, %d edges" % (loop_length(), len(B), len(RAILS), len(LEDGES), len(NODES), len(EDGES)))
