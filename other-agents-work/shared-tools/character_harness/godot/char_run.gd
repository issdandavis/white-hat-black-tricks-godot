extends SceneTree
## character_harness: run the in-engine GDScript brain on a character package, headless, seeded, and write a timeline JSON
## in the same row shape as the Python runner (charharness/runner.py). Also reports the GDScript validator's verdict on the
## real definition and on forged (follow-the-player) definitions.
##
##   godot --headless --path <tmp project with addons/agentic_npc + this script> --script res://char_run.gd -- \
##       --catalog F --world F --defs a.json,b.json --seed 7 --ticks 576 --start "D1 06:00" --out out.json [--forged dir]
## Prints "CHARHARNESS_GODOT OK ..." (exit 0) or "CHARHARNESS_GODOT FAIL ..." (exit 1).

const Brain := preload("res://addons/agentic_npc/npc_brain.gd")
const World := preload("res://addons/agentic_npc/npc_world.gd")
const Data := preload("res://addons/agentic_npc/npc_data.gd")

func _arg(args: PackedStringArray, name: String, dflt: String) -> String:
	for i in args.size():
		if args[i] == name and i + 1 < args.size():
			return args[i + 1]
	return dflt

func _fail(msg: String) -> void:
	print("CHARHARNESS_GODOT FAIL %s" % msg)
	quit(1)

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var cat = Data.load_json(_arg(args, "--catalog", ""))
	var wd = Data.load_json(_arg(args, "--world", ""))
	if cat == null or wd == null:
		_fail("cannot load catalog/world")
		return
	var seed := int(_arg(args, "--seed", "0"))
	var ticks := int(_arg(args, "--ticks", "144"))
	var start: PackedStringArray = _arg(args, "--start", "D1 06:00").split(" ")
	var day := int(start[0].substr(1))
	var minute: int = World.hhmm(start[1])
	var tm := int(cat["core"]["tick_minutes"])
	var world = World.new().setup(wd)
	var ids: Array = []
	var brains := {}
	var problems := {}
	for path in _arg(args, "--defs", "").split(","):
		var raw = Data.load_json(path)
		if raw == null:
			_fail("cannot load definition %s" % path)
			return
		problems[str(raw.get("id", path))] = Data.check_definition(raw)
		var defn := Data.load_definition(path)
		if defn.is_empty():
			_fail("definition rejected by the GDScript validator: %s" % path)
			return
		brains[str(defn["id"])] = Brain.new().setup(cat, defn, world, seed, day, minute, tm)
		ids.append(str(defn["id"]))
	ids.sort()
	var forged := {}
	var forged_dir := _arg(args, "--forged", "")
	if forged_dir != "":
		var da := DirAccess.open(forged_dir)
		if da != null:
			for f in da.get_files():
				if f.ends_with(".json"):
					var fd = Data.load_json("%s/%s" % [forged_dir, f])
					forged[f] = Data.check_definition(fd) if fd != null else "unreadable"
	var rows: Array = []
	var events: Array = []
	var guardrail_trips := 0
	for t in range(ticks):
		for nid in ids:
			for e in brains[nid].step(t, day, minute):
				if e["type"] in ["act", "act_end", "use_object", "blocked", "decide", "arrive", "move"]:
					var ee: Dictionary = e.duplicate()
					if e["type"] == "decide":
						var plan: Array = []
						for s in e["plan"]:
							plan.append("%s@%s" % [s["action"], s["place"]])
						ee["plan"] = plan
						ee.erase("total")
					events.append(ee)
		var here := {}
		for nid in ids:
			if brains[nid].travel_left == 0:
				if not here.has(brains[nid].location):
					here[brains[nid].location] = []
				here[brains[nid].location].append(nid)
		for nid in ids:
			var b = brains[nid]
			var moving: bool = b.travel_left > 0 or b.moved
			var it: Dictionary = b.check_intent(b.make_intent([] if moving else here.get(b.location, [])))
			var nd := {}
			for n in b.need_order:
				nd[n] = snappedf(float(b.needs[n]), 0.0001)
			rows.append({"tick": t, "day": day, "minute": minute, "t": "D%d %02d:%02d" % [day, minute / 60, minute % 60], "npc": nid,
				"location": b.location, "moving": moving, "goal": b.goal, "doing": b.doing,
				"object": str(b.obj["id"]) if b.obj != null else "", "needs": nd, "intent": it})
		minute += tm
		if minute >= 1440:
			minute -= 1440
			day += 1
	for nid in ids:
		guardrail_trips += int(brains[nid].guardrail_trips)
	var out := {"backend": "godot", "seed": seed, "ticks": ticks, "tick_minutes": tm, "npcs": ids, "rows": rows, "events": events,
		"guardrail_trips": guardrail_trips, "definition_problems": problems, "forged_problems": forged}
	var f := FileAccess.open(_arg(args, "--out", "/tmp/char_run.json"), FileAccess.WRITE)
	if f == null:
		_fail("cannot write output")
		return
	f.store_string(JSON.stringify(out))
	f.close()
	print("CHARHARNESS_GODOT OK rows=%d events=%d npcs=%d seed=%d guardrail_trips=%d forged=%d" % [rows.size(), events.size(), ids.size(), seed, guardrail_trips, forged.size()])
	quit(0)
