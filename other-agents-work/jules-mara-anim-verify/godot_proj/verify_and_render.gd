extends Node3D

const AnimHelper = preload("res://scripts/jules_mara_anim_player.gd")

var cam: Camera3D
var env_node: WorldEnvironment
var props_root: Node3D
var jules_node: Node3D
var mara_node: Node3D
var jules_anim: AnimHelper
var mara_anim: AnimHelper

func _ready() -> void:
	_setup_lighting_and_env()
	props_root = Node3D.new()
	add_child(props_root)

	# Load real Jules & Mara hero rigs
	var jules_scene := load("res://assets/jules.glb") as PackedScene
	var mara_scene  := load("res://assets/mara.glb") as PackedScene
	jules_node = jules_scene.instantiate()
	mara_node  = mara_scene.instantiate()
	add_child(jules_node)
	add_child(mara_node)

	# Attach animation libraries & verify 100% bone match
	jules_anim = AnimHelper.new()
	mara_anim  = AnimHelper.new()
	var jr := jules_anim.attach_to_character(jules_node, "res://assets/jules_tasks_cutscenes.glb", "tasks_cutscenes")
	var mr := mara_anim.attach_to_character(mara_node, "res://assets/mara_tasks_cutscenes.glb", "tasks_cutscenes")

	print("VERIFY_JULES: ", JSON.stringify(jr))
	print("VERIFY_MARA:  ", JSON.stringify(mr))

	# Save native Godot .res AnimationLibrary files
	var j_err := jules_anim.save_library_res("res://assets/jules_tasks_cutscenes.res")
	var m_err := mara_anim.save_library_res("res://assets/mara_tasks_cutscenes.res")
	print("SAVE_RES: jules=%d mara=%d" % [j_err, m_err])

	# Verify loading back the .res files too
	var j_res_check := AnimHelper.new().attach_to_character(jules_node, "res://assets/jules_tasks_cutscenes.res", "tasks_cutscenes_res")
	var m_res_check := AnimHelper.new().attach_to_character(mara_node, "res://assets/mara_tasks_cutscenes.res", "tasks_cutscenes_res")
	print("VERIFY_RES_RELOAD: jules_ok=%s mara_ok=%s" % [str(j_res_check["ok"]), str(m_res_check["ok"])])

	# Run render sequence
	await _render_all_shots()
	await _render_hand_closeups()
	get_tree().quit(0)

func _setup_lighting_and_env() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.14, 0.16, 0.21, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.52, 0.56, 0.65, 1.0)
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	# Use AgX if available in Godot 4.7
	if "TONE_MAPPER_AGX" in Environment:
		env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.08
	env.ssao_enabled = true

	env_node = WorldEnvironment.new()
	env_node.environment = env
	add_child(env_node)

	# Warm golden-hour key light
	var key := DirectionalLight3D.new()
	key.light_color = Color(1.0, 0.93, 0.82)
	key.light_energy = 2.1
	key.shadow_enabled = true
	key.rotation_degrees = Vector3(-38, 32, 0)
	add_child(key)

	# Cool coastal fill light
	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.68, 0.82, 1.0)
	fill.light_energy = 0.75
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-22, -125, 0)
	add_child(fill)

	# Subtle warm rim light
	var rim := DirectionalLight3D.new()
	rim.light_color = Color(1.0, 0.84, 0.64)
	rim.light_energy = 0.65
	rim.shadow_enabled = false
	rim.rotation_degrees = Vector3(-18, 165, 0)
	add_child(rim)

	cam = Camera3D.new()
	cam.fov = 38.0
	cam.current = true
	add_child(cam)

func _make_box(size: Vector3, pos: Vector3, col: Color, rough: float = 0.75, metallic: float = 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.roughness = rough
	mat.metallic = metallic
	mi.material_override = mat
	mi.position = pos
	props_root.add_child(mi)
	return mi

func _clear_props() -> void:
	for c in props_root.get_children():
		c.queue_free()

func _add_studio_floor() -> void:
	_make_box(Vector3(12, 0.08, 12), Vector3(0, -0.04, 0), Color(0.24, 0.26, 0.30), 0.85)
	# Subtle backdrop wall
	_make_box(Vector3(12, 5.0, 0.1), Vector3(0, 2.4, -2.6), Color(0.18, 0.21, 0.26), 0.92)

func _add_chair(x: float, z: float, yaw_deg: float = 0.0) -> void:
	var ch := Node3D.new()
	ch.position = Vector3(x, 0, z)
	ch.rotation_degrees.y = yaw_deg
	props_root.add_child(ch)
	var wood := Color(0.36, 0.24, 0.16)
	var dark := Color(0.16, 0.17, 0.20)
	for spec in [
		[Vector3(0.48, 0.05, 0.46), Vector3(0, 0.45, -0.02), wood],
		[Vector3(0.46, 0.48, 0.05), Vector3(0, 0.70, -0.23), wood],
		[Vector3(0.045, 0.45, 0.045), Vector3(-0.20, 0.225, -0.20), dark],
		[Vector3(0.045, 0.45, 0.045), Vector3( 0.20, 0.225, -0.20), dark],
		[Vector3(0.045, 0.45, 0.045), Vector3(-0.20, 0.225,  0.18), dark],
		[Vector3(0.045, 0.45, 0.045), Vector3( 0.20, 0.225,  0.18), dark],
	]:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = spec[0]
		mi.mesh = bm
		var mat := StandardMaterial3D.new()
		mat.albedo_color = spec[2]
		mat.roughness = 0.65
		mi.material_override = mat
		mi.position = spec[1]
		ch.add_child(mi)

func _add_desk_with_laptop(x: float, z: float) -> void:
	# Desk tabletop & legs
	_make_box(Vector3(1.25, 0.05, 0.62), Vector3(x, 0.74, z), Color(0.44, 0.30, 0.19), 0.55)
	for lx in [-0.56, 0.56]:
		for lz in [-0.26, 0.26]:
			_make_box(Vector3(0.05, 0.74, 0.05), Vector3(x + lx, 0.37, z + lz), Color(0.18, 0.19, 0.22), 0.5, 0.4)
	# Laptop base + glowing CampusOS screen
	_make_box(Vector3(0.36, 0.018, 0.24), Vector3(x, 0.774, z - 0.06), Color(0.18, 0.20, 0.23), 0.35, 0.6)
	var screen := _make_box(Vector3(0.36, 0.23, 0.015), Vector3(x, 0.885, z + 0.07), Color(0.14, 0.16, 0.19), 0.35, 0.6)
	screen.rotation_degrees.x = -16.0
	var glow := _make_box(Vector3(0.33, 0.20, 0.005), Vector3(x, 0.885, z + 0.061), Color(0.18, 0.78, 0.92), 0.2)
	glow.rotation_degrees.x = -16.0
	var gmat := glow.material_override as StandardMaterial3D
	gmat.emission_enabled = true
	gmat.emission = Color(0.16, 0.72, 0.88)
	gmat.emission_energy_multiplier = 1.6

func _capture(path: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(path)
	print("SAVED_RENDER: ", path)

func _render_all_shots() -> void:
	# ---- 8 CONTACT-SHEET PANELS ----
	var panels := [
		["panel_01_jules_type",    "jules", "type_laptop_desk",     0.35, "desk",  Vector3(1.55, 1.38, 1.75), Vector3(0.0, 0.85, 0.12)],
		["panel_02_mara_phone",    "mara",  "check_phone_stand",    0.40, "floor", Vector3(0.85, 1.25, 1.95), Vector3(0.0, 0.95, 0.0)],
		["panel_03_jules_walk",    "jules", "walk_casual",          0.22, "floor", Vector3(1.65, 1.18, 2.25), Vector3(0.0, 0.96, 0.0)],
		["panel_04_mara_sit",      "mara",  "sit_chair_idle",       0.50, "chair", Vector3(1.30, 1.10, 1.65), Vector3(0.0, 0.78, 0.0)],
		["panel_05_jules_explain", "jules", "talk_excited_explain", 0.28, "floor", Vector3(1.05, 1.28, 2.35), Vector3(0.0, 1.02, 0.0)],
		["panel_06_mara_wave",     "mara",  "wave_greet",           0.45, "floor", Vector3(0.95, 1.28, 2.40), Vector3(0.0, 1.02, 0.0)],
		["panel_07_jules_laugh",   "jules", "laugh_shrug",          0.46, "floor", Vector3(1.05, 1.28, 2.35), Vector3(0.0, 1.02, 0.0)],
		["panel_08_mara_hangout",  "mara",  "lean_hangout_idle",    0.45, "floor", Vector3(0.90, 1.22, 2.00), Vector3(0.0, 0.95, 0.0)],
	]

	for p in panels:
		_clear_props()
		await get_tree().process_frame
		_add_studio_floor()

		var who: String = p[1]
		var clip: String = p[2]
		var t_norm: float = p[3]
		var prop_kind: String = p[4]

		jules_node.visible = (who == "jules")
		mara_node.visible  = (who == "mara")
		jules_node.position = Vector3.ZERO
		jules_node.rotation_degrees = Vector3.ZERO
		mara_node.position = Vector3.ZERO
		mara_node.rotation_degrees = Vector3.ZERO

		if prop_kind == "chair":
			_add_chair(0.0, -0.05, 0.0)
		elif prop_kind == "desk":
			_add_chair(0.0, -0.05, 0.0)
			_add_desk_with_laptop(0.0, 0.56)

		if who == "jules":
			jules_anim.seek_pose(clip, t_norm)
		else:
			mara_anim.seek_pose(clip, t_norm)

		cam.position = p[5]
		cam.look_at(p[6], Vector3.UP)
		await _capture("/workspace/jules-mara-anim-verify/renders/%s.png" % p[0])

	# ---- HERO 2-CHARACTER CUTSCENE SHOT ----
	_clear_props()
	await get_tree().process_frame

	# Warm Harbor State dorm / cafe corner
	_make_box(Vector3(10, 0.08, 10), Vector3(0, -0.04, 0), Color(0.32, 0.24, 0.17), 0.72) # warm wood floor
	_make_box(Vector3(8, 3.6, 0.12), Vector3(0, 1.8, -1.65), Color(0.24, 0.28, 0.34), 0.88) # slate blue-grey dorm wall
	_make_box(Vector3(0.12, 3.6, 6), Vector3(-2.6, 1.8, 0.5), Color(0.27, 0.25, 0.23), 0.88) # side wall
	# Warm corkboard & poster accents on back wall
	_make_box(Vector3(1.5, 0.95, 0.05), Vector3(-0.35, 1.85, -1.57), Color(0.54, 0.39, 0.24), 0.9)
	_make_box(Vector3(0.85, 1.15, 0.03), Vector3(1.15, 1.90, -1.57), Color(0.16, 0.44, 0.54), 0.65)
	# Cafe / dorm round-ish table between them with laptop & coffee mugs
	_make_box(Vector3(1.10, 0.05, 0.68), Vector3(0.0, 0.73, 0.15), Color(0.46, 0.31, 0.20), 0.55)
	for lx in [-0.46, 0.46]:
		for lz in [-0.26, 0.26]:
			_make_box(Vector3(0.045, 0.73, 0.045), Vector3(lx, 0.365, 0.15 + lz), Color(0.16, 0.17, 0.20), 0.5, 0.4)
	# Open CampusOS laptop on table
	_make_box(Vector3(0.36, 0.018, 0.24), Vector3(-0.08, 0.764, 0.12), Color(0.18, 0.20, 0.23), 0.35, 0.6)
	var ls := _make_box(Vector3(0.36, 0.23, 0.015), Vector3(-0.08, 0.875, -0.01), Color(0.15, 0.17, 0.20), 0.35, 0.6)
	ls.rotation_degrees.x = 16.0
	var lg := _make_box(Vector3(0.33, 0.20, 0.005), Vector3(-0.08, 0.875, 0.0), Color(0.20, 0.82, 0.94), 0.2)
	lg.rotation_degrees.x = 16.0
	(lg.material_override as StandardMaterial3D).emission_enabled = true
	(lg.material_override as StandardMaterial3D).emission = Color(0.18, 0.76, 0.92)
	(lg.material_override as StandardMaterial3D).emission_energy_multiplier = 1.8
	# Two coffee mugs
	_make_box(Vector3(0.08, 0.10, 0.08), Vector3(0.28, 0.805, 0.22), Color(0.84, 0.36, 0.22), 0.35)
	_make_box(Vector3(0.08, 0.10, 0.08), Vector3(-0.34, 0.805, 0.24), Color(0.90, 0.84, 0.72), 0.35)

	# Warm table lamp OmniLight
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(0.15, 1.55, 0.35)
	lamp.light_color = Color(1.0, 0.82, 0.58)
	lamp.light_energy = 1.8
	lamp.omni_range = 5.0
	props_root.add_child(lamp)

	# Position Jules (left, seated/talking or standing pitching) & Mara (right, seated listening/talking)
	_add_chair(0.72, -0.05, -52.0)

	jules_node.visible = true
	mara_node.visible  = true
	jules_node.position = Vector3(-0.74, 0.0, 0.02)
	jules_node.rotation_degrees = Vector3(0, 52, 0)
	mara_node.position  = Vector3(0.72, 0.0, -0.05)
	mara_node.rotation_degrees  = Vector3(0, -52, 0)

	jules_anim.seek_pose("talk_excited_explain", 0.28)
	mara_anim.seek_pose("sit_talk_hangout", 0.42)

	cam.fov = 34.0
	cam.position = Vector3(0.05, 1.38, 2.85)
	cam.look_at(Vector3(-0.02, 1.02, 0.0), Vector3.UP)
	await _capture("/workspace/jules-mara-anim-verify/renders/render_jules_mara_cutscene_hero.png")

func _bone_world(root: Node3D, bone: String) -> Vector3:
	var sk := JulesMaraAnimPlayer._find_node_of_type(root, "Skeleton3D") as Skeleton3D
	var i := sk.find_bone(bone)
	return sk.global_transform * sk.get_bone_global_pose(i).origin

func _render_hand_closeups() -> void:
	# Fixed, hand-framed cameras chosen so fingers, gaps and thumbs read clearly.
	var shots := [
		# name, who, clip, t, props, cam_pos, look_at
		["hands_01_jules_gesture", "jules", "talk_excited_explain", 0.28, "floor"],
		["hands_02_mara_wave",     "mara",  "wave_greet",           0.45, "floor"],
		["hands_03_jules_typing",  "jules", "type_laptop_desk",     0.35, "desk"],
		["hands_04_mara_phone",    "mara",  "check_phone_stand",    0.40, "floor"],
	]
	for sh in shots:
		_clear_props()
		await get_tree().process_frame
		_add_studio_floor()
		var who: String = sh[1]
		jules_node.visible = (who == "jules")
		mara_node.visible = (who == "mara")
		for n in [jules_node, mara_node]:
			n.position = Vector3.ZERO
			n.rotation_degrees = Vector3.ZERO
		if sh[4] == "desk":
			_add_chair(0.0, -0.05, 0.0)   # close-up: desk/laptop hidden so the typing hands are visible
		var node: Node3D = jules_node if who == "jules" else mara_node
		var anim = jules_anim if who == "jules" else mara_anim
		anim.seek_pose(sh[2], sh[3])
		await get_tree().process_frame
		var target: Vector3
		var view_dir: Vector3
		var dist: float
		match String(sh[0]):
			"hands_01_jules_gesture":
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.5)
				view_dir = Vector3(-0.35, 0.85, 0.55).normalized()   # from above / outside, looking down on the back of the hand
				dist = 0.40
			"hands_02_mara_wave":
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.45)
				view_dir = Vector3(-0.25, 0.15, 1.0).normalized()    # from the front, palm side
				dist = 0.42
			"hands_03_jules_typing":
				target = (_bone_world(node, "middle_01_l") + _bone_world(node, "middle_01_r")) * 0.5
				view_dir = Vector3(0.55, 0.85, -0.75).normalized()  # from behind/side of Jules, above, looking down at the keys
				dist = 0.70
			_:
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.4)
				view_dir = Vector3(-0.9, 0.45, 0.55).normalized()
				dist = 0.40
		cam.fov = 30.0
		cam.position = target + view_dir * dist
		cam.look_at(target, Vector3.UP)
		await _capture("/workspace/jules-mara-anim-verify/renders/%s.png" % sh[0])
	cam.fov = 38.0
