extends SceneTree
## Dec 22: the townsfolk's way finding gives the same answers as before, and a plan fits in a frame.
##   godot --headless --path . -s res://tools/ped_entry_check.gd

## The rule as it was until Dec 22: every edge in list order, twice.
func _old_entry(net: PedNet, p: Vector2) -> Array:
	var best := -1
	var bp := p
	var bd := 1e18
	for pass_i in 2:
		for e in net.edges:
			if e["kind"] != "walk":
				continue
			var a: Vector2 = net.pts[e["a"]]
			var ab: Vector2 = net.pts[e["b"]] - a
			var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
			var q := a + ab * t
			var d := q.distance_squared_to(p)
			if d < bd and (pass_i == 1 or not net._seg_hits_carriageway(p, q)):
				bd = d
				best = e["id"]
				bp = q
		if best >= 0:
			break
	return [best, bp]

func _initialize() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/traffic_lanes.json"))
	var net := PedNet.new().build(cfg)
	var points: Array[Vector2] = []
	for k in TownData.SPOTS:
		points.append(Vector2(TownData.SPOTS[k][0], TownData.SPOTS[k][1]))
	for i in 18:
		for j in 10:
			points.append(Vector2(lerpf(-370.0, 185.0, i / 17.0), lerpf(-312.0, 98.0, j / 9.0)))
	var other := 0
	var old_us := 0
	var new_us := 0
	var worst := 0
	for p in points:
		var t0 := Time.get_ticks_usec()
		var a := _old_entry(net, p)
		var t1 := Time.get_ticks_usec()
		var b := net._entry(p)
		var t2 := Time.get_ticks_usec()
		old_us += t1 - t0
		new_us += t2 - t1
		worst = maxi(worst, t2 - t1)
		if a[0] != b[0] or not (a[1] as Vector2).is_equal_approx(b[1]):
			other += 1
	var faster := float(old_us) / maxf(new_us, 1.0)
	print("PED_ENTRY %d points, %d different, %.1f times faster, slowest %.1f ms" % [points.size(), other, faster, worst / 1000.0])
	if other == 0 and faster > 5.0:
		print("PED_ENTRY_CHECK PASS %d points" % points.size())
		quit(0)
	else:
		print("PED_ENTRY_CHECK FAIL")
		quit(1)
