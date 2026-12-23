extends RefCounted
## Agentic NPC brain, "core" mode: needs + schedule -> utility scores (+ seeded jitter)
## -> tiny GOAP plan -> action, one game tick at a time (default tick = 10 game minutes).
##
## This is a line-by-line port of agentic_npc/brain.py + planner.py (mode="core").
## tests/parity_test.gd checks it makes the same decisions as Python for the same
## definitions, world and seed. If you change the math here, change it there too.
##
## HARD RULE: NPCs never follow Jules (the player). Targets only come from the NPC's own data
## (schedule, home, world places). Nothing here reads the player's position, and every intent is
## checked by check_intent() before it leaves the brain: anything aimed at the player becomes idle.
##
## Game API (one call per frame or slower):
##   var intent := brain.tick(delta, world_ctx)
##   world_ctx = {"clock": <DayNight node, or any object/dict with day + minute>,
##                "on_screen": bool (default true), "nearby": [npc ids at the same marker] (optional)}
##   intent = {"type": "go_to",   "marker": "cafe_counter", ...}
##          | {"type": "talk_to", "id": "theo", "marker": ...}
##          | {"type": "play",    "gesture": "sit", "marker": ...}
##          | {"type": "idle",    "marker": ...}
## Off-screen NPCs only think every `offscreen_interval` real seconds (they catch up the missed
## game ticks in one go, so the result is the same, just cheaper per frame).

const Rng := preload("npc_rng.gd")
const Data := preload("npc_data.gd")
const WEEKDAYS := ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
const ACTION_DEFAULTS := {"label": "", "affordance": null, "at_home": false, "pre": [], "post": [], "del": [],
	"needs": {}, "min_ticks": 1, "max_ticks": 1, "line_pool": null, "tags": [], "commit": false,
	"decay_mult": {}, "schedule_only": false, "gesture": "gesture"}
const FORBIDDEN_TARGETS := ["player", "jules", "the_player", "player_pos", "player_position"]
const MAX_CATCH_UP := 288    # game ticks replayed at most per tick() (time skips / loading a save)

var d: Dictionary
var id := ""
var world          # npc_world.gd instance
var core: Dictionary
var trait_needs: Dictionary
var tick_minutes := 10
var dt_h := 10.0 / 60.0
var actions := {}           # id -> normalized action
var action_ids: Array = []  # sorted
var need_order: Array = []
var needs := {}
var traits: Dictionary
var tuning: Dictionary
var rng := Rng.new()
var say_rng := Rng.new()
var facts: Array = []       # sorted strings
var location := ""
var plan = null             # Array of {"action","place"} or null
var step_idx := 0
var step_ticks := 0
var travel_left := 0
var goal := ""
var goal_entry = null
var since_eval := 0
var sched_key := "\u0000unset"
var critical_handled := {}
var doing := ""
var obj = null                  # smart object claimed for the current action (world.claim) or null
var obj_adv := {}               # that object's advertisement for the action's affordance
var started := false
var said_entries := {}
var last_line := ""
var moved := false              # a move started this step (the game body is still walking there)
# tick(delta, world_ctx) state
var offscreen_interval := 2.0   # real seconds between thinks while off-screen (configurable)
var _offscreen_accum := 0.0
var _last_abs_tick := -1
var last_intent: Dictionary = {"type": "idle", "marker": ""}
var pending_events: Array = []  # events from the last tick() call (decide/act/say...) for signals/debug
var think_calls := 0           # tick() calls that actually ran the brain (perf / tests)
var guardrail_trips := 0        # how many intents check_intent() had to replace with idle

## catalog: parsed catalog.json; defn: exported definition; w: npc_world.gd instance.
func setup(catalog: Dictionary, defn: Dictionary, w, seed: int, start_day := 1, start_minute := 360, tick_min := 0) -> RefCounted:
	d = defn
	id = str(defn["id"])
	world = w
	core = catalog["core"]
	trait_needs = catalog.get("trait_needs", {})
	tick_minutes = tick_min if tick_min > 0 else int(core["tick_minutes"])
	dt_h = tick_minutes / 60.0
	var all := {}
	for a in catalog["actions"]:
		all[str(a["id"])] = _norm_action(a)
	for a in defn["actions"].get("custom", []):
		all[str(a["id"])] = _norm_action(a)
	for aid in defn["actions"]["allowed"]:
		if all.has(aid):
			actions[aid] = all[aid]
	action_ids = actions.keys()
	action_ids.sort()
	for n in catalog["needs"]:
		if defn["needs"].has(n):
			need_order.append(n)
			needs[n] = float(defn["needs"][n]["start"])
	traits = defn["personality"]["traits"]
	tuning = defn.get("tuning", {})
	rng.seed_stream(seed, [id])
	say_rng.seed_stream(seed, [id, "dialogue"])
	location = _initial_place(start_day, start_minute)
	return self

static func _norm_action(a: Dictionary) -> Dictionary:
	var out := ACTION_DEFAULTS.duplicate(true)
	for k in a:
		out[k] = a[k]
	if out["line_pool"] == null:
		out["line_pool"] = out["id"]
	return out

func _tun(key: String, dflt) -> Variant:
	return tuning.get(key, dflt)

func _initial_place(day: int, minute: int) -> String:
	var ident: Dictionary = d["identity"]
	var e = schedule_entry(day, minute)
	for cand in [ident.get("start_place"), e["place"] if e != null else null, ident.get("home")]:
		if cand != null and world.has(str(cand)):
			return str(cand)
	return world.place_ids[0]

func schedule_entry(day: int, minute: int) -> Variant:
	var wi: int = (WEEKDAYS.find(world.start_weekday) + day - 1) % 7
	var wd_today: String = WEEKDAYS[wi]
	var wd_prev: String = WEEKDAYS[(wi + 6) % 7]
	for s in d["schedule"]:
		var a: int = world.hhmm(s["from"])
		var b: int = world.hhmm(s["to"])
		if not world.in_window(minute, a, b):
			continue
		var wd := wd_prev if (a > b and minute < b) else wd_today
		if wd in s.get("days", WEEKDAYS):
			return s
	return null

# ------------------------------------------------------------------ utility
func trait_mod(need: String) -> float:
	if not trait_needs.has(need):
		return 1.0
	var tn: Dictionary = trait_needs[need]
	var keys := tn.keys()
	keys.sort()
	var m := 0.5
	for t in keys:
		m += float(tn[t]) * float(traits[t])
	return m

func drive_mult(need: String) -> float:
	var m := 1.0
	for dr in d.get("drives", []):
		if dr["need"] == need:
			m *= float(dr["multiplier"])
	return m

func evaluate(day: int, minute: int) -> Array:
	var cands: Array = []
	var rnd := float(_tun("randomness", 0.05))
	for n in need_order:
		var spec: Dictionary = d["needs"][n]
		var u: float = 1.0 - float(needs[n])
		if u < 0.0:
			u = 0.0
		var urgency := pow(u, float(core["urgency_exponent"]))
		var tm := trait_mod(n)
		var dm := drive_mult(n)
		var base: float = float(spec["weight"]) * urgency * tm * dm
		cands.append({"goal": n, "kind": "need", "base": base})
	var entry = schedule_entry(day, minute)
	if entry != null:
		var consc := float(traits["conscientiousness"])
		var base: float = float(_tun("schedule_adherence", 0.8)) * (float(core["schedule_base"]) + float(core["schedule_conscientiousness"]) * consc)
		var dm := drive_mult("schedule")
		var pr := float(entry.get("priority", 1.0))
		base = base * dm * pr
		cands.append({"goal": "schedule", "kind": "schedule", "entry": entry["id"], "base": base})
	cands.append({"goal": "idle", "kind": "idle", "base": float(core["idle_base"])})
	for cd in cands:
		var jitter: float = (rng.next_float() - 0.5) * 2.0 * rnd
		var inertia: float = float(core["inertia"]) if (plan != null and goal == cd["goal"]) else 0.0
		var mem := 0.0
		cd["jitter"] = jitter
		cd["total"] = float(cd["base"]) + inertia + mem + jitter
		cd["entry_ref"] = entry
	# Lazy planning (perf): plan candidates best-first until one is feasible. Same winner as
	# planning everything (ties keep canonical order), far fewer GOAP searches per decision.
	var order: Array = range(cands.size())
	order.sort_custom(func(i, j): return float(cands[i]["total"]) > float(cands[j]["total"]) or (float(cands[i]["total"]) == float(cands[j]["total"]) and i < j))
	for i in order:
		_ensure_plan(cands[i], minute)
		if cands[i]["feasible"]:
			break
	return cands

func _ensure_plan(cd: Dictionary, minute: int) -> void:
	if cd.has("feasible"):
		return
	var p = _plan_for(cd, cd["entry_ref"], minute)
	cd["feasible"] = p != null
	cd["plan"] = p["steps"] if p != null else null

func _plan_for(cd: Dictionary, entry, minute: int) -> Variant:
	if cd["kind"] == "need":
		return plan_need(cd["goal"], minute)
	if cd["kind"] == "schedule":
		if not world.has(entry["place"]) or not actions.has(entry["action"]):
			return null
		var sa: Dictionary = actions[entry["action"]]
		if sa["affordance"] != null:
			var saff := format_affordance(sa["affordance"])
			if world.object_only(entry["place"], saff) and world.objects_offering(entry["place"], saff, minute, id).is_empty():
				return null      # only smart objects offer it here and none is free/open right now
		var dist: float = world.distance(location, entry["place"])
		var cost: float = float(actions[entry["action"]]["cost"]) + (dist / float(d["identity"]["speed"]) / 60.0) * float(core["travel_cost_per_minute"])
		return {"steps": [{"action": entry["action"], "place": entry["place"]}], "cost": cost}
	return {"steps": [{"action": "idle", "place": location}], "cost": float(actions["idle"]["cost"])}

static func pick(cands: Array) -> Variant:
	var best = null
	for cd in cands:
		if cd.get("feasible", false) and (best == null or float(cd["total"]) > float(best["total"])):
			best = cd
	return best

# ------------------------------------------------------------------ planner (GOAP-lite)
func format_affordance(aff: String) -> String:
	return aff.replace("{job}", str(d["identity"].get("job", "_none_")))

func candidate_places(a: Dictionary, here: String, minute: int) -> Array:
	if a["affordance"] == null and not a["at_home"]:
		return [here]
	var home = d["identity"].get("home")
	if a["at_home"]:
		if home == null or not world.has(str(home)):
			return []
		if a["affordance"] != null and not world.can_use(str(home), format_affordance(a["affordance"]), minute, id):
			return []
		return [str(home)]
	var aff := format_affordance(a["affordance"])
	var out: Array = []
	for p in world.place_ids:
		if world.can_use(p, aff, minute, id) and world.is_open(p, minute) and (not world.is_private(p) or p == home):
			out.append(p)
	return out

func _relevant(need: String) -> Array:
	var sat: Array = []
	var usable: Array = []
	for aid in action_ids:
		if actions[aid]["schedule_only"]:
			continue
		usable.append(aid)
		if float(actions[aid]["needs"].get(need, 0.0)) > 0.0:
			sat.append(aid)
	var wanted := {}
	for aid in sat:
		for f in actions[aid]["pre"]:
			wanted[f] = true
	var enablers: Array = []
	for _i in range(int(core["max_plan_depth"])):
		var grew := false
		for aid in usable:
			var a: Dictionary = actions[aid]
			if aid in enablers:
				continue
			var hit := false
			for f in a["post"]:
				if wanted.has(f):
					hit = true
			if not hit:
				continue
			enablers.append(aid)
			for f in a["pre"]:
				wanted[f] = true
			grew = true
		if not grew:
			break
	enablers.sort()
	return [sat, enablers]

static func _less(x: Array, y: Array) -> bool:
	if x[0] != y[0]:
		return x[0] < y[0]
	if x[1] != y[1]:
		return x[1] < y[1]
	return x[2] < y[2]

static func _apply_facts(fs: Array, dels: Array, posts: Array) -> Array:
	var out: Array = []
	for f in fs:
		if not (f in dels):
			out.append(f)
	for f in posts:
		if not (f in out):
			out.append(f)
	out.sort()
	return out

func plan_need(need: String, minute: int) -> Variant:
	var max_depth := int(core["max_plan_depth"])
	var rel := _relevant(need)
	var sat: Array = rel[0]
	if sat.is_empty():
		return null
	var expand: Array = sat.duplicate()
	for e in rel[1]:
		if not (e in expand):
			expand.append(e)
	expand.sort()
	var speed := float(d["identity"]["speed"])
	var tcpm := float(core["travel_cost_per_minute"])
	var eff := float(core["effectiveness_cost"])
	# [cost, depth, signature, terminal, place, facts, steps]
	var frontier: Array = [[0.0, 0, "", false, location, facts.duplicate(), []]]
	var closed := {}
	while not frontier.is_empty():
		var bi := 0
		for i in range(1, frontier.size()):
			if _less(frontier[i], frontier[bi]):
				bi = i
		var node: Array = frontier.pop_at(bi)
		var cost: float = node[0]
		var depth: int = node[1]
		var sig: String = node[2]
		var place: String = node[4]
		var fs: Array = node[5]
		var steps: Array = node[6]
		if node[3]:
			return {"steps": steps, "cost": cost}
		var key := place + "|" + ",".join(PackedStringArray(fs))
		if closed.has(key):
			continue
		closed[key] = true
		if depth >= max_depth:
			continue
		for aid in expand:
			var a: Dictionary = actions[aid]
			var ok := true
			for f in a["pre"]:
				if not (f in fs):
					ok = false
			if not ok:
				continue
			var is_sat: bool = aid in sat
			var new_fs := _apply_facts(fs, a["del"], a["post"])
			if not is_sat and new_fs == fs:
				continue
			for p in candidate_places(a, place, minute):
				var dx: float = world.distance(place, p)
				var c: float = cost + float(a["cost"]) + (dx / speed / 60.0) * tcpm
				if is_sat:
					c += eff / float(a["needs"][need])
				var st: Array = steps.duplicate()
				st.append({"action": aid, "place": p})
				var s2: String = sig + ("|" if sig != "" else "") + aid + "@" + p
				frontier.append([c, depth + 1, s2, is_sat, p, new_fs, st])
	return null

# ------------------------------------------------------------------ game API
static func _clock_read(world_ctx: Dictionary) -> Array:
	var c = world_ctx.get("clock", world_ctx)
	if typeof(c) == TYPE_OBJECT:
		return [int(c.get("day")), float(c.get("minute"))]
	return [int(c.get("day", 1)), float(c.get("minute", 0.0))]

## Called by the game. delta = real seconds since the last call. Returns an intent (see top of file).
func tick(delta: float, world_ctx: Dictionary) -> Dictionary:
	pending_events = []
	var on_screen := bool(world_ctx.get("on_screen", true))
	if not on_screen:
		_offscreen_accum += delta
		if _offscreen_accum < offscreen_interval and _last_abs_tick >= 0:
			return last_intent
	_offscreen_accum = 0.0
	think_calls += 1
	var dm: Array = _clock_read(world_ctx)
	var now: int = ((int(dm[0]) - 1) * 1440 + int(dm[1])) / tick_minutes
	if _last_abs_tick < 0 or now < _last_abs_tick or now - _last_abs_tick > MAX_CATCH_UP:
		_last_abs_tick = now - 1    # first call, loaded save or big skip: don't replay history
	while _last_abs_tick < now:
		_last_abs_tick += 1
		var dd: int = _last_abs_tick * tick_minutes / 1440 + 1
		var mm: int = (_last_abs_tick * tick_minutes) % 1440
		pending_events.append_array(step(_last_abs_tick, dd, mm))
	last_intent = check_intent(make_intent(world_ctx.get("nearby", [])))
	return last_intent

## The brain's current state as one intent. nearby = NPC ids standing at the same marker.
func make_intent(nearby: Array = []) -> Dictionary:
	var marker: String = world.engine_spot(current_place())
	if moved or (plan != null and step_idx < plan.size() and (travel_left > 0 or location != str(plan[step_idx]["place"]))):
		return {"type": "go_to", "marker": marker, "place": location if moved and travel_left == 0 else current_place()}
	if doing == "":
		return {"type": "idle", "marker": marker}
	if doing == "chat":
		var who := _pick_partner(nearby)
		if who != "":
			return _with_obj({"type": "talk_to", "id": who, "marker": marker, "action": doing})
	var g = actions[doing].get("gesture", "gesture")
	if g == null or str(g) == "":
		return _with_obj({"type": "idle", "marker": marker, "action": doing})
	return _with_obj({"type": "play", "gesture": str(g), "marker": marker, "action": doing})

func _pick_partner(nearby: Array) -> String:
	var best := ""
	var best_aff := -INF
	var rel: Dictionary = {}
	for r in d.get("relationships", []):
		rel[str(r.get("target", ""))] = float(r.get("affinity", 0.0))
	var ids: Array = []
	for x in nearby:
		ids.append(str(x))
	ids.sort()
	for other in ids:
		if other == id or is_forbidden_target(other):
			continue   # never the player
		var aff: float = rel.get(other, 0.0)
		if aff > best_aff:
			best_aff = aff
			best = other
	return best

static func is_forbidden_target(s: String) -> bool:
	return Data._is_player(s) or Data._is_follow(s)

## HARD RULE gate: an intent aimed at the player (or at a marker that isn't a world place) becomes idle.
func check_intent(intent: Dictionary) -> Dictionary:
	var why := ""
	var typ := str(intent.get("type", ""))
	if not (typ in ["go_to", "talk_to", "play", "idle"]):
		why = "unknown intent type '%s'" % typ
	elif is_forbidden_target(str(intent.get("marker", ""))) or is_forbidden_target(str(intent.get("place", ""))):
		why = "intent targets the player"
	elif typ == "talk_to" and is_forbidden_target(str(intent.get("id", ""))):
		why = "talk_to targets the player"
	elif typ == "go_to" and not world.has(str(intent.get("place", ""))):
		why = "go_to '%s' is not a world place" % intent.get("place", "")
	if why == "":
		return intent
	guardrail_trips += 1
	push_error("agentic_npc: %s: %s; HARD RULE: NPCs never follow Jules. Using idle." % [id, why])
	return {"type": "idle", "marker": world.engine_spot(location) if world.has(location) else ""}

## HARD RULE gate for planner output: returns "" or the problem. _decide() refuses bad plans.
func validate_plan(steps) -> String:
	if steps == null:
		return ""
	for i in steps.size():
		var p := str(steps[i].get("place", ""))
		if is_forbidden_target(p) or steps[i].has("target") or Data._is_follow(str(steps[i].get("action", ""))):
			return "step %d targets the player" % i
		if not world.has(p):
			return "step %d targets unknown place '%s'" % [i, p]
	return ""

# ------------------------------------------------------------------ step
## Advance one game tick. Returns events: [{type: decide|move|arrive|act|act_end|say, ...}].
func step(t: int, day: int, minute: int) -> Array:
	var ev: Array = []
	moved = false
	world.set_time(day)
	var amult: Dictionary = actions[doing]["decay_mult"] if doing != "" else {}
	for n in need_order:
		var v: float = float(needs[n]) - float(d["needs"][n]["decay_per_hour"]) * dt_h * 1.0 * float(amult.get(n, 1.0))
		needs[n] = 0.0 if v < 0.0 else v
	var reason := _decision_reason(day, minute)
	if reason != "":
		_decide(t, day, minute, reason, ev)
	_execute(t, day, minute, ev)
	return ev

func _decision_reason(day: int, minute: int) -> String:
	if travel_left > 0:
		return ""
	var e = schedule_entry(day, minute)
	var key: String = str(e["id"]) if e != null else ""
	for n in need_order:
		if float(needs[n]) >= float(core["critical_threshold"]):
			critical_handled.erase(n)
	if plan == null:
		sched_key = key
		return "plan_done" if started else "start"
	var committed: bool = doing != "" and bool(actions[doing]["commit"])
	var crit := float(core["commit_critical_threshold"] if committed else core["critical_threshold"])
	for n in need_order:
		if float(needs[n]) < crit and goal != n and not critical_handled.has(n):
			critical_handled[n] = true
			sched_key = key
			return "critical:" + n
	if key != sched_key:
		sched_key = key
		if not committed:
			return "schedule_change"
	if (not committed and step_idx == plan.size() - 1
			and step_ticks >= int(actions[plan[step_idx]["action"]]["min_ticks"])
			and since_eval >= int(core["reconsider_ticks"])):
		return "reconsider"
	return ""

static func _plan_sig(steps) -> String:
	if steps == null:
		return ""
	var parts: Array = []
	for s in steps:
		parts.append(str(s["action"]) + "@" + str(s["place"]))
	return "|".join(PackedStringArray(parts))

func _entry_by_id(eid) -> Variant:
	for s in d["schedule"]:
		if s["id"] == eid:
			return s
	return null

func _decide(t: int, day: int, minute: int, reason: String, ev: Array) -> void:
	started = true
	since_eval = 0
	var cands := evaluate(day, minute)
	var best = pick(cands)
	if best == null:
		return
	if reason == "reconsider":
		var cur = null
		for c in cands:
			if c["goal"] == goal:
				cur = c
				break
		if cur != null:
			_ensure_plan(cur, minute)
		if cur != null and cur["feasible"] and float(best["total"]) < float(cur["total"]) + float(core["hysteresis"]):
			return
		if best["goal"] == goal:
			return
	var bad := validate_plan(best["plan"])
	if bad != "":
		guardrail_trips += 1
		push_error("agentic_npc: %s: planner output rejected: %s; HARD RULE: NPCs never follow Jules" % [id, bad])
		return
	var same: bool = plan != null and best["goal"] == goal and _plan_sig(best["plan"]) == _plan_sig(plan.slice(step_idx))
	ev.append({"type": "decide", "tick": t, "npc": id, "reason": reason, "goal": best["goal"], "total": best["total"], "plan": best["plan"]})
	if same:
		plan = best["plan"]
		step_idx = 0
		if best["kind"] == "schedule":
			goal_entry = _entry_by_id(best["entry"])
		return
	if plan != null and step_ticks > 0:
		ev.append({"type": "act_end", "tick": t, "npc": id, "action": plan[step_idx]["action"], "interrupted": true})
		_release()
	goal = best["goal"]
	goal_entry = _entry_by_id(best["entry"]) if best["kind"] == "schedule" else null
	plan = best["plan"]
	step_idx = 0
	step_ticks = 0
	doing = ""

func _execute(t: int, day: int, minute: int, ev: Array) -> void:
	if plan == null:
		return
	var st: Dictionary = plan[step_idx]
	if travel_left > 0:
		travel_left -= 1
		if travel_left == 0:
			location = st["place"]
			ev.append({"type": "arrive", "tick": t, "npc": id, "place": location})
		return
	if location != st["place"]:
		var tm: float = world.distance(location, st["place"]) / float(d["identity"]["speed"]) / 60.0
		var ticks: int = max(1, int(ceil(tm / tick_minutes - 1e-9)))
		ev.append({"type": "move", "tick": t, "npc": id, "from": location, "to": st["place"], "minutes": tm})
		moved = true
		travel_left = ticks - 1
		if travel_left == 0:
			location = st["place"]
			ev.append({"type": "arrive", "tick": t, "npc": id, "place": location})
		return
	var a: Dictionary = actions[st["action"]]
	var final: bool = step_idx == plan.size() - 1
	if step_ticks == 0:
		obj = null
		obj_adv = {}
		if a["affordance"] != null:
			var aff := format_affordance(a["affordance"])
			var o = world.claim(location, aff, minute, id)    # object-only: required; otherwise an optional bonus object
			if o == null and world.object_only(location, aff):
				ev.append({"type": "blocked", "tick": t, "npc": id, "action": a["id"], "place": location, "affordance": aff})
				plan = null
				goal = ""
				goal_entry = null
				step_idx = 0
				step_ticks = 0
				doing = ""
				return
			if o != null:
				obj = o
				obj_adv = world.advert(o, aff)
		facts = _apply_facts(facts, a["del"], a["post"])
		doing = a["id"]
		ev.append({"type": "act", "tick": t, "npc": id, "action": a["id"], "place": location, "goal": goal})
		if obj != null:
			ev.append({"type": "use_object", "tick": t, "npc": id, "object": str(obj["id"]), "action": a["id"], "place": location})
		_say(a, final, day, minute, ev, t)
	for n in need_order:
		var r := float(a["needs"].get(n, 0.0))
		if obj != null:
			if r > 0.0:
				r = r * float(obj_adv.get("mult", {}).get(n, 1.0))
			r = r + float(obj_adv.get("needs", {}).get(n, 0.0))
		if r != 0.0:
			var v: float = float(needs[n]) + r * dt_h * 1.0
			needs[n] = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)
	step_ticks += 1
	since_eval += 1
	var done := false
	if step_ticks >= int(a["max_ticks"]):
		done = true
	elif step_ticks >= int(a["min_ticks"]):
		if not final:
			done = true
		elif needs.has(goal):
			done = float(needs[goal]) >= float(core["satisfied_threshold"])
		elif goal == "idle":
			done = true
		elif goal == "schedule":
			var e = schedule_entry(day, minute)
			done = e == null or goal_entry == null or e["id"] != goal_entry["id"]
	if done:
		ev.append({"type": "act_end", "tick": t, "npc": id, "action": a["id"], "interrupted": false})
		_release()
		doing = ""
		step_idx += 1
		step_ticks = 0
		if step_idx >= plan.size():
			plan = null
			goal = ""
			goal_entry = null
			step_idx = 0

# ------------------------------------------------------------------ lines (separate RNG; never affects decisions)
func _say(a: Dictionary, final: bool, day: int, minute: int, ev: Array, t: int) -> void:
	var text := ""
	if goal == "schedule" and goal_entry != null and goal_entry.has("line") and final:
		var k := "%d:%s" % [day, goal_entry["id"]]
		if not said_entries.has(k):
			said_entries[k] = true
			text = str(goal_entry["line"])
	if text == "":
		if say_rng.next_float() >= float(_tun("chattiness", 0.5)):
			return
		var pool: Array = []
		for ln in d["dialogue"]["lines"].get(a["line_pool"], []):
			if not ("{partner}" in ln):
				pool.append(ln)
		if pool.is_empty():
			return
		text = str(pool[say_rng.choice_index(pool.size())])
	var place_label: String = str(world.places[location].get("label", location.replace("_", " ")))
	text = text.replace("{name}", str(d["identity"]["display_name"])).replace("{place}", place_label).replace("{time}", "%02d:%02d" % [minute / 60, minute % 60])
	last_line = text
	ev.append({"type": "say", "tick": t, "npc": id, "text": text})

func _release() -> void:
	if obj != null:
		world.release(str(obj["id"]), id)
	obj = null
	obj_adv = {}

func _with_obj(it: Dictionary) -> Dictionary:
	if obj != null:      # smart object in use (additive keys; absent when no object)
		it["object"] = str(obj["id"])
		if obj.has("engine_object") and str(obj["engine_object"]) != "":
			it["engine_object"] = str(obj["engine_object"])
	return it

func current_place() -> String:
	## Where they are, or where they are walking to (the step's place).
	if plan != null and step_idx < plan.size():
		return str(plan[step_idx]["place"])
	return location
