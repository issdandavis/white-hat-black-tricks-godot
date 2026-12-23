extends SceneTree
## Dec 12 (Phase 0.2): pedestrian pathfinding check on the real main.tscn (-- --day1, clock unpaused, traffic on).
##   graph   : PedNet built (sidewalk nodes, crosswalks), every town walker's planned route keeps to sidewalks
##   adherence: % of walking samples (town walkers + campus crowd) on a carriageway outside a crosswalk band
##   signals : nobody steps onto a signal crosswalk off the walk phase; walkers do wait for it; cross_ok refuses on red
##   contact : 0 ped-car / ped-bus body contacts (point vs car rectangle)
##   avoid   : walking town walkers never closer than 0.35 m to each other; a walker routes around Jules standing
##             on its sidewalk line (never closer than 0.6 m) and still gets where it was going
##   drift   : what walkers lost to waits is paid back (mean owed metres small)
##   Cafe Row: walkers on the Cafe Row block stay off the road too
## Prints PEDS_OK / PEDS_FAIL, PEDS_HASH (two runs must match), PEDS_CHECK PASS n/n (exit 0) or FAIL (exit 1).
## Run: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/pedestrian_check.gd -- --day1
const MAIN_SCENE := "res://scenes/main.tscn"
const RUN_S := 150
var m: Node
var tr: Traffic
var passes := 0
var fails: Array = []

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("PEDS_OK   ", label)
	else:
		fails.append(label)
		print("PEDS_FAIL ", label)

func note(s: String) -> void:
	print("PEDS_NOTE ", s)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("day_one") != null and cs.day_one.active():
			m = cs
			break
	if m == null:
		print("PEDS_CHECK FAIL main scene didn't start FIRST DAY")
		quit(1)
		return
	await _frames(10)
	tr = m.traffic
	tr.ensure_net()
	var pn: PedNet = tr.ped
	var sm := pn.summary()
	note("ped net " + str(sm))
	ok(pn.pts.size() > 40 and pn.crosswalks.size() >= 20, "sidewalk graph built (%d nodes, %d crosswalks)" % [pn.pts.size(), pn.crosswalks.size()])
	ok(TownWalker.streets == tr, "town walkers route through the street graph")
	m.clock.paused = false
	m._set_time(8 * 60.0)
	tr.set_density("medium")
	await _frames(5)
	# a forced red: cross_ok refuses at a signal crossing when the walk phase is off
	var sig_cw := -1
	for cw in pn.crosswalks:
		if tr.cw_kind(cw["id"]) == "signal":
			sig_cw = cw["id"]
			break
	var saw_red := false
	var saw_go := false
	if sig_cw >= 0:
		for f in 60 * 60:
			await physics_frame
			var why := tr.cross_ok(sig_cw, 1.4)
			if not tr.walk_signal(sig_cw, 5.0):
				saw_red = saw_red or why == "signal"
			elif why == "":
				saw_go = true
			if saw_red and saw_go:
				break
	ok(sig_cw >= 0 and saw_red and saw_go, "signal crosswalk %d: refused off the walk phase, open on it" % sig_cw)
	# ---------- the main soak
	var walk_n := 0
	var off_n := 0
	var cr_walk := 0
	var cr_off := 0
	var row_walk := 0
	var row_off := 0
	var contacts := 0
	var close_pp := 0
	var min_pp := 99.0
	var sig_starts := 0
	var red_starts := 0
	var prev_cw := {}
	var last := {}
	var off_where := {}
	var owed_mid := 0.0
	for f in RUN_S * 60:
		await physics_frame
		if f == RUN_S * 30:
			for w in m.town_npcs:
				owed_mid += w._owed / maxf(m.town_npcs.size(), 1)
		for w in m.town_npcs:
			var oc: int = w._on_cw
			var pc: int = prev_cw.get(w, -1)
			if oc >= 0 and pc != oc and tr.cw_kind(oc) == "signal":
				sig_starts += 1
				if not tr.walk_signal(oc, 0.0):
					red_starts += 1
			prev_cw[w] = oc
		if f % 6 != 0:
			continue
		var walkers: Array = []
		for w in m.town_npcs:
			var p: Vector3 = w.position
			var lp: Vector3 = last.get(w, p)
			last[w] = p
			if w.hold or lp.distance_to(p) < 0.01:
				continue
			walkers.append(p)
			walk_n += 1
			var p2 := Vector2(p.x, p.z)
			var off: bool = pn.on_road(p2, 0.3) and pn.crosswalk_at(p2) < 0
			if off:
				off_n += 1
				if off_n % 20 == 1:
					note("off-road %s at %s spot %s path %s" % [w.npc_name, str(p), w._current_spot, str(w._path.slice(0, 3))])
				var key := "%d,%d" % [int(p.x / 10.0) * 10, int(p.z / 10.0) * 10]
				off_where[key] = int(off_where.get(key, 0)) + 1
			if absf(p.x) < 45.0 and absf(p.z) < 26.0:
				row_walk += 1
				if off:
					row_off += 1
		if m.crowd and not m.crowd.disabled:
			for cw in m.crowd.walkers:
				if cw["on"] and (cw["m"] as Node3D).visible:
					var cp: Vector3 = (cw["m"] as Node3D).global_position
					cr_walk += 1
					if pn.on_road(Vector2(cp.x, cp.z), 0.3) and pn.crosswalk_at(Vector2(cp.x, cp.z)) < 0:
						cr_off += 1
		for i in walkers.size():
			for j in range(i + 1, walkers.size()):
				var d: float = Vector2(walkers[i].x - walkers[j].x, walkers[i].z - walkers[j].z).length()
				min_pp = minf(min_pp, d)
				if d < 0.35:
					close_pp += 1
		for pp in tr.people():
			if pp["kind"] == "player":
				continue
			var q: Vector2 = pp["p"]
			for c in tr.cars:
				if c.pos2.distance_to(q) < 4.0 and _rect_d(q, c.pos2, c.fwd2, c.half_len, c.half_w) < 0.15:
					contacts += 1
			for b in tr._buses:
				if (b["p"] as Vector2).distance_to(q) < 6.0 and _rect_d(q, b["p"], b["d"], b["hl"], b["hw"]) < 0.15:
					contacts += 1
	var pct := 100.0 * float(off_n) / maxf(walk_n, 1.0)
	var cpct := 100.0 * float(cr_off) / maxf(cr_walk, 1.0)
	note("walking samples %d (crowd %d), off-road %d (%.2f %%) crowd off %d (%.2f %%); hot spots %s" % [walk_n, cr_walk, off_n, pct, cr_off, cpct, str(off_where)])
	note("ped stats %s, car ped_yields %d" % [str(tr.ped_stats), int(tr.stats["ped_yields"])])
	ok(walk_n > 2000, "walkers actually walked (%d samples)" % walk_n)
	ok(pct < 1.0, "sidewalk adherence: %.2f %% of walking time in the road outside crosswalks (< 1 %%)" % pct)
	ok(cpct < 1.0, "campus crowd adherence: %.2f %%" % cpct)
	ok(row_off == 0 and row_walk > 0, "Cafe Row block: %d walking samples, %d in the road" % [row_walk, row_off])
	ok(red_starts == 0, "nobody starts a signal crossing off the walk phase (%d signal starts)" % sig_starts)
	ok(int(tr.ped_stats.get("cross_wait_signal", 0)) > 0, "walkers wait for the walk signal (%d waiting ticks)" % int(tr.ped_stats.get("cross_wait_signal", 0)))
	ok(int(tr.ped_stats.get("cross_ok", 0)) > 10, "walkers do cross (%d crossings)" % int(tr.ped_stats.get("cross_ok", 0)))
	ok(contacts == 0, "no ped-car / ped-bus contact (%d)" % contacts)
	ok(close_pp == 0, "walking townsfolk keep apart (closest %.2f m)" % min_pp)
	var owed := 0.0
	var waited := 0.0
	for w in m.town_npcs:
		owed += w._owed
		waited += w.waited_s
	owed /= maxf(m.town_npcs.size(), 1)
	var late_min: float = owed / 1.6 * m.clock.rate()
	note("mean owed %.2f m at the end (%.2f m half-way), ~%.1f game min behind on average; total waited %.1f s over %d walkers" % [owed, owed_mid, late_min, waited, m.town_npcs.size()])
	ok(owed <= owed_mid + 2.0, "schedule drift stays bounded: waits are paid back by hurrying (owed %.2f m -> %.2f m)" % [owed_mid, owed])
	await _jules_test()
	var s := ""
	for w in m.town_npcs:
		s += "%s:%.3f,%.3f;" % [w.npc_name, w.position.x, w.position.z]
	print("PEDS_HASH ", s.md5_text())
	if fails.is_empty():
		print("PEDS_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("PEDS_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)

static func _rect_d(q: Vector2, c: Vector2, f: Vector2, hl: float, hw: float) -> float:
	var rel := q - c
	var a := absf(rel.dot(f)) - hl
	var b := absf(rel.dot(Vector2(-f.y, f.x))) - hw
	return Vector2(maxf(a, 0.0), maxf(b, 0.0)).length() + minf(maxf(a, b), 0.0)

## Jules stands on a walker's sidewalk line a few metres ahead: the walker steps around him.
func _jules_test() -> void:
	var w: TownWalker = null
	var ahead := Vector3.ZERO
	for f in 60 * 30:
		await physics_frame
		for c in m.town_npcs:
			if c.hold or c.far or c._path.is_empty() or c._on_cw >= 0:
				continue
			var nx: Vector3 = c._path[0]
			var d := Vector2(nx.x - c.position.x, nx.z - c.position.z)
			if d.length() > 10.0 and not tr.ped.on_road(Vector2(c.position.x, c.position.z)):
				w = c
				ahead = c.position + Vector3(d.normalized().x, 0, d.normalized().y) * 4.0
				break
		if w:
			break
	if w == null:
		ok(false, "found a walker on a long sidewalk stretch for the Jules test")
		return
	m.player.stand_up(Vector3(ahead.x, TownData.ground_y(ahead.x, ahead.z) + 0.1, ahead.z))
	var mn := 99.0
	var p0: Vector3 = w.position
	for f in 60 * 8:
		await physics_frame
		var pp: Vector3 = m.player.global_position
		mn = minf(mn, Vector2(pp.x - w.position.x, pp.z - w.position.z).length())
		if f % 60 == 0:
			note("jt f%d w %s side %.2f path0 %s cw %s player %s ppl %d" % [f, str(w.position), w._side, str(w._path[0]) if not w._path.is_empty() else "-", str(w._path_cw.slice(0, 2)), str(pp), tr.people().size()])
	var moved := Vector2(w.position.x - p0.x, w.position.z - p0.z).length()
	note("Jules test: %s passed Jules at %.2f m, moved %.1f m in 8 s" % [w.npc_name, mn, moved])
	ok(mn >= 0.6, "a walker steps around Jules on the sidewalk (closest %.2f m)" % mn)
	ok(moved > 5.0, "and keeps going (%.1f m in 8 s)" % moved)
