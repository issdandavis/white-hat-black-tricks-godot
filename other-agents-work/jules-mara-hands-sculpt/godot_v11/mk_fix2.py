s=open('vr_fix2.gd').read()
s=s.replace('call_deferred("_run_renders")','''_fix_nails()
	for root in [jules_root, mara_root]:
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			mi.lod_bias = 128.0
	call_deferred("_run_renders")

func _fix_nails() -> void:
	var n := 0
	for root in [jules_root, mara_root]:
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			var m: Mesh = mi.mesh
			for s in m.get_surface_count():
				var mat = m.surface_get_material(s)
				if mat is BaseMaterial3D and "Nail" in mat.resource_name:
					var nm: BaseMaterial3D = mat.duplicate()
					nm.vertex_color_use_as_albedo = true
					mi.set_surface_override_material(s, nm)
					n += 1
	print("NAIL_MATS_FIXED: ", n)''')
s=s.replace('const OUT_DIR := "res://renders/"','const OUT_DIR := "res://renders_fix2_lodbias/"')
open('vr_fix2.gd','w').write(s)
