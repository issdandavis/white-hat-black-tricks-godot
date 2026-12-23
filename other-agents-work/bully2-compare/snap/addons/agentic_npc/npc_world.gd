extends RefCounted
## Places (id -> {pos:[x,z], affords:[...], hours, private, engine_spot}) from a world JSON
## written by `npc export-godot` (same file the Python simulator uses).

var id := ""
var start_weekday := "mon"
var places := {}          # id -> Dictionary
var place_ids: Array = [] # sorted
# Smart objects (world JSON "objects"): things that advertise affordances. Static data + runtime state.
var objects := {}         # id -> Dictionary (capacity/priority defaulted, "_hours" parsed)
var object_ids: Array = []   # sorted
var _objs_at := {}        # place id -> [object ids] (sorted)
var _affs := {}           # place id -> {affordance: true} (place + object-advertised)
var now_day := 1
var occupants := {}       # object id -> {npc id: true}
var uses := {}            # object id -> [day, count]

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
	for pid in place_ids:
		_affs[pid] = {}
		for a in places[pid]["affords"]:
			_affs[pid][str(a)] = true
	var objs: Array = data.get("objects", []).duplicate()
	objs.sort_custom(func(x, y): return str(x["id"]) < str(y["id"]))
	for o in objs:
		var q: Dictionary = o.duplicate(true)
		if not q.has("capacity"):
			q["capacity"] = 1
		if not q.has("priority"):
			q["priority"] = 0.0
		if q.has("hours"):
			q["_hours"] = [hhmm(q["hours"][0]), hhmm(q["hours"][1])]
		objects[str(q["id"])] = q
		object_ids.append(str(q["id"]))
		var pl := str(q["place"])
		if not _objs_at.has(pl):
			_objs_at[pl] = []
		_objs_at[pl].append(str(q["id"]))
		if _affs.has(pl):
			for adv in q["advertises"]:
				_affs[pl][str(adv["affordance"])] = true
	reset_runtime()
	return self

func has(pid: String) -> bool:
	return places.has(pid)

## Static: the place itself or any smart object at it offers this affordance (ignores hours/occupancy).
func affords(pid: String, aff: String) -> bool:
	return _affs[pid].has(aff)

# ---- smart objects (mirrors world.py) ------------------------------------------------
func reset_runtime() -> void:
	now_day = 1
	occupants = {}
	for oid in object_ids:
		occupants[oid] = {}
	uses = {}

func set_time(day: int) -> void:
	now_day = day

func objects_at(pid: String) -> Array:
	var out: Array = []
	for oid in _objs_at.get(pid, []):
		out.append(objects[oid])
	return out

func base_affords(pid: String, aff: String) -> bool:
	return aff in places[pid]["affords"]

func _advertises(o: Dictionary, aff: String) -> bool:
	for a in o["advertises"]:
		if str(a["affordance"]) == aff:
			return true
	return false

## True when only smart objects (not the place) offer `aff` here: objects gate the action.
func object_only(pid: String, aff: String) -> bool:
	if base_affords(pid, aff):
		return false
	for o in objects_at(pid):
		if _advertises(o, aff):
			return true
	return false

func uses_today(oid: String) -> int:
	var u = uses.get(oid)
	return int(u[1]) if u != null and int(u[0]) == now_day else 0

func object_free(o: Dictionary, minute: int, npc_id := "") -> bool:
	if o.has("_hours") and not in_window(minute, int(o["_hours"][0]), int(o["_hours"][1])):
		return false
	if o.has("uses_per_day") and uses_today(str(o["id"])) >= int(o["uses_per_day"]):
		return false
	var occ: Dictionary = occupants.get(str(o["id"]), {})
	var n := occ.size()
	if npc_id != "" and occ.has(npc_id):
		n -= 1
	return n < int(o["capacity"])

## Free objects at `pid` advertising `aff`, best first (priority desc, id).
func objects_offering(pid: String, aff: String, minute: int, npc_id := "") -> Array:
	var out: Array = []
	for o in objects_at(pid):
		if _advertises(o, aff) and object_free(o, minute, npc_id):
			out.append(o)
	out.sort_custom(func(x, y):
		if float(x["priority"]) != float(y["priority"]):
			return float(x["priority"]) > float(y["priority"])
		return str(x["id"]) < str(y["id"]))
	return out

func can_use(pid: String, aff: String, minute: int, npc_id := "") -> bool:
	if base_affords(pid, aff):
		return true
	return not objects_offering(pid, aff, minute, npc_id).is_empty()

func claim(pid: String, aff: String, minute: int, npc_id: String) -> Variant:
	var offers := objects_offering(pid, aff, minute, npc_id)
	if offers.is_empty():
		return null
	var o: Dictionary = offers[0]
	occupants[str(o["id"])][npc_id] = true
	var u = uses.get(str(o["id"]))
	if u != null and int(u[0]) == now_day:
		u[1] = int(u[1]) + 1
	else:
		uses[str(o["id"])] = [now_day, 1]
	return o

func release(oid: String, npc_id: String) -> void:
	if occupants.has(oid):
		occupants[oid].erase(npc_id)

func advert(o: Dictionary, aff: String) -> Dictionary:
	for a in o["advertises"]:
		if str(a["affordance"]) == aff:
			return a
	return {}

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
