#!/usr/bin/env python3
"""Harbor End scale audit (v6 art direction).

Checks the town's real-world proportions against the spec in
scripts/art_direction.gd (ArtDirection.SCALE): street and sidewalk widths,
storeys, doors, stairs, rails, benches, lamps, trees, cars, bikes, the
player. Reads the generated map data (scripts/town_data.gd) and the art
constants straight out of the scripts, so it stays honest when they change.

Usage: python3 tools/scale_audit.py [--md docs/scale_audit.md]
Exit code 1 if anything is out of spec (so it can sit in tests/run_checks.sh).
"""
import json, math, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = lambda p: (ROOT / p).read_text()

def spec():
    src = S("scripts/art_direction.gd")
    block = src[src.index("const SCALE := {"):src.index("}", src.index("const SCALE := {"))]
    out = {}
    for k, v in re.findall(r'"(\w+)":\s*(\[[^\]]*\]|[0-9.]+)', block):
        out[k] = json.loads(v)
    return out

def data(name):
    m = re.search(r"const %s := (\[.*\])\n" % name, S("scripts/town_data.gd"))
    return json.loads(m.group(1))

RAMPS, STAIRS, PLATFORMS = data("RAMPS"), data("STAIRS"), data("PLATFORMS")

def ground_y(x, z):
    for r in RAMPS:
        if r[0] <= x <= r[2] and r[1] <= z <= r[3]:
            t = {"z-": (r[3] - z) / (r[3] - r[1]), "z+": (z - r[1]) / (r[3] - r[1]), "x+": (x - r[0]) / (r[2] - r[0])}.get(r[6], (r[2] - x) / (r[2] - r[0]))
            return r[4] + (r[5] - r[4]) * min(max(t, 0), 1)
    for s in STAIRS:
        if s[0] <= x <= s[1] and s[2] <= z <= s[3]:
            return s[4] + (s[5] - s[4]) * (z - s[2]) / (s[3] - s[2])
    y = 0.0
    for p in PLATFORMS:
        if p[0] <= x <= p[2] and p[1] <= z <= p[3]:
            y = max(y, p[4])
    return y

def num(path, pattern, group=1):
    m = re.search(pattern, S(path), re.S)
    if not m:
        raise SystemExit("scale_audit: pattern not found in %s: %s" % (path, pattern))
    return float(m.group(group))

rows = []   # (thing, measured, target, ok, note)
def check(thing, val, rng, note=""):
    lo, hi = (rng, math.inf) if not isinstance(rng, list) else rng
    ok = lo - 1e-6 <= val <= hi + 1e-6
    tgt = ("%.2f-%.2f" % (lo, hi)) if hi != math.inf else (">= %.2f" % lo)
    rows.append((thing, "%.2f" % val, tgt, ok, note))

def main():
    sp = spec()
    # --- streets
    for r in data("ROADS"):
        check("street width: %s" % r[5], r[4], sp["street_width"], "2 lanes of %.2f m" % (r[4] / 2 - 0.5))
    check("sidewalk width", num("scripts/town_builder.gd", r"Vector3\(len, 0\.1, ([0-9.]+)\) if horiz"), sp["sidewalk_width"])
    check("curb height", num("scripts/town_builder.gd", r"cm\.size = Vector3\(1, ([0-9.]+), 0\.2\)"), sp["curb_height"])
    for r in RAMPS:
        run = (r[3] - r[1]) if r[6] in ("z-", "z+") else (r[2] - r[0])
        check("road grade: %s" % r[7], abs(r[5] - r[4]) / run, [0.0, sp["road_grade_max"]], "rise %.1f m over %.0f m" % (abs(r[5] - r[4]), run))
    # --- stairs (visual steps; the collider is a smooth slab)
    riser_max = sp["stair_riser_target"]
    for s in STAIRS:
        drop = s[4] - s[5]
        n = math.ceil(drop / riser_max)
        check("stair riser: %s" % s[6], drop / n, sp["stair_riser"], "%d steps" % n)
        check("stair tread: %s" % s[6], (s[3] - s[2]) / n, sp["stair_tread"], "landscape stair" if (s[3] - s[2]) / n > 0.4 else "")
    # --- rails + ledges (height above the ground under them)
    for r in data("RAILS"):
        for (x, y, z) in ((r[0], r[1], r[2]), (r[3], r[4], r[5])):
            h = y - ground_y(x, z)
            length = math.dist((r[0], r[2]), (r[3], r[5]))
            on_stairs = any(s[0] <= x <= s[1] and s[2] - 0.1 <= z <= s[3] + 0.1 for s in STAIRS)
            if h > 0.8:
                check("%s @(%.0f,%.0f)" % ("stair handrail" if on_stairs else "guard railing", x, z), h, sp["handrail_height"])
            elif h < 0.25 and length > 60:
                check("train track (rail spur) @(%.0f,%.0f)" % (x, z), h, sp["track_rail_height"])
            else:
                check("skate rail @(%.0f,%.0f)" % (x, z), h, sp["skate_rail_height"])
    for l in data("LEDGES"):
        check("ledge @(%.0f,%.0f)" % (l[0], l[1]), l[4], [0.15, 0.9], "skate ledge / seat wall")
    # --- buildings: storeys
    fh = num("scripts/town_art.gd", r"const FH := ([0-9.]+)")
    check("town storey height (FH)", fh, sp["storey_residential"] if fh <= 3.3 else sp["storey_commercial"])
    bad = []
    for b in data("BUILDINGS"):
        H = b[5]
        if H < sp["storey_commercial"][0] - 0.01:
            bad.append("%s %.1f m" % (b[7].split("\n")[0], H))
    check("buildings lower than one shop storey", len(bad), [0, 0], ", ".join(bad[:6]))
    check("apartment floor (Cafe Row)", num("scripts/world_builder.gd", r"const FLOOR_Y := ([0-9.]+)"), sp["storey_commercial"])
    # --- doors
    check("shop door height", num("scripts/town_art.gd", r"Vector3\(door_u, 1\.2, fz \+ 0\.1\), Vector3\([0-9.]+, ([0-9.]+), 0\.06\)"), sp["door_height"])
    check("shop door width", num("scripts/town_art.gd", r"Vector3\(door_u, 1\.2, fz \+ 0\.1\), Vector3\(([0-9.]+), "), sp["door_width"])
    # --- street furniture
    check("bench seat height", num("scripts/town_art.gd", r"k\.box\(Vector3\(0, ([0-9.]+), -0\.16 \+ i \* 0\.16\)"), sp["bench_seat"])
    check("street lamp height", num("scripts/town_art.gd", r"k\.tube\(Vector3\(0, [0-9.]+, 0\), Vector3\([0-9.]+, ([0-9.]+), 0\), 0\.05"), sp["street_lamp"])
    tsrc = S("scripts/town_art.gd")
    tm = tsrc[tsrc.index("static func tree_mesh"):tsrc.index("static func bench_mesh")]
    tops, bottoms = [], []
    for cy, ry in re.findall(r"k\.blob\(Vector3\([-0-9.]+, ([0-9.]+), [-0-9.]+\), Vector3\([0-9.]+, ([0-9.]+), [0-9.]+\)", tm):
        tops.append(float(cy) + float(ry)); bottoms.append(float(cy) - float(ry))
    check("street tree height (broadleaf)", max(tops), sp["street_tree"], "x0.85-1.2 random scale in town")
    check("tree canopy clearance", min(bottoms) * 0.85, [sp["tree_clearance"], 99], "lowest leaf at the smallest scale")
    # --- vehicles
    check("car length", num("scripts/town_infill.gd", r"Vector3\(1\.78, 0\.62, ([0-9.]+)\)"), sp["car_length"])
    cab = re.search(r"k\.box\(Vector3\(0, ([0-9.]+), -0\.25\), Vector3\(1\.56, ([0-9.]+), 2\.2\)", S("scripts/town_infill.gd"))
    check("car height", float(cab.group(1)) + float(cab.group(2)) / 2, sp["car_height"])
    check("bike wheel radius", num("scripts/town_infill.gd", r"sin\(a0\) \* ([0-9.]+)"), sp["bike_wheel_radius"])
    # --- people
    check("player height (capsule)", num("scripts/player.gd", r"cap\.height = ([0-9.]+)"), [sp["npc_height_min"], sp["npc_height_max"]])
    fails = [r for r in rows if not r[3]]
    md = ["# Harbor End scale audit", "", "Generated by `tools/scale_audit.py` against `ArtDirection.SCALE` (metres).", "",
          "| Thing | Measured | Real-world target | OK | Note |", "|---|---|---|---|---|"]
    for t, v, g, ok, n in rows:
        md.append("| %s | %s | %s | %s | %s |" % (t, v, g, "yes" if ok else "**NO**", n))
    md += ["", "%d checks, %d out of spec." % (len(rows), len(fails))]
    if "--md" in sys.argv:
        (ROOT / sys.argv[sys.argv.index("--md") + 1]).write_text("\n".join(md) + "\n")
    for t, v, g, ok, n in rows:
        if not ok:
            print("OUT OF SPEC: %s = %s (want %s) %s" % (t, v, g, n))
    print("SCALE AUDIT: %d checks, %d out of spec" % (len(rows), len(fails)))
    sys.exit(1 if fails else 0)

main()
