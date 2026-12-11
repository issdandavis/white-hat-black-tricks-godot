class_name MacroSkills
extends RefCounted
## Progress belongs to the save, never to the HUD or a particular sport's controller.
## Five practice points per rank. Repeatable activities have a daily key and a per-skill cap.
const SKILLS := ["athletics", "coordination", "precision", "intelligence", "creativity", "social", "handiness", "discipline"]
const STEP := 5
const MAX_RANK := 10
const DAILY_LIMIT := 8
const ONCE := ["couch", "unpack", "return_id", "python_lab", "hearing"]
const AWARDS := {
	"couch": {"athletics": 2, "handiness": 1},
	"unpack": {"handiness": 3, "discipline": 1},
	"build": {"handiness": 2, "creativity": 2},
	"meet": {"social": 2},
	"return_id": {"social": 3, "discipline": 1},
	"study": {"discipline": 2, "intelligence": 1},
	"workshop": {"creativity": 3, "discipline": 1},
	"python_lab": {"intelligence": 3, "precision": 2},
	"hearing": {"social": 2, "creativity": 2},
	"arcade": {"precision": 2, "coordination": 1},
	"dive_clear": {"precision": 2, "discipline": 1},
	"ollie": {"athletics": 2, "coordination": 2},
	"grind": {"precision": 2, "coordination": 2},
	"manual": {"coordination": 2, "athletics": 1},
	"spin": {"creativity": 2, "coordination": 1},
}
const COURSES := {
	"python": {"intelligence": 2, "discipline": 1},
	"math98": {"intelligence": 2, "precision": 1},
	"workshop_demo": {"handiness": 2, "intelligence": 1},
	"comp": {"creativity": 2, "discipline": 1},
}
const PRACTICE := {
	"athletics": "Move furniture or land an ollie",
	"coordination": "Hold a manual or play at the arcade",
	"precision": "Finish a grind or pass MATH 98",
	"intelligence": "Study or complete a Python lab",
	"creativity": "Write, build or land a spin",
	"social": "Spend time with classmates",
	"handiness": "Unpack, build or take Code Workshop",
	"discipline": "Study and finish classes",
}

static func progress(st: GameState) -> Dictionary:
	var data: Dictionary = st.flags.get("macro_skills", {})
	if data.is_empty():
		var legacy := clampi(int(st.flags.get("athletic", 0)), 0, STEP * MAX_RANK)
		data = {"points": {"athletics": legacy}, "once": {}, "day": -1, "seen": {}, "earned": {}, "bests": {}}
		if legacy > 0 and st.flags.get("couch_choice", "") == "wrestle":
			data["once"]["couch"] = true
		st.flags["macro_skills"] = data
	return data

static func points(st: GameState, skill: String) -> int:
	return clampi(int(progress(st)["points"].get(skill, 0)), 0, STEP * MAX_RANK)

static func rank_of(st: GameState, skill: String) -> int:
	return floori(float(points(st, skill)) / STEP)

static func record(st: GameState, event: String, day: int, unique_key: String = "") -> Array:
	var gains: Dictionary = COURSES.get(unique_key, {}) if event == "class_pass" else AWARDS.get(event, {})
	if gains.is_empty():
		return []
	var data := progress(st)
	if event in ONCE:
		if data["once"].has(event):
			return []
		data["once"][event] = true
	else:
		if day < int(data["day"]):
			return []
		if day != int(data["day"]):
			data["day"] = day
			data["seen"] = {}
			data["earned"] = {}
		var key := event + "/" + unique_key
		if data["seen"].has(key):
			return []
		data["seen"][key] = true
	var raised := []
	var familiarity := 0
	for skill in gains:
		var gain := int(gains[skill])
		if not event in ONCE:
			var earned := int(data["earned"].get(skill, 0))
			gain = mini(gain, DAILY_LIMIT - earned)
			data["earned"][skill] = earned + gain
		var before := rank_of(st, skill)
		if gain > 0:
			familiarity = maxi(familiarity, before)
		data["points"][skill] = mini(STEP * MAX_RANK, points(st, skill) + gain)
		if rank_of(st, skill) > before:
			raised.append(skill)
	# Familiar activities are more fun. Only credited practice pays this once,
	# even when multiple disciplines apply. Grades still depend on answers.
	if familiarity > 0:
		Needs.add(st, "fun", float(familiarity))
	# Keep the pre-skill couch marker readable by older builds and scripts.
	if event == "couch":
		st.flags["athletic"] = int(st.flags.get("athletic", 0)) + 1
	if not raised.is_empty():
		st.skills_improved.emit(raised)
	return raised

## Personal records apply even when practice has already been credited today.
static func skate(st: GameState, day: int, event: String, info: Dictionary) -> void:
	var best: Dictionary = progress(st)["bests"]
	match event:
		"land":
			var air := float(info.get("air_t", 0.0))
			if air < 0.35 or not str(info.get("from", "")) in ["ground", "grind"]:
				return
			best["air"] = maxf(float(best.get("air", 0.0)), air)
			record(st, "ollie", day)
			if absf(float(info.get("spin_deg", 0))) >= 165.0:
				record(st, "spin", day)
		"grind_end":
			var distance := float(info.get("dist", 0.0))
			if distance >= 1.0 and str(info.get("why", "")) in ["end", "pop", "steer_off"]:
				best["grind"] = maxf(float(best.get("grind", 0.0)), distance)
				record(st, "grind", day)
		"manual_end":
			var duration := float(info.get("t", 0.0))
			if duration >= 1.0 and str(info.get("why", "")) in ["released", "ollie", "timeout"]:
				best["manual"] = maxf(float(best.get("manual", 0.0)), duration)
				record(st, "manual", day)
