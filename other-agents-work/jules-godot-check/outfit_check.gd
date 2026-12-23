extends SceneTree
# Distance check in a game-like look (AgX, grade LUT, sky ambient, sun), Forward+. env: CHAR, DIST (m), OUT, FOV, YAW, ANIM (clip name, optional)
var frames := 0; var C := "jules"
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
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
	var rt := Node3D.new(); get_root().add_child(rt)
	var j := (load("res://%s.glb" % C) as PackedScene).instantiate(); rt.add_child(j)
	var CO := OS.get_environment("COSTUME")
	if CO != "":
		var info = JSON.parse_string(FileAccess.get_file_as_string("res://costumes/jules_%s.json" % CO))
		for mi in _all(j, "MeshInstance3D"):
			if String(mi.name) in info["hide_on_jules"]: mi.visible = false
		var cs := (load("res://costumes/jules_%s.glb" % CO) as PackedScene).instantiate()
		var skel: Skeleton3D = _all(j, "Skeleton3D")[0]
		var n := 0
		for mi in _all(cs, "MeshInstance3D"):
			mi.get_parent().remove_child(mi); skel.add_child(mi); mi.skeleton = NodePath(".."); n += 1
			if OS.get_environment("HIDEVISOR") != "" and String(mi.name) == "Knight_Visor": mi.visible = false
		print("COSTUME ", CO, " meshes ", n)
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]
	if OS.get_environment("ANIM") != "": ap.play(OS.get_environment("ANIM")); ap.seek(0.3, true)
	else: ap.stop()
	var FL := OS.get_environment("FLAGS")
	var sun := DirectionalLight3D.new(); rt.add_child(sun); sun.shadow_enabled = true
	sun.shadow_bias = 0.04; sun.shadow_blur = 1.1; sun.light_angular_distance = 0.35; sun.directional_shadow_max_distance = 90.0
	sun.light_color = Color(1.0, 0.97, 0.9); sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-40, 30, 0)
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.55, 0.75, 0.98); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.8, 0.87, 1.0); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.05; env.tonemap_white = 6.0
	env.adjustment_enabled = true; env.adjustment_saturation = 1.12; env.adjustment_contrast = 1.1; env.adjustment_color_correction = lut()
	env.ssao_enabled = not FL.contains("nossao"); env.ssao_radius = 1.4; env.ssao_intensity = 1.8; env.ssao_power = 1.4
	env.ssil_enabled = not FL.contains("nossil"); env.ssil_radius = 4.0; env.ssil_intensity = 0.9
	if FL.contains("noshadow"): sun.shadow_enabled = false
	if FL.contains("noangular"): sun.light_angular_distance = 0.0
	if FL.contains("nbias"): sun.shadow_normal_bias = 2.0
	if FL.contains("blur0"): sun.shadow_blur = 0.5
	if FL.contains("sq"): RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW)
	else: RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(20, 20); fl.mesh = pm; rt.add_child(fl)
	var cam := Camera3D.new(); rt.add_child(cam); cam.current = true
	cam.fov = float(OS.get_environment("FOV")) if OS.get_environment("FOV") != "" else 30.0
	var d := float(OS.get_environment("DIST")) if OS.get_environment("DIST") != "" else 3.0
	var yaw := deg_to_rad(float(OS.get_environment("YAW")))
	var h := float(OS.get_environment("H")) if OS.get_environment("H") != "" else 1.5
	cam.look_at_from_position(Vector3(sin(yaw) * d, h, cos(yaw) * d), Vector3(0, h - 0.05, 0))
	if FL.contains("nonormal"):
		for mi in _all(j, "MeshInstance3D"):
			for s in mi.mesh.get_surface_count():
				var mm = mi.mesh.surface_get_material(s)
				if mm is StandardMaterial3D and not String(mi.name).ends_with("_Body"):
					var m2: StandardMaterial3D = mm.duplicate(); m2.normal_enabled = false; mi.set_surface_override_material(s, m2)
	# the game's skin recipe
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).ends_with("_Body"):
			for s in mi.mesh.get_surface_count():
				var m: StandardMaterial3D = mi.mesh.surface_get_material(s).duplicate(); mi.set_surface_override_material(s, m)
				m.emission_enabled = true; m.emission_texture = m.albedo_texture; m.emission = Color(1.0, 0.86, 0.72); m.emission_energy_multiplier = 0.06
func _process(_d: float) -> bool:
	frames += 1
	if frames == 8:
		get_root().get_texture().get_image().save_png("res://out_%s.png" % OS.get_environment("OUT")); return true
	return false
