#!/usr/bin/env python3
"""Demo: build a slice of Graphy 2's Harbor Valley with world_build + the World Graphics Kit.

Builds "harbor_kit_demo" (8 x 6 regions of 40 m, x -280..40, z 100..340): the road and lamps beside the
town pad, the kit's wooded Overlook Trail with its trailhead sign and creek footbridge, boulders, ferns,
firs/alders (placed as builtin:tree and swapped for kit props at export) and a few NPC spawns, then exports
it with `catalog=prop_catalog.json` and the valley heightmap so everything sits on the real terrain.

  python3 demo/kit_demo.py --kit /workspace/college-hacker-game/studio/handoff/codet/world_graphics_kit \
      --out /tmp/kit_demo            # writes <out>/world (ops logs), <out>/export/world_build, preview.png

Used by tests/test_kit_demo.py (with a tiny synthetic kit) and by the headless Godot verification.
"""
import argparse
import json
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from world_build import World, init_world  # noqa: E402
from world_build import assets as A  # noqa: E402
from world_build import catalog as CAT  # noqa: E402
from world_build import export_godot as X  # noqa: E402
from world_build import geometry as G  # noqa: E402
from world_build import preview as PV  # noqa: E402
from world_build import terrain as T  # noqa: E402
from world_build import validate as V  # noqa: E402

ORIGIN = (-280.0, 100.0)
REGION = 40.0
COLS, ROWS = 8, 6
BOUNDS = (ORIGIN[0], ORIGIN[1], ORIGIN[0] + COLS * REGION, ORIGIN[1] + ROWS * REGION)
AGENT = "kit_demo"


def _region_of(x, z):
    c = min(max(int((x - ORIGIN[0]) // REGION), 0), COLS - 1)
    r = min(max(int((z - ORIGIN[1]) // REGION), 0), ROWS - 1)
    return f"r{c}_{r}"


def _clip_polyline(points):
    """Split a 2D polyline at region borders -> {region: [polylines]} with shared, exact border points."""
    out = {}

    def add(rid, a, b):
        pl = out.setdefault(rid, [[]])
        if pl[-1] and pl[-1][-1] != list(a):
            pl.append([])
        if not pl[-1]:
            pl[-1].append(list(a))
        pl[-1].append(list(b))

    for (ax, az), (bx, bz) in zip(points, points[1:]):
        ts = [0.0, 1.0]
        for k in range(COLS + 1):
            gx = ORIGIN[0] + k * REGION
            if (ax - gx) * (bx - gx) < 0:
                ts.append((gx - ax) / (bx - ax))
        for k in range(ROWS + 1):
            gz = ORIGIN[1] + k * REGION
            if (az - gz) * (bz - gz) < 0:
                ts.append((gz - az) / (bz - az))
        ts = sorted(set(ts))
        pts = []
        for t in ts:
            x, z = ax + (bx - ax) * t, az + (bz - az) * t
            # snap exactly onto grid lines so both sides of a border share the identical point
            for k in range(COLS + 1):
                gx = ORIGIN[0] + k * REGION
                if abs(x - gx) < 1e-6:
                    x = gx
            for k in range(ROWS + 1):
                gz = ORIGIN[1] + k * REGION
                if abs(z - gz) < 1e-6:
                    z = gz
            pts.append((round(x, 4), round(z, 4)))
        for p, q in zip(pts, pts[1:]):
            if p == q:
                continue
            mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            add(_region_of(*mid), p, q)
    return out


def _bounds_of(rid):
    c, r = (int(v) for v in rid[1:].split("_"))
    x0, z0 = ORIGIN[0] + c * REGION, ORIGIN[1] + r * REGION
    return x0, z0, x0 + REGION, z0 + REGION


def _inside(x, z, margin=0.0):
    return BOUNDS[0] + margin <= x <= BOUNDS[2] - margin and BOUNDS[1] + margin <= z <= BOUNDS[3] - margin


def plan(kit_dir, hm, seed=7):
    """Return {region: [ops]} for the demo (needs the kit's data/features.json and a heightmap for the bridge y)."""
    feats = json.load(open(os.path.join(kit_dir, "data", "features.json"), encoding="utf-8"))
    rng = random.Random(seed)
    ops = {}

    def put(rid, op):
        ops.setdefault(rid, []).append(op)

    # --- trail (footpath) and valley road (street), split per region -------------------------------
    trail = []
    for x, _, z in feats["trail"]["points_xyz"][::6]:
        if not _inside(x, z):
            break
        trail.append((x, z))
    trail_pl = trail
    for kind, key, width, pid in (("footpath", "trail", 1.6, "trail"), ("street", "road", 8.0, "valley_road")):
        pts = trail if key == "trail" else [(x, z) for x, _, z in feats["road"]["points_xyz"] if _inside(x, z)]
        if len(pts) < 2:
            continue
        for rid, pls in sorted(_clip_polyline(pts).items()):
            for i, pl in enumerate(pls):
                if len(pl) >= 2:
                    put(rid, {"type": "add_path", "id": f"{pid}.{rid}.{i}", "kind": kind, "width": width,
                              "points": pl, "tags": ["trail" if key == "trail" else "road"]})
    road_pl = [(x, z) for x, _, z in feats["road"]["points_xyz"] if _inside(x, z)]

    placed = []     # (x, z, radius) of everything solid, to keep the forest from overlapping

    def free(x, z, r):
        if not _inside(x, z, 1.0):
            return False
        x0, z0, x1, z1 = (float(v) for v in _bounds_of(_region_of(x, z)))
        if x - r < x0 + 0.05 or x + r > x1 - 0.05 or z - r < z0 + 0.05 or z + r > z1 - 0.05:
            return False  # an entity must sit wholly inside one region
        for px, pz, pr in placed:
            if math.hypot(px - x, pz - z) < r + pr + 0.6:
                return False
        for pl, half in ((trail_pl, 4.0), (road_pl, 7.0)):
            if len(pl) > 1 and G.polyline_polygon_distance(pl, [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]) < half:
                return False
        return True

    # --- town-edge lamps (builtin:lamp -> sodium_streetlamp + SpotLight3D) ---------------------------
    for i, (lx, _, lz) in enumerate(feats["lamps"]):
        if _inside(lx, lz, 3):
            if (lz - ORIGIN[1]) % REGION < 0.6:      # keep the post wholly inside one region
                lz += 0.8
            elif REGION - (lz - ORIGIN[1]) % REGION < 0.6:
                lz -= 0.8
            put(_region_of(lx, lz), {"type": "place", "id": f"lamp.{i:02d}", "asset": "builtin:lamp", "pos": [lx, 0.0, lz],
                                     "rot_y": -90.0, "tags": ["lamp", "allow_on_path"]})
            placed.append((lx, lz, 0.5))

    # --- trailhead sign beside the trail start (kit convention: 3.2 m to the side, 1.5 m along) ------
    th = feats["trailhead"]
    t0, t1 = trail[0], trail[min(5, len(trail) - 1)]
    d = math.hypot(t1[0] - t0[0], t1[1] - t0[1]) or 1.0
    tdir = ((t1[0] - t0[0]) / d, (t1[1] - t0[1]) / d)
    side = (tdir[1], -tdir[0])
    sx, sz = th["x"] + side[0] * 3.2 + tdir[0] * 1.5, th["z"] + side[1] * 3.2 + tdir[1] * 1.5
    rot = math.degrees(math.atan2(60.0 - sx, 40.0 - sz))
    put(_region_of(sx, sz), {"type": "place", "id": "trailhead.sign", "asset": "props/trailhead_sign.glb",
                             "pos": [sx, 0.0, sz], "rot_y": round(rot, 3), "tags": ["prop", "landmark", "allow_on_path"]})
    placed.append((sx, sz, 1.5))

    # --- creek footbridge: deck at the trail height, so a world-space y (abs_y), origin 0.5 m below ---
    br = feats["bridge"]
    put(_region_of(br["x"], br["z"]), {"type": "place", "id": "creek.footbridge", "asset": "props/footbridge.glb",
                                       "pos": [br["x"], round(br["y"] - 0.5, 3), br["z"]], "rot_y": br["rot_y"],
                                       "tags": ["prop", "landmark", "abs_y", "allow_on_path"]})
    placed.append((br["x"], br["z"], 7.0))

    # --- boulders and ferns on the hillside around the bridge --------------------------------------
    def scatter(asset, n, ident, box, radius, tags, solid=True, spacing_r=None):
        done, tries = 0, 0
        while done < n and tries < 4000:
            tries += 1
            x, z = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
            if not free(x, z, radius):
                continue
            put(_region_of(x, z), {"type": "place", "id": f"{ident}.{done:02d}", "asset": asset, "pos": [round(x, 3), 0.0, round(z, 3)],
                                   "rot_y": round(rng.uniform(0, 360), 1), "tags": tags, "solid": solid})
            placed.append((x, z, radius if solid else 0.3))
            done += 1

    bx0, bz0 = br["x"], br["z"]
    scatter("props/boulder_a.glb", 7, "boulder_a", (bx0 - 40, bz0 + 10, bx0 + 10, bz0 + 40), 1.9, ["prop", "rock"])
    scatter("props/boulder_b.glb", 4, "boulder_b", (bx0 - 40, bz0 + 10, bx0 + 10, bz0 + 40), 1.3, ["prop", "rock"])
    scatter("props/fern_cluster.glb", 12, "fern", (bx0 - 45, bz0 - 15, bx0 + 5, bz0 + 40), 1.3, ["foliage"], solid=False)

    # --- forest: builtin:tree on the hillside west of the town pad (swapped for fir_a / fir_b / alder) ---
    n_forest = 0
    for rid_c in range(0, 4):
        for rid_r in range(ROWS):
            box = (ORIGIN[0] + rid_c * REGION + 4.5, ORIGIN[1] + rid_r * REGION + 4.5,
                   ORIGIN[0] + (rid_c + 1) * REGION - 4.5, ORIGIN[1] + (rid_r + 1) * REGION - 4.5)
            got, tries = 0, 0
            while got < 8 and tries < 400:
                tries += 1
                x, z = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
                if x > -158 or not free(x, z, 1.2):
                    continue
                put(_region_of(x, z), {"type": "place", "id": f"tree.{n_forest:03d}", "asset": "builtin:tree",
                                       "pos": [round(x, 3), 0.0, round(z, 3)], "rot_y": round(rng.uniform(0, 360), 1),
                                       "scale": round(rng.uniform(0.85, 1.2), 2), "tags": ["tree"]})
                placed.append((x, z, 1.0))
                n_forest += 1
                got += 1

    # --- NPC spawns: one on the flat pad by the trailhead, two on the slope ---------------------------
    put(_region_of(-60, 150), {"type": "spawn_npc", "id": "npc.pad", "archetype": "jogger", "pos": [-60.0, 0.0, 150.0], "count": 1})
    put(_region_of(-200, 140), {"type": "spawn_npc", "id": "npc.slope_a", "archetype": "student", "pos": [-200.0, 0.0, 140.0], "count": 1})
    put(_region_of(-215, 270), {"type": "spawn_npc", "id": "npc.slope_b", "archetype": "neighbor", "pos": [-215.0, 0.0, 270.0], "count": 1})
    # --- two zones on the flat pad (zones are flat overlays; they are not draped over terrain) -----------
    put(_region_of(-60, 150), {"type": "paint_zone", "id": "zone.plaza", "zone": "plaza", "rect": [-68.0, 140.0, -44.0, 160.0]})
    put(_region_of(-30, 190), {"type": "paint_zone", "id": "zone.sidewalk", "zone": "sidewalk", "rect": [-34.0, 184.0, -22.0, 196.0]})
    return ops


def build(kit_dir, out_dir, seed=7, with_loader=True):
    kit_dir = os.path.abspath(kit_dir)
    cat = CAT.Catalog.load(os.path.join(kit_dir, "prop_catalog.json"))
    hm = T.Heightmap.load(os.path.join(kit_dir, "terrain", "valley_heightmap.r16"))
    assets = {}
    for p in cat.props.values():
        b = A.glb_bounds(os.path.join(kit_dir, p["glb_path"]))
        if b:
            assets[p["glb_path"]] = {"footprint": [round(max(b[1][0] - b[0][0], 0.1), 3), round(max(b[1][2] - b[0][2], 0.1), 3)],
                                     "height": round(b[1][1] - b[0][1], 3)}
    wdir = os.path.join(out_dir, "world")
    if os.path.isfile(os.path.join(wdir, "world.json")):   # rebuilding our own previous demo output
        shutil.rmtree(wdir)
    if os.path.isfile(os.path.join(out_dir, "export", "world_build", "EXPORT_MANIFEST.json")):
        shutil.rmtree(os.path.join(out_dir, "export", "world_build"))
    w = init_world(wdir, name="harbor_kit_demo", cols=COLS, rows=ROWS, region_size=REGION, origin=ORIGIN,
                   seam_width=4.0, min_clearance=0.25, npc_per_region=4, npc_total=24, asset_root=kit_dir, assets=assets,
                   godot={"asset_res_prefix": "res://world_build/assets/", "multimesh_threshold": 3},
                   extra={"catalog": os.path.join(kit_dir, "prop_catalog.json"),
                          "heightmap": {"r16": os.path.join(kit_dir, "terrain", "valley_heightmap.r16"),
                                        "meta": os.path.join(kit_dir, "terrain", "heightmap_meta.json")}})
    ops = plan(kit_dir, hm, seed)
    for rid, batch in sorted(ops.items()):
        w.claim(AGENT, rid)
        for i, op in enumerate(batch):
            op["op_id"] = f"kit_demo.{rid}.{i}"
        w.submit(AGENT, batch, region=rid)
    snap = w.snapshot(name="kit_demo", force=True)
    issues = V.validate_snapshot(w, snap, catalog=cat)
    summ = V.summarize(issues)
    exp_dir = os.path.join(out_dir, "export")
    fmt = ["chunks", "loader"] if with_loader else ["chunks"]
    manifest = X.export(snap, w.cfg, exp_dir, formats=fmt, catalog=cat, heightmap=hm)
    png = PV.render(snap, w.cfg, os.path.join(out_dir, "preview.png"))
    return {"world": wdir, "export": exp_dir, "validate": summ, "issues": issues, "manifest": manifest, "preview": png["path"],
            "counts": {rid: len(b) for rid, b in ops.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kit", required=True, help="World Graphics Kit folder (prop_catalog.json, terrain/, data/, props/)")
    ap.add_argument("--out", required=True, help="output folder (world/, export/, preview.png)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--no-loader", action="store_true")
    a = ap.parse_args(argv)
    r = build(a.kit, a.out, a.seed, with_loader=not a.no_loader)
    m = r["manifest"]
    print(f"validate: {r['validate']['errors']} error(s), {r['validate']['warnings']} warning(s)")
    for i in r["issues"]:
        print(f"  {i['severity']:7} {i['rule']:18} {i['message']}")
    print(f"export: {m['counts']}, chunks {len(m['chunks'])}, kit props {m['catalog']['used']}, replaced {m['catalog']['replaced']}")
    print(f"terrain y range {m['heightmap']['y_range']}; preview {r['preview']}")
    return 0 if r["validate"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
