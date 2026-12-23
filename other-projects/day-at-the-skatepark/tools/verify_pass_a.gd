extends SceneTree
func _init() -> void:
	call_deferred("_run")

func _snap(path: String) -> void:
	for _f in range(3):
		await process_frame
	var img: Image = get_root().get_texture().get_image()
	var err := img.save_png(path)
	print("SAVED %s (%dx%d) err=%d" % [path, img.get_width(), img.get_height(), err])

func _run() -> void:
	var scene := load("res://scenes/day_at_the_skatepark_env.tscn") as PackedScene
	var root_node := scene.instantiate()
	get_root().add_child(root_node)
	for _i in range(3):
		await process_frame
	root_node.set_hud_visible(false)

	var tc: SkateparkTimeController = root_node.time_ctrl
	var t0 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	var t1 := Time.get_ticks_usec()
	print("VERIFY_GOLDEN_US=%d" % [t1 - t0])

	# 1. Refreshed render_golden_hour.png
	root_node._select_camera(0)
	await _snap(ProjectSettings.globalize_path("res://renders/render_golden_hour.png"))

	# 2. Refreshed render_props_closeup.png
	root_node._select_camera(1)
	await _snap(ProjectSettings.globalize_path("res://renders/render_props_closeup.png"))

	# 3. Panel 4: Street-side integrated Harbor End Skatepark view (parked cars + trees + NPCs + skatepark)
	var cam := Camera3D.new()
	cam.fov = 44.0
	cam.near = 0.1
	cam.far = 450.0
	root_node.add_child(cam)
	cam.current = true
	cam.position = Vector3(-16.5, 4.2, 29.5)
	cam.look_at(Vector3(2.5, 2.0, 12.5), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel4_integrated_street.png")

	var draw_calls := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	var prims := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	print("VERIFY_STATS draw_calls=%d primitives=%d" % [int(draw_calls), int(prims)])
	print("PASS_A_OK")
	quit(0)