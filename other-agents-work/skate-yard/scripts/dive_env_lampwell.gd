class_name DiveEnvLampwell
extends Node3D
## v11 Step E: Lampwell Threshold, Aethermoor floor 1 (Graphy 2's kit, art-work/dive/lampwell/).
## Its own environment and fixed false sun (#F0E2B0 1.15, az 210, elev 28) that never follows the
## town clock; fog 18-70 m #1A3C40; still sky shader. Layout follows Graphy's court preview
## (/workspace/jules-godot-check/lampwell_preview.gd court()): an 80 m court, the 16 m lampwell
## in the middle, colonnades on four sides, the threshold arch on the north (entry) wall.
## Materials are shared: ONE material per glTF material name (data/dive_materials.json; the glbs
## were stripped of their embedded 2K textures by tools/day2/import_dive_art.py).

const D := "res://assets/dive/lampwell/"
const TEX := "res://assets/dive/textures/"
const MATS := "res://data/dive_materials.json"
static var _shared := {}       # material name -> Material (shared by every piece and enemy)
static var _mat_info := {}

var env: Environment
var sun: DirectionalLight3D
var water_mat: ShaderMaterial
var lamps: Array[OmniLight3D] = []
var lamp_bowls := 0
var columns: Array = []        # [Vector2 centre, radius] for movement blocking
var built := false
var stats := {"pieces": 0, "materials_shared": 0, "paving_multimesh": 0}

static func hx(h: String) -> Color:
	return Color.html(h)

static func _tex(n: String) -> Texture2D:
	var p := TEX + n + "_1k.jpg"
	return load(p) as Texture2D if ResourceLoader.exists(p) else null

## The shared material for a glTF material name (src = the imported one, used for untextured looks).
static func shared(name: String, src: Material) -> Material:
	if _shared.has(name):
		return _shared[name]
	if _mat_info.is_empty() and FileAccess.file_exists(MATS):
		var d = JSON.parse_string(FileAccess.get_file_as_string(MATS))
		if typeof(d) == TYPE_DICTIONARY:
			_mat_info = d.get("materials", {})
	var info: Dictionary = _mat_info.get(name, {})
	var m: Material
	if info.has("albedo"):
		var om := ORMMaterial3D.new()
		om.resource_name = name
		om.albedo_texture = _tex(str(info["albedo"]))
		var f: Array = info.get("factor", [1, 1, 1, 1])
		om.albedo_color = Color(f[0], f[1], f[2], f[3])
		if info.has("orm"):
			om.orm_texture = _tex(str(info["orm"]))
		else:
			om.roughness = float(info.get("roughness", 0.8))
			om.metallic = float(info.get("metallic", 0.0))
		if info.has("normal"):
			om.normal_enabled = true
			om.normal_texture = _tex(str(info["normal"]))
		om.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m = om
	elif src != null:
		m = src.duplicate()
		m.resource_name = name
	else:
		var sm := StandardMaterial3D.new()
		sm.resource_name = name
		m = sm
	_shared[name] = m
	return m

## Swap every surface of every mesh under n to the shared material of the same name.
static func share_materials(n: Node) -> int:
	var c := 0
	for node in n.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(s)
			if src == null:
				continue
			var nm := String(src.resource_name)
			if nm == "":
				continue
			mi.set_surface_override_material(s, shared(nm, src))
			c += 1
	return c

func build() -> void:
	if built:
		return
	built = true
	_env_setup()
	_court()
	stats["materials_shared"] = _shared.size()

func _env_setup() -> void:
	sun = DirectionalLight3D.new()
	sun.name = "FalseSun"
	add_child(sun)
	sun.light_color = hx("#F0E2B0")
	sun.light_energy = 1.15
	sun.light_angular_distance = 0.35
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0
	sun.shadow_bias = 0.03
	sun.rotation_degrees = Vector3(-28, 210, 0)   # fixed: does not follow the town clock
	sun.visible = false
	env = Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://assets/dive/shaders/lampwell_sky.gdshader")
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = hx("#5E7A7C")
	env.ambient_light_energy = 0.35
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 0.85
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = hx("#1A3C40")
	env.fog_depth_begin = 18.0
	env.fog_depth_end = 70.0
	env.fog_density = 0.55
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = 0.15
	env.ssao_enabled = not DayNight.software_gpu()
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.6
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_hdr_threshold = 1.2
	env.adjustment_enabled = true
	env.adjustment_saturation = 0.95
	water_mat = ShaderMaterial.new()
	water_mat.shader = load("res://assets/dive/shaders/lampwell_water.gdshader")

func inst(piece: String, pos: Vector3, rot_deg := 0.0, sc := Vector3.ONE, lod_end := 32.0) -> Node3D:
	var n: Node3D = (load(D + piece + ".glb") as PackedScene).instantiate()
	add_child(n)
	n.position = pos
	n.rotation_degrees.y = rot_deg
	n.scale = sc
	share_materials(n)
	for c in n.find_children("*", "MeshInstance3D", true, false):
		var mi := c as MeshInstance3D
		var nm := String(mi.name)
		if nm.contains("_water_"):
			mi.material_override = water_mat
		if nm.ends_with("LOD0"):
			mi.visibility_range_end = lod_end
			mi.visibility_range_end_margin = 4.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		elif nm.ends_with("LOD1"):
			mi.visibility_range_begin = lod_end
			mi.visibility_range_begin_margin = 4.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	stats["pieces"] += 1
	return n

func lamp_light(p: Vector3) -> void:
	var l := OmniLight3D.new()
	add_child(l)
	l.position = p + Vector3(0, 1.75, 0)
	l.light_color = hx("#F0E2B0")
	l.light_energy = 1.6
	l.omni_range = 7.0
	l.omni_attenuation = 1.4
	l.shadow_enabled = false
	lamps.append(l)

## The paving is 380 identical tiles: one MultiMesh (LOD0 mesh, shared paving material).
func _paving(cells: Array) -> void:
	var src: Node3D = (load(D + "lw_paving_4x4.glb") as PackedScene).instantiate()
	var lod0: MeshInstance3D = null
	for c in src.find_children("*", "MeshInstance3D", true, false):
		if String(c.name).ends_with("LOD0"):
			lod0 = c
	if lod0 == null:
		src.free()
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = lod0.mesh
	mm.instance_count = cells.size()
	for i in cells.size():
		var c: Array = cells[i]
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, deg_to_rad(c[2])), Vector3(c[0], 0, c[1])) * lod0.transform)
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Paving"
	mmi.multimesh = mm
	mmi.material_override = shared("LW_Paving", lod0.mesh.surface_get_material(0))
	add_child(mmi)
	stats["paving_multimesh"] = cells.size()
	src.free()

func _court() -> void:
	inst("lw_lampwell_16m", Vector3.ZERO, 0, Vector3.ONE, 70.0)
	var cells: Array = []
	for i in range(-10, 10):
		for k in range(-10, 10):
			var x := 4.0 * i + 2.0
			var z := 4.0 * k + 2.0
			if absf(x) < 12 and absf(z) < 12:
				continue
			if absf(z - 2.0) < 0.1 and absf(x) > 12 and absf(x) < 32:
				continue   # the dry channel row (the Stepped Channel)
			cells.append([x, z, 90.0 * ((i * 7 + k * 3) % 4)])
	_paving(cells)
	for i in range(-8, 8):
		var x := 4.0 * i + 2.0
		if absf(x) > 12 and absf(x) < 32:
			inst("lw_channel_4m", Vector3(x, 0, 2.0), 90.0)
	for side in 4:
		var rot := 90.0 * side
		var b := Basis(Vector3.UP, deg_to_rad(rot))
		for t in range(-4, 4):
			var cx := 8.0 * t + 4.0
			var cp := b * Vector3(cx, 0, -34.0)
			inst("lw_column_8_5m", cp, rot, Vector3.ONE, 40.0)
			columns.append([Vector2(cp.x, cp.z), 0.9])
			if t < 3:
				inst("lw_beam_8m", b * Vector3(cx + 4.0, 0, -34.0), rot, Vector3.ONE, 40.0)
			if t < 3 and (t + side) % 2 == 0:
				inst("lw_banner", b * Vector3(cx + 4.0, 9.0, -33.35), rot)
			if t < 3:
				var lp := b * Vector3(cx + 4.0, 0, -31.0)
				inst("lw_lamp_bowl", lp, rot)
				lamp_light(lp)     # one OmniLight per lw_lamp_bowl (+1.75 m, range 7, 1.6, no shadow)
				lamp_bowls += 1
				columns.append([Vector2(lp.x, lp.z), 0.55])
		for t in range(-10, 10):
			var x := 4.0 * t + 2.0
			if side == 2:
				inst("lw_court_edge_4m", b * Vector3(x, 0, -40.0), rot)
				continue
			if side == 0 and absf(x) < 4:
				continue
			inst("lw_wall_4m", b * Vector3(x, 0, -40.4), rot)
		if side == 0:
			inst("lw_threshold_arch", Vector3(0, 0, -40.4), 0)
			for sx in [-1, 1]:
				inst("lw_wall_4m", Vector3(sx * 3.3, 0, -40.4), 0, Vector3(0.35, 1, 1))

func set_active(on: bool) -> void:
	visible = on
	if sun:
		sun.visible = on
	for l in lamps:
		l.visible = on
