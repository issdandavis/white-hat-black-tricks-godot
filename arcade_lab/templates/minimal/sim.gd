extends ArcadeSim
## TEMPLATE (copy the folder to cabinets/<your_id>/, rename ids/paths). A light flashes after a seeded delay;
## press "go" within window_s for a point. Every ArcadeSim method is filled in. Pure logic only (see lint_cabinet.py).

var wait_left := 0.0
var lit_left := 0.0
var round_i := 0
var points := 0
var prev_go := false

func defaults() -> Dictionary:
	return {"rounds": 10, "window_s": 0.30, "delay_min_s": 0.5, "delay_max_s": 1.5}

func reset(s: int, t: Dictionary) -> void:
	super.reset(s, t)
	round_i = 0
	points = 0
	prev_go = false
	lit_left = 0.0
	wait_left = rng.randf_range(float(tuning["delay_min_s"]), float(tuning["delay_max_s"]))

func _tick(inputs: Dictionary) -> void:
	var go := bool(inputs.get("go", false))
	var press := go and not prev_go
	prev_go = go
	if lit_left > 0.0:
		lit_left -= DT
		if press:
			points += 1
			emit("hit", {"round": round_i})
			lit_left = 0.0
		if lit_left <= 0.0:
			round_i += 1
			wait_left = rng.randf_range(float(tuning["delay_min_s"]), float(tuning["delay_max_s"]))
	else:
		wait_left -= DT
		if wait_left <= 0.0:
			lit_left = float(tuning["window_s"])
			emit("tell_start", {"round": round_i})

func observe() -> Dictionary:
	return {"tick": tick, "lit": lit_left > 0.0, "round": round_i, "score": points, "done": is_done()}

func is_done() -> bool:
	return round_i >= int(tuning["rounds"])

func score() -> int:
	return points

func tier() -> String:
	return "S" if points >= int(tuning["rounds"]) else ("A" if points * 4 >= int(tuning["rounds"]) * 3 else "C")

func state() -> Dictionary:
	return {"tick": tick, "seed": seed_used, "tuning": tuning, "wait_left": wait_left, "lit_left": lit_left, "round": round_i, "points": points, "prev_go": prev_go}
