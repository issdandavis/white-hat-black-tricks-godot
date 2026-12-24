extends SceneTree
func dump(root, tag):
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh
		for s in m.get_surface_count():
			var mat = m.surface_get_material(s)
			var mn = mat.resource_name if mat else ""
			if not ("Skin" in mn or "Nail" in mn): continue
			var arr = m.surface_get_arrays(s)
			var f := FileAccess.open("res://dump_%s_%s.bin" % [tag, mi.name], FileAccess.WRITE)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var n: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			f.store_32(v.size()); f.store_32(idx.size())
			for x in v: f.store_float(x.x); f.store_float(x.y); f.store_float(x.z)
			for x in n: f.store_float(x.x); f.store_float(x.y); f.store_float(x.z)
			for i in idx: f.store_32(i)
			f.close()
			print(tag, " ", mi.name, " lod_bias=", mi.lod_bias, " fmt=", m.surface_get_format(s), " tangent=", arr[Mesh.ARRAY_TANGENT] != null)
func _init():
	dump((load("res://assets/jules.glb") as PackedScene).instantiate(), "J")
	dump((load("res://assets/mara.glb") as PackedScene).instantiate(), "M")
	quit()
