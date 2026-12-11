## DistrictDressing: builds each district's identity layer from districts/district_map.json (Graphy 2 World Graphics Kit, ours):
## grey-box district buildings with real PBR surfaces (brick, sandstone, corrugated steel, concrete), the four district
## props (campus banner posts, industrial sheds, wetland boardwalk, ridge cairn) with their lamps, and procedural
## landmarks / thresholds (campus bell tower, industrial water tower, Main St marquee blade, heron blind, rail spur,
## road gantry). Lamps join group "wk_sodium_light" (WorldLighting turns them on at night) with meta "lamp_color".
## Codet: swap any of this for real buildings; landmark positions stay in the JSON.
extends Node3D

const KIT := "res://world_kit"
@export var build_buildings := true
@export var build_props := true
@export var build_landmarks := true

var heightmap: WKHeightmap
var map: WKDistrictMap
var catalog := {}
var _mats := {}
var _lens := {}
var lighting: Node

func _ready() -> void:
	if get_parent() and get_parent().get("use_districts") == false:   # root opted out: behave like the pre-district kit
		queue_free(); return
	var root := get_parent()
	heightmap = root.get("heightmap") if root and root.get("heightmap") else WKHeightmap.load_default()
	map = WKDistrictMap.load_default()
	lighting = root.get_node_or_null("WorldLighting") if root else null
	var cat = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/prop_catalog.json"))
	for p in cat.get("props", []): catalog[p.id] = p
	for d in map.districts:
		var dn := Node3D.new(); dn.name = "D%d_%s" % [d.index, d.id]; add_child(dn)
		if build_buildings: for b in d.get("buildings", []): _building(dn, d, b)
		if build_props: for p in d.get("props", []): _prop(dn, d, p)
		if build_landmarks:
			for lm in d.get("landmarks", []): _landmark(dn, d, lm)
			if d.has("rail_spur"): _rail_spur(dn, d.rail_spur)
			if d.has("gantry"): _gantry(dn, d.gantry)
	if lighting and lighting.has_method("register_lens"):
		for m in _lens.values(): lighting.register_lens(m)

func y_at(x: float, z: float) -> float: return heightmap.height_at(x, z)

## ---------- materials ----------
func _tex(n: String) -> Texture2D: return load(KIT + "/props/textures/%s.png" % n)
func _mat(kind: String) -> StandardMaterial3D:
	if _mats.has(kind): return _mats[kind]
	var m := StandardMaterial3D.new(); m.resource_name = "district_" + kind
	m.uv1_triplanar = true; m.uv1_world_triplanar = true
	match kind:
		"brick":
			m.albedo_texture = _tex("sandstone_ashlar"); m.albedo_color = Color(0.66, 0.44, 0.42)
			m.normal_enabled = true; m.normal_texture = _tex("sandstone_ashlar_nrm"); m.uv1_scale = Vector3.ONE / 1.4; m.roughness = 0.86
		"sandstone":
			m.albedo_texture = _tex("sandstone_ashlar"); m.normal_enabled = true; m.normal_texture = _tex("sandstone_ashlar_nrm")
			m.uv1_scale = Vector3.ONE / 2.2; m.roughness = 0.84
		"corrugated":
			m.albedo_texture = _tex("corrugated_paint"); m.normal_enabled = true; m.normal_texture = _tex("corrugated_paint_nrm")
			m.uv1_scale = Vector3.ONE / 4.0; m.roughness = 0.6; m.metallic = 0.35
		"concrete":
			m.uv1_triplanar = false; m.albedo_color = Color(0.5, 0.49, 0.46); m.roughness = 0.93
		"cedar":
			m.albedo_texture = _tex("weathered_cedar"); m.normal_enabled = true; m.normal_texture = _tex("weathered_cedar_nrm")
			m.uv1_scale = Vector3.ONE / 1.5; m.roughness = 0.85
		"copper_roof":
			m.uv1_triplanar = false; m.albedo_color = Color(0.30, 0.55, 0.47); m.roughness = 0.5; m.metallic = 0.6
		"slate_roof":
			m.uv1_triplanar = false; m.albedo_color = Color(0.17, 0.18, 0.2); m.roughness = 0.7
		"tank_paint":
			m.uv1_triplanar = false; m.albedo_color = Color(0.62, 0.68, 0.70); m.roughness = 0.5; m.metallic = 0.5
		"steel":
			m.uv1_triplanar = false; m.albedo_color = Color(0.36, 0.37, 0.37); m.roughness = 0.45; m.metallic = 0.85
		"rust_rail":
			m.uv1_triplanar = false; m.albedo_color = Color(0.32, 0.2, 0.13); m.roughness = 0.7; m.metallic = 0.6
		"ballast":
			m.albedo_texture = _tex("granite_lichen"); m.albedo_color = Color(0.62, 0.6, 0.58); m.uv1_scale = Vector3.ONE / 0.8; m.roughness = 0.95
		"sign_green":
			m.uv1_triplanar = false; m.albedo_color = Color(0.03, 0.26, 0.15); m.roughness = 0.4
		"blade_red":
			m.uv1_triplanar = false; m.albedo_color = Color(0.32, 0.05, 0.05); m.roughness = 0.45
		"window_warm":
			m.uv1_triplanar = false; m.albedo_color = Color(0.08, 0.08, 0.08); m.emission_enabled = true
			m.emission = Color(1.0, 0.8, 0.56); m.emission_energy_multiplier = 1.4; m.roughness = 0.15
		"window_cool":
			m.uv1_triplanar = false; m.albedo_color = Color(0.08, 0.09, 0.09); m.emission_enabled = true
			m.emission = Color("#D9F2E6"); m.emission_energy_multiplier = 1.4; m.roughness = 0.2
		"clock_face":
			m.uv1_triplanar = false; m.albedo_color = Color(0.95, 0.9, 0.78); m.emission_enabled = true
			m.emission = Color(1.0, 0.86, 0.62); m.emission_energy_multiplier = 1.6; m.roughness = 0.3
		"beacon_red":
			m.uv1_triplanar = false; m.albedo_color = Color(0.6, 0.02, 0.02); m.emission_enabled = true
			m.emission = Color(1.0, 0.1, 0.06); m.emission_energy_multiplier = 4.0
	_mats[kind] = m
	return m

func _box(parent: Node3D, pos: Vector3, size: Vector3, kind: String, rot_y := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = size; mi.mesh = bm
	mi.material_override = _mat(kind); mi.position = pos; mi.rotation.y = rot_y; parent.add_child(mi); return mi
func _cyl(parent: Node3D, pos: Vector3, r_top: float, r_bot: float, h: float, kind: String, seg := 12) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = r_top; cm.bottom_radius = r_bot; cm.height = h
	cm.radial_segments = seg; cm.rings = 1; mi.mesh = cm; mi.material_override = _mat(kind); mi.position = pos; parent.add_child(mi); return mi
func _ground_min(c: Vector2, half: Vector2) -> float:
	var y := y_at(c.x, c.y)
	for s in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: y = minf(y, y_at(c.x + s.x * half.x, c.y + s.y * half.y))
	return y

## ---------- buildings ----------
func _building(parent: Node3D, d: Dictionary, b: Dictionary) -> void:
	var c := Vector2(b.xz[0], b.xz[1]); var sz := Vector3(b.size[0], b.size[1], b.size[2])
	var y0 := _ground_min(c, Vector2(sz.x, sz.z) * 0.5) - 0.3
	var mi := _box(parent, Vector3(c.x, y0 + sz.y * 0.5, c.y), Vector3(sz.x, sz.y + 0.3, sz.z), b.mat)
	mi.name = "Building_%s" % b.mat
	var campus: bool = d.id == "campus_hill"
	if campus:   # slate roof cap + two rows of tall warm windows on the long sides
		_box(parent, Vector3(c.x, y0 + sz.y + 0.5, c.y), Vector3(sz.x + 0.8, 1.0, sz.z + 0.8), "slate_roof")
		for row in 2:
			var wb := _box(parent, Vector3(c.x, y0 + 3.0 + row * 4.2, c.y), Vector3(sz.x * 0.86, 1.8, sz.z + 0.12), "window_warm")
			wb.add_to_group("wk_window")
	else:        # industrial: clerestory band of cool light + a darker loading-door strip
		var wb2 := _box(parent, Vector3(c.x, y0 + sz.y - 1.4, c.y), Vector3(sz.x + 0.12, 0.9, sz.z * 0.9), "window_cool")
		wb2.add_to_group("wk_window")

## ---------- props ----------
func _lens_for(prop_id: String, color: Color, energy: float) -> StandardMaterial3D:
	if _lens.has(prop_id): return _lens[prop_id]
	var m := StandardMaterial3D.new(); m.resource_name = "lens_" + prop_id
	m.albedo_color = color; m.emission_enabled = true; m.emission = color; m.emission_energy_multiplier = energy; m.roughness = 0.25
	m.set_meta("lamp_color", color); m.set_meta("lens_energy", energy)
	_lens[prop_id] = m; return m

func _prop(parent: Node3D, d: Dictionary, p: Dictionary) -> void:
	var ps: PackedScene = load(KIT + "/props/%s.glb" % p.prop)
	if ps == null: return
	var n: Node3D = ps.instantiate(); parent.add_child(n)
	var x: float = p.xz[0]; var z: float = p.xz[1]; var ry := deg_to_rad(float(p.get("rot_y", 0.0)))
	var y := y_at(x, z)
	if p.get("snap", "") == "max_ground":   # boardwalk: deck stays level above the highest point under it
		var ax := Vector2(sin(ry), cos(ry)) * 2.0
		y = maxf(y, maxf(y_at(x + ax.x, z + ax.y), y_at(x - ax.x, z - ax.y)))
	n.position = Vector3(x, y, z); n.rotation.y = ry
	n.scale = Vector3.ONE * float(p.get("scale", 1.0))
	var cat: Dictionary = catalog.get(p.prop, {})
	var lamps = d.get("lamps")
	if cat.has("light_anchor") and lamps is Dictionary:
		var col := Color(lamps.color)
		var lens := _lens_for(p.prop, col, 5.0)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			for si in m.mesh.get_surface_count():
				var sm := m.mesh.surface_get_material(si)
				if sm and sm.resource_name.begins_with("lens_"): m.set_surface_override_material(si, lens)
		var a: Array = cat.light_anchor
		var L: Light3D
		if p.prop == "industrial_utility_shed":
			var sp := SpotLight3D.new(); sp.spot_angle = 62.0; sp.spot_range = float(lamps.get("range_m", 20)); sp.spot_attenuation = 0.9
			sp.rotation_degrees = Vector3(-62, 0, 0)   # tilted down and out over the yard (+Z = front)
			L = sp
		else:
			var om := OmniLight3D.new(); om.omni_range = float(lamps.get("range_m", 14)); om.omni_attenuation = 1.2
			L = om
		L.name = "DistrictLamp"; L.position = Vector3(a[0], a[1], a[2] + (0.12 if p.prop == "industrial_utility_shed" else 0.0))
		L.light_color = col; L.light_energy = float(lamps.get("energy", 3.0)); L.shadow_enabled = false
		L.set_meta("base_energy", L.light_energy); L.set_meta("lamp_color", col); L.set_meta("lamp_color_fixed", true)
		L.add_to_group("wk_sodium_light")
		n.add_child(L)

## ---------- landmarks / thresholds ----------
func _landmark(parent: Node3D, _d: Dictionary, lm: Dictionary) -> void:
	var c := Vector2(lm.xz[0], lm.xz[1])
	var g := Node3D.new(); g.name = "Landmark_" + lm.id; parent.add_child(g)
	match lm.kind:
		"bell_tower":
			var y0 := _ground_min(c, Vector2(4.5, 4.5)) - 0.3
			g.position = Vector3(c.x, y0, c.y)
			_box(g, Vector3(0, 12.0, 0), Vector3(8, 24.3, 8), "brick")
			_box(g, Vector3(0, 0.8, 0), Vector3(9.2, 1.6, 9.2), "sandstone")             # plinth
			_box(g, Vector3(0, 24.6, 0), Vector3(9.0, 1.0, 9.0), "sandstone")            # string course
			for k in 4:                                                                  # belfry piers, open arches between
				var s := Vector2(1 if k % 2 == 0 else -1, 1 if k < 2 else -1)
				_box(g, Vector3(s.x * 3.6, 28.0, s.y * 3.6), Vector3(1.6, 6.0, 1.6), "sandstone")
			_box(g, Vector3(0, 31.4, 0), Vector3(9.2, 0.9, 9.2), "sandstone")
			var roof := _cyl(g, Vector3(0, 31.85 + 4.0, 0), 0.0, 6.4, 8.0, "copper_roof", 4); roof.rotation.y = PI * 0.25
			for k in 4:                                                                  # warm clock faces on all sides
				var cf := _cyl(g, Vector3(sin(k * PI * 0.5) * 4.05, 20.0, cos(k * PI * 0.5) * 4.05), 1.5, 1.5, 0.12, "clock_face", 20)
				cf.rotation = Vector3(PI * 0.5, k * PI * 0.5, 0)
			var bell := OmniLight3D.new(); bell.position = Vector3(0, 27.5, 0); bell.omni_range = 9.0; bell.light_energy = 2.0
			bell.light_color = Color("#FFD9A8"); bell.set_meta("base_energy", 2.0); bell.set_meta("lamp_color", Color("#FFD9A8"))
			bell.set_meta("lamp_color_fixed", true); bell.add_to_group("wk_sodium_light"); g.add_child(bell)
		"water_tower":
			var y1 := _ground_min(c, Vector2(5, 5)) - 0.2
			g.position = Vector3(c.x, y1, c.y)
			for k in 4:
				var s2 := Vector2(1 if k % 2 == 0 else -1, 1 if k < 2 else -1) * 4.6
				_cyl(g, Vector3(s2.x, 11.0, s2.y), 0.28, 0.34, 22.0, "steel", 8)
			for hh in [7.0, 14.5]:                                                       # cross bracing rings
				for k in 4:
					var r := _box(g, Vector3(0, hh, 4.6 if k == 0 else -4.6), Vector3(9.2, 0.18, 0.18), "steel")
					if k >= 2: r.position = Vector3(4.6 if k == 2 else -4.6, hh, 0); r.rotation.y = PI * 0.5
			_cyl(g, Vector3(0, 22.0 + 4.0, 0), 6.0, 6.0, 8.0, "tank_paint", 24)
			_cyl(g, Vector3(0, 30.0 + 1.6, 0), 0.6, 6.3, 3.2, "tank_paint", 24)
			_cyl(g, Vector3(0, 22.2, 0), 6.9, 6.9, 0.2, "steel", 24)                      # catwalk
			_box(g, Vector3(4.6, 11.0, 4.9), Vector3(0.5, 22.0, 0.08), "rust_rail")      # ladder (coral glints mark it)
			_cyl(g, Vector3(0, 33.5, 0), 0.35, 0.35, 0.6, "beacon_red", 10)
			var bl := OmniLight3D.new(); bl.position = Vector3(0, 33.6, 0); bl.omni_range = 6.0; bl.light_energy = 1.5
			bl.light_color = Color(1, 0.12, 0.08); bl.set_meta("base_energy", 1.5); bl.set_meta("lamp_color", Color(1, 0.12, 0.08))
			bl.set_meta("lamp_color_fixed", true); bl.add_to_group("wk_sodium_light"); g.add_child(bl)
		"marquee_blade":   # kitsch vertical sign on the tallest town block's west face
			var yb := y_at(c.x, c.y)
			g.position = Vector3(c.x, yb, c.y)
			_box(g, Vector3(-1.0, 4.0, 0), Vector3(0.35, 8.0, 0.35), "steel")              # pylon post
			_box(g, Vector3(-1.0, 14.0, 0), Vector3(0.6, 12.0, 2.6), "blade_red")
			var lbl := Label3D.new(); lbl.text = "H\nA\nR\nB\nO\nR\n \nE\nN\nD"; lbl.font_size = 96; lbl.pixel_size = 0.012
			lbl.line_spacing = -18.0; lbl.modulate = Color(1.0, 0.78, 0.36); lbl.outline_size = 0; lbl.shaded = false
			lbl.position = Vector3(-1.32, 14.0, 0); lbl.rotation.y = -PI * 0.5; lbl.double_sided = false
			g.add_child(lbl)
		"heron_blind":
			var yh := maxf(y_at(c.x, c.y), -17.2)
			g.position = Vector3(c.x, yh, c.y)
			for k in 4:
				var s3 := Vector2(1 if k % 2 == 0 else -1, 1 if k < 2 else -1) * 1.6
				_box(g, Vector3(s3.x, 1.0, s3.y), Vector3(0.25, 3.2, 0.25), "cedar")
			_box(g, Vector3(0, 2.6, 0), Vector3(3.8, 0.2, 3.8), "cedar")
			_box(g, Vector3(0, 3.9, 0.3), Vector3(3.2, 2.4, 2.8), "cedar")
			_box(g, Vector3(0, 5.25, 0.3), Vector3(3.8, 0.25, 3.4), "slate_roof")
			_box(g, Vector3(0, 4.3, -1.12), Vector3(2.4, 0.5, 0.1), "slate_roof")        # viewing slot (dark)
			_box(g, Vector3(0, 1.3, 1.95), Vector3(0.6, 2.6, 0.08), "cedar")             # ladder
		_:
			pass   # "prop:..." landmarks are placed through props[]

func _rail_spur(parent: Node3D, r: Dictionary) -> void:
	var g := Node3D.new(); g.name = "RailSpur"; parent.add_child(g)
	var x: float = r.x; var z: float = r.z0; var step := 20.0
	while z < float(r.z1) - 0.1:
		var zm := z + step * 0.5; var y := (y_at(x, z) + y_at(x, z + step)) * 0.5
		_box(g, Vector3(x, y + 0.12, zm), Vector3(3.2, 0.4, step + 0.05), "ballast")
		for s in [-0.72, 0.72]: _box(g, Vector3(x + s, y + 0.42, zm), Vector3(0.09, 0.16, step + 0.05), "rust_rail")
		for k in 8: _box(g, Vector3(x, y + 0.32, z + (k + 0.5) * step / 8.0), Vector3(2.4, 0.12, 0.24), "cedar")
		z += step

func _gantry(parent: Node3D, gt: Dictionary) -> void:
	var g := Node3D.new(); g.name = "RoadGantry"; parent.add_child(g)
	var z: float = gt.xz[1]; var H: float = gt.height_m
	for x in gt.span_x:
		var y := y_at(x, z)
		_box(g, Vector3(x, y + H * 0.5, z), Vector3(0.45, H, 0.45), "steel")
	var xm := (float(gt.span_x[0]) + float(gt.span_x[1])) * 0.5; var ym := y_at(xm, z)
	var span := absf(float(gt.span_x[1]) - float(gt.span_x[0]))
	_box(g, Vector3(xm, ym + H, z), Vector3(span + 0.6, 0.7, 0.7), "steel")
	_box(g, Vector3(xm, ym + H - 1.6, z + 0.45), Vector3(9.0, 2.4, 0.12), "sign_green")
	var lbl := Label3D.new(); lbl.text = gt.get("text", ""); lbl.font_size = 72; lbl.pixel_size = 0.01
	lbl.modulate = Color(0.95, 0.95, 0.92); lbl.shaded = false; lbl.double_sided = false
	lbl.position = Vector3(xm, ym + H - 1.6, z + 0.52); g.add_child(lbl)
