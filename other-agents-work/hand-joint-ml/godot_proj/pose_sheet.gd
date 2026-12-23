extends Node3D

const OUT := "res://renders/"
var cam: Camera3D
var chars := {}
var libs := {}
var report := {}

func _ready() -> void:
	_env()
	cam = Camera3D.new()
	cam.fov = 30.0
	cam.near = 0.01
	add_child(cam)
	cam.current = true
	for c in ["jules", "mara"]:
		var ps: PackedScene = load("res://assets/%s.glb" % c)
		var root := ps.instantiate() as Node3D
		add_child(root)
		chars[c] = root
		var lib := HandPoseLibrary.new()
		lib.load_library("res://pose_library_%s.json" % c)
		libs[c] = lib
	call_deferred("_run")

func _env() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.30, 0.32, 0.36)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.95, 0.92, 0.88)
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 0.95
	we.environment = env
	add_child(we)
	var key := DirectionalLight3D.new()
	key.light_color = Color(1.0, 0.95, 0.88)
	key.light_energy = 1.2
	key.shadow_enabled = true
	add_child(key)
	key.look_at_from_position(Vector3(1, 2, 1), Vector3.ZERO, Vector3.UP)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.80, 0.88, 1.0)
	fill.light_energy = 0.45
	add_child(fill)
	fill.look_at_from_position(Vector3(-1, 0.5, -1), Vector3.ZERO, Vector3.UP)

func _reset(skel: Skeleton3D) -> void:
	for i in skel.get_bone_count():
		skel.reset_bone_pose(i)

func _bw(skel: Skeleton3D, b: String) -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(skel.find_bone(b)).origin

func _snap(fn: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT + fn))

func _frame_hand(skel: Skeleton3D, side: String, view: String) -> void:
	var wrist := _bw(skel, "hand_" + side)
	var mid := _bw(skel, "middle_01_" + side)
	var tip := _bw(skel, "middle_03_" + side)
	var idx := _bw(skel, "index_01_" + side)
	var pky := _bw(skel, "pinky_01_" + side)
	var th := _bw(skel, "thumb_02_" + side)
	var y := (mid - wrist).normalized()
	var x := idx - pky
	x = (x - x.dot(y) * y).normalized()
	var z := x.cross(y).normalized()
	if (th - wrist).dot(z) < 0.0:
		z = -z
	var center := (wrist + tip) * 0.5 + y * 0.005
	var d := 0.30
	var pos := center
	var up := y
	match view:
		"palm":
			pos = center + z * d
		"dorsal":
			pos = center - z * d
		"side":
			pos = center - x * d * 1.05
		"tip":
			pos = center + y * d * 0.9 + z * d * 0.35
			up = z
	cam.look_at_from_position(pos, center, up)

func _run() -> void:
	var plist := ["rig_rest", "ml_relaxed", "ml_typing", "ml_phone", "ml_open_palm", "ml_fist", "ml_wave",
		"ml_relaxed_video", "ml_typing_video", "ml_phone_video", "ml_open_palm_video", "ml_fist_video", "ml_wave_video",
		"preset_relaxed", "preset_typing", "preset_phone", "preset_gesture", "preset_grip", "preset_wave"]
	for c in ["jules", "mara"]:
		for k in chars.keys():
			chars[k].visible = (k == c)
		var root: Node3D = chars[c]
		root.position = Vector3.ZERO
		root.rotation = Vector3.ZERO
		var skel := HandPoseLibrary.find_skeleton(root)
		var ap := _find_ap(root)
		if ap:
			ap.active = false
		report[c] = {"bones": skel.get_bone_count(), "applied": {}}
		for p in plist:
			_reset(skel)
			var n: int = libs[c].apply_pose(skel, p)
			report[c]["applied"][p] = n
			for view in ["palm", "side", "dorsal"]:
				_frame_hand(skel, "r", view)
				await _snap("%s_%s_%s.png" % [c, p, view])
			if p.begins_with("ml_") and not p.ends_with("_video"):
				_frame_hand(skel, "l", "palm")
				await _snap("%s_%s_palm_left.png" % [c, p])
	var f := FileAccess.open("res://render_report.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	print("REPORT ", JSON.stringify(report))
	get_tree().quit()

func _find_ap(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var a := _find_ap(c)
		if a:
			return a
	return null
