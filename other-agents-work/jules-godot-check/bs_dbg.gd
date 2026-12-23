extends SceneTree
func _initialize() -> void:
	var j: Node = (load("res://theo.glb") as PackedScene).instantiate()
	for mi in _all(j):
		if String(mi.name).ends_with("_Mouth") or String(mi.name).ends_with("_Body"):
			var m: ArrayMesh = mi.mesh
			var base = m.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			var bsa = m.surface_get_blend_shape_arrays(0)
			var worst := []
			for i in m.get_blend_shape_count():
				var arr = bsa[i][Mesh.ARRAY_VERTEX]
				var mx := 0.0
				for k in arr.size():
					mx = max(mx, (arr[k] - base[k]).length())
				worst.append([String(m.get_blend_shape_name(i)), snappedf(mx, 0.001)])
			print("NODE ", mi.name, " verts ", base.size(), " mode ", m.blend_shape_mode, " shapes ", worst)
	quit()
func _all(n: Node) -> Array:
	var out := []
	if n is MeshInstance3D: out.append(n)
	for c in n.get_children(): out += _all(c)
	return out
