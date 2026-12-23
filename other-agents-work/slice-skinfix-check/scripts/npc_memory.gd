class_name NpcMemory
extends RefCounted
## Phase 1: basic per-person memory (docs/design/core_loop.md, "Relationships with memory").
## Stored in GameState.flags.npc_memory (save v4; old saves load with {}), keyed by a stable id
## ("Wren* (first-year)" -> "wren", "Prof. Izack Thorne" -> "prof_izack_thorne"):
##   {name, talks, talks_today, first_day, last_day, fam, tags: [..], events: [[day, tag], ..],
##    pinned_firsts: [..], last_favor, last_slight}
## Every meeting goes through met() (Meters.saw calls it, so scripted beats count too); deeds call
## tag(). recall() gives a short spoken acknowledgement for the generic talk prompt only, so the
## scripted Day 1 / Day 2 lines never change. Memory never moves anyone (no schedule edits).

const FAM_MIN := -10
const FAM_MAX := 20
const EVENTS_MAX := 12
## tag -> [familiarity delta, kind]  (kind: favor | slight | first | beat | secret)
const TAGS := {
	"first_met": [0, "first"],
	"id_returned": [3, "favor"],
	"id_kept": [0, "secret"],         # Wren* never learns who kept it; the memory is Jules's guilt, not hers
	"id_sold": [-3, "slight"],
	"bought_id": [1, "beat"],
	"helped": [2, "favor"],
	"tour_done": [1, "beat"],
	"latte_bet": [1, "beat"],
	"lunch": [1, "beat"],
	"regular": [1, "beat"],
	"class_pass": [1, "beat"],
	"class_fail": [0, "beat"],
	"dive_signed": [1, "beat"],
	"dive_run": [0, "beat"],
	"lampwell_cleared": [1, "beat"],
	"lampwell_failed": [0, "beat"],
	"party_dive": [2, "favor"],
}

static func id_of(who: String) -> String:
	var n := who.split(" (")[0].replace("*", "").strip_edges().to_lower()
	var out := ""
	for ch in n:
		if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9"):
			out += ch
		elif not out.ends_with("_") and out != "":
			out += "_"
	return out.trim_suffix("_")

static func _all(st: GameState) -> Dictionary:
	var m = st.flags.get("npc_memory", null)
	if typeof(m) != TYPE_DICTIONARY:
		m = {}
		st.flags["npc_memory"] = m
	return m

static func _day(st: GameState) -> int:
	return int(st.flags.get("story_day", 0))

static func entry(st: GameState, who: String) -> Dictionary:
	var m := _all(st)
	var id := id_of(who)
	if not m.has(id):
		m[id] = {"name": who.split(" (")[0], "talks": 0, "talks_today": 0, "first_day": -1, "last_day": -1, "fam": 0,
			"tags": [], "events": [], "pinned_firsts": [], "last_favor": "", "last_slight": ""}
	var e: Dictionary = m[id]
	for k in ["tags", "events", "pinned_firsts"]:     # older/partial entries: fill missing keys
		if typeof(e.get(k)) != TYPE_ARRAY:
			e[k] = []
	for k in ["talks", "talks_today", "fam"]:
		e[k] = int(e.get(k, 0))
	for k in ["first_day", "last_day"]:
		e[k] = int(e.get(k, -1))
	return e

static func knows(st: GameState, who: String) -> bool:
	return _all(st).has(id_of(who)) and int(_all(st)[id_of(who)].get("talks", 0)) > 0

static func has_tag(st: GameState, who: String, tag: String) -> bool:
	return _all(st).has(id_of(who)) and tag in (_all(st)[id_of(who)].get("tags", []) as Array)

## A meeting (talk, order, class, a scripted beat). Returns talks_today after this one.
static func met(st: GameState, who: String) -> int:
	var e := entry(st, who)
	var d := _day(st)
	if int(e["last_day"]) != d:
		e["talks_today"] = 0
		e["fam"] = clampi(int(e["fam"]) + 1, FAM_MIN, FAM_MAX)   # +1 familiarity per story day you see them
	if int(e["talks"]) == 0:
		e["first_day"] = d
		_add_tag(e, d, "first_met")
	e["talks"] = int(e["talks"]) + 1
	e["talks_today"] = int(e["talks_today"]) + 1
	e["last_day"] = d
	return int(e["talks_today"])

## A remembered deed or beat. Repeat tags are kept once (the first day is the one remembered).
static func tag(st: GameState, who: String, t: String) -> void:
	var e := entry(st, who)
	var d := _day(st)
	if t in (e["tags"] as Array):
		return
	_add_tag(e, d, t)
	var spec: Array = TAGS.get(t.split(":")[0], [0, "beat"])
	e["fam"] = clampi(int(e["fam"]) + int(spec[0]), FAM_MIN, FAM_MAX)
	match str(spec[1]):
		"favor":
			e["last_favor"] = t
		"slight":
			e["last_slight"] = t

static func _add_tag(e: Dictionary, d: int, t: String) -> void:
	(e["tags"] as Array).append(t)
	(e["events"] as Array).append([d, t])
	if (e["events"] as Array).size() > EVENTS_MAX:
		(e["events"] as Array).pop_front()
	if t == "first_met" or (e["pinned_firsts"] as Array).size() < 3 and not t in e["pinned_firsts"] and TAGS.get(t.split(":")[0], [0, ""])[1] in ["favor", "slight", "first"]:
		(e["pinned_firsts"] as Array).append(t)

static func talked_today(st: GameState, who: String) -> bool:
	return _all(st).has(id_of(who)) and int(_all(st)[id_of(who)].get("last_day", -1)) == _day(st) and int(_all(st)[id_of(who)].get("talks_today", 0)) > 0

## A short spoken acknowledgement to put in front of a person's normal line, from what they
## remember BEFORE this talk ("" = first meeting, say the line as written). Deterministic.
static func recall(st: GameState, who: String) -> String:
	var id := id_of(who)
	if not _all(st).has(id):
		return ""
	var e := entry(st, who)
	if int(e["talks"]) == 0:
		return ""
	var tags: Array = e["tags"]
	var today := int(e["last_day"]) == _day(st) and int(e["talks_today"]) > 0
	# tagged beats first (one line per person, then the generic ones)
	match id:
		"wren":
			if "id_returned" in tags:
				return "ID hero! Lanyard's double-knotted now. " if not today else "Still got it. Checked twice. "
			if "id_sold" in tags:
				return "Someone's been swiping into Annex B as me. I'm stuck re-registering. Weird week. "
			if "id_kept" in tags:
				return "Have you seen a student ID? Blue lanyard? ...No? Okay. "
		"mara":
			if "lunch" in tags and not today:
				return "Lunch buddy. "
		"ione":
			if "tour_done" in tags and not today:
				return "My fastest tour-taker! "
		"bram":
			if "lampwell_cleared" in tags and not today:
				return "Lampwell clearer. Don't let it go to your head; it's a small head. "
	if today:
		return "Twice in one day, Jules. " if int(e["talks_today"]) == 1 else "Back again? "
	if int(e["fam"]) >= 4:
		return "Jules! Good to see you. "
	return "Oh, hey, Jules. "

## Compact view for the agent bridge (obs.npc_memory): only people Jules has met.
static func obs(st: GameState) -> Dictionary:
	var out := {}
	var m := _all(st)
	var ids := m.keys()
	ids.sort()
	for id in ids:
		var e := entry(st, str(m[id].get("name", id)))
		var tg: Array = e["tags"]
		out[id] = {"name": e["name"], "talks": e["talks"], "last_day": e["last_day"], "fam": e["fam"],
			"talked_today": int(e["last_day"]) == _day(st) and int(e["talks_today"]) > 0,
			"tags": tg.slice(maxi(0, tg.size() - 6)), "last_favor": e["last_favor"], "last_slight": e["last_slight"]}
	return out
