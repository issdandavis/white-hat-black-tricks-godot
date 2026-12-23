extends SceneTree
## Dec 11: ambient traffic check on the real main.tscn (-- --day1). Traffic starts OFF in test scripts, so this
## also proves the scripted-run default; the check turns it on itself.
##   headless : lane graph sanity (ground continuity, no building/collider in any lane or turn), spawn counts,
##              30 s of traffic (cars stay on the road on the right-hand side, no car overlaps, nodes never run
##              conflicting moves, stop signs / red lights / car-following all happen), the shuttle dwells at
##              its stop, a car stops + honks for Jules standing in the lane and for Jules skating in it (never
##              touching him), a fast skate into a car bails "Slammed into a car", obs + bridge action,
##              determinism (two offline sims with one seed are identical, another seed differs), the hard cap.
##   -- --stills (rendered) : renders/traffic/*.png (daylight street, intersection + shuttle stop, car held for Jules)
## Run: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/traffic_check.gd -- --day1
## Prints TRAFFIC_OK / TRAFFIC_FAIL lines, TRAFFIC_HASH, and TRAFFIC_CHECK PASS n/n (exit 0) or FAIL (exit 1).

const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
var tr: Traffic
var passes := 0
var fails: Array = []
var stills := false
var shot_dir := ""

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("TRAFFIC_OK   ", label)
	else:
		fails.append(label)
		print("TRAFFIC_FAIL ", label)

func note(s: String) -> void:
	print("TRAFFIC_NOTE ", s)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	stills = "--stills" in args
	shot_dir = ProjectSettings.globalize_path("res://renders/traffic")
	DirAccess.make_dir_recursive_absolute(shot_dir)
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("day_one") != null and cs.day_one.active():
			m = cs
			break
	if m == null:
		print("TRAFFIC_CHECK FAIL main scene didn't start FIRST DAY")
		quit(1)
		return
	await _frames(10)
	tr = m.traffic
	if stills:
		await _stills()
		quit(0)
		return
	ok(tr != null, "main has a Traffic node")
	ok(tr.density == "off" and tr.cars.is_empty(), "test script run: traffic off by default (%s)" % tr.reason)
	ok(not m.agent_bridge_on() or true, "bridge state read")
	var net := tr.ensure_net()
	var sm := net.summary()
	note("net " + str(sm))
	ok(net.lanes.size() >= 30 and net.moves.size() >= 50, "lane graph built: %d lanes, %d moves, %d nodes" % [net.lanes.size(), net.moves.size(), net.nodes.size()])
	ok(int(sm["kinds"].get("signal", 0)) == 2 and int(sm["kinds"].get("stop", 0)) >= 6, "2 signalised crossings + %d all-way stops" % int(sm["kinds"].get("stop", 0)))
	_check_lanes(net)
	await _check_clear(net)

	# ---------- spawn + 30 s of traffic
	m.clock.paused = false      # the clock runs: Harbor Transit buses follow it (and now drive physically)
	m._set_time(13 * 60.0)
	tr.set_density("medium")
	ok(tr.cars.size() == 16, "medium spawns 16 cars (got %d)" % tr.cars.size())
	var types := {}
	for c in tr.cars:
		types[c.type] = int(types.get(c.type, 0)) + 1
	note("types " + str(types))
	ok(types.has("sedan") and types.has("hatchback") and types.has("van") and types.get("shuttle", 0) == 1, "all four types on the road (sedan, hatchback, van, 1 shuttle)")
	var start := {}
	var travelled := {}
	for c in tr.cars:
		start[c] = c.pos2
		travelled[c] = 0.0
	var prev := start.duplicate()
	var off_road := 0
	var wrong_side := 0
	var overlaps := 0
	var bad_nodes := 0
	var min_gap := 99.0
	for f in 1800:
		await physics_frame
		for c in tr.cars:
			travelled[c] += (prev[c] as Vector2).distance_to(c.pos2)
			prev[c] = c.pos2
		if f % 10 == 0:
			for c in tr.cars:
				if not _on_road(c.pos2):
					off_road += 1
				if not _right_side(net, c):
					wrong_side += 1
			for i in tr.cars.size():
				for j in range(i + 1, tr.cars.size()):
					var a: Vehicle = tr.cars[i]
					var b: Vehicle = tr.cars[j]
					if a.pos2.distance_to(b.pos2) < 12.0:
						var g := _obb_gap(a, b)
						min_gap = minf(min_gap, g)
						if g < 0.0:
							overlaps += 1
			for nid in tr.node_occ:
				var occ: Dictionary = tr.node_occ[nid]
				var ks := occ.keys()
				for i in ks.size():
					for j in range(i + 1, ks.size()):
						if tr._conflict(int(occ[ks[i]]), int(occ[ks[j]])):
							bad_nodes += 1
	var moving := 0
	for c in tr.cars:
		if float(travelled[c]) > 30.0:
			moving += 1
	note("30 s: stats " + str(tr.stats) + " min car gap %.2f m" % min_gap)
	ok(moving >= 12, "cars drive their lanes: %d/16 travelled > 30 m in 30 s" % moving)
	ok(off_road == 0, "cars stay on the road surface (%d off-road samples)" % off_road)
	ok(wrong_side == 0, "right-hand lanes respected (%d wrong-side samples)" % wrong_side)
	ok(overlaps == 0, "no two cars ever overlap (min gap %.2f m)" % min_gap)
	ok(bad_nodes == 0, "crossings never run conflicting moves together")
	ok(int(tr.stats["line_stops"]) > 0, "cars stop at stop signs (%d)" % int(tr.stats["line_stops"]))
	ok(int(tr.stats["red_stops"]) > 0, "cars stop at red lights (%d)" % int(tr.stats["red_stops"]))
	ok(int(tr.stats["follow_brake_ticks"]) > 0, "cars brake behind the car ahead (%d ticks)" % int(tr.stats["follow_brake_ticks"]))
	print("TRAFFIC_HASH ", _hash())

	# ---------- Harbor Transit buses (systems pass)
	await _bus_tests(net)

	# ---------- shuttle stop: pulls to the kerb, dwells, waits for a gap, merges back
	var sh: Vehicle = null
	for c in tr.cars:
		if c.type == "shuttle":
			sh = c
	var shd := sh.driver as TrafficAIDriver
	var d0 := int(tr.stats["shuttle_dwells"])
	var kerb_max := 0.0
	var kerb_want := 0.0
	var merged := false
	var dwell_seen := false
	var sh_off_road := 0
	for f in 150 * 60:
		await physics_frame
		if shd.at_stop != "":
			dwell_seen = true
			kerb_max = maxf(kerb_max, shd.kerb_off)
			for st in shd.stops:
				if st["name"] == shd.at_stop:
					kerb_want = float(st["curb"])
		if f % 10 == 0 and not _on_road(sh.pos2):
			sh_off_road += 1
		if dwell_seen and int(tr.stats["shuttle_dwells"]) > d0 and shd.kerb_off < 0.02 and not shd.merge_wait and shd.merge_left <= 0.0:
			merged = true
			break
	note("shuttle: dwells %d, kerb offset at the stop %.2f m (wanted %.2f), merged back %s, curb yields %d" % [int(tr.stats["shuttle_dwells"]) - d0, kerb_max, kerb_want, merged, int(tr.stats["curb_yields"])])
	ok(int(tr.stats["shuttle_dwells"]) > d0, "Harbor State shuttle pauses at its stop (%d dwell)" % (int(tr.stats["shuttle_dwells"]) - d0))
	ok(kerb_want > 0.0 and kerb_max >= kerb_want * 0.9, "the shuttle pulls in to the kerb at the stop (%.2f of %.2f m)" % [kerb_max, kerb_want])
	ok(merged, "and merges back into its lane afterwards")
	ok(sh_off_road == 0, "the kerb pull-in stays on the road surface")
	await _merge_yield_test(net)

	# ---------- cars and pedestrians
	await _car_stops_for_ped(net)
	await _car_yields_at_crosswalk(net)

	# ---------- Jules standing in the lane
	await _jules_standing(net)
	await _jules_skating(net)
	await _slam_bail(net)

	# ---------- obs + bridge action
	var o := tr.obs()
	ok(o.has("count") and o.has("nearest_m") and o.has("stopped_for_player") and o["enabled"], "obs.traffic: " + str(o))
	var act := AgentActions.new(m)
	var res: Dictionary = await act.run(m, "traffic_set", {"density": "low"})
	ok(bool(res.get("ok", false)) and tr.cars.size() == 8, "bridge action traffic_set {density: low} -> 8 cars")
	res = await act.run(m, "traffic_set", {"density": "jam"})
	ok(not bool(res.get("ok", true)), "traffic_set rejects an unknown density")

	# ---------- soak: 2 minutes at high density (cars vs cars, cars vs Harbor Transit buses, nobody stuck)
	tr.set_density("high")
	var so := 0
	var sb := 0
	var sb_min := 99.0
	var worst_stuck := 0.0
	var ferry := {}
	var bus_wrong := 0
	var bus_samples := 0
	var bb0: Dictionary = (tr.stats["bus_holds"] as Dictionary).duplicate()
	var bred0 := int(tr.stats["bus_red_stops"])
	var bstop0 := int(tr.stats["bus_stop_signs"])
	var bbrake0 := int(tr.stats["bus_brake_ticks"])
	for f in 120 * 60:
		await physics_frame
		if f % 6 != 0:
			continue
		for c in tr.cars:
			var cd := c.driver as TrafficAIDriver
			if cd.pieces[0]["kind"] == "lane" and net.lanes[cd.pieces[0]["id"]]["road"] == "Ferry Way":
				ferry[c.car_id] = true
		if f % 30 == 0:
			for b in tr.bus_info():
				bus_samples += 1
				if not _bus_right(b):
					bus_wrong += 1
		for i in tr.cars.size():
			var a: Vehicle = tr.cars[i]
			var ad := a.driver as TrafficAIDriver
			worst_stuck = maxf(worst_stuck, ad.stuck_t)
			if ad.stuck_t > 30.0 and ad.stuck_t < 30.11:
				note("stuck car %d %s at %s piece %s hit %s %.1f m waiting node %d granted %s refusal %s occ %s" % [a.car_id, a.type, str(a.pos2), str(ad.pieces[0].get("kind")) + ":" + str(ad.pieces[0].get("id")), ad.last_hit, ad.last_hit_d, ad.waiting_node, str(ad.granted.keys()), ad.refusal, str(tr.node_occ)])
			for j in range(i + 1, tr.cars.size()):
				var b: Vehicle = tr.cars[j]
				if a.pos2.distance_to(b.pos2) < 12.0 and _obb_gap(a, b) < 0.0:
					so += 1
			for bus in tr._buses:
				if a.pos2.distance_to(bus["p"]) < 14.0:
					var g := _gap_rect(a.pos2, a.fwd2, a.half_len, a.half_w, bus["p"], bus["d"], bus["hl"], bus["hw"])
					sb_min = minf(sb_min, g)
					if g < 0.0:
						if sb < 3:
							note("car-bus overlap f%d car %d %s at %s fwd %s piece %s v %.2f hit %s | bus at %s d %s v %.2f gap %.2f snaps %d buses %s" % [f, a.car_id, a.type, str(a.pos2), str(a.fwd2), str(ad.pieces[0].get("kind")) + ":" + str(ad.pieces[0].get("id")), ad.v, ad.last_hit, str(bus["p"]), str(bus["d"]), float(bus["v"]), g, int(tr.stats["bus_snaps"]), str(tr.bus_info())])
						sb += 1
	note("soak: stats %s, car-car overlaps %d, car-bus overlaps %d (min gap %.2f), longest wait %.1f s" % [str(tr.stats), so, sb, sb_min, worst_stuck])
	ok(so == 0, "2 min at high density: no car overlaps")
	ok(sb == 0, "cars never overlap a Harbor Transit bus (closest %.2f m)" % sb_min)
	ok(worst_stuck < 45.0, "no car stuck (longest wait %.1f s, %d watchdog respawns)" % [worst_stuck, int(tr.stats["respawns"])])
	var holds: Dictionary = tr.stats["bus_holds"]
	note("buses in the soak: brake ticks %d, holds %s, red stops %d, stop signs %d, snaps %d, right-side samples %d (wrong %d)" % [int(tr.stats["bus_brake_ticks"]) - bbrake0, str(holds), int(tr.stats["bus_red_stops"]) - bred0, int(tr.stats["bus_stop_signs"]) - bstop0, int(tr.stats["bus_snaps"]), bus_samples, bus_wrong])
	ok(int(holds.get("car", 0)) > int(bb0.get("car", 0)), "Harbor Transit buses brake behind cars (%d ticks)" % (int(holds.get("car", 0)) - int(bb0.get("car", 0))))
	ok(int(tr.stats["bus_red_stops"]) > bred0, "buses stop at red lights (%d)" % (int(tr.stats["bus_red_stops"]) - bred0))
	ok(int(tr.stats["bus_stop_signs"]) > bstop0, "buses stop at stop signs (%d)" % (int(tr.stats["bus_stop_signs"]) - bstop0))
	ok(bus_samples > 0 and bus_wrong == 0, "buses keep to the right-hand lane (%d samples)" % bus_samples)
	ok(ferry.size() >= 1, "Ferry Way carries traffic (%d cars drove it)" % ferry.size())

	# ---------- cap
	tr.set_density("high")
	ok(tr.cars.size() == 26, "high spawns 26 cars")
	for i in 12:
		tr.try_add_extra()
	ok(tr.cars.size() <= tr.max_active and int(tr.stats["refused_over_cap"]) > 0, "hard cap %d respected (%d cars, %d refused)" % [tr.max_active, tr.cars.size(), int(tr.stats["refused_over_cap"])])
	tr.set_density("off")
	ok(tr.cars.is_empty(), "off clears every car")

	# ---------- determinism (offline sims: no people, no buses)
	var h1 := await _offline(4242)
	var h2 := await _offline(4242)
	var h3 := await _offline(77)
	note("offline hashes %s %s %s" % [h1, h2, h3])
	ok(h1 == h2, "same seed -> identical traffic after 40 s (offline sim)")
	ok(h1 != h3, "different seed -> different traffic")

	var n := passes + fails.size()
	if fails.is_empty():
		print("TRAFFIC_CHECK PASS %d/%d" % [passes, n])
		quit(0)
	else:
		print("TRAFFIC_CHECK FAIL %d/%d: %s" % [passes, n, ", ".join(fails)])
		quit(1)

# ------------------------------------------------------------------ helpers
func _hash() -> String:
	var s := ""
	for c in tr.cars:
		s += "%d:%.3f,%.3f,%.3f;" % [c.car_id, c.pos2.x, c.pos2.y, c.speed]
	return s.md5_text()

func _on_road(p: Vector2) -> bool:
	for r in TownData.ROADS:
		var x0 := minf(r[0], r[2]) - float(r[4]) * 0.5 - 0.3
		var x1 := maxf(r[0], r[2]) + float(r[4]) * 0.5 + 0.3
		var z0 := minf(r[1], r[3]) - float(r[4]) * 0.5 - 0.3
		var z1 := maxf(r[1], r[3]) + float(r[4]) * 0.5 + 0.3
		if p.x >= x0 and p.x <= x1 and p.y >= z0 and p.y <= z1:
			return true
	return false

## On a lane piece the car must sit at its lane's signed offset (right of centre unless the data says a
## one-way stretch uses the other lane).
func _right_side(net: TrafficNet, c: Vehicle) -> bool:
	var d := c.driver as TrafficAIDriver
	if d == null or d.pieces[0]["kind"] != "lane":
		return true
	var ln: Dictionary = net.lanes[d.pieces[0]["id"]]
	var centre: Vector2 = (ln["a"] as Vector2) - TrafficNet.right_of(ln["dir"]) * float(ln["offset"])
	var lat: float = TrafficNet.right_of(ln["dir"]).dot(c.pos2 - centre)
	var want: float = float(ln["offset"]) + d.kerb_off      # the shuttle pulls to the kerb at its stops
	if absf(lat - want) > 0.05:
		return false
	var data_oneway := false
	for o in net.cfg.get("oneway", []):
		if str(o["road"]) == ln["road"]:
			data_oneway = true
	return lat > 0.5 or (data_oneway and want < 0.0)

func _obb_gap(a: Vehicle, b: Vehicle) -> float:
	# separating-axis gap between two oriented rectangles (negative = overlap depth)
	var axes := [a.fwd2, TrafficNet.right_of(a.fwd2), b.fwd2, TrafficNet.right_of(b.fwd2)]
	var best := -1e9
	for ax in axes:
		var pa := _proj(a, ax)
		var pb := _proj(b, ax)
		var gap := maxf(pb.x - pa.y, pa.x - pb.y)
		best = maxf(best, gap)
	return best

func _gap_rect(pa: Vector2, da: Vector2, la: float, wa: float, pb: Vector2, db: Vector2, lb: float, wb: float) -> float:
	var axes := [da, TrafficNet.right_of(da), db, TrafficNet.right_of(db)]
	var best := -1e9
	for ax in axes:
		var ca := pa.dot(ax)
		var ea := absf(da.dot(ax)) * la + absf(TrafficNet.right_of(da).dot(ax)) * wa
		var cb := pb.dot(ax)
		var eb := absf(db.dot(ax)) * lb + absf(TrafficNet.right_of(db).dot(ax)) * wb
		best = maxf(best, maxf((cb - eb) - (ca + ea), (ca - ea) - (cb + eb)))
	return best

func _proj(c: Vehicle, ax: Vector2) -> Vector2:
	var ctr := c.pos2.dot(ax)
	var ext := absf(c.fwd2.dot(ax)) * c.half_len + absf(TrafficNet.right_of(c.fwd2).dot(ax)) * c.half_w
	return Vector2(ctr - ext, ctr + ext)

func _check_lanes(net: TrafficNet) -> void:
	var steps := 0
	var worst := 0.0
	var where := ""
	for ln in net.lanes:
		var a: Vector2 = ln["a"]
		var d: Vector2 = ln["dir"]
		var prev_y := TownData.ground_y(a.x, a.y)
		var s := 1.0
		while s <= float(ln["len"]):
			var p := a + d * s
			var y := TownData.ground_y(p.x, p.y)
			var dy := absf(y - prev_y)
			if dy > worst:
				worst = dy
				where = "%s %s" % [ln["road"], str(p)]
			if dy > 0.3:
				steps += 1
			prev_y = y
			s += 1.0
	for mv in net.moves:
		var pts: PackedVector2Array = mv["pts"]
		for i in range(1, pts.size()):
			var dy2 := absf(TownData.ground_y(pts[i].x, pts[i].y) - TownData.ground_y(pts[i - 1].x, pts[i - 1].y))
			if dy2 > worst:
				worst = dy2
				where = "move %d %s" % [mv["id"], str(pts[i])]
			if dy2 > 0.3:
				steps += 1
	ok(steps == 0, "lanes + turns follow the ground smoothly (worst step %.2f m at %s)" % [worst, where])

func _check_clear(net: TrafficNet) -> void:
	await _frames(2)
	var space: PhysicsDirectSpaceState3D = m.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.9, 1.0, 1.4)
	q.shape = box
	q.collision_mask = 1
	var hits := {}
	var cnt := {"hits": 0, "samples": 0}
	var test := func(p: Vector2, d: Vector2, label: String) -> void:
		var y := TownData.ground_y(p.x, p.y)
		q.transform = Transform3D(Basis(Vector3.UP, atan2(d.x, d.y)), Vector3(p.x, y + 0.95, p.y))
		var res := space.intersect_shape(q, 4)
		cnt["samples"] += 1
		for h in res:
			var col: Object = h["collider"]
			var nm := str(col.get_parent().name if col is Node and (col as Node).get_parent() else "?") + "/" + str((col as Node).name if col is Node else "?")
			cnt["hits"] += 1
			if hits.size() < 12:
				var info := ""
				if col is CollisionObject3D:
					for ch in (col as Node).get_children():
						if ch is CollisionShape3D and (ch as CollisionShape3D).shape is BoxShape3D:
							info = " box %s at %s rot %s" % [str(((ch as CollisionShape3D).shape as BoxShape3D).size), str((ch as Node3D).global_position.snapped(Vector3(0.1, 0.1, 0.1))), str((ch as Node3D).global_rotation_degrees.snapped(Vector3(1, 1, 1)))]
				hits[label + " " + str(p.snapped(Vector2(0.1, 0.1))) + " y%.2f" % y] = nm + info
	for ln in net.lanes:
		var s := 0.0
		while s <= float(ln["len"]):
			test.call((ln["a"] as Vector2) + (ln["dir"] as Vector2) * s, ln["dir"], "lane %d %s" % [ln["id"], ln["road"]])
			s += 1.5
	for mv in net.moves:
		var pts: PackedVector2Array = mv["pts"]
		for i in range(1, pts.size(), 2):
			test.call(pts[i], (pts[i] - pts[i - 1]).normalized(), "move %d" % mv["id"])
	if int(cnt["hits"]) > 0:
		note("lane obstructions: " + str(hits))
	ok(int(cnt["hits"]) == 0, "no building / prop collider in any lane or turn (%d samples, %d hits)" % [int(cnt["samples"]), int(cnt["hits"])])

func _pick_car_with_room(net: TrafficNet, ahead: float) -> Vehicle:
	var best: Vehicle = null
	var best_room := 0.0
	for c in tr.cars:
		var d := c.driver as TrafficAIDriver
		if d == null or d.kind() == "shuttle" or d.pieces[0]["kind"] != "lane":
			continue
		var room := float(d.pieces[0]["len"]) - d.s - c.half_len
		if room > ahead and room > best_room and c.pos2.distance_to(Vector2(m.player.global_position.x, m.player.global_position.z)) > 0.0:
			best = c
			best_room = room
	return best

func _place_jules(p: Vector2, heading: float) -> void:
	var y := TownData.ground_y(p.x, p.y) + 0.1
	m.player.stand_up(Vector3(p.x, y, p.y))
	m.player.velocity = Vector3.ZERO
	m.player.heading = heading
	m.player.model.rotation.y = heading

func _jules_standing(net: TrafficNet) -> void:
	tr.set_density("low")
	await _frames(30)
	var car := _pick_car_with_room(net, 34.0)
	if car == null:
		ok(false, "found a car with 34 m of open lane ahead")
		return
	var d := car.driver as TrafficAIDriver
	var ln: Dictionary = net.lanes[d.pieces[0]["id"]]
	var jp: Vector2 = car.front2() + (ln["dir"] as Vector2) * 26.0
	_place_jules(jp, 0.0)
	var h0 := int(tr.stats["honks"])
	var min_gap := 99.0
	var stopped := false
	for f in 9 * 60:
		await physics_frame
		var pp := Vector2(m.player.global_position.x, m.player.global_position.z)
		var gap := (pp - car.pos2).dot(car.fwd2) - car.half_len - 0.45
		if absf(TrafficNet.right_of(car.fwd2).dot(pp - car.pos2)) < car.half_w + 0.5:
			min_gap = minf(min_gap, gap)
		if car.speed < 0.05 and gap < 6.0:
			stopped = true
	var moved := Vector2(m.player.global_position.x, m.player.global_position.z).distance_to(jp)
	note("standing: car %s gap %.2f m, speed %.2f, honks +%d, Jules moved %.2f m, obs %s" % [car.name, min_gap, car.speed, int(tr.stats["honks"]) - h0, moved, str(tr.obs())])
	ok(stopped and min_gap >= 1.0, "car stops for Jules standing in its lane (closest %.2f m, never touches)" % min_gap)
	ok(int(tr.stats["honks"]) > h0, "it honks at him")
	ok(tr.stopped_for_player(), "obs.stopped_for_player while it waits")
	ok(moved < 0.3, "Jules isn't pushed (%.2f m)" % moved)
	# step off the road: the car pulls away again
	var side: Vector2 = jp + TrafficNet.right_of(car.fwd2) * 7.0
	_place_jules(side, 0.0)
	var resumed := false
	for f in 6 * 60:
		await physics_frame
		if car.speed > 2.0:
			resumed = true
			break
	ok(resumed, "Jules steps onto the sidewalk -> the car drives on")

func _jules_skating(net: TrafficNet) -> void:
	await _frames(20)
	var car := _pick_car_with_room(net, 40.0)
	if car == null:
		ok(false, "found a car for the skating test")
		return
	var d := car.driver as TrafficAIDriver
	var ln: Dictionary = net.lanes[d.pieces[0]["id"]]
	var dir: Vector2 = ln["dir"]
	var jp: Vector2 = car.front2() + dir * 18.0
	var hd := atan2(dir.x, dir.y)
	_place_jules(jp, hd)
	if m.player.board_state == "carry":
		m.player.board_action()
	m.player.heading = hd
	m.player.speed = 3.0
	var h0 := int(tr.stats["honks"])
	var min_gap := 99.0
	for f in 7 * 60:
		await physics_frame
		var pp := Vector2(m.player.global_position.x, m.player.global_position.z)
		if absf(TrafficNet.right_of(car.fwd2).dot(pp - car.pos2)) < car.half_w + 0.5:
			min_gap = minf(min_gap, (pp - car.pos2).dot(car.fwd2) - car.half_len - 0.45)
	note("skating: board %s, car gap %.2f m, car speed %.2f, honks +%d" % [m.player.board_state, min_gap, car.speed, int(tr.stats["honks"]) - h0])
	ok(m.player.board_state == "ride", "Jules rides his board down the lane")
	ok(min_gap >= 0.5, "car follows Jules on his board without touching him (closest %.2f m)" % min_gap)
	ok(int(tr.stats["honks"]) > h0, "and honks at him")
	if m.player.board_state == "ride":
		m.player.board_action()
	_place_jules(jp + TrafficNet.right_of(dir) * 7.0, 0.0)
	await _frames(30)

func _slam_bail(net: TrafficNet) -> void:
	await _frames(10)
	var car := _pick_car_with_room(net, 1.0)
	if car == null:
		car = tr.cars[0]
	tr.paused_sim = true
	var dir := car.fwd2
	# skate at its rear from 7 m behind, fast
	var jp: Vector2 = car.pos2 - dir * (car.half_len + 7.0)
	var hd := atan2(dir.x, dir.y)
	_place_jules(jp, hd)
	await _frames(2)
	if m.player.board_state == "carry":
		m.player.board_action()
	m.player.heading = hd
	m.player.speed = 9.5
	var bailed := ""
	for f in 120:
		await physics_frame
		for e in m.player.skate_events:
			if str(e.get("kind", "")) == "bail":
				bailed = str(e.get("why", ""))
		if bailed != "":
			break
	tr.paused_sim = false
	note("slam: bail why='%s'" % bailed)
	ok(bailed.contains("car"), "skating into a car at speed bails: '%s'" % bailed)
	await _frames(150)
	_place_jules(jp + TrafficNet.right_of(dir) * 7.0, 0.0)
	if m.player.board_state == "ground":
		m.player.board_state = "carry"
	await _frames(10)

# ------------------------------------------------------------------ systems pass: buses, kerb, pedestrians
## Bus on the right-hand side of its road (Front St east of Ferry Way is a one-way with a kerbside bus lane;
## within 9 m of a crossing it may be mid-turn).
func _bus_right(b: Dictionary) -> bool:
	var p3: Vector3 = b["pos"]
	var p := Vector2(p3.x, p3.z)
	var d3: Vector3 = tr._bus_loop.sample(float(b["s"]))[1]
	var d := Vector2(d3.x, d3.z)
	for n in tr.net.nodes:
		if (n["pos"] as Vector2).distance_to(p) < 9.0:
			return true
	for r in TownData.ROADS:
		var horiz := absf(float(r[1]) - float(r[3])) < 0.01
		if horiz != (absf(d.x) > absf(d.y)):
			continue
		var c: float = float(r[1]) if horiz else float(r[0])
		var along := p.x if horiz else p.y
		var lat_c := (p.y - c) if horiz else (p.x - c)
		if absf(lat_c) > float(r[4]) * 0.5 or along < minf(r[0], r[2]) - 1.0 and horiz or along > maxf(r[0], r[2]) + 1.0 and horiz:
			continue
		if not horiz and (along < minf(r[1], r[3]) - 1.0 or along > maxf(r[1], r[3]) + 1.0):
			continue
		var cl := Vector2(p.x, c) if horiz else Vector2(c, p.y)
		var lat := TrafficNet.right_of(d).dot(p - cl)
		if lat > 0.5:
			return true
		if str(r[5]) == "Front St" and p.x > -63.0 and p.x < 150.0 and d.x > 0.9:
			return true
		return false
	return true

func _bus_tests(net: TrafficNet) -> void:
	var t0 := 0
	while tr.bus_state.is_empty() and t0 < 600:
		await physics_frame
		t0 += 1
	ok(not tr.bus_state.is_empty(), "traffic on: Harbor Transit buses drive physically (%d on the road)" % tr.bus_state.size())
	# a bus at speed on a long straight, no stop line in the next 45 m
	var pick := {}
	for f in 40 * 60:
		await physics_frame
		if f % 20 != 0:
			continue
		for b in tr.bus_info():
			if float(b["v"]) < 5.0:
				continue
			var s: float = b["s"]
			var d0: Vector3 = tr._bus_loop.sample(s)[1]
			var straight := true
			for k in range(5, 50, 5):
				if (tr._bus_loop.sample(s + k)[1] as Vector3).dot(d0) < 0.99:
					straight = false
			var lines := false
			for bn in tr._bus_nodes:
				var dl := tr._wrap(float(bn["s_line"]) - s)
				if dl > -2.0 and dl < 50.0:
					lines = true
			var dc := tr._wrap(0.0 - s)
			if straight and not lines and (dc < -5.0 or dc > 60.0):
				pick = b
				break
		if not pick.is_empty():
			break
	if pick.is_empty():
		ok(false, "found a Harbor Transit bus on an open straight")
		return
	var run: int = pick["run"]
	var s0: float = pick["s"]
	var jp3: Vector3 = tr._bus_loop.sample(s0 + 4.6 + 26.0)[0]
	var jp := Vector2(jp3.x, jp3.z)
	_place_jules(jp, 0.0)
	var min_gap := 99.0
	var stopped := false
	var hit := ""
	for f in 9 * 60:
		await physics_frame
		if not tr.bus_state.has(run):
			break
		var st: Dictionary = tr.bus_state[run]
		var bp3: Vector3 = tr._bus_loop.sample(float(st["s"]))[0]
		var pp := Vector2(m.player.global_position.x, m.player.global_position.z)
		var gap := pp.distance_to(Vector2(bp3.x, bp3.z)) - 4.6 - 0.45
		min_gap = minf(min_gap, gap)
		if float(st["v"]) < 0.05 and gap < 6.0:
			stopped = true
			hit = str(st["hit"])
	var lag0: float = tr._wrap(float(tr.bus_state[run]["sched"]) - float(tr.bus_state[run]["s"])) if tr.bus_state.has(run) else 0.0
	note("bus %d held for Jules: closest %.2f m, stopped %s (why %s), lag %.1f m" % [run, min_gap, stopped, hit, lag0])
	ok(stopped and min_gap >= 1.0 and hit == "player", "a Harbor Transit bus brakes and stops for Jules in its lane (closest %.2f m)" % min_gap)
	_place_jules(jp + TrafficNet.right_of(Vector2((tr._bus_loop.sample(s0)[1] as Vector3).x, (tr._bus_loop.sample(s0)[1] as Vector3).z)) * 7.5, 0.0)
	var resumed := false
	var lag_min := lag0
	for f in 25 * 60:
		await physics_frame
		if not tr.bus_state.has(run):
			break
		var st2: Dictionary = tr.bus_state[run]
		if float(st2["v"]) > 3.0:
			resumed = true
		lag_min = minf(lag_min, tr._wrap(float(st2["sched"]) - float(st2["s"])))
	note("bus %d after Jules stepped aside: resumed %s, lag %.1f -> %.1f m" % [run, resumed, lag0, lag_min])
	ok(resumed, "the bus drives on once Jules steps onto the sidewalk")
	ok(lag_min < lag0 * 0.5, "and catches up with its timetable (lag %.1f -> %.1f m)" % [lag0, lag_min])

## A car coming up behind the shuttle at the kerb: the shuttle waits for it before merging back out.
func _merge_yield_test(net: TrafficNet) -> void:
	# fake the situation deterministically: shuttle at the kerb, done dwelling, a car moving up behind it
	var sh: Vehicle = null
	for c in tr.cars:
		if c.type == "shuttle":
			sh = c
	var shd := sh.driver as TrafficAIDriver
	var other: Vehicle = null
	for c in tr.cars:
		if c != sh:
			other = c
			break
	tr.paused_sim = true
	var keep := [shd.merge_wait, shd.merge_from, shd.merge_len, shd.merge_left, shd.kerb_off]
	shd.merge_wait = true
	shd.merge_from = 1.0
	shd.merge_len = 10.0
	shd.merge_left = 10.0
	shd.kerb_off = 1.0
	var pz := TrafficAIDriver.sample(net, shd.pieces[0], shd.s)
	var keep_pos := other.pos2
	var keep_fwd := other.fwd2
	var keep_v := other.speed
	other.pos2 = (pz[0] as Vector2) - (pz[1] as Vector2) * 14.0
	other.fwd2 = pz[1]
	other.speed = 8.0
	var held := not tr.merge_clear(shd)
	other.speed = 0.0
	var go := tr.merge_clear(shd)
	other.pos2 = keep_pos
	other.fwd2 = keep_fwd
	other.speed = keep_v
	shd.merge_wait = keep[0]
	shd.merge_from = keep[1]
	shd.merge_len = keep[2]
	shd.merge_left = keep[3]
	shd.kerb_off = keep[4]
	tr.paused_sim = false
	ok(held and go, "kerb merge yields to a moving car behind the shuttle, then pulls out (held %s, clear after %s)" % [held, go])

## A townsperson standing in a car's lane: the car stops short (never touches them).
func _car_stops_for_ped(net: TrafficNet) -> void:
	tr.set_density("low")
	await _frames(30)
	var car := _pick_car_with_room(net, 30.0)
	if car == null or m.town_npcs.is_empty():
		ok(false, "found a car + a townsperson for the pedestrian test")
		return
	var w: TownWalker = m.town_npcs[0]
	var d := car.driver as TrafficAIDriver
	var ln: Dictionary = net.lanes[d.pieces[0]["id"]]
	var wp: Vector2 = car.front2() + (ln["dir"] as Vector2) * 22.0
	w.scene_place(Vector3(wp.x, TownData.ground_y(wp.x, wp.y), wp.y), w._current_spot)
	var min_gap := 99.0
	var stopped := false
	for f in 8 * 60:
		await physics_frame
		var pp := Vector2(w.global_position.x, w.global_position.z)
		var gap := (pp - car.pos2).dot(car.fwd2) - car.half_len - 0.4
		min_gap = minf(min_gap, gap)
		if car.speed < 0.05 and gap < 6.0 and d.last_hit == "ped":
			stopped = true
	note("pedestrian in the lane: car %s closest %.2f m, stopped %s (hit %s)" % [car.name, min_gap, stopped, d.last_hit])
	ok(stopped and min_gap >= 2.0, "cars stop for a pedestrian in the road (closest %.2f m)" % min_gap)
	w.release()
	w.place_at(m.clock.minute)
	await _frames(20)

## A walker on a crosswalk a car's next turn runs over: the car waits at its line, then goes once it's clear.
func _car_yields_at_crosswalk(net: TrafficNet) -> void:
	var y0 := int(tr.stats["ped_yields"])
	var car: Vehicle = null
	var cw := -1
	for f in 30 * 60:
		await physics_frame
		for c in tr.cars:
			var d := c.driver as TrafficAIDriver
			if d.kind() == "shuttle" or d.pieces.size() < 2 or d.pieces[0]["kind"] != "lane" or d.pieces[1]["kind"] != "move":
				continue
			var room := float(d.pieces[0]["len"]) - d.s - c.half_len
			var lst: Array = tr.move_cw.get(d.pieces[1]["id"], [])
			var lead := true
			for c2 in tr.cars:
				var d3 := c2.driver as TrafficAIDriver
				if c2 != c and d3.pieces.size() > 0 and d3.pieces[0]["kind"] == "lane" and d3.pieces[0]["id"] == d.pieces[0]["id"] and d3.s > d.s:
					lead = false
			if lead and room > 15.0 and room < 30.0 and not lst.is_empty() and not d.granted.has(d.pieces[1]["id"]):
				car = c
				cw = int(lst[0][0])
				break
		if car:
			break
	if car == null:
		ok(false, "found a car heading for a crosswalk")
		return
	if not tr.cw_occ.has(cw):
		tr.cw_occ[cw] = {}
	tr.cw_occ[cw]["test_walker"] = true
	var d2 := car.driver as TrafficAIDriver
	var mv: int = d2.pieces[1]["id"]
	var held := false
	var last_ref := ""
	for f in 20 * 60:
		await physics_frame
		last_ref = d2.refusal
		if d2.v < 0.05 and d2.refusal == "ped" and not d2.granted.has(mv):
			held = true
			for g in 90:
				await physics_frame
			break
		if d2.granted.has(mv) or d2.pieces[0]["id"] != d2.pieces[0]["id"]:
			break
	if not held:
		note("crosswalk test: not held, last refusal '%s', granted %s, v %.2f" % [last_ref, d2.granted.has(mv), d2.v])
	tr.cross_leave("test_walker", cw)
	var went := false
	for f in 20 * 60:
		await physics_frame
		if d2.granted.has(mv) or d2.pieces[0]["id"] == mv:
			went = true
			break
	note("crosswalk %d (%s) yield: held %s, went after %s, ped_yields +%d" % [cw, tr.cw_kind(cw), held, went, int(tr.stats["ped_yields"]) - y0])
	ok(held and int(tr.stats["ped_yields"]) > y0, "a car waits at its line while a pedestrian is on the crosswalk its turn crosses")
	ok(went, "and goes once the crosswalk is clear")

func _offline(seed_v: int) -> String:
	var t := Traffic.new()
	t.cfg = TrafficNet.load_cfg()
	t.max_active = int(t.cfg.get("max_active", 32))
	t._reset_stats()
	t.net = tr.net
	t.seed_base = seed_v
	t.paused_sim = true
	t.fixed_cam = Vector3.ZERO
	root.add_child(t)
	t.set_density("medium")
	for i in 2400:
		t.step_sim(1.0 / 60.0)
	var s := ""
	for c in t.cars:
		s += "%d:%.4f,%.4f,%.4f;" % [c.car_id, c.pos2.x, c.pos2.y, c.speed]
	var h := s.md5_text()
	note("offline seed %d stats %s" % [seed_v, str(t.stats)])
	t.queue_free()
	await process_frame
	return h

# ------------------------------------------------------------------ rendered stills
func _cam_at(pos: Vector3, look: Vector3, fov := 55.0) -> void:
	var cam: Camera3D = m.get_node_or_null("TrafficShotCam")
	if cam == null:
		cam = Camera3D.new()
		cam.name = "TrafficShotCam"
		m.add_child(cam)
	cam.fov = fov
	cam.global_position = pos
	cam.look_at(look, Vector3.UP)
	cam.current = true

func _shot(name: String) -> void:
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var p := shot_dir.path_join(name)
	img.save_png(p)
	print("TRAFFIC_STILL saved ", p)

func _count_near(p: Vector2, r: float) -> int:
	var n := 0
	for c in tr.cars:
		if c.pos2.distance_to(p) < r:
			n += 1
	return n

func _stills() -> void:
	m.clock.paused = true
	m._set_time(13 * 60.0 + 20.0)
	m.player.stand_up(Vector3(-30, 0.1, -12))
	m.hud_clock.get_parent().visible = false
	for ch in m.find_children("*", "CanvasLayer", true, false):
		(ch as CanvasLayer).visible = false
	tr.set_density("high")
	# 1. Cafe Row in daylight with several cars
	_cam_at(Vector3(-34, 3.6, 3.2), Vector3(4, 0.8, 5.6), 58.0)
	for f in 60 * 60:
		await physics_frame
		if f > 300 and _count_near(Vector2(-5, 5), 32.0) >= 3:
			break
	await _shot("traffic_cafe_row_day.png")
	# 2. the signalised crossing at Front St / Dock Rd with the shuttle at its Cafe Row stop
	var sh: Vehicle = null
	for c in tr.cars:
		if c.type == "shuttle":
			sh = c
	_cam_at(Vector3(-9, 4.2, 2.6), Vector3(30, 1.2, 5.4), 58.0)
	for f in 150 * 60:
		await physics_frame
		var dv := sh.driver as TrafficAIDriver
		if dv.at_stop == "Cafe Row" and dv.dwell_t > 1.0:
			break
	await _shot("traffic_shuttle_stop_and_signal.png")
	# 3. a car held for Jules on his board in the lane
	var net := tr.net
	var car: Vehicle = null
	for f in 60 * 60:
		await physics_frame
		car = null
		for c in tr.cars:
			var d := c.driver as TrafficAIDriver
			if c.type in ["sedan", "hatchback"] and d.pieces[0]["kind"] == "lane" and net.lanes[d.pieces[0]["id"]]["road"] == "Front St" and c.pos2.x > -60.0 and c.pos2.x < -20.0 and c.fwd2.x > 0.9:
				car = c
		if car:
			break
	if car:
		var jp := car.front2() + car.fwd2 * 9.0
		_place_jules(jp, atan2(-car.fwd2.x, -car.fwd2.y))
		if m.player.board_state == "carry":
			m.player.board_action()
		m.player.heading = atan2(-car.fwd2.x, -car.fwd2.y)
		m.player.speed = 0.0
		for f in 6 * 60:
			await physics_frame
		var pj: Vector3 = m.player.global_position
		_cam_at(pj + Vector3(-3.0, 2.4, -6.5), Vector3((pj.x + car.global_position.x) * 0.5, 0.9, (pj.z + car.global_position.z) * 0.5), 55.0)
		await _frames(4)
		await _shot("traffic_car_waits_for_jules.png")
	# 4. dusk: headlights + tail lamps
	m._set_time(20 * 60.0 + 50.0)
	if m.player.board_state == "ride":
		m.player.board_action()
	m.player.stand_up(Vector3(-30, 0.1, -12))
	_cam_at(Vector3(30, 3.6, 3.4), Vector3(-6, 0.9, 5.0), 58.0)
	for f in 40 * 60:
		await physics_frame
		if f > 120 and _count_near(Vector2(10, 5), 35.0) >= 3:
			break
	await _frames(40)
	await _shot("traffic_front_st_dusk.png")
