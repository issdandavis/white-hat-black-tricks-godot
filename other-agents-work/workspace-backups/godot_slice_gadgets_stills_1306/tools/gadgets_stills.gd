extends SceneTree
## Dec 16: stills of the Book Scanner gadget in Jules's bedroom -> renders/gadgets/*.png (rendered run, xvfb).
##   xvfb-run -a godot --path . --fixed-fps 60 -s res://tools/gadgets_stills.gd
var main: Node
var cam: Camera3D

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func shot(name: String) -> void:
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var dir := ProjectSettings.globalize_path("res://renders/gadgets")
	DirAccess.make_dir_recursive_absolute(dir)
	img.save_png(dir + "/" + name + ".png")
	print("STILL ", name, " ", img.get_size())

func look(from: Vector3, at: Vector3) -> void:
	cam.global_position = from
	cam.look_at(at, Vector3.UP)
	cam.make_current()

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.save_path = "user://gadgets_stills_save.json"
	change_scene_to_file("res://scenes/main.tscn")
	await _frames(20)
	main = current_scene
	var g = main.gadgets
	main.state.flags["couch_choice"] = "sit"
	cam = Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var y: float = g.Y0
	# 1. before the build: workbench + parts crate
	main.player.stand_up(g.BENCH + Vector3(1.0, 0.1, 0.2))
	await _frames(5)
	main._update_focus()
	look(Vector3(-3.4, y + 1.9, -10.3), g.BENCH + Vector3(0, 0.8, 0.2))
	await shot("01_workbench_parts")
	# build it
	main.state.money = 50
	for i in 6:
		g.take_part()
	g.build()
	await _frames(5)
	main.player.stand_up(g.BENCH + Vector3(1.1, 0.1, 0.3))
	main.player.yaw = PI / 2
	await _frames(5)
	# 2. built scanner in the bedroom, gameplay camera
	main.player.camera.make_current()
	await shot("02_scanner_in_bedroom")
	look(g.BENCH + Vector3(1.3, 1.5, 0.9), g.BENCH + Vector3(0, 1.15, 0))
	await shot("03_scanner_closeup")
	# 3. mid-scan, with a stuck page if one comes
	g.start_scan(4242)
	var guard := 0
	var shown_stuck := false
	while guard < 2000:
		await physics_frame
		guard += 1
		if g.phase == "stuck" and g.t > 0.4:
			shown_stuck = true
			break
		if g.phase == "done":
			break
	look(g.BENCH + Vector3(1.2, 1.45, 0.7), g.BENCH + Vector3(0, 1.1, 0))
	await shot("04_mid_scan_stuck" if shown_stuck else "04_mid_scan")
	if shown_stuck:
		g.tap()
	while g.phase != "done" and guard < 4000:
		if g.phase == "stuck" and g.t > 0.3:
			g.tap()
		await physics_frame
		guard += 1
	await shot("05_scan_done")
	GameState.delete_save()
	quit()
