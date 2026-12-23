extends SceneTree
func _init():
	for h in ["jules", "mara"]:
		var s: Node = load("res://assets/characters/%s/%s.glb" % [h, h]).instantiate()
		print("=== ", h)
		var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
		var names := []
		for i in sk.get_bone_count():
			names.append("%s(%d)" % [sk.get_bone_name(i), sk.get_bone_parent(i)])
		print("BONES ", sk.get_bone_count(), " ", ", ".join(names))
		for mi in s.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			var mats := []
			for k in m.mesh.get_surface_count():
				var mm = m.mesh.surface_get_material(k)
				mats.append(mm.resource_name if mm else "-")
			print("MESH ", m.name, " parent=", m.get_parent().name, " skin=", m.skin != null, " aabb=", m.get_aabb(), " mats=", mats, " layers=", m.layers)
		var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]
		print("CLIPS ", ap.get_animation_list())
		s.free()
	quit()
