extends SceneTree
func _initialize() -> void:
	call_deferred("_run")
func _run() -> void:
	var demo = load("res://scenes/ml_locomotion_skate_demo.tscn").instantiate()
	root.add_child(demo)
	demo.auto_step = false
	for i in range(6):
		await process_frame
	demo.controller.set_ml_enabled(true)
	demo.switch_course(2, 0.3)
	var views = [
		[Vector3(24.0, 11.0, 12.0), Vector3(14.5, 0.5, -6.0), 10.0, "wide1"],
		[Vector3(4.0, 7.0, -2.0), Vector3(15.0, 0.6, -8.0), 26.0, "wide2"],
		[Vector3(8.5, 6.5, -19.5), Vector3(15.5, 0.6, -12.0), 27.0, "wide3"],
		[Vector3(9.0, 3.0, -8.0), Vector3(14.0, 0.8, -13.0), 27.0, "wide4"],
	]
	for v in views:
		demo.camera.global_position = v[0]
		demo.camera.look_at(v[1], Vector3.UP)
		for i in range(8):
			await process_frame
		var img = root.get_viewport().get_texture().get_image()
		img.save_png("/workspace/ml-locomotion-skate/renders/%s.png" % v[3])
	# skater positions
	for dd in [10.5, 16.5, 27.0]:
		demo.switch_course(2, 0.3)
		while demo.controller.log_d < dd:
			demo.controller.step_simulation(1.0/60.0)
		var pos = demo.controller.global_position
		demo.camera.global_position = pos + Vector3(-3.2, 1.6, -1.2)
		demo.camera.look_at(pos + Vector3(0, 0.8, 0), Vector3.UP)
		demo._update_camera_and_hud()
		if dd > 22.0:
			demo.camera.global_position = pos + Vector3(-3.0, 1.5, 2.2)
		else:
			demo.camera.global_position = pos + Vector3(3.2, 1.8, 2.8)
		demo.camera.look_at(pos + Vector3(0, 0.8, 0), Vector3.UP)
		for i in range(8):
			await process_frame
		var img2 = root.get_viewport().get_texture().get_image()
		img2.save_png("/workspace/ml-locomotion-skate/renders/act_%d.png" % int(dd))
		print("d=", dd, " pos=", pos, " m=", demo.controller.last_metrics)
	quit()
