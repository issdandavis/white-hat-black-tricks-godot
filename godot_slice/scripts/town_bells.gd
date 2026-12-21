class_name TownBells
extends Node
## Dec 21 charm pass (Fable II research borrow 5): bells and chimes that make town time feel shared.
## - Campus: the CC0 campus class bell (assets/audio/skatepark/sfx_campus_class_bell.ogg) rings as a
##   3D sound from the quad at every class start/end, plus a lighter hour chime on the hour 08:00-20:00.
## - Tide Clock on the end of the pier: a deep harbour bell on every hour, 07:00-22:00.
## - Bus stops (Cafe Row, Old Mill Square, Ferry Landing): a small PA ding and a sign with the next bus.
## All sounds are 3D emitters on the Ambience bus, so they fade with distance. Reads the clock only;
## it never changes time, buses or routines. Big clock jumps (T skip, sleep) ring at most once per kind.

const CAMPUS_BELL := "res://assets/audio/skatepark/sfx_campus_class_bell.ogg"
const CAMPUS_HOUR := "res://audio/sfx/charm/campus_hour_chime.wav"
const TIDE_BELL := "res://audio/sfx/charm/tide_clock_bell.wav"
const PA_DING := "res://audio/sfx/charm/bus_stop_pa_ding.wav"
const PA_STOPS := ["Cafe Row", "Old Mill Square", "Ferry Landing"]

var main: Node
var campus_bell: AudioStreamPlayer3D
var campus_hour: AudioStreamPlayer3D
var tide_bell: AudioStreamPlayer3D
var pa: Dictionary = {}          # stop name -> {player, label, s, cafe}
var last_minute := -1.0
var rung: Array = []             # log: ["campus_bell", minute] etc, read by the charm check
var _pa_announced: Dictionary = {}
var _pa_tick := 0.0

func setup(m: Node) -> TownBells:
	main = m
	if "--no-charm" in OS.get_cmdline_user_args():
		return self
	var gy := TownData.ground_y(70.0, -156.0)
	campus_bell = _emitter(CAMPUS_BELL, Vector3(70.0, gy + 6.0, -170.0), -2.0, 150.0)
	campus_hour = _emitter(CAMPUS_HOUR, Vector3(70.0, gy + 6.0, -170.0), -4.0, 130.0)
	tide_bell = _emitter(TIDE_BELL, Vector3(-150.0, 11.5, 150.0), -1.0, 170.0)
	var loop: BusLoop = main.beats.loop
	for s in TownData.BUS_STOPS:
		if not (str(s[0]) in PA_STOPS):
			continue
		var w := Vector3(s[3], 0, s[4])
		w.y = TownData.ground_y(w.x, w.z)
		var toward := Vector3(s[1], w.y, s[2]) - w
		toward.y = 0.0
		toward = toward.normalized()
		var cafe: bool = str(s[0]) == "Cafe Row"
		# shelter back wall is on the side away from the road for town shelters; Cafe Row's back glass is at -z
		var lbl := Label3D.new()
		lbl.font_size = 22
		lbl.pixel_size = 0.006
		lbl.modulate = Color(1.0, 0.9, 0.55)
		lbl.outline_size = 8
		lbl.visibility_range_end = 24.0
		main.world.root.add_child(lbl)
		# a small dark PA board on its own post beside the shelter, facing the pavement
		# a small dark PA board on its own post on the pavement in front of the shelter, facing the pavement
		var spot := Vector2.INF
		for c in [w + toward * 2.3 + toward.cross(Vector3.UP) * 2.6, w + toward * 2.3 - toward.cross(Vector3.UP) * 2.6,
				w + toward * 3.2 + toward.cross(Vector3.UP) * 2.6, w + toward * 2.3 + toward.cross(Vector3.UP) * 3.4]:
			if _post_clear(c.x, c.z):
				spot = Vector2(c.x, c.z)
				break
		if spot.x == INF:
			spot = Vector2(w.x + toward.x * 2.3, w.z + toward.z * 2.3)
		var post := Vector3(spot.x, TownData.ground_y(spot.x, spot.y), spot.y)
		lbl.position = post + Vector3(0, 2.02, 0) - toward * 0.05
		lbl.rotation.y = atan2(-toward.x, -toward.z)
		lbl.font_size = 26
		var pk := ArtKit.new()
		pk.cyl(Vector3.ZERO, 0.04, 2.3, Color(0.3, 0.3, 0.34), 6)
		pk.box(Vector3(0, 2.02, 0), Vector3(1.25, 0.5, 0.06), Color(0.08, 0.09, 0.14))
		pk.box(Vector3(0, 2.3, 0.0), Vector3(1.3, 0.05, 0.1), Color(0.85, 0.7, 0.3))
		var pm := pk.commit(main.world.root)
		pm.position = post
		pm.rotation.y = atan2(-toward.x, -toward.z)
		_label_header(post + Vector3(0, 2.42, 0) - toward * 0.06, atan2(-toward.x, -toward.z))
		print("CHARM_PA ", s[0], " post=", post, " shelter=", w, " toward=", toward)
		var p := _emitter(PA_DING, w + Vector3(0, 2.6, 0), -3.0, 32.0)
		pa[str(s[0])] = {"player": p, "label": lbl, "s": loop.project(Vector3(s[1], 0, s[2])), "cafe": cafe}
	last_minute = main.clock.minute
	print("CHARM_BELLS pa_stops=", pa.keys())
	return self

func _post_clear(x: float, z: float) -> bool:
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var gy := TownData.ground_y(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, gy + 2.6, z), Vector3(x, gy - 1.0, z))
	var hit := space.intersect_ray(q)
	if not hit.is_empty() and float(hit["position"].y) > gy + 0.3:
		return false
	var shape := SphereShape3D.new()
	shape.radius = 0.5
	var sq := PhysicsShapeQueryParameters3D.new()
	sq.shape = shape
	sq.transform = Transform3D(Basis(), Vector3(x, gy + 1.2, z))
	return space.intersect_shape(sq, 1).is_empty()

func _label_header(pos: Vector3, yaw: float) -> Label3D:
	var h := Label3D.new()
	h.text = "HARBOR TRANSIT"
	h.font_size = 14
	h.pixel_size = 0.005
	h.modulate = Color(0.5, 0.95, 1.0)
	h.outline_size = 4
	h.visibility_range_end = 24.0
	main.world.root.add_child(h)
	h.position = pos
	h.rotation.y = yaw
	return h

func _emitter(path: String, pos: Vector3, db: float, max_d: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = load(path) if ResourceLoader.exists(path) else null
	p.bus = "Ambience"
	p.volume_db = db
	p.max_distance = max_d
	p.unit_size = 12.0
	main.world.root.add_child(p)
	p.position = pos
	return p

func _ring(p: AudioStreamPlayer3D, tag: String, minute: float) -> void:
	rung.append([tag, int(minute)])
	if p and p.stream and not main.automation_on():
		p.play()

## Game minutes until the next bus reaches this stop (INF if none left before the first morning bus).
func next_bus_minutes(stop_s: float, m: float, cafe: bool) -> float:
	var beats = main.beats
	var loop: BusLoop = beats.loop
	var best := INF
	for r in beats.bus_runs:
		if cafe:
			var dt: float = float(r) - m
			if dt >= -0.5:
				best = minf(best, maxf(dt, 0.0))
			continue
		# scan this trip forward from now: the arrival is when its arc length passes the stop
		var prev := -2.0
		var t := 0.0
		while t <= 45.0:
			var s: float = loop.trip_s(r, fposmod(m + t, 1440.0), Beats.DWELL)
			if s >= 0.0:
				if (prev >= 0.0 and prev < stop_s and s >= stop_s and s - prev < 200.0) or (prev < 0.0 and absf(s - stop_s) < 4.0):
					best = minf(best, t)
					break
			prev = s
			t += 0.5
	return best

func _process(delta: float) -> void:
	if main == null or campus_bell == null or main.get("clock") == null:
		return
	var m: float = main.clock.minute
	if last_minute < 0.0:
		last_minute = m
	# count whole minutes crossed (the old code used int(jump), so normal sub-minute frames never
	# crossed a minute and the hour bells only rang by accident)
	var diff := int(floorf(m)) - int(floorf(last_minute))
	if diff < 0:
		diff += 1440
	if diff > 0:
		var fired := {}
		var steps := mini(diff, 90)
		var first := int(floorf(m)) - steps + 1   # big jumps: only the last 90 minutes can ring
		for i in range(steps):
			var mm := int(fposmod(float(first + i), 1440.0))
			_check_minute(mm, fired)
	last_minute = m
	_pa_tick -= delta
	if _pa_tick <= 0.0:
		_pa_tick = 1.0
		_update_pa(m)

func _check_minute(mi: int, fired: Dictionary) -> void:
	for c in Academy.CLASSES:
		for edge in [int(c["start"]), int(c["end"])]:
			if mi == edge and not fired.has("cb"):
				fired["cb"] = true
				_ring(campus_bell, "campus_bell", mi)
	if mi % 60 == 0:
		var h := int(mi / 60.0)
		if h >= 8 and h <= 20 and not fired.has("ch"):
			fired["ch"] = true
			_ring(campus_hour, "campus_hour", mi)
		if h >= 7 and h <= 22 and not fired.has("tb"):
			fired["tb"] = true
			_ring(tide_bell, "tide_bell", mi)

func _fmt(mins: float) -> String:
	var t := int(ceilf(main.clock.minute + mins)) % 1440
	return "%02d:%02d" % [t / 60, t % 60]

func _update_pa(m: float) -> void:
	for sname in pa:
		var e: Dictionary = pa[sname]
		var mins := next_bus_minutes(float(e["s"]), m, bool(e["cafe"]))
		var lbl: Label3D = e["label"]
		if mins == INF:
			lbl.text = "NO MORE BUSES TONIGHT\nfirst bus 06:10"
		elif mins < 1.0:
			lbl.text = "BUS ARRIVING"
		else:
			lbl.text = "NEXT BUS %s\nin %d min" % [_fmt(mins), int(ceilf(mins))]
		var key := int(roundf(m + mins))
		if mins <= 3.0 and mins > 0.6 and int(_pa_announced.get(sname, -1)) != key:
			_pa_announced[sname] = key
			rung.append(["pa_" + str(sname), int(m)])
			var p: AudioStreamPlayer3D = e["player"]
			if p.stream and not main.automation_on():
				p.play()
