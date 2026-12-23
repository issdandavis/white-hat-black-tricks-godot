class_name Traffic
extends Node3D
## Ambient AI traffic for Harbor End (Dec 11, Issac via Peyton: "we want the vehicles ready and driving
## around for the world"). Jules can't drive yet; every car here has a TrafficAIDriver.
##   - lane graph: TrafficNet (TownData.ROADS + data/traffic_lanes.json), right-hand traffic, all-way stops,
##     two signalised crossings on Front St, one-way stretches where the Harbor Transit loop runs
##   - cars: Vehicle (sedan, hatchback, delivery van, Harbor State campus shuttle), kinematic, collide with Jules
##   - density off / low / medium / high (+ hard cap), user://settings.cfg [traffic] density, F7 cycles,
##     -- --traffic[=density] / --no-traffic. Scripted runs (agent bridge, --shots/--smoke automation,
##     -s test scripts, headless, LAN sessions) start with traffic OFF unless --traffic is given.
##   - deterministic: seeded RNGs, physics-tick clock (no wall clock, no global randf).

const SETTINGS := "user://settings.cfg"
const DENSITIES := ["off", "low", "medium", "high"]
const VIS := {"low": 100.0, "medium": 140.0, "high": 180.0}
const FAR_M := 200.0
const HORN := "res://audio/sfx/traffic/car_horn.ogg"

signal honked(car: Vehicle)

var main: Node
var net: TrafficNet
var cfg: Dictionary = {}
var cars: Array[Vehicle] = []
var density := "off"
var reason := ""
var seed_base := 20261211
var sim_t := 0.0
var tick_n := 0
var cam_pos := Vector3.ZERO
var stats := {}
var node_occ := {}          # node id -> {car_id: move_id}
var node_wait := {}         # node id -> {car_id: [move_id, t_arrive]}
var max_active := 32
var _people: Array = []     # [{p: Vector2, r, kind, y}]
var _buses: Array = []      # [{p, d, hl, hw, moving, v}]
var _bus_prev := {}
var _horns: Array[AudioStreamPlayer3D] = []
var _horn_i := 0
var _props: Node3D
var _heads: Array = []      # [{node, axis, lamps: [MeshInstance3D x3]}]
var _spawn_rng := RandomNumberGenerator.new()
var paused_sim := false     # tests / photo staging can freeze traffic
var fixed_cam = null        # tests: a fixed "camera" position for far-car culling (else the live camera)

# ------------------------------------------------------------------ setup
static func choose_density(m: Node) -> Array:
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--traffic="):
			var d := a.substr(10)
			return [d if d in DENSITIES else "medium", "flag " + a]
	if "--no-traffic" in args:
		return ["off", "flag --no-traffic"]
	var saved := saved_density()
	if "--traffic" in args:
		return [saved if saved != "off" else "medium", "flag --traffic"]
	var scripted := ""
	if m.has_method("automation_on") and m.automation_on():
		scripted = "automation run"
	elif m.has_method("agent_bridge_on") and m.agent_bridge_on():
		scripted = "agent bridge"
	elif DisplayServer.get_name() == "headless":
		scripted = "headless"
	elif Engine.get_main_loop() and Engine.get_main_loop().get_script() != null:
		scripted = "test script"
	elif m.get("lan") != null:
		scripted = "LAN session (traffic isn't networked yet)"
	if scripted != "":
		return ["off", scripted + ": off unless --traffic"]
	return [saved, "settings"]

static func saved_density() -> String:
	var cf := ConfigFile.new()
	var dflt := "low" if PbrLib.pick_quality() == "low" else "medium"
	if cf.load(SETTINGS) == OK:
		var d := str(cf.get_value("traffic", "density", dflt))
		return d if d in DENSITIES else dflt
	return dflt

func setup(m: Node) -> Traffic:
	main = m
	name = "Traffic"
	cfg = TrafficNet.load_cfg()
	max_active = int(cfg.get("max_active", 32))
	_reset_stats()
	_build_props()
	for i in 3:
		var hp := AudioStreamPlayer3D.new()
		if ResourceLoader.exists(HORN):
			hp.stream = load(HORN)
		hp.unit_size = 9.0
		hp.max_distance = 90.0
		hp.volume_db = -3.0
		hp.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
		add_child(hp)
		_horns.append(hp)
	var ch := choose_density(m)
	reason = str(ch[1])
	var ab := m.get_node_or_null("/root/AgentBridge")
	if ab != null and bool(ab.get("active")):
		seed_base = int(ab.get("seed_used"))
	set_density(str(ch[0]))
	print("TRAFFIC density=%s cars=%d (%s)%s" % [density, cars.size(), reason, (" net=" + str(net.summary())) if net else ""])
	return self

func _reset_stats() -> void:
	stats = {"honks": 0, "line_stops": 0, "red_stops": 0, "shuttle_dwells": 0, "follow_brake_ticks": 0, "player_stops": 0,
		"grants": 0, "respawns": 0, "refused_over_cap": 0}

func ensure_net() -> TrafficNet:
	if net == null:
		net = TrafficNet.new().build()
	return net

func set_density(d: String, persist := false) -> String:
	if not d in DENSITIES:
		return density
	density = d
	clear_cars()
	if d != "off":
		ensure_net()
		_spawn(mini(int((cfg.get("density", {}) as Dictionary).get(d, 0)), max_active))
	if persist:
		var cf := ConfigFile.new()
		cf.load(SETTINGS)
		cf.set_value("traffic", "density", d)
		cf.save(SETTINGS)
	return density

func cycle_density() -> String:
	var i := (DENSITIES.find(density) + 1) % DENSITIES.size()
	return set_density(DENSITIES[i], true)

func clear_cars() -> void:
	for c in cars:
		c.queue_free()
	cars.clear()
	node_occ.clear()
	node_wait.clear()

func reseed(s: int) -> void:
	seed_base = s
	set_density(density)

# ------------------------------------------------------------------ spawning
func _spawn(n: int) -> void:
	_spawn_rng.seed = hash("traffic:%d:%s" % [seed_base, density])
	sim_t = 0.0
	tick_n = 0
	if n <= 0:
		return
	var player_p := Vector2(main.player.global_position.x, main.player.global_position.z) if main and main.get("player") else Vector2(1e6, 1e6)
	var sh: Dictionary = cfg.get("shuttle", {})
	if not sh.is_empty():
		var sp := Vector2(float(sh["spawn"]["x"]), float(sh["spawn"]["z"]))
		var best := -1
		var bt := 0.0
		var bd := 1e9
		for ln in net.lanes:
			var t: float = (sp - (ln["a"] as Vector2)).dot(ln["dir"])
			var lat := absf(TrafficNet.right_of(ln["dir"]).dot(sp - (ln["a"] as Vector2)))
			if t > 5.0 and t < float(ln["len"]) - 5.0 and lat < bd:
				bd = lat
				best = ln["id"]
				bt = t
		if best >= 0 and bd < 1.5:
			var drv := TrafficAIDriver.new()
			for w in sh.get("route", []):
				drv.route.append(Vector2(float(w[0]), float(w[1])))
			var to_p: Vector2 = net.nodes[net.lanes[best]["to"]]["pos"]
			for i in drv.route.size():
				if (drv.route[i] as Vector2).distance_to(to_p) < 1.0:
					drv.route_i = i
			for st in sh.get("stops", []):
				drv.stops.append({"name": str(st["name"]), "p": Vector2(float(st["x"]), float(st["z"])), "dwell_s": float(st["dwell_s"])})
			_add_car("shuttle", Color.WHITE, drv, best, bt)
	var mix: Array = cfg.get("mix", [["sedan", 1.0]])
	var total_len := 0.0
	for ln in net.lanes:
		total_len += float(ln["len"])
	var tries := 0
	while cars.size() < n and tries < n * 60:
		tries += 1
		var r := _spawn_rng.randf() * total_len
		var lane: Dictionary = net.lanes[net.lanes.size() - 1]
		for ln in net.lanes:
			r -= float(ln["len"])
			if r <= 0.0:
				lane = ln
				break
		var tr := _spawn_rng.randf()
		var type := str(mix[mix.size() - 1][0])
		for mx in mix:
			tr -= float(mx[1])
			if tr <= 0.0:
				type = str(mx[0])
				break
		var hl: float = float(VehicleModels.TYPES[type]["len"]) * 0.5
		var col: Color = VehicleModels.PALETTE[_spawn_rng.randi() % VehicleModels.PALETTE.size()]
		if float(lane["len"]) < hl * 2.0 + 4.0:
			continue
		var s0 := _spawn_rng.randf_range(hl + 1.0, float(lane["len"]) - hl - 2.0)
		var p: Vector2 = (lane["a"] as Vector2) + (lane["dir"] as Vector2) * s0
		if p.distance_to(player_p) < 25.0:
			continue
		var clear := true
		for c in cars:
			if c.pos2.distance_to(p) < 14.0:
				clear = false
				break
		if not clear:
			continue
		_add_car(type, col, TrafficAIDriver.new(), lane["id"], s0)

func _add_car(type: String, col: Color, drv: TrafficAIDriver, lane_id: int, s0: float) -> Vehicle:
	if cars.size() >= max_active:
		stats["refused_over_cap"] += 1
		return null
	var id := cars.size()
	var car := Vehicle.new().setup(type, id, col)
	car.set_vis_range(VIS.get(PbrLib.pick_quality(), 140.0))
	add_child(car)
	drv.rng.seed = hash("car:%d:%d" % [seed_base, id])
	drv.attach(car)
	car.driver = drv
	drv.place(net, lane_id, s0)
	var pz := drv.pose(net)
	car.apply_pose(pz[0], pz[1], drv.v, false, 0.0, cam_pos)
	cars.append(car)
	return car

## Test hook: try to add one more car anywhere (refused past the cap).
func try_add_extra() -> bool:
	ensure_net()
	var before := cars.size()
	var ln: Dictionary = net.lanes[0]
	_add_car("sedan", VehicleModels.PALETTE[0], TrafficAIDriver.new(), ln["id"], 3.0)
	return cars.size() > before

## Future player driving: give any car a different driver (e.g. PlayerDriver). The car keeps its body and
## stays an obstacle for every AI car.
func take_control(car: Vehicle, drv: VehicleDriver) -> void:
	drv.attach(car)
	car.driver = drv

# ------------------------------------------------------------------ per tick
func _physics_process(delta: float) -> void:
	if cars.is_empty() or paused_sim:
		return
	step_sim(delta)

func step_sim(delta: float) -> void:
	tick_n += 1
	sim_t += delta
	if fixed_cam != null:
		cam_pos = fixed_cam
	else:
		var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
		cam_pos = cam.global_position if cam else (main.player.global_position if main and main.get("player") else Vector3.ZERO)
	_gather(delta)
	for car in cars:
		var d := Vector2(cam_pos.x, cam_pos.z).distance_to(car.pos2)
		car.far = d > FAR_M
		if car.far and (tick_n + car.car_id) % 4 != 0:
			continue
		car.driver.tick(self, delta * (4.0 if car.far else 1.0))
	if tick_n % 60 == 0:
		_watchdog()
	if tick_n % 30 == 1 and main and main.get("clock"):
		VehicleModels.set_night(1.0 - main.clock.daylight())
	if tick_n % 6 == 0:
		_update_heads()

func _gather(delta: float) -> void:
	_people.clear()
	if main == null:
		return
	var pl: Node3D = main.get("player")
	if pl and pl.visible and not bool(pl.get("seated")):
		_people.append({"p": Vector2(pl.global_position.x, pl.global_position.z), "r": 0.45, "kind": "player", "y": pl.global_position.y})
	for arr in [main.get("npcs"), main.get("town_npcs")]:
		if arr == null:
			continue
		for n in arr:
			var nn := n as Node3D
			if nn == null or not nn.is_inside_tree():
				continue
			var gp := nn.global_position
			_people.append({"p": Vector2(gp.x, gp.z), "r": 0.4, "kind": "ped", "y": gp.y})
	_buses.clear()
	var bl: Array = []
	if main.get("beats") and main.beats.get("ghost_buses") != null:
		bl.append_array(main.beats.ghost_buses)
	if main.get("world") and main.world.refs.has("bus"):
		bl.append(main.world.refs["bus"])
	for b in bl:
		var bn := b as Node3D
		if bn == null or not bn.visible or not bn.is_inside_tree():
			continue
		var p := Vector2(bn.global_position.x, bn.global_position.z)
		var ry := bn.global_rotation.y
		var prev: Vector2 = _bus_prev.get(bn.get_instance_id(), p)
		_bus_prev[bn.get_instance_id()] = p
		var mv := prev.distance_to(p)
		_buses.append({"p": p, "d": Vector2(cos(ry), -sin(ry)), "hl": 4.6, "hw": 1.3, "moving": mv > 0.005 and mv < 3.0, "v": mv / maxf(delta, 0.001) if mv < 3.0 else 0.0})

func _circles(p: Vector2, d: Vector2, hl: float, hw: float) -> Array:
	var out: Array = []
	var span := maxf(hl - hw, 0.0)
	var n := maxi(1, ceili(span * 2.0 / (hw * 1.4)) + 1)
	for i in n:
		var t := -span + (2.0 * span) * (float(i) / float(maxi(n - 1, 1)))
		out.append(p + d * t)
	return out

## What is ahead of a car along its own planned path within `look` metres of its front bumper.
## Returns {} or {d (front distance), kind, vo (obstacle speed along our path), slow (person near the lane)}.
func scan(drv: TrafficAIDriver, look: float) -> Dictionary:
	var car := drv.vehicle
	var hl := car.half_len
	var reach := look + hl + 10.0
	var cand: Array = []     # [kind, circles, r, speed, fwd, ref]
	for o in cars:
		if o == car or o.pos2.distance_squared_to(car.pos2) > reach * reach:
			continue
		cand.append(["car", _circles(o.pos2, o.fwd2, o.half_len, o.half_w), o.half_w + 0.05, o.speed, o.fwd2])
	for b in _buses:
		if (b["p"] as Vector2).distance_squared_to(car.pos2) > (reach + 5.0) * (reach + 5.0):
			continue
		cand.append(["bus", _circles(b["p"], b["d"], b["hl"], b["hw"]), float(b["hw"]) + 0.05, float(b["v"]), b["d"]])
	var cy := TownData.ground_y(car.pos2.x, car.pos2.y)
	for pp in _people:
		if (pp["p"] as Vector2).distance_squared_to(car.pos2) > reach * reach or absf(float(pp["y"]) - cy) > 2.5:
			continue
		cand.append([pp["kind"], [pp["p"]], float(pp["r"]), 0.0, Vector2.ZERO])
	if cand.is_empty():
		return {}
	var hw := car.half_w
	var off := -drv.s
	var best := {}
	var slow := false
	for k in drv.pieces.size():
		var pc: Dictionary = drv.pieces[k]
		var plen: float = pc["len"]
		var lo := maxf(0.0, hl - off)               # local range of our front positions on this piece
		var hi := minf(plen, hl + look - off)
		if hi < 0.0:
			break
		if lo <= plen and hi >= 0.0:
			if pc["kind"] == "lane":
				var ln: Dictionary = net.lanes[pc["id"]]
				var a: Vector2 = ln["a"]
				var dir: Vector2 = ln["dir"]
				var rt := TrafficNet.right_of(dir)
				for c in cand:
					var R: float = hw + float(c[2]) + 0.25
					for cc in c[1]:
						var rel: Vector2 = (cc as Vector2) - a
						var t := rel.dot(dir)
						var lat := absf(rel.dot(rt))
						if lat < R:
							var chord := sqrt(R * R - lat * lat)
							if t + chord < lo - 0.3 or t - chord > hi:
								continue
							var d := maxf(off + t - chord - hl, 0.0)
							if best.is_empty() or d < float(best["d"]):
								best = {"d": d, "kind": c[0], "vo": maxf(float(c[3]) * (c[4] as Vector2).dot(dir), 0.0)}
						elif c[0] in ["player", "ped"] and lat < R + 0.8 and t > lo - 1.0 and t < minf(hi, lo + 15.0):
							slow = true
			else:
				var ss := lo
				while ss <= hi and best.is_empty():
					var smp := TrafficAIDriver.sample(net, pc, ss)
					var sp: Vector2 = smp[0]
					for c in cand:
						var R2: float = hw + float(c[2]) + 0.25
						for cc in c[1]:
							var dsq := sp.distance_squared_to(cc)
							if dsq < R2 * R2:
								var d2 := maxf(off + ss - hl, 0.0)
								if best.is_empty() or d2 < float(best["d"]):
									best = {"d": d2, "kind": c[0], "vo": maxf(float(c[3]) * (c[4] as Vector2).dot(smp[1]), 0.0)}
							elif c[0] in ["player", "ped"] and dsq < (R2 + 0.8) * (R2 + 0.8) and ss < lo + 15.0:
								slow = true
					ss += 1.0
		if not best.is_empty():
			break
		off += plen
	if slow:
		best["slow"] = true
	return best

# ------------------------------------------------------------------ node control
func _conflict(m1: int, m2: int) -> bool:
	return m1 == m2 or (net.conflicts.has(m1) and (net.conflicts[m1] as Dictionary).has(m2))

func request(drv: TrafficAIDriver, node_id: int, move_id: int, lane_id: int, d_line: float) -> bool:
	drv.refusal = "far"
	if d_line > 22.0:
		return false
	var car := drv.vehicle
	var node: Dictionary = net.nodes[node_id]
	var kind: String = node["kind"]
	if not node_occ.has(node_id):
		node_occ[node_id] = {}
	if not node_wait.has(node_id):
		node_wait[node_id] = {}
	var occ: Dictionary = node_occ[node_id]
	var waits: Dictionary = node_wait[node_id]
	match kind:
		"stop":
			if drv.stop_t > 0.0 and not waits.has(car.car_id):
				waits[car.car_id] = [move_id, sim_t]
				stats["line_stops"] += 1
			drv.refusal = "stopping"
			if drv.stop_t < TrafficAIDriver.STOP_HOLD:
				return false
			drv.refusal = "queue"
			var mine: float = waits[car.car_id][1] if waits.has(car.car_id) else sim_t
			for cid in waits:
				if cid == car.car_id:
					continue
				var w: Array = waits[cid]
				if (float(w[1]) < mine or (float(w[1]) == mine and int(cid) < car.car_id)) and _conflict(int(w[0]), move_id):
					return false
		"signal":
			var ph := net.signal_phase(node_id, net.approach_axis(lane_id), sim_t)
			drv.refusal = "light:" + ph
			if ph == "red" or (ph == "yellow" and d_line > drv.v * drv.v / (2.0 * TrafficAIDriver.BRAKE) + 0.5):
				if drv.v < 0.2 and d_line < 1.5 and drv.waiting_node != node_id:
					drv.waiting_node = node_id
					stats["red_stops"] += 1
				return false
	drv.refusal = "occupied"
	for cid in occ:
		if int(cid) != car.car_id and _conflict(int(occ[cid]), move_id):
			return false
	drv.refusal = "bus"
	if _bus_blocks(node, move_id):
		return false
	drv.refusal = "room"
	if not _room(int(net.moves[move_id]["lane_out"]), car):
		return false
	drv.refusal = ""
	occ[car.car_id] = move_id
	waits.erase(car.car_id)
	stats["grants"] += 1
	return true

func release(drv: TrafficAIDriver, node_id: int) -> void:
	if node_occ.has(node_id):
		(node_occ[node_id] as Dictionary).erase(drv.vehicle.car_id)

## A Harbor Transit bus runs on its own clock and never yields, so a car only enters a move whose path
## stays clear of every bus's footprint plus the stretch it will sweep in the next ~5 s. (Dec 11: was a
## flat 15 m radius around the node, which starved the cross street while a bus dwelt at Old Mill Square.)
func _bus_blocks(node: Dictionary, move_id: int) -> bool:
	var np: Vector2 = node["pos"]
	var pts: PackedVector2Array = net.moves[move_id]["pts"]
	for b in _buses:
		var bp: Vector2 = b["p"]
		if bp.distance_to(np) > 90.0:
			continue
		var bd: Vector2 = b["d"]
		var hl: float = b["hl"]
		var lat_max: float = float(b["hw"]) + 1.4
		var ahead := 0.0
		if b["moving"]:
			ahead = clampf(float(b["v"]) * 5.0, 8.0, 55.0)
		for q in pts:
			var rel := q - bp
			var along := bd.dot(rel)
			if along > -(hl + 1.5) and along < hl + 1.5 + ahead and absf(bd.x * rel.y - bd.y * rel.x) < lat_max:
				return true
	return false

func _room(lane_out: int, me: Vehicle) -> bool:
	for o in cars:
		if o == me:
			continue
		var od: TrafficAIDriver = o.driver as TrafficAIDriver
		if od == null or od.pieces.is_empty():
			continue
		var p0: Dictionary = od.pieces[0]
		if p0["kind"] == "lane" and int(p0["id"]) == lane_out and od.s - o.half_len < me.half_len * 2.0 + 1.5:
			return false
	return true

func _watchdog() -> void:
	for car in cars:
		var drv := car.driver as TrafficAIDriver
		if drv == null or drv.stuck_t < 45.0:
			continue
		if Vector2(cam_pos.x, cam_pos.z).distance_to(car.pos2) < 70.0:
			continue
		for nid in node_occ:
			(node_occ[nid] as Dictionary).erase(car.car_id)
		for nid in node_wait:
			(node_wait[nid] as Dictionary).erase(car.car_id)
		for t in 40:
			var ln: Dictionary = net.lanes[_spawn_rng.randi() % net.lanes.size()]
			if float(ln["len"]) < car.half_len * 2.0 + 6.0:
				continue
			var s0 := _spawn_rng.randf_range(car.half_len + 1.0, float(ln["len"]) - car.half_len - 2.0)
			var p: Vector2 = (ln["a"] as Vector2) + (ln["dir"] as Vector2) * s0
			if p.distance_to(Vector2(cam_pos.x, cam_pos.z)) < 90.0:
				continue
			var ok := true
			for o in cars:
				if o != car and o.pos2.distance_to(p) < 14.0:
					ok = false
					break
			if ok:
				drv.place(net, ln["id"], s0)
				drv.stuck_t = 0.0
				stats["respawns"] += 1
				break

func honk(drv: TrafficAIDriver) -> void:
	stats["honks"] += 1
	if not _horns.is_empty():
		var hp := _horns[_horn_i % _horns.size()]
		_horn_i += 1
		hp.global_position = drv.vehicle.global_position + Vector3(0, 1.0, 0)
		if hp.stream:
			hp.pitch_scale = 0.94 if drv.vehicle.type in ["van", "shuttle"] else 1.04
			hp.play()
	honked.emit(drv.vehicle)

# ------------------------------------------------------------------ props: signals + shuttle stop signs
func _lamp_mat(c: Color, on: bool) -> StandardMaterial3D:
	var key := "sig_%s_%s" % [c.to_html(false), on]
	var m := VehicleModels.mat(key)
	m.albedo_color = c if on else c.darkened(0.75)
	m.emission_enabled = on
	m.emission = c
	m.emission_energy_multiplier = 3.0
	m.roughness = 0.2
	return m

func _build_props() -> void:
	_props = Node3D.new()
	_props.name = "TrafficProps"
	add_child(_props)
	var pole_m := VehicleModels.mat("sig_pole")
	pole_m.albedo_color = Color(0.18, 0.19, 0.2)
	pole_m.metallic = 0.6
	pole_m.roughness = 0.45
	var head_m := VehicleModels.mat("sig_head")
	head_m.albedo_color = Color(0.1, 0.1, 0.09)
	head_m.roughness = 0.5
	var roads: Array = []
	for r in TownData.ROADS:
		roads.append(r)
	for s in cfg.get("signals", []):
		var np := Vector2(float(s["x"]), float(s["z"]))
		for r in roads:
			var horiz := absf(float(r[1]) - float(r[3])) < 0.01
			var on_road := (horiz and absf(float(r[1]) - np.y) < 0.1 and np.x >= minf(r[0], r[2]) - 0.1 and np.x <= maxf(r[0], r[2]) + 0.1) \
				or (not horiz and absf(float(r[0]) - np.x) < 0.1 and np.y >= minf(r[1], r[3]) - 0.1 and np.y <= maxf(r[1], r[3]) + 0.1)
			if not on_road:
				continue
			var cross_w := 9.0
			for r2 in roads:
				var h2 := absf(float(r2[1]) - float(r2[3])) < 0.01
				if h2 != horiz and ((h2 and absf(float(r2[1]) - np.y) < 0.1) or (not h2 and absf(float(r2[0]) - np.x) < 0.1)):
					cross_w = float(r2[4])
			var w: float = r[4]
			for sgn in [-1.0, 1.0]:
				# approach travelling in direction d (towards the node); skip arms the road doesn't have
				var d := Vector2(sgn, 0) if horiz else Vector2(0, sgn)
				var arm := np - d * 10.0
				var lo := minf(r[0], r[2]) if horiz else minf(r[1], r[3])
				var hi := maxf(r[0], r[2]) if horiz else maxf(r[1], r[3])
				var ac := arm.x if horiz else arm.y
				if ac < lo or ac > hi:
					continue
				var rt := TrafficNet.right_of(d)
				var base := np - d * (cross_w * 0.5 + 0.9) + rt * (w * 0.5 + 1.0)
				var y := TownData.ground_y(base.x, base.y)
				var pole := MeshInstance3D.new()
				var cm := CylinderMesh.new()
				cm.top_radius = 0.07
				cm.bottom_radius = 0.09
				cm.height = 4.6
				pole.mesh = cm
				pole.material_override = pole_m
				pole.position = Vector3(base.x, y + 2.3, base.y)
				_props.add_child(pole)
				# mast arm reaching over the lane
				var arm_len := w * 0.5 + 0.4
				var am := MeshInstance3D.new()
				var bm := BoxMesh.new()
				bm.size = Vector3(0.1, 0.1, arm_len)
				am.mesh = bm
				am.material_override = pole_m
				var mid := base - rt * (arm_len * 0.5)
				am.position = Vector3(mid.x, y + 4.45, mid.y)
				am.rotation.y = atan2(rt.x, rt.y)
				_props.add_child(am)
				var hp2 := base - rt * (arm_len - 0.2)
				var head := Node3D.new()
				head.position = Vector3(hp2.x, y + 3.85, hp2.y)
				head.rotation.y = atan2(-d.x, -d.y)      # +Z of the head faces the oncoming cars
				_props.add_child(head)
				var hb := MeshInstance3D.new()
				var hbm := BoxMesh.new()
				hbm.size = Vector3(0.38, 1.05, 0.28)
				hb.mesh = hbm
				hb.material_override = head_m
				head.add_child(hb)
				var lamps: Array = []
				for k in 3:
					var lm := MeshInstance3D.new()
					var sm := SphereMesh.new()
					sm.radius = 0.11
					sm.height = 0.22
					sm.radial_segments = 12
					sm.rings = 6
					lm.mesh = sm
					lm.position = Vector3(0, 0.32 - k * 0.32, 0.12)
					lm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					head.add_child(lm)
					var visor := MeshInstance3D.new()
					var vm := BoxMesh.new()
					vm.size = Vector3(0.3, 0.03, 0.16)
					visor.mesh = vm
					visor.material_override = head_m
					visor.position = Vector3(0, 0.45 - k * 0.32, 0.2)
					head.add_child(visor)
					lamps.append(lm)
				_heads.append({"pos": np, "axis": "h" if horiz else "v", "lamps": lamps, "offset": float(s.get("offset_s", 0.0))})
	var sh: Dictionary = cfg.get("shuttle", {})
	for st in sh.get("stops", []):
		var sg: Array = st.get("sign", [])
		if sg.size() < 2:
			continue
		var p := Vector2(float(sg[0]), float(sg[1]))
		var y2 := TownData.ground_y(p.x, p.y) + 0.06
		var pole2 := MeshInstance3D.new()
		var cm2 := CylinderMesh.new()
		cm2.top_radius = 0.04
		cm2.bottom_radius = 0.04
		cm2.height = 2.9
		pole2.mesh = cm2
		pole2.material_override = pole_m
		pole2.position = Vector3(p.x, y2 + 1.45, p.y)
		_props.add_child(pole2)
		var plate := MeshInstance3D.new()
		var pm := BoxMesh.new()
		pm.size = Vector3(0.62, 0.78, 0.04)
		plate.mesh = pm
		plate.material_override = VehicleModels.mat("navy")
		# face the road: the sign stands beside the lane point (st.x, st.z)
		var face := (Vector2(float(st["x"]), float(st["z"])) - p)
		var yaw := atan2(face.x, face.y)
		var fwd := Vector3(sin(yaw), 0, cos(yaw))
		plate.position = Vector3(p.x, y2 + 2.45, p.y)
		plate.rotation.y = yaw
		_props.add_child(plate)
		for side in [1.0, -1.0]:
			var l := Label3D.new()
			l.text = "HARBOR STATE\nSHUTTLE\n" + str(st["name"]).to_upper()
			l.font_size = 40
			l.pixel_size = 0.0035
			l.modulate = Color(1.0, 0.82, 0.3)
			l.outline_size = 0
			l.double_sided = false
			l.position = Vector3(p.x, y2 + 2.45, p.y) + fwd * 0.025 * side
			l.rotation.y = yaw + (0.0 if side > 0 else PI)
			_props.add_child(l)

func _update_heads() -> void:
	if _heads.is_empty():
		return
	var cols := [Color(1.0, 0.12, 0.08), Color(1.0, 0.68, 0.1), Color(0.2, 1.0, 0.45)]
	for h in _heads:
		var ph := "red"
		if net:
			for n in net.nodes:
				if (n["pos"] as Vector2).distance_to(h["pos"]) < 1.0:
					ph = net.signal_phase(n["id"], h["axis"], sim_t)
					break
		else:
			ph = "green" if h["axis"] == "h" else "red"
		var on: int = {"red": 0, "yellow": 1, "green": 2}[ph]
		for k in 3:
			(h["lamps"][k] as MeshInstance3D).material_override = _lamp_mat(cols[k], k == on)

# ------------------------------------------------------------------ input, obs
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and (event as InputEventKey).keycode == KEY_F7:
		if main and main.has_method("automation_on") and main.automation_on():
			return
		var d := cycle_density()
		if main and main.has_method("toast"):
			main.toast("Traffic: %s (F7 to change)" % d)
		get_viewport().set_input_as_handled()

func nearest_m() -> float:
	if main == null or main.get("player") == null:
		return -1.0
	var pp := Vector2(main.player.global_position.x, main.player.global_position.z)
	var best := -1.0
	for c in cars:
		var d := c.pos2.distance_to(pp)
		if best < 0.0 or d < best:
			best = d
	return best

func stopped_for_player() -> bool:
	for c in cars:
		var d := c.driver as TrafficAIDriver
		if d and d.last_hit == "player" and d.v < 0.3 and d.last_hit_d < 8.0:
			return true
	return false

func obs() -> Dictionary:
	return {"enabled": density != "off", "density": density, "count": cars.size(), "cap": max_active,
		"nearest_m": snappedf(nearest_m(), 0.01), "stopped_for_player": stopped_for_player(), "honks": int(stats["honks"])}
