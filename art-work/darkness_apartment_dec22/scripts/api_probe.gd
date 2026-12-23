extends SceneTree
func _init():
	for m in ClassDB.class_get_method_list("Skeleton3D"):
		if "global_pose" in m.name or "bone_pose" in m.name:
			print(m.name)
	quit()
