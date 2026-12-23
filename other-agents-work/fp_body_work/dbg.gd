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
	await frames(60)
	var fp = m.fp_body
	fp.set_fp(true)
	await frames(3)
	var sk: Skeleton3D = fp.skel
	var h := sk.find_bone("head")
	fp._pre_draw()
	print("hide flag ", fp.modifier.hide_head, " active ", fp.modifier.active, " inside ", fp.modifier.is_inside_tree(), " scale ", sk.get_bone_pose_scale(h))
	sk.force_update_all_bone_transforms()
	print("scale after force ", sk.get_bone_pose_scale(h))
	fp._post_draw()
	var p0: Vector3 = m.player.global_position
	Input.action_press("move_forward")
	await frames(45)
	Input.action_release("move_forward")
	print("moved ", p0.distance_to(m.player.global_position), " frozen ", m.player.frozen)
	quit()
