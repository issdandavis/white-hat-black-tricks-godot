extends SceneTree
func _init() -> void:
	call_deferred("_run")
func _run() -> void:
	for id in ["mara","theo","gus"]:
		var n: Node3D = load("res://assets/characters/%s/%s.glb" % [id, id]).instantiate()
		get_root().add_child(n)
		var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
		if id == "mara":
			var bl := []
			for i in sk.get_bone_count(): bl.append(sk.get_bone_name(i))
			print("bones: ", bl)
			print("skel global xf ", sk.global_transform, " path ", n.get_path_to(sk))
			var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
			var an := ap.get_animation("mara_grip_r")
			print("grip_r len ", an.length, " tracks ", an.get_track_count())
			for t in an.get_track_count():
				print("   ", an.track_get_path(t), " type ", an.track_get_type(t), " keys ", an.track_get_key_count(t))
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			var nm := String(m.name)
			if nm.ends_with("_Hair") or nm.ends_with("HairBun") or nm.ends_with("HairCards") or nm.ends_with("_Body") or nm.ends_with("Eye_L") or nm.ends_with("Eye_R") or nm.ends_with("_Top") or nm.ends_with("_Cap") or nm.ends_with("Mustache"):
				var arr := m.mesh.surface_get_arrays(0)
				var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var mn := Vector3(9,9,9); var mx := Vector3(-9,-9,-9)
				for vv in vs: mn = mn.min(vv); mx = mx.max(vv)
				var line := "%s %s aabb min=%s max=%s" % [id, nm, mn, mx]
				if nm.ends_with("_Body") or nm.ends_with("_Top"):
					# slices: half-width x & depth z at given heights
					var hb: float = sk.get_bone_global_rest(sk.find_bone("head")).origin.y
					var nk: float = sk.get_bone_global_rest(sk.find_bone("neck_01")).origin.y
					for hy in [hb + 0.17, hb + 0.08, hb, nk, nk - 0.05, nk - 0.1, nk - 0.2]:
						var x0 := 9.0; var x1 := -9.0; var z0 := 9.0; var z1 := -9.0; var cnt := 0
						for vv in vs:
							if absf(vv.y - hy) < 0.012:
								x0 = minf(x0, vv.x); x1 = maxf(x1, vv.x); z0 = minf(z0, vv.z); z1 = maxf(z1, vv.z); cnt += 1
						line += "\n     y=%.3f n=%d x[%.3f,%.3f] z[%.3f,%.3f]" % [hy, cnt, x0, x1, z0, z1]
				print(line)
		n.queue_free()
	quit()
