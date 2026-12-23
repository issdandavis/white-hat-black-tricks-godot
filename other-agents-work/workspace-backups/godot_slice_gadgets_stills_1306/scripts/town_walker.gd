class_name TownWalker
extends TownNPC
## A townsperson outside the first block. Same schedule rules as TownNPC
## (targets only ever come from their own timetable), but they walk the
## town's sidewalk graph between spots, and far-away walkers skip animation.
## Dec 11 systems pass: routes come from the PedNet sidewalk graph (Traffic.ped): sidewalks + crosswalks
## only. At a crosswalk they ask the street (Traffic.cross_enter) and wait for the walk signal / a gap in
## traffic; on the way they step aside for each other and for Jules (deterministic: fixed side choice), and
## after any wait they walk a little faster until the lost time is made up, so their timetable doesn't drift.

static var streets: Traffic = null   # set by Traffic.setup

var town: TownBuilder
var far := false
var _path_cw: Array[int] = []        # crosswalk id of the segment that ends at _path[i] (-1 = sidewalk)
var _on_cw := -1
var _side := 0.0                     # sideways step-aside offset (m, + = right of travel)
var _owed := 0.0                     # metres of walking lost to waits, made up by hurrying
var waited_s := 0.0                  # stats: total seconds held at kerbs / by people
var cross_count := 0
var _key := ""
var _base := Vector3.ZERO            # the walker's point on the route line (position = _base + side offset)
var _base_ok := false

func setup_town(t: TownBuilder) -> void:
	town = t

func _plan_route(from: String, to: String) -> void:
	_path.clear()
	_path_cw.clear()
	_leave_cw()
	_base_ok = false
	var a: Vector3 = position if from == "" or not spots.has(from) else spots[from]["pos"]
	var b: Vector3 = spots[to]["pos"]
	if streets != null and streets.ped != null:
		for step in streets.ped.route(a, b):
			_path.append(step["p"])
			_path_cw.append(int(step["cw"]))
		return
	if a.distance_to(b) < 25.0:
		_path.append(b)
		_path_cw.append(-1)
		return
	for p in town.route_between(a, b):
		_path.append(p)
		_path_cw.append(-1)
	_path.append(b)
	_path_cw.append(-1)

func place_at(minute: float) -> void:
	_leave_cw()
	_path_cw.clear()
	_side = 0.0
	_owed = 0.0
	_base_ok = false
	super.place_at(minute)

func scene_place(pos: Vector3, spot_name: String, face := 0.0) -> void:
	_leave_cw()
	_path_cw.clear()
	_side = 0.0
	_base_ok = false
	super.scene_place(pos, spot_name, face)

func _leave_cw() -> void:
	if _on_cw >= 0 and streets != null:
		streets.cross_leave(_wkey(), _on_cw)
	_on_cw = -1

func _wkey() -> String:
	if _key == "":
		_key = "walker:" + npc_name
	return _key

func tick(delta: float, minute: float) -> void:
	if hold:
		super.tick(delta, minute)
		return
	talk_timer -= delta
	model.talking = talk_timer > 0.0
	var want := target_spot(minute)
	if want != _current_spot and _path.is_empty():
		_plan_route(_current_spot, want)
		_current_spot = want
		if not far:
			visible = true
	var moving := _walk(delta, minute)
	if far:
		visible = false
		return
	_use_object(delta, moving)
	model.animate(delta, moving)
	if _gesturing > 0.0:
		model.gesture(_gesturing)

## One walking step along the route. Returns the speed actually walked (for the animation).
func _walk(delta: float, minute: float) -> float:
	if _path.is_empty():
		return 0.0
	if _path_cw.size() != _path.size():
		_path_cw.clear()
		for i in _path.size():
			_path_cw.append(-1)
	var next: Vector3 = _path[0]
	var cw: int = _path_cw[0] if _path_cw.size() > 0 else -1
	# the kerb: may we step onto this crosswalk?
	if cw >= 0 and _on_cw != cw and streets != null:
		if streets.cross_enter(_wkey(), cw, speed):
			_on_cw = cw
			cross_count += 1
		else:
			_owed += speed * delta
			waited_s += delta
			_face(next - position, delta)
			return 0.0
	# base point on the route line (without the step-aside offset); kept explicitly so turning corners
	# with a side offset can't drift the walker off its line
	if not _base_ok:
		_base = position
		_side = 0.0
		_base_ok = true
	var base := _base
	var to := next - base
	to.y = 0.0
	var spd := speed
	if _owed > 0.0:
		spd = speed * float(_ped_cfg("hurry", 1.4))
	# people ahead (other walkers, Jules): step aside, slow or wait
	var avoid := _avoid(base, Vector2(to.x, to.z), delta)
	spd *= float(avoid)
	if avoid < 1.0:
		_owed += (speed - minf(spd, speed)) * delta
		if avoid <= 0.0:
			waited_s += delta
	elif _owed > 0.0:
		_owed = maxf(_owed - (spd - speed) * delta, 0.0)
	var step := spd * delta
	if to.length() <= step:
		base = next
		_path.pop_front()
		if _path_cw.size() > 0:
			_path_cw.pop_front()
		if _on_cw >= 0 and cw == _on_cw:
			_leave_cw()
		if _path.is_empty():
			_side = 0.0
			position = base
			_hidden_here = spots[_current_spot]["hidden"]
			if not far:
				visible = not _hidden_here
			note_arrival(minute)
			return spd
	elif step > 0.0:
		base += to.normalized() * step
	_base = base
	var nd := Vector2(to.x, to.z).normalized()
	var nrt := Vector2(-nd.y, nd.x)
	if _path.is_empty():
		nrt = Vector2.ZERO
	position = base + Vector3(nrt.x, 0, nrt.y) * _side
	position.y = TownData.ground_y(position.x, position.z) if absf(position.y - TownData.ground_y(position.x, position.z)) < 1.2 else position.y
	if step > 0.0:
		_face(to, delta)
	return spd

func _face(to: Vector3, delta: float) -> void:
	if Vector2(to.x, to.z).length() > 0.01 and not far:
		model.rotation.y = lerp_angle(model.rotation.y, atan2(to.x, to.z), 10.0 * delta)

func _ped_cfg(k: String, dflt):
	if streets == null:
		return dflt
	return (streets.cfg.get("peds", {}) as Dictionary).get(k, dflt)

## Local avoidance: anyone within look metres ahead and near our line makes us step aside (to the side
## with more room; right on a tie) and slow down if they are still in the way. Returns a speed factor 0..1.
func _avoid(base: Vector3, dir: Vector2, delta: float) -> float:
	if streets == null or dir.length() < 0.001:
		_side = move_toward(_side, 0.0, delta * 1.2)
		return 1.0
	var look := float(_ped_cfg("avoid_look_m", 3.2))
	var max_off := float(_ped_cfg("avoid_offset_m", 1.2))
	var d := dir.normalized()
	var rt := Vector2(-d.y, d.x)
	var me := Vector2(base.x, base.z)
	var blockers: Array = []
	for pp in streets.people():
		if pp.get("ref") == self:
			continue
		var rel: Vector2 = (pp["p"] as Vector2) - me
		if rel.length_squared() > (look + 1.0) * (look + 1.0):
			continue
		var along := rel.dot(d)
		if along < -0.2 or along > look:
			continue
		blockers.append([along, rel.dot(rt), float(pp["r"])])
	if blockers.is_empty():
		_side = move_toward(_side, 0.0, delta * 0.8)
		return 1.0
	# room at each candidate offset: the smallest sideways clearance to a blocker if we stood there.
	# Keep the current side unless another is clearly better (no flip-flopping between two people).
	var best_off := _side
	var best_room := -1e9
	var cur_room := 1e9
	for b in blockers:
		cur_room = minf(cur_room, absf(float(b[1]) - _side) - float(b[2]))
	for cand in [max_off, -max_off, max_off * 0.5, -max_off * 0.5, 0.0]:
		var room := 1e9
		for b in blockers:
			room = minf(room, absf(float(b[1]) - cand) - float(b[2]))
		if room > best_room + 0.05:
			best_room = room
			best_off = cand
	if best_room < cur_room + 0.2 and cur_room > 0.45:
		best_off = _side
	_side = move_toward(_side, best_off, delta * 1.4)
	var f := 1.0
	for b in blockers:
		var lat := absf(float(b[1]) - _side)
		if lat < 0.3 + float(b[2]) + 0.15:
			var along: float = b[0]
			f = minf(f, clampf((along - 0.75) / 1.25, 0.0, 1.0))
	return f

func set_far(f: bool) -> void:
	if f == far:
		return
	far = f
	if not far:
		visible = not _path.is_empty() or not spots[_current_spot]["hidden"]
