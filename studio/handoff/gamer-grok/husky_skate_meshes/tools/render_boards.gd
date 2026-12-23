extends SceneTree
## Godot 4.7.2 Vulkan Forward+ verification renders for the articulated skateboard presets.

var vp: SubViewport

func _initialize() -> void:
	call_deferred("_run")

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _mat(col: Color, rough := 0.8) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	return m

func _setup_env(transparent: bool) -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0) if transparent else Color(0.16, 0.18, 0.21)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.66, 0.72)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.05
	env.ssao_enabled = true
	env.ssao_radius = 0.08
	env.ssao_intensity = 2.0
	we.environment = env
	vp.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.light_energy = 1.5
	sun.light_color = Color(1.0, 0.95, 0.88)
	sun.shadow_enabled = true
	vp.add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-25, 140, 0)
	fill.light_energy = 0.45
	fill.light_color = Color(0.85, 0.9, 1.0)
	vp.add_child(fill)
	if not transparent:
		var floor_mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(6, 6)
		floor_mi.mesh = pm
		floor_mi.material_override = _mat(Color(0.30, 0.31, 0.33), 0.85)
		vp.add_child(floor_mi)

func _cam(pos: Vector3, target: Vector3, fov := 32.0) -> Camera3D:
	var c := Camera3D.new()
	c.fov = fov
	vp.add_child(c)
	c.look_at_from_position(pos, target, Vector3.UP)
	c.current = true
	return c

func _board(preset: String, pos: Vector3, yaw_deg := 0.0) -> Array:
	var b = load("res://godot_assets/harbor_board_%s.glb" % preset).instantiate()
	vp.add_child(b)
	b.position = pos
	b.rotation_degrees.y = yaw_deg
	var rig = load("res://scripts/articulated_board_rig.gd").new()
	rig.bind(b)
	return [b, rig]

func _label(img_parent: Node, text: String, pos: Vector2, size := 26, col := Color(0.96, 0.93, 0.86)) -> void:
	var l := Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	l.add_theme_constant_override("outline_size", 6)
	img_parent.add_child(l)

func _shot(path: String) -> Image:
	await _frames(4)
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	img.save_png(path)
	return img

func _clear_scene_nodes() -> void:
	for c in vp.get_children():
		c.queue_free()
	await _frames(2)

func _new_vp(w: int, h: int, transparent: bool) -> void:
	if vp != null:
		vp.queue_free()
		await _frames(1)
	vp = SubViewport.new()
	vp.size = Vector2i(w, h)
	vp.transparent_bg = transparent
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.own_world_3d = true
	root.add_child(vp)

func _run() -> void:
	print("RENDER driver=", RenderingServer.get_current_rendering_driver_name(), " method=", RenderingServer.get_current_rendering_method(),
		" adapter=", RenderingServer.get_video_adapter_name(), " api=", RenderingServer.get_video_adapter_api_version())
	var panels := {}

	# ---- Panel A: underside graphics + bushings, stiff vs soft ----
	await _new_vp(960, 540, false)
	_setup_env(false)
	var a1 := _board("stiff", Vector3(-0.17, 0.10, 0.0), 0.0)
	var a2 := _board("soft", Vector3(0.17, 0.10, 0.0), 0.0)
	# flip boards upside down around their length axis so bottoms face camera; lift them
	pass
	_cam(Vector3(0.0, -0.55, -1.05), Vector3(0, 0.12, 0), 36.0)
	panels["A"] = await _shot("res://renders/panel_a.png")

	# ---- Panel B: top grip, bolts ----
	await _new_vp(960, 540, false)
	_setup_env(false)
	_board("stiff", Vector3(-0.16, 0.0, 0.0), 0.0)
	_board("soft", Vector3(0.16, 0.0, 0.0), 0.0)
	_cam(Vector3(0.0, 1.25, 0.80), Vector3(0, 0.08, 0.0), 34.0)
	panels["B"] = await _shot("res://renders/panel_b.png")

	# ---- Panel C: left carve -11.5 ----
	await _new_vp(960, 540, false)
	_setup_env(false)
	var c1 := _board("stiff", Vector3(-0.19, 0.0, 0.0), 0.0)
	var c2 := _board("soft", Vector3(0.19, 0.0, 0.0), 0.0)
	c1[1].set_roll_deg(-11.5)
	c2[1].set_roll_deg(-11.5)
	_cam(Vector3(-0.22, 0.21, -1.12), Vector3(0.0, 0.07, 0.0), 34.0)
	panels["C"] = await _shot("res://renders/panel_c.png")
	print("C steer stiff front=%.2f rear=%.2f" % [rad_to_deg(c1[1].front_steer_rad), rad_to_deg(c1[1].rear_steer_rad)])

	# ---- Panel D: right carve +11.5 with wheel spin ----
	await _new_vp(960, 540, false)
	_setup_env(false)
	var d1 := _board("soft", Vector3(-0.19, 0.0, 0.0), 0.0)
	var d2 := _board("stiff", Vector3(0.19, 0.0, 0.0), 0.0)
	d1[1].set_roll_deg(11.5)
	d2[1].set_roll_deg(11.5)
	d1[1].set_wheel_spin(deg_to_rad(55.0))
	d2[1].set_wheel_spin(deg_to_rad(55.0))
	_cam(Vector3(0.22, 0.21, -1.12), Vector3(0.0, 0.07, 0.0), 34.0)
	panels["D"] = await _shot("res://renders/panel_d.png")
	print("D steer stiff front=%.2f rear=%.2f" % [rad_to_deg(d2[1].front_steer_rad), rad_to_deg(d2[1].rear_steer_rad)])

	# ---- Icons ----
	for preset in ["stiff", "soft"]:
		await _new_vp(512, 512, true)
		_setup_env(true)
		_board(preset, Vector3(0, 0, 0), 0.0)
		var cam := _cam(Vector3(0.40, 0.56, -0.60), Vector3(0, 0.10, 0.03), 26.0)
		await _shot("res://renders/ui_board_%s_icon.png" % preset)

	# ---- Compose quad ----
	var quad := Image.create(1920, 1080, false, Image.FORMAT_RGBA8)
	quad.fill(Color(0.08, 0.09, 0.11))
	var keys := ["A", "B", "C", "D"]
	var offs := [Vector2i(0, 0), Vector2i(960, 0), Vector2i(0, 540), Vector2i(960, 540)]
	for i in 4:
		var im: Image = panels[keys[i]]
		im.convert(Image.FORMAT_RGBA8)
		quad.blit_rect(im, Rect2i(0, 0, 960, 540), offs[i])
	quad.save_png("res://renders/render_husky_board_articulation_raw.png")
	print("RENDERS DONE")
	quit()
