extends ArcadeSim
## Parry Pulse (Cafe Row cabinet #1). Pulses telegraph from a core; hit PARRY in the window, DODGE the rings.
## Tunes the Lampwell numbers (dive_melee.gd / needs.gd): parry window per Dive Focus tier (0.18 / 0.22 / 0.25),
## perfect 0.11, parry cooldown 0.35, dodge 0.28 s i-frames / 0.60 s cooldown (+0.10 at low Focus),
## 0.15 s input buffer, 0.40 s heavy hold. Default tuning = today's game values, so a lab run starts from the game.
## Rules mirror DiveMelee: PARRY opens a window of parry_window_s from the press; a strike that lands while the
## window is open is parried (perfect if the press was <= perfect_s before it). Pulses can be parried or dodged;
## rings can only be dodged. A parried pulse staggers the core (0.40 s, 0.80 s if perfect): tap ATTACK for a
## light counter, hold it hold_heavy_s and release for a heavy one. A press that can't happen yet is buffered.

const PALETTE := {"coral": "#FF3D6B", "gold": "#FFCC40"}
const PTS := {"parry": 100, "perfect": 50, "dodge_ring": 60, "dodge_pulse": 25, "light": 25, "heavy": 150}
const LIGHT_RECOVER_S := 0.30

# --- live state
var schedule: Array = []          # [{kind: "pulse"|"ring", tell_s, gap_s}]
var idx := 0                      # attack being telegraphed / waited for
var phase := "gap"                # gap | tell | done
var phase_t := 0.0                # seconds into the phase
var hearts := 3
var points := 0
var combo := 0
var best_combo := 0
var stun_left := 0.0
var stun_perfect := false
var counters_this_stun := 0
var parry_t := 9.0
var parry_cd := 0.0
var dodge_cd := 0.0
var iframe := 0.0
var swing_left := 0.0
var buf_kind := ""
var buf_t := 0.0
var atk_held := -1.0
var prev := {"parry": false, "dodge": false, "attack": false}
var stats := {}
var par := 0

func defaults() -> Dictionary:
	return {
		"attacks": 24, "hearts": 3, "ring_chance": 0.30,
		"tell_min_s": 0.467, "tell_max_s": 0.60,          # Floor 1 tell range
		"gap_min_s": 0.45, "gap_max_s": 1.00,
		"focus_tier": "mid",                              # low (<40 Focus) | mid | high (>=80)
		"parry_window_low_s": 0.18, "parry_window_s": 0.22, "parry_window_high_s": 0.25,
		"perfect_s": 0.11, "parry_cd_s": 0.35,
		"dodge_i_s": 0.28, "dodge_cooldown_s": 0.60, "dodge_cooldown_low_extra_s": 0.10,
		"input_buffer_s": 0.15, "hold_heavy_s": 0.40,
		"stun_s": 0.40, "perfect_stun_s": 0.80,
	}

func window() -> float:
	match str(tuning["focus_tier"]):
		"low":
			return float(tuning["parry_window_low_s"])
		"high":
			return float(tuning["parry_window_high_s"])
	return float(tuning["parry_window_s"])

func dodge_cooldown() -> float:
	return float(tuning["dodge_cooldown_s"]) + (float(tuning["dodge_cooldown_low_extra_s"]) if str(tuning["focus_tier"]) == "low" else 0.0)

func reset(s: int, tn: Dictionary) -> void:
	super.reset(s, tn)
	schedule = []
	par = 0
	for i in int(tuning["attacks"]):
		var kind := "ring" if rng.randf() < float(tuning["ring_chance"]) else "pulse"
		var tell := rng.randf_range(float(tuning["tell_min_s"]), float(tuning["tell_max_s"]))
		var gap := rng.randf_range(float(tuning["gap_min_s"]), float(tuning["gap_max_s"]))
		schedule.append({"kind": kind, "tell_s": snappedf(tell, 0.0001), "gap_s": snappedf(gap, 0.0001)})
		par += PTS["dodge_ring"] if kind == "ring" else PTS["parry"] + PTS["perfect"] + PTS["heavy"]
	idx = 0
	phase = "gap"
	phase_t = 0.0
	hearts = int(tuning["hearts"])
	points = 0
	combo = 0
	best_combo = 0
	stun_left = 0.0
	stun_perfect = false
	counters_this_stun = 0
	parry_t = 9.0
	parry_cd = 0.0
	dodge_cd = 0.0
	iframe = 0.0
	swing_left = 0.0
	buf_kind = ""
	buf_t = 0.0
	atk_held = -1.0
	prev = {"parry": false, "dodge": false, "attack": false}
	stats = {"parries": 0, "perfect": 0, "dodged": 0, "hits_taken": 0, "light": 0, "heavy": 0, "whiffs": 0, "presses": 0, "buffered": 0}

func _tick(inputs: Dictionary) -> void:
	var d := DT
	parry_t += d
	parry_cd = maxf(0.0, parry_cd - d)
	dodge_cd = maxf(0.0, dodge_cd - d)
	iframe = maxf(0.0, iframe - d)
	swing_left = maxf(0.0, swing_left - d)
	if stun_left > 0.0:
		stun_left = maxf(0.0, stun_left - d)
		if stun_left == 0.0:
			emit("stun_end", {"counters": counters_this_stun})
	# --- inputs (held booleans; the sim finds the edges, like Input.is_action_just_pressed)
	var now := {"parry": bool(inputs.get("parry", false)), "dodge": bool(inputs.get("dodge", false)), "attack": bool(inputs.get("attack", false))}
	if now["parry"] and not prev["parry"]:
		_press("parry")
	if now["dodge"] and not prev["dodge"]:
		_press("dodge")
	if now["attack"] and not prev["attack"]:
		atk_held = 0.0
	elif not now["attack"] and prev["attack"] and atk_held >= 0.0:
		_press("heavy" if atk_held >= float(tuning["hold_heavy_s"]) else "light")
		atk_held = -1.0
	if atk_held >= 0.0:
		atk_held += d
	prev = now
	if buf_kind != "":
		buf_t -= d
		if buf_t <= 0.0:
			emit("buffer_drop", {"kind": buf_kind})
			buf_kind = ""
		elif _do(buf_kind):
			stats["buffered"] += 1
			buf_kind = ""
	# --- the core's attack pattern
	if phase == "done":
		return
	phase_t += d
	var a: Dictionary = schedule[idx]
	if phase == "gap":
		if phase_t >= float(a["gap_s"]) - 1e-9:
			phase = "tell"
			phase_t = 0.0
			emit("tell_start", {"index": idx, "kind": a["kind"], "tell_s": a["tell_s"]})
	elif phase == "tell":
		if phase_t >= float(a["tell_s"]) - 1e-9:
			_strike(a)
			idx += 1
			phase_t = 0.0
			phase = "done" if (idx >= schedule.size() or hearts <= 0) else "gap"
			if phase == "done":
				emit("run_end", {"hearts": hearts, "score": points})

func _strike(a: Dictionary) -> void:
	var kind := str(a["kind"])
	if kind == "pulse" and parry_t <= window():
		var perfect := parry_t <= float(tuning["perfect_s"])
		stats["parries"] += 1
		_gain(PTS["parry"] + (PTS["perfect"] if perfect else 0))
		if perfect:
			stats["perfect"] += 1
		stun_perfect = perfect
		stun_left = float(tuning["perfect_stun_s"] if perfect else tuning["stun_s"])
		counters_this_stun = 0
		parry_t = 9.0
		emit("perfect" if perfect else "parry", {"index": idx})
		return
	if iframe > 0.0:
		stats["dodged"] += 1
		_gain(PTS["dodge_ring"] if kind == "ring" else PTS["dodge_pulse"])
		emit("dodge", {"index": idx, "kind": kind})
		return
	hearts -= 1
	combo = 0
	stats["hits_taken"] += 1
	emit("hit", {"index": idx, "kind": kind, "hearts": hearts})

func _gain(base: int) -> void:
	combo += 1
	best_combo = maxi(best_combo, combo)
	points += int(round(base * (1.0 + 0.1 * mini(combo - 1, 10))))

## One press; if it can't happen now it is buffered for input_buffer_s (a newer press replaces it).
func _press(kind: String) -> void:
	stats["presses"] += 1
	if _do(kind):
		buf_kind = ""
	else:
		buf_kind = kind
		buf_t = float(tuning["input_buffer_s"])

func _do(kind: String) -> bool:
	match kind:
		"parry":
			if parry_cd > 0.0:
				return false
			parry_t = 0.0
			parry_cd = float(tuning["parry_cd_s"])
			swing_left = 0.0                     # a parry cancels a swing (as in DiveMelee)
			emit("parry_press", {})
			return true
		"dodge":
			if dodge_cd > 0.0 or iframe > 0.0:
				return false
			iframe = float(tuning["dodge_i_s"])
			dodge_cd = dodge_cooldown()
			emit("dodge_press", {})
			return true
		"light", "heavy":
			if swing_left > 0.0:
				return false
			swing_left = LIGHT_RECOVER_S
			if stun_left > 0.0:
				counters_this_stun += 1
				stats[kind] += 1
				points += PTS[kind]
				emit(kind, {"points": PTS[kind]})
				if kind == "heavy":
					stun_left = 0.0                  # the heavy ends the stagger
			else:
				stats["whiffs"] += 1
				emit("whiff", {"kind": kind})
			return true
	return false

func is_done() -> bool:
	return phase == "done" and stun_left <= 0.0

func score() -> int:
	return points

func won() -> bool:
	return is_done() and hearts > 0

func tier() -> String:
	if not is_done():
		return "-"
	var r := float(points) / float(maxi(par, 1))
	var t := "D"
	if r >= 1.0:
		t = "S"
	elif r >= 0.75:
		t = "A"
	elif r >= 0.5:
		t = "B"
	elif r >= 0.25:
		t = "C"
	if hearts <= 0 and t in ["S", "A", "B"]:
		t = "C"                                   # a run that ran out of hearts caps at C
	return t

func time_to_strike() -> float:
	if phase != "tell":
		return -1.0
	return float(schedule[idx]["tell_s"]) - phase_t

func observe() -> Dictionary:
	var a: Dictionary = schedule[mini(idx, schedule.size() - 1)] if not schedule.is_empty() else {}
	return {
		"tick": tick, "t": snappedf(t(), 0.001), "phase": phase, "index": idx, "attacks": schedule.size(),
		"kind": str(a.get("kind", "")) if phase == "tell" else "",
		"tell_progress": snappedf(clampf(phase_t / float(a["tell_s"]), 0.0, 1.0), 0.001) if phase == "tell" else 0.0,
		"time_to_strike": snappedf(time_to_strike(), 0.001),
		"hearts": hearts, "score": points, "combo": combo, "window_s": window(),
		"parry_open": parry_t <= window(), "parry_cd": snappedf(parry_cd, 0.001), "dodge_cd": snappedf(dodge_cd, 0.001),
		"iframe": snappedf(iframe, 0.001), "stun_left": snappedf(stun_left, 0.001), "stun_perfect": stun_perfect,
		"atk_held": snappedf(atk_held, 0.001), "heavy_ready": atk_held >= float(tuning["hold_heavy_s"]),
		"buffered": buf_kind, "done": is_done(),
	}

func state() -> Dictionary:
	return {"tick": tick, "seed": seed_used, "tuning": tuning, "idx": idx, "phase": phase, "phase_t": phase_t, "hearts": hearts,
		"points": points, "combo": combo, "best_combo": best_combo, "stun_left": stun_left, "stun_perfect": stun_perfect,
		"parry_t": parry_t, "parry_cd": parry_cd, "dodge_cd": dodge_cd, "iframe": iframe, "swing_left": swing_left,
		"buf_kind": buf_kind, "buf_t": buf_t, "atk_held": atk_held, "prev": prev, "stats": stats, "schedule": schedule}

func result() -> Dictionary:
	var r := super.result()
	r["won"] = won()
	r["hearts"] = hearts
	r["best_combo"] = best_combo
	r["stats"] = stats.duplicate()
	r["par"] = par
	return r
