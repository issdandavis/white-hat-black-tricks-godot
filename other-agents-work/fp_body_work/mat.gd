extends SceneTree
func _initialize():
	_run.call_deferred()
func _run():
	var s: Node = load("res://assets/characters/jules/jules.glb").instantiate()
	root.add_child(s)
	await process_frame
	for mi in s.find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi
		for si in m.mesh.get_surface_count():
			var mat = m.get_active_material(si)
			var d := ""
			if mat is BaseMaterial3D:
				d = "albedo %s tex %s" % [str(mat.albedo_color), str(mat.albedo_texture != null)]
			elif mat is ShaderMaterial:
				d = "shader " + str(mat.shader.resource_path)
			print(m.name, " ", si, " ", mat.resource_name if mat else "null", " ", mat.get_class() if mat else "", " ", d)
	quit()
