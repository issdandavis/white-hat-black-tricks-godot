extends SceneTree
func _init() -> void:
	for c in ["jules", "mara"]:
		var ps: PackedScene = load("res://assets/%s.glb" % c)
		var root = ps.instantiate()
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			var m: Mesh = mi.mesh
			if m == null or m.get_blend_shape_count() == 0: continue
			var vals := []
			for i in m.get_blend_shape_count():
				vals.append(snappedf(mi.get_blend_shape_value(i), 0.001))
			print("BS ", c, " ", mi.name, " count=", m.get_blend_shape_count(), " mode=", m.blend_shape_mode, " vals=", vals)
		root.free()
	quit()
