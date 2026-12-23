extends RefCounted
## Places (id -> {pos:[x,z], affords:[...], hours, private, engine_spot}) from a world JSON
## written by `npc export-godot` (same file the Python simulator uses).

var id := ""
var start_weekday := "mon"
var places := {}          # id -> Dictionary
var place_ids: Array = [] # sorted

static func hhmm(s: String) -> int:
	var p := s.split(":")
	return int(p[0]) * 60 + int(p[1])

static func in_window(minute: int, a: int, b: int) -> bool:
	if a == b:
		return true
	if a < b:
		return minute >= a and minute < b
	return minute >= a or minute < b

func setup(data: Dictionary) -> RefCounted:
	id = str(data.get("id", "world"))
	start_weekday = str(data.get("start_weekday", "mon"))
	for p in data.get("places", []):
		var q: Dictionary = p.duplicate(true)
		if not q.has("engine_spot"):
			q["engine_spot"] = q["id"]
		if q.has("hours"):
			q["_hours"] = [hhmm(q["hours"][0]), hhmm(q["hours"][1])]
		places[str(q["id"])] = q
	place_ids = places.keys()
	place_ids.sort()
	return self

func has(pid: String) -> bool:
	return places.has(pid)

func affords(pid: String, aff: String) -> bool:
	return aff in places[pid]["affords"]

func is_private(pid: String) -> bool:
	return bool(places[pid].get("private", false))

func is_open(pid: String, minute: int) -> bool:
	var p: Dictionary = places[pid]
	if not p.has("_hours"):
		return true
	return in_window(minute, int(p["_hours"][0]), int(p["_hours"][1]))

func distance(a: String, b: String) -> float:
	if a == b:
		return 0.0
	var pa: Array = places[a]["pos"]
	var pb: Array = places[b]["pos"]
	var dx: float = float(pa[0]) - float(pb[0])
	var dz: float = float(pa[1]) - float(pb[1])
	return sqrt(dx * dx + dz * dz)

func engine_spot(pid: String) -> String:
	return str(places[pid].get("engine_spot", pid)) if places.has(pid) else pid
