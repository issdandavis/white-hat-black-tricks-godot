class_name Needs
extends RefCounted
## Phase 1 (docs/design/core_loop.md, "How needs and energy connect to the Dive"): the four needs,
## 0-100 each: Energy, Hunger, Social, Fun. Higher = better (Hunger 100 = full).
##
## Storage (save v4, all inside GameState.flags so old saves load with defaults):
##   flags.energy             float  (kept where the Day 2 slice put it; Dive code reads it)
##   flags.needs              {hunger, social, fun: float, at: abs sim minute of the last decay,
##                             low_seen: {"<need>": story_day}, uses: {"<kind>": abs minute}}
## Decay runs on the game clock only (clock.day * 1440 + clock.minute), never wall time, so the
## same seed + actions replay identically. A paused clock (FIRST DAY morning, Lampwell) decays
## nothing; a jump over 180 game minutes (sleep, load, a scripted day start) re-syncs without decay.
## Effects: Energy < 20 = heavy legs (sprint x0.85) and Bram's rig says no; Hunger < 25 = Energy
## drains 1.5x; Dive Focus (average at log-in) nudges the Lampwell parry window / dodge cooldown.
## Nothing here moves an NPC or creates a "seek Jules" goal (standing rule).

const KEYS := ["energy", "hunger", "social", "fun"]
const LABEL := {"energy": "Energy", "hunger": "Hunger", "social": "Social", "fun": "Fun"}
const DEFAULTS := {"energy": 100.0, "hunger": 80.0, "social": 65.0, "fun": 65.0}
const DECAY_PER_HOUR := {"energy": 4.0, "hunger": 7.0, "social": 3.0, "fun": 4.0}
const LOW := {"energy": 20.0, "hunger": 25.0, "social": 25.0, "fun": 25.0}
const HIGH := 70.0
const JUMP_MAX := 180.0          # bigger clock jumps re-sync instead of decaying
const COOLDOWN_MIN := 30.0       # a free object (couch, PC) refills once per 30 game minutes
const LOW_WORD := {"energy": "Tired", "hunger": "Hungry", "social": "Lonely", "fun": "Bored"}
const LOW_TIP := {
	"energy": "(Legs feel like wet sand. Bed, or a latte at Mara's.)",
	"hunger": "(Stomach's growling. Noodles on Cafe Row, the bakery, or the Commons snack machine.)",
	"social": "(Haven't really talked to anyone in a while. Somebody on the block, maybe.)",
	"fun": "(Restless. The Cafe Row arcade, the Dive Lab, or lunch with Mara.)",
}

## Player-usable food / fun stations (Cafe Row, Mill St, the Hill, the waterfront). key -> data.
## pos is where Jules stands; reach is tight so these never steal a nearby person's talk prompt.
const STATIONS := {
	"noodles": {"name": "Cafe Row noodle bar", "pos": [-6.0, 11.6], "cost": 5, "minutes": 20, "needs": {"hunger": 40.0, "social": 3.0},
		"hint": "[E] slurp a bowl of noodles ($5, 20 min)", "line": "Hot broth, too many noodles. Exactly enough noodles."},
	"arcade": {"name": "Cafe Row arcade cabinet", "pos": [-16.0, 11.6], "cost": 1, "minutes": 15, "needs": {"fun": 20.0, "energy": -2.0},
		"hint": "[E] play a round at the arcade ($1, 15 min)", "line": "Three letters if I make the board. J, U, L."},
	"bakery": {"name": "Harbor Bakery counter", "pos": [63.5, 11.0], "cost": 3, "minutes": 5, "needs": {"hunger": 25.0, "fun": 3.0},
		"hint": "[E] buy a warm roll at Harbor Bakery ($3)", "line": "Still warm. Butter's doing heroic work."},
	"vending": {"name": "Commons snack machine", "pos": [52.0, -186.5], "cost": 2, "minutes": 2, "needs": {"hunger": 12.0},
		"hint": "[E] buy a snack from the machine ($2)", "line": "The machine thinks about it. Then, a granola bar. A small victory."},
	"ice_cream": {"name": "Harbor Ice Cream window", "pos": [20.0, 65.5], "cost": 3, "minutes": 10, "needs": {"fun": 8.0, "hunger": 8.0},
		"hint": "[E] get a cone at Harbor Ice Cream ($3)", "line": "Salted caramel. The gulls are watching. The gulls are always watching."},
}
const STATION_REACH := 1.1

# ------------------------------------------------------------------ values
static func _nd(st: GameState) -> Dictionary:
	var n = st.flags.get("needs", null)
	if typeof(n) != TYPE_DICTIONARY:
		n = {}
		st.flags["needs"] = n
	return n

static func get_need(st: GameState, k: String) -> float:
	if k == "energy":
		return float(st.flags.get("energy", DEFAULTS["energy"]))
	return float(_nd(st).get(k, DEFAULTS[k]))

static func set_need(st: GameState, k: String, v: float) -> void:
	v = clampf(v, 0.0, 100.0)
	if k == "energy":
		st.flags["energy"] = v
	else:
		_nd(st)[k] = v

## Add (or spend, with a negative amount) a need. Returns the amount actually applied.
static func add(st: GameState, k: String, amount: float) -> float:
	if not k in KEYS:
		return 0.0
	var v0 := get_need(st, k)
	set_need(st, k, v0 + amount)
	return get_need(st, k) - v0

static func apply(st: GameState, deltas: Dictionary) -> Dictionary:
	var out := {}
	for k in deltas:
		out[k] = snappedf(add(st, str(k), float(deltas[k])), 0.01)
	return out

static func values(st: GameState) -> Dictionary:
	var out := {}
	for k in KEYS:
		out[k] = get_need(st, k)
	return out

static func low(st: GameState) -> Array:
	var out: Array = []
	for k in KEYS:
		if get_need(st, k) < float(LOW[k]):
			out.append(k)
	return out

## Dive Focus: average of the four needs (core_loop.md).
static func focus(st: GameState) -> float:
	var s := 0.0
	for k in KEYS:
		s += get_need(st, k)
	return s / 4.0

## Lampwell timings from Dive Focus: [parry window s, extra dodge cooldown s].
## Values come from TuningDB (data/tuning/dive_melee.json); no file = these defaults, exactly as before.
static func dive_timings(f: float) -> Array:
	if f < 40.0:
		return [TuningDB.get_val("dive_melee.parry_window_low", 0.18), TuningDB.get_val("dive_melee.dodge_cooldown_low", 0.10)]
	if f >= 80.0:
		return [TuningDB.get_val("dive_melee.parry_window_high", 0.25), 0.0]
	return [TuningDB.get_val("dive_melee.parry_window_mid", 0.22), 0.0]

static func mood(st: GameState) -> String:
	var lw := low(st)
	if lw.size() >= 2:
		return "rough"
	if lw.size() == 1:
		return "low"
	for k in KEYS:
		if get_need(st, k) < HIGH:
			return "okay"
	return "good"

## Sprint multiplier for the player (heavy legs when Energy < 20).
static func sprint_mul(st: GameState) -> float:
	return 0.85 if get_need(st, "energy") < float(LOW["energy"]) or fatigued(st) else 1.0

## Dec 12: the fatigue debuff (a bad night; roadmap 3.4 late nights reuse it). Coffee (FreeLoop.drink) or sleep clears it.
static func fatigued(st: GameState) -> bool:
	return bool(st.flags.get("fatigue", false))

# ------------------------------------------------------------------ the clock
static func abs_min(clock: DayNight) -> float:
	return clock.day * 1440.0 + clock.minute

static func sync(st: GameState, clock: DayNight) -> void:
	_nd(st)["at"] = abs_min(clock)

## Decay by game minutes. Pure function of (state, minutes): the check script calls it directly too.
static func decay(st: GameState, minutes: float) -> void:
	if minutes <= 0.0:
		return
	var h := minutes / 60.0
	var e_mul := 1.5 if get_need(st, "hunger") < float(LOW["hunger"]) else 1.0
	for k in KEYS:
		var rate: float = DECAY_PER_HOUR[k] * (e_mul if k == "energy" else 1.0)
		set_need(st, k, get_need(st, k) - rate * h)

## Every frame from main._process. Returns the needs that just went low (for a one-time nudge).
static func tick(st: GameState, clock: DayNight) -> Array:
	var nd := _nd(st)
	var now := abs_min(clock)
	if not nd.has("at"):
		nd["at"] = now
		return []
	var d := now - float(nd["at"])
	nd["at"] = now
	if d <= 0.0 or d > JUMP_MAX:
		return []
	var before := low(st)
	decay(st, d)
	var fresh: Array = []
	var seen: Dictionary = nd.get("low_seen", {})
	var sd := int(st.flags.get("story_day", 0))
	for k in low(st):
		if not k in before and int(seen.get(k, -99)) != sd:
			seen[k] = sd
			fresh.append(k)
	nd["low_seen"] = seen
	return fresh

## Sleep: Energy back to 100, and you wake up a little hungry. Call after the clock jump.
static func slept(st: GameState, clock: DayNight) -> void:
	set_need(st, "energy", 100.0)
	st.flags["fatigue"] = false
	add(st, "hunger", -10.0)
	sync(st, clock)

# ------------------------------------------------------------------ objects and places
## A free smart object (smart_objects.gd OFFERS): refills once per COOLDOWN_MIN game minutes.
## Returns the applied deltas ({} when on cooldown or the object offers nothing).
static func use_object(st: GameState, kind: String, now_abs: float) -> Dictionary:
	var offers: Array = SmartObjects.OFFERS.get(kind, [])
	if offers.is_empty() or (offers[0]["needs"] as Dictionary).is_empty():
		return {}
	var nd := _nd(st)
	var uses: Dictionary = nd.get("uses", {})
	if uses.has(kind) and now_abs - float(uses[kind]) < COOLDOWN_MIN:
		return {}
	uses[kind] = now_abs
	nd["uses"] = uses
	return apply(st, offers[0]["needs"])

## Talking to someone: +6 Social the first time today with that person, +2 the second, then 0.
## Lonely (Social < 25) Jules gets 1.5x. talks_today comes from NpcMemory.
static func social_from_talk(st: GameState, talks_today: int) -> float:
	var g := 6.0 if talks_today <= 1 else (2.0 if talks_today == 2 else 0.0)
	if get_need(st, "social") < float(LOW["social"]):
		g *= 1.5
	return add(st, "social", g)

static func station_pos(key: String) -> Vector3:
	var p: Array = STATIONS[key]["pos"]
	var y := 0.0
	if absf(float(p[0])) > 40.0 or absf(float(p[1])) > 26.0:
		y = TownData.ground_y(float(p[0]), float(p[1]))
	return Vector3(float(p[0]), y, float(p[1]))

## [focus key, hint] for the station Jules stands at, or [].
static func focus_at(p: Vector3) -> Array:
	for k in STATIONS:
		var sp := station_pos(k)
		if Vector2(p.x - sp.x, p.z - sp.z).length() < STATION_REACH and absf(p.y - sp.y) < 2.0:
			return ["need:" + k, str(STATIONS[k]["hint"])]
	return []

## Use a station (from main._interact). Spends money and game time (when the clock runs).
static func use_station(main: Node, key: String) -> Dictionary:
	if not STATIONS.has(key):
		return {}
	var s: Dictionary = STATIONS[key]
	var st: GameState = main.state
	var cost := int(s["cost"])
	if st.money < cost:
		main.say("JULES", "($%d short. The %s does not do tabs.)" % [cost - st.money, str(s["name"])])
		return {"ok": false, "reason": "money"}
	Meters.money(st, str(s["name"]), -cost)
	var got := apply(st, s["needs"])
	var mins := float(s["minutes"])
	if mins > 0.0 and not main.clock.paused:
		main.clock.advance(mins)
		main.place_npcs()
		Meters.add_time(st, "Open", mins)
	sync(st, main.clock)      # the station's own minutes are covered by its refill, not decayed
	main.say("JULES", str(s["line"]))
	main.amb.play("res://audio/ui_blip.wav")
	toast_delta(main, got)
	return {"ok": true, "needs": got, "minutes": mins}

const RECOVERED := {
	"energy": "Back on your feet.", "hunger": "That hit the spot.",
	"social": "Good to have company.", "fun": "Just the break you needed.",
}

## A low need recovering merits one cue. Routine refills stay in the pause menu.
static func toast_delta(main: Node, got: Dictionary, prefix := "") -> void:
	for k in KEYS:
		var gain := float(got.get(k, 0.0))
		if gain <= 0.0:
			continue
		var current := get_need(main.state, k)
		if current >= float(LOW[k]) and current - gain < float(LOW[k]):
			main.toast(prefix + RECOVERED[k])
			return

# ------------------------------------------------------------------ agent bridge
static func obs(st: GameState) -> Dictionary:
	var o := {}
	for k in KEYS:
		o[k] = int(round(get_need(st, k)))
	var lw := low(st)
	o["low"] = lw
	o["mood"] = mood(st)
	var f := focus(st)
	o["dive_focus"] = int(round(f))
	var tm := dive_timings(f)
	o["dive_parry_window"] = tm[0]
	o["heavy_legs"] = sprint_mul(st) < 1.0
	o["fatigued"] = fatigued(st)
	return o
