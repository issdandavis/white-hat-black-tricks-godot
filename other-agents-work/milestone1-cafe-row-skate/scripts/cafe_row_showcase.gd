extends Node3D
## Milestone 1 showcase: Harbor End Skatepark exit -> Front St / Cafe Row street-skate strip.
## Front St runs along X (9.0 m road, edges at z = +/-4.5). North sidewalk z in [4.5, 7.5] (Cafe Row side).

const GLB := {
	"curb_straight": "res://assets/cafe_row_curb_straight.glb",
	"curb_corner": "res://assets/cafe_row_curb_corner.glb",
	"stairs": "res://assets/cafe_row_stair_rail_set.glb",
	"ledge": "res://assets/cafe_row_waxed_ledge.glb",
	"signpost": "res://assets/harbor_wayfinding_signpost.glb",
	"arch": "res://assets/skatepark_exit_arch_sign.glb",
}

var env: Environment
var sun: DirectionalLight3D
var sky_mat: PanoramaSkyMaterial
var lanterns: Array[OmniLight3D] = []
var cams := {}
var hdri_golden: Texture2D
var hdri_dusk: Texture2D
var placed := {}

func _ready() -> void:
	hdri_golden = load("res://assets/hdri/golden_belfast_sunset_puresky_2k.hdr")
	hdri_dusk = load("res://assets/hdri/dusk_qwantani_dusk_2_puresky_2k.hdr")
	_build_environment()
	_build_street()
	_place_assets()
	_build_cameras()
	set_time("golden")

func _wet_mat(kind: String, wet: float, puddle: float, tint: Color, scale: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/wet_street.gdshader")
	m.set_shader_parameter("albedo_tex", load("res://textures_ground/%s_albedo.jpg" % kind))
	m.set_shader_parameter("normal_tex", load("res://textures_ground/%s_normal_gl.jpg" % kind))
	m.set_shader_parameter("rough_tex", load("res://textures_ground/%s_roughness.jpg" % kind))
	m.set_shader_parameter("wetness", wet)
	m.set_shader_parameter("puddle_amount", puddle)
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("uv_scale", scale)
	return m

func _box(name: String, size: Vector3, pos: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	add_child(mi)
	return mi

func _build_environment() -> void:
	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	env = Environment.new()
	sky_mat = PanoramaSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 2.2
	env.ssil_enabled = true
	env.ssil_intensity = 1.0
	env.ssr_enabled = true
	env.ssr_max_steps = 64
	env.glow_enabled = true
	env.glow_intensity = 0.55
	env.glow_bloom = 0.08
	env.glow_hdr_threshold = 1.1
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	we.environment = env
	add_child(we)
	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	add_child(sun)

func _build_street() -> void:
	var road := _wet_mat("asphalt", 0.75, 0.6, Color(0.9, 0.9, 0.92), 0.22)
	var walk := _wet_mat("concrete", 0.6, 0.45, Color(1.0, 0.99, 0.96), 0.3)
	_box("FrontSt_Road", Vector3(70, 0.1, 9.0), Vector3(0, -0.05, 0), road)
	# sidewalks raised to curb height (0.18 m) behind the curb line, curb occupies the outer 0.30 m
	_box("Sidewalk_North_CafeRow", Vector3(70, 0.18, 3.0 - 0.30), Vector3(0, 0.09, 4.5 + 0.30 + (3.0 - 0.30) / 2.0), walk)
	_box("Sidewalk_South", Vector3(70, 0.18, 2.7), Vector3(0, 0.09, -4.5 - 0.30 - 1.35), walk)
	_box("South_BackLot", Vector3(70, 0.1, 12.0), Vector3(0, -0.05, -7.5 - 6.0), walk)
	# gutter strip
	var gutter := _wet_mat("concrete", 0.85, 0.7, Color(0.85, 0.85, 0.85), 0.3)
	_box("Gutter_North", Vector3(70, 0.012, 0.45), Vector3(0, 0.004, 4.5 - 0.225), gutter)
	_box("Gutter_South", Vector3(70, 0.012, 0.45), Vector3(0, -0.0 + 0.004, -4.5 + 0.225), gutter)
	# Cafe Row facades (simple warm backdrops so the street reads as a town)
	var facade_cols := [Color(0.55, 0.24, 0.18), Color(0.62, 0.50, 0.36), Color(0.36, 0.42, 0.40), Color(0.50, 0.30, 0.24), Color(0.58, 0.46, 0.34)]
	var x := -34.0
	var i := 0
	while x < 34.0:
		var w: float = 6.0 + float(i % 3) * 1.5
		var h: float = 6.5 + float((i * 7) % 4) * 1.1
		var fm := StandardMaterial3D.new()
		fm.albedo_color = facade_cols[i % facade_cols.size()]
		fm.roughness = 0.85
		_box("CafeRow_Facade_%d" % i, Vector3(w - 0.15, h, 6.0), Vector3(x + w / 2.0, h / 2.0, 7.5 + 3.0), fm)
		# warm shop windows
		var wm := StandardMaterial3D.new()
		wm.albedo_color = Color(1.0, 0.78, 0.45)
		wm.emission_enabled = true
		wm.emission = Color(1.0, 0.66, 0.32)
		wm.emission_energy_multiplier = 1.6
		wm.roughness = 0.2
		for k in range(2):
			_box("CafeRow_Window_%d_%d" % [i, k], Vector3(1.6, 1.9, 0.06), Vector3(x + w * (0.3 + 0.4 * k), 1.6, 7.5 - 0.02), wm)
		x += w
		i += 1
	# south side low harbor buildings
	x = -34.0
	i = 0
	while x < 34.0:
		var w2 := 8.0
		var fm2 := StandardMaterial3D.new()
		fm2.albedo_color = Color(0.42, 0.40, 0.40).lerp(Color(0.5, 0.36, 0.28), float(i % 2))
		fm2.roughness = 0.9
		_box("South_Building_%d" % i, Vector3(w2 - 0.2, 5.5, 6.0), Vector3(x + w2 / 2.0, 2.75, -12.5 - 3.0), fm2)
		x += w2
		i += 1

func _inst(key: String, name: String, pos: Vector3, yaw_deg: float) -> Node3D:
	var ps: PackedScene = load(GLB[key])
	var n: Node3D = ps.instantiate()
	n.name = name
	n.position = pos
	n.rotation_degrees = Vector3(0, yaw_deg, 0)
	add_child(n)
	placed[name] = n
	return n

func _place_assets() -> void:
	# North curb line: curb centred at z = 4.65, road side (+Z local) must face -Z -> yaw 180.
	for k in range(4):
		_inst("curb_straight", "CurbStraight_N%d" % k, Vector3(-10.0 + 4.0 * k, 0.0, 4.65), 180.0)
	# south curb line, road side faces +Z -> yaw 0
	for k in range(3):
		_inst("curb_straight", "CurbStraight_S%d" % k, Vector3(-6.0 + 4.0 * k, 0.0, -4.65), 0.0)
	# corner curb
	_inst("curb_corner", "CurbCorner_NE", Vector3(7.4, 0.0, 5.25), 180.0)
	# exit arch at the skatepark exit, spanning the north sidewalk edge, facing the street (+Z faces street)
	_inst("arch", "SkateparkExitArch", Vector3(12.5, 0.0, 6.0), 180.0)  # front/lantern face (+Z local) toward the street (-Z)
	# wayfinding signpost on the back of the north sidewalk
	_inst("signpost", "HarborWayfindingSignpost", Vector3(6.2, 0.18, 7.05), 180.0)  # plaque fronts toward the street
	# waxed planter ledge on the north sidewalk, long axis along the street
	_inst("ledge", "WaxedPlanterLedge", Vector3(0.6, 0.18, 6.55), 0.0)
	_inst("ledge", "WaxedPlanterLedge_South", Vector3(-0.2, 0.0, -10.0), 0.0)
	# stair + rail set: on south sidewalk, front of stairs faces +Z (street)
	_inst("stairs", "StairRailSet", Vector3(-4.5, 0.0, -9.6), 0.0)

func _build_cameras() -> void:
	var defs := {
		"overview": [Vector3(-12.0, 7.0, -9.5), Vector3(3.5, 0.6, 4.0), 55.0],
		"dusk": [Vector3(5.0, 2.4, -1.0), Vector3(11.8, 2.0, 6.0), 55.0],
		"stair_ledge": [Vector3(-2.2, 2.5, -4.6), Vector3(-2.3, 0.6, -9.6), 58.0],
		"signs": [Vector3(9.3, 2.4, -0.6), Vector3(9.3, 1.8, 6.5), 58.0],
		"hero": [Vector3(-5.5, 1.6, -0.2), Vector3(6.5, 1.2, 5.8), 62.0],
	}
	for k in defs:
		var c := Camera3D.new()
		c.name = "Cam_" + k
		c.fov = defs[k][2]
		add_child(c)
		c.look_at_from_position(defs[k][0], defs[k][1], Vector3.UP)
		cams[k] = c

func select_camera(k: String) -> void:
	cams[k].current = true

func set_time(preset: String) -> void:
	lanterns.clear()
	for l in get_children():
		if l is OmniLight3D:
			l.queue_free()
	if preset == "golden":
		sky_mat.panorama = hdri_golden
		sun.light_color = Color(1.0, 0.80, 0.58)
		sun.light_energy = 2.2
		sun.rotation_degrees = Vector3(-16.0, 125.0, 0)
		env.tonemap_exposure = 1.0
		env.background_energy_multiplier = 1.0
	else:
		sky_mat.panorama = hdri_dusk
		sun.light_color = Color(0.95, 0.62, 0.48)
		sun.light_energy = 0.35
		sun.rotation_degrees = Vector3(-6.0, 140.0, 0)
		env.tonemap_exposure = 0.85
		env.background_energy_multiplier = 0.7
	# lantern sconces: warm 2650K omni lights at the bulb nodes
	var arch: Node3D = placed.get("SkateparkExitArch")
	if arch:
		for nm in ["Arch_LanternBulbL_2650K", "Arch_LanternBulbR_2650K"]:
			var b := arch.find_child(nm, true, false) as Node3D
			if b:
				var o := OmniLight3D.new()
				o.light_color = Color(1.0, 0.62, 0.30)
				o.light_energy = 1.2 if preset == "golden" else 5.0
				o.omni_range = 6.0
				o.shadow_enabled = true
				add_child(o)
				o.global_position = b.global_position
				lanterns.append(o)
	if preset == "dusk":
		# warm shop-window spill
		for k in range(4):
			var o := OmniLight3D.new()
			o.light_color = Color(1.0, 0.66, 0.34)
			o.light_energy = 2.5
			o.omni_range = 7.0
			add_child(o)
			o.global_position = Vector3(-9.0 + 6.0 * k, 1.8, 6.8)
