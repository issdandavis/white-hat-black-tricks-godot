extends SceneTree
func _init():
	for fn in ["res://assets/jules.glb", "res://assets/mara.glb"]:
		var root = (load(fn) as PackedScene).instantiate()
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			var m: Mesh = mi.mesh
			for s in m.get_surface_count():
				var mat = m.surface_get_material(s)
				var mn = mat.resource_name if mat else ""
				if not ("Skin" in mn or "Nail" in mn): continue
				var sd: Dictionary = RenderingServer.mesh_get_surface(m.get_rid(), s)
				var lods = sd.get("lods", [])
				var info = ""
				for l in lods:
					info += " [edge %.4f idx %d]" % [l["edge_length"], l["index_data"].size()/2 if l["index_data"].size() > 0 else 0]
				print(fn, " ", mi.name, " fmt=", sd.get("format"), " lods=", lods.size(), info, " blend_shapes=", m.get_blend_shape_count())
	quit()
