## Scratch capture (not shipped): Dec 10 academy proofs.
##   xvfb-run -a godot --rendering-driver vulkan --rendering-method forward_plus --path . -s wk_academy_shot.gd -- <shot> <out.png> [academy 1/0]
## shots: lineup | backroom[:preset] | vram_town | vram_nook
extends SceneTree
func _initialize() -> void:
	create_timer(400.0).timeout.connect(quit)
	_run.call_deferred()

func _save(out: String, frames := 16) -> void:
	for k in frames: await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(out)

func _stats(tag: String) -> void:
	print("STATS %s vmem_MB=%.1f tex_MB=%.1f buf_MB=%.1f prims=%d draws=%d" % [tag, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])

func _seat(path: String, pos: Vector3, yaw: float, parent: Node3D, t := -1.0) -> Node3D:
	var c: Node3D = (load(path) as PackedScene).instantiate(); parent.add_child(c)
	c.position = pos; c.rotation.y = yaw
	var ap := c.find_children("*", "AnimationPlayer", true, false)
	if ap.size() > 0:
		var p := ap[0] as AnimationPlayer
		var names := p.get_animation_list()
		if names.size() > 0:
			p.play(names[0]); var L := p.get_animation(names[0]).length
			p.seek(L - 0.01 if t < 0.0 else t, true); p.pause()
			print("ANIM %s %s len=%.2f" % [path.get_file(), names[0], L])
	return c

func _lineup(out: String) -> void:
	var w := Node3D.new(); root.add_child(w)
	var lit = load("res://world_kit/scripts/world_lighting.gd").new(); w.add_child(lit); lit.mood = 1
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(80, 80); ground.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.24, 0.22, 0.2); gm.roughness = 0.9; ground.material_override = gm; w.add_child(ground)
	var xs := {"tv_news_monitor": -4.7, "arcade_cabinet_spy": -2.4, "backroom_booth_lamp": 0.8}
	for id in xs:
		var n: Node3D = (load("res://world_kit/props/%s.glb" % id) as PackedScene).instantiate(); w.add_child(n); n.position = Vector3(xs[id], 0, 0)
		WKAcademySetpiece.dress_screens(n)
		if id == "backroom_booth_lamp": WKAcademySetpiece.add_booth_light(n, 4.0)
		if id == "tv_news_monitor":
			n.position = Vector3(xs[id], 0.7, -0.2)
			var stand := MeshInstance3D.new(); var sb := BoxMesh.new(); sb.size = Vector3(1.5, 0.7, 0.5); stand.mesh = sb
			var sm := StandardMaterial3D.new(); sm.albedo_texture = load("res://world_kit/textures/academy/walnut_wood.png"); sm.roughness = 0.45; sm.uv1_triplanar = true
			stand.material_override = sm; stand.position = Vector3(xs[id], 0.35, -0.2); w.add_child(stand)
	for v in 3:
		var t: Node3D = (load("res://world_kit/props/origin_locker_trunk.glb") as PackedScene).instantiate(); w.add_child(t)
		t.position = Vector3(3.4 + v * 1.2, 0, 0.6); t.rotation.y = 0.0
		WKAcademySetpiece.set_origin_variant(t, v)
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true; cam.fov = 42
	cam.global_position = Vector3(0.55, 2.2, 9.2); cam.look_at(Vector3(0.55, 1.0, 0), Vector3.UP)
	await _save(out)
	_stats("lineup"); quit()

func _world(academy: bool) -> Node3D:
	var w: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	w.set("use_academy_kit", academy); root.add_child(w)
	for i in 4: await process_frame
	return w

func _backroom(out: String, preset: String, academy: bool) -> void:
	var w := await _world(academy)
	var lit = w.get_node("WorldLighting"); lit.mood = 2; lit.apply()
	var cam: Camera3D = w.get_node("Camera"); cam.set_script(null)
	if academy:
		var ac = w.get_node("AcademySetpiece"); var nook: Node3D = ac.get_node("BackroomNook")
		var bp: Vector3 = nook.get_node("backroom_booth_lamp").position
		_seat("res://chars/jules_sit_flop.glb", bp + Vector3(-1.02, 0.0, 0.0), PI * 0.5, nook)
		_seat("res://chars/mara_sit_flop.glb", bp + Vector3(1.02, 0.0, 0.0), -PI * 0.5, nook)
		var rig = ac.rig; rig.set("sway_amount", 0.0)
		if preset == "all":
			for p in ["over_shoulder_a", "over_shoulder_b", "doorway_reveal", "table_two_shot"]:
				rig.play_shot(StringName(p), nook.get_node("SpeakerA"), nook.get_node("SpeakerB"), 0.0)
				if p == "doorway_reveal":
					for k in 30: await process_frame
				await _save(out.replace(".png", "_%s.png" % p), 20)
				_stats("backroom_%s" % p)
			quit(); return
		rig.play_shot(StringName(preset), nook.get_node("SpeakerA"), nook.get_node("SpeakerB"), 0.0)
	else:
		cam.global_position = Vector3(50.2, 1.24, 144.9); cam.look_at(Vector3(50.2, 1.12, 142.4), Vector3.UP)
	await _save(out, 24)
	_stats("backroom_%s academy=%s" % [preset, academy]); quit()

func _vram(out: String, where: String, academy: bool) -> void:
	var w := await _world(academy)
	var lit = w.get_node("WorldLighting"); lit.mood = 2; lit.apply()
	var cam: Camera3D = w.get_node("Camera"); cam.set_script(null); cam.fov = 62
	if where == "cafetv": cam.fov = 50; cam.global_position = Vector3(57.4, 1.75, 131.2); cam.look_at(Vector3(60.9, 1.75, 133.9), Vector3.UP)
	elif where == "town": cam.global_position = Vector3(57.0, 1.7, 118.0); cam.look_at(Vector3(58.5, 1.5, 150.0), Vector3.UP)
	else: cam.global_position = Vector3(50.2, 1.4, 146.6); cam.look_at(Vector3(50.2, 1.1, 140.0), Vector3.UP)
	await _save(out, 20)
	_stats("vram_%s academy=%s" % [where, academy]); quit()

func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var shot := a[0] if a.size() > 0 else "lineup"
	var out := a[1] if a.size() > 1 else "/tmp/acad_%s.png" % shot
	var academy := not (a.size() > 2 and a[2] == "0")
	if shot == "lineup": await _lineup(out)
	elif shot.begins_with("backroom"):
		var p := shot.split(":"); await _backroom(out, p[1] if p.size() > 1 else "table_two_shot", academy)
	elif shot.begins_with("vram_"): await _vram(out, shot.substr(5), academy)
