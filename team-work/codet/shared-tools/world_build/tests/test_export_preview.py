import json
import os
import re
import struct
import zlib

from world_build import export_godot as X
from world_build import preview as P
from conftest import place


def _build(world):
    world.claim("a", "r0_0")
    world.submit("a", [{"type": "paint_zone", "zone": "plaza", "rect": [0, 0, 20, 20]},
                       place(5, 5, id="crate.one", rot_y=90, tags=["prop"]),
                       place(10, 10, asset="builtin:tree", tags=["tree"]),
                       {"type": "add_path", "kind": "road", "width": 4, "points": [[0, 15], [10, 15], [10, 2]]},
                       {"type": "spawn_npc", "archetype": "student.skater", "pos": [12, 4], "count": 2}])
    return world.snapshot(name="ex")


def test_png_preview_is_valid(world, tmp_path):
    snap = _build(world)
    out = str(tmp_path / "p.png")
    r = P.render(snap, world.cfg, out, holders={"r0_0": "a"})
    data = open(out, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (r["width"], r["height"]) and w >= 60 * 1
    # decode IDAT and check the plaza colour appears (zones are drawn)
    i, idat = 8, b""
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        if data[i + 4:i + 8] == b"IDAT":
            idat += data[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat)
    assert bytes(P.hex_rgb(world.cfg.zone_types["plaza"])) in raw


def test_godot_export_files(world, tmp_path):
    """Default export is per-region chunks + sidecar manifests; loader is opt-in."""
    snap = _build(world)
    m = X.export(snap, world.cfg, str(tmp_path / "out"))
    pkg = tmp_path / "out" / "world_build"
    assert m["counts"] == {"entities": 2, "zones": 1, "paths": 1, "npcs": 1} and m["npc_total"] == 2
    assert m["format"] == ["chunks"]
    assert m["assets_copied"] == ["props/crate.glb"]
    assert (pkg / "assets" / "props" / "crate.glb").exists()
    assert not (pkg / "t.tscn").exists() and not (pkg / "t.world.json").exists()
    assert (pkg / "chunks" / "r0_0.tscn").exists()
    man = json.loads((pkg / "chunks" / "r0_0.manifest.json").read_text())
    assert man["schema"] == "world_build/chunk_manifest/1"
    assert man["region"] == "r0_0"
    assert man["bounds"] == [0.0, 0.0, 20.0, 20.0]
    assert man["ops_hash"] == snap["regions"]["r0_0"]["head_hash"]
    assert man["head_seq"] == snap["regions"]["r0_0"]["head_seq"]
    paths = {a["path"]: a for a in man["assets"]}
    assert paths["props/crate.glb"]["allowed"] and paths["props/crate.glb"]["kind"] == "original"
    assert paths["builtin:tree"]["placeholder"] is True
    tscn = (pkg / "chunks" / "r0_0.tscn").read_text()
    assert tscn.startswith("[gd_scene load_steps=")
    steps = int(re.search(r"load_steps=(\d+)", tscn).group(1))
    assert steps == tscn.count("[ext_resource") + tscn.count("[sub_resource") + 1
    assert "instance=ExtResource(" in tscn and 'groups=["wb_npc_spawn"]' in tscn
    assert "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, 5, 0, 5)" in tscn  # 90 deg about Y
    assert "visibility_range_end" in tscn
    assert "type=\"MultiMeshInstance3D\"" not in tscn  # only 1 crate + 1 tree, under threshold
    names = re.findall(r'\[node name="([^"]+)"', tscn)
    assert not any(re.search(r'[.:@/"%]', n) for n in names)
    assert (pkg / "world_build_chunk.gd").exists() and (pkg / "world_build_multimesh.gd").exists()
    assert "res://world_build/world_build_chunk.gd" in tscn


def test_loader_and_combined_still_available(world, tmp_path):
    snap = _build(world)
    m = X.export(snap, world.cfg, str(tmp_path / "out"), formats="all")
    pkg = tmp_path / "out" / "world_build"
    assert set(m["format"]) == {"chunks", "loader", "combined"}
    data = json.loads((pkg / "t.world.json").read_text())
    assert data["schema"] == "world_build/godot/1"
    e = [x for x in data["entities"] if x["id"] == "crate.one"][0]
    assert e["node_name"] == "crate_one" and e["res_path"] == "res://world_build/assets/props/crate.glb"
    tscn = (pkg / "t.tscn").read_text()
    assert 'groups=["wb_npc_spawn"]' in tscn
    gd = (pkg / "world_build_loader.gd").read_text()
    assert "class_name WorldBuildLoader" in gd and "res://world_build/t.world.json" in gd


def test_repeated_props_become_multimesh(world, tmp_path):
    world.claim("a", "r0_0")
    ops = [{"type": "paint_zone", "zone": "grass", "rect": [0, 0, 20, 20]}]
    for i in range(8):
        ops.append({"type": "place", "asset": "builtin:tree", "pos": [2 + i * 2, 0, 8], "tags": ["tree"]})
    # under the threshold, and a tagged-unique tree must stay instanced
    ops.append({"type": "place", "asset": "builtin:tree", "pos": [10, 0, 16], "tags": ["tree", "unique"], "id": "hero_tree"})
    ops.append({"type": "place", "asset": "builtin:bench", "pos": [4, 0, 4], "tags": ["bench"]})  # only one
    world.submit("a", ops)
    snap = world.snapshot(write=False)
    m = X.export(snap, world.cfg, str(tmp_path / "out"), multimesh_threshold=6)
    man = json.loads((tmp_path / "out/world_build/chunks/r0_0.manifest.json").read_text())
    assert man["counts"]["multimeshes"] == 1 and man["counts"]["instanced"] == 2  # hero tree + bench
    mm = man["multimeshes"][0]
    assert mm["asset"] == "builtin:tree" and mm["count"] == 8 and "hero_tree" not in mm["entity_ids"]
    tscn = (tmp_path / "out/world_build/chunks/r0_0.tscn").read_text()
    assert "type=\"MultiMeshInstance3D\"" in tscn and "instance_count = 8" in tscn
    assert "visibility_range_end = 220" in tscn  # tree class default
    assert "hero_tree" in tscn and "type=\"MultiMeshInstance3D\"" in tscn
    # threshold override: nothing batches at 99
    m2 = X.export(snap, world.cfg, str(tmp_path / "out2"), multimesh_threshold=99)
    man2 = json.loads((tmp_path / "out2/world_build/chunks/r0_0.manifest.json").read_text())
    assert man2["counts"]["multimeshes"] == 0 and man2["counts"]["instanced"] == 10


def test_transform_matches_footprint_rotation():
    # the exported basis and the 2D footprint rotation must agree (local +X -> world)
    import math
    from world_build import geometry as G
    for deg in (0, 30, 90, 200):
        a = math.radians(deg)
        # Godot basis column x = (c, 0, -s): local +X maps to (c, -s) in x/z
        pts = G.footprint_polygon(0, 0, 2, 0.0001, deg)
        mid = ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)  # +X edge midpoint
        assert math.isclose(mid[0], math.cos(a), abs_tol=1e-3) and math.isclose(mid[1], -math.sin(a), abs_tol=1e-3)
