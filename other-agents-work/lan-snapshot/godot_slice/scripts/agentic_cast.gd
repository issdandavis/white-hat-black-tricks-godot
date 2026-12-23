class_name AgenticCast
extends RefCounted
## Dec 9 characters brief: townsfolk built with Codet's agentic_npc kit (data/npcs/<id>.json) that
## only exist with -- --agentic-npcs (opt-in while we test them; default runs, play_day1/2 and replays
## never see them). Each gets a TownWalker body from existing PersonModel parts; its authored fallback
## plan is generated from the JSON schedule, and the brain (npc_driver.gd) drives it from there.
## HARD RULE: places only ever come from the definition/world JSON; nobody follows Jules.

const CAST_PATH := "res://data/agentic_cast.json"
static var _cast := {}

## id -> {speed, look (Colors converted), source}. Read once from data/agentic_cast.json.
static func cast() -> Dictionary:
	if not _cast.is_empty():
		return _cast
	var f := FileAccess.open(CAST_PATH, FileAccess.READ)
	if f == null:
		return _cast
	var d = JSON.parse_string(f.get_as_text())
	if typeof(d) != TYPE_DICTIONARY:
		return _cast
	var ids: Array = d.keys()
	ids.sort()
	for id in ids:
		if str(id).begins_with("_") or typeof(d[id]) != TYPE_DICTIONARY:
			continue
		var look := {}
		var src: Dictionary = d[id].get("look", {})
		for k in src:
			var v = src[k]
			if typeof(v) == TYPE_STRING and str(v).begins_with("#") and str(v).length() == 7:
				look[k] = Color(str(v))
			else:
				look[k] = v
		_cast[id] = {"speed": float(d[id].get("speed", 2.2)), "look": look, "source": str(d[id].get("source", "")),
			"fixed_slots": d[id].get("fixed_slots", [])}
	return _cast

static func def_path(id: String) -> String:
	return "res://data/npcs/%s.json" % id

static func load_def(id: String) -> Dictionary:
	var f := FileAccess.open(def_path(id), FileAccess.READ)
	if f == null:
		return {}
	var d = JSON.parse_string(f.get_as_text())
	return d if typeof(d) == TYPE_DICTIONARY else {}

static func hm(s: String) -> int:
	var p := s.split(":")
	return int(p[0]) * 60 + int(p[1])

## The definition's schedule as a TownNPC plan: [[minute, spot, line], ...] sorted, spot = engine spot.
static func plan_from(d: Dictionary) -> Array:
	var out: Array = []
	for s in d.get("schedule", []):
		out.append([hm(str(s["from"])), str(s["place"]), str(s.get("line", ""))])
	out.sort_custom(func(a, b): return a[0] < b[0])
	if out.is_empty() or out[0][0] > 0:
		var last: Array = out[out.size() - 1] if not out.is_empty() else [0, str(d.get("identity", {}).get("home", "home_b")), ""]
		out.push_front([0, last[1], last[2]])
	return out

## Spawns every cast member into main.town_npcs. Returns their definition ids (for npc_hookup's `only`).
static func spawn(main: Node) -> Array:
	var ids: Array = []
	var c := cast()
	for id in c:
		var d := load_def(id)
		if d.is_empty():
			push_warning("agentic_cast: no definition for '%s'" % id)
			continue
		var w := TownWalker.new()
		w.setup(str(d["identity"]["engine_name"]), plan_from(d), own_spots(main.all_spots, id), c[id]["look"], float(c[id]["speed"]))
		w.setup_town(main.town)
		w.overrides = fixed_overrides(d, c[id].get("fixed_slots", []))
		w.name = "Cast_" + id
		w.set_meta("agentic_id", id)
		main.add_child(w)
		main.town_npcs.append(w)
		ids.append(id)
	return ids

## Authored roster plan: the named schedule slots become every-day (day -1) authored overrides, so TownNPC
## keeps them even when the utility brain drifts (Odessa's afternoon desk shift, seed 7). The driver copies
## these as `authored`, and authored overrides always come before the brain's.
static func fixed_overrides(d: Dictionary, ids: Array) -> Array:
	var out: Array = []
	for s in d.get("schedule", []):
		if ids.has(str(s.get("id", ""))):
			out.append({"day": -1, "from": float(hm(str(s["from"]))), "to": float(hm(str(s["to"]))), "spot": str(s["place"]),
				"line": str(s.get("line", "")), "fixed": str(s["id"]), "action": str(s["action"])})
	return out

## The authored fixed slot active now, or {}.
static func fixed_now(w: Node, minute: float) -> Dictionary:
	for o in w.overrides:
		if int(o["day"]) == -1 and o.has("fixed") and minute >= float(o["from"]) and minute < float(o["to"]):
			return o
	return {}

## Their own copy of the spot table, each visible spot nudged 0.8 m sideways (deterministic per id) so they
## never stand inside the regular at the same spot (Dez at June's bakery counter). Faces stay on the object.
static func own_spots(all: Dictionary, id: String) -> Dictionary:
	var out: Dictionary = all.duplicate(true)
	var sgn := 1.0 if (hash(id) & 1) == 0 else -1.0
	for k in out:
		var sp: Dictionary = out[k]
		if bool(sp.get("hidden", false)):
			continue
		var seat := sp.has("use") and str(sp["use"].get("act", "")) in ["sit", "lie_down", "lie", "sleep"]
		var side := Vector3(0.8, 0, 0)
		if sp.has("use"):
			var f: Vector3 = sp["use"]["face"] - sp["pos"]
			f.y = 0.0
			if f.length() > 0.05:
				f = f.normalized()
				# seats: slide 0.5 m along the bench (sideways to the facing), never off it
				side = Vector3(-f.z, 0, f.x) * (0.5 if seat else 0.8)
			elif seat:
				continue
		elif SmartProps.object_at(str(k)) in ["bench", "bed", "couch"]:
			continue      # a seat with no facing info: don't guess, keep the authored spot
		sp["pos"] = sp["pos"] + side * sgn
	return out

static func walker(main: Node, id: String) -> TownWalker:
	for w in main.town_npcs:
		if str(w.get_meta("agentic_id", "")) == id:
			return w
	return null

static func driver(main: Node, id: String) -> Node:
	for drv in main.agentic_drivers:
		if drv.brain != null and str(drv.brain.id) == id:
			return drv
	return null

static var _talks := {}

## What a cast member says when Jules talks to them: the definition's dialogue pool for what the brain
## is doing right now (deterministic rotation), else the slot line. Raises the voice hook.
static func talk_line(main: Node, w: TownWalker) -> String:
	var id := str(w.get_meta("agentic_id", ""))
	var d := load_def(id)
	var drv := driver(main, id)
	var act := ""
	var fx := fixed_now(w, main.clock.minute)
	if not fx.is_empty():
		act = str(fx["action"])
	elif drv != null and drv.brain != null:
		act = str(drv.brain.doing)
	if act == "":
		for s in d.get("schedule", []):
			if str(s["place"]) == w.target_spot(main.clock.minute):
				act = str(s["action"])
	var pool: Array = d.get("dialogue", {}).get("lines", {}).get(act, [])
	if pool.is_empty():
		act = "idle"
		pool = d.get("dialogue", {}).get("lines", {}).get("idle", [])
	var text := w.current_line(main.clock.minute)
	var key := "slot"
	if not pool.is_empty():
		var n: int = int(_talks.get(id + act, 0))
		_talks[id + act] = n + 1
		var i := n % pool.size()
		text = str(pool[i]).replace("{partner}", "Hey")
		key = "%s/%d" % [act, i]
	if text == "":
		text = "Hey."
	VoiceHooks.request(w, id, key, text)
	return text
