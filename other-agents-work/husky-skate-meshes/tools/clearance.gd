extends SceneTree
## Wheel-to-deck clearance check at deck rolls -11.5 .. +11.5 deg.
## Samples every deck triangle densely (<=2.5 mm spacing) and measures each sample's
## distance to each wheel's finite cylinder (radius 27 mm, half-width 16 mm, along wheel axle).

const WHEEL_R := 0.027
const WHEEL_HW := 0.016

func _initialize() -> void:
	call_deferred("_run")

func _tris_world(mi: MeshInstance3D) -> PackedVector3Array:
	var pts := PackedVector3Array()
	var g := mi.global_transform
	for s in mi.mesh.get_surface_count():
		var arr := mi.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx = arr[Mesh.ARRAY_INDEX]
		if idx == null or idx.size() == 0:
			for p in v:
				pts.append(g * p)
		else:
			for i in idx:
				pts.append(g * v[i])
	return pts

func _run() -> void:
	var report := {}
	for preset in ["stiff", "soft"]:
		var rig = load("res://scripts/articulated_board_rig.gd").new()
		var b = load("res://godot_assets/harbor_board_%s.glb" % preset).instantiate()
		root.add_child(b)
		rig.bind(b)
		var deck: MeshInstance3D = b.find_child("Deck", true, false)
		var results := []
		var worst := 1e9
		var worst_deg := 0.0
		var steps := 46
		for k in range(steps + 1):
			var deg := -11.5 + 23.0 * k / steps
			rig.set_roll_deg(deg)
			var tris := _tris_world(deck)
			var min_clear := 1e9
			var aabb_overlap := false
			var deck_aabb: AABB = deck.global_transform * deck.mesh.get_aabb()
			for w in rig.wheels:
				var gw: Transform3D = w.global_transform
				var c := gw.origin
				var ax := gw.basis.x.normalized()
				var wabb: AABB = gw * w.mesh.get_aabb()
				if deck_aabb.intersects(wabb):
					aabb_overlap = true
				var t := 0
				while t < tris.size():
					var a := tris[t]
					var bb := tris[t + 1]
					var cc := tris[t + 2]
					t += 3
					var cen := (a + bb + cc) / 3.0
					if cen.distance_to(c) > 0.25:
						continue
					var e := maxf(a.distance_to(bb), maxf(a.distance_to(cc), bb.distance_to(cc)))
					var n := maxi(1, int(ceil(e / 0.0025)))
					for i in range(n + 1):
						for j in range(n + 1 - i):
							var u := float(i) / n
							var v := float(j) / n
							var p := a + (bb - a) * u + (cc - a) * v
							var d := p - c
							var along := d.dot(ax)
							var radial := (d - ax * along).length()
							var dz := maxf(absf(along) - WHEEL_HW, 0.0)
							var dr := maxf(radial - WHEEL_R, 0.0)
							var dist: float
							if dz > 0.0 and dr > 0.0:
								dist = sqrt(dz * dz + dr * dr)
							elif dz > 0.0:
								dist = dz
							else:
								dist = radial - WHEEL_R
							if dist < min_clear:
								min_clear = dist
			results.append({"roll_deg": snappedf(deg, 0.01), "min_clearance_mm": snappedf(min_clear * 1000.0, 0.01), "deck_wheel_aabb_overlap": aabb_overlap})
			if min_clear < worst:
				worst = min_clear
				worst_deg = deg
		var at_ends := {}
		for rr in results:
			if absf(absf(rr["roll_deg"]) - 11.5) < 0.01 or absf(rr["roll_deg"]) < 0.01:
				at_ends[str(rr["roll_deg"])] = rr
		print("CLEARANCE ", preset, " worst=", snappedf(worst * 1000.0, 0.01), " mm at roll ", snappedf(worst_deg, 0.01), " deg; samples=", results.size())
		print("   ends: ", JSON.stringify(at_ends))
		report[preset] = {"worst_clearance_mm": snappedf(worst * 1000.0, 0.01), "worst_roll_deg": snappedf(worst_deg, 0.01), "sweep": results}
		b.queue_free()
		await process_frame
	var f := FileAccess.open("res://renders/clearance_report.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	quit()
