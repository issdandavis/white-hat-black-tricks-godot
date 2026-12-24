extends "res://vr_flat.gd"

func _run_renders() -> void:
	var pr := 0
	for mi in jules_root.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh is ArrayMesh:
			print("PRIM ", mi.name, " ", mi.mesh.surface_get_primitive_type(0), " blendshapes ", mi.mesh.get_blend_shape_count())
	_flat()
	await _hand1()
	await _snap("flat_hand1.png")
	for mi in jules_root.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = mi.mesh
		for s in m.get_surface_count():
			var mat = m.surface_get_material(s)
			if mat and "Skin" in mat.resource_name:
				var st := SurfaceTool.new()
				st.create_from(m, s)
				st.deindex()
				var am := st.commit()
				var arr = am.surface_get_arrays(0)
				var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var n: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
				var diff := 0.0
				for t in range(0, v.size(), 3):
					var fn := (v[t+1]-v[t]).cross(v[t+2]-v[t]).normalized()
					for k in 3:
						diff += rad_to_deg(acos(clampf(abs(fn.dot(n[t+k])), -1.0, 1.0)))
				print("DEINDEXED ", mi.name, " verts ", v.size(), " mean angle |n vs face| ", diff / v.size())
	var sh2 := Shader.new()
	sh2.code = "shader_type spatial; render_mode cull_disabled; void fragment(){ vec3 n = normalize(NORMAL); float d = 0.35 + 0.65 * max(dot(n, normalize(vec3(-0.4, 0.6, 0.7))), 0.0); ALBEDO = vec3(0.8, 0.55, 0.4) * d; }"
	var sm2 := ShaderMaterial.new()
	sm2.shader = sh2
	for e in _mats(jules_root) + _mats(mara_root):
		e[0].set_surface_override_material(e[1], sm2)
	await _hand1()
	await _snap("smooth_clay_hand1.png")
	# posed geometry via baked mesh? use rest: disable skin
	get_tree().quit()
