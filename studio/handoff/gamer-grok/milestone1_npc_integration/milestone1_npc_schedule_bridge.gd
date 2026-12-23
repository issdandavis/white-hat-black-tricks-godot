extends Node
class_name Milestone1NpcScheduleBridge
## Milestone 1 "Park-to-Cafe-Row Living Town" NPC schedule bridge (Godot 4.x, zero dependencies).
##
## GDScript port of /workspace/shared-tools/skatepark_npcs/skatepark_npcs/town_schedules.py.
## Loads milestone1_town_schedules.json and resolves, for every one of the 8 Harbor End skaters
## + 5 town/cafe locals, the active district / zone / route / crosswalk-yield / interior state at
## any (time_block, sim_time_s, traffic_vehicles). Same seed -> same result as Python.
##
## Canonical slots (Peyton, MASTER_ROADMAP_DEC18.md 4.2): morning_pre_class, midday_class_bell_rush,
## afternoon_cafe_row_hangout, dusk_string_lights. Director phases morning/midday/golden_hour/dusk
## are accepted as aliases.
##
##   var bridge := Milestone1NpcScheduleBridge.new()
##   add_child(bridge)
##   bridge.setup(7)                                   # loads res://data/skatepark/milestone1_town_schedules.json
##   var snap := bridge.resolve("midday_class_bell_rush", 18.0, [{"id": "c1", "x": -10.0, "z": 5.6, "vx": 8.0}])
##   bridge.resolve_for_minute(clock_minute, 0.0, vehicles)
##   bridge.delegate_park_reaction(director, event)   # park-local reactions stay with SkateparkNpcDirector

const DEFAULT_CONFIG := "res://data/skatepark/milestone1_town_schedules.json"
const MASK := 0xFFFFFFFF
const BLOCKS := ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
const DISTRICTS := ["harbor_skatepark", "front_st_corridor", "cafe_row", "campus_classes"]

var config_path: String = DEFAULT_CONFIG
var cfg: Dictionary = {}
var seed_value: int = 7
var nodes: Dictionary = {}
var edges: Dictionary = {}       # "a>b" (a<b) -> edge dict
var cast_order: Array = []
var by_id: Dictionary = {}
var last_error: String = ""

# ------------------------------------------------------------------ setup
func setup(p_seed: int = 7, p_config_path: String = "") -> bool:
	if p_config_path != "":
		config_path = p_config_path
	seed_value = p_seed
	if not FileAccess.file_exists(config_path):
		last_error = "missing config " + config_path
		return false
	var txt := FileAccess.get_file_as_string(config_path)
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		last_error = "bad json " + config_path
		return false
	cfg = parsed
	nodes = cfg["nodes"]
	edges.clear()
	for e in cfg["edges"]:
		edges[_ekey(str(e["a"]), str(e["b"]))] = e
	cast_order.clear()
	by_id.clear()
	for c in cfg["cast"]:
		cast_order.append(str(c["npc_id"]))
		by_id[str(c["npc_id"])] = c
	return true

# ------------------------------------------------------------------ RNG (matches skatepark_npcs.rng)
static func fnv1a32(text: String) -> int:
	var h := 0x811C9DC5
	for b in text.to_utf8_buffer():
		h = h ^ b
		h = (h * 0x01000193) & MASK
	return h

func stream_float(bi: int, npc_id: String, purpose: String) -> float:
	var s := fnv1a32("%d:%d:%s:%s" % [seed_value, bi, npc_id, purpose]) & MASK
	var x := s if s != 0 else 0x9E3779B9
	x = (x ^ ((x << 13) & MASK)) & MASK
	x = x ^ (x >> 17)
	x = (x ^ ((x << 5) & MASK)) & MASK
	x = x & MASK
	return float(x) / 4294967296.0

# ------------------------------------------------------------------ helpers
static func _ekey(a: String, b: String) -> String:
	return a + ">" + b if a < b else b + ">" + a

static func r3(x: float) -> float:
	return floor(x * 1000.0 + 0.5) / 1000.0

func canonical_block(block: String) -> String:
	if BLOCKS.has(block):
		return block
	var al: Dictionary = cfg.get("slot_aliases", {})
	return str(al.get(block, block))

func block_index(block: String) -> int:
	return BLOCKS.find(canonical_block(block))

func slot_for_minute(minute: float) -> String:
	var m := fposmod(minute, 1440.0)
	for b in BLOCKS:
		var info: Dictionary = cfg["blocks"][b]
		if float(info["start_min"]) <= m and m < float(info["end_min"]):
			return b
	return BLOCKS[0] if m < float(cfg["blocks"][BLOCKS[0]]["end_min"]) else BLOCKS[-1]

func park_phase_for(block: String) -> String:
	var i := block_index(block)
	return str(cfg["blocks"][BLOCKS[i]]["park_phase"]) if i >= 0 else ""

func edge(a: String, b: String) -> Dictionary:
	return edges.get(_ekey(a, b), {})

func route_nodes(a: String, b: String) -> Array:
	if a == b:
		return [a]
	var adj: Dictionary = {}
	for n in nodes:
		adj[n] = []
	for e in cfg["edges"]:
		adj[str(e["a"])].append(str(e["b"]))
		adj[str(e["b"])].append(str(e["a"]))
	for n in adj:
		(adj[n] as Array).sort()
	var dist: Dictionary = {a: 0.0}
	var prev: Dictionary = {}
	var done: Dictionary = {}
	while true:
		var cur = null
		var keys: Array = dist.keys()
		keys.sort()
		for n in keys:
			if not done.has(n) and (cur == null or float(dist[n]) < float(dist[cur]) - 1e-9):
				cur = n
		if cur == null or cur == b:
			break
		done[cur] = true
		for nb in adj[cur]:
			var nd: float = float(dist[cur]) + float(edge(cur, nb)["len"])
			if not dist.has(nb) or nd < float(dist[nb]) - 1e-9:
				dist[nb] = nd
				prev[nb] = cur
	if not dist.has(b):
		last_error = "no route %s -> %s" % [a, b]
		return []
	var path: Array = [b]
	while path[-1] != a:
		path.append(prev[path[-1]])
	path.reverse()
	return path

func _prev_node(npc: Dictionary, bi: int) -> String:
	if bi == 0:
		return str(npc["home"])
	return str(npc["schedule"][BLOCKS[bi - 1]]["node"])

# ------------------------------------------------------------------ vehicles
func _veh_list(traffic_vehicles: Array) -> Array:
	var out: Array = []
	for i in traffic_vehicles.size():
		var v: Dictionary = traffic_vehicles[i]
		out.append({"id": str(v.get("id", "veh_%d" % i)), "x": float(v["x"]), "z": float(v["z"]),
			"vx": float(v.get("vx", 0.0)), "half_len": float(v.get("half_len", 2.3))})
	return out

func vehicle_gap(cw: Dictionary, v: Dictionary) -> float:
	if absf(float(v["z"]) - float(cw["road_c"])) > float(cw["road_half_w"]) + 1.0:
		return 1e9
	return maxf(0.0, absf(float(v["x"]) - float(cw["x"])) - float(cw["half_band_m"]) - float(v["half_len"]))

## Returns {} when clear, else {"id": vehicle id, "gap": gap m}.
func crosswalk_threat(cw_id: String, vehicles: Array) -> Dictionary:
	var cw: Dictionary = cfg["crosswalks"][cw_id]
	var gap_min := float(cfg["tuning"]["min_vehicle_gap_m"])
	var best: Dictionary = {}
	for v in vehicles:
		var g := vehicle_gap(cw, v)
		if g >= gap_min:
			continue
		var approaching: bool = (float(v["x"]) < float(cw["x"]) and float(v["vx"]) >= -0.1) or \
			(float(v["x"]) > float(cw["x"]) and float(v["vx"]) <= 0.1) or g <= 0.0
		if not approaching:
			continue
		if best.is_empty() or g < float(best["gap"]) - 1e-9:
			best = {"id": v["id"], "gap": g}
	return best

# ------------------------------------------------------------------ resolve
func resolve_npc(npc_id: String, block: String, sim_time_s: float, traffic_vehicles: Array = []) -> Dictionary:
	var bi := block_index(block)
	if bi < 0:
		last_error = "unknown time_block " + block
		return {}
	block = BLOCKS[bi]
	var npc: Dictionary = by_id[npc_id]
	var slot: Dictionary = npc["schedule"][block]
	var vehicles := _veh_list(traffic_vehicles)
	var t := maxf(0.0, sim_time_s)
	var start := _prev_node(npc, bi)
	var dest := str(slot["node"])
	var path := route_nodes(start, dest)
	var depart := 0.0
	if path.size() > 1:
		depart = float(cfg["tuning"]["depart_jitter_s"]) * stream_float(bi, npc_id, "depart")
	var speed := float(npc.get("speed_mps", cfg["tuning"]["walk_speed_mps"]))
	if str(slot.get("mode", "walk")) == "skate":
		speed = float(npc.get("skate_speed_mps", cfg["tuning"]["skate_speed_mps"]))

	var segs: Array = []   # [a, b, edge, len]
	var total := 0.0
	for i in range(1, path.size()):
		var e := edge(path[i - 1], path[i])
		var L := float(e["len"])
		segs.append([path[i - 1], path[i], e, L])
		total += L

	var state := "at_spot"
	var yielding := false
	var yield_reason := ""
	var yield_vehicle := ""
	var s := 0.0
	var arrival_t := depart
	if path.size() > 1:
		if t < depart:
			state = "departing"
		else:
			var budget_t := t - depart
			for sg in segs:
				var e: Dictionary = sg[2]
				var L: float = sg[3]
				var seg_t := L / speed
				if str(e["kind"]) == "cross":
					var threat := crosswalk_threat(str(e["crosswalk"]), vehicles)
					if not threat.is_empty() and budget_t > 1e-9:
						state = "crosswalk_wait"
						yielding = true
						yield_reason = "vehicle_within_gap"
						yield_vehicle = str(threat["id"])
						budget_t = 0.0
						break
				if budget_t >= seg_t - 1e-9:
					s += L
					budget_t -= seg_t
				else:
					s += maxf(0.0, budget_t) * speed
					budget_t = 0.0
					if state != "crosswalk_wait":
						state = "crossing" if str(e["kind"]) == "cross" else "traveling"
					break
			arrival_t = depart + total / speed
			if s >= total - 1e-6 and state != "crosswalk_wait":
				state = "at_spot"
		if state == "departing":
			s = 0.0

	var pos_a: String = path[0]
	var pos_b: String = path[0]
	var frac := 0.0
	var on_cross := false
	var acc := 0.0
	for sg in segs:
		var L: float = sg[3]
		if s <= acc + L + 1e-9:
			frac = 0.0 if L <= 0.0 else minf(1.0, maxf(0.0, (s - acc) / L))
			pos_a = sg[0]
			pos_b = sg[1]
			on_cross = str((sg[2] as Dictionary)["kind"]) == "cross" and frac > 0.02 and frac < 0.98
			break
		acc += L
	var na: Dictionary = nodes[pos_a]
	var nb: Dictionary = nodes[pos_b]
	var seg_kind := "walk"
	for sg in segs:
		if sg[0] == pos_a and sg[1] == pos_b:
			seg_kind = str((sg[2] as Dictionary)["kind"])
	var here: Dictionary
	var frame: String
	var px: float
	var pz: float
	if seg_kind == "door" or seg_kind == "portal" or str(na["frame"]) != str(nb["frame"]):
		var use_b := frac >= 0.5
		here = nb if use_b else na
		frame = str(here["frame"])
		px = float(here["pos"][0])
		pz = float(here["pos"][1])
		if state == "traveling" or state == "crossing":
			state = "entering" if nb.has("interior") else "exiting"
	else:
		frame = str(na["frame"])
		px = float(na["pos"][0]) + (float(nb["pos"][0]) - float(na["pos"][0])) * frac
		pz = float(na["pos"][1]) + (float(nb["pos"][1]) - float(na["pos"][1])) * frac
		here = nb if frac >= 0.5 else na
	var arrived: bool = state == "at_spot" and s >= total - 1e-6

	var interior := ""
	var district := str(here["district"])
	var zone := str(here["zone"])
	var activity := "walking"
	var clip := str(cfg["clips"]["walk_carry_board"]) if str(slot.get("mode", "walk")) == "skate" else str(cfg["clips"]["walk"])
	if state == "crosswalk_wait":
		activity = "waiting_to_cross"
		clip = str(cfg["clips"]["wait"])
	if arrived:
		var dn: Dictionary = nodes[dest]
		district = str(dn["district"])
		zone = str(dn["zone"])
		frame = str(dn["frame"])
		px = float(dn["pos"][0])
		pz = float(dn["pos"][1])
		activity = str(slot["activity"])
		clip = str(slot["clip"])
		interior = str(dn.get("interior", ""))
		if interior != "":
			state = "inside"
		elif dn.has("door_of"):
			state = "at_door"
	var progress := 1.0 if total <= 0.0 else minf(1.0, s / total)
	var present: bool = not (arrived and bool(slot.get("absent", false)))
	var delegate := "skatepark" if (arrived and district == "harbor_skatepark" and str(npc["kind"]) == "skater") else ""
	return {
		"npc_id": npc_id, "name": str(npc["name"]), "kind": str(npc["kind"]), "block": block,
		"district": district, "zone": zone, "activity": activity, "state": state,
		"frame": frame, "pos": [r3(px), r3(pz)],
		"route_id": "%s>%s" % [start, dest], "route_progress": r3(progress),
		"on_crosswalk": on_cross, "yielding": yielding, "yield_reason": yield_reason,
		"yield_vehicle": yield_vehicle, "interior": interior, "animation_clip_id": clip,
		"reaction_delegate": delegate, "present": present,
		"depart_s": r3(depart), "arrive_s": r3(arrival_t),
	}

func resolve(block: String, sim_time_s: float, traffic_vehicles: Array = []) -> Dictionary:
	var bi := block_index(block)
	if bi < 0:
		last_error = "unknown time_block " + block
		return {}
	block = BLOCKS[bi]
	var npcs: Array = []
	var occ: Dictionary = {}
	for n in cast_order:
		var r := resolve_npc(n, block, sim_time_s, traffic_vehicles)
		npcs.append(r)
		if str(r["state"]) == "inside" and str(r["interior"]) != "":
			var k := str(r["interior"])
			if not occ.has(k):
				occ[k] = []
			occ[k].append(n)
	for k in occ:
		(occ[k] as Array).sort()
	return {"block": block, "sim_time_s": r3(sim_time_s), "seed": seed_value,
		"npcs": npcs, "interior_occupancy": occ}

func resolve_for_minute(minute: float, sim_time_s: float, traffic_vehicles: Array = []) -> Dictionary:
	return resolve(slot_for_minute(minute), sim_time_s, traffic_vehicles)

## Live traffic helper: snapshot main.traffic.cars as bridge vehicles [{id, x, z, vx, half_len}].
func vehicles_from_traffic(traffic: Node) -> Array:
	var out: Array = []
	if traffic == null or traffic.get("cars") == null:
		return out
	var cars: Array = traffic.get("cars")
	for i in cars.size():
		var c = cars[i]
		var p: Vector2 = c.pos2
		var vx := 0.0
		if c.get("fwd2") != null and c.get("speed") != null:
			vx = float(c.fwd2.x) * float(c.speed)
		out.append({"id": "car_%d" % i, "x": p.x, "z": p.y, "vx": vx, "half_len": float(c.half_len)})
	return out

## Park-local reactions (tricks, combos, bails, ambient banter) stay with SkateparkNpcDirector.
func delegate_park_reaction(director: Node, event: Dictionary) -> Dictionary:
	if director == null or not director.has_method("handle_event"):
		return {}
	return director.handle_event(event)

# ------------------------------------------------------------------ invariants
func on_carriageway_outside_crosswalk(frame: String, x: float, z: float) -> bool:
	if frame != "world":
		return false
	var g: Dictionary = cfg["geometry"]
	if absf(z - float(g["front_st_c"])) < float(g["front_st_half_w"]) - 0.05:
		for k in cfg["crosswalks"]:
			var cw: Dictionary = cfg["crosswalks"][k]
			if absf(x - float(cw["x"])) <= float(cw["half_band_m"]):
				return false
		return true
	return false

# ------------------------------------------------------------------ replay + hash (same string as Python state_hash)
func replay_day(step_s: float = 10.0) -> Array:
	var out: Array = []
	for b in BLOCKS:
		var dur := float(cfg["blocks"][b]["duration_s"])
		var t := 0.0
		while t <= dur + 1e-9:
			out.append(resolve(b, t, []))
			t += step_s
	return out

static func _f3(x: float) -> String:
	return "%.3f" % r3(x)

static func state_hash(frames: Array) -> String:
	var parts: Array = []
	for fr in frames:
		for n in fr["npcs"]:
			parts.append("%s:%s:%s:%s:%s:%s:%s:%s:%s" % [
				str(fr["block"]), str(n["npc_id"]), str(n["district"]), str(n["zone"]), str(n["state"]),
				_f3(float(n["pos"][0])), _f3(float(n["pos"][1])), str(n["animation_clip_id"]), str(n["yield_vehicle"])])
	return "|".join(parts).md5_text()
