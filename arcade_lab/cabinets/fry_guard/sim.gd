extends ArcadeSim
## Fry Guard (arcade cabinet #2). A pier, a paper tray of fries, gulls from both sides. A gull on the side you look at
## freezes; behind your back they hop. STOMP shoos the nearest bird on the side you look at, up to two hops away.
## A stomp at nothing makes every gull behind your back hop at once. A gull that arrives takes one fry.
## After run_s the last bus comes and every fry left is worth fry_bonus. No fries left ends the run early.
## Distances are whole hops (1 = next to the tray). One gull per hop and side: the ones behind wait in line.
## Fair: a gull lands start_hops away or further, stands at least grab_min_s next to the tray before it takes a fry,
## and two gulls never step up to the tray within fair_gap_s of each other (only a stomp at nothing breaks that).

const SIDES := [-1, 1]            # left, right
const WAIT_S := 0.1               # a gull whose next hop is not free looks again after this

# --- live state
var look := 1                     # the side Jules looks at: -1 left, 1 right
var fries := 5
var points := 0
var streak := 0                   # shoos since the last lost fry
var best_streak := 0
var gulls: Array = []             # [{id, side, dist, kind: "gull"|"captain", hits, hop_in, since, from}]
var pigeon := {}                  # {x: signed hops, dir, cross} or {}
var spawn_t := 0.0                # seconds to the next gull
var pigeon_t := 0.0               # seconds to the next pigeon (counts from pigeon_from_step on)
var near_t := 99.0                # seconds since a gull last stepped up to the tray
var stomp_cd := 0.0
var next_id := 1
var last_side := 0
var side_run := 0
var ended := ""                   # "" | "bus" | "fries"
var prev := {}                    # {} until the first tick: a button still held from the walk-up is not a press
var stats := {}

func defaults() -> Dictionary:
	return {
		"fries": 5, "run_s": 75.0, "step_s": 15.0,
		"spawn_s": [2.3, 1.8, 1.4, 1.15, 0.95],           # one value per step: seconds between gulls
		"hop_s": [1.2, 1.0, 0.84, 0.7, 0.6],              # seconds between two hops behind your back
		"jitter": 0.15,                                   # both of the above, plus or minus this share
		"first_spawn_s": 0.8, "start_hops": 5, "max_per_side": 4, "max_same_side": 3,
		"grab_min_s": 0.9, "fair_gap_s": 0.8,
		"stomp_reach": 2, "stomp_cd_s": 0.25,
		"pts_near": 50, "pts_far": 20, "fry_bonus": 100, "pigeon_cost": 30,
		"streak_x2": 5, "streak_x3": 12,
		"captain_from_step": 3, "captain_chance": 0.25, "captain_back_hops": 2,
		"pigeon_from_step": 4, "pigeon_min_s": 3.0, "pigeon_max_s": 9.0, "pigeon_speed": 1.2,
		"par": 4000,
	}

func reset(s: int, tn: Dictionary) -> void:
	super.reset(s, tn)
	look = 1
	fries = int(tuning["fries"])
	points = 0
	streak = 0
	best_streak = 0
	gulls = []
	pigeon = {}
	spawn_t = float(tuning["first_spawn_s"])
	pigeon_t = rng.randf_range(float(tuning["pigeon_min_s"]), float(tuning["pigeon_max_s"]))
	near_t = 99.0
	stomp_cd = 0.0
	next_id = 1
	last_side = 0
	side_run = 0
	ended = ""
	prev = {}
	stats = {"shoos": 0, "misses": 0, "fries_lost": 0, "captains": 0, "pigeon_hits": 0, "turns": 0}

## 1..5
func stage() -> int:
	return clampi(1 + int((t() + 1e-6) / float(tuning["step_s"])), 1, (tuning["hop_s"] as Array).size())

func multiplier() -> int:
	return 3 if streak >= int(tuning["streak_x3"]) else (2 if streak >= int(tuning["streak_x2"]) else 1)

func _by_step(key: String) -> float:
	return float(tuning[key][stage() - 1])

func _jittered(v: float) -> float:
	return v * rng.randf_range(1.0 - float(tuning["jitter"]), 1.0 + float(tuning["jitter"]))

func _tick(inputs: Dictionary) -> void:
	near_t += DT
	stomp_cd = maxf(0.0, stomp_cd - DT)
	for g in gulls:
		g["since"] += DT
	# --- inputs (held booleans; the sim finds the edges)
	var now := {"left": bool(inputs.get("left", false)), "right": bool(inputs.get("right", false)), "stomp": bool(inputs.get("stomp", false))}
	var hit := {}
	for k in now:
		hit[k] = now[k] and not bool(prev.get(k, true))
	prev = now
	if hit["left"] != hit["right"]:
		_turn(-1 if hit["left"] else 1)
	if hit["stomp"] and stomp_cd <= 0.0:
		_stomp()
	# --- the birds
	_land(DT)
	for g in _line(-look):
		if ended != "":
			return
		g["hop_in"] -= DT
		if g["hop_in"] <= 1e-9 and not _hop(g):
			g["hop_in"] = WAIT_S
	_walk_pigeon(DT)
	# --- the last bus
	if ended == "" and (tick + 1) * DT >= float(tuning["run_s"]) - 1e-6:
		points += fries * int(tuning["fry_bonus"])
		_end("bus")

func _turn(side: int) -> void:
	if side == look:
		return
	look = side
	stats["turns"] += 1
	emit("turn", {"side": side})

## The gulls of one side, the nearest first.
func _line(side: int) -> Array:
	var out := gulls.filter(func(g): return g["side"] == side)
	out.sort_custom(func(a, b): return a["dist"] < b["dist"])
	return out

func _free(side: int, dist: int) -> bool:
	return not gulls.any(func(g): return g["side"] == side and g["dist"] == dist)

# ------------------------------------------------------------------ landing
func _land(d: float) -> void:
	spawn_t -= d
	if spawn_t > 0.0:
		return
	spawn_t = _jittered(_by_step("spawn_s"))
	var side: int = SIDES[rng.randi() % 2]
	if side == last_side and side_run >= int(tuning["max_same_side"]):
		side = -side
	if _line(side).size() >= int(tuning["max_per_side"]):      # full: the other side, so staring at one side never stops the game
		side = -side
		if _line(side).size() >= int(tuning["max_per_side"]):
			return
	side_run = side_run + 1 if side == last_side else 1
	last_side = side
	var kind := "gull"
	if stage() >= int(tuning["captain_from_step"]) and rng.randf() < float(tuning["captain_chance"]) \
			and not gulls.any(func(g): return g["kind"] == "captain"):
		kind = "captain"
	add_gull(side, int(tuning["start_hops"]), kind)

## Put a gull on the pier (the check builds its situations with this too). Lands behind the line if the spot is taken.
func add_gull(side: int, dist: int, kind := "gull") -> Dictionary:
	while not _free(side, dist):
		dist += 1
	var g := {"id": next_id, "side": side, "dist": dist, "kind": kind, "hits": 2 if kind == "captain" else 1,
		"hop_in": _jittered(_by_step("hop_s")), "since": 0.0, "from": dist + 2}
	if dist == 1:
		g["hop_in"] = maxf(g["hop_in"], float(tuning["grab_min_s"]))
	next_id += 1
	gulls.append(g)
	emit("land", {"side": side, "dist": dist, "kind": kind})
	return g

# ------------------------------------------------------------------ hopping
## One hop closer (or onto the tray). false = it has to wait. forced: they heard the stomp, nobody waits.
func _hop(g: Dictionary, forced := false) -> bool:
	var to: int = g["dist"] - 1
	if to <= 0:
		_take_fry(g)
		return true
	if not _free(g["side"], to) or (to == 1 and not forced and near_t < float(tuning["fair_gap_s"])):
		return false
	g["from"] = g["dist"]
	g["dist"] = to
	g["since"] = 0.0
	g["hop_in"] = _jittered(_by_step("hop_s"))
	if to == 1:
		g["hop_in"] = maxf(g["hop_in"], float(tuning["grab_min_s"]))
		near_t = 0.0
		if not forced:
			emit("near", {"side": g["side"]})
	return true

func _take_fry(g: Dictionary) -> void:
	gulls.erase(g)
	fries -= 1
	streak = 0
	stats["fries_lost"] += 1
	emit("fry", {"side": g["side"], "kind": g["kind"], "fries": fries})
	if fries <= 0:
		_end("fries")

# ------------------------------------------------------------------ stomping
func _stomp() -> void:
	stomp_cd = float(tuning["stomp_cd_s"])
	var reach := int(tuning["stomp_reach"])
	var line := _line(look)
	var near: int = line[0]["dist"] if not line.is_empty() else 99
	if _pigeon_dist() <= reach and _pigeon_dist() < near:       # side by side with a gull, the gull gets it
		pigeon["cross"] = true
		points = maxi(0, points - int(tuning["pigeon_cost"]))
		stats["pigeon_hits"] += 1
		emit("pigeon_hit", {"side": look, "points": -int(tuning["pigeon_cost"])})
		return
	if near > reach:
		stats["misses"] += 1
		var heard := _line(-look)
		emit("miss", {"heard": heard.size()})
		for g in heard:
			if ended == "":
				_hop(g, true)
		return
	var g: Dictionary = line[0]
	g["hits"] -= 1
	if g["hits"] > 0:
		var to: int = near + int(tuning["captain_back_hops"])
		while not _free(look, to):
			to += 1
		g["from"] = near
		g["dist"] = to
		g["since"] = 0.0
		g["hop_in"] = _jittered(_by_step("hop_s"))
		emit("captain_back", {"side": look, "dist": to})
		return
	var pts := int(tuning["pts_near"] if near <= 1 else tuning["pts_far"]) * multiplier()
	gulls.erase(g)
	points += pts
	streak += 1
	best_streak = maxi(best_streak, streak)
	stats["shoos"] += 1
	if g["kind"] == "captain":
		stats["captains"] += 1
	emit("shoo", {"side": look, "dist": near, "kind": g["kind"], "points": pts, "streak": streak, "mult": multiplier()})

# ------------------------------------------------------------------ the pigeon (he takes nothing)
func start_pigeon(side: int) -> void:
	pigeon = {"x": float(side) * (float(tuning["start_hops"]) + 2.0), "dir": -side, "cross": false}
	emit("pigeon", {"side": side})

func _walk_pigeon(d: float) -> void:
	if pigeon.is_empty():
		if stage() >= int(tuning["pigeon_from_step"]):
			pigeon_t -= d
			if pigeon_t <= 0.0:
				pigeon_t = rng.randf_range(float(tuning["pigeon_min_s"]), float(tuning["pigeon_max_s"]))
				start_pigeon(SIDES[rng.randi() % 2])
		return
	pigeon["x"] += float(pigeon["dir"]) * float(tuning["pigeon_speed"]) * d
	if pigeon["x"] * pigeon["dir"] > float(tuning["start_hops"]) + 2.0:
		pigeon = {}

## Hops to the pigeon if he is on the side Jules looks at and not told off yet; 99 if not.
func _pigeon_dist() -> int:
	if pigeon.is_empty() or pigeon["cross"] or signf(pigeon["x"]) != float(look):
		return 99
	return maxi(1, int(ceil(absf(pigeon["x"]))))

# ------------------------------------------------------------------ the end
func _end(how: String) -> void:
	ended = how
	emit("bus" if how == "bus" else "out_of_fries", {"fries": fries, "bonus": fries * int(tuning["fry_bonus"])})
	emit("run_end", {"score": points, "fries": fries})

func is_done() -> bool:
	return ended != ""

func score() -> int:
	return points

func tier() -> String:
	if not is_done():
		return "-"
	var r := float(points) / float(maxi(int(tuning["par"]), 1))
	var x := "D"
	if r >= 1.0:
		x = "S"
	elif r >= 0.75:
		x = "A"
	elif r >= 0.5:
		x = "B"
	elif r >= 0.25:
		x = "C"
	if ended == "fries" and x in ["S", "A", "B"]:
		x = "C"                                   # a run that ran out of fries caps at C
	return x

func observe() -> Dictionary:
	var gs: Array = []
	for g in gulls:
		gs.append({"id": g["id"], "side": g["side"], "dist": g["dist"], "from": g["from"], "kind": g["kind"], "hits": g["hits"],
			"frozen": g["side"] == look, "hop_in": snappedf(g["hop_in"], 0.001), "since": snappedf(g["since"], 0.001)})
	var pg := {}
	if not pigeon.is_empty():
		pg = {"x": snappedf(pigeon["x"], 0.001), "dir": pigeon["dir"], "side": -1 if pigeon["x"] < 0.0 else 1,
			"dist": maxi(1, int(ceil(absf(pigeon["x"])))), "cross": pigeon["cross"]}
	return {
		"tick": tick, "t": snappedf(t(), 0.001), "time_left": snappedf(maxf(0.0, float(tuning["run_s"]) - t()), 0.001),
		"stage": stage(), "look": look, "fries": fries, "score": points, "streak": streak, "mult": multiplier(),
		"gulls": gs, "pigeon": pg, "stomp_cd": snappedf(stomp_cd, 0.001), "reach": int(tuning["stomp_reach"]),
		"hop_s": _by_step("hop_s"), "ended": ended, "done": is_done(),
	}

func state() -> Dictionary:
	return {"tick": tick, "seed": seed_used, "tuning": tuning, "look": look, "fries": fries, "points": points, "streak": streak,
		"best_streak": best_streak, "gulls": gulls, "pigeon": pigeon, "spawn_t": spawn_t, "pigeon_t": pigeon_t, "near_t": near_t,
		"stomp_cd": stomp_cd, "next_id": next_id, "last_side": last_side, "side_run": side_run, "ended": ended, "prev": prev, "stats": stats}

func result() -> Dictionary:
	var r := super.result()
	r["won"] = ended == "bus"
	r["fries"] = fries
	r["ended"] = ended
	r["best_streak"] = best_streak
	r["stats"] = stats.duplicate()
	r["par"] = int(tuning["par"])
	return r
