extends SceneTree
## Dec 16-17: gadgets (unlockable concept devices) check on the real main.tscn.
##   Covers Book Scanner AND Dorm Chemistry Set: unlock flow, prompts through beats.focus,
##   save/load, deterministic seeded RNG minigames (hashes printed, two runs identical),
##   skill XP, CampusOS commands, and that unpacking/bed prompts aren't stolen.
##   godot --headless --fixed-fps 60 --path . -s res://tools/gadgets_check.gd
var main: Node
var g
var passes := 0
var fails: Array = []

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("GADGET_OK   ", label)
	else:
		fails.append(label)
		print("GADGET_FAIL ", label)

func prompt_at(pos: Vector3) -> Array:
	main.player.stand_up(pos + Vector3(0, 0.1, 0))
	await _frames(3)
	main._update_focus()
	return [main._focus, main.hud_hint.text]

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.save_path = "user://gadgets_check_save.json"
	GameState.delete_save()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await _frames(10)
	main.set_meta("gadgets_test", true)
	g = main.gadgets
	ok(g != null and g.defs.size() >= 2, "gadget registry loaded (%d gadgets)" % (g.defs.size() if g else 0))
	var st: GameState = main.state
	st.flags["couch_choice"] = "sit"
	st.money = 30
	ok(not g.is_built("book_scanner") and not g.scanner.visible, "scanner starts locked and hidden")
	ok(not g.is_built("chem_set") and not g.flame.visible, "chem set starts locked with burner off")

	# prompts
	var pb: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0))
	ok(pb[0] == "beat:gadget:part", "workbench prompt before parts: %s" % pb[1])
	for spot in [Vector3(-5.0, g.Y0, -10.15), Vector3(-4.3, g.Y0, -10.15)]:
		var f: Array = g.focus(spot + Vector3(0, 0.1, 0.6))
		ok(f.is_empty(), "no gadget prompt at unpacking spot %s" % spot)

	# book_scanner unlock flow
	var r: Dictionary = g.build("book_scanner")
	ok(not bool(r["ok"]) and not g.is_built("book_scanner"), "build refused without parts")
	var money0: int = st.money
	var got := 0
	for i in 6:
		main.player.stand_up(g.BENCH + Vector3(0.8, 0.1, 0))
		await _frames(2)
		main._update_focus()
		main._interact()
		got = g.parts_have("book_scanner").size()
	ok(got == 6, "six parts collected from the crate through [E] (%d)" % got)
	ok(st.money == money0 - 20, "parts cost $20 (%d -> %d)" % [money0, st.money])
	ok(not bool(g.take_part("book_scanner")["ok"]), "no duplicate parts after all collected")
	var pb2: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0))
	ok(pb2[0] == "beat:gadget:build", "bench prompt with all parts: %s" % pb2[1])
	var handy0: int = MacroSkills.points(st, "handiness")
	main._interact()
	ok(g.is_built("book_scanner") and g.scanner.visible and not g.crate.visible, "built at the bench: scanner visible, crate gone")
	ok(MacroSkills.points(st, "handiness") > handy0, "build credits handiness (%d -> %d)" % [handy0, MacroSkills.points(st, "handiness")])
	var ps: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0))
	ok(ps[0] == "beat:gadget:scan", "scanner prompt: %s" % ps[1])

	# save / load
	main.save_game()
	var raw = JSON.parse_string(FileAccess.get_file_as_string(GameState.save_path))
	ok(raw is Dictionary and raw.get("flags", {}).has("gadgets"), "save file holds flags.gadgets")
	st.flags.erase("gadgets")
	g.sync()
	ok(not g.is_built("book_scanner"), "state cleared in memory")
	main.load_game()
	g.sync()
	ok(g.is_built("book_scanner") and g.parts_have("book_scanner").size() == 6 and g.scanner.visible, "unlock state restored by load")

	# deterministic scans
	var intel0: int = MacroSkills.points(st, "intelligence")
	var disc0: int = MacroSkills.points(st, "discipline")
	main._interact()
	ok(g.is_open and g.mode == "scan", "scan starts from [E] at the scanner")
	g.close()
	var hashes := []
	for run in 2:
		st.flags["gadgets"]["scans"] = []
		g.start_scan(4242)
		var guard := 0
		var plan_taps := 0
		while g.phase != "done" and guard < 3000:
			if g.phase == "stuck" and g.t > 0.3 and not (g.page_i + 1) in g.tapped and plan_taps == g.page_i:
				if g.page_i % 2 == 0:
					g.tap()
				plan_taps = g.page_i + 1
			g.step(1.0 / 60.0)
			guard += 1
		hashes.append(g.scan_hash())
		if run == 0:
			print("GADGET_SCAN_RESULT ", JSON.stringify(g.result))
		g.close()
	print("GADGET_HASH ", hashes[0])
	ok(hashes[0] == hashes[1], "two seeded scans identical (%s)" % hashes[0])
	var res: Dictionary = g.result
	var stuck_total: int = int(res.get("taps", 0)) + int(res.get("wiggles", 0))
	ok(stuck_total > 0, "some pages stuck (%d: %d tapped, %d wiggled)" % [stuck_total, int(res.get("taps", 0)), int(res.get("wiggles", 0))])
	ok(int(res.get("pages", 0)) == int(g.book.get("pages", -1)), "all pages scanned")

	# XP + note
	st.flags["gadgets"]["scans"] = []
	g.start_scan(77)
	var guard2 := 0
	while g.phase != "done" and guard2 < 3000:
		if g.phase == "stuck" and g.t > 0.2:
			g.tap()
		g.step(1.0 / 60.0)
		guard2 += 1
	ok(g.scans().size() == 1, "finished book recorded in scans")
	ok(MacroSkills.points(st, "intelligence") > intel0 or MacroSkills.points(st, "discipline") > disc0,
		"scan grants study XP (int %d->%d, disc %d->%d)" % [intel0, MacroSkills.points(st, "intelligence"), disc0, MacroSkills.points(st, "discipline")])
	g.close()
	ok(not g.is_open and not main.player.frozen, "closing the scan frees Jules")
	var lines: Array = g.scans_text("")
	ok(lines.size() >= 2 and str(lines[1]).contains(str(g.scans()[0]["title"])), "CampusOS scans list shows the book")
	var note: String = "\n".join(g.scans_text("1"))
	ok(note.contains("# ") and note.contains("## Contents") and note.contains("## 1."), "scanned note is Markdown with chapters")
	main.terminal.host = main
	main.terminal.output.clear()
	main.terminal.run_command("scan 1")
	ok(main.terminal.output.get_parsed_text().contains("Contents"), "CampusOS 'scan 1' command prints the note")

	# rescanning the same book doesn't double XP
	var i1: int = MacroSkills.points(st, "intelligence")
	var books: Array = g.def("book_scanner")["books"]
	var same := {}
	for bb in books:
		if str(bb["id"]) == str(g.scans()[0]["book"]):
			same = bb
	g.start_scan(5, same)
	var guard3 := 0
	while g.phase != "done" and guard3 < 3000:
		g.step(1.0 / 60.0)
		guard3 += 1
	ok(g.scans().size() == 1 and MacroSkills.points(st, "intelligence") == i1, "rescanning a book adds no duplicate note/XP")
	g.close()

	# ---------- Chemistry Set (second gadget) ----------
	st.money = 30
	var pc1: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0.25))
	ok(pc1[0] == "beat:gadget:chem_part", "chem spot prompt before parts: %s" % pc1[1])
	var cm0: int = st.money
	for i in 4:
		main.player.stand_up(g.BENCH + Vector3(0.8, 0.1, 0.25))
		await _frames(2)
		main._update_focus()
		main._interact()
	ok(g.parts_have("chem_set").size() == 4, "four chem parts bought through [E] (%d)" % g.parts_have("chem_set").size())
	ok(st.money == cm0 - 14, "chem parts cost $14 (%d -> %d)" % [cm0, st.money])
	var pc2: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0.25))
	ok(pc2[0] == "beat:gadget:chem_build", "chem spot prompt with all parts: %s" % pc2[1])
	main._interact()
	ok(g.is_built("chem_set") and g.flame.visible, "chem set built: Bunsen flame lit")
	var pc3: Array = await prompt_at(g.BENCH + Vector3(0.8, 0, 0.25))
	ok(pc3[0] == "beat:gadget:chem_brew", "chem spot brew prompt: %s" % pc3[1])

	# deterministic timing minigame (2 identical seeded runs)
	var disc_b0: int = MacroSkills.points(st, "discipline")
	var chem_hashes := []
	for run in 2:
		st.flags["gadgets"]["brews"] = []
		g.start_brew(9090)
		var bguard := 0
		var missed_once := false
		while g.phase != "done" and bguard < 3000:
			if g.phase == "timing":
				# intentional miss on step 0 once, then hit inside sweet spot
				if g.brew_step == 0 and not missed_once and g.brew_pos < g.brew_zone_a - 0.04:
					g.tap()
					missed_once = true
				elif g.brew_pos >= g.brew_zone_a + 0.02 and g.brew_pos <= g.brew_zone_b - 0.02:
					g.tap()
			g.step(1.0 / 60.0)
			bguard += 1
		chem_hashes.append(g.brew_hash())
		if run == 0:
			print("GADGET_CHEM_RESULT ", JSON.stringify(g.result))
		g.close()
	print("CHEM_HASH ", chem_hashes[0])
	ok(chem_hashes[0] == chem_hashes[1], "two seeded chem brews identical (%s)" % chem_hashes[0])
	ok(g.brews().size() == 1 and int(g.result.get("hits", 0)) == 4 and int(g.result.get("misses", 0)) == 1,
		"chem brew recorded with 4 hits + 1 fizzle (%s)" % JSON.stringify(g.result))
	ok(MacroSkills.points(st, "discipline") > disc_b0, "Focus Tea brew grants study XP (%d -> %d)" % [disc_b0, MacroSkills.points(st, "discipline")])
	main.terminal.output.clear()
	main.terminal.run_command("brews")
	ok(main.terminal.output.get_parsed_text().contains("Harbor Focus Tea"), "CampusOS 'brews' command lists brewed recipe")

	# rebrewing same recipe doesn't double XP
	var disc_b1: int = MacroSkills.points(st, "discipline")
	g.start_brew(9090, g.def("chem_set")["recipes"][0])
	var bguard2 := 0
	while g.phase != "done" and bguard2 < 3000:
		if g.phase == "timing" and g.brew_pos >= g.brew_zone_a + 0.02 and g.brew_pos <= g.brew_zone_b - 0.02:
			g.tap()
		g.step(1.0 / 60.0)
		bguard2 += 1
	ok(g.brews().size() == 1 and MacroSkills.points(st, "discipline") == disc_b1, "rebrewing same recipe adds no duplicate brew/XP")
	g.close()

	# money gate
	st.flags.erase("gadgets")
	st.money = 1
	var rm: Dictionary = g.take_part("book_scanner")
	ok(not bool(rm["ok"]) and rm.get("why", "") == "money", "part refused when broke")

	# the bed's sleep prompt is not stolen (play_day1 walks to the bed at night)
	var bed: Vector3 = main.world.refs["bed"]
	for off in [Vector3(0, 0, 0.6), Vector3(0.6, 0, 0.6), Vector3(0, 0, 1.0)]:
		var fb: Array = await prompt_at(bed + off)
		ok(not str(fb[0]).begins_with("beat:gadget"), "bed spot %s keeps its own prompt: %s" % [off, fb[1]])

	GameState.delete_save()
	print("GADGETS_CHECK %s %d/%d" % ["PASS" if fails.is_empty() else "FAIL", passes, passes + fails.size()])
	quit(0 if fails.is_empty() else 1)
