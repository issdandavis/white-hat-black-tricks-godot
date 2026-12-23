class_name PropPass
extends RefCounted
## v7 step 1: Graphy 2's cafe props on Mara's counter, and the painted mountain
## backdrop (art-work/props/README.md, art-work/backdrops). The dorm props are in
## unpacking.gd. Everything is gated by PropKit.allowed(): low quality and the web
## build keep the old plain scene (and the old prism mountains).

const COUNTER_Y := 1.10          # top of Mara's counter (world_builder _cafe)
const COUNTER_Z := -10.0

# id, x, z, yaw (deg), fallback size, fallback colour
const CAFE := [
	["cafe_bar_towel", 12.45, COUNTER_Z, 8.0, Vector3(0.31, 0.017, 0.22), Color(0.75, 0.35, 0.25)],
	["cafe_wipe_cloths", 12.9, COUNTER_Z + 0.02, -12.0, Vector3(0.29, 0.011, 0.29), Color(0.5, 0.65, 0.8)],
	["cafe_milk_pitcher", 14.15, COUNTER_Z, 40.0, Vector3(0.115, 0.098, 0.109), Color(0.8, 0.82, 0.86)],
	["cafe_serving_tray", 14.72, COUNTER_Z, 0.0, Vector3(0.45, 0.024, 0.34), Color(0.6, 0.42, 0.28)],
	["cafe_napkin_holder", 15.45, COUNTER_Z, 10.0, Vector3(0.13, 0.138, 0.112), Color(0.75, 0.78, 0.82)],
	["cafe_sugar_jar", 15.78, COUNTER_Z + 0.02, 0.0, Vector3(0.096, 0.12, 0.096), Color(0.85, 0.9, 0.95)],
	["cafe_stir_sticks", 16.0, COUNTER_Z + 0.1, 0.0, Vector3(0.07, 0.145, 0.07), Color(0.75, 0.6, 0.4)],
	["cafe_tip_jar", 17.3, COUNTER_Z, 0.0, Vector3(0.122, 0.182, 0.122), Color(0.8, 0.9, 0.95)],
]
# on the tray
const TRAY := [["cafe_cup_saucer", -0.12, 0.0, 20.0, Vector3(0.146, 0.068, 0.146), Color(0.95, 0.95, 0.92)],
	["cafe_togo_cup", 0.12, 0.0, 0.0, Vector3(0.096, 0.122, 0.096), Color(0.85, 0.75, 0.6)]]

static func apply(world: WorldBuilder, daynight: DayNight = null) -> Dictionary:
	var out := {"cafe": 0, "real": PropKit.allowed()}
	var root := Node3D.new()
	root.name = "CafeProps"
	world.root.add_child(root)
	var tray_pos := Vector3.ZERO
	for c in CAFE:
		var n := PropKit.make(c[0], c[4], c[5], 30.0)
		root.add_child(n)
		n.position = Vector3(c[1], COUNTER_Y, c[2])
		n.rotation_degrees.y = c[3]
		out["cafe"] += 1
		if c[0] == "cafe_serving_tray":
			tray_pos = n.position
			for t in TRAY:
				var tn := PropKit.make(t[0], t[4], t[5], 30.0)
				root.add_child(tn)
				tn.position = tray_pos + Vector3(t[1], 0.024, t[2])
				tn.rotation_degrees.y = t[3]
				out["cafe"] += 1
	# the menu card stands on the window table (12.3, -6.4), top at 0.78
	var mc := PropKit.make("cafe_menu_card", Vector3(0.107, 0.162, 0.04), Color(0.9, 0.85, 0.7), 30.0)
	root.add_child(mc)
	mc.position = Vector3(12.3, 0.78, -6.4)
	mc.rotation_degrees.y = 160.0
	out["cafe"] += 1
	return out

# ---------- mountains ----------
const LAYERS := [
	# file stem, radius, height, base y, rim file stem
	["mountains_far_4096x512", 1500.0, 330.0, -10.0, "mountains_far_rim_4096x512"],
	["mountains_mid_4096x512", 1380.0, 300.0, -10.0, "mountains_mid_rim_4096x512"],
	["mountains_near_4096x512", 1260.0, 270.0, -10.0, "mountains_near_rim_4096x512"],
]
static var _bd_mats: Array = []     # [mat, kind] for the day tint
static var _bd_root: Node3D

static func backdrop_allowed() -> bool:
	return PropKit.allowed() and ResourceLoader.exists("res://assets/backdrops/mountains_far_4096x512.png")

## A 220 degree strip of the 8:1 painted panorama, north of the town, UV 1:1 in world metres.
static func _strip(radius: float, height: float, tex: Texture2D, additive: bool) -> MeshInstance3D:
	var arc := deg_to_rad(230.0)
	var a0 := -PI / 2.0 - arc / 2.0       # centred on -Z (north of the block)
	var segs := 96
	var width_m := height * 8.0           # texture 4096x512 keeps its shape
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	var idx := PackedInt32Array()
	for i in segs + 1:
		var t := float(i) / segs
		var a := a0 + arc * t
		var x := -90.0 + cos(a) * radius
		var z := -110.0 + sin(a) * radius
		verts.append(Vector3(x, 0, z))
		verts.append(Vector3(x, height, z))
		var u := arc * radius * t / width_m
		uvs.append(Vector2(u, 1))
		uvs.append(Vector2(u, 0))
	for i in segs:
		var k := i * 2
		idx.append_array([k, k + 1, k + 2, k + 1, k + 3, k + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_TEX_UV] = uvs
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = tex
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.texture_repeat = true
	m.no_depth_test = false
	m.disable_fog = true
	if additive:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 4000.0
	return mi

static func backdrop(parent: Node3D) -> bool:
	if not backdrop_allowed():
		return false
	_bd_mats.clear()
	_bd_root = Node3D.new()
	_bd_root.name = "MountainBackdrop"
	parent.add_child(_bd_root)
	for L in LAYERS:
		var tex := load("res://assets/backdrops/%s.png" % L[0]) as Texture2D
		var rim := load("res://assets/backdrops/%s.png" % L[4]) as Texture2D
		var s := _strip(L[1], L[2], tex, false)
		s.position.y = L[3]
		_bd_root.add_child(s)
		_bd_mats.append([s.material_override, "body", L[0]])
		var r := _strip(L[1] - 4.0, L[2], rim, true)
		r.position.y = L[3]
		_bd_root.add_child(r)
		_bd_mats.append([r.material_override, "rim", L[0]])
	for old in parent.get_tree().get_nodes_in_group("old_mountains") if parent.is_inside_tree() else []:
		(old as Node3D).visible = false
	return true

## Noon colours are the files as painted. Tint for the other moods (README §4).
static func tint(minute: float, heavy := 0.0) -> void:
	InteriorCards.set_time(minute)
	if _bd_root == null:
		return
	var h := minute / 60.0
	var body_far := Color.WHITE
	var body_near := Color.WHITE
	var rim_k := 0.0
	var rim_col := Color(1.0, 0.8, 0.45)
	if h < 5.0 or h >= 21.0:                      # night
		body_far = Color(0.22, 0.26, 0.45); body_near = Color(0.16, 0.2, 0.36)
	elif h < 7.5:                                  # dawn
		var t := (h - 5.0) / 2.5
		body_far = Color(0.22, 0.26, 0.45).lerp(Color(1.0, 0.82, 0.85), t); body_near = Color(0.16, 0.2, 0.36).lerp(Color(0.88, 0.8, 0.85), t)
		rim_k = t * 0.3
	elif h < 16.5:
		pass
	elif h < 19.5:                                 # golden hour
		var t := clampf((h - 16.5) / 1.5, 0.0, 1.0)
		body_far = Color.WHITE.lerp(Color(1.0, 0.78, 0.8), t); body_near = Color.WHITE.lerp(Color(0.85, 0.78, 0.82), t)
		rim_k = t * 0.9
		if h > 18.5:
			var u := (h - 18.5)
			body_far = body_far.lerp(Color(0.55, 0.5, 0.75), u); body_near = body_near.lerp(Color(0.3, 0.3, 0.5), u)
			rim_k *= (1.0 - u)
	else:                                          # blue hour to night
		var t := (h - 19.5) / 1.5
		body_far = Color(0.55, 0.5, 0.75).lerp(Color(0.22, 0.26, 0.45), t); body_near = Color(0.3, 0.3, 0.5).lerp(Color(0.16, 0.2, 0.36), t)
	if heavy > 0.0:
		body_far = body_far.lerp(Color(0.5, 0.52, 0.6), heavy * 0.5)
		body_near = body_near.lerp(Color(0.4, 0.42, 0.5), heavy * 0.5)
		rim_k *= 1.0 - heavy
	for e in _bd_mats:
		var m: StandardMaterial3D = e[0]
		if e[1] == "body":
			m.albedo_color = body_far if String(e[2]).contains("far") or String(e[2]).contains("mid") else body_near
		else:
			m.albedo_color = Color(rim_col.r * rim_k, rim_col.g * rim_k, rim_col.b * rim_k, 1.0)
