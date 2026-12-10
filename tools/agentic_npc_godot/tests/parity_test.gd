extends SceneTree
## Runs the GDScript brain on the exported definitions and compares every decision with the
## Python fixture (tests/parity_fixture.json, written by `npc export-godot`).
## Also compares the game-facing intents (go_to / talk_to / play / idle) tick by tick.
## Prints "AGENTIC_NPC_PARITY OK ..." or "AGENTIC_NPC_PARITY FAIL ..." and exits 0/1.
##   godot --headless --path <folder with this project.godot> --script res://tests/parity_test.gd

const Brain := preload("res://addons/agentic_npc/npc_brain.gd")
const World := preload("res://addons/agentic_npc/npc_world.gd")
const Data := preload("res://addons/agentic_npc/npc_data.gd")

func _init() -> void:
	var fx = Data.load_json("res://tests/parity_fixture.json")
	var cat = Data.load_json("res://data/npc_catalog.json")
	var wd = Data.load_json("res://data/npc_worlds/%s.json" % fx["world"])
	var world = World.new().setup(wd)
	var start: PackedStringArray = str(fx["start"]).split(" ")
	var day := int(start[0].substr(1))
	var minute: int = World.hhmm(start[1])
	var brains := {}
	var ids: Array = fx["npcs"]
	ids.sort()
	for nid in ids:
		var defn := Data.load_definition("res://data/npcs/%s.json" % nid)
		brains[nid] = Brain.new().setup(cat, defn, world, int(fx["seed"]), day, minute, int(fx["tick_minutes"]))
	var got: Array = []
	var got_intents: Array = []
	var last_intent := {}
	var lines := 0
	var t0 := Time.get_ticks_usec()
	for t in range(int(fx["ticks"])):
		for nid in ids:
			for e in brains[nid].step(t, day, minute):
				if e["type"] == "decide":
					var plan: Array = []
					for s in e["plan"]:
						plan.append("%s@%s" % [s["action"], s["place"]])
					got.append({"tick": t, "npc": nid, "goal": e["goal"], "reason": e["reason"], "total": e["total"], "plan": plan})
				elif e["type"] == "say":
					lines += 1
		var here := {}
		for nid in ids:
			if brains[nid].travel_left == 0:
				if not here.has(brains[nid].location):
					here[brains[nid].location] = []
				here[brains[nid].location].append(nid)
		for nid in ids:
			var b = brains[nid]
			var it: Dictionary = b.check_intent(b.make_intent(here.get(b.location, []) if b.travel_left == 0 else []))
			if not last_intent.has(nid) or last_intent[nid] != it:
				last_intent[nid] = it
				got_intents.append({"tick": t, "npc": nid, "intent": it})
		minute += int(fx["tick_minutes"])
		if minute >= 1440:
			minute -= 1440
			day += 1
	var usec := Time.get_ticks_usec() - t0
	var want: Array = fx["decisions"]
	var bad := 0
	for i in range(max(want.size(), got.size())):
		if i >= want.size() or i >= got.size():
			print("  missing/extra decision at index %d (python %d, godot %d)" % [i, want.size(), got.size()])
			bad += 1
			break
		var w: Dictionary = want[i]
		var g: Dictionary = got[i]
		var same: bool = int(w["tick"]) == g["tick"] and w["npc"] == g["npc"] and w["goal"] == g["goal"] and w["reason"] == g["reason"] \
			and abs(float(w["total"]) - float(g["total"])) < 0.001 and str(w["plan"]) == str(g["plan"])
		if not same:
			bad += 1
			if bad <= 5:
				print("  mismatch #%d\n    python: %s\n    godot:  %s" % [i, JSON.stringify(w), JSON.stringify(g)])
	var want_i: Array = fx.get("intents", [])
	if want_i.size() != got_intents.size():
		bad += 1
		print("  intent count: python %d, godot %d" % [want_i.size(), got_intents.size()])
	for i in range(min(want_i.size(), got_intents.size())):
		var wi: Dictionary = want_i[i]
		var gi: Dictionary = got_intents[i]
		if int(wi["tick"]) != int(gi["tick"]) or wi["npc"] != gi["npc"] or JSON.stringify(wi["intent"], "", true) != JSON.stringify(gi["intent"], "", true):
			bad += 1
			if bad <= 5:
				print("  intent mismatch #%d\n    python: %s\n    godot:  %s" % [i, JSON.stringify(wi), JSON.stringify(gi)])
			break
	for nid in ids:
		var f: Dictionary = fx["final"][nid]
		if f["location"] != brains[nid].location:
			bad += 1
			print("  final location %s: python %s, godot %s" % [nid, f["location"], brains[nid].location])
		for n in f["needs"]:
			if abs(float(f["needs"][n]) - float(brains[nid].needs[n])) > 0.001:
				bad += 1
				print("  final need %s.%s: python %s, godot %s" % [nid, n, f["needs"][n], brains[nid].needs[n]])
	var per_tick_us: float = float(usec) / float(max(1, int(fx["ticks"]) * ids.size()))
	if bad == 0:
		print("AGENTIC_NPC_PARITY OK intents=%d decisions=%d npcs=%d ticks=%d lines=%d brain_us_per_npc_tick=%.1f" % [got_intents.size(), got.size(), ids.size(), int(fx["ticks"]), lines, per_tick_us])
		quit(0)
	else:
		print("AGENTIC_NPC_PARITY FAIL mismatches=%d (python %d decisions, godot %d)" % [bad, want.size(), got.size()])
		quit(1)
