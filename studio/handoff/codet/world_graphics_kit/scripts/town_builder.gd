## TownBuilder: Harbor End Main St + the five PNW micro-paths (Graphy 2 World Graphics Kit, ours; Dec 10).
## Reads districts/town_layout.json (tools/town_layout_build.py). Builds:
##   - Main St: asphalt street, curbed sidewalks both sides, four sodium lamps; storefront rows of the four town shells
##     (town_storefront_brick, town_corner_shop_clapboard, town_walkup_apartments, town_utility_shopfront) when the
##     root's placeholder_town is on (they replace the old grey blocks);
##   - micro-paths (always, while use_town_kit is on): Marquee Alley, Bench Street Stairs, Ravine Street dead end,
##     Flats Road sidewalk end, Creek Cut-Through. Dirt desire paths are Decals (textures/town_decals).
## Windows: every surface whose material is named win_* glows from its own texture; the glow follows WorldLighting's
## mood (mood_applied signal): strong at sodium night, faint at golden hour, nearly off under overcast.
## Lamps/shop lights join group "wk_sodium_light" (meta lamp_color, base_energy) so WorldLighting switches them.
## Codet: buildings are plain props (bottom-centre origin, front +Z, scale 1.0) - swap or move them in the JSON.
extends Node3D

const KIT := "res://world_kit"
const WINDOW_GLOW := [0.08, 0.25, 1.1]   # emission energy per mood: overcast, golden, sodium night
@export var build_buildings := true
@export var build_micropaths := true
@export var shop_lights := true

var heightmap: WKHeightmap
var layout := {}
var catalog := {}
var lighting: Node
var features := {}
var _win := {}       # material name -> shared glowing window material
var _swap := {}      # cache of per-instance material variants (sign row / awning cloth)
var _lens := {}
var _mats := {}
var stats := {"buildings": 0, "micropath_props": 0, "decals": 0, "lights": 0}

func _ready() -> void:
	var root := get_parent()
	if root and root.get("use_town_kit") == false:
		queue_free(); return
	heightmap = root.get("heightmap") if root and root.get("heightmap") else WKHeightmap.load_default()
	features = root.get("features") if root and root.get("features") else {}
	lighting = root.get_node_or_null("WorldLighting") if root else null
	layout = load_layout()
	var cat = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/prop_catalog.json"))
	for p in cat.get("props", []): catalog[p.id] = p
	var want_buildings: bool = build_buildings and (root == null or root.get("placeholder_town") != false)
	if want_buildings:
		_main_st()
		var bn := Node3D.new(); bn.name = "Buildings"; add_child(bn)
		for b in layout.get("buildings", []): _building(bn, b)
	if build_micropaths:
		for mp in layout.get("micropaths", []): _micropath(mp)
	if lighting:
		if lighting.has_method("register_lens"):
			for m in _lens.values(): lighting.register_lens(m)
		if lighting.has_signal("mood_applied"): lighting.mood_applied.connect(_on_mood)
		_on_mood(int(lighting.get("mood")))

static func load_layout() -> Dictionary:
	var p := KIT + "/districts/town_layout.json"
	if not FileAccess.file_exists(p): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if d is Dictionary else {}

## foliage keep-out circles for the micro-paths + building footprints: [[Vector2, r], ...] (root passes these to Foliage)
static func clearings_from(l: Dictionary, with_buildings: bool) -> Array:
	var out := []
	for mp in l.get("micropaths", []):
		for c in mp.get("clearings", []): out.append([Vector2(c[0], c[1]), float(c[2])])
	if with_buildings:
		for b in l.get("buildings", []):
			if String(b.prop).ends_with("_shopfront") or b.xz[0] < -60.0: out.append([Vector2(b.xz[0], b.xz[1]), 10.0])
	return out

func y_at(x: float, z: float) -> float: return heightmap.height_at(x, z)

func _on_mood(mood: int) -> void:
	var e: float = WINDOW_GLOW[clampi(mood, 0, 2)]
	for m in _win.values(): (m as StandardMaterial3D).emission_energy_multiplier = e

## ---------- materials ----------
func _tex(n: String) -> Texture2D: return load(KIT + "/props/textures/%s.png" % n)
func _mat(kind: String) -> StandardMaterial3D:
	if _mats.has(kind): return _mats[kind]
	var m := StandardMaterial3D.new(); m.resource_name = "town_" + kind
	m.uv1_triplanar = true; m.uv1_world_triplanar = true
	match kind:
		"asphalt":
			m.albedo_texture = _tex("asphalt_patched"); m.normal_enabled = true; m.normal_texture = _tex("asphalt_patched_nrm")
			m.uv1_scale = Vector3.ONE / 6.0; m.roughness = 0.88
		"sidewalk":
			m.albedo_texture = _tex("sidewalk_concrete"); m.normal_enabled = true; m.normal_texture = _tex("sidewalk_concrete_nrm")
			m.uv1_scale = Vector3.ONE / 1.5; m.roughness = 0.85
		"curb":
			m.uv1_triplanar = false; m.albedo_color = Color(0.55, 0.54, 0.51); m.roughness = 0.8
		"paint":
			m.uv1_triplanar = false; m.albedo_color = Color(0.86, 0.84, 0.78); m.roughness = 0.6
	_mats[kind] = m
	return m

func _window_mat(src: StandardMaterial3D) -> StandardMaterial3D:
	var key := String(src.resource_name)
	if _win.has(key): return _win[key]
	var m := src.duplicate() as StandardMaterial3D
	m.emission_enabled = true; m.emission_texture = src.albedo_texture; m.emission = Color(1.0, 0.93, 0.82)
	m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY   # glow = texture x tint (ADD would light every pane)
	m.albedo_color = Color(0.32, 0.33, 0.36)   # glass reads darker by day; the interior shows through the emission
	m.emission_energy_multiplier = WINDOW_GLOW[1]; m.roughness = 0.08; m.metallic_specular = 0.6
	_win[key] = m; return m

func _variant(src: StandardMaterial3D, b: Dictionary) -> Material:
	var n := String(src.resource_name)
	if n.begins_with("win_"): return _window_mat(src)
	if n == "sign_boards" and b.has("sign_row"):
		var base_row := int(catalog.get(b.prop, {}).get("sign_row", 0))
		var dv := (int(b.sign_row) - base_row) * 0.25
		if is_zero_approx(dv): return null
		var k := "sign_%.2f" % dv
		if not _swap.has(k):
			var m := src.duplicate() as StandardMaterial3D; m.uv1_offset = Vector3(0, dv, 0); _swap[k] = m
		return _swap[k]
	if n.begins_with("awning_canvas") and b.has("awning"):
		var want := "awning_canvas_red" if b.awning == "red" else "awning_canvas"
		if n == want: return null
		if not _swap.has(want):
			var m2 := src.duplicate() as StandardMaterial3D; m2.albedo_texture = _tex(want); _swap[want] = m2
		return _swap[want]
	if n.begins_with("lens_"):
		var cat: Dictionary = catalog.get(b.prop, {})
		var col := Color(cat.get("light_color", "#FFB46B"))
		if not _lens.has(b.prop):
			var lm := StandardMaterial3D.new(); lm.resource_name = "lens_" + String(b.prop)
			lm.albedo_color = col; lm.emission_enabled = true; lm.emission = col; lm.emission_energy_multiplier = 5.0; lm.roughness = 0.25
			lm.set_meta("lamp_color", col); lm.set_meta("lens_energy", 5.0); _lens[b.prop] = lm
		return _lens[b.prop]
	return null

func _dress(n: Node3D, b: Dictionary) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for si in m.mesh.get_surface_count():
			var sm := m.mesh.surface_get_material(si) as StandardMaterial3D
			if sm == null: continue
			var v := _variant(sm, b)
			if v: m.set_surface_override_material(si, v)

## ---------- placement ----------
func _spawn(parent: Node3D, b: Dictionary, y := NAN) -> Node3D:
	var ps: PackedScene = load(KIT + "/props/%s.glb" % b.prop)
	if ps == null:
		push_error("TownBuilder: missing prop %s" % b.prop); return null
	var n: Node3D = ps.instantiate(); parent.add_child(n)
	var x: float = b.xz[0]; var z: float = b.xz[1]; var ry := deg_to_rad(float(b.get("rot_y", 0.0)))
	if is_nan(y):
		y = y_at(x, z)
		if b.get("snap", "") == "max_ground":   # slabs: sit on the highest ground under the footprint
			var h: Array = b.get("half", [1.0, 1.0])
			for s in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2.ZERO]:
				var o := Vector2(s.x * h[0], s.y * h[1]).rotated(-ry)
				y = maxf(y, y_at(x + o.x, z + o.y))
	n.position = Vector3(x, y, z); n.rotation.y = ry
	if is_nan(float(b.get("y", NAN))) and b.get("snap", "") == "tilt":   # slabs on a gentle slope: follow it along local Z
		var hz: float = b.get("half", [1.0, 1.0])[1]
		var f := Vector2(sin(ry), cos(ry)) * hz
		var y_f := y_at(x + f.x, z + f.y); var y_b := y_at(x - f.x, z - f.y)
		var y_c := maxf((y_f + y_b) * 0.5, y_at(x, z))
		n.position.y = y_c
		n.rotation.x = -atan2(y_f - y_b, hz * 2.0)
	_dress(n, b)
	return n

func _ground_min(c: Vector2, half: Vector2) -> float:
	var y := y_at(c.x, c.y)
	for s in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: y = minf(y, y_at(c.x + s.x * half.x, c.y + s.y * half.y))
	return y

func _light(b: Dictionary, n: Node3D) -> void:
	var cat: Dictionary = catalog.get(b.prop, {})
	if not cat.has("light_anchor"): return
	var a: Array = cat.light_anchor
	var col := Color(cat.get("light_color", "#FFC98A"))
	var L: Light3D
	if b.prop == "alley_lamp":
		var sp := SpotLight3D.new(); sp.spot_angle = 75.0; sp.spot_range = 18.0; sp.spot_attenuation = 0.85
		sp.rotation_degrees = Vector3(-90, 0, 0); L = sp; L.set_meta("base_energy", 7.0)
	else:
		var om := OmniLight3D.new(); om.omni_range = 7.5; om.omni_attenuation = 1.2; L = om; L.set_meta("base_energy", 1.1)
	L.name = "ShopLight"; L.position = Vector3(a[0], a[1], a[2]); L.light_color = col; L.shadow_enabled = false
	L.light_energy = L.get_meta("base_energy"); L.set_meta("lamp_color", col); L.light_volumetric_fog_energy = 0.6
	L.add_to_group("wk_sodium_light"); L.visible = false
	n.add_child(L); stats.lights += 1

func _building(parent: Node3D, b: Dictionary) -> void:
	var fp: Array = catalog.get(b.prop, {}).get("footprint_m", [10, 10])
	var half := Vector2(fp[0], fp[1]) * 0.5
	if absf(float(b.get("rot_y", 0.0))) == 90.0: half = Vector2(half.y, half.x)
	var n := _spawn(parent, b, _ground_min(Vector2(b.xz[0], b.xz[1]), half))
	if n == null: return
	n.name = "%s_%d" % [String(b.prop).trim_prefix("town_"), stats.buildings]
	stats.buildings += 1
	if shop_lights and b.get("light", false): _light(b, n)

func _main_st() -> void:
	var ms: Dictionary = layout.get("main_st", {})
	if ms.is_empty(): return
	var g := Node3D.new(); g.name = "MainSt"; add_child(g)
	var body := StaticBody3D.new(); body.name = "MainStBody"; g.add_child(body)
	var st: Dictionary = ms.street
	_slab(g, body, Rect2(st.x0, st.z0, st.x1 - st.x0, st.z1 - st.z0), 0.03, 0.3, "asphalt")
	for sw in ms.get("sidewalks", []):
		_slab(g, body, Rect2(sw.x0, sw.z0, sw.x1 - sw.x0, sw.z1 - sw.z0), 0.15, 0.5, "sidewalk")
	var lens := StandardMaterial3D.new(); lens.resource_name = "lens_main_st"; lens.albedo_color = Color(1.0, 0.6, 0.24)
	lens.emission_enabled = true; lens.emission = Color("#FF9A3C"); lens.emission_energy_multiplier = 6.0
	lens.set_meta("lamp_color", Color("#FF9A3C")); lens.set_meta("lens_energy", 6.0); _lens["main_st"] = lens
	var i := 0
	for L in ms.get("streetlamps", []):
		var lamp: Node3D = (load(KIT + "/props/sodium_streetlamp.glb") as PackedScene).instantiate()
		lamp.name = "MainStLamp_%d" % i; i += 1; g.add_child(lamp)
		lamp.position = Vector3(L[0], 0.15 + y_at(L[0], L[1]), L[1]); lamp.rotation.y = deg_to_rad(L[2])
		for mi in lamp.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			for si in m.mesh.get_surface_count():
				var sm := m.mesh.surface_get_material(si)
				if sm and sm.resource_name.begins_with("sodium_lens"): m.set_surface_override_material(si, lens)
		var spot := SpotLight3D.new(); spot.name = "SodiumLight"; spot.position = Vector3(0, 8.1, 2.75)
		spot.rotation_degrees = Vector3(-90, 0, 0); spot.spot_angle = 68.0; spot.spot_attenuation = 0.9; spot.spot_range = 24.0
		spot.light_energy = 6.0; spot.light_color = Color("#FF9A3C"); spot.light_volumetric_fog_energy = 1.2
		spot.set_meta("base_energy", 6.0); spot.add_to_group("wk_sodium_light"); spot.visible = false
		lamp.add_child(spot); stats.lights += 1

func _slab(parent: Node3D, body: StaticBody3D, r: Rect2, top: float, thick: float, kind: String) -> void:
	var c := r.get_center(); var y := y_at(c.x, c.y)
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(r.size.x, thick, r.size.y); mi.mesh = bm
	mi.material_override = _mat(kind); mi.position = Vector3(c.x, y + top - thick * 0.5, c.y); mi.name = "Slab_" + kind
	parent.add_child(mi)
	var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = bm.size; cs.shape = sh; cs.position = mi.position
	body.add_child(cs)
	if kind == "sidewalk":   # curb edge strip on the street side
		var cb := MeshInstance3D.new(); var cm := BoxMesh.new(); cm.size = Vector3(r.size.x, 0.012, 0.16); cb.mesh = cm
		cb.material_override = _mat("curb"); var zc := r.position.y + (0.08 if c.y > 112.0 else r.size.y - 0.08)
		cb.position = Vector3(c.x, y + top + 0.004, zc); parent.add_child(cb)

func _micropath(mp: Dictionary) -> void:
	var g := Node3D.new(); g.name = "MP_" + String(mp.id); add_child(g)
	g.set_meta("name", mp.get("name", "")); g.set_meta("borrow", mp.get("borrow", ""))
	for it in mp.get("items", []):
		var n := _spawn(g, it)
		if n == null: continue
		stats.micropath_props += 1
		if it.get("lamp", false): _light(it, n)
	for ch in mp.get("chains", []): _chain(g, ch)
	for d in mp.get("decals", []): _decal(g, d)

func _chain(parent: Node3D, ch: Dictionary) -> void:
	var p := Vector2(ch.start_xz[0], ch.start_xz[1]); var dvec := Vector2(ch.dir_xz[0], ch.dir_xz[1]).normalized()
	var ry := atan2(-dvec.x, -dvec.y)   # local -Z (climb direction) -> dvec
	var y0 := y_at(p.x, p.y)
	if ch.get("start_y", "") == "bridge_deck" and features.has("bridge"):
		y0 = float(features.bridge.y)
	for k in int(ch.count):
		var q := p + dvec * float(ch.run) * k
		var n := _spawn(parent, {"prop": ch.prop, "xz": [q.x, q.y], "rot_y": rad_to_deg(ry)}, y0 + float(ch.rise) * k)
		if n:
			n.name = "%s_%02d" % [ch.prop, k]; stats.micropath_props += 1

func _decal(parent: Node3D, d: Dictionary) -> void:
	var dc := Decal.new(); dc.name = "Decal_" + String(d.tex)
	var tex: Texture2D = load(KIT + "/textures/town_decals/%s.png" % d.tex)
	if tex == null:
		push_error("TownBuilder: missing decal %s" % d.tex); return
	dc.texture_albedo = tex; dc.size = Vector3(d.size[0], d.size[1], d.size[2])
	dc.upper_fade = 0.15; dc.lower_fade = 0.25; dc.normal_fade = 0.35; dc.cull_mask = 1
	var x: float = d.xz[0]; var z: float = d.xz[1]
	dc.position = Vector3(x, y_at(x, z), z); dc.rotation.y = deg_to_rad(float(d.rot_y))
	dc.distance_fade_enabled = true; dc.distance_fade_begin = 140.0; dc.distance_fade_length = 40.0
	parent.add_child(dc); stats.decals += 1
