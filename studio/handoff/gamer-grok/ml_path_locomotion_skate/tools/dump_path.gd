extends SceneTree
func _initialize() -> void:
	call_deferred("_run")
func _run() -> void:
	var demo = load("res://scenes/ml_locomotion_skate_demo.tscn").instantiate()
	root.add_child(demo)
	await process_frame
	await process_frame
	var lc = demo.log_course
	print("total ", lc.path_total, " ramp_b_z ", lc.ramp_b_z)
	var d = 0.0
	while d < lc.path_total:
		var s = lc.sample(d)
		print("%.2f p=%s n=%s kraw=%.3f ktap=%.3f kg=%.3f zone=%.2f pitch=%.2f" % [d, s["p"], s["n"], s["k_raw"], s["k_tap"], s["k_geom"], s["zone"], s["pitch"]])
		d += 1.5
	quit()
