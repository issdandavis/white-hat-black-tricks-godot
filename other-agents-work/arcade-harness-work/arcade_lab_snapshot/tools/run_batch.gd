extends SceneTree
## Headless batch runner: N seeded bot episodes per bot, no sockets, no rendering.
##   godot --headless --path arcade_lab --script res://tools/run_batch.gd -- \
##       --cabinet parry_pulse --episodes 20 --seed 1 --bots all \
##       [--tuning file.json] [--set key=value ...] [--out reports/x.json] \
##       [--export-tuning exports/dive_melee.json --mechanic dive_melee --run-id r1]
## Prints one line: ARCADE_BATCH {json}. Each episode runs twice in-process; final state hashes must match
## (determinism). batch_hash = sha256 over every episode's final hash, so two processes can be compared.
## Exit 0 ok, 1 determinism failure, 2 bad arguments.

func _arg(args: PackedStringArray, name: String, def: String) -> String:
	for i in args.size():
		if args[i] == name and i + 1 < args.size():
			return args[i + 1]
		if args[i].begins_with(name + "="):
			return args[i].substr(name.length() + 1)
	return def

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var cab := _arg(args, "--cabinet", "parry_pulse")
	var n := int(_arg(args, "--episodes", "20"))
	var seed0 := int(_arg(args, "--seed", "1"))
	var bots_arg := _arg(args, "--bots", "all")
	var session := ArcadeSession.new("res://cabinets")
	if not cab in session.ids():
		print("ARCADE_BATCH_ERROR unknown cabinet %s (have %s)" % [cab, session.ids()])
		quit(2)
		return
	var tuning := {}
	var tp := _arg(args, "--tuning", "")
	if tp != "":
		var d = JSON.parse_string(FileAccess.get_file_as_string(tp))
		if typeof(d) != TYPE_DICTIONARY:
			print("ARCADE_BATCH_ERROR bad tuning file %s" % tp)
			quit(2)
			return
		tuning = d.get("tunables", d)
	for i in args.size():
		if args[i] == "--set" and i + 1 < args.size():
			var kv := args[i + 1].split("=", true, 1)
			if kv.size() == 2:
				tuning[kv[0]] = str_to_var(kv[1]) if kv[1].is_valid_float() else kv[1]
	var bots_path := "res://cabinets/%s/bots.gd" % cab
	var bot_scr = load(bots_path) if FileAccess.file_exists(bots_path) else null
	var kinds: Array = []
	if bot_scr == null:
		kinds = ["idle"]
	elif bots_arg == "all":
		kinds = bot_scr.KINDS.duplicate()
	else:
		kinds = Array(bots_arg.split(","))
	var t0 := Time.get_ticks_msec()
	var all_hashes := PackedStringArray()
	var per_bot := {}
	var det_ok := true
	var eff_tuning := {}
	var total_ticks := 0
	for k in kinds:
		var scores: Array = []
		var tiers := {"S": 0, "A": 0, "B": 0, "C": 0, "D": 0}
		var wins := 0
		var perfect_runs := 0
		var sums := {}
		for ep in n:
			var s := seed0 + ep
			var r1 := _episode(session, cab, s, tuning, bot_scr, str(k))
			var r2 := _episode(session, cab, s, tuning, bot_scr, str(k))
			if r1["state_hash"] != r2["state_hash"] or r1["score"] != r2["score"]:
				det_ok = false
				print("ARCADE_BATCH_NONDETERMINISTIC bot=%s seed=%d %s %s" % [k, s, r1["state_hash"], r2["state_hash"]])
			eff_tuning = r1["tuning"]
			all_hashes.append(r1["state_hash"])
			total_ticks += int(r1["ticks"]) * 2
			scores.append(int(r1["score"]))
			tiers[r1["tier"]] = int(tiers.get(r1["tier"], 0)) + 1
			if r1.get("won", false):
				wins += 1
				if int(r1.get("hearts", 0)) >= int(eff_tuning.get("hearts", 3)):
					perfect_runs += 1
			for sk in r1.get("stats", {}):
				sums[sk] = int(sums.get(sk, 0)) + int(r1["stats"][sk])
		var mean := 0.0
		for x in scores:
			mean += x
		mean /= maxf(1.0, scores.size())
		var means := {}
		for sk in sums:
			means[sk] = snappedf(float(sums[sk]) / n, 0.01)
		per_bot[k] = {"episodes": n, "mean_score": snappedf(mean, 0.1), "min_score": scores.min(), "max_score": scores.max(),
			"tiers": tiers, "win_rate": snappedf(float(wins) / n, 0.001), "perfect_rate": snappedf(float(perfect_runs) / n, 0.001), "mean_stats": means}
	var batch_hash := "".join(all_hashes).sha256_text()
	var summary := {"cabinet": cab, "episodes_per_bot": n, "seed_set": [seed0, seed0 + n - 1], "bots": per_bot,
		"deterministic": det_ok, "batch_hash": batch_hash, "tuning": eff_tuning, "sim_ticks": total_ticks,
		"wall_ms": Time.get_ticks_msec() - t0, "gate_p1": _gate(per_bot)}
	var ex := _arg(args, "--export-tuning", "")
	if ex != "":
		var mech := _arg(args, "--mechanic", "dive_melee")
		var run_id := _arg(args, "--run-id", "batch_s%d_n%d" % [seed0, n])
		var best := "humanish" if per_bot.has("humanish") else str(kinds[0])
		var pk := TuningExport.pack(mech, eff_tuning, {"cabinet_id": cab, "run_id": run_id, "seed_set": [seed0, seed0 + n - 1], "bot": best,
			"confidence": "lab baseline (2D cabinet; the 3D game must confirm)", "summary": {"win_rate": per_bot[best]["win_rate"], "mean_score": per_bot[best]["mean_score"], "batch_hash": batch_hash}})
		summary["exported"] = ex if TuningExport.write(ex if ex.begins_with("/") or ex.begins_with("res://") or ex.begins_with("user://") else ProjectSettings.globalize_path("res://") + ex, pk) else "FAILED"
	var outp := _arg(args, "--out", "")
	if outp != "":
		var p := outp if outp.begins_with("/") else ProjectSettings.globalize_path("res://") + outp
		DirAccess.make_dir_recursive_absolute(p.get_base_dir())
		var f := FileAccess.open(p, FileAccess.WRITE)
		if f:
			f.store_string(JSON.stringify(summary, "  ", true) + "\n")
			summary["report"] = p
	print("ARCADE_BATCH " + JSON.stringify(summary, "", true))
	quit(0 if det_ok else 1)

func _episode(session: ArcadeSession, cab: String, s: int, tuning: Dictionary, bot_scr, kind: String) -> Dictionary:
	var st := session.start(cab, s, tuning)
	var bot = bot_scr.new().setup(kind, s) if bot_scr != null else null
	var guard := 0
	while not session.sim.is_done() and guard < 60 * 600:
		var inp: Dictionary = bot.act(session.sim.observe()) if bot != null else {}
		session.sim.step(inp, ArcadeSim.DT)
		session.sim.events()
		guard += 1
	var r := session.stop()
	r["tuning"] = st["tuning"]
	return r

## Promotion gate P1 (spec 3.7) on this tuning. Advisory: the 3D game must confirm.
func _gate(b: Dictionary) -> Dictionary:
	var g := {}
	var w := func(k): return float(b[k]["win_rate"]) if b.has(k) else -1.0
	if b.has("oracle"): g["oracle>=0.99"] = w.call("oracle") >= 0.99
	if b.has("pro"): g["pro>=0.85"] = w.call("pro") >= 0.85
	if b.has("humanish"): g["humanish_0.50-0.80"] = w.call("humanish") >= 0.5 and w.call("humanish") <= 0.8
	if b.has("naive"): g["naive<=0.25"] = w.call("naive") <= 0.25
	for k in ["random", "spammer"]:
		if b.has(k): g["%s<=0.05" % k] = w.call(k) <= 0.05
	g["pass"] = not false in g.values()
	return g
