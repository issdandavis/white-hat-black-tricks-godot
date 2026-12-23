class_name PBPieces
extends RefCounted
## Piece catalog for live building.
##  * STRUCTURES: Fortnite-style 4 m grid pieces from pieces.json (twin of world_build's STRUCTURE_PIECES): procedural
##    ArrayMesh (per-face UV 0..1 + UV2 = face size in metres, which the SAO shaders use for crisp edge lines) and
##    real StaticBody3D collision (boxes / convex wedge / convex gable) so players can walk, jump and skate on them.
##  * PROPS: Graphy 2's World Graphics Kit (res://world_kit/prop_catalog.json, original/CC0 only) when it is mounted,
##    plus primitive fallbacks (fir, alder, sodium streetlamp, boulder, bench, crate) so the module works without it.
## MIT License - original code for White Hat, Black Tricks.

const BUILD_LAYER := 1 << 9   # physics layer 10: live-build pieces (also on layer 1 so players collide)

var spec: Dictionary = {}
var grid: Dictionary = {}
var reach := Vector2(2.5, 18.0)
var structures: Array[Dictionary] = []
var props: Array[Dictionary] = []
var kit_root := ""
var kit_loaded := false
var kit_name := ""
var _by_key := {}
var _mesh_cache := {}

func _init(kit_path := "res://world_kit") -> void:
	var base := (get_script() as Script).resource_path.get_base_dir()
	var j := load(base + "/pieces.json") as JSON
	spec = j.data if j != null and typeof(j.data) == TYPE_DICTIONARY else {}
	if spec.is_empty():
		push_error("PBPieces: cannot read %s/pieces.json" % base)
		return
	grid = spec["grid"]
	reach = Vector2(float(spec["reach"]["min"]), float(spec["reach"]["max"]))
	for s in spec["structures"]:
		var d := {"key": "structures/" + String(s["id"]), "category": "structures", "id": String(s["id"]),
			"label": String(s["label"]), "icon": String(s["icon"]), "wb_asset": String(s["wb_asset"]),
			"snap": String(s["snap"]), "offset": _v3(s["offset"]), "y_offset": float(s["y_offset"]),
			"footprint": Vector2(float(s["footprint"][0]), float(s["footprint"][1])), "height": float(s["height"]),
			"color": Color(String(s["color"])), "parts": s["parts"], "solid": true}
		structures.append(d)
		_by_key[d["key"]] = d
	_load_props(kit_path)

static func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

func list(category: String) -> Array[Dictionary]:
	return structures if category == "structures" else props

## Look up by "structures/wall", "props/fir_a" or a bare id ("wall", "fir_a"; structures win).
func find(key: String) -> Dictionary:
	if _by_key.has(key):
		return _by_key[key]
	for c in ["structures/", "props/"]:
		if _by_key.has(c + key):
			return _by_key[c + key]
	return {}

func listing() -> Dictionary:
	var out := {}
	for c in ["structures", "props"]:
		var rows: Array = []
		for d in list(c):
			rows.append({"id": d["id"], "label": d["label"], "footprint": [d["footprint"].x, d["footprint"].y],
				"height": d["height"], "snap": d.get("snap", "free"), "solid": d.get("solid", true),
				"source": d.get("source", "structure")})
		out[c] = rows
	return out

# ------------------------------------------------------------------ props

func _load_props(kit_path: String) -> void:
	var fallback := {}
	for p in spec.get("props_fallback", []):
		fallback[String(p["id"])] = p
	var overrides: Dictionary = spec.get("prop_overrides", {})
	var builtin_map: Dictionary = spec.get("prop_builtin", {})
	var seen := {}
	kit_root = kit_path.trim_suffix("/")
	var cat_path := kit_root + "/prop_catalog.json"
	if kit_root != "" and FileAccess.file_exists(cat_path):
		var cat: Variant = JSON.parse_string(FileAccess.get_file_as_string(cat_path))
		if typeof(cat) == TYPE_DICTIONARY and typeof(cat.get("props")) == TYPE_ARRAY:
			kit_name = String(cat.get("kit", "World Graphics Kit"))
			var rows: Array = cat["props"].duplicate()
			var pref: Array = spec.get("props_preferred", [])
			rows.sort_custom(func(a, b) -> bool:
				var ia := pref.find(a.get("id", ""))
				var ib := pref.find(b.get("id", ""))
				ia = 999 if ia < 0 else ia
				ib = 999 if ib < 0 else ib
				return ia < ib if ia != ib else String(a.get("id", "")) < String(b.get("id", "")))
			for row in rows:
				var lic := String(row.get("license", ""))
				var path := kit_root + "/" + String(row.get("glb_path", ""))
				if not (lic in ["original", "CC0"]) or not ResourceLoader.exists(path):
					continue   # strictly original/CC0, and only what is actually there
				var ps := load(path) as PackedScene
				if ps == null:
					continue
				var id := String(row["id"])
				var box := _measure(ps)
				var d := {"key": "props/" + id, "category": "props", "id": id, "label": id.capitalize(),
					"icon": _prop_icon(id), "snap": "free", "offset": Vector3.ZERO, "y_offset": 0.0,
					"footprint": Vector2(maxf(0.3, box.size.x), maxf(0.3, box.size.z)), "height": maxf(0.2, box.end.y),
					"solid": String(row.get("collider", "")) != "none", "scene": ps, "glb_path": String(row["glb_path"]),
					"wb_builtin": String(row.get("replaces", builtin_map.get(id, "builtin:crate"))),
					"license": lic, "source": "kit"}
				if row.has("light_anchor"):
					d["light_anchor"] = _v3(row["light_anchor"])
					d["light_color"] = Color(String(row.get("light_color", "#FF9A3C")))
				_apply_override(d, overrides.get(id, {}))
				props.append(d)
				_by_key[d["key"]] = d
				seen[id] = true
			kit_loaded = not seen.is_empty()
	for id in fallback:
		if seen.has(id):
			continue
		var p: Dictionary = fallback[id]
		var d := {"key": "props/" + String(id), "category": "props", "id": String(id), "label": String(p["label"]),
			"icon": _prop_icon(String(id)), "snap": "free", "offset": Vector3.ZERO, "y_offset": 0.0,
			"footprint": Vector2(float(p["footprint"][0]), float(p["footprint"][1])), "height": float(p["height"]),
			"solid": bool(p.get("solid", true)), "prim": String(p["prim"]), "color": Color(String(p["color"])),
			"glb_path": "", "wb_builtin": String(builtin_map.get(id, "builtin:crate")), "license": "original",
			"source": "primitive"}
		if p.has("light_anchor"):
			d["light_anchor"] = _v3(p["light_anchor"])
			d["light_color"] = Color(String(p.get("light_color", "#FF9A3C")))
		props.append(d)
		_by_key[d["key"]] = d

func _apply_override(d: Dictionary, o: Dictionary) -> void:
	if o.has("footprint"):
		d["footprint"] = Vector2(float(o["footprint"][0]), float(o["footprint"][1]))
	if o.has("solid"):
		d["solid"] = bool(o["solid"])

static func _prop_icon(id: String) -> String:
	if id.begins_with("fir") or id == "alder" or id.begins_with("fern"):
		return "tree"
	if id.contains("lamp") or id.contains("post") or id.contains("lantern"):
		return "lamp"
	if id.begins_with("boulder"):
		return "rock"
	if id.contains("sign"):
		return "sign"
	if id.contains("bridge") or id.contains("boardwalk"):
		return "platform"
	if id == "bench":
		return "bench"
	return "crate"

## Local AABB of a packed scene (mesh AABBs through their local transforms), measured once per prop.
static func _measure(ps: PackedScene) -> AABB:
	var n := ps.instantiate()
	var acc := [AABB(), false]
	_accum(n, Transform3D.IDENTITY, acc)
	n.free()
	return acc[0] if acc[1] else AABB(Vector3(-0.5, 0, -0.5), Vector3(1, 1, 1))

static func _accum(n: Node, xf: Transform3D, acc: Array) -> void:
	var t := xf
	if n is Node3D:
		t = xf * (n as Node3D).transform
	if n is VisualInstance3D and not (n is Light3D):
		var b: AABB = t * (n as VisualInstance3D).get_aabb()
		acc[0] = b if not acc[1] else (acc[0] as AABB).merge(b)
		acc[1] = true
	for c in n.get_children():
		_accum(c, t, acc)

# ------------------------------------------------------------------ structure meshes + collision

## One ArrayMesh per structure (all parts, one surface). Cached.
func mesh_for(def: Dictionary) -> ArrayMesh:
	var key := String(def["key"])
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in def["parts"]:
		_part_faces(st, part)
	var m := st.commit()
	_mesh_cache[key] = m
	return m

static func part_points(part: Dictionary) -> PackedVector3Array:
	var s := _v3(part["size"])
	var c := _v3(part["center"])
	var hw := s.x / 2.0
	var hh := s.y / 2.0
	var hd := s.z / 2.0
	var b := c.y - hh
	var k := String(part["kind"])
	var pts := PackedVector3Array()
	if k == "box":
		for y in [c.y - hh, c.y + hh]:
			for z in [c.z - hd, c.z + hd]:
				for x in [c.x - hw, c.x + hw]:
					pts.append(Vector3(x, y, z))
	elif k == "wedge":   # rises from b at +z to b+h at -z (matches world_build export)
		pts = PackedVector3Array([Vector3(-hw, b, hd), Vector3(hw, b, hd), Vector3(-hw, b, -hd), Vector3(hw, b, -hd),
			Vector3(-hw, b + s.y, -hd), Vector3(hw, b + s.y, -hd)])
		for i in pts.size():
			pts[i] += Vector3(c.x, 0, c.z)
	else:                # gable: ridge along z at x = 0
		pts = PackedVector3Array([Vector3(-hw, b, hd), Vector3(hw, b, hd), Vector3(-hw, b, -hd), Vector3(hw, b, -hd),
			Vector3(0, b + s.y, hd), Vector3(0, b + s.y, -hd)])
		for i in pts.size():
			pts[i] += Vector3(c.x, 0, c.z)
	return pts

static func _part_faces(st: SurfaceTool, part: Dictionary) -> void:
	var p := part_points(part)
	var k := String(part["kind"])
	var ctr := Vector3.ZERO
	for q in p:
		ctr += q
	ctr /= float(p.size())
	var faces: Array = []
	if k == "box":   # index = x + 2z + 4y
		faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
	elif k == "wedge":
		faces = [[0, 1, 3, 2], [2, 3, 5, 4], [0, 4, 5, 1], [0, 2, 4], [1, 5, 3]]
	else:
		faces = [[0, 1, 3, 2], [0, 4, 5, 2], [1, 3, 5, 4], [0, 1, 4], [2, 5, 3]]
	for f in faces:
		var pts: Array[Vector3] = []
		for i in f:
			pts.append(p[i])
		_face(st, pts, ctr)

## Emit one planar face (tri or quad) with outward normal, clockwise front winding (Godot), UV 0..1, UV2 = size.
static func _face(st: SurfaceTool, pts: Array[Vector3], ctr: Vector3) -> void:
	var fc := Vector3.ZERO
	for q in pts:
		fc += q
	fc /= float(pts.size())
	var n := (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
	if n.dot(fc - ctr) < 0.0:
		n = -n
	# Godot front faces are clockwise seen from outside: cross(b-a, c-a) must point inward (against n)
	if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(n) > 0.0:
		pts.reverse()
	var w := pts[0].distance_to(pts[1])
	var h := pts[1].distance_to(pts[2])
	var uvs: Array[Vector2] = [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
	if pts.size() == 3:
		uvs = [Vector2(0, 0), Vector2(1, 0), Vector2(0.5, 1)]
	var tris: Array = [[0, 1, 2]] if pts.size() == 3 else [[0, 1, 2], [0, 2, 3]]
	for t in tris:
		for i in t:
			st.set_normal(n)
			st.set_uv(uvs[i])
			st.set_uv2(Vector2(w, h))
			st.add_vertex(pts[i])

## [{shape: Shape3D, xform: Transform3D}] in the piece frame (boxes as BoxShape3D, wedge/gable as convex hulls).
static func shapes_for(def: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for part in def["parts"]:
		if String(part["kind"]) == "box":
			var b := BoxShape3D.new()
			b.size = _v3(part["size"])
			out.append({"shape": b, "xform": Transform3D(Basis.IDENTITY, _v3(part["center"]))})
		else:
			var cps := ConvexPolygonShape3D.new()
			cps.points = part_points(part)
			out.append({"shape": cps, "xform": Transform3D.IDENTITY})
	return out

# ------------------------------------------------------------------ nodes

## A placed (or ghost) piece. Structures: MeshInstance3D "Mesh" + StaticBody3D "Body" (layer 1 | BUILD_LAYER).
## Props: the kit .glb (or a primitive) with its own colliders; ghost = no collision, no lights.
func make_node(def: Dictionary, ghost := false) -> Node3D:
	var root := Node3D.new()
	if def["category"] == "structures":
		var mi := MeshInstance3D.new()
		mi.name = "Mesh"
		mi.mesh = mesh_for(def)
		root.add_child(mi)
		if not ghost:
			var body := StaticBody3D.new()
			body.name = "Body"
			body.collision_layer = 1 | BUILD_LAYER
			body.collision_mask = 0
			for s in shapes_for(def):
				var cs := CollisionShape3D.new()
				cs.shape = s["shape"]
				cs.transform = s["xform"]
				body.add_child(cs)
			root.add_child(body)
		return root
	var inst: Node3D = null
	if def.has("scene"):
		inst = (def["scene"] as PackedScene).instantiate() as Node3D
	else:
		inst = _primitive(def, ghost)
	inst.name = "Model"
	root.add_child(inst)
	if ghost:
		_strip(inst)
	else:
		for co in _all(inst, "CollisionObject3D"):
			(co as CollisionObject3D).collision_layer |= BUILD_LAYER
		if def.has("light_anchor") and def.has("scene"):
			root.add_child(_lamp_light(def))
	return root

static func _all(n: Node, cls: String) -> Array[Node]:
	var out: Array[Node] = []
	if n.is_class(cls):
		out.append(n)
	for c in n.get_children():
		out.append_array(_all(c, cls))
	return out

static func _strip(n: Node) -> void:
	for co in _all(n, "CollisionObject3D"):
		var o := co as CollisionObject3D
		o.collision_layer = 0
		o.collision_mask = 0
	for l in _all(n, "Light3D"):
		(l as Light3D).visible = false

## Kit convention (world_build export / WorldLighting): SpotLight3D at light_anchor, group wk_sodium_light.
static func _lamp_light(def: Dictionary) -> SpotLight3D:
	var sp := SpotLight3D.new()
	sp.name = "SodiumLight"
	sp.position = def["light_anchor"]
	sp.rotation_degrees = Vector3(-90, 0, 0)
	sp.light_color = def.get("light_color", Color("#FF9A3C"))
	sp.light_energy = 5.0
	sp.spot_range = 26.0
	sp.spot_angle = 60.0
	sp.spot_attenuation = 1.0
	sp.shadow_enabled = false
	sp.set_meta("base_energy", 5.0)
	sp.add_to_group("wk_sodium_light")
	return sp

func _primitive(def: Dictionary, ghost: bool) -> Node3D:
	var root := Node3D.new()
	var col: Color = def.get("color", Color("#8a8a8a"))
	var fp: Vector2 = def["footprint"]
	var h := float(def["height"])
	var parts: Array = []   # [mesh, position, color]
	match String(def.get("prim", "crate")):
		"fir":
			parts.append([_cyl(0.18, 0.24, h * 0.35), Vector3(0, h * 0.175, 0), Color("#5b4636")])
			for i in 3:
				var r := fp.x * (1.6 - i * 0.4)
				parts.append([_cyl(0.0, r, h * 0.38), Vector3(0, h * (0.32 + i * 0.2), 0), col.lightened(i * 0.06)])
		"alder":
			parts.append([_cyl(0.14, 0.2, h * 0.55), Vector3(0, h * 0.275, 0), Color("#8d8a80")])
			var sm := SphereMesh.new()
			sm.radius = fp.x * 1.5
			sm.height = h * 0.6
			parts.append([sm, Vector3(0, h * 0.7, 0), col])
		"lamp":
			parts.append([_cyl(0.07, 0.1, h), Vector3(0, h / 2.0, 0), col])
			parts.append([_box(Vector3(0.1, 0.1, 1.5)), Vector3(0, h - 0.1, 0.7), col])
			var head := _box(Vector3(0.36, 0.14, 0.6))
			parts.append([head, Vector3(0, h - 0.2, 1.4), Color("#FF9A3C")])
		"boulder":
			var sm := SphereMesh.new()
			sm.radius = 0.5
			sm.height = 1.0
			sm.radial_segments = 9
			sm.rings = 5
			parts.append([sm, Vector3(0, h * 0.42, 0), col, Vector3(fp.x, h * 1.1, fp.y)])
		"bench":
			parts.append([_box(Vector3(fp.x, 0.08, fp.y)), Vector3(0, 0.45, 0), col])
			parts.append([_box(Vector3(fp.x, 0.4, 0.06)), Vector3(0, 0.68, -fp.y / 2.0 + 0.03), col])
			for sx in [-1.0, 1.0]:
				parts.append([_box(Vector3(0.08, 0.45, fp.y * 0.9)), Vector3(sx * (fp.x / 2.0 - 0.1), 0.225, 0), Color("#3b3f44")])
		_:
			parts.append([_box(Vector3(fp.x, h, fp.y)), Vector3(0, h / 2.0, 0), col])
	for p in parts:
		var mi := MeshInstance3D.new()
		mi.mesh = p[0]
		mi.position = p[1]
		if p.size() > 3:
			mi.scale = p[3]
		var m := StandardMaterial3D.new()
		m.albedo_color = p[2]
		m.roughness = 0.85
		if p[2] == Color("#FF9A3C"):
			m.emission_enabled = true
			m.emission = Color("#FF9A3C")
			m.emission_energy_multiplier = 3.0
		mi.material_override = m
		root.add_child(mi)
	if bool(def.get("solid", true)):
		var body := StaticBody3D.new()
		body.collision_layer = 1
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(fp.x, h, fp.y)
		cs.shape = bs
		cs.position.y = h / 2.0
		body.add_child(cs)
		root.add_child(body)
	if def.has("light_anchor") and not ghost:
		root.add_child(_lamp_light(def))
	return root

static func _cyl(top: float, bottom: float, h: float) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = top
	c.bottom_radius = bottom
	c.height = h
	c.radial_segments = 10
	return c

static func _box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b
