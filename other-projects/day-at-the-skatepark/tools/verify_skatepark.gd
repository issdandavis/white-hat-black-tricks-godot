extends SceneTree

func _init() -> void:
	call_deferred("_run")

func _run() -> void:
	var scene := load("res://scenes/day_at_the_skatepark_env.tscn") as PackedScene
	var root_node := scene.instantiate()
	get_root().add_child(root_node)

	# Let initial shaders & lighting settle
	for _i in range(3):
		await process_frame

	# Hide HUD for clean showcase renders
	root_node.set_hud_visible(false)

	var tc: SkateparkTimeController = root_node.time_ctrl
	var t0 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.MORNING)
	var t1 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	var t2 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.DUSK)
	var t3 := Time.get_ticks_usec()

	print("VERIFY_SWITCH_US morning=%d golden=%d dusk=%d" % [t1 - t0, t2 - t1, t3 - t2])

	# Capture 4 hero renders at 1280x720
	var shots := [
		["res://renders/render_morning.png",       0, SkateparkTimeController.TimeOfDay.MORNING],
		["res://renders/render_golden_hour.png",   0, SkateparkTimeController.TimeOfDay.GOLDEN_HOUR],
		["res://renders/render_dusk.png",          0, SkateparkTimeController.TimeOfDay.DUSK],
		["res://renders/render_props_closeup.png", 1, SkateparkTimeController.TimeOfDay.GOLDEN_HOUR],
	]

	for sh in shots:
		root_node._select_camera(sh[1])
		tc.apply_time_of_day(sh[2])
		for _f in range(3):
			await process_frame
		var img: Image = get_root().get_texture().get_image()
		var abs_path := ProjectSettings.globalize_path(sh[0])
		var err := img.save_png(abs_path)
		print("SAVED %s (%dx%d) err=%d" % [sh[0], img.get_width(), img.get_height(), err])

	# Report performance & scene stats
	var draw_calls := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	var prims := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var objs := Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	var nodes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	print("VERIFY_STATS draw_calls=%d primitives=%d objects=%d nodes=%d" % [int(draw_calls), int(prims), int(objs), int(nodes)])
	print("VERIFY_OK")
	quit(0)
