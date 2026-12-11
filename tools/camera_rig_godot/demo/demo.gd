extends Node3D
## camera_rig demo (MIT, original; every mesh is a Godot primitive, no outside assets).
## Play: click to capture the mouse, WASD walk, Shift jog, Shift+Alt sprint, Ctrl crouch, walk into the orange-
## holded wall to climb (Space lets go), Y = POV (over-the-shoulder / first person), X or middle mouse = shoulder
## swap, right mouse = aim (Shift while aiming = hold breath), 1 = talk to the NPC, 2 = sit on the bench,
## 3 = reduced motion on/off, Esc = free the mouse.
## Verify tour: --shots=DIR saves one PNG per mode and prints CAMRIG_SHOTS {json}.

const Walker := preload("res://camera_rig_demo/demo_walker.gd")
var rig: CameraRig
var hud: CamRigHud
var walker: CharacterBody3D
var npc: Node3D
var prefect: Node3D
var bench_pos := Vector3(-6, 0, 4)
var target_pos := Vector3(0, 1.4, -26)
var wall_z := 8.0

func _ready() -> void:
	CamRigInput.register()
	_world()
	walker = Walker.new()
	walker.name = "Walker"
	add_child(walker)
	walker.global_position = Vector3(0, 0.05, 2)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	add_child(rig)
	walker.rig = rig
	rig.attach(walker, {"yaw": 0.0, "pitch": -0.22})
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = CamRigHud.new()
	hud.rig = rig
	layer.add_child(hud)
	var shots := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots = a.substr(8)
	if shots != "":
		hud.show_mode_label = true
		_tour(shots)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_1:
				if rig.is_framed(): rig.release_framing()
				else: rig.frame_dialogue(npc.global_position)
			KEY_2:
				if rig.is_framed(): rig.release_framing()
				else: rig.frame_sit(bench_pos, 0.0)
			KEY_3: rig.settings.reduced_motion = not rig.settings.reduced_motion

# ------------------------------------------------------------------ world
func _mat(c: Color, rough := 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	return m

func _box(size: Vector3, pos: Vector3, col: Color, solid := true, group := "") -> Node3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = _mat(col)
	if not solid:
		mi.position = pos
		add_child(mi)
		return mi
	var sb := StaticBody3D.new()
	sb.position = pos
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	sb.add_child(cs)
	sb.add_child(mi)
	if group != "":
		sb.add_to_group(group)
	add_child(sb)
	return sb

func _cyl(r: float, h: float, pos: Vector3, col: Color, top := -1.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r if top < 0.0 else top
	cm.bottom_radius = r
	cm.height = h
	mi.mesh = cm
	mi.material_override = _mat(col)
	mi.position = pos
	add_child(mi)
	return mi

func _person(pos: Vector3, yaw: float, top: Color, accent: Color) -> Node3D:
	var n := Node3D.new()
	add_child(n)
	n.position = pos
	n.rotation.y = yaw
	for spec in [[CapsuleMesh.new(), top, Vector3(0, 1.08, 0), {"radius": 0.19, "height": 0.7}],
			[CapsuleMesh.new(), Color(0.15, 0.15, 0.2), Vector3(0, 0.45, 0), {"radius": 0.17, "height": 0.9}],
			[SphereMesh.new(), Color(0.78, 0.58, 0.45), Vector3(0, 1.62, 0), {"radius": 0.15, "height": 0.3}],
			[BoxMesh.new(), accent, Vector3(0, 1.25, -0.17), {"size": Vector3(0.3, 0.08, 0.04)}]]:
		var mesh: Mesh = spec[0]
		for k in spec[3]:
			mesh.set(k, spec[3][k])
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _mat(spec[1])
		mi.position = spec[2]
		n.add_child(mi)
	return n

func _world() -> void:
	var env := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.36, 0.55, 0.85)
	sm.sky_horizon_color = Color(0.98, 0.78, 0.58)
	sm.ground_horizon_color = Color(0.86, 0.7, 0.55)
	sm.sun_angle_max = 30.0
	sky.sky_material = sm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.ssao_enabled = true
	e.fog_enabled = true
	e.fog_light_color = Color(0.95, 0.8, 0.65)
	e.fog_density = 0.004
	env.environment = e
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(deg_to_rad(-32), deg_to_rad(-140), 0)
	sun.light_color = Color(1.0, 0.88, 0.72)
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	add_child(sun)
	_box(Vector3(120, 1, 120), Vector3(0, -0.5, 0), Color(0.42, 0.56, 0.32))          # grass
	_box(Vector3(4, 0.04, 60), Vector3(0, 0.02, -8), Color(0.72, 0.66, 0.56), false)  # path
	# climbing wall (BotW/Jusant test): 9 m tall, warm stone, chalky coral holds, ledge on top
	_box(Vector3(10, 9, 1.2), Vector3(0, 4.5, wall_z + 0.6), Color(0.66, 0.6, 0.55), true, "climbable")
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in 46:
		var hp := Vector3(rng.randf_range(-4.4, 4.4), rng.randf_range(0.6, 8.6), wall_z - 0.05)
		_box(Vector3(0.22, 0.12, 0.12), hp, Color(1.0, 0.5, 0.32), false)
	_box(Vector3(10, 0.3, 4), Vector3(0, 9.15, wall_z + 2.2), Color(0.5, 0.46, 0.42))
	# pillars + a low arch for camera collision
	for x in [-5.0, 5.0]:
		_box(Vector3(0.8, 4, 0.8), Vector3(x, 2, -2), Color(0.85, 0.8, 0.72))
	_box(Vector3(10.8, 0.6, 0.8), Vector3(0, 4.3, -2), Color(0.85, 0.8, 0.72))
	# hunting range: archery target on a stand + tall grass rows
	_cyl(0.06, 1.4, target_pos + Vector3(0, -0.75, 0.1), Color(0.35, 0.25, 0.16))
	var rings := [[0.75, Color(0.95, 0.95, 0.92)], [0.6, Color(0.1, 0.1, 0.12)], [0.45, Color(0.2, 0.5, 0.9)],
		[0.3, Color(0.9, 0.2, 0.2)], [0.15, Color(1.0, 0.85, 0.2)]]
	for i in rings.size():
		var ring := _cyl(rings[i][0], 0.1 + 0.01 * i, target_pos, rings[i][1])
		ring.rotation.x = PI / 2
	for i in 9:
		_cyl(0.05, 0.9, Vector3(-3.5 + i * 0.9, 0.45, -18), Color(0.6, 0.62, 0.3), 0.01)
	# trees
	for p in [Vector3(-12, 0, -10), Vector3(11, 0, -14), Vector3(-9, 0, 12), Vector3(14, 0, 6), Vector3(-16, 0, -24), Vector3(8, 0, -30)]:
		_cyl(0.25, 2.4, p + Vector3(0, 1.2, 0), Color(0.36, 0.25, 0.17))
		_cyl(1.9, 4.2, p + Vector3(0, 4.3, 0), Color(0.22, 0.42, 0.28), 0.05)
	# bench
	_box(Vector3(1.8, 0.08, 0.5), bench_pos + Vector3(0, 0.45, 0), Color(0.55, 0.36, 0.22), false)
	_box(Vector3(1.8, 0.5, 0.08), bench_pos + Vector3(0, 0.7, 0.24), Color(0.55, 0.36, 0.22), false)
	# NPC to talk to + a prefect with a Bully-style yellow sight cone (stealth readability)
	npc = _person(Vector3(2.2, 0, -1.2), PI * 1.25, Color(0.3, 0.55, 0.75), Color(0.95, 0.85, 0.3))
	prefect = _person(Vector3(9, 0, -9), PI * 0.25, Color(0.15, 0.2, 0.4), Color(0.85, 0.75, 0.3))
	var cone := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.01
	cm.bottom_radius = 3.2
	cm.height = 7.0
	cm.radial_segments = 24
	cone.mesh = cm
	var cmat := StandardMaterial3D.new()
	cmat.albedo_color = Color(1.0, 0.85, 0.2, 0.22)
	cmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	cone.material_override = cmat
	cone.rotation.x = -PI / 2
	cone.position = Vector3(0, 1.5, -3.5)
	cone.scale = Vector3(1, 1, 0.2)
	prefect.add_child(cone)

# ------------------------------------------------------------------ verify tour
func _wait(sec: float) -> void:
	var n := int(sec * Engine.physics_ticks_per_second)
	for i in n:
		await get_tree().physics_frame

func _shot(dir: String, name: String, out: Dictionary) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var p := dir.path_join("camrig_%s.png" % name)
	img.save_png(p)
	out[name] = {"path": p, "state": rig.get_state()}
	print("CAMRIG_SHOT ", name, " ", p)

func _tour(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	walker.scripted = true
	rig.use_builtin_input = false      # the tour drives the rig itself (no key polling over breath)
	var out := {}
	await _wait(0.5)
	# 1 over-the-shoulder (right), walking toward the range
	walker.global_position = Vector3(0, 0.05, 3)
	walker.model.rotation.y = 0.0
	rig.attach(walker, {"yaw": 0.15, "pitch": -0.18})
	walker.scripted_velocity = Vector3(0, 0, -1.5)
	await _wait(1.2)
	walker.scripted_velocity = Vector3.ZERO
	await _wait(0.8)
	await _shot(dir, "ots_right", out)
	# 2 shoulder swap
	rig.swap_shoulder()
	await _wait(1.0)
	await _shot(dir, "ots_left", out)
	rig.swap_shoulder()
	# 3 first person with body (look down at your feet a bit)
	walker.global_position = Vector3(0.5, 0.05, 1.0)
	rig.set_mode(CamRigModes.FIRST_PERSON)
	rig.pitch = -1.0
	rig.yaw = 0.0
	walker.model.rotation.y = 0.0
	await _wait(1.0)
	await _shot(dir, "first_person_body", out)
	# 4 climb: on the wall at 3 m, camera pulls back and frames the holds above
	rig.set_mode(CamRigModes.OTS)
	walker.global_position = Vector3(0.6, 3.0, wall_z - 0.36)
	walker.start_climb(Vector3(0, 0, -1))
	walker.stamina = 0.62
	rig.yaw = PI + 0.5
	rig.pitch = -0.1
	walker.scripted_velocity = Vector3(0, 0.6, 0)
	await _wait(0.2)
	walker.scripted_velocity = Vector3.ZERO
	await _wait(2.4)
	await _shot(dir, "climb", out)
	walker.stop_climb()
	walker.climbing = false
	await _wait(0.3)
	# 5 aim / hunt: 4x on the archery target, holding breath
	walker.global_position = Vector3(0.9, 0.05, 0)
	await _wait(0.4)
	rig.aim_magnification = 4.0
	rig.set_aiming(true)
	rig.look_at_point(target_pos)
	rig.want_breath = true
	await _wait(1.4)
	await _shot(dir, "aim_hunt", out)
	rig.set_breath_hold(false)
	rig.set_aiming(false)
	rig.aim_magnification = 2.0
	await _wait(0.6)
	# 6 dialogue two-shot with the NPC
	walker.global_position = Vector3(1.3, 0.05, -0.2)
	var face := npc.global_position - walker.global_position
	walker.model.rotation.y = atan2(-face.x, -face.z)
	rig.yaw = atan2(-face.x, -face.z)
	await _wait(0.4)
	rig.frame_dialogue(npc.global_position + Vector3.UP * 0.0, {"distance": 2.1, "side_offset": 0.8, "fov": 46.0})
	await _wait(1.8)
	await _shot(dir, "dialogue", out)
	rig.release_framing()
	await _wait(0.8)
	# 7 crouch / sneak near the prefect's sight cone
	walker.global_position = Vector3(4.5, 0.05, -6.0)
	walker.crouch = true
	rig.yaw = 0.9
	rig.pitch = -0.32
	await _wait(1.4)
	await _shot(dir, "sneak_prefect", out)
	walker.crouch = false
	print("CAMRIG_SHOTS ", JSON.stringify(out))
	get_tree().quit(0)
