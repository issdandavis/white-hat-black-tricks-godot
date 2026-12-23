extends SceneTree
func _init() -> void:
	for h in ["jules","mara","theo","gus"]:
		var s: Node3D = (load("res://assets/characters/%s/%s.glb" % [h,h]) as PackedScene).instantiate()
		get_root().add_child(s)
		var ap := s.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
		var sk := s.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
		print(h, " ap=", s.get_path_to(ap), " root_node=", ap.root_node, " skel=", s.get_path_to(sk), " bones=", sk.get_bone_count())
		print("  anims=", ap.get_animation_list())
		var lo := Vector3(1e9,1e9,1e9); var hi := -lo
		var mis := []
		for mi in s.find_children("*","MeshInstance3D",true,false):
			var m := mi as MeshInstance3D
			var ab := m.get_aabb(); lo = lo.min(ab.position); hi = hi.max(ab.end)
			var mat = m.mesh.surface_get_material(0)
			var info := m.name + ":" + str(m.mesh.get_surface_count())
			if mat is StandardMaterial3D:
				info += "[" + str((mat as StandardMaterial3D).albedo_color.to_html(false)) + ("T" if mat.albedo_texture else "") + "]"
			elif mat: info += "[" + mat.get_class() + "]"
			mis.append(info)
		print("  aabb lo=", lo, " hi=", hi)
		print("  meshes=", " ".join(mis))
		var names := []
		for b in sk.get_bone_count(): names.append(sk.get_bone_name(b))
		print("  bones=", ",".join(names.slice(0, 70)))
		for b in ["Root","pelvis","head","foot_l","ball_l","hand_r"]:
			var id := sk.find_bone(b)
			if id >= 0: print("   ", b, " ", sk.get_bone_global_rest(id).origin)
		s.free()
	quit()
