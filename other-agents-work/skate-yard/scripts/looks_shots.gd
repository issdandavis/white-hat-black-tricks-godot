class_name LooksShots
extends RefCounted
## Looks pass: repeatable stills + frame times at six fixed spots, same time of day (16:30).
##   godot --path . --resolution 1920x1080 res://scenes/main.tscn -- --shots_looks --looks_tag=before --quality=high --no-soft-caps
##   ... --shots_looks --looks_tag=before_medium --quality=medium --looks_times_only
## Writes <repo>/renders/looks_pass/<tag>/NN_<spot>.png and times.json (mean/p95 ms over 90 frames per spot).
## Driver: tools/looks_pass/run_shots.sh

const TIME := 16.0 * 60.0 + 30.0
const FRAMES := 90

static func out_dir() -> String:
	var tag := V8Demo._arg("--looks_tag=", "before")
	var root: String
	if OS.has_feature("editor"):
		root = ProjectSettings.globalize_path("res://").path_join("../renders/looks_pass")
	else:
		# exported build: write next to the exe so Issac can find times_*.json
		root = OS.get_executable_path().get_base_dir().path_join("looks_pass")
	var d := root.simplify_path().path_join(tag)
	DirAccess.make_dir_recursive_absolute(d)
	return d

static func _g(x: float, z: float, up := 0.0) -> Vector3:
	return Vector3(x, TownData.ground_y(x, z) + up, z)

## [name, setup Callable(main) -> [cam_pos, look_at, fov]]
static func spots() -> Array:
	return [
		["cafe_row_bus_stop", func(m: Node) -> Array:
			m.player.stand_up(Vector3(-11.0, 0.1, 3.4))
			m.player.model.rotation.y = -PI * 0.5
			return [Vector3(-3.5, 2.0, 9.5), Vector3(-13.0, 1.3, 1.8), 60.0]],
		["bedroom", func(m: Node) -> Array:
			var y := WorldBuilder.FLOOR_Y
			m.player.stand_up(Vector3(-1.2, y + 0.1, -9.6))
			m.player.model.rotation.y = PI * 0.75
			return [Vector3(4.2, y + 2.6, -4.6), Vector3(-2.6, y + 0.9, -11.0), 62.0]],
		["quad", func(m: Node) -> Array:
			m.player.stand_up(_g(88.0, -172.0, 0.1))
			m.player.model.rotation.y = 0.6
			return [_g(76.0, -160.0, 2.2), _g(92.0, -178.0, 1.2), 62.0]],
		["classroom", func(m: Node) -> Array:
			m.academy.enter("lab")
			var info: Dictionary = m.academy.rooms["lab"]
			var o: Vector3 = info["origin"]
			var seat: Vector3 = o + info["seats"][int(info["player_seat"])]
			var sp: Vector3 = o + info["spawn"]
			m.player.stand_up(seat + Vector3(0.6, 0.1, 0.6))
			var cam := sp + Vector3(0.0, 1.75, 0.6)
			return [cam, Vector3(seat.x, o.y + 1.0, seat.z - 2.5), 70.0]],
		["dive_lab", func(m: Node) -> Array:
			m.academy.exit_room()
			m.academy.enter("dive")
			var info: Dictionary = m.academy.rooms["dive"]
			var o: Vector3 = info["origin"]
			var rig: Vector3 = o + info["rigs"][0]
			var sp: Vector3 = o + info["spawn"]
			m.player.stand_up(rig + Vector3(0.9, 0.1, 0.9))
			return [sp + Vector3(0.0, 1.75, 0.6), Vector3(rig.x, o.y + 0.8, rig.z), 70.0]],
		["cedar_ridge", func(m: Node) -> Array:
			m.academy.exit_room()
			m.player.stand_up(_g(204.0, -18.0, 0.1))
			m.player.model.rotation.y = 2.4
			return [_g(194.0, -8.0, 2.2), _g(226.0, -38.0, 3.0), 62.0]],
	]

static func _ms(main: Node, n := 40) -> float:
	for i in 15:
		await main.get_tree().process_frame
	var t0 := Time.get_ticks_usec()
	for i in n:
		await main.get_tree().process_frame
	return snappedf((Time.get_ticks_usec() - t0) / 1000.0 / n, 0.1)

## --looks_ab: one spot, then switch features off one at a time (cumulative) and time each step.
static func ab(main: Node) -> void:
	main.clock.paused = true
	main.beats.mode = ""
	var view: Array = await spots()[0][1].call(main)
	main._set_time(TIME)
	main.player.set_physics_process(false)
	V8Demo.view(main, view[0], view[1], view[2])
	var vp: Viewport = main.get_viewport()
	var steps := [
		["all_on", func(): pass],
		["no_aniso", func():
			for u in PbrLib._users:
				if u[0] is StandardMaterial3D: u[0].texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS],
		["no_normals", func():
			for u in PbrLib._users:
				if u[0] is StandardMaterial3D: u[0].normal_enabled = false
				else: u[0].set_shader_parameter("normal_strength", 0.0)],
		["no_rough_tex", func():
			for u in PbrLib._users:
				if u[0] is StandardMaterial3D: u[0].roughness_texture = null],
		["no_ssao", func(): main.clock.env.ssao_enabled = false],
		["no_pbr_albedo", func():
			for u in PbrLib._users:
				if u[0] is StandardMaterial3D: u[0].albedo_texture = null],
	]
	for st in steps:
		st[1].call()
		var ms: float = await _ms(main)
		print("LOOKS_AB ", st[0], " ", ms, " draw ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " tex_mb ", snappedf(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1))
	print("LOOKS_AB_DONE")
	main.get_tree().quit()

static func run(main: Node) -> void:
	if V8Demo._has("--looks_ab"):
		await ab(main)
		return
	var times_only := V8Demo._has("--looks_times_only")
	var only := V8Demo._arg("--looks_only=", "")     # comma list of spot names (quick checks)
	var dir := out_dir()
	main.clock.paused = true
	main.beats.mode = ""
	for i in 30:
		await main.get_tree().process_frame
	var res := {"quality": main.clock.quality, "time": "16:30", "soft_caps": DayNight.software_gpu(),
		"adapter": RenderingServer.get_video_adapter_name(), "size": [main.get_viewport().get_visible_rect().size.x, main.get_viewport().get_visible_rect().size.y], "spots": {}}
	var k := 0
	for s in spots():
		k += 1
		if only != "" and not (s[0] in only.split(",")):
			continue
		var view: Array = await s[1].call(main)
		main._set_time(float(V8Demo._arg("--looks_min=", str(TIME))))
		main.player.set_physics_process(false)
		V8Demo.view(main, view[0], view[1], view[2])
		for i in int(V8Demo._arg("--looks_warm=", "45")):
			await main.get_tree().process_frame
		var ft: Array = []
		var last := Time.get_ticks_usec()
		for i in int(V8Demo._arg("--looks_frames=", str(FRAMES))):
			await main.get_tree().process_frame
			var now := Time.get_ticks_usec()
			ft.append((now - last) / 1000.0)
			last = now
		ft.sort()
		var mean := 0.0
		for x in ft:
			mean += x
		mean /= ft.size()
		var row := {"mean_ms": snappedf(mean, 0.1), "p95_ms": snappedf(ft[int(ft.size() * 0.95)], 0.1),
			"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			"vram_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 0.1),
			"tex_mb": snappedf(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1)}
		if not times_only:
			var p := dir.path_join("%02d_%s.png" % [k, s[0]])
			main.get_viewport().get_texture().get_image().save_png(p)
			row["png"] = p
		res["spots"][s[0]] = row
		print("LOOKS_SPOT ", s[0], " ", JSON.stringify(row))
		main.player.set_physics_process(true)
	var tp := dir.path_join("times_%s.json" % main.clock.quality)
	if only != "" and FileAccess.file_exists(tp):
		var prev = JSON.parse_string(FileAccess.get_file_as_string(tp))
		if typeof(prev) == TYPE_DICTIONARY and prev.has("spots"):
			for key in prev["spots"]:
				if not res["spots"].has(key):
					res["spots"][key] = prev["spots"][key]
	var f := FileAccess.open(tp, FileAccess.WRITE)
	f.store_string(JSON.stringify(res, "  ", true))
	f.close()
	print("LOOKS_SHOTS_DONE ", dir)
	main.get_tree().quit()
