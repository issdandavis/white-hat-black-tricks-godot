extends SceneTree
## Dec 17: Renders 3 Vulkan Forward+ showcase stills of "A Day at the Skatepark":
##   1. renders/skatepark/day_01_morning.png      (Morning sun, bowl + cedar walls + half-pipe)
##   2. renders/skatepark/day_02_golden_hour.png  (Golden hour low amber sun, cedar ramp + skater carving)
##   3. renders/skatepark/day_03_dusk_lights.png  (Dusk twilight, all 6 floodlight towers ON)
## Run with xvfb-run -a /workspace/gamedev/bin/godot --rendering-driver vulkan --path . -s res://tools/skatepark_day_stills.gd

func _initialize() -> void:
	_run.call_deferred()

func _wait(n: int) -> void:
	for i in n:
		await process_frame

func _snap(cam: Camera3D, pos: Vector3, look_at_p: Vector3, out_png: String, out_jpg: String) -> void:
	cam.global_position = pos
	cam.look_at(look_at_p, Vector3.UP)
	await _wait(8)
	var img: Image = root.get_viewport().get_texture().get_image()
	if img == null:
		push_error("Null viewport image for " + out_png)
		return
	img.save_png(out_png)
	img.save_jpg(out_jpg, 0.90)
	print("STILL_SAVED ", out_png, " + ", out_jpg, " (", img.get_width(), "x", img.get_height(), ")")

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	root.size = Vector2i(1280, 720)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://renders/skatepark"))
	DirAccess.make_dir_recursive_absolute("/workspace/loop_share")

	var world := Node3D.new()
	world.name = "DayShowcase"
	root.add_child(world)

	var route := RouteNet.new()
	world.add_child(route)

	var pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(-4.0, 0.1, 6.0)
	world.add_child(pl)

	var park: SkatePark = load("res://scenes/skatepark/skatepark.tscn").instantiate()
	world.add_child(park)
	park.build(route, pl)

	# Hide HUD overlay for clean beauty stills
	for c in park.get_children():
		if c is CanvasLayer:
			(c as CanvasLayer).visible = false

	# Place skater hero on board mid-plaza for scale & life
	pl.board_action()
	pl.global_position = Vector3(-6.0, 0.1, 4.5)
	pl.heading = deg_to_rad(-145.0)
	pl.model.rotation = Vector3(0, pl.heading, 0)
	pl.frozen = true

	var cam := Camera3D.new()
	cam.fov = 58.0
	cam.far = 250.0
	world.add_child(cam)
	cam.current = true
	await _wait(6)

	# 1. Morning — wide elevated shot across bowl, cedar-log back walls, quarter pipe, half-pipe
	park.set_day_phase("morning")
	await _snap(
		cam,
		Vector3(11.5, 9.5, 19.5),
		Vector3(-5.5, 0.4, -7.5),
		ProjectSettings.globalize_path("res://renders/skatepark/day_01_morning.png"),
		"/workspace/loop_share/skatepark_day_01_morning.jpg"
	)

	# 2. Golden Hour — dramatic low-angle shot framing the curved cedar-log wall & roller ramp + bowl rim
	park.set_day_phase("golden")
	pl.global_position = Vector3(-13.5, 0.1, 1.5)
	pl.heading = deg_to_rad(-165.0)
	pl.model.rotation = Vector3(0, pl.heading, 0)
	await _snap(
		cam,
		Vector3(-18.2, 4.2, 16.5),
		Vector3(-12.0, 0.8, -9.0),
		ProjectSettings.globalize_path("res://renders/skatepark/day_02_golden_hour.png"),
		"/workspace/loop_share/skatepark_day_02_golden_hour.jpg"
	)

	# 3. Dusk / Floodlights ON — twilight shot showing glowing floodlight towers & warm pools on bowl, rails, cedar walls
	park.set_day_phase("dusk")
	pl.global_position = Vector3(4.5, 0.1, 6.5)
	pl.heading = deg_to_rad(-130.0)
	pl.model.rotation = Vector3(0, pl.heading, 0)
	await _snap(
		cam,
		Vector3(-18.5, 9.2, 18.5),
		Vector3(2.5, 0.6, -7.0),
		ProjectSettings.globalize_path("res://renders/skatepark/day_03_dusk_lights.png"),
		"/workspace/loop_share/skatepark_day_03_dusk_lights.jpg"
	)

	print("SKATEPARK_DAY_STILLS DONE")
	quit(0)
