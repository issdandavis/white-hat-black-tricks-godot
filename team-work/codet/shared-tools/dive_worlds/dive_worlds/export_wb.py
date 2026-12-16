"""Turn a Dive world into a world_build layout (and optionally build, validate, preview and export it).

Mapping (one room = one world_build region, 40 m square by default):
- floors sit side by side west -> east with one empty region column between them;
- each room paints its archetype zone, adds a path from the room centre to the border midpoint for every edge
  (both halves meet exactly on the border, so world_build sees a connected "port"), and places a prop kit in its
  four quadrants (props stay out of the centre cross and out of the 4 m seam bands);
- enemies/bosses/vendors become NPC spawns with archetype ids like ``dive_mob.scrap-crawler``;
- every entity is tagged ``dive``, ``room:f1-r03`` and ``arch:<archetype>`` so Godot code can find them.

Only world_build builtin placeholder shapes are used (license: placeholder; no third-party assets).
"""
import json
import os
import re
import sys

from . import data as D

LAYOUT_SCHEMA = "dive_worlds/wb_layout/1"
WB_PATH = os.environ.get("DIVE_WB_PATH", "/workspace/shared-tools/world_build")

# Quadrant clusters: (asset, dx, dz, extra) relative to a quadrant centre; each fits in +-6 m and never overlaps.
CLUSTERS = {
    "shops": [("builtin:shop", 0, -1, {}), ("builtin:lamp", 5, 4, {})],
    "benches": [("builtin:bench", -2.2, 0, {}), ("builtin:bench", 2.2, 0, {}), ("builtin:lamp", 0, 3, {}),
                ("builtin:planter", 0, -3, {})],
    "waypoint": [("builtin:planter", 0, 0, {"footprint": [2.0, 2.0], "height": 3.0, "tags": ["waypoint", "save"]}),
                 ("builtin:lamp", 3, 3, {}), ("builtin:lamp", -3, 3, {})],
    "ledges": [("builtin:ledge", 0, -4, {}), ("builtin:ledge", 0, 0, {}), ("builtin:ledge", 0, 4, {})],
    "rails": [("builtin:rail", 0, -2, {}), ("builtin:rail", 0, 2, {}), ("builtin:crate", -4, 4, {})],
    "platform": [("builtin:build_platform", 0, 0, {})],
    "crates": [("builtin:crate", -2, -2, {}), ("builtin:crate", 0, -2, {}), ("builtin:crate", 2, -2, {}),
               ("builtin:crate", -1, 1, {}), ("builtin:crate", 1, 1, {})],
    "plates": [("builtin:build_floor", -2.2, -2.2, {"solid": False, "tags": ["plate"]}),
               ("builtin:build_floor", 2.2, -2.2, {"solid": False, "tags": ["plate"]}),
               ("builtin:build_floor", -2.2, 2.2, {"solid": False, "tags": ["plate"]}),
               ("builtin:build_floor", 2.2, 2.2, {"solid": False, "tags": ["plate"]})],
    "mirrors": [("builtin:table", -3, -3, {"tags": ["mirror"]}), ("builtin:table", 3, -3, {"tags": ["mirror"]}),
                ("builtin:table", 0, 3, {"tags": ["mirror"]}), ("builtin:lamp", 0, 0, {"tags": ["beam_source"]})],
    "terminal": [("builtin:table", 0, 0, {"footprint": [1.4, 0.8], "height": 1.1, "tags": ["terminal", "campusos"]}),
                 ("builtin:lamp", 2.5, 0, {}), ("builtin:crate", -3, 3, {})],
    "doorway": [("builtin:build_doorway", 0, 0, {"tags": ["lock_door"]}), ("builtin:lamp", -3, 2, {}), ("builtin:lamp", 3, 2, {})],
    "gate": [("builtin:build_doorway", 0, 0, {"tags": ["boss_gate"]}), ("builtin:lamp", -3, 2, {}), ("builtin:lamp", 3, 2, {})],
    "pillars": [("builtin:crate", -3, -3, {"footprint": [1.5, 1.5], "height": 4.0, "tags": ["pillar"]}),
                ("builtin:crate", 3, -3, {"footprint": [1.5, 1.5], "height": 4.0, "tags": ["pillar"]}),
                ("builtin:crate", -3, 3, {"footprint": [1.5, 1.5], "height": 4.0, "tags": ["pillar"]}),
                ("builtin:crate", 3, 3, {"footprint": [1.5, 1.5], "height": 4.0, "tags": ["pillar"]})],
    "stair": [("builtin:build_ramp", 0, 0, {"tags": ["stair"]}), ("builtin:lamp", 3, 3, {})],
    "chest": [("builtin:crate", 0, 0, {"footprint": [1.4, 1.0], "height": 1.0, "tags": ["loot_chest"]}),
              ("builtin:planter", -3, 3, {}), ("builtin:planter", 3, 3, {})],
}
ROOM_KITS = {  # NW, NE, SW, SE
    "safe_town": ["shops", "shops", "benches", "waypoint"],
    "trial": ["ledges", "rails", "platform", "crates"],
    "puzzle": ["plates", "plates", "mirrors", "plates"],
    "code_lock": ["terminal", "doorway", "crates", "pillars"],
    "mob_arena": ["pillars", "crates", "pillars", "crates"],
    "boss_gate": ["pillars", "stair", "pillars", "gate"],
    "hidden": ["chest", "crates", "benches", "mirrors"],
}


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "x"


def _tag(s):
    return re.sub(r"[^a-z0-9_\-:]", "-", s.lower())[:48]


def layout(world, region_size=40.0):
    """Return a world_build layout plan: init kwargs + ops per region (pure data, deterministic)."""
    S = float(region_size)
    floors = world["floors"]
    fc = max(f["grid"][0] for f in floors)
    fr = max(f["grid"][1] for f in floors)
    cols = len(floors) * fc + (len(floors) - 1)
    rows = fr
    zone_types = dict(D.ZONE_DEFAULT_COLORS)
    zone_types["dive_floor"] = world["palette"]["ground"]
    zone_types["dive_boss"] = world["palette"]["warning"]
    regions, room_regions = {}, {}
    npc_count = 0
    for fl in floors:
        off = (fl["index"] - 1) * (fc + 1)
        pos = {r["id"]: r["cell"] for r in fl["rooms"]}
        dirs = {r["id"]: [] for r in fl["rooms"]}
        for e in fl["edges"]:
            (x1, y1), (x2, y2) = pos[e["a"]], pos[e["b"]]
            dirs[e["a"]].append(((x2 - x1, y2 - y1), e["kind"]))
            dirs[e["b"]].append(((x1 - x2, y1 - y2), e["kind"]))
        for room in fl["rooms"]:
            c, r = room["cell"]
            rid = f"r{off + c}_{r}"
            room_regions[room["id"]] = rid
            x0, z0 = (off + c) * S, r * S
            cx, cz = x0 + S / 2, z0 + S / 2
            pre = "dw." + room["id"]
            tags = ["dive", _tag("room:" + room["id"].replace(".", "-")), _tag("arch:" + room["archetype"])]
            ops = [{"type": "paint_zone", "id": pre + ".floor", "zone": "dive_floor", "rect": [x0 + 2, z0 + 2, x0 + S - 2, z0 + S - 2]},
                   {"type": "paint_zone", "id": pre + ".zone", "zone": D.ARCHETYPES[room["archetype"]]["zone"],
                    "rect": [x0 + 5, z0 + 5, x0 + S - 5, z0 + S - 5]}]
            for i, ((dx, dz), kind) in enumerate(sorted(dirs[room["id"]])):
                ex, ez = cx + dx * S / 2, cz + dz * S / 2
                ops.append({"type": "add_path", "id": f"{pre}.p{i}", "kind": kind, "width": 3.0,
                            "points": [[cx, cz], [ex, ez]], "tags": tags})
            n = 0
            quads = [(x0 + S * 0.25, z0 + S * 0.25), (x0 + S * 0.75, z0 + S * 0.25), (x0 + S * 0.25, z0 + S * 0.75), (x0 + S * 0.75, z0 + S * 0.75)]
            for (qx, qz), kit in zip(quads, ROOM_KITS[room["archetype"]]):
                for asset, dx, dz, extra in CLUSTERS[kit]:
                    n += 1
                    op = {"type": "place", "id": f"{pre}.e{n:02d}", "asset": asset, "pos": [qx + dx, 0.0, qz + dz],
                          "rot_y": 0.0, "tags": tags + [_tag("kit:" + kit)] + list(extra.get("tags", []))}
                    for k in ("footprint", "height", "solid"):
                        if k in extra:
                            op[k] = extra[k]
                    ops.append(op)
            spawns = []
            if room["archetype"] == "safe_town":
                spawns.append(("dive_npc.vendor", 2, quads[0][0], quads[0][1] + 4.5))
                spawns.append(("dive_npc.guide", 1, quads[2][0], quads[2][1] + 4.5))
            for i, en in enumerate((room.get("enemies") or [])[:3]):
                qx, qz = quads[(i + 1) % 4]
                spawns.append((f"dive_mob.{_slug(en['name'])}", min(6, en["count"]), qx, qz + 5.5 if i % 2 == 0 else qz - 5.5))
            if room.get("boss"):
                b = room["boss"]
                spawns.append((f"dive_boss.{_slug(b['name'])}", 1, cx + 6.5, cz + 6.5))
                for i, ad in enumerate(b.get("adds", [])[:2]):
                    spawns.append((f"dive_mob.{_slug(ad['name'])}", min(4, ad["count"]), *((cx - 7.0, cz) if i == 0 else (cx, cz - 7.0))))
            for i, (arch, cnt, x, z) in enumerate(spawns):
                npc_count += cnt
                ops.append({"type": "spawn_npc", "id": f"{pre}.n{i}", "archetype": arch, "count": int(cnt),
                            "pos": [x, 0.0, z], "rot_y": 0.0, "tags": tags})
            regions[rid] = ops
    init = {"name": _slug(world["id"]).replace("-", "_")[:60] or "dive_world", "cols": cols, "rows": rows,
            "region_size": S, "seam_width": 4.0, "min_clearance": 0.25, "npc_per_region": 32,
            "npc_total": max(64, npc_count + 16), "zone_types": zone_types, "path_kinds": list(D.PATH_KINDS),
            "extra": {"npc_registry": "off", "dive_world": {"id": world["id"], "seed": world["seed"], "rank": world["rank"],
                                                            "theme": world["theme"], "schema": world["schema"]}}}
    return {"schema": LAYOUT_SCHEMA, "world_id": world["id"], "init": init, "room_regions": room_regions,
            "regions": regions, "ops_total": sum(len(v) for v in regions.values())}


def import_world_build():
    if WB_PATH not in sys.path and os.path.isdir(WB_PATH):
        sys.path.insert(0, WB_PATH)
    try:
        import world_build  # noqa: F401
        from world_build import init_world, validate as V, preview as PV, export_godot as X
    except Exception as e:  # pragma: no cover - environment
        raise EnvironmentError(f"world_build is not importable from {WB_PATH}: {e}")
    return init_world, V, PV, X


def build(plan, world_dir, agent="dive_gen", preview_png=None, export_dir=None):
    """Apply a layout plan with the world_build Python API. Returns a summary dict (issues, counts, paths)."""
    init_world, V, PV, X = import_world_build()
    ini = dict(plan["init"])
    w = init_world(world_dir, **ini)
    for rid in sorted(plan["regions"]):
        ops = plan["regions"][rid]
        if not ops:
            continue
        w.claim(agent, rid)
        for i in range(0, len(ops), 400):
            w.submit(agent, ops[i:i + 400], region=rid)
    w.release(agent)
    snap = w.snapshot(name="dive_built", force=True)
    issues = V.validate_snapshot(w, snap)
    out = {"world_dir": os.path.abspath(world_dir), "regions_used": len([r for r in plan["regions"] if plan["regions"][r]]),
           "ops": plan["ops_total"], "issues": issues,
           "errors": [i for i in issues if i.get("severity") == "error"],
           "warnings": [i for i in issues if i.get("severity") == "warning"]}
    if preview_png:
        PV.render(snap, w.cfg, preview_png, title=plan["world_id"])
        out["preview_png"] = os.path.abspath(preview_png)
    if export_dir:
        m = X.export(snap, w.cfg, export_dir)
        out["godot_export"] = os.path.abspath(export_dir)
        out["export_manifest_keys"] = sorted(m.keys()) if isinstance(m, dict) else None
    return out


def write_layout(plan, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=1, sort_keys=True)
        f.write("\n")
    return path
