extends SceneTree
func dump(root, tag):
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh
		for s in m.get_surface_count():
			var mat = m.surface_get_material(s)
			var mn = mat.resource_name if mat else ""
			if not ("Skin" in mn or "Nail" in mn or "nail" in mi.name.to_lower()): continue
			var fmt = m.surface_get_format(s)
			var arr = m.surface_get_arrays(s)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var n = arr[Mesh.ARRAY_NORMAL]
			var c = arr[Mesh.ARRAY_COLOR]
			var idx = arr[Mesh.ARRAY_INDEX]
			var lods = {}
			var line = "%s node=%s surf=%d mat=%s verts=%d idx=%d fmt=%d compressed=%s normals=%s colors=%s lods=%d" % [tag, mi.name, s, mn, v.size(), idx.size() if idx else 0, fmt, bool(fmt & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES), n != null, c != null, lods.size()]
			if n != null and v.size() > 0:
				var nn: PackedVector3Array = n
				var bad = 0
				for x in nn:
					if not x.is_finite() or abs(x.length() - 1.0) > 0.1: bad += 1
				line += " badnormals=%d n0=%s" % [bad, str(nn[0])]
			if c != null and c.size() > 0:
				line += " c0=%s" % str(c[0])
			if mat is BaseMaterial3D:
				line += " albedo=%s vc_albedo=%s rough=%.2f emis=%s transp=%d" % [str(mat.albedo_color), str(mat.vertex_color_use_as_albedo), mat.roughness, str(mat.emission_enabled), mat.transparency]
			print(line)
func _init():
	dump((load("res://assets/jules.glb") as PackedScene).instantiate(), "JULES")
	dump((load("res://assets/mara.glb") as PackedScene).instantiate(), "MARA")
	quit()
