extends SceneTree
func _initialize():
	_run.call_deferred()
func _run():
	var s: Node = load("res://assets/characters/jules/jules.glb").instantiate()
	root.add_child(s)
	await process_frame
	var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
	var eye := sk.get_bone_global_rest(sk.find_bone("eye.L")).origin
	for mi in s.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		var mz := -99.0
		for si in m.mesh.get_surface_count():
			var V: PackedVector3Array = m.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
			for v in V:
				var w := m.global_transform * v if m.get_parent() != sk else sk.global_transform * v
				if absf(w.x) < 0.08 and w.y > eye.y - 0.1 and w.y < eye.y + 0.08:
					mz = maxf(mz, w.z)
		print(m.name, " front z near eyes ", mz, " aabb ", m.get_aabb())
	quit()
