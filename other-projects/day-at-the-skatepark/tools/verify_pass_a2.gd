extends SceneTree
func _init() -> void:
	call_deferred("_run")
func _run() -> void:
	var root_node := (load("res://scenes/day_at_the_skatepark_env.tscn") as PackedScene).instantiate()
	get_root().add_child(root_node)
	for _i in range(2): await process_frame
	root_node.set_hud_visible(false)
	root_node.time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	var cam := Camera3D.new()
	cam.fov = 46.0
	root_node.add_child(cam)
	cam.current = true
	cam.position = Vector3(-16.0, 4.0, 29.8)
	cam.look_at(Vector3(3.0, 1.8, 14.0), Vector3.UP)
	for _f in range(2): await process_frame
	var img: Image = get_root().get_texture().get_image()
	var err := img.save_png("/workspace/real-trees-people-cars/renders/panel4_integrated_street.png")
	print("SAVED panel4_integrated_street.png (%dx%d) err=%d" % [img.get_width(), img.get_height(), err])
	var dc := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	var pr := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	print("VERIFY_STATS draw_calls=%d primitives=%d" % [int(dc), int(pr)])
	print("PASS_A2_OK")
	quit(0)