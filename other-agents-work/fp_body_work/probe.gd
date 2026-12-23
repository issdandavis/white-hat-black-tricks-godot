extends SceneTree
func _initialize():
	_run.call_deferred()
func frames(n):
	for i in n:
		await physics_frame
func _run():
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	var m: Node = null
	for i in 3000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == "res://scenes/main.tscn" and cs.get("player") != null and cs.get("fp_body") != null:
			m = cs
			break
	print("main ", m)
	await frames(60)
	var fp = m.fp_body
	print("found model ", fp._find_model(), " hero ", fp.model.get("hero"), " head meshes ", fp._head_meshes.map(func(x): return x.name))
	fp.set_fp(true)
	await frames(10)
	print("fp ", fp.fp_on, " cam current ", fp.fp_cam.current, " eye ", fp.eye_position(), " cam ", fp.fp_cam.global_position, " player ", m.player.global_position)
	print("basis ", fp.fp_cam.global_transform.basis, " model basis ", fp.model.global_transform.basis, " yaw ", m.player.yaw, " heading ", m.player.heading)
	var sk: Skeleton3D = fp.skel
	for b in ["head", "eye.L", "hand_l", "hand_r", "foot_l", "pelvis", "spine_03"]:
		print(b, " ", fp._bone_pos(b))
	print("down limit ", fp.down_limit(), " clearance ", fp.measure_camera_clearance(), " inside ", fp.camera_inside_world(), " hands ", fp.measure_hand_torso())
	fp.set_edit(true)
	fp.select_part(1)
	fp.adjust(5)
	await frames(5)
	print(fp.hud_label.text)
	print("hands edits ", fp.edits)
	quit()
