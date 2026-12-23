class_name Meters
extends RefCounted
## v11 Day 2 slice: the two meters (docs/design/core_loop.md v2, "Meters").
## kind_cold: +3 Kind .. -3 Cold.  rule_rebel: -3 Rule-keeper .. +3 Rebel.
## A deed moves an axis 1 (2 if big); at most 2 per axis per story day; clamp at ±3.
## Every deed writes a reason line (the summary card shows the strongest one).
## No meter text in town: only the summary card, posture and the Dive glow show them.

const CLAMP := 3
const PER_DAY := 2
const WEEKDAYS := ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# Dive avatar seam glow by quadrant (CORE_LOOP_VISUAL_NOTES §1.3)
const GLOW := {"kind_rule": Color("#E8C86A"), "kind_rebel": Color("#FF3D6B"), "cold_rule": Color("#8FB4C8"), "cold_rebel": Color("#C4844A"), "mid": Color("#D8D2C0")}
const TIME_KINDS := ["Class", "Town", "Dive", "Travel", "Open"]

static func kc(st: GameState) -> int:
	return int(st.flags.get("kind_cold", 0))

static func rr(st: GameState) -> int:
	return int(st.flags.get("rule_rebel", 0))

static func day(st: GameState) -> int:
	return maxi(1, int(st.flags.get("story_day", 1)))

static func weekday(story_day: int) -> String:
	return WEEKDAYS[(story_day - 1) % 7]

static func _used(st: GameState, d: int, key: String) -> int:
	var u := 0
	for e in st.flags.get("meter_log", []):
		if int(e.get("day", 0)) == d:
			u += absi(int(e.get(key, 0)))
	return u

static func _cap(want: int, used: int) -> int:
	var room := maxi(0, PER_DAY - used)
	return clampi(want, -room, room)

## Apply a deed. d_kind > 0 = Kind, < 0 = Cold; d_rebel > 0 = Rebel, < 0 = Rule-keeper.
## Returns the deltas actually applied [dk, dr] (after the per-day cap and the clamp).
static func deed(st: GameState, id: String, d_kind: int, d_rebel: int, reason: String) -> Array:
	var d := day(st)
	var dk := _cap(d_kind, _used(st, d, "d_kind"))
	var dr := _cap(d_rebel, _used(st, d, "d_rebel"))
	var k0 := kc(st)
	var r0 := rr(st)
	st.flags["kind_cold"] = clampi(k0 + dk, -CLAMP, CLAMP)
	st.flags["rule_rebel"] = clampi(r0 + dr, -CLAMP, CLAMP)
	dk = kc(st) - k0
	dr = rr(st) - r0
	if not st.flags.has("meter_log") or typeof(st.flags["meter_log"]) != TYPE_ARRAY:
		st.flags["meter_log"] = []
	st.flags["meter_log"].append({"day": d, "deed": id, "d_kind": dk, "d_rebel": dr, "reason": reason})
	return [dk, dr]

static func deeds_today(st: GameState, d := -1) -> Array:
	var dd := day(st) if d < 0 else d
	var out: Array = []
	for e in st.flags.get("meter_log", []):
		if int(e.get("day", 0)) == dd:
			out.append(e)
	return out

## The day's strongest deed (biggest total move; ties go to the later one).
static func strongest(st: GameState, d := -1) -> Dictionary:
	var best := {}
	var bw := -1
	for e in deeds_today(st, d):
		var w := absi(int(e["d_kind"])) + absi(int(e["d_rebel"]))
		if w >= bw:
			bw = w
			best = e
	return best

static func quadrant(k: int, r: int) -> String:
	if k == 0 and r == 0:
		return "mid"
	return ("kind" if k >= 0 else "cold") + "_" + ("rebel" if r > 0 else "rule")

static func glow(st: GameState) -> Color:
	return GLOW[quadrant(kc(st), rr(st))]

# ------------------------------------------------------------------ the day's logs (summary card)
static func day_key(st: GameState) -> String:
	return str(day(st))

static func open_day(st: GameState, story_day: int, wake_min: float) -> void:
	st.flags["story_day"] = story_day
	var dm: Dictionary = st.flags.get("day_meters", {})
	dm[str(story_day)] = {"wake": [kc(st), rr(st)], "wake_min": wake_min}
	st.flags["day_meters"] = dm
	var tl: Dictionary = st.flags.get("time_log", {})
	tl[str(story_day)] = {"Class": 0.0, "Town": 0.0, "Dive": 0.0, "Travel": 0.0, "Open": 0.0}
	st.flags["time_log"] = tl
	st.flags["money_start_%d" % story_day] = st.money

static func close_day(st: GameState, turn_min: float) -> void:
	var dm: Dictionary = st.flags.get("day_meters", {})
	var k := day_key(st)
	var e: Dictionary = dm.get(k, {"wake": [kc(st), rr(st)], "wake_min": 420.0})
	e["turn_in"] = [kc(st), rr(st)]
	e["turn_min"] = turn_min
	dm[k] = e
	st.flags["day_meters"] = dm

static func saw(st: GameState, who: String, line: String, meet := true) -> void:
	if meet:     # Phase 1: every meeting is remembered (npc_memory.gd) and feeds Social (needs.gd)
		Needs.social_from_talk(st, NpcMemory.met(st, who))
	if not st.flags.has("people_log") or typeof(st.flags["people_log"]) != TYPE_ARRAY:
		st.flags["people_log"] = []
	var d := day(st)
	for e in st.flags["people_log"]:
		if int(e["day"]) == d and str(e["name"]) == who:
			return     # first meeting of the day is the one the card remembers
	st.flags["people_log"].append({"day": d, "name": who, "line": line})

static func people_today(st: GameState) -> Array:
	var out: Array = []
	for e in st.flags.get("people_log", []):
		if int(e["day"]) == day(st):
			out.append(e)
	return out

static func money(st: GameState, label: String, amount: int) -> void:
	if not st.flags.has("money_log") or typeof(st.flags["money_log"]) != TYPE_ARRAY:
		st.flags["money_log"] = []
	st.money = maxi(0, st.money + amount)
	st.flags["money_log"].append({"day": day(st), "label": label, "amount": amount})

static func money_today(st: GameState) -> Array:
	var out: Array = []
	for e in st.flags.get("money_log", []):
		if int(e["day"]) == day(st):
			out.append(e)
	return out

static func add_time(st: GameState, kind: String, minutes: float) -> void:
	if minutes <= 0.0 or not kind in TIME_KINDS:
		return
	var tl: Dictionary = st.flags.get("time_log", {})
	var k := day_key(st)
	if not tl.has(k):
		tl[k] = {"Class": 0.0, "Town": 0.0, "Dive": 0.0, "Travel": 0.0, "Open": 0.0}
	tl[k][kind] = float(tl[k].get(kind, 0.0)) + minutes
	st.flags["time_log"] = tl

static func time_today(st: GameState) -> Dictionary:
	return st.flags.get("time_log", {}).get(day_key(st), {})

## "PROF. ADA*" -> "Prof. Ada*"
static func nice_name(s: String) -> String:
	var out: Array = []
	for w in s.split(" ", false):
		out.append(w.substr(0, 1).to_upper() + w.substr(1).to_lower())
	return " ".join(out)
