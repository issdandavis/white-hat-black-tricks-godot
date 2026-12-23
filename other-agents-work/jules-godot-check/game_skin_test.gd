extends SceneTree
# Scratch: render one face under neutral light with different skin settings, to find what shifts the colour pink.
var frames := 0; var C := "theo"; var j: Node; var cam: Camera3D; var variants := []; var step := 0
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _apply(v: String) -> void:
	var P := C.capitalize(); var sss: Texture2D = load("res://%s_face_sss.png" % C)
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name) != P + "_Body": continue
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.mesh.surface_get_material(s).duplicate(); mi.set_surface_override_material(s, m)
			var face := String(m.resource_name).contains("Face")
			m.metallic = 0.0; m.metallic_specular = 0.35
			m.subsurf_scatter_enabled = false; m.rim_enabled = false; m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
			match v:
				"unshaded": m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				"plain": pass
				"game":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
					if face and sss: m.subsurf_scatter_texture = sss
					m.rim_enabled = true; m.rim = 0.15; m.rim_tint = 0.5
				"game_norim":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
					if face and sss: m.subsurf_scatter_texture = sss
				"sss_only_notex":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
				"sss_noskin":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = false; m.subsurf_scatter_strength = 0.25
				"fill04", "fill07", "fill10", "fill06w":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
					m.emission_enabled = true; m.emission_texture = m.albedo_texture; m.emission = Color(1.0, 0.86, 0.72) if v.ends_with("w") else Color(1.0, 0.93, 0.85)
					m.emission_energy_multiplier = float(v.substr(4, 2)) / 100.0
				"rim_only":
					m.rim_enabled = true; m.rim = 0.15; m.rim_tint = 0.5

var ENVV := "game"
func lut() -> ImageTexture3D:
	var n := 17; var imgs: Array[Image] = []
	for zb in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for yg in n:
			for xr in n:
				img.set_pixel(xr, yg, grade(Color(float(xr)/(n-1), float(yg)/(n-1), float(zb)/(n-1))))
		imgs.append(img)
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGB8, n, n, n, false, imgs); return t
func grade(c: Color) -> Color:
	var l := c.get_luminance(); var sh := pow(1.0 - l, 2.2); var hi := pow(l, 2.0)
	var o := Color(c.r, c.g, c.b)
	o.r += -0.018 * sh + 0.035 * hi; o.g += 0.006 * sh + 0.018 * hi; o.b += 0.03 * sh - 0.02 * hi
	var mx := maxf(o.r, maxf(o.g, o.b)); var mn := minf(o.r, minf(o.g, o.b))
	var boost := 0.16 * (1.0 - (mx - mn)); var g := o.get_luminance()
	o = Color(g, g, g).lerp(o, 1.0 + boost)
	o.r = o.r + 0.02 * (1.0 - o.r) * sh; o.g = o.g + 0.02 * (1.0 - o.g) * sh
	return o
func _initialize() -> void:
	if OS.get_environment("CHAR") != "": C = OS.get_environment("CHAR")
	var P := C.capitalize()
	j = (load("res://%s.glb" % C) as PackedScene).instantiate(); var r := Node3D.new(); get_root().add_child(r); r.add_child(j)
	var eye := Vector3(0, 1.7, 0)
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).begins_with(P + "_Eye_L"): eye = mi.global_transform * mi.get_aabb().get_center()
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.mesh.surface_get_material(s)
			if m and String(mi.name).begins_with(P + "_Brow") and not String(mi.name).contains("Strands"):
				m = m.duplicate(); mi.set_surface_override_material(s, m); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold = 0.35; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	cam = Camera3D.new(); r.add_child(cam); cam.current = true; cam.fov = 22; cam.look_at_from_position(Vector3(0, eye.y - 0.02, 1.15), Vector3(0, eye.y - 0.06, 0))
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.rotation_degrees = Vector3(-25, 20, 0); sun.light_energy = 1.1; sun.shadow_enabled = false
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; r.add_child(we)
	ENVV = OS.get_environment("ENVV") if OS.get_environment("ENVV") != "" else "game"
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.55, 0.7, 0.9); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.8, 0.87, 1.0); env.ambient_light_energy = 0.5
	sun.light_color = Color(1.0, 0.97, 0.9); sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-50, 25, 0); sun.shadow_enabled = true
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.05; env.tonemap_white = 6.0
	if ENVV.contains("shade"): sun.light_energy = 0.0
	if ENVV.contains("noagx"): env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	if ENVV.contains("neutralamb"): env.ambient_light_color = Color(1, 1, 1)
	if not ENVV.contains("nolut"):
		env.adjustment_enabled = true; env.adjustment_saturation = 1.12; env.adjustment_contrast = 1.1; env.adjustment_color_correction = lut()
	env.ssao_enabled = true; env.ssao_radius = 1.4; env.ssao_intensity = 1.8; env.ssao_power = 1.4
	variants = (OS.get_environment("VARS") if OS.get_environment("VARS") != "" else "unshaded,plain,game,game_norim,sss_noskin,rim_only").split(",")
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).contains("HairCards") or String(mi.name).contains("Lashes"): pass
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; ap.stop()
func _process(_d: float) -> bool:
	frames += 1
	if frames % 6 == 1 and step < variants.size(): _apply(variants[step])
	if frames % 6 == 5 and step < variants.size():
		get_root().get_texture().get_image().save_png("res://gskin_%s_%s_%s.png" % [C, ENVV, variants[step]]); step += 1
	return step >= variants.size()
