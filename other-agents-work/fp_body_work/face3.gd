extends SceneTree
func _initialize():
	_run.call_deferred()
func _run():
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	var m: Node = null
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == "res://scenes/main.tscn" and cs.get("player") != null and cs.get("fp_body") != null:
			m = cs
			break
	for i in 90:
		await physics_frame
	var p = m.player
	var fp = m.fp_body
	fp._find_model()
	print("yaw ", p.yaw, " heading ", p.heading, " model rot ", fp.model.global_rotation, " cam fwd ", -p.camera.global_transform.basis.z)
	fp.set_fp(true)
	for i in 5:
		await physics_frame
	print("FP yaw ", p.yaw, " heading ", p.heading, " model fwd ", fp.model.global_transform.basis.z, " look ", -fp.fp_cam.global_transform.basis.z)
	fp.fp_pitch = -1.2
	for i in 3: await physics_frame
	print("cam ", fp.fp_cam.global_position, " eye ", fp.eye_position())
	quit()
