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
	var views = [
		[27.0, Vector3(-2.2, 2.2, 3.2), "a27_front"],
		[27.6, Vector3(-3.6, 1.8, 0.6), "a27_side"],
		[28.6, Vector3(-1.0, 3.0, 3.8), "a28_out"],
		[11.2, Vector3(3.4, 1.2, 2.4), "a11_ramp"],
	]
	for v in views:
		demo.switch_course(2, 0.3)
		while demo.controller.log_d < float(v[0]):
			demo.controller.step_simulation(1.0/60.0)
		var pos = demo.controller.global_position
		demo.camera.global_position = pos + (v[1] as Vector3)
		demo.camera.look_at(pos + Vector3(0, 0.75, 0), Vector3.UP)
		demo._update_camera_and_hud()
		for i in range(8):
			await process_frame
		demo.camera.global_position = pos + (v[1] as Vector3)
		demo.camera.look_at(pos + Vector3(0, 0.75, 0), Vector3.UP)
		await process_frame
		root.get_viewport().get_texture().get_image().save_png("/workspace/ml-locomotion-skate/renders/%s.png" % v[2])
		print(v[2], " pos=", pos, " m=", demo.controller.last_metrics)
	quit()
