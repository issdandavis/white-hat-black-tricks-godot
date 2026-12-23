extends Node3D
## Embodied body demo (MIT, original).
## Physics engine: whatever the project sets; policies come from policies/<engine>/.
## Args (after --):
##   --shots=DIR            run each clip, save frames DIR/<clip>_NNN.png, print EMB_SHOTS {...} and quit
##   --clips=crawl:quadruped,roll:supine   policy:pose[:push_at_s:push_Ns] (policies/<engine>/<policy>.json;
##                          policy "none" = hold the pose with the joint servos only, frames saved as still_NNN.png)
##   --show-tendons         draw the tendon web (Jolt) over the body, coloured by tension
##   --seconds=6 --every=12  clip length (s) and frame interval (physics ticks)
##   --ide-api [--port=0]   live mode: IDE API + body_* agent tools; every spawned agent character gets a visible body
## Without arguments: one body crawls in a loop (resets every 10 s) with a follow camera.

var cam: Camera3D
var follow: EmbodiedBody
var args := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=", true, 1)
			args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_world()
	if args.has("shots"):
		await _shots(str(args["shots"]))
		get_tree().quit(0)
	elif args.has("ide-api"):
		_live_api()
	else:
		follow = _body(Vector3.ZERO, 0)
		_run_clip(follow, "crawl", "quadruped")


func _world() -> void:
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.11, 0.13, 0.17)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.55, 0.58, 0.65)
	e.ambient_light_energy = 0.6
	env.environment = e
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var g := StaticBody3D.new()
	g.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(200, 1, 200)
	cs.shape = bs
	cs.position.y = -0.5
	g.add_child(cs)
	var pm := PhysicsMaterial.new()
	pm.friction = 1.0
	g.physics_material_override = pm
	var mi := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(200, 200)
	mi.mesh = pl
	var m := StandardMaterial3D.new()
	m.albedo_texture = _grid_tex()
	m.uv1_scale = Vector3(200, 200, 1)     # 1 m tiles: distance is readable in every frame
	m.roughness = 0.9
	mi.material_override = m
	g.add_child(mi)
	add_child(g)
	cam = Camera3D.new()
	cam.fov = 55
	add_child(cam)


func _grid_tex() -> ImageTexture:
	var img := Image.create(64, 64, false, Image.FORMAT_RGB8)
	img.fill(Color(0.34, 0.37, 0.42))
	for k in 64:
		for w in 2:
			img.set_pixel(k, w, Color(0.75, 0.78, 0.82))
			img.set_pixel(w, k, Color(0.75, 0.78, 0.82))
	return ImageTexture.create_from_image(img)


func _body(at: Vector3, group: int) -> EmbodiedBody:
	var b := EmbodiedBody.new()
	b.build_on_ready = false
	b.visual = true
	b.group = group
	b.position = at
	add_child(b)
	return b


func _policy(name: String) -> EmbodiedPolicy:
	# trained per physics engine: policies/<jolt|godotphysics>/<name>.json
	for p in ["res://addons/embodied_body/policies/%s/%s.json" % [EmbodiedBodySpec.engine_key(), name],
			"res://addons/embodied_body/policies/%s.json" % name]:
		if FileAccess.file_exists(p):
			return EmbodiedPolicy.load_json(p)
	return null


func _run_clip(b: EmbodiedBody, pol: String, pose: String) -> void:
	b.reset(pose)
	var p := _policy(pol)
	b.set_policy(p, p != null)


func _physics_process(_d: float) -> void:
	if follow == null or follow.parts.is_empty():
		return
	var c := follow.parts[0].global_position
	cam.global_position = c + Vector3(3.2, 1.4, 0.6)
	cam.look_at(c + Vector3(0, -0.2, 0), Vector3.UP)
	if not args.has("shots") and not args.has("ide-api") and follow.control_time() > 10.0:
		_run_clip(follow, "crawl", "quadruped")


func _shots(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var clips := str(args.get("clips", "crawl:quadruped,roll:supine")).split(",")
	var secs := float(args.get("seconds", "6"))
	var every := int(args.get("every", "12"))
	var out := {}
	for clip in clips:
		var pp := clip.split(":")
		if follow != null:
			follow.queue_free()
		follow = _body(Vector3.ZERO, 0)
		follow.show_tendons = args.has("show-tendons")
		await get_tree().process_frame
		_run_clip(follow, pp[0], pp[1] if pp.size() > 1 else "stand")
		var label := "still" if pp[0] == "none" else pp[0]
		var push_tick := int(float(pp[2]) * Engine.physics_ticks_per_second) if pp.size() > 3 else -1
		var push_ns := float(pp[3]) if pp.size() > 3 else 0.0
		var frames: Array = []
		var start := follow.parts[0].global_position
		var n := int(secs * Engine.physics_ticks_per_second)
		for t in n:
			await get_tree().physics_frame
			if t == push_tick:      # a sideways shove on the chest, as in diag_stand2 / training
				follow.parts[EmbodiedBodySpec.part_index("torso")].apply_central_impulse(Vector3(push_ns, 0, 0))
			if t % every == 0:
				await RenderingServer.frame_post_draw
				var img := get_viewport().get_texture().get_image()
				var f := dir.path_join("%s_%03d.png" % [label, frames.size()])
				img.save_png(f)
				frames.append(f)
		var tel: Dictionary = follow.get_telemetry()
		var end := follow.parts[0].global_position
		out[label] = {"frames": frames, "policy_loaded": follow.policy != null, "seconds": secs, "push_Ns": push_ns,
			"head_y": follow.parts[EmbodiedBodySpec.part_index("head")].global_position.y,
			"forward_m": end.z - start.z, "moved_m": Vector2(end.x - start.x, end.z - start.z).length(),
			"fallen": tel.get("fallen", false)}
	print("EMB_SHOTS ", JSON.stringify(out))


func _live_api() -> void:
	var ide := IngameIde.new()
	add_child(ide)
	await get_tree().process_frame
	var api := IdeApiServer.new()
	add_child(api)
	ide.api = api
	api.presence = ide.presence
	var bapi := EmbodiedBodyApi.new()
	bapi.load_policies("res://addons/embodied_body/policies")
	var count := [0]
	bapi.spawner = func(_cid: String) -> EmbodiedBody:
		var b := _body(Vector3(count[0] * 4.0, 0, 0), count[0] % 30)
		count[0] += 1
		b.reset("stand")
		if follow == null:
			follow = b
		return b
	api.extensions.append(bapi)
	api.start(ide.core, {"port": int(args.get("port", "0")), "session_path": "user://embodied_demo/api_session.json"})
