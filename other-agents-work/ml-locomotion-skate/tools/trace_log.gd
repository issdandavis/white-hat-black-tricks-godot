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
	var prev = 0.0
	for k in range(552):
		var m = demo.controller.step_simulation(1.0/60.0)
		var kk = float(m["k_tapered"])
		if absf(kk - prev) > 0.05 or k % 12 == 0:
			print("k=%d d=%.2f zone=%.2f kraw=%.3f ktap=%.3f cp=%.2f taper=%.2f lat=%.3f gap=%.3f lean=%.2f" % [k, m["log_d"], m["log_zone"], m["k_raw"], m["k_tapered"], m["counter_push"], m["taper"], m["lateral_err_m"], m["foot_err_m"], m["counter_lean_deg"]])
		prev = kk
	quit()
