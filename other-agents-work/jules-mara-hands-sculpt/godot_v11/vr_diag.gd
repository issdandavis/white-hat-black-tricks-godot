extends Node3D

const OUT_DIR := "res://renders_diag/"

var jules_root: Node3D
var mara_root: Node3D
var jules_anim: JulesMaraAnimPlayer
var mara_anim: JulesMaraAnimPlayer
var cam: Camera3D
var stage_props: Node3D

func _ready() -> void:
	_setup_environment_and_lights()
	_setup_stage()

	cam = Camera3D.new()
	cam.fov = 38.0
	add_child(cam)
	cam.current = true

	var jules_scene: PackedScene = load("res://assets/jules.glb")
	var mara_scene: PackedScene = load("res://assets/mara.glb")
	jules_root = jules_scene.instantiate() as Node3D
	mara_root = mara_scene.instantiate() as Node3D
	add_child(jules_root)
	add_child(mara_root)

	jules_anim = JulesMaraAnimPlayer.new()
	mara_anim = JulesMaraAnimPlayer.new()
	var jrep := jules_anim.attach_to_character(jules_root, "res://assets/jules_tasks_cutscenes_v10.glb", "tasks_cutscenes")
	var mrep := mara_anim.attach_to_character(mara_root, "res://assets/mara_tasks_cutscenes_v10.glb", "tasks_cutscenes")
	print("VERIFY_JULES: ", JSON.stringify(jrep))
	print("VERIFY_MARA: ", JSON.stringify(mrep))
	var f := FileAccess.open("res://verify_report.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"jules": jrep, "mara": mrep}, "  "))
		f.close()

	call_deferred("_run_renders")

func _setup_environment_and_lights() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.28, 0.30, 0.34)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.95, 0.92, 0.88)
	env.ambient_light_energy = 0.36
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 0.90
	we.environment = env
	add_child(we)

	# Warm 3-point studio/interior lighting
	var key := DirectionalLight3D.new()
	key.light_color = Color(1.0, 0.95, 0.88)
	key.light_energy = 1.12
	key.shadow_enabled = true
	key.shadow_bias = 0.03
	key.rotation_degrees = Vector3(-34, -32, 0)
	add_child(key)

	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.80, 0.88, 1.0)
	fill.light_energy = 0.40
	fill.rotation_degrees = Vector3(-15, 55, 0)
	add_child(fill)

	var rim := DirectionalLight3D.new()
	rim.light_color = Color(1.0, 0.92, 0.82)
	rim.light_energy = 0.38
	rim.rotation_degrees = Vector3(-25, 165, 0)
	add_child(rim)

func _make_box(sz: Vector3, pos: Vector3, col: Color, rough: float = 0.82) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = sz
	mi.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.roughness = rough
	mi.material_override = mat
	mi.position = pos
	return mi

func _setup_stage() -> void:
	stage_props = Node3D.new()
	add_child(stage_props)
	# Floor & warm studio back wall with posters (matching hero framing)
	stage_props.add_child(_make_box(Vector3(10, 0.1, 10), Vector3(0, -0.05, 0), Color(0.46, 0.36, 0.28), 0.88))
	stage_props.add_child(_make_box(Vector3(10, 4.5, 0.1), Vector3(0, 2.25, -1.6), Color(0.36, 0.39, 0.44), 0.92))
	stage_props.add_child(_make_box(Vector3(1.5, 0.95, 0.03), Vector3(-0.25, 2.0, -1.53), Color(0.68, 0.48, 0.28), 0.85))
	stage_props.add_child(_make_box(Vector3(0.85, 0.95, 0.03), Vector3(1.15, 2.0, -1.53), Color(0.30, 0.56, 0.62), 0.85))

	# Wooden table
	var tx := 0.05
	var tz := 0.18
	stage_props.add_child(_make_box(Vector3(1.55, 0.06, 0.78), Vector3(tx, 0.75, tz), Color(0.56, 0.38, 0.24), 0.75))
	for sx in [-0.68, 0.68]:
		for sz in [-0.30, 0.30]:
			stage_props.add_child(_make_box(Vector3(0.06, 0.72, 0.06), Vector3(tx + sx, 0.36, tz + sz), Color(0.22, 0.23, 0.26), 0.6))
	# Laptop
	stage_props.add_child(_make_box(Vector3(0.38, 0.02, 0.26), Vector3(tx, 0.79, tz + 0.02), Color(0.16, 0.17, 0.19), 0.45))
	var screen := _make_box(Vector3(0.38, 0.24, 0.015), Vector3(tx, 0.91, tz - 0.11), Color(0.14, 0.15, 0.18), 0.4)
	screen.rotation_degrees.x = -12
	stage_props.add_child(screen)
	var disp := _make_box(Vector3(0.35, 0.21, 0.018), Vector3(tx, 0.91, tz - 0.106), Color(0.70, 0.90, 0.96), 0.2)
	disp.rotation_degrees.x = -12
	stage_props.add_child(disp)
	# Mugs/props
	stage_props.add_child(_make_box(Vector3(0.09, 0.13, 0.09), Vector3(tx - 0.36, 0.845, tz + 0.08), Color(0.88, 0.84, 0.78), 0.5))
	stage_props.add_child(_make_box(Vector3(0.09, 0.13, 0.09), Vector3(tx + 0.38, 0.845, tz + 0.08), Color(0.86, 0.44, 0.32), 0.5))

	# Mara's chair
	var cx := 0.92
	var cz := -0.05
	stage_props.add_child(_make_box(Vector3(0.48, 0.05, 0.46), Vector3(cx, 0.45, cz), Color(0.54, 0.38, 0.24), 0.78))
	stage_props.add_child(_make_box(Vector3(0.48, 0.56, 0.05), Vector3(cx, 0.75, cz - 0.21), Color(0.54, 0.38, 0.24), 0.78))
	for sx in [-0.20, 0.20]:
		for sz in [-0.19, 0.19]:
			stage_props.add_child(_make_box(Vector3(0.05, 0.44, 0.05), Vector3(cx + sx, 0.22, cz + sz), Color(0.22, 0.23, 0.26), 0.6))

func _get_bone_world_pos(skel: Skeleton3D, bname: String) -> Vector3:
	var idx := skel.find_bone(bname)
	if idx < 0:
		return Vector3.ZERO
	return skel.global_transform * skel.get_bone_global_pose(idx).origin

func _snap(filename: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + filename))
	print("SAVED: ", filename)

func _run_renders() -> void:
	await _diag()
	# 1. CUTSCENE HERO SHOT (Jules standing left, Mara seated right)
	stage_props.visible = true
	jules_root.visible = true
	mara_root.visible = true
	jules_root.position = Vector3(-0.78, 0.0, -0.18)
	jules_root.rotation_degrees = Vector3(0, 22, 0)
	mara_root.position = Vector3(0.92, 0.02, -0.02)
	mara_root.rotation_degrees = Vector3(0, -28, 0)
	jules_anim.seek_pose("talk_excited_explain", 0.35)
	mara_anim.seek_pose("sit_talk_hangout", 0.40)
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.08, 1.38, 3.05), Vector3(0.06, 1.02, -0.05), Vector3.UP)
	await _snap("cutscene_hero.png")

	# Hide stage for clean studio close-ups
	stage_props.visible = false

	# 2. FACE CLOSE-UPS (Jules & Mara)
	jules_root.position = Vector3(0, 0, 0)
	jules_root.rotation_degrees = Vector3(0, 0, 0)
	mara_root.visible = false
	jules_anim.seek_pose("idle_casual", 0.25)
	await get_tree().process_frame
	var jhead := _get_bone_world_pos(jules_anim.skeleton, "head")
	cam.fov = 30.0
	cam.look_at_from_position(jhead + Vector3(0.08, 0.05, 0.62), jhead + Vector3(0.0, 0.03, 0.0), Vector3.UP)
	await _snap("face_jules.png")

	jules_root.visible = false
	mara_root.visible = true
	mara_root.position = Vector3(0, 0, 0)
	mara_root.rotation_degrees = Vector3(0, 0, 0)
	mara_anim.seek_pose("idle_casual", 0.25)
	await get_tree().process_frame
	var mhead := _get_bone_world_pos(mara_anim.skeleton, "head")
	cam.look_at_from_position(mhead + Vector3(-0.08, 0.04, 0.58), mhead + Vector3(0.0, 0.02, 0.0), Vector3.UP)
	await _snap("face_mara.png")

	# 3. HAND CLOSE-UPS (4 panels)
	cam.fov = 34.0
	# 3a. Jules talk_excited_explain right hand
	mara_root.visible = false
	jules_root.visible = true
	jules_anim.seek_pose("talk_excited_explain", 0.35)
	await get_tree().process_frame
	var jhr := _get_bone_world_pos(jules_anim.skeleton, "hand_r")
	cam.look_at_from_position(jhr + Vector3(-0.18, 0.14, 0.32), jhr + Vector3(0.02, -0.02, 0.03), Vector3.UP)
	await _snap("hand_1_jules_gesture.png")

	# 3b. Mara wave_greet right hand
	jules_root.visible = false
	mara_root.visible = true
	mara_anim.seek_pose("wave_greet", 0.45)
	await get_tree().process_frame
	var mhr := _get_bone_world_pos(mara_anim.skeleton, "hand_r")
	cam.look_at_from_position(mhr + Vector3(-0.08, 0.09, 0.40), mhr + Vector3(0.0, 0.07, 0.0), Vector3.UP)
	await _snap("hand_2_mara_wave.png")

	# 3c. Jules idle_casual relaxed right hand
	mara_root.visible = false
	jules_root.visible = true
	jules_anim.seek_pose("idle_casual", 0.25)
	await get_tree().process_frame
	var jhr2 := _get_bone_world_pos(jules_anim.skeleton, "hand_r")
	cam.look_at_from_position(jhr2 + Vector3(-0.22, 0.06, 0.28), jhr2 + Vector3(0.0, -0.04, 0.0), Vector3.UP)
	await _snap("hand_3_jules_relaxed.png")

	# 3d. Mara sit_talk_hangout left gesturing hand
	jules_root.visible = false
	mara_root.visible = true
	mara_anim.seek_pose("sit_talk_hangout", 0.40)
	await get_tree().process_frame
	var mhl := _get_bone_world_pos(mara_anim.skeleton, "hand_l")
	cam.look_at_from_position(mhl + Vector3(0.16, 0.12, 0.30), mhl + Vector3(-0.02, 0.0, 0.02), Vector3.UP)
	await _snap("hand_4_mara_curled.png")

	print("ALL_RENDERS_DONE")
	get_tree().quit(0)

func _mats(root):
	var out := []
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh
		for s in m.get_surface_count():
			var mat = m.surface_get_material(s)
			if mat and ("Skin" in mat.resource_name or "Nail" in mat.resource_name):
				out.append([mi, s, mat])
	return out

func _hand1() -> void:
	stage_props.visible = false
	mara_root.visible = false
	jules_root.visible = true
	jules_root.position = Vector3(0, 0, 0)
	jules_root.rotation_degrees = Vector3(0, 0, 0)
	jules_anim.seek_pose("talk_excited_explain", 0.35)
	await get_tree().process_frame
	var jhr := _get_bone_world_pos(jules_anim.skeleton, "hand_r")
	cam.fov = 34.0
	cam.look_at_from_position(jhr + Vector3(-0.18, 0.14, 0.32), jhr + Vector3(0.02, -0.02, 0.03), Vector3.UP)

func _diag() -> void:
	await _hand1()
	await _snap("d0_base.png")
	var saved := []
	for e in _mats(jules_root) + _mats(mara_root):
		saved.append([e[0], e[1], e[0].get_surface_override_material(e[1])])
		var nm := StandardMaterial3D.new()
		nm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var sm := ShaderMaterial.new()
		var sh := Shader.new()
		sh.code = "shader_type spatial; render_mode unshaded; void fragment(){ ALBEDO = NORMAL * 0.5 + 0.5; }"
		sm.shader = sh
		e[0].set_surface_override_material(e[1], sm)
	await _hand1()
	await _snap("d1_normals_viewspace.png")
	# world normal via no shading model: use diffuse only lambert
	for e in _mats(jules_root) + _mats(mara_root):
		var m2: StandardMaterial3D = e[2].duplicate()
		m2.normal_enabled = false
		m2.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT
		m2.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		e[0].set_surface_override_material(e[1], m2)
	await _hand1()
	await _snap("d2_nonormalmap_lambert.png")
	for e in _mats(jules_root) + _mats(mara_root):
		var m3: StandardMaterial3D = e[2].duplicate()
		m3.normal_enabled = false
		e[0].set_surface_override_material(e[1], m3)
	await _hand1()
	await _snap("d3_nonormalmap.png")
	for e in saved:
		e[0].set_surface_override_material(e[1], e[2])
	# wireframe
	get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
	await _hand1()
	await _snap("d4_wire.png")
	get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED
	for l in find_children("*", "DirectionalLight3D", true, false):
		l.shadow_enabled = false
	await _hand1()
	await _snap("d5_noshadow.png")
	for e in _mats(jules_root) + _mats(mara_root):
		var m4: StandardMaterial3D = e[2].duplicate()
		m4.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		e[0].set_surface_override_material(e[1], m4)
	await _hand1()
	await _snap("d6_unshaded_albedo.png")
	for e in saved:
		e[0].set_surface_override_material(e[1], e[2])
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	for l in find_children("*", "DirectionalLight3D", true, false):
		l.shadow_enabled = true
	await _hand1()
	await _snap("d7_nomsaa.png")
