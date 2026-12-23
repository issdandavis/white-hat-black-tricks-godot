extends SceneTree
func _init():
	_run.call_deferred()
func _run():
	var s: Node = load("res://assets/characters/jules/jules.glb").instantiate()
	root.add_child(s)
	await process_frame
	var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
	var hm := HandJointModel.new()
	hm.setup(sk)
	var id := sk.find_bone("index_02_l")
	print("before ", sk.get_bone_pose_rotation(id), sk.get_bone_global_pose(id))
	var lp := HandJointModel.library_pose("jules", "ml_fist")
	sk.set_bone_pose_rotation(id, lp["index_02_l"])
	print("after set ", sk.get_bone_pose_rotation(id))
	sk.force_update_all_bone_transforms()
	print("after force ", sk.get_bone_pose_rotation(id), sk.get_bone_global_pose(id))
	print("measure ", hm.measure("l")["index"])
	var rp := hm.rig_pose(HandJointModel.decode(HandJointModel.library("jules")["ml_fist"]["controls"]))
	print("rp index_02 ", rp["index_02_l"], " pose now ", sk.get_bone_pose_rotation(id))
	quit()
