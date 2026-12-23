extends SceneTree
func _initialize() -> void:
	for c in ["jules", "mara"]:
		var sc: PackedScene = load("res://assets/characters/%s/%s.glb" % [c, c])
		var n := sc.instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var nm := String(mi.name)
			if not (nm.contains("Hair") or nm.contains("Eye_L") or nm.contains("Brow")):
				continue
			var m := (mi as MeshInstance3D).mesh.surface_get_material(0) as StandardMaterial3D
			if m == null:
				print(nm, " not std"); continue
			print(nm, " tex=", m.albedo_texture.resource_path.get_file() if m.albedo_texture else "none", " col=", m.albedo_color, " uv1s=", m.uv1_scale, " uv1o=", m.uv1_offset, " transp=", m.transparency, " cut=", m.alpha_scissor_threshold, " nrm=", m.normal_enabled, " tri=", m.uv1_triplanar, " emis=", m.emission_enabled, " flow=", m.anisotropy_flowmap != null)
		n.free()
	quit()
