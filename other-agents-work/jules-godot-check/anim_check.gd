extends SceneTree
# Movement/animation check, Forward+. env: CHAR, COSTUME (optional jules costume), SHOTS "clip@sec;clip@sec;..." , OUT prefix,
# YAW (deg, camera around the pelvis), DIST, H, FOV, REPORT=1 prints every clip (length, loop, root-motion travel/turn)
var C := "jules"; var shots: Array = []; var idx := -1; var wait := 0
var ap: AnimationPlayer; var skel: Skeleton3D; var cam: Camera3D; var j: Node3D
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
func report() -> void:
	var rel := ap.get_node(ap.root_node).get_path_to(skel)
	ap.root_motion_track = NodePath(String(rel) + ":Root")
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var names := ap.get_animation_list()
	print("CLIPS ", names.size())
	for n in names:
		var a := ap.get_animation(n)
		var has_root := a.find_track(NodePath(String(rel) + ":Root"), Animation.TYPE_POSITION_3D) >= 0 or a.find_track(NodePath(String(rel) + ":Root"), Animation.TYPE_ROTATION_3D) >= 0
		var pos := Vector3.ZERO; var yaw := 0.0; var q := Quaternion.IDENTITY
		if has_root:
			ap.play(n); ap.seek(0.0, true); ap.advance(0.0)
			var t := 0.0
			while t < a.length - 0.001:
				ap.advance(1.0 / 30.0); t += 1.0 / 30.0
				pos += ap.get_root_motion_position(); q = q * ap.get_root_motion_rotation()
			ap.stop()
		print("CLIP %-22s len %.2f s loop %d tracks %d root %s travel %.2f m (x %.2f z %.2f) turn %s deg" % [n, a.length, a.loop_mode, a.get_track_count(), has_root, Vector2(pos.x, pos.z).length(), pos.x, pos.z, str(q.get_euler() * 57.2958)])
	ap.root_motion_track = NodePath("")
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
func _initialize() -> void:
	if OS.get_environment("CHAR") != "": C = OS.get_environment("CHAR")
	var rt := Node3D.new(); get_root().add_child(rt)
	j = (load("res://%s.glb" % C) as PackedScene).instantiate(); rt.add_child(j)
	skel = _all(j, "Skeleton3D")[0]
	var CO := OS.get_environment("COSTUME")
	if CO != "":
		var info = JSON.parse_string(FileAccess.get_file_as_string("res://costumes/jules_%s.json" % CO))
		for mi in _all(j, "MeshInstance3D"):
			if String(mi.name) in info["hide_on_jules"]: mi.visible = false
		var cs := (load("res://costumes/jules_%s.glb" % CO) as PackedScene).instantiate()
		for mi in _all(cs, "MeshInstance3D"):
			mi.get_parent().remove_child(mi); skel.add_child(mi); mi.skeleton = NodePath("..")
	ap = _all(j, "AnimationPlayer")[0]
	if OS.get_environment("REPORT") != "": report()
	for s in OS.get_environment("SHOTS").split(";", false):
		var p := s.split("@"); shots.append([p[0], float(p[1])])
	var sun := DirectionalLight3D.new(); rt.add_child(sun); sun.shadow_enabled = true
	sun.shadow_bias = 0.04; sun.light_angular_distance = 0.35; sun.directional_shadow_max_distance = 60.0
	sun.light_color = Color(1.0, 0.97, 0.9); sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-40, 30, 0)
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.55, 0.75, 0.98); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.8, 0.87, 1.0); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.05; env.tonemap_white = 6.0
	env.adjustment_enabled = true; env.adjustment_saturation = 1.12; env.adjustment_contrast = 1.1; env.adjustment_color_correction = lut()
	env.ssao_enabled = true; env.ssao_radius = 1.4; env.ssao_intensity = 1.8
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30, 30); fl.mesh = pm; rt.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.62, 0.6, 0.56); fl.material_override = fm
	# 1 m grid lines so foot sliding / travel can be read
	for i in range(-10, 11):
		for axis in 2:
			var ln := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.015, 0.002, 20) if axis == 0 else Vector3(20, 0.002, 0.015); ln.mesh = bm
			ln.position = Vector3(i, 0.001, 0) if axis == 0 else Vector3(0, 0.001, i); var lm := StandardMaterial3D.new(); lm.albedo_color = Color(0.3, 0.3, 0.3); ln.material_override = lm; rt.add_child(ln)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true
	cam.fov = float(OS.get_environment("FOV")) if OS.get_environment("FOV") != "" else 35.0
	if shots.is_empty(): quit()
func _place_cam() -> void:
	var pel := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("pelvis"))
	var lz := float(OS.get_environment("LOOKZ")) if OS.get_environment("LOOKZ") != "" else 0.95
	var c := Vector3(pel.origin.x, lz, pel.origin.z)
	var d := float(OS.get_environment("DIST")) if OS.get_environment("DIST") != "" else 4.2
	var yaw := deg_to_rad(float(OS.get_environment("YAW")) if OS.get_environment("YAW") != "" else 90.0)
	var h := float(OS.get_environment("H")) if OS.get_environment("H") != "" else 1.2
	cam.look_at_from_position(c + Vector3(sin(yaw) * d, h - lz, cos(yaw) * d), c)
func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		if wait == 0:
			get_root().get_texture().get_image().save_png("res://out_anim_%s_%02d.png" % [OS.get_environment("OUT"), idx])
		return false
	idx += 1
	if idx >= shots.size(): return true
	ap.play(shots[idx][0]); ap.seek(shots[idx][1], true); ap.pause()
	_place_cam(); wait = 4
	return false
