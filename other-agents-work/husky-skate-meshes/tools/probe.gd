extends SceneTree
func _initialize() -> void:
	call_deferred("_run")
func _run() -> void:
	print("driver: ", RenderingServer.get_current_rendering_driver_name(), " method: ", RenderingServer.get_current_rendering_method())
	var rig = load("res://scripts/articulated_board_rig.gd").new()
	var b = load("res://godot_assets/harbor_board_stiff.glb").instantiate()
	root.add_child(b)
	print("bind ", rig.bind(b))
	for deg in [-11.5, 0.0, 11.5]:
		rig.set_roll_deg(deg)
		print("roll %.2f front_steer %.3f rear_steer %.3f" % [deg, rad_to_deg(rig.front_steer_rad), rad_to_deg(rig.rear_steer_rad)])
		for w in rig.wheels:
			var g: Transform3D = w.global_transform
			print("   ", w.name, " origin ", g.origin, " axleX ", g.basis.x.normalized())
		var fh: Transform3D = rig.front_hanger.global_transform
		print("   front hanger basisX ", fh.basis.x.normalized(), " Y ", fh.basis.y.normalized())
		var dp: Transform3D = rig.deck_pivot.global_transform
		print("   deck basisX ", dp.basis.x.normalized())
	quit()
