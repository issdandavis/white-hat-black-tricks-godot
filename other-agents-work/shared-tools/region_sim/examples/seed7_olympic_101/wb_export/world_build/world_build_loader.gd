class_name WorldBuildLoader
extends Node3D
## Builds a world_build export (shared-tools/world_build) at runtime from its .world.json.
## Generated file: re-export with `wb export` instead of editing by hand.
## Coordinates: metres, +x east, +z south, y up (same as godot_slice/scripts/town_data.gd).

@export_file("*.json") var data_path: String = "res://world_build/region_seed7.world.json"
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
