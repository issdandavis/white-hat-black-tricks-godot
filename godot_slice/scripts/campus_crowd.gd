class_name CampusCrowd
extends Node
## v8: the College Hill crowd + campus polish.
## A pool of student walkers on a small walkway graph between the academy doors, the
## dorms, the Rec Center, the bus stop and the Hill Stairs. How many are out follows
## the day: a rush at class changes, a trickle during class, a few night owls.
## Only walkers near the camera animate; far ones just slide; off-campus they all sleep.
## Polish: a TODAY board on the quad, house banners, warm door lamps at night, a bell.

const POOL := 24
# walkway graph (x, z); y comes from TownData.ground_y
const NODES := {
	"fw": Vector2(8, -163), "f28": Vector2(28, -163), "f40": Vector2(40, -163), "f52": Vector2(52, -163),
	"f60": Vector2(60, -163), "f72": Vector2(72, -163), "f107": Vector2(107, -163), "f117": Vector2(117.5, -163),
	"fe": Vector2(140, -163), "rec": Vector2(8, -186), "bw": Vector2(8, -243), "bmk": Vector2(-4, -243),
	"bch": Vector2(60, -243), "bm": Vector2(72, -243), "be": Vector2(140, -243), "ebus": Vector2(140, -200),
	"stairs": Vector2(60, -151), "ramp": Vector2(144, -156),
}
const EDGES := [["fw", "f28"], ["f28", "f40"], ["f40", "f52"], ["f52", "f60"], ["f60", "f72"], ["f72", "f107"],
	["f107", "f117"], ["f117", "fe"], ["fw", "rec"], ["rec", "bw"], ["bmk", "bw"], ["bw", "bch"], ["bch", "bm"],
	["bm", "be"], ["f72", "bm"], ["fe", "ebus"], ["ebus", "be"], ["f60", "stairs"], ["fe", "ramp"]]
# places: id -> [door point, graph node, kind]
const PLACES := {
	"lecture": [Vector2(28, -187.0), "f28", "door"], "commons": [Vector2(40, -187.5), "f40", "door"],
	"library": [Vector2(52, -187.0), "f52", "door"], "lab": [Vector2(107, -168.0), "f107", "door"],
	"counselor": [Vector2(117.5, -168.0), "f117", "door"], "rec": [Vector2(2.5, -186), "rec", "door"],
	"cedar": [Vector2(60, -266.5), "bch", "door", "Cedar Hall"], "dive": [Vector2(-4, -266.0), "bmk", "door", "Dive Lab"],
	"bus": [Vector2(157.5, -200), "ebus", "edge", "College Hill stop"], "stairs": [Vector2(60, -135), "stairs", "edge"],
	"ramp": [Vector2(144, -128), "ramp", "edge"], "quad": [Vector2(84, -175), "f72", "hang"],
	"quad2": [Vector2(36, -172), "f40", "hang"],
}
# Dec 11 systems pass: places across a road (Cedar Hall, the Dive Lab, the College Hill bus stop) are reached
# over a mid-block crosswalk (PLACES[...][3] = its name in data/traffic_lanes.json); students wait at the kerb
# until the street says go (Traffic.cross_enter), and the walkway ramp node sits on the sidewalk now.
const LOOKS := [
	[Color(0.85, 0.35, 0.3), "bun", Color(0.62, 0.42, 0.3), Color(0.1, 0.07, 0.06), ""],
	[Color(0.25, 0.55, 0.85), "short", Color(0.9, 0.72, 0.58), Color(0.55, 0.35, 0.15), "glasses"],
	[Color(0.4, 0.75, 0.45), "spiky", Color(0.45, 0.3, 0.22), Color(0.05, 0.05, 0.05), ""],
	[Color(0.95, 0.75, 0.3), "long", Color(0.8, 0.6, 0.45), Color(0.2, 0.1, 0.08), "headphones"],
	[Color(0.6, 0.4, 0.8), "buzz", Color(0.7, 0.5, 0.38), Color(0.1, 0.08, 0.06), ""],
	[Color(0.3, 0.3, 0.35), "long", Color(0.95, 0.8, 0.68), Color(0.9, 0.75, 0.4), ""],
	[Color(0.9, 0.5, 0.65), "short", Color(0.55, 0.38, 0.28), Color(0.08, 0.06, 0.05), "glasses"],
	[Color(0.2, 0.65, 0.65), "bun", Color(0.85, 0.66, 0.52), Color(0.35, 0.2, 0.1), ""],
]
const BANNERS := [
	["HERMES DELIVERS\n(office hours 9-5)", Color(1.0, 0.82, 0.3)],
	["KNIGHTS OF THE\nKEYBOARD", Color(0.3, 0.85, 1.0)],
	["ATHENA SAYS:\nCITE YOUR SOURCES", Color(0.95, 0.45, 0.75)],
	["ICARUS: CHECK YOUR\nWAX AND YOUR BOUNDS", Color(1.0, 0.6, 0.3)],
	["FIRST-YEARS: EARN\nYOUR DIVE LICENSE", Color(0.55, 1.0, 0.6)],
	["SANDBOX ONLY.\nPUNCH UP.", Color(0.8, 0.7, 1.0)],
]

var main: Node
var walkers: Array = []     # dicts: m (PersonModel), on, path (Array[Vector3]), speed, wait, dest, near
var adj := {}
var _rng := RandomNumberGenerator.new()
var _plan_t := 0.0
var _board: Label3D
var _board_min := -1
var _lamps: Array[OmniLight3D] = []
var _last_bell := -1
var active_count := 0
var target_count := 0
var on_campus := false
var log_events: Array = []

var disabled := false

func setup(m: Node) -> CampusCrowd:
	main = m
	disabled = "--no-crowd" in OS.get_cmdline_user_args()
	if disabled:
		return self
	_rng.seed = 1979
	for k in NODES:
		adj[k] = []
	for e in EDGES:
		adj[e[0]].append(e[1])
		adj[e[1]].append(e[0])
	var root := Node3D.new()
	root.name = "CampusCrowd"
	main.add_child(root)
	for i in POOL:
		var l: Array = LOOKS[i % LOOKS.size()]
		var pm := PersonModel.new()
		pm.body_color = (l[0] as Color).lerp(Color(_rng.randf(), _rng.randf(), _rng.randf()), 0.25)
		pm.hair_style = l[1]
		pm.skin = l[2]
		pm.hair = l[3]
		if l[4] != "":
			pm.accessory = l[4]
		pm.pants = [Color(0.2, 0.22, 0.3), Color(0.35, 0.3, 0.25), Color(0.15, 0.15, 0.18)][i % 3]
		pm.build()
		pm.visible = false
		root.add_child(pm)
		walkers.append({"m": pm, "on": false, "path": [], "xw": [], "on_cw": -1, "speed": _rng.randf_range(1.2, 1.7), "wait": 0.0, "dest": "", "near": false, "i": i})
	_build_polish()
	return self

# ------------------------------------------------------------------ density
## How many students are out at this minute (0..POOL).
func density(m: float) -> int:
	if m < 7 * 60 or m >= 23 * 60:
		return 2
	var n := 9 if m < 18 * 60 else (6 if m < 21 * 60 else 4)
	for c in Academy.CLASSES:
		var s := float(c["start"])
		var e := float(c["end"])
		if (m >= s - 12 and m <= s + 2) or (m >= e - 2 and m <= e + 10):
			return POOL - 2
		if m > s + 2 and m < e - 2:
			n = 5
	return n

## Where a student heads now: classrooms just before a class, outward right after.
func _pick_dest(m: float, from: String) -> String:
	for c in Academy.CLASSES:
		var s := float(c["start"])
		var e := float(c["end"])
		var room: String = {"lecture": "lecture", "lab": "lab", "library": "library"}[c["room"]]
		if m >= s - 12 and m <= s + 2 and _rng.randf() < 0.65:
			return room
		if m >= e - 2 and m <= e + 10 and _rng.randf() < 0.6:
			return ["cedar", "rec", "bus", "stairs", "quad", "commons"][_rng.randi() % 6]
	var keys := PLACES.keys()
	var d: String = keys[_rng.randi() % keys.size()]
	if d == from:
		d = "quad"
	if m >= 21 * 60 and _rng.randf() < 0.6:
		d = ["cedar", "bus", "stairs"][_rng.randi() % 3]
	return d

func _gp(v: Vector2) -> Vector3:
	return Vector3(v.x, TownData.ground_y(v.x, v.y), v.y)

func _route(a: String, b: String) -> Array:
	# BFS on the tiny walkway graph
	var na: String = PLACES[a][1]
	var nb: String = PLACES[b][1]
	var prev := {na: ""}
	var q := [na]
	while not q.is_empty():
		var c: String = q.pop_front()
		if c == nb:
			break
		for n in adj[c]:
			if not prev.has(n):
				prev[n] = c
				q.append(n)
	var chain: Array = []
	var c2 := nb
	while c2 != "":
		chain.push_front(c2)
		c2 = prev.get(c2, "")
	var pts: Array = []
	_last_xw = []
	var ca := _cw_ends(a)
	if not ca.is_empty():
		pts.append(_gp(ca[1]))       # door side kerb
		_last_xw.append(-1)
		pts.append(_gp(ca[2]))       # campus side kerb, over the crosswalk
		_last_xw.append(int(ca[0]))
	for k in chain:
		var v: Vector2 = NODES[k] + Vector2(_rng.randf_range(-1.2, 1.2), _rng.randf_range(-1.0, 1.0))
		pts.append(_gp(v))
		_last_xw.append(-1)
	var door: Vector2 = PLACES[b][0]
	if PLACES[b][2] == "hang":
		door += Vector2(_rng.randf_range(-5, 5), _rng.randf_range(-4, 4))
	var cb := _cw_ends(b)
	if not cb.is_empty():
		pts.append(_gp(cb[2]))
		_last_xw.append(-1)
		pts.append(_gp(cb[1]))
		_last_xw.append(int(cb[0]))
	pts.append(_gp(door))
	_last_xw.append(-1)
	return pts

var _last_xw: Array = []     # crosswalk ids for the path _route() just built (parallel to it)

## [crosswalk id, door-side end, campus-side end] for a place reached over a crosswalk, else [].
func _cw_ends(place: String) -> Array:
	var pl: Array = PLACES[place]
	if pl.size() < 4 or main == null or main.get("traffic") == null or main.traffic.ped == null:
		return []
	for cw in main.traffic.ped.crosswalks:
		if str(cw["name"]) == str(pl[3]):
			var door: Vector2 = pl[0]
			var a: Vector2 = cw["a"]
			var b: Vector2 = cw["b"]
			return [cw["id"], a, b] if a.distance_to(door) < b.distance_to(door) else [cw["id"], b, a]
	return []

func _set_path(w: Dictionary, pts: Array) -> void:
	_release(w)
	w["path"] = pts
	w["xw"] = _last_xw.duplicate()

func _release(w: Dictionary) -> void:
	if int(w.get("on_cw", -1)) >= 0 and main.get("traffic") != null:
		main.traffic.cross_leave("crowd:%d" % int(w["i"]), int(w["on_cw"]))
	w["on_cw"] = -1

func _spawn(w: Dictionary, m: float, mid := false) -> void:
	var keys := PLACES.keys()
	var from: String = keys[_rng.randi() % keys.size()]
	# right after a class, people pour out of that room
	for c in Academy.CLASSES:
		if m >= float(c["end"]) - 2 and m <= float(c["end"]) + 10 and _rng.randf() < 0.6:
			from = c["room"]
	var to := _pick_dest(m, from)
	if to == from:
		to = "quad"
	var pm: PersonModel = w["m"]
	pm.position = _gp(PLACES[from][0])
	_set_path(w, _route(from, to))
	w["dest"] = to
	w["on"] = true
	w["wait"] = 0.0
	if mid and w["path"].size() > 1:
		# catching up after a time jump: start somewhere along the walk
		var k := _rng.randi_range(0, w["path"].size() - 2)
		var a: Vector3 = w["path"][k]
		var b: Vector3 = w["path"][k + 1]
		pm.position = a.lerp(b, _rng.randf())
		w["path"] = w["path"].slice(k + 1)
		w["xw"] = (w["xw"] as Array).slice(k + 1)
		# don't start in the middle of a road: skip ahead past a crosswalk we'd be standing on
		if not (w["xw"] as Array).is_empty() and int(w["xw"][0]) >= 0:
			pm.position = w["path"][0]
			w["path"] = w["path"].slice(1)
			w["xw"] = (w["xw"] as Array).slice(1)
	pm.visible = true

# ------------------------------------------------------------------ tick
func tick(delta: float, cam_pos: Vector3) -> void:
	if disabled:
		return
	var m: float = main.clock.minute
	on_campus = cam_pos.x > -90 and cam_pos.x < 215 and cam_pos.z > -340 and cam_pos.z < -100 and cam_pos.y < 400
	if main.academy and main.academy.current != "":
		on_campus = false
	_tick_polish(m)
	if not on_campus:
		for w in walkers:
			if w["m"].visible:
				w["m"].visible = false
			_release(w)
		return
	target_count = density(m)
	active_count = 0
	for w in walkers:
		if w["on"]:
			active_count += 1
	_plan_t -= delta
	if _plan_t <= 0.0:
		_plan_t = 0.35
		var gap := target_count - active_count
		var burst := gap > 4
		for w in walkers:
			if gap <= 0:
				break
			if not w["on"]:
				_spawn(w, m, burst)
				active_count += 1
				gap -= 1
				if not burst:
					break
	for w in walkers:
		if not w["on"]:
			continue
		var pm: PersonModel = w["m"]
		var d := pm.global_position.distance_to(cam_pos)
		pm.visible = d < 120.0
		var path: Array = w["path"]
		if w["wait"] > 0.0:
			w["wait"] -= delta
			if pm.visible and d < 45.0:
				pm.animate(delta, 0.0)
			if w["wait"] <= 0.0:
				# hang out over: go somewhere new (or head inside if the crowd should thin)
				if active_count > target_count:
					w["on"] = false
					pm.visible = false
					active_count -= 1
				else:
					var nd := _pick_dest(m, w["dest"])
					_set_path(w, _route(w["dest"], nd))
					w["dest"] = nd
			continue
		if path.is_empty():
			var kind: String = PLACES[w["dest"]][2]
			if kind == "hang" or (kind == "door" and active_count <= target_count and _rng.randf() < 0.35):
				w["wait"] = _rng.randf_range(4.0, 12.0)
			else:
				# walks in through the door / off campus
				w["on"] = false
				pm.visible = false
				active_count -= 1
			continue
		var nxt: Vector3 = path[0]
		var xw: Array = w["xw"]
		if xw.size() != path.size():
			xw.clear()
			for _i in path.size():
				xw.append(-1)
		var cw: int = xw[0]
		if cw >= 0 and int(w["on_cw"]) != cw and main.get("traffic") != null:
			if main.traffic.cross_enter("crowd:%d" % int(w["i"]), cw, float(w["speed"])):
				w["on_cw"] = cw
			else:
				if pm.visible and d < 45.0:
					pm.animate(delta, 0.0)
				continue
		var to := nxt - pm.position
		to.y = 0.0
		var step: float = w["speed"] * delta
		if to.length() <= step:
			pm.position = nxt
			path.pop_front()
			xw.pop_front()
			if cw >= 0 and int(w["on_cw"]) == cw:
				_release(w)
		else:
			pm.position += to.normalized() * step
			pm.position.y = lerpf(pm.position.y, TownData.ground_y(pm.position.x, pm.position.z), 0.3)
			pm.rotation.y = lerp_angle(pm.rotation.y, atan2(to.x, to.z), minf(1.0, delta * 8.0))
		if pm.visible and d < 45.0:
			pm.animate(delta, w["speed"])

# ------------------------------------------------------------------ polish
func _build_polish() -> void:
	var w: WorldBuilder = main.world
	var root := Node3D.new()
	root.name = "CampusPolish"
	var ch: Node3D = main.town.chunks.get("college", main.world.root)
	ch.add_child(root)
	# TODAY board on the quad, by the Hill Stairs
	var kp := _gp(Vector2(70, -156))
	var k := Node3D.new()
	k.position = kp
	root.add_child(k)
	w.box(k, Vector3(3.4, 2.2, 0.18), Vector3(0, 1.9, 0), Color(0.12, 0.1, 0.2), true)
	w.box(k, Vector3(3.6, 0.12, 0.3), Vector3(0, 3.06, 0), AcademyRooms.GOLD, false, 0.8)
	w.box(k, Vector3(0.14, 0.9, 0.14), Vector3(-1.4, 0.45, 0), Color(0.3, 0.3, 0.35), false)
	w.box(k, Vector3(0.14, 0.9, 0.14), Vector3(1.4, 0.45, 0), Color(0.3, 0.3, 0.35), false)
	var t := w.make_sign(k, "HARBOR STATE · TODAY", Vector3(0, 2.75, 0.11), AcademyRooms.GOLD, 26, 0.0)
	t.visibility_range_end = 70.0
	_board = w.make_sign(k, "", Vector3(0, 1.85, 0.11), Color(0.85, 1.0, 1.0), 15, 0.0)
	_board.visibility_range_end = 40.0
	# banners on poles along the front walk
	var xs := [16.0, 46.0, 66.0, 92.0, 126.0, 34.0]
	for i in BANNERS.size():
		var z := -160.0 if i < 5 else -232.0
		var bp := _gp(Vector2(xs[i], z))
		var b := Node3D.new()
		b.position = bp
		root.add_child(b)
		w.cyl(b, 0.06, 4.6, Vector3(0, 2.3, 0), Color(0.25, 0.25, 0.3))
		w.box(b, Vector3(1.1, 1.6, 0.04), Vector3(0.6, 3.5, 0), BANNERS[i][1], false, 0.25)
		w.box(b, Vector3(1.2, 0.06, 0.06), Vector3(0.6, 4.32, 0), Color(0.9, 0.85, 0.6), false)
		var s1 := w.make_sign(b, BANNERS[i][0], Vector3(0.6, 3.5, 0.04), Color(0.08, 0.06, 0.12), 13, 0.0)
		s1.outline_size = 0
		s1.visibility_range_end = 45.0
		var s2 := w.make_sign(b, BANNERS[i][0], Vector3(0.6, 3.5, -0.04), Color(0.08, 0.06, 0.12), 13, PI)
		s2.outline_size = 0
		s2.visibility_range_end = 45.0
	# warm lamps at the academy doors (no shadows, short range, only on at night)
	for id in Academy.DOORS:
		var dp: Vector3 = Academy.DOORS[id]["door"]
		var l := OmniLight3D.new()
		l.position = Vector3(dp.x, TownData.ground_y(dp.x, dp.z) + 2.7, dp.z + 1.2)
		l.omni_range = 7.0
		l.light_energy = 0.0
		l.light_color = Color(1.0, 0.8, 0.5)
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 60.0
		l.distance_fade_length = 20.0
		root.add_child(l)
		_lamps.append(l)

func _tick_polish(m: float) -> void:
	var mi := int(m)
	if mi != _board_min and _board:
		_board_min = mi
		var ac = main.academy
		if ac:
			_board.text = ac.schedule_text() + "\n\nDive Lab 08:00-23:00 · Counselor 10:00-17:00\nlast bus 23:45 (it stays!)"
		var night: float = 1.0 - main.clock.daylight()
		for l in _lamps:
			l.light_energy = 1.4 * clampf(night * 1.5 - 0.3, 0.0, 1.0)
	# the bell at class start and end (only heard on campus)
	for c in Academy.CLASSES:
		for edge in [int(c["start"]), int(c["end"])]:
			if mi == edge and _last_bell != edge:
				_last_bell = edge
				log_events.append(["bell", edge])
				if on_campus and not main.automation_on():
					main.amb.play("res://audio/sfx/lab/lab_hint_oracle.ogg")
