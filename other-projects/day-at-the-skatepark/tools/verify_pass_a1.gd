extends SceneTree
func _init() -> void:
	call_deferred("_run")
func _snap(path: String) -> void:
	for _f in range(2): await process_frame
	var img: Image = get_root().get_texture().get_image()
	var err := img.save_png(path)
	print("SAVED %s (%dx%d) err=%d" % [path, img.get_width(), img.get_height(), err])
func _run() -> void:
	var root_node := (load("res://scenes/day_at_the_skatepark_env.tscn") as PackedScene).instantiate()
	get_root().add_child(root_node)
	for _i in range(2): await process_frame
	root_node.set_hud_visible(false)
	root_node.time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	root_node._select_camera(1)
	await _snap(ProjectSettings.globalize_path("res://renders/render_props_closeup.png"))
	root_node._select_camera(0)
	await _snap(ProjectSettings.globalize_path("res://renders/render_golden_hour.png"))
	print("PASS_A1_OK")
	quit(0)