extends SceneTree
## brain.tick(delta, world_ctx) API + HARD RULE tests. Prints AGENTIC_NPC_API OK/FAIL.
##  - tick() driven by a DayNight-like clock ends in the same state as step() (parity fixture)
##  - off-screen NPCs think less often but catch up to the same state
##  - intents are only go_to / talk_to / play / idle, and never target the player
##  - definitions that could follow the player are rejected (npc_data.check_definition)
##  - planner output / intents aimed at the player are replaced by idle (+ guardrail_trips)

const Brain := preload("res://addons/agentic_npc/npc_brain.gd")
const World := preload("res://addons/agentic_npc/npc_world.gd")
const Data := preload("res://addons/agentic_npc/npc_data.gd")

class FakeClock extends Node:   # same public API as godot_slice DayNight: day + minute
	var minute := 360.0
	var day := 1

var bad := 0

func check(cond: bool, what: String) -> void:
	if not cond:
		bad += 1
		print("  FAIL: " + what)

func _init() -> void:
	var fx = Data.load_json("res://tests/parity_fixture.json")
	var cat = Data.load_json("res://data/npc_catalog.json")
	var world = World.new().setup(Data.load_json("res://data/npc_worlds/%s.json" % fx["world"]))
	var mara := Data.load_definition("res://data/npcs/mara.json")
	var ticks := int(fx["ticks"])
	var tm := int(fx["tick_minutes"])

	# 1) tick(delta, ctx) with a DayNight-like clock == step() loop (fixture final state)
	var clock := FakeClock.new()
	var b = Brain.new().setup(cat, mara, world, int(fx["seed"]), 1, 360, tm)
	var b_off = Brain.new().setup(cat, mara, world, int(fx["seed"]), 1, 360, tm)
	b_off.offscreen_interval = 30.0   # 30 real s = 60 game min at 2 game-min/s
	var types := {}
	var thinks_on := 0
	var thinks_off := 0
	clock.minute = 360.0
	for i in range(ticks * tm):            # one game minute per frame (delta 0.5 s at 2 game-min/s)
		var it: Dictionary = b.tick(0.5, {"clock": clock, "on_screen": true})
		types[it["type"]] = true
		b_off.tick(0.5, {"clock": clock, "on_screen": false})
		check(it["type"] in ["go_to", "talk_to", "play", "idle"], "intent type %s" % it["type"])
		check(not Brain.is_forbidden_target(str(it.get("marker", ""))), "intent marker is the player")
		clock.minute += 1.0
		if clock.minute >= 1440.0:
			clock.minute -= 1440.0
			clock.day += 1
	thinks_on = b.think_calls
	thinks_off = b_off.think_calls
	# catch the off-screen brain up with one final on-screen call (same clock as the last frame)
	clock.minute -= 1.0
	b_off.tick(0.0, {"clock": clock, "on_screen": true})
	var f: Dictionary = fx["final"]["mara"]
	check(b.location == f["location"], "tick() final location %s vs python %s" % [b.location, f["location"]])
	for n in f["needs"]:
		check(abs(float(f["needs"][n]) - float(b.needs[n])) < 0.001, "tick() need %s" % n)
	check(b_off.location == b.location and str(b_off.needs) == str(b.needs), "off-screen catch-up diverged")
	check(thinks_off * 20 < thinks_on, "off-screen should think less often (%d vs %d)" % [thinks_off, thinks_on])
	check(types.has("play") and types.has("idle"), "expected play + idle intents, got %s" % [types.keys()])

	# 2) talk_to picks a nearby NPC, never the player
	var b2 = Brain.new().setup(cat, mara, world, 1)
	b2.doing = "chat"
	b2.plan = null
	var it2: Dictionary = b2.check_intent(b2.make_intent(["player", "jules", "theo"]))
	check(it2["type"] == "talk_to" and it2["id"] == "theo", "talk_to theo, got %s" % [it2])
	var it3: Dictionary = b2.check_intent(b2.make_intent(["player", "Jules"]))
	check(it3["type"] != "talk_to", "talk_to the player must never happen: %s" % [it3])

	# 3) forged intents / plans aimed at the player become idle
	var before: int = b2.guardrail_trips
	var forged: Dictionary = b2.check_intent({"type": "go_to", "marker": "player", "place": "player"})
	check(forged["type"] == "idle", "forged go_to(player) -> idle")
	check(b2.check_intent({"type": "talk_to", "id": "jules", "marker": "bench"})["type"] == "idle", "forged talk_to(jules) -> idle")
	check(b2.check_intent({"type": "follow", "marker": "bench"})["type"] == "idle", "unknown intent type -> idle")
	check(b2.guardrail_trips == before + 3, "guardrail_trips counted")
	check(b2.validate_plan([{"action": "chat", "place": "player"}]) != "", "plan to player rejected")
	check(b2.validate_plan([{"action": "follow_player", "place": "bench"}]) != "", "follow action rejected")
	check(b2.validate_plan([{"action": "chat", "place": "bench", "target": "player"}]) != "", "plan with target rejected")
	check(b2.validate_plan([{"action": "eat", "place": "cafe_table"}]) == "", "normal plan accepted")

	# 4) definitions that could follow the player fail validation
	var cases := {
		"schedule place": func(d): d["schedule"][0]["place"] = "player",
		"schedule place jules": func(d): d["schedule"][0]["place"] = "jules",
		"home": func(d): d["identity"]["home"] = "player",
		"custom follow action": func(d): d["actions"]["custom"] = [{"id": "follow_jules", "label": "x", "cost": 1.0, "needs": {}}],
		"custom tag": func(d): d["actions"]["custom"] = [{"id": "hang", "label": "x", "cost": 1.0, "needs": {}, "tags": ["chase"]}],
		"affordance": func(d): d["actions"]["custom"] = [{"id": "hang", "label": "x", "cost": 1.0, "needs": {}, "affordance": "player"}],
		"drive": func(d): d["drives"] = [{"id": "follow_player", "need": "social", "weight": 1.0}],
		"guardrail off": func(d): d["guardrails"]["never_seek_player"] = false,
	}
	check(Data.check_definition(mara) == "", "mara.json passes: " + Data.check_definition(mara))
	for name in cases:
		var d: Dictionary = mara.duplicate(true)
		if not d.has("guardrails"):
			d["guardrails"] = {}
		cases[name].call(d)
		var p := Data.check_definition(d)
		check(p.contains("HARD RULE"), "%s should fail with HARD RULE, got '%s'" % [name, p])
	var ok_d: Dictionary = mara.duplicate(true)
	ok_d["actions"]["custom"] = [{"id": "retail_shift", "label": "x", "cost": 1.0, "needs": {}}]
	check(Data.check_definition(ok_d) == "", "'retail' must not trip the 'tail' word")

	if bad == 0:
		print("AGENTIC_NPC_API OK thinks_on=%d thinks_off=%d intents=%s" % [thinks_on, thinks_off, ",".join(PackedStringArray(types.keys()))])
		quit(0)
	else:
		print("AGENTIC_NPC_API FAIL bad=%d" % bad)
		quit(1)
