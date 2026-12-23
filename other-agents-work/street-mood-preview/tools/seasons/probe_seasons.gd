extends SceneTree
func _init() -> void:
	call_deferred("_run")
func _run() -> void:
	for p in ["res://models/cherry_blossom_tree.glb","res://models/mossy_rockery_curb.glb","res://models/pnw_porch_storefront.glb","res://models/harbor_streetlamp.glb","res://models/olympic_ridge_backdrop.glb"]:
		var n: Node = load(p).instantiate()
		print("== ", p)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			var mats := []
			for s in m.mesh.get_surface_count():
				var mt := m.mesh.surface_get_material(s)
				mats.append(mt.resource_name if mt else "null")
			print("  ", m.name, " aabb=", m.get_aabb(), " mats=", mats)
		n.free()
	for id in ["mara","theo","gus"]:
		var n: Node = load("res://assets/characters/%s/%s.glb" % [id, id]).instantiate()
		var names := []
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			names.append(String(mi.name))
		print("== ", id, " meshes(", names.size(), "): ", names)
		var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
		for b in ["head","neck_01","spine_03","hand_r","hand_l","clavicle_r","upperarm_r"]:
			var bi := sk.find_bone(b)
			print("  bone ", b, " ", bi, " rest_global=", sk.get_bone_global_rest(bi).origin if bi >= 0 else Vector3.ZERO)
		var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
		print("  clips ", ap.get_animation_list())
		n.free()
	quit()
