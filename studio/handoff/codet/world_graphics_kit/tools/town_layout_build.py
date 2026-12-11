"""Graphy 2 World Graphics Kit: Harbor End Main St town layout + five PNW micro-paths (Dec 10; ours).
python3 town_layout_build.py -> districts/town_layout.json (read by scripts/town_builder.gd).
Design source: art-work/research/PA_SEATTLE_TOWN_MICROPATHS_DEC10.md (OSM study of Port Angeles + Seattle; reference only).
World: metres, +X east, +Z south, +Y up. Props face +Z at rot_y 0 (Codet convention)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..")
fe = json.load(open(os.path.join(KIT, "data", "features.json")))
road = [(p[0], p[2]) for p in fe["road"]["points_xyz"]]
def road_x(z):
    for (x0, z0), (x1, z1) in zip(road, road[1:]):
        if z0 <= z <= z1: return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return road[-1][0]
def road_rot(z):   # rot_y so local +Z runs along the road (southward)
    dx = road_x(z + 2) - road_x(z - 2); return round(math.degrees(math.atan2(dx, 4.0)), 2)
R = lambda v: round(v, 2)

# ---------------- Main St: E-W street at z 104..120 off the valley road, storefront rows both sides ----------------
W = {"town_storefront_brick": 10, "town_corner_shop_clapboard": 9, "town_walkup_apartments": 14, "town_utility_shopfront": 13}
D = {"town_storefront_brick": 14, "town_corner_shop_clapboard": 11, "town_walkup_apartments": 12, "town_utility_shopfront": 10}
S, C, A = "town_storefront_brick", "town_corner_shop_clapboard", "town_walkup_apartments"
buildings = []
def row(x0, seq, front_z, facing):   # facing -1: fronts face -Z (south row), +1: face +Z (north row)
    x = x0; k = 0
    for it in seq:
        if isinstance(it, (int, float)): x += it; continue
        w = W[it]; cz = front_z + (D[it] / 2) * (1 if facing < 0 else -1)
        b = {"prop": it, "xz": [R(x + w / 2), R(cz)], "rot_y": 180.0 if facing < 0 else 0.0}
        if it == S: b["sign_row"] = [0, 1, 2, 3, 1, 0, 2][k % 7]; b["awning"] = "red" if k % 3 == 1 else "green"; b["light"] = k % 2 == 0
        if it == C: b["sign_row"] = [1, 2][k % 2]; b["light"] = True
        buildings.append(b); x += w; k += 1
    return x
row(-46, [C, S, A, S, S, 3, A, S, S, S, 1, 6, C, S, A, S, S, C, 3, S, A, S], 124.0, -1)       # south row; gap 55..61 = Marquee Alley
row(-46, [S, A, S, C, 11, S, S, A, S, C, 9, S, A, S, S, C, 7, S, A, S], 100.0, +1)            # north row; cross lane at -3..8
main_st = {"street": {"x0": -52.0, "x1": 172.0, "z0": 104.0, "z1": 120.0}, "sidewalks": [{"x0": -48.0, "x1": 168.0, "z0": 100.0, "z1": 104.0},
           {"x0": -48.0, "x1": 168.0, "z0": 120.0, "z1": 124.0}], "streetlamps": [[x, 101.4, 0.0] for x in (2.0, 46.0, 90.0, 134.0)] +
           [[x, 122.6, 180.0] for x in (24.0, 112.0)]}

micropaths = []
# 1. Marquee Alley: mid-block alley cut-through between the south-row storefronts (Port Angeles alley grid)
ax = 58.0
micropaths.append({"id": "marquee_alley", "name": "Marquee Alley (mid-block cut-through)", "borrow": "Port Angeles downtown: 18.9 km of service=alley in a 1.6 km box; every block has a mid-block alley",
    "items": [{"prop": "alley_lane_segment", "xz": [ax, 129.2 + 10 * i], "rot_y": 0.0} for i in range(4)] + [
        {"prop": "utility_box_pair", "xz": [55.75, 133.5], "rot_y": 90.0}, {"prop": "alley_dumpster", "xz": [60.35, 142.5], "rot_y": -90.0},
        {"prop": "alley_dumpster", "xz": [55.7, 157.0], "rot_y": 90.0}, {"prop": "alley_lamp", "xz": [55.35, 148.0], "rot_y": 90.0, "lamp": True},
        {"prop": "alley_lamp", "xz": [60.65, 131.0], "rot_y": -90.0, "lamp": True}],
    "decals": [], "clearings": []})

# 2. Bench Street Stairs: a street that turns into a public stairway up the campus bench (Seattle: Galer / Howe / Blaine St)
p0 = (612.0, 135.0); d = (math.cos(math.radians(-30)), math.sin(math.radians(-30)))
stub = (p0[0] - d[0] * 5.15, p0[1] - d[1] * 5.15)
micropaths.append({"id": "bench_street_stairs", "name": "Bench Street Stairs (street-end public stairway)", "borrow": "Seattle stairways named for and continuing their street (Queen Anne 52 flights / 703 m; E Blaine St 201 steps; Howe St 388 steps)",
    "items": [{"prop": "alley_lane_segment", "xz": [R(stub[0]), R(stub[1])], "rot_y": R(math.degrees(math.atan2(d[0], d[1]))), "snap": "tilt", "half": [3.0, 5.0]}],
    "chains": [{"prop": "hillside_stair_flight", "start_xz": list(p0), "dir_xz": [R(d[0]), R(d[1])], "count": 9, "rise": 2.16, "run": 4.8}],
    "decals": [], "clearings": [[R(p0[0] + d[0] * s), R(p0[1] + d[1] * s), 7.0] for s in range(0, 44, 8)]})

# 3. Ravine Street dead end: stub off the valley road, chevron barrier, then a dirt desire path across the creek ditch into the woods
zs = 236.0; rx = road_x(zs); e0 = rx - 6.0
dpath = [(e0 - 11.5, zs + 2.6), (-58.0, zs + 4.5), (-74.0, zs + 9.0), (-92.0, zs + 15.0), (-110.0, zs + 22.0), (-128.0, zs + 30.0)]
def decals_along(pts, width, tex="dirt_path_decal", depth=6.0):
    out = []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        out.append({"tex": tex, "xz": [R((x0 + x1) / 2), R((z0 + z1) / 2)], "rot_y": R(math.degrees(math.atan2(x1 - x0, z1 - z0))), "size": [width, depth, R(L + 1.5)]})
    return out
micropaths.append({"id": "ravine_street_dead_end", "name": "Ravine Street dead end -> desire path", "borrow": "Port Angeles E 3rd / W 5th St and Beacon Hill S Walker St stop at ravines; Seattle 'East Newton Street End' gravel footway",
    "items": [{"prop": "alley_lane_segment", "xz": [R(e0 - 5.0), zs], "rot_y": 90.0, "snap": "tilt", "half": [3.0, 5.0]},
              {"prop": "dead_end_barrier", "xz": [R(e0 - 10.6), zs - 0.6], "rot_y": 90.0}],
    "decals": decals_along(dpath, 2.0), "clearings": [[R(e0 - 6.0), zs, 6.0]]})

# 4. Flats Road sidewalk that just ends: road-hugging sidewalk past the utility shopfronts, curb ramp, gravel shoulder
segs = []; z = -19.0
for i in range(13):
    segs.append({"prop": "sidewalk_segment", "xz": [R(road_x(z) + 7.2), R(z)], "rot_y": road_rot(z), "snap": "max_ground", "half": [1.0, 3.0]}); z -= 6.0
zr = z + 3.0 - 3.0
segs.append({"prop": "sidewalk_end_ramp", "xz": [R(road_x(zr) + 7.2), R(zr)], "rot_y": road_rot(zr), "snap": "max_ground", "half": [1.0, 2.5]})
for zc in (-28.0, -50.0, -78.0):
    buildings.append({"prop": "town_utility_shopfront", "xz": [R(road_x(zc) + 14.0), zc], "rot_y": -90.0, "light": True, "sign_row": 3})
micropaths.append({"id": "flats_road_sidewalk_end", "name": "Flats Road sidewalk that just ends", "borrow": "Port Angeles: 9.7 km of mapped sidewalk vs 58.4 km on Queen Anne in the same-size box; walks stop at a ramp and gravel",
    "items": segs, "decals": [{"tex": "gravel_wash_decal", "xz": [R(road_x(zr - 11.0) + 7.4), R(zr - 11.0)], "rot_y": 0.0, "size": [4.0, 3.0, 5.0]}], "clearings": []})

# 5. Creek cut-through: Main St continues west across the road as a path squeezed between two buildings, down timber steps to the footbridge
zc5 = 112.0; rw = road_x(zc5) - 6.0
buildings.append({"prop": S, "xz": [R(rw - 1.7 - 7.0), 103.0], "rot_y": 90.0, "sign_row": 0, "awning": "green", "light": True})
buildings.append({"prop": C, "xz": [R(rw - 1.7 - 5.5), 120.5], "rot_y": 90.0, "sign_row": 1, "light": True})
br = fe["bridge"]; th = math.radians(br["rot_y"]); half = br["span_m"] / 2
be = (br["x"] - math.sin(th) * half, br["z"] - math.cos(th) * half)
if be[0] < br["x"]: be = (br["x"] + math.sin(th) * half, br["z"] + math.cos(th) * half)    # the town-side (east) end
up = (1.0, -0.12); n = math.hypot(*up); up = (up[0] / n, up[1] / n)
st0 = (be[0] + up[0] * 0.6, be[1] + up[1] * 0.6)
top = (st0[0] + up[0] * 2.0 * 2, st0[1] + up[1] * 2.0 * 2)
cpath = [(rw + 0.5, zc5), (rw - 20.0, zc5), (-100.0, zc5 + 1.5), (-128.0, zc5 + 4.5), (R(top[0] + 1.5), R(top[1] - 0.2))]
micropaths.append({"id": "creek_cut_through", "name": "Creek Cut-Through (between buildings, down to the footbridge)", "borrow": "Port Angeles: Peabody Creek ravine runs behind downtown; trail steps and footbridge (WTA 2010 crew work)",
    "items": [], "chains": [{"prop": "timber_path_steps", "start_xz": [R(st0[0]), R(st0[1])], "dir_xz": [R(up[0]), R(up[1])], "count": 2, "rise": 1.0, "run": 2.0, "start_y": "bridge_deck"}],
    "decals": decals_along(cpath, 2.2), "clearings": [[R(top[0] - 4.0), R(top[1]), 5.0]]})

out = {"kit": "Graphy 2 World Graphics Kit", "version": "2026-12-10", "license": "original (ours)", "units": "metres, +X east, +Z south, +Y up",
       "note": "Main St + micro-paths. Real-place study is reference only (OSM ODbL, never shipped); all geometry/textures ours.",
       "bridge_east_end_xz": [R(be[0]), R(be[1])], "main_st": main_st, "buildings": buildings, "micropaths": micropaths}
json.dump(out, open(os.path.join(KIT, "districts", "town_layout.json"), "w"), indent=1)
print("buildings", len(buildings), "micropaths", len(micropaths), "bridge east end", be, "stairs top", (p0[0] + d[0] * 43.2, p0[1] + d[1] * 43.2))
