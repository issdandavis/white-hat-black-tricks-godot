class_name TrafficAIDriver
extends VehicleDriver
## Ambient traffic brain: follows lanes and turn curves on the TrafficNet, keeps its distance behind the car
## (or Harbor Transit bus) ahead, stops at stop lines and red lights, waits its turn at all-way stops, and
## stops for Jules and townsfolk in or near its path (honking at Jules). Never moves into anything: the
## step each tick is clamped to the free distance ahead. All randomness comes from its own seeded RNG and
## all timing from the traffic system's physics-tick clock, so the same seed gives the same traffic.

const ACC := 2.2            # m/s^2 pull-away
const BRAKE := 3.4          # m/s^2 planned braking (comfortable)
const HARD := 9.0           # m/s^2 most it will ever brake in one tick
const GAP_CAR := 2.0        # stand-still gap to the car ahead (bumper to bumper)
const GAP_PED := 3.0        # stand-still gap to a person
const STOP_HOLD := 0.6      # s fully stopped at a stop sign before asking to go

var pieces: Array = []      # [{kind "lane"/"move", id, len}] current first
var s := 0.0                # centre distance along pieces[0]
var v := 0.0
var granted := {}           # move id -> true
var stop_t := 0.0
var arrive_t := -1.0
var horn_cd := 0.0
var honks := 0
var stuck_t := 0.0
var refusal := ""          # why the last node request was refused (debug / checks)
var last_hit := ""          # "car" / "bus" / "player" / "ped" / ""
var last_hit_d := 999.0
var waiting_node := -1
var held_for_player := false
var pending_release := []   # [[node id, lane_out id]]
var rng := RandomNumberGenerator.new()
# shuttle
var route: Array = []       # [Vector2 waypoints]
var route_i := 0
var stops: Array = []       # [{name, p: Vector2, dwell_s}]
var dwell_t := 0.0
var served := {}            # stop index -> true (cleared when the shuttle leaves that lane)
var dwells := 0
var at_stop := ""
# Dec 11 systems pass: the shuttle pulls out of the lane to the kerb at a stop, then merges back
var kerb_off := 0.0         # sideways offset to the right of the lane line (m)
var merge_wait := false     # dwell done, waiting for a gap behind before pulling out
var merge_left := 0.0       # metres of merge curve still to drive
var merge_len := 1.0
var merge_from := 0.0
var curb_waits := 0         # times it held at the kerb for traffic behind
var _merge_held := false

func kind() -> String:
	return "shuttle" if not route.is_empty() else "ai"

func place(net: TrafficNet, lane_id: int, s0: float) -> void:
	pieces = [{"kind": "lane", "id": lane_id, "len": float(net.lanes[lane_id]["len"])}]
	s = s0
	v = float(net.lanes[lane_id]["speed"]) * 0.6
	granted = {}
	pending_release = []
	_extend(net)

# ------------------------------------------------------------------ path
func _extend(net: TrafficNet) -> void:
	while pieces.size() < 4:
		var last: Dictionary = pieces[pieces.size() - 1]
		if last["kind"] == "lane":
			var mid := _choose_move(net, int(last["id"]))
			if mid < 0:
				return
			pieces.append({"kind": "move", "id": mid, "len": float(net.moves[mid]["len"])})
		else:
			var lo: int = net.moves[int(last["id"])]["lane_out"]
			pieces.append({"kind": "lane", "id": lo, "len": float(net.lanes[lo]["len"])})

func _choose_move(net: TrafficNet, lane_id: int) -> int:
	var opts: Array = net.lanes[lane_id]["moves"]
	if opts.is_empty():
		return -1
	if not route.is_empty():
		return _route_move(net, lane_id, opts)
	var wsum := 0.0
	var ws: Array = []
	for m in opts:
		var w: float = {"straight": 3.0, "right": 2.0, "left": 1.6, "uturn": 0.4}[net.moves[m]["turn"]]
		ws.append(w)
		wsum += w
	var r := rng.randf() * wsum
	for i in opts.size():
		r -= float(ws[i])
		if r <= 0.0:
			return opts[i]
	return opts[opts.size() - 1]

func _route_move(net: TrafficNet, lane_id: int, opts: Array) -> int:
	var node: Dictionary = net.nodes[net.lanes[lane_id]["to"]]
	var np: Vector2 = node["pos"]
	if np.distance_to(route[route_i]) < 1.0:
		route_i = (route_i + 1) % route.size()
	var want: Vector2 = (route[route_i] - np).normalized()
	var best: int = opts[0]
	var bd := -9.0
	for m in opts:
		var d: Vector2 = net.lanes[net.moves[m]["lane_out"]]["dir"]
		var dd := d.dot(want)
		if dd > bd:
			bd = dd
			best = m
	return best

static func sample(net: TrafficNet, pc: Dictionary, ss: float) -> Array:
	if pc["kind"] == "lane":
		var ln: Dictionary = net.lanes[pc["id"]]
		var d: Vector2 = ln["dir"]
		return [(ln["a"] as Vector2) + d * clampf(ss, 0.0, float(ln["len"])), d]
	var mv: Dictionary = net.moves[pc["id"]]
	var cum: PackedFloat32Array = mv["cum"]
	var pts: PackedVector2Array = mv["pts"]
	ss = clampf(ss, 0.0, float(mv["len"]))
	var i := cum.bsearch(ss)
	i = clampi(i, 1, pts.size() - 1)
	var seg := cum[i] - cum[i - 1]
	var t := 0.0 if seg <= 0.0001 else (ss - cum[i - 1]) / seg
	var dir := (pts[i] - pts[i - 1]).normalized()
	return [pts[i - 1].lerp(pts[i], t), dir]

static func vmax_at(net: TrafficNet, pc: Dictionary, ss: float) -> float:
	if pc["kind"] == "lane":
		return float(net.lanes[pc["id"]]["speed"])
	var mv: Dictionary = net.moves[pc["id"]]
	var cum: PackedFloat32Array = mv["cum"]
	var i := clampi(cum.bsearch(ss), 0, cum.size() - 1)
	return float((mv["vmax"] as PackedFloat32Array)[i])

func pose(net: TrafficNet) -> Array:
	var smp := sample(net, pieces[0], s)
	if absf(kerb_off) > 0.001:
		smp[0] = (smp[0] as Vector2) + TrafficNet.right_of(smp[1]) * kerb_off
	return smp

# ------------------------------------------------------------------ the tick
func tick(ctx, dt: float) -> void:
	var net: TrafficNet = ctx.net
	var car := vehicle
	horn_cd -= dt
	var hl := car.half_len
	var cruise := 12.0
	# 1. free speed: lane limits + curves ahead
	var look := clampf(6.0 + v * v / (2.0 * BRAKE) + v * 1.2, 14.0, 48.0)
	var v_cap := 99.0
	var off := -s                      # path distance (centre) to the start of piece k
	var d_line := 999.0                # front distance to the first stop line we may not pass
	var line_node := -1
	var line_move := -1
	var line_lane := -1
	var want_lat := 0.0
	for k in pieces.size():
		var pc: Dictionary = pieces[k]
		var plen: float = pc["len"]
		if off > look + hl:
			break
		if pc["kind"] == "lane":
			var vl: float = net.lanes[pc["id"]]["speed"]
			if k == 0:
				cruise = vl
			else:
				v_cap = minf(v_cap, sqrt(vl * vl + 2.0 * BRAKE * maxf(off - hl, 0.0)))
			# stop line at the end of this lane unless the next move is granted
			if k + 1 < pieces.size() and d_line > 900.0:
				var nm: int = pieces[k + 1]["id"]
				if not granted.has(nm):
					d_line = off + plen - hl
					line_node = net.moves[nm]["node"]
					line_move = nm
					line_lane = pc["id"]
			# shuttle stops on this lane
			if not stops.is_empty():
				for si in stops.size():
					if served.has(si):
						continue
					var st: Dictionary = stops[si]
					var ln: Dictionary = net.lanes[pc["id"]]
					var t: float = ((st["p"] as Vector2) - (ln["a"] as Vector2)).dot(ln["dir"])
					var lat: float = absf(TrafficNet.right_of(ln["dir"]).dot((st["p"] as Vector2) - (ln["a"] as Vector2)))
					if lat < 1.0 and t > 0.0 and t < plen:
						var dc := off + t      # centre distance to the stop point
						var curb := float(st.get("curb", 0.0))
						var pin := float(st.get("pull_in", 12.0))
						if curb > 0.0 and dc < pin and dc > -1.0:
							want_lat = maxf(want_lat, curb * _smooth(clampf((pin - dc) / maxf(pin - 1.0, 0.1), 0.0, 1.0)))
						if k == 0 and dc < 0.6 and v < 0.3:
							dwell_t += dt
							at_stop = st["name"]
							if dwell_t >= float(st["dwell_s"]):
								served[si] = true
								dwell_t = 0.0
								dwells += 1
								at_stop = ""
								ctx.stats["shuttle_dwells"] += 1
								if curb > 0.0:
									merge_wait = true
									merge_from = kerb_off
									merge_len = float(st.get("merge", 10.0))
									merge_left = merge_len
						if not served.has(si) and dc > -0.5:
							v_cap = minf(v_cap, sqrt(2.0 * BRAKE * maxf(dc - 0.2, 0.0)))
		else:
			# curve speed limits along the move
			var ss := 0.0
			while ss < plen:
				var dd := off + ss - hl
				if dd > look:
					break
				v_cap = minf(v_cap, sqrt(pow(vmax_at(net, pc, ss), 2.0) + 2.0 * BRAKE * maxf(dd, 0.0)))
				ss += 2.0
			if k == 0:
				cruise = minf(cruise, vmax_at(net, pc, s))
		off += plen
	# 1b. kerb offset (shuttle): pull in before a stop, wait for a gap behind, merge back out
	if merge_wait:
		if ctx.merge_clear(self):
			merge_wait = false
			_merge_held = false
		else:
			v_cap = 0.0
			if not _merge_held:
				curb_waits += 1
				ctx.stats["curb_yields"] = int(ctx.stats.get("curb_yields", 0)) + 1
			_merge_held = true
	if merge_wait:
		kerb_off = merge_from
	elif merge_left > 0.0:
		kerb_off = merge_from * _smooth(clampf(merge_left / merge_len, 0.0, 1.0))
	elif want_lat > 0.0:
		kerb_off = maxf(want_lat, kerb_off) if dwell_t > 0.0 else want_lat
	else:
		kerb_off = move_toward(kerb_off, 0.0, dt * 1.0)
	# 2. ask the node for the go-ahead
	if line_node >= 0:
		var ok: bool = ctx.request(self, line_node, line_move, line_lane, d_line)
		if ok:
			granted[line_move] = true
			d_line = 999.0
			waiting_node = -1
	# 3. obstacles along the path (cars, buses, Jules, townsfolk)
	var hit: Dictionary = ctx.scan(self, look)
	last_hit = str(hit.get("kind", ""))
	last_hit_d = float(hit.get("d", 999.0))
	var v_target := minf(cruise, v_cap)
	if hit.get("slow", false):
		v_target = minf(v_target, 3.5)
	var d_free := 999.0
	if not hit.is_empty() and hit.has("d"):
		var gap := GAP_PED if last_hit in ["player", "ped"] else GAP_CAR
		var avail := float(hit["d"]) - gap
		var vo: float = float(hit.get("vo", 0.0))
		v_target = minf(v_target, sqrt(maxf(2.0 * BRAKE * maxf(avail, 0.0) + vo * vo, 0.0)) if avail > 0.0 else 0.0)
		d_free = float(hit["d"]) - 0.35
		if last_hit in ["car", "bus"] and v_target < v - 0.05 and v > 1.0:
			ctx.stats["follow_brake_ticks"] += 1
	if d_line < 900.0:
		v_target = minf(v_target, sqrt(2.0 * BRAKE * maxf(d_line - 0.2, 0.0)))
		d_free = minf(d_free, maxf(d_line, 0.0))
	# 4. integrate (never step into anything)
	var dv := clampf(v_target - v, -HARD * dt, ACC * dt)
	var nv := maxf(v + dv, 0.0)
	var step := nv * dt
	if step > d_free:
		step = maxf(d_free, 0.0)
		nv = step / dt if dt > 0.0 else 0.0
	var was := v
	v = nv
	var brake := v < was - 0.4 * dt or (v < 0.2 and (d_line < 900.0 or not hit.is_empty() or dwell_t > 0.0))
	# stop-sign bookkeeping
	if v < 0.25 and d_line < 1.5:
		stop_t += dt
	else:
		stop_t = 0.0
	if v < 0.1:
		stuck_t += dt
	else:
		stuck_t = 0.0
	var hold_now := last_hit == "player" and v < 0.3 and last_hit_d < 8.0
	if hold_now and not held_for_player:
		ctx.stats["player_stops"] += 1
	held_for_player = hold_now
	# honk at Jules
	if last_hit == "player" and last_hit_d < 14.0 and horn_cd <= 0.0:
		horn_cd = 4.0
		honks += 1
		ctx.honk(self)
	if merge_left > 0.0 and not merge_wait:
		merge_left = maxf(merge_left - step, 0.0)
	_advance(net, ctx, step)
	var pz := pose(net)
	car.apply_pose(pz[0], pz[1], v, brake, dt, ctx.cam_pos)

func _advance(net: TrafficNet, ctx, step: float) -> void:
	s += step
	while s >= float(pieces[0]["len"]) and pieces.size() > 1:
		s -= float(pieces[0]["len"])
		var old: Dictionary = pieces.pop_front()
		if old["kind"] == "move":
			granted.erase(old["id"])
			pending_release.append([int(net.moves[old["id"]]["node"]), int(old["id"])])
		elif not stops.is_empty():
			served.clear()
		_extend(net)
	# release a node once the rear is clear of it
	if not pending_release.is_empty() and pieces[0]["kind"] == "lane" and s > vehicle.half_len + 0.6:
		for pr in pending_release:
			ctx.release(self, int(pr[0]))
		pending_release.clear()

static func _smooth(x: float) -> float:
	return x * x * (3.0 - 2.0 * x)
