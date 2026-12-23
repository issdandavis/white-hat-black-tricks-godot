"""Export a snapshot for Godot 4, staged as a self-contained world_build/ folder.

Default layout (Gamer Grok's spec) under <out_dir>/world_build/:
  chunks/<region>.tscn             one scene per region (glbs instanced by path; repeated
                                   foliage/props as MultiMeshInstance3D; visibility_range set)
  chunks/<region>.manifest.json    sidecar: region id, bounds, ops hash (log head), assets + licenses
  assets/...                       copies of every referenced non-builtin asset
  world_build_chunk.gd             applies visibility_range to instanced glb descendants
  world_build_multimesh.gd         fills MultiMesh.mesh from a glb and applies instance transforms
  EXPORT_MANIFEST.json             world-level index of chunks, hashes, licenses

Optional (--with-loader / --format loader|all):
  <name>.world.json + world_build_loader.gd

Optional (--format combined|all): a single <name>.tscn of the whole world (legacy).

Copy the world_build/ folder into a Godot project root; paths resolve under res://world_build/.
Only original or CC0 assets are exported (builtins are allowed as placeholders).

Optional inputs (both off by default; with neither, output is unchanged):
  catalog=<Catalog>   external prop catalog (Graphy 2 World Graphics Kit): builtin:* replacement, license-checked
                      props referenced under res://world_kit/ (not copied), per-prop visibility_range/multimesh,
                      lamp SpotLights. See catalog.py.
  heightmap=<Heightmap> 16-bit .r16 terrain: entity / NPC y = ground + the placed y (y is an offset above the
                      terrain), path points get a ground y. Flat town pad stays at y = 0. See terrain.py.
"""

import json
import math
import os
import re
import shutil

from . import assets as A
from . import checks as C
from . import licenses as Lic
from .errors import BadInput, OpRejected
from .model import BUILTIN_ASSETS

RES_ROOT = "res://world_build/"
ABS_Y_TAG = "abs_y"  # entity tag: with a heightmap, pos.y is a world-space y and is not snapped to the ground
NODE_BAD = re.compile(r"[.:@/\"%]")


def node_name(s):
    return NODE_BAD.sub("_", s)


def _f(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _color(h, a=1.0):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return f"Color({_f(r)}, {_f(g)}, {_f(b)}, {_f(a)})"


def _xform(rot_y_deg, scale, x, y, z):
    a = math.radians(rot_y_deg)
    c, s = math.cos(a) * scale, math.sin(a) * scale
    # Godot text format lists basis rows: [c 0 s / 0 1 0 / -s 0 c] for rotation about +Y
    vals = [c, 0, s, 0, scale, 0, -s, 0, c, x, y, z]
    return "Transform3D(" + ", ".join(_f(v) for v in vals) + ")"


def _gd_str(s):
    return json.dumps(s)


def world_data(snap, cfg, res_prefix):
    """Flatten a snapshot into export data (world coords, metres, +x east, +z south, y up)."""
    ents, zones, paths, npcs = [], [], [], []
    for rid in sorted(snap["regions"]):
        st = snap["regions"][rid]["state"]
        for e in sorted(st["entities"].values(), key=lambda e: e["seq"]):
            b = BUILTIN_ASSETS.get(e["asset"])
            ents.append({"id": e["id"], "node_name": node_name(e["id"]), "region": rid, "asset": e["asset"],
                         "res_path": "" if b else res_prefix + e["asset"], "builtin": e["asset"] if b else "",
                         "shape": b["shape"] if b else "box", "color": b["color"] if b else "#b07d48",
                         "pos": e["pos"], "rot_y": e["rot_y"], "scale": e["scale"], "footprint": e["footprint"],
                         "height": e["height"], "tags": e["tags"], "solid": e["solid"]})
            if b and b.get("parts"):
                ents[-1]["parts"] = b["parts"]  # live-build structure piece: exported with collision
        for i, z in enumerate(st["zones"]):
            zones.append({"id": z["id"], "node_name": node_name(z["id"]), "region": rid, "zone": z["zone"],
                          "rect": z["rect"], "order": i, "color": cfg.zone_types.get(z["zone"], "#888888")})
        for p in sorted(st["paths"].values(), key=lambda p: p["seq"]):
            paths.append({"id": p["id"], "node_name": node_name(p["id"]), "region": rid, "kind": p["kind"],
                          "width": p["width"], "points": p["points"], "tags": p["tags"]})
        for n in sorted(st["npcs"].values(), key=lambda n: n["seq"]):
            npcs.append({"id": n["id"], "node_name": node_name(n["id"]), "region": rid, "archetype": n["archetype"],
                         "pos": n["pos"], "rot_y": n["rot_y"], "count": n["count"], "tags": n["tags"]})
    return {"schema": "world_build/godot/1", "world": cfg.name, "region_size": cfg.region_size,
            "grid": [cfg.cols, cfg.rows], "origin": cfg.origin, "snapshot": snap.get("name"),
            "heads": {rid: r["head_seq"] for rid, r in snap["regions"].items()},
            "entities": ents, "zones": zones, "paths": paths, "npcs": npcs}


def _asset_dims(catalog, prop, cache):
    """Measured (footprint, height) of a catalog glb (cached); None if it can't be measured."""
    if prop["id"] not in cache:
        try:
            b = A.glb_bounds(os.path.join(catalog.dir, prop["glb_path"])) if catalog.dir else None
        except Exception:  # noqa: BLE001 - measuring is best effort; a bad glb is the importer's problem
            b = None
        cache[prop["id"]] = None if not b else (
            [round(max(b[1][0] - b[0][0], 0.01), 4), round(max(b[1][2] - b[0][2], 0.01), 4)],
            round(max(b[1][1] - b[0][1], 0.01), 4))
    return cache[prop["id"]]


def apply_catalog(data, cfg, catalog, lamp_lights=True):
    """Rewrite entities that use catalog props (explicit placements and `replaces` builtins) in place.

    A catalog entity gets asset `kit:<id>` (so identical props batch together whatever way they were
    placed), res_path <install_path><glb_path>, the catalog's visibility range, and `no_batch` when the
    prop is multimesh=false or has a light anchor. Returns a summary for the manifests.
    """
    dims, used, replaced = {}, {}, {}
    for e in data["entities"]:
        prop, how = None, None
        if e["builtin"]:
            prop = catalog.pick_replacement(e["builtin"], e["id"])
            how = "replaced"
        else:
            prop = catalog.match_asset(e["asset"], cfg.asset_root)
            how = "placed"
        if prop is None:
            continue
        e["placed_asset"] = e["asset"]
        e["asset"] = "kit:" + prop["id"]
        e["catalog_id"] = prop["id"]
        e["res_path"] = catalog.res_path(prop)
        e["builtin"] = ""
        e["vis"] = catalog.vis(prop)
        e["no_batch"] = not catalog.can_batch(prop)
        e["light"] = catalog.light(prop) if lamp_lights else None
        if e["light"]:
            e["no_batch"] = True
        d = _asset_dims(catalog, prop, dims)
        if d:
            e["footprint"], e["height"] = list(d[0]), d[1]
        used[prop["id"]] = used.get(prop["id"], 0) + 1
        if how == "replaced":
            replaced[e["placed_asset"]] = replaced.get(e["placed_asset"], 0) + 1
    return {**catalog.summary(), "used": dict(sorted(used.items())), "replaced": dict(sorted(replaced.items()))}


def apply_heightmap(data, hm, strict=False):
    """Snap entities, NPC spawns and path points onto the terrain (in place); returns a summary.

    y of an entity / NPC is treated as an offset above the ground (0 by default), so the result is
    ground + y; entities tagged `abs_y` keep their y as a world-space height. Zones are flat overlays and are not draped over the terrain.
    """
    ys = []
    for e in data["entities"]:
        g = hm.height_at(e["pos"][0], e["pos"][2], strict)
        e["ground_y"], e["y_offset"] = g, e["pos"][1]
        if ABS_Y_TAG in e["tags"]:  # explicit world-space y (bridge decks, rooftop props...): keep as placed
            e["y_offset"] = e["pos"][1] - g
        else:
            e["pos"] = [e["pos"][0], g + e["pos"][1], e["pos"][2]]
        ys.append(e["pos"][1])
    for n in data["npcs"]:
        g = hm.height_at(n["pos"][0], n["pos"][2], strict)
        n["ground_y"], n["y_offset"] = g, n["pos"][1]
        n["pos"] = [n["pos"][0], g + n["pos"][1], n["pos"][2]]
        ys.append(n["pos"][1])
    npts = 0
    for p in data["paths"]:
        p["points_y"] = [hm.height_at(q[0], q[1], strict) for q in p["points"]]
        npts += len(p["points"])
        ys.extend(p["points_y"])
    return {**hm.describe(), "strict": bool(strict), "out_of_bounds_samples": hm.oob_count,
            "snapped": {"entities": len(data["entities"]), "npcs": len(data["npcs"]), "path_points": npts},
            "zones_snapped": False, "y_range": [min(ys), max(ys)] if ys else None}


def _seg_xform(ax, ay, az, bx, by, bz, lift):
    """Transform3D text + 3D length for a path segment box (length along local x) between two 3D points."""
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-9:
        return "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, " + ", ".join(_f(v) for v in (ax, ay + lift, az)) + ")", 0.0
    xx, xy, xz = dx / ln, dy / ln, dz / ln
    zl = math.hypot(xx, xz)
    if zl < 1e-9:  # straight up/down: pick any horizontal z
        zx, zy, zz = 0.0, 0.0, 1.0
    else:
        zx, zy, zz = -xz / zl, 0.0, xx / zl
    yx, yy, yz = zy * xz - zz * xy, zz * xx - zx * xz, zx * xy - zy * xx
    vals = [xx, yx, zx, xy, yy, zy, xz, yz, zz, (ax + bx) / 2, (ay + by) / 2 + lift, (az + bz) / 2]
    return "Transform3D(" + ", ".join(_f(v) for v in vals) + ")", ln


def _path_points_text(p):
    ys = p.get("points_y")
    return ", ".join(f"0, 0, 0, 0, 0, 0, {_f(q[0])}, {_f(0.05 + (ys[i] if ys else 0))}, {_f(q[1])}"
                     for i, q in enumerate(p["points"]))


def _light_nodes(e, parent):
    """tscn text for the SpotLight3D at a catalog lamp's light_anchor (kit convention: group wk_sodium_light)."""
    L = e["light"]
    ax, ay, az = L["anchor"]
    return (f'[node name="SodiumLight" type="SpotLight3D" parent="{parent}" groups=["wk_sodium_light"]]\n'
            f'transform = Transform3D(1, 0, 0, 0, 0, 1, 0, -1, 0, {_f(ax)}, {_f(ay)}, {_f(az)})\n'
            f'light_color = {_color(str(L["light_color"]))}\nlight_energy = {_f(L["light_energy"])}\n'
            f'spot_range = {_f(L["light_range"])}\nspot_angle = {_f(L["light_spot_angle"])}\n'
            f'spot_attenuation = {_f(L["light_spot_attenuation"])}\nshadow_enabled = false\n'
            f'metadata/base_energy = {_f(L["light_energy"])}')


def _structure_parts(e):
    """[(mesh_key, mesh_block, mesh_xform, shape_key, shape_block)] for a structure piece's parts (entity frame)."""
    out = []
    for part in e["parts"]:
        w, h, d = (float(v) for v in part["size"])
        cx, cy, cz = (float(v) for v in part["center"])
        k = part["kind"]
        b = cy - h / 2
        if k == "box":
            out.append((("box", w, d, h), f'[sub_resource type="BoxMesh" id="@ID@"]\nsize = Vector3({_f(w)}, {_f(h)}, {_f(d)})',
                        _xform(0, 1, cx, cy, cz),
                        ("boxshape", w, h, d), f'[sub_resource type="BoxShape3D" id="@ID@"]\nsize = Vector3({_f(w)}, {_f(h)}, {_f(d)})',
                        _xform(0, 1, cx, cy, cz)))
            continue
        hw, hd = w / 2, d / 2
        if k == "wedge":  # rises from b at +z to b+h at -z; PrismMesh apex on its +x, turned so +x -> -z
            mesh = (("wedge", w, h, d), f'[sub_resource type="PrismMesh" id="@ID@"]\nleft_to_right = 1.0\n'
                    f'size = Vector3({_f(d)}, {_f(h)}, {_f(w)})', _xform(90, 1, cx, cy, cz))
            pts = [(-hw, b, hd), (hw, b, hd), (-hw, b, -hd), (hw, b, -hd), (-hw, b + h, -hd), (hw, b + h, -hd)]
        elif k == "gable":  # ridge along z at x = 0
            mesh = (("gable", w, h, d), f'[sub_resource type="PrismMesh" id="@ID@"]\nleft_to_right = 0.5\n'
                    f'size = Vector3({_f(w)}, {_f(h)}, {_f(d)})', _xform(0, 1, cx, cy, cz))
            pts = [(-hw, b, hd), (hw, b, hd), (-hw, b, -hd), (hw, b, -hd), (0, b + h, hd), (0, b + h, -hd)]
        else:
            raise ValueError(f"unknown structure part kind {k!r}")
        pts = [(x + cx, y, z + cz) for x, y, z in pts]
        txt = ", ".join(f"{_f(x)}, {_f(y)}, {_f(z)}" for x, y, z in pts)
        out.append(mesh + ((k + "shape", w, h, d, cx, cz),
                           f'[sub_resource type="ConvexPolygonShape3D" id="@ID@"]\npoints = PackedVector3Array({txt})',
                           _xform(0, 1, 0, 0, 0)))
    return out


def _structure_nodes(e, par, sub_res, mat, extra=""):
    """tscn nodes for a structure piece below its entity node: Mesh<i> + Body (StaticBody3D, layer 1) / Shape<i>."""
    me = f'{par}/{e["node_name"]}'
    nodes = []
    parts = _structure_parts(e)
    for i, (mk, mb, mx, _sk, _sb, _sx) in enumerate(parts):
        nodes.append(f'[node name="Mesh{i}" type="MeshInstance3D" parent="{me}"]\ntransform = {mx}\n'
                     f'mesh = SubResource("{sub_res(mk, mb)}")\nmaterial_override = SubResource("{mat(e["color"])}")' + extra)
    nodes.append(f'[node name="Body" type="StaticBody3D" parent="{me}"]\nmetadata/wb_id = {_gd_str(e["id"])}')
    for i, (_mk, _mb, _mx, sk, sb, sx) in enumerate(parts):
        nodes.append(f'[node name="Shape{i}" type="CollisionShape3D" parent="{me}/Body"]\ntransform = {sx}\n'
                     f'shape = SubResource("{sub_res(sk, sb)}")')
    return nodes


def _catalog_meta(e):
    if not e.get("catalog_id"):
        return ""
    return (f'\nmetadata/wb_catalog = {_gd_str(e["catalog_id"])}'
            f'\nmetadata/wb_placed_asset = {_gd_str(e["placed_asset"])}')


def _ground_meta(e):
    if "ground_y" not in e:
        return ""
    return f'\nmetadata/wb_ground_y = {_f(e["ground_y"])}'


def write_tscn(data, path):
    ext, subs, nodes = [], [], []
    ext_ids, sub_ids = {}, {}

    def ext_res(res_path):
        if res_path not in ext_ids:
            ext_ids[res_path] = f"{len(ext_ids) + 1}_wb"
            ext.append(f'[ext_resource type="PackedScene" path="{res_path}" id="{ext_ids[res_path]}"]')
        return ext_ids[res_path]

    def sub_res(key, block):
        if key not in sub_ids:
            sub_ids[key] = f"wb_{len(sub_ids) + 1}"
            subs.append(block.replace("@ID@", sub_ids[key]))
        return sub_ids[key]

    def mat(color):
        return sub_res(("mat", color), f'[sub_resource type="StandardMaterial3D" id="@ID@"]\nalbedo_color = {_color(color)}')

    root = node_name(f"WorldBuild_{data['world']}")
    nodes.append(f'[node name="{root}" type="Node3D"]\nmetadata/wb_world = {_gd_str(data["world"])}\n'
                 f'metadata/wb_snapshot = {_gd_str(data["snapshot"] or "")}')
    regions = sorted({x["region"] for k in ("entities", "zones", "paths", "npcs") for x in data[k]})
    for rid in regions:
        nodes.append(f'[node name="{rid}" type="Node3D" parent="."]')
        for g in ("Zones", "Paths", "Entities", "NPCSpawns"):
            nodes.append(f'[node name="{g}" type="Node3D" parent="{rid}"]')
    for z in data["zones"]:
        x0, z0, x1, z1 = z["rect"]
        mesh = sub_res(("plane", round(x1 - x0, 4), round(z1 - z0, 4)),
                       f'[sub_resource type="PlaneMesh" id="@ID@"]\nsize = Vector2({_f(x1 - x0)}, {_f(z1 - z0)})')
        nodes.append(f'[node name="{z["node_name"]}" type="MeshInstance3D" parent="{z["region"]}/Zones"]\n'
                     f'transform = {_xform(0, 1, (x0 + x1) / 2, 0.01 + 0.002 * z["order"], (z0 + z1) / 2)}\n'
                     f'mesh = SubResource("{mesh}")\nmaterial_override = SubResource("{mat(z["color"])}")\n'
                     f'metadata/wb_zone = {_gd_str(z["zone"])}')
    for p in data["paths"]:
        pts = _path_points_text(p)
        tilts = ", ".join("0" for _ in p["points"])
        curve = sub_res(("curve", p["id"]), f'[sub_resource type="Curve3D" id="@ID@"]\n_data = {{\n'
                        f'"points": PackedVector3Array({pts}),\n"tilts": PackedFloat32Array({tilts})\n}}\n'
                        f'point_count = {len(p["points"])}')
        par = f'{p["region"]}/Paths'
        nodes.append(f'[node name="{p["node_name"]}" type="Path3D" parent="{par}"]\ncurve = SubResource("{curve}")\n'
                     f'metadata/wb_kind = {_gd_str(p["kind"])}\nmetadata/wb_width = {_f(p["width"])}')
        col = {"road": "#46464f", "street": "#55555f", "footpath": "#e1cda0", "bus": "#ffcc40"}.get(p["kind"], "#ff3d6b")
        for i in range(len(p["points"]) - 1):
            (ax, az), (bx, bz) = p["points"][i], p["points"][i + 1]
            if p.get("points_y"):
                xf, ln = _seg_xform(ax, p["points_y"][i], az, bx, p["points_y"][i + 1], bz, 0.03)
            else:
                ln = math.hypot(bx - ax, bz - az)
                xf = _xform(math.degrees(math.atan2(-(bz - az), bx - ax)), 1, (ax + bx) / 2, 0.03, (az + bz) / 2)
            mesh = sub_res(("seg", round(ln, 4), p["width"]), f'[sub_resource type="BoxMesh" id="@ID@"]\n'
                           f'size = Vector3({_f(ln)}, 0.04, {_f(p["width"])})')
            nodes.append(f'[node name="seg{i}" type="MeshInstance3D" parent="{par}/{p["node_name"]}"]\n'
                         f'transform = {xf}\n'
                         f'mesh = SubResource("{mesh}")\nmaterial_override = SubResource("{mat(col)}")')
    for e in data["entities"]:
        par = f'{e["region"]}/Entities'
        meta = (f'metadata/wb_id = {_gd_str(e["id"])}\nmetadata/wb_asset = {_gd_str(e["asset"])}\n'
                f'metadata/wb_tags = {_gd_str(",".join(e["tags"]))}{_catalog_meta(e)}{_ground_meta(e)}')
        xf = _xform(e["rot_y"], e["scale"], e["pos"][0], e["pos"][1], e["pos"][2])
        if e["res_path"]:
            nodes.append(f'[node name="{e["node_name"]}" parent="{par}" instance=ExtResource("{ext_res(e["res_path"])}")]\n'
                         f'transform = {xf}\n{meta}')
            if e.get("light"):
                nodes.append(_light_nodes(e, f'{par}/{e["node_name"]}'))
        elif e.get("parts"):
            nodes.append(f'[node name="{e["node_name"]}" type="Node3D" parent="{par}"]\ntransform = {xf}\n{meta}\n'
                         f'metadata/wb_structure = true')
            nodes.extend(_structure_nodes(e, par, sub_res, mat))
        else:
            w, d = e["footprint"]
            h = e["height"]
            if e["shape"] == "cylinder":
                mesh = sub_res(("cyl", w, h), f'[sub_resource type="CylinderMesh" id="@ID@"]\n'
                               f'top_radius = {_f(w / 2)}\nbottom_radius = {_f(w / 2)}\nheight = {_f(h)}')
            else:
                mesh = sub_res(("box", w, d, h), f'[sub_resource type="BoxMesh" id="@ID@"]\nsize = Vector3({_f(w)}, {_f(h)}, {_f(d)})')
            nodes.append(f'[node name="{e["node_name"]}" type="Node3D" parent="{par}"]\ntransform = {xf}\n{meta}')
            nodes.append(f'[node name="Mesh" type="MeshInstance3D" parent="{par}/{e["node_name"]}"]\n'
                         f'transform = {_xform(0, 1, 0, h / 2, 0)}\nmesh = SubResource("{mesh}")\n'
                         f'material_override = SubResource("{mat(e["color"])}")')
    for n in data["npcs"]:
        nodes.append(f'[node name="{n["node_name"]}" type="Marker3D" parent="{n["region"]}/NPCSpawns" groups=["wb_npc_spawn"]]\n'
                     f'transform = {_xform(n["rot_y"], 1, n["pos"][0], n["pos"][1], n["pos"][2])}\n'
                     f'metadata/wb_archetype = {_gd_str(n["archetype"])}\nmetadata/wb_count = {n["count"]}\n'
                     f'metadata/wb_tags = {_gd_str(",".join(n["tags"]))}')
    head = f"[gd_scene load_steps={len(ext) + len(subs) + 1} format=3]"
    text = "\n\n".join([head] + ext + subs + nodes) + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return {"ext_resources": len(ext), "sub_resources": len(subs), "nodes": len(nodes)}


LOADER_GD = r'''class_name WorldBuildLoader
extends Node3D
## Builds a world_build export (shared-tools/world_build) at runtime from its .world.json.
## Generated file: re-export with `wb export` instead of editing by hand.
## Coordinates: metres, +x east, +z south, y up (same as godot_slice/scripts/town_data.gd).

@export_file("*.json") var data_path: String = "res://world_build/__NAME__.world.json"
@export var build_on_ready: bool = true
@export var draw_zones: bool = true
@export var draw_paths: bool = true

var npc_spawns: Array[Marker3D] = []

func _ready() -> void:
	if build_on_ready:
		build()

## Builds everything; returns the number of nodes created (0 on error).
func build() -> int:
	var f := FileAccess.open(data_path, FileAccess.READ)
	if f == null:
		push_error("WorldBuildLoader: cannot open %s" % data_path)
		return 0
	var data: Variant = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY or data.get("schema", "") != "world_build/godot/1":
		push_error("WorldBuildLoader: %s is not a world_build export" % data_path)
		return 0
	var made := 0
	if draw_zones:
		for z in data["zones"]:
			add_child(_make_zone(z))
			made += 1
	if draw_paths:
		for p in data["paths"]:
			add_child(_make_path(p))
			made += 1
	for e in data["entities"]:
		add_child(_make_entity(e))
		made += 1
	for n in data["npcs"]:
		var m := Marker3D.new()
		m.name = String(n["node_name"])
		m.position = _v3(n["pos"])
		m.rotation.y = deg_to_rad(float(n["rot_y"]))
		m.set_meta("wb_archetype", n["archetype"])
		m.set_meta("wb_count", int(n["count"]))
		m.add_to_group("wb_npc_spawn")
		add_child(m)
		npc_spawns.append(m)
		made += 1
	return made

func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

func _mat(hex: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	return m

func _make_entity(e: Dictionary) -> Node3D:
	var node: Node3D = null
	var res_path: String = e.get("res_path", "")
	if res_path != "" and ResourceLoader.exists(res_path):
		var ps: Resource = load(res_path)
		if ps is PackedScene:
			node = (ps as PackedScene).instantiate() as Node3D
	if node == null:
		node = _placeholder(e)
		if res_path != "":
			push_warning("WorldBuildLoader: missing %s, using a placeholder box" % res_path)
	node.name = String(e["node_name"])
	node.position = _v3(e["pos"])
	node.rotation.y = deg_to_rad(float(e["rot_y"]))
	node.scale = Vector3.ONE * float(e["scale"])
	node.set_meta("wb_id", e["id"])
	node.set_meta("wb_tags", e["tags"])
	if e.has("catalog_id"):
		node.set_meta("wb_catalog", e["catalog_id"])
	var lt: Variant = e.get("light", null)
	if typeof(lt) == TYPE_DICTIONARY:
		node.add_child(_make_light(lt))
	return node

## SpotLight3D at a catalog lamp's light anchor (kit convention: group wk_sodium_light, meta base_energy).
func _make_light(L: Dictionary) -> SpotLight3D:
	var sp := SpotLight3D.new()
	sp.name = "SodiumLight"
	var an: Array = L["anchor"]
	sp.position = Vector3(float(an[0]), float(an[1]), float(an[2]))
	sp.rotation_degrees = Vector3(-90, 0, 0)
	sp.light_color = Color(String(L["light_color"]))
	sp.light_energy = float(L["light_energy"])
	sp.spot_range = float(L["light_range"])
	sp.spot_angle = float(L["light_spot_angle"])
	sp.spot_attenuation = float(L["light_spot_attenuation"])
	sp.shadow_enabled = false
	sp.set_meta("base_energy", float(L["light_energy"]))
	sp.add_to_group("wk_sodium_light")
	return sp

func _placeholder(e: Dictionary) -> Node3D:
	if e.has("parts"):
		return _structure(e)
	var root := Node3D.new()
	var mi := MeshInstance3D.new()
	var fp: Array = e["footprint"]
	var h := float(e["height"])
	if e.get("shape", "box") == "cylinder":
		var c := CylinderMesh.new()
		c.top_radius = float(fp[0]) / 2.0
		c.bottom_radius = float(fp[0]) / 2.0
		c.height = h
		mi.mesh = c
	else:
		var b := BoxMesh.new()
		b.size = Vector3(float(fp[0]), h, float(fp[1]))
		mi.mesh = b
	mi.position.y = h / 2.0
	mi.material_override = _mat(String(e.get("color", "#b07d48")))
	root.add_child(mi)
	return root

## Live-build structure piece (wall/floor/ramp/roof/platform/doorway): meshes + StaticBody3D collision.
func _structure(e: Dictionary) -> Node3D:
	var root := Node3D.new()
	var body := StaticBody3D.new()
	body.name = "Body"
	body.set_meta("wb_id", e["id"])
	root.add_child(body)
	for part in e["parts"]:
		var sz := _v3(part["size"])
		var c := _v3(part["center"])
		var mi := MeshInstance3D.new()
		var cs := CollisionShape3D.new()
		var k := String(part["kind"])
		if k == "box":
			var bm := BoxMesh.new()
			bm.size = sz
			mi.mesh = bm
			mi.position = c
			var bs := BoxShape3D.new()
			bs.size = sz
			cs.shape = bs
			cs.position = c
		else:
			var pm := PrismMesh.new()
			var b := c.y - sz.y / 2.0
			var hw := sz.x / 2.0
			var hd := sz.z / 2.0
			var pts := PackedVector3Array()
			if k == "wedge":
				pm.left_to_right = 1.0
				pm.size = Vector3(sz.z, sz.y, sz.x)
				mi.rotation.y = PI / 2.0
				pts = PackedVector3Array([Vector3(-hw, b, hd), Vector3(hw, b, hd), Vector3(-hw, b, -hd), Vector3(hw, b, -hd),
					Vector3(-hw, b + sz.y, -hd), Vector3(hw, b + sz.y, -hd)])
			else:
				pm.left_to_right = 0.5
				pm.size = sz
				pts = PackedVector3Array([Vector3(-hw, b, hd), Vector3(hw, b, hd), Vector3(-hw, b, -hd), Vector3(hw, b, -hd),
					Vector3(0, b + sz.y, hd), Vector3(0, b + sz.y, -hd)])
			mi.mesh = pm
			mi.position = c
			for i in pts.size():
				pts[i] += Vector3(c.x, 0, c.z)
			var cps := ConvexPolygonShape3D.new()
			cps.points = pts
			cs.shape = cps
		mi.material_override = _mat(String(e.get("color", "#a9bccb")))
		root.add_child(mi)
		body.add_child(cs)
	root.set_meta("wb_structure", true)
	return root

func _make_zone(z: Dictionary) -> Node3D:
	var r: Array = z["rect"]
	var mi := MeshInstance3D.new()
	mi.name = String(z["node_name"])
	var pm := PlaneMesh.new()
	pm.size = Vector2(float(r[2]) - float(r[0]), float(r[3]) - float(r[1]))
	mi.mesh = pm
	mi.position = Vector3((float(r[0]) + float(r[2])) / 2.0, 0.01 + 0.002 * float(z["order"]), (float(r[1]) + float(r[3])) / 2.0)
	mi.material_override = _mat(String(z["color"]))
	mi.set_meta("wb_zone", z["zone"])
	return mi

func _make_path(p: Dictionary) -> Node3D:
	var path := Path3D.new()
	path.name = String(p["node_name"])
	path.curve = Curve3D.new()
	var pts: Array = p["points"]
	var ys: Array = p.get("points_y", [])  # ground y per point when exported with a heightmap
	for i in pts.size():
		var q: Array = pts[i]
		path.curve.add_point(Vector3(float(q[0]), 0.05 + (float(ys[i]) if i < ys.size() else 0.0), float(q[1])))
	var w := float(p["width"])
	var col := "#ff3d6b"
	match String(p["kind"]):
		"road": col = "#46464f"
		"street": col = "#55555f"
		"footpath": col = "#e1cda0"
		"bus": col = "#ffcc40"
	for i in range(pts.size() - 1):
		var ay := float(ys[i]) if i < ys.size() else 0.0
		var by := float(ys[i + 1]) if i + 1 < ys.size() else 0.0
		var a := Vector3(float(pts[i][0]), ay, float(pts[i][1]))
		var b := Vector3(float(pts[i + 1][0]), by, float(pts[i + 1][1]))
		var seg := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(a.distance_to(b), 0.04, w)
		seg.mesh = bm
		var dir := (b - a)
		var xa := dir.normalized() if dir.length() > 0.000001 else Vector3.RIGHT
		var za := Vector3(-xa.z, 0.0, xa.x)
		za = za.normalized() if za.length() > 0.000001 else Vector3.BACK
		var ya := za.cross(xa)
		seg.transform = Transform3D(Basis(xa, ya, za), (a + b) / 2.0 + Vector3(0.0, 0.03, 0.0))
		seg.material_override = _mat(col)
		path.add_child(seg)
	path.set_meta("wb_kind", p["kind"])
	path.set_meta("wb_width", w)
	return path
'''



CHUNK_GD = r"""extends Node3D
## Applies visibility_range to GeometryInstance3D descendants of instanced glbs (lights have no such property).
## Generated by shared-tools/world_build; re-export rather than edit.

func _ready() -> void:
	_walk(self, _vis_of(self))

func _vis_of(n: Node) -> Dictionary:
	var d := {"begin": 0.0, "end": -1.0, "end_margin": 0.0, "fade_mode": 0}
	if n.has_meta("wb_vis_begin"):
		d["begin"] = float(n.get_meta("wb_vis_begin"))
	if n.has_meta("wb_vis_end"):
		d["end"] = float(n.get_meta("wb_vis_end"))
	if n.has_meta("wb_vis_end_margin"):
		d["end_margin"] = float(n.get_meta("wb_vis_end_margin"))
	if n.has_meta("wb_vis_fade_mode"):
		d["fade_mode"] = int(n.get_meta("wb_vis_fade_mode"))
	return d

func _apply(gi: GeometryInstance3D, vis: Dictionary) -> void:
	if float(vis.get("end", -1.0)) <= 0.0:
		return
	gi.visibility_range_begin = float(vis["begin"])
	gi.visibility_range_end = float(vis["end"])
	gi.visibility_range_end_margin = float(vis["end_margin"])
	gi.visibility_range_fade_mode = int(vis["fade_mode"])

func _walk(n: Node, inherited: Dictionary) -> void:
	var vis := inherited
	if n.has_meta("wb_vis_end"):
		vis = _vis_of(n)
	if n is GeometryInstance3D:
		_apply(n as GeometryInstance3D, vis)
	for c in n.get_children():
		_walk(c, vis)
"""

MULTIMESH_GD = r"""extends MultiMeshInstance3D
## Fills MultiMesh.mesh from an instanced glb and applies the packed instance transforms.
## Generated by shared-tools/world_build; re-export rather than edit.
## A glb can have several MeshInstance3D parts (e.g. a tree's crown and trunk): the first part uses this
## node's MultiMesh and every further part becomes a child MultiMeshInstance3D with the same instances,
## so the whole prop renders. Surface materials stay on the mesh resources; a part's material_override is kept.
## instance_xforms: 12 floats per instance in tscn Transform3D order (3x3 basis rows, then origin):
## (xx, xy, xz, yx, yy, yz, zx, zy, zz, ox, oy, oz).

@export var source_scene: PackedScene
@export var instance_xforms: PackedFloat32Array = PackedFloat32Array()

func _ready() -> void:
	if multimesh == null:
		multimesh = MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
	var parts: Array = []
	if source_scene != null and multimesh.mesh == null:
		var inst := source_scene.instantiate()
		_collect(inst, Transform3D.IDENTITY, parts)
		inst.free()
	if parts.is_empty():
		_fill(multimesh, Transform3D.IDENTITY)
		return
	for i in parts.size():
		var part: Dictionary = parts[i]
		var target: MultiMeshInstance3D = self
		if i > 0:
			target = MultiMeshInstance3D.new()
			target.name = "part%d" % i
			target.multimesh = MultiMesh.new()
			target.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			target.visibility_range_begin = visibility_range_begin
			target.visibility_range_end = visibility_range_end
			target.visibility_range_end_margin = visibility_range_end_margin
			target.visibility_range_fade_mode = visibility_range_fade_mode
			add_child(target)
		target.multimesh.mesh = part["mesh"]
		if part["material_override"] != null:
			target.material_override = part["material_override"]
		_fill(target.multimesh, part["xform"])

func _collect(n: Node, parent_xf: Transform3D, out: Array) -> void:
	var xf := parent_xf
	if n is Node3D:
		xf = parent_xf * (n as Node3D).transform
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null and (n as MeshInstance3D).visible:
		var mi := n as MeshInstance3D
		out.append({"mesh": mi.mesh, "xform": xf, "material_override": mi.material_override})
	for c in n.get_children():
		_collect(c, xf, out)

func _fill(mm: MultiMesh, rel: Transform3D) -> void:
	var n := int(instance_xforms.size() / 12)
	if n == 0:
		return
	if mm.instance_count != 0:
		mm.instance_count = 0
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.instance_count = n
	for i in n:
		var o := i * 12
		var b := Basis(Vector3(instance_xforms[o], instance_xforms[o + 3], instance_xforms[o + 6]),
				Vector3(instance_xforms[o + 1], instance_xforms[o + 4], instance_xforms[o + 7]),
				Vector3(instance_xforms[o + 2], instance_xforms[o + 5], instance_xforms[o + 8]))
		mm.set_instance_transform(i, Transform3D(b, Vector3(instance_xforms[o + 9], instance_xforms[o + 10], instance_xforms[o + 11])) * rel)
"""

DEFAULT_MULTIMESH_THRESHOLD = 6
DEFAULT_MULTIMESH_EXCLUDE_TAGS = ("unique", "hero", "animated", "building", "shop", "house")
CLASS_PRIORITY = ("building", "shop", "house", "tree", "foliage", "nature", "skate",
                  "lamp", "bench", "street", "prop")
DEFAULT_VIS = {
    "default": {"begin": 0.0, "end": 150.0, "end_margin": 20.0, "fade_mode": 0},
    "tree": {"begin": 0.0, "end": 220.0, "end_margin": 30.0, "fade_mode": 0},
    "foliage": {"begin": 0.0, "end": 220.0, "end_margin": 30.0, "fade_mode": 0},
    "nature": {"begin": 0.0, "end": 220.0, "end_margin": 30.0, "fade_mode": 0},
    "prop": {"begin": 0.0, "end": 100.0, "end_margin": 15.0, "fade_mode": 0},
    "street": {"begin": 0.0, "end": 120.0, "end_margin": 15.0, "fade_mode": 0},
    "lamp": {"begin": 0.0, "end": 120.0, "end_margin": 15.0, "fade_mode": 0},
    "bench": {"begin": 0.0, "end": 100.0, "end_margin": 15.0, "fade_mode": 0},
    "skate": {"begin": 0.0, "end": 100.0, "end_margin": 15.0, "fade_mode": 0},
    "building": {"begin": 0.0, "end": 400.0, "end_margin": 40.0, "fade_mode": 0},
    "shop": {"begin": 0.0, "end": 400.0, "end_margin": 40.0, "fade_mode": 0},
    "house": {"begin": 0.0, "end": 400.0, "end_margin": 40.0, "fade_mode": 0},
    "zone": {"begin": 0.0, "end": 500.0, "end_margin": 50.0, "fade_mode": 0},
    "path": {"begin": 0.0, "end": 300.0, "end_margin": 30.0, "fade_mode": 0},
}


def godot_settings(cfg):
    g = dict(cfg.godot or {})
    vis = dict(DEFAULT_VIS)
    for k, v in (g.get("visibility_range") or {}).items():
        base = dict(vis.get(k) or vis["default"])
        base.update({kk: float(vv) if kk != "fade_mode" else int(vv) for kk, vv in v.items()})
        vis[k] = base
    thr = g.get("multimesh_threshold", DEFAULT_MULTIMESH_THRESHOLD)
    excl = tuple(g.get("multimesh_exclude_tags", DEFAULT_MULTIMESH_EXCLUDE_TAGS))
    return {"visibility": vis, "threshold": int(thr), "exclude_tags": excl}


def asset_class(entity):
    tags = entity.get("tags") or []
    for c in CLASS_PRIORITY:
        if c in tags:
            return c
    a = entity.get("asset") or ""
    if a.startswith("builtin:"):
        name = a.split(":", 1)[1]
        if name in DEFAULT_VIS:
            return name
    if a.startswith("props/"):
        return "prop"
    return "default"


def vis_for(settings, cls):
    return dict(settings["visibility"].get(cls) or settings["visibility"]["default"])


def _vis_lines(vis):
    return (f"visibility_range_begin = {_f(vis['begin'])}\n"
            f"visibility_range_end = {_f(vis['end'])}\n"
            f"visibility_range_end_margin = {_f(vis['end_margin'])}\n"
            f"visibility_range_fade_mode = {int(vis.get('fade_mode', 0))}")


def _vis_meta(vis):
    return (f"metadata/wb_vis_begin = {_f(vis['begin'])}\n"
            f"metadata/wb_vis_end = {_f(vis['end'])}\n"
            f"metadata/wb_vis_end_margin = {_f(vis['end_margin'])}\n"
            f"metadata/wb_vis_fade_mode = {int(vis.get('fade_mode', 0))}")


def _xform_floats(rot_y_deg, scale, x, y, z):
    """12 floats in tscn Transform3D constructor order (xx,yx,zx, xy,yy,zy, xz,yz,zz, xo,yo,zo)."""
    a = math.radians(rot_y_deg)
    c, s = math.cos(a) * scale, math.sin(a) * scale
    return [c, 0, s, 0, scale, 0, -s, 0, c, x, y, z]


def _multimesh_buffer_floats(rot_y_deg, scale, x, y, z):
    """12 floats in Godot MultiMesh TRANSFORM_3D buffer order: the three matrix rows, each + its origin
    component: (b00, b01, b02, ox,  b10, b11, b12, oy,  b20, b21, b22, oz), b = the Transform3D basis as in
    the .tscn text (rotation about +Y: [c 0 s / 0 1 0 / -s 0 c]). Verified against MultiMesh.get_instance_transform
    in Godot 4.7.2 (the previous release wrote the transpose, i.e. the yaw mirrored, into this buffer).
    """
    a = math.radians(rot_y_deg)
    c, s = math.cos(a) * scale, math.sin(a) * scale
    return [c, 0, s, x, 0, scale, 0, y, -s, 0, c, z]


def _can_batch(entity, exclude_tags):
    if entity.get("no_batch") or entity.get("parts"):  # structure pieces carry collision: never MultiMesh
        return False
    tags = set(entity.get("tags") or [])
    if tags & set(exclude_tags):
        return False
    asset = entity.get("asset") or ""
    if asset.endswith("/gull.glb") or "/characters/" in asset:
        return False
    return True


def _partition_entities(entities, threshold, exclude_tags):
    groups = {}
    for e in entities:
        groups.setdefault(e["asset"], []).append(e)
    individuals, batches = [], {}
    for asset, ents in groups.items():
        batchable = [e for e in ents if _can_batch(e, exclude_tags)]
        rest = [e for e in ents if e not in batchable]
        if len(batchable) >= threshold:
            batches[asset] = batchable
            individuals.extend(rest)
        else:
            individuals.extend(ents)
    individuals.sort(key=lambda e: e.get("seq") or e["id"])
    return individuals, batches


def write_chunk_tscn(region_data, path, settings, script_prefix=RES_ROOT):
    """Write one region's .tscn. region_data is a slice of world_data plus region/ops_hash/bounds."""
    ext, subs, nodes = [], [], []
    ext_ids, sub_ids = {}, {}

    def ext_res(res_path, typ="PackedScene"):
        key = (typ, res_path)
        if key not in ext_ids:
            ext_ids[key] = f"{len(ext_ids) + 1}_wb"
            ext.append(f'[ext_resource type="{typ}" path="{res_path}" id="{ext_ids[key]}"]')
        return ext_ids[key]

    def sub_res(key, block):
        if key not in sub_ids:
            sub_ids[key] = f"wb_{len(sub_ids) + 1}"
            subs.append(block.replace("@ID@", sub_ids[key]))
        return sub_ids[key]

    def mat(color):
        return sub_res(("mat", color), f'[sub_resource type="StandardMaterial3D" id="@ID@"]\nalbedo_color = {_color(color)}')

    rid = region_data["region"]
    chunk_script = ext_res(script_prefix + "world_build_chunk.gd", "Script")
    mm_script = ext_res(script_prefix + "world_build_multimesh.gd", "Script")
    root = node_name(f"WB_{rid}")
    nodes.append(
        f'[node name="{root}" type="Node3D"]\n'
        f'script = ExtResource("{chunk_script}")\n'
        f'metadata/wb_region = {_gd_str(rid)}\n'
        f'metadata/wb_ops_hash = {_gd_str(region_data.get("ops_hash") or "")}\n'
        f'metadata/wb_head_seq = {int(region_data.get("head_seq") or 0)}'
    )
    for g in ("Zones", "Paths", "Entities", "MultiMeshes", "NPCSpawns"):
        nodes.append(f'[node name="{g}" type="Node3D" parent="."]')

    zone_vis = vis_for(settings, "zone")
    for z in region_data["zones"]:
        x0, z0, x1, z1 = z["rect"]
        mesh = sub_res(("plane", round(x1 - x0, 4), round(z1 - z0, 4)),
                       f'[sub_resource type="PlaneMesh" id="@ID@"]\nsize = Vector2({_f(x1 - x0)}, {_f(z1 - z0)})')
        nodes.append(f'[node name="{z["node_name"]}" type="MeshInstance3D" parent="Zones"]\n'
                     f'transform = {_xform(0, 1, (x0 + x1) / 2, 0.01 + 0.002 * z["order"], (z0 + z1) / 2)}\n'
                     f'mesh = SubResource("{mesh}")\nmaterial_override = SubResource("{mat(z["color"])}")\n'
                     f'{_vis_lines(zone_vis)}\nmetadata/wb_zone = {_gd_str(z["zone"])}')

    path_vis = vis_for(settings, "path")
    for p in region_data["paths"]:
        pts = _path_points_text(p)
        tilts = ", ".join("0" for _ in p["points"])
        curve = sub_res(("curve", p["id"]), f'[sub_resource type="Curve3D" id="@ID@"]\n_data = {{\n'
                        f'"points": PackedVector3Array({pts}),\n"tilts": PackedFloat32Array({tilts})\n}}\n'
                        f'point_count = {len(p["points"])}')
        nodes.append(f'[node name="{p["node_name"]}" type="Path3D" parent="Paths"]\ncurve = SubResource("{curve}")\n'
                     f'metadata/wb_kind = {_gd_str(p["kind"])}\nmetadata/wb_width = {_f(p["width"])}')
        col = {"road": "#46464f", "street": "#55555f", "footpath": "#e1cda0", "bus": "#ffcc40"}.get(p["kind"], "#ff3d6b")
        for i in range(len(p["points"]) - 1):
            (ax, az), (bx, bz) = p["points"][i], p["points"][i + 1]
            if p.get("points_y"):
                xf, ln = _seg_xform(ax, p["points_y"][i], az, bx, p["points_y"][i + 1], bz, 0.03)
            else:
                ln = math.hypot(bx - ax, bz - az)
                xf = _xform(math.degrees(math.atan2(-(bz - az), bx - ax)), 1, (ax + bx) / 2, 0.03, (az + bz) / 2)
            mesh = sub_res(("seg", round(ln, 4), p["width"]), f'[sub_resource type="BoxMesh" id="@ID@"]\n'
                           f'size = Vector3({_f(ln)}, 0.04, {_f(p["width"])})')
            nodes.append(f'[node name="seg{i}" type="MeshInstance3D" parent="Paths/{p["node_name"]}"]\n'
                         f'transform = {xf}\n'
                         f'mesh = SubResource("{mesh}")\nmaterial_override = SubResource("{mat(col)}")\n'
                         f'{_vis_lines(path_vis)}')

    individuals, batches = _partition_entities(
        region_data["entities"], settings["threshold"], settings["exclude_tags"])

    def emit_individual(e, par="Entities"):
        vis = e.get("vis") or vis_for(settings, asset_class(e))
        meta = (f'metadata/wb_id = {_gd_str(e["id"])}\nmetadata/wb_asset = {_gd_str(e["asset"])}\n'
                f'metadata/wb_tags = {_gd_str(",".join(e["tags"]))}\n{_vis_meta(vis)}'
                f'{_catalog_meta(e)}{_ground_meta(e)}')
        xf = _xform(e["rot_y"], e["scale"], e["pos"][0], e["pos"][1], e["pos"][2])
        if e["res_path"]:
            nodes.append(f'[node name="{e["node_name"]}" parent="{par}" instance=ExtResource("{ext_res(e["res_path"])}")]\n'
                         f'transform = {xf}\n{meta}')
            if e.get("light"):
                nodes.append(_light_nodes(e, f'{par}/{e["node_name"]}'))
        elif e.get("parts"):
            nodes.append(f'[node name="{e["node_name"]}" type="Node3D" parent="{par}"]\ntransform = {xf}\n{meta}\n'
                         f'metadata/wb_structure = true')
            nodes.extend(_structure_nodes(e, par, sub_res, mat, "\n" + _vis_lines(vis)))
        else:
            w, d = e["footprint"]
            h = e["height"]
            if e["shape"] == "cylinder":
                mesh = sub_res(("cyl", w, h), f'[sub_resource type="CylinderMesh" id="@ID@"]\n'
                               f'top_radius = {_f(w / 2)}\nbottom_radius = {_f(w / 2)}\nheight = {_f(h)}')
            else:
                mesh = sub_res(("box", w, d, h), f'[sub_resource type="BoxMesh" id="@ID@"]\n'
                               f'size = Vector3({_f(w)}, {_f(h)}, {_f(d)})')
            nodes.append(f'[node name="{e["node_name"]}" type="Node3D" parent="{par}"]\ntransform = {xf}\n{meta}')
            nodes.append(f'[node name="Mesh" type="MeshInstance3D" parent="{par}/{e["node_name"]}"]\n'
                         f'transform = {_xform(0, 1, 0, h / 2, 0)}\nmesh = SubResource("{mesh}")\n'
                         f'material_override = SubResource("{mat(e["color"])}")\n{_vis_lines(vis)}')

    for e in individuals:
        emit_individual(e)

    mm_info = []
    for asset, ents in sorted(batches.items(), key=lambda kv: kv[0]):
        sample = ents[0]
        vis = sample.get("vis") or vis_for(settings, asset_class(sample))
        xforms, buf = [], []
        for e in ents:
            y = e["pos"][1]
            if not e["res_path"]:
                y = e["pos"][1] + e["height"] * e["scale"] / 2.0
            xforms.extend(_xform_floats(e["rot_y"], e["scale"], e["pos"][0], y, e["pos"][2]))
            buf.extend(_multimesh_buffer_floats(e["rot_y"], e["scale"], e["pos"][0], y, e["pos"][2]))
        packed_xforms = ", ".join(_f(v) for v in xforms)
        packed_buf = ", ".join(_f(v) for v in buf)
        mm_mesh_id = None
        if not sample["res_path"]:
            w, d, h = sample["footprint"][0], sample["footprint"][1], sample["height"]
            if sample["shape"] == "cylinder":
                mm_mesh_id = sub_res(("cyl", w, h), f'[sub_resource type="CylinderMesh" id="@ID@"]\n'
                                     f'top_radius = {_f(w / 2)}\nbottom_radius = {_f(w / 2)}\nheight = {_f(h)}')
            else:
                mm_mesh_id = sub_res(("box", w, d, h), f'[sub_resource type="BoxMesh" id="@ID@"]\n'
                                     f'size = Vector3({_f(w)}, {_f(h)}, {_f(d)})')
        mm = sub_res(("mm", asset, len(ents)),
                     f'[sub_resource type="MultiMesh" id="@ID@"]\ntransform_format = 1\n'
                     + (f'mesh = SubResource("{mm_mesh_id}")\n' if mm_mesh_id else "")
                     + f'instance_count = {len(ents)}\nbuffer = PackedFloat32Array({packed_buf})')
        mm_name = node_name("mm_" + asset.replace("/", "_"))
        body = (f'[node name="{mm_name}" type="MultiMeshInstance3D" parent="MultiMeshes"]\n'
                f'script = ExtResource("{mm_script}")\n'
                f'multimesh = SubResource("{mm}")\n'
                f'instance_xforms = PackedFloat32Array({packed_xforms})\n')
        if sample["res_path"]:
            body += f'source_scene = ExtResource("{ext_res(sample["res_path"])}")\n'
        else:
            body += f'material_override = SubResource("{mat(sample["color"])}")\n'
        body += (f'{_vis_lines(vis)}\nmetadata/wb_asset = {_gd_str(asset)}\n'
                 f'metadata/wb_count = {len(ents)}\n{_vis_meta(vis)}{_catalog_meta(sample)}')
        nodes.append(body)
        mm_info.append({"node": mm_name, "asset": asset, "count": len(ents),
                        "entity_ids": [e["id"] for e in ents], "class": asset_class(sample),
                        "visibility_range": [vis["begin"], vis["end"], vis["end_margin"]]})

    for n in region_data["npcs"]:
        nodes.append(f'[node name="{n["node_name"]}" type="Marker3D" parent="NPCSpawns" groups=["wb_npc_spawn"]]\n'
                     f'transform = {_xform(n["rot_y"], 1, n["pos"][0], n["pos"][1], n["pos"][2])}\n'
                     f'metadata/wb_archetype = {_gd_str(n["archetype"])}\nmetadata/wb_count = {n["count"]}\n'
                     f'metadata/wb_tags = {_gd_str(",".join(n["tags"]))}')

    head = f"[gd_scene load_steps={len(ext) + len(subs) + 1} format=3]"
    text = "\n\n".join([head] + ext + subs + nodes) + "\n"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return {"ext_resources": len(ext), "sub_resources": len(subs), "nodes": len(nodes),
            "multimeshes": mm_info, "instanced": len(individuals)}


def _region_slice(data, snap, cfg, rid):
    ents = [e for e in data["entities"] if e["region"] == rid]
    zones = [z for z in data["zones"] if z["region"] == rid]
    paths = [p for p in data["paths"] if p["region"] == rid]
    npcs = [n for n in data["npcs"] if n["region"] == rid]
    rsnap = snap["regions"].get(rid, {})
    return {"region": rid, "entities": ents, "zones": zones, "paths": paths, "npcs": npcs,
            "ops_hash": rsnap.get("head_hash") or "", "head_seq": rsnap.get("head_seq") or 0,
            "bounds": list(rsnap.get("bounds") or cfg.bounds(rid))}


def _copy_assets(cfg, data, pkg, res_prefix):
    copied, missing = [], []
    for a in sorted({e["asset"] for e in data["entities"] if e["res_path"] and not e.get("catalog_id")}):
        src = cfg.asset_abspath(a)
        if src and os.path.isfile(src) and res_prefix.startswith(RES_ROOT):
            dst = os.path.join(pkg, res_prefix[len(RES_ROOT):], a)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(a)
        else:
            missing.append(a)
    return copied, missing


def _normalize_formats(formats):
    """Accept old names (tscn/json/both) and new names (chunks/loader/combined/all)."""
    if formats is None:
        return {"chunks"}
    if isinstance(formats, str):
        formats = (formats,)
    s = set(formats)
    if "both" in s:
        s.update({"combined", "loader"})
        s.discard("both")
    if "all" in s:
        return {"chunks", "loader", "combined"}
    if "tscn" in s:
        s.add("combined")
        s.discard("tscn")
    if "json" in s:
        s.add("loader")
        s.discard("json")
    return s or {"chunks"}


def _asset_records(entities, index, catalog):
    """{asset: manifest license row} for the assets used by `entities` (catalog props get catalog facts)."""
    recs, placed = {}, {}
    for e in entities:
        a = e["asset"]
        if e.get("catalog_id"):
            placed.setdefault(a, set()).add(e["placed_asset"])
            if a not in recs:
                recs[a] = catalog.license_record(catalog.props[e["catalog_id"]], asset=a)
        elif a not in recs:
            recs[a] = Lic.record_for_export(a, index)
    for a, ps in placed.items():
        recs[a]["placed_as"] = sorted(ps)
    return recs


def _y_range(items):
    ys = [i["pos"][1] for i in items]
    return [min(ys), max(ys)] if ys else None


def export(snap, cfg, out_dir, copy_assets=True, formats=None, with_loader=False,
           multimesh_threshold=None, force_licenses=False, catalog=None, heightmap=None,
           heightmap_strict=False, lamp_lights=True):
    """Export a snapshot. Default format is per-region chunks + sidecar manifests.

    Raises OpRejected if a placed asset has unknown or disallowed licensing, unless force_licenses.
    `catalog` (catalog.Catalog) and `heightmap` (terrain.Heightmap) are optional, see the module docstring.
    With `heightmap_strict` a point outside the heightmap raises BadInput instead of clamping to the edge.
    """
    fmt = _normalize_formats(formats)
    if with_loader:
        fmt.add("loader")
    settings = godot_settings(cfg)
    if multimesh_threshold is not None:
        settings["threshold"] = int(multimesh_threshold)
    name = node_name(cfg.name)
    pkg = os.path.join(out_dir, "world_build")
    os.makedirs(pkg, exist_ok=True)
    res_prefix = cfg.godot.get("asset_res_prefix", RES_ROOT + "assets/")
    data = world_data(snap, cfg, res_prefix)

    index = Lic.load_index(cfg, catalog)
    lic_issues = Lic.check_entities(cfg, snap, index)
    catalog_info = apply_catalog(data, cfg, catalog, lamp_lights) if catalog is not None else None
    terrain_info = apply_heightmap(data, heightmap, heightmap_strict) if heightmap is not None else None
    if lic_issues and not force_licenses:
        raise OpRejected("export refused: " + "; ".join(i["message"] for i in lic_issues),
                         problems=lic_issues)

    written = []
    chunks = []
    if "chunks" in fmt:
        os.makedirs(os.path.join(pkg, "chunks"), exist_ok=True)
        for fn, text in (("world_build_chunk.gd", CHUNK_GD), ("world_build_multimesh.gd", MULTIMESH_GD)):
            lp = os.path.join(pkg, fn)
            with open(lp, "w", encoding="utf-8") as f:
                f.write(text)
            written.append(lp)
        for rid in sorted(snap["regions"]):
            sl = _region_slice(data, snap, cfg, rid)
            tscn_path = os.path.join(pkg, "chunks", f"{rid}.tscn")
            info = write_chunk_tscn(sl, tscn_path, settings)
            assets = list(_asset_records(sl["entities"], index, catalog).values())
            sidecar = {
                "schema": "world_build/chunk_manifest/1",
                "region": rid,
                "bounds": sl["bounds"],
                "ops_hash": sl["ops_hash"],
                "head_seq": sl["head_seq"],
                "counts": {"entities": len(sl["entities"]), "zones": len(sl["zones"]),
                           "paths": len(sl["paths"]), "npcs": len(sl["npcs"]),
                           "npc_total": sum(n["count"] for n in sl["npcs"]),
                           "multimeshes": len(info["multimeshes"]),
                           "instanced": info["instanced"]},
                "multimeshes": info["multimeshes"],
                "assets": assets,
                "scene": f"res://world_build/chunks/{rid}.tscn",
            }
            if catalog_info is not None:
                sidecar["catalog"] = {"path": catalog_info["path"], "kit": catalog_info["kit"],
                                      "install_path": catalog_info["install_path"],
                                      "kit_props": sorted({e["catalog_id"] for e in sl["entities"] if e.get("catalog_id")}),
                                      "replaced_builtins": sum(1 for e in sl["entities"]
                                                               if e.get("catalog_id") and e["placed_asset"].startswith("builtin:"))}
            if terrain_info is not None:
                sidecar["terrain"] = {"heightmap": terrain_info["path"], "grid": terrain_info["grid"],
                                      "snapped": {"entities": len(sl["entities"]), "npcs": len(sl["npcs"]),
                                                  "path_points": sum(len(p["points"]) for p in sl["paths"])},
                                      "entity_y_range": _y_range(sl["entities"]),
                                      "npc_y_range": _y_range(sl["npcs"])}
            man_path = os.path.join(pkg, "chunks", f"{rid}.manifest.json")
            with open(man_path, "w", encoding="utf-8") as f:
                json.dump(sidecar, f, indent=2)
            written += [tscn_path, man_path]
            chunks.append({"region": rid, "scene": f"world_build/chunks/{rid}.tscn",
                           "manifest": f"world_build/chunks/{rid}.manifest.json",
                           "ops_hash": sl["ops_hash"], "head_seq": sl["head_seq"],
                           "bounds": sl["bounds"], "multimeshes": info["multimeshes"],
                           "tscn": {k: info[k] for k in ("ext_resources", "sub_resources", "nodes")}})

    if "loader" in fmt:
        pth = os.path.join(pkg, f"{name}.world.json")
        with open(pth, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        lp = os.path.join(pkg, "world_build_loader.gd")
        with open(lp, "w", encoding="utf-8") as f:
            f.write(LOADER_GD.replace("__NAME__", name))
        written += [pth, lp]

    combined_info = {}
    if "combined" in fmt:
        pth = os.path.join(pkg, f"{name}.tscn")
        combined_info = write_tscn(data, pth)
        written.append(pth)

    copied, missing = _copy_assets(cfg, data, pkg, res_prefix) if copy_assets else ([], [])

    all_assets = _asset_records(data["entities"], index, catalog)

    manifest = {
        "schema": "world_build/export_manifest/2",
        "world": cfg.name, "snapshot": snap.get("name"),
        "heads": data["heads"],
        "ops_hashes": {rid: snap["regions"][rid].get("head_hash") for rid in snap["regions"]},
        "counts": {k: len(data[k]) for k in ("entities", "zones", "paths", "npcs")},
        "npc_total": sum(n["count"] for n in data["npcs"]),
        "format": sorted(fmt),
        "multimesh_threshold": settings["threshold"],
        "chunks": chunks,
        "combined": combined_info or None,
        "assets": list(all_assets.values()),
        "assets_copied": copied, "assets_missing": missing,
        "asset_res_prefix": res_prefix,
        "license_issues": lic_issues,
        "catalog": catalog_info,
        "heightmap": terrain_info,
        "files": [os.path.relpath(w, out_dir) for w in written],
    }
    with open(os.path.join(pkg, "EXPORT_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


_ = C
