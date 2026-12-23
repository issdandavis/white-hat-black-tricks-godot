extends SceneTree
const D := "res://dive/lampwell/"
var rt: Node3D; var mode := "lod"; var water_mat: ShaderMaterial; var n := 0; var cam: Camera3D
func hx(h: String) -> Color: return Color.html(h)
func inst(piece: String, pos: Vector3, rot_deg := 0.0, sc := Vector3.ONE, lod_end := 32.0) -> Node3D:
	var n: Node3D = (load(D + piece + ".glb") as PackedScene).instantiate(); rt.add_child(n)
	n.position = pos; n.rotation_degrees.y = rot_deg; n.scale = sc
	for c in _all(n, "MeshInstance3D"):
		var mi := c as MeshInstance3D
		if String(mi.name).contains("_water_"): mi.material_override = water_mat
		if String(mi.name).ends_with("LOD0"):
			mi.visibility_range_end = lod_end; mi.visibility_range_end_margin = 4.0; mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		elif String(mi.name).ends_with("LOD1"):
			mi.visibility_range_begin = lod_end; mi.visibility_range_begin_margin = 4.0; mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		if mode == "lod" or mode == "kit":
			mi.visibility_range_begin = 0; mi.visibility_range_end = 0
	return n
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func env_setup() -> void:
	var sun := DirectionalLight3D.new(); rt.add_child(sun)
	sun.light_color = hx("#F0E2B0"); sun.light_energy = 1.15; sun.light_angular_distance = 0.35; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0; sun.shadow_bias = 0.03
	# azimuth 210 deg, elevation 28 deg (fixed; this sun does not follow the town clock)
	sun.rotation_degrees = Vector3(-28, 210, 0)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	var sky := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load(D + "shaders/lampwell_sky.gdshader"); sky.sky_material = sm
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = hx("#5E7A7C"); env.ambient_light_energy = 0.35
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 0.85
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_light_color = hx("#1A3C40")
	env.fog_depth_begin = 18.0; env.fog_depth_end = 70.0; env.fog_density = 0.55; env.fog_sky_affect = 0.0; env.fog_sun_scatter = 0.15
	env.ssao_enabled = true; env.ssao_radius = 1.2; env.ssao_intensity = 1.6
	env.glow_enabled = true; env.glow_intensity = 0.6; env.glow_hdr_threshold = 1.2
	env.adjustment_enabled = true; env.adjustment_saturation = 0.95
	water_mat = ShaderMaterial.new(); water_mat.shader = load(D + "shaders/lampwell_water.gdshader")
func lamp_light(p: Vector3) -> void:
	var l := OmniLight3D.new(); rt.add_child(l); l.position = p + Vector3(0, 1.75, 0)
	l.light_color = hx("#F0E2B0"); l.light_energy = 1.6; l.omni_range = 7.0; l.omni_attenuation = 1.4

func _initialize() -> void:
	rt = Node3D.new(); get_root().add_child(rt); env_setup()
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true
	for i in 4:
		for k in 4:
			var p := inst("lw_paving_4x4", Vector3(4.0 * i + 2.0 - 8, 0, 4.0 * k + 2.0 - 8), 90.0 * ((i + k) % 4))
			for c in _all(p, "MeshInstance3D"):
				(c as Node3D).visible = String((c as Node).name).ends_with("LOD%s" % OS.get_environment("L"))
	cam.look_at_from_position(Vector3(12, 8, 12), Vector3(0, 0, 0))
func _process(_d: float) -> bool:
	n += 1
	if n == 6: get_root().get_texture().get_image().save_png("/tmp/pv_lod%s.png" % OS.get_environment("L")); return true
	return false
