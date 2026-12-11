extends SceneTree
## godot --headless --fixed-fps 60 -s res://tools/skills_pause_check.gd -- --day1 --default-input
var passed := 0
var failed := 0
var path := "user://skills-test-%d.json" % Time.get_ticks_usec()

func _initialize() -> void:
	call_deferred("_run")

func check(value: bool, message: String) -> void:
	if value:
		passed += 1
	else:
		failed += 1
		print("SKILLS_FAIL ", message)

func _frames(count := 3) -> void:
	for i in count:
		await process_frame

const Today := preload("res://scripts/campus_today.gd")

func _today_checks() -> void:
	var st := GameState.new()
	check(Today.suggestion(st) == "", "no warning on fresh profile")
	Needs.set_need(st, "fun", 5)
	check(Today.suggestion(st).begins_with("Bored"), "fun")
	Needs.set_need(st, "social", 5)
	check(Today.suggestion(st).begins_with("Lonely"), "social")
	Needs.set_need(st, "hunger", 13)
	st.money = 5
	check(Today.suggestion(st).contains("snack machine"), "smallest sufficient snack")
	Needs.set_need(st, "hunger", 12)
	check(Today.suggestion(st).contains("Bakery"), "roll clears warning")
	st.money = 2
	check(Today.suggestion(st).contains("snack machine"), "affordable partial refill")
	st.money = 0
	check(Today.suggestion(st).contains("Save $2"), "no unaffordable purchase")
	Needs.set_need(st, "energy", 19)
	check(Today.suggestion(st).begins_with("Tired"), "energy takes priority")

func _unit() -> void:
	_today_checks()
	var st := GameState.new()
	GameState.save_path = path
	MacroSkills.record(st, "workshop", 7)
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify({"version": 4, "flags": {"athletic": 1, "couch_choice": "wrestle"}}))
	f.close()
	check(not st.load_save().is_empty(), "v4 save opens")
	check(st.flags.classes_done.is_empty() and st.flags.credit_keys.is_empty(), "old saves keep school defaults")
	check(MacroSkills.points(st, "creativity") == 0, "newer run is cleared")
	check(MacroSkills.points(st, "athletics") == 1, "legacy athletic score")
	MacroSkills.record(st, "couch", 1)
	check(MacroSkills.points(st, "athletics") == 1, "legacy couch already credited")
	for i in 9:
		MacroSkills.record(st, "meet", 1, str(i))
	check(MacroSkills.points(st, "social") == 8, "daily cap")
	MacroSkills.record(st, "meet", 2, "new")
	check(MacroSkills.points(st, "social") == 10, "next day allows practice")
	MacroSkills.record(st, "meet", 1, "new")
	check(MacroSkills.points(st, "social") == 10, "no earlier day replays")
	for i in range(3, 36):
		MacroSkills.record(st, "meet", i, "new")
	check(MacroSkills.rank_of(st, "social") == 10 and MacroSkills.points(st, "social") == 50, "max rank")
	Needs.set_need(st, "fun", 25)
	MacroSkills.record(st, "meet", 37, "new")
	MacroSkills.record(st, "meet", 37, "new")
	check(Needs.get_need(st, "fun") == 35, "familiar activity bonus only once")
	GameState.delete_save()

func _pause(pad: bool) -> void:
	var event: InputEvent
	if pad:
		var button := InputEventJoypadButton.new()
		button.button_index = JOY_BUTTON_START
		event = button
	else:
		var key := InputEventKey.new()
		key.physical_keycode = KEY_ESCAPE
		key.keycode = KEY_ESCAPE
		event = key
	event.pressed = true
	Input.parse_input_event(event)
	await process_frame
	event.pressed = false
	Input.parse_input_event(event)
	await _frames()

func _run() -> void:
	_unit()
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	await _frames(12)
	var m := current_scene
	if m == null or m.get("day_one") == null or not m.day_one.active():
		print("SKILLS_FAIL use -- --day1")
		quit(1)
		return
	var st: GameState = m.state
	var pc: CampusTerminal = m.terminal
	if "--check-campus" in OS.get_cmdline_user_args():
		pc.run_command("status")
		for i in 300:
			if pc.output.get_parsed_text().contains("CampusOS online · service=campusos"):
				break
			await process_frame
		check(pc.output.get_parsed_text().contains("CampusOS online · service=campusos"), "CampusOS health over HTTP")
	var today: int = m.clock.day
	var menu: PauseMenu = m.touch.menu_root
	check(not m.hud_clock.visible and not m.hud_where.visible and not m.needs_hud.is_visible_in_tree(), "no passive HUD stats")
	check(not m.home_base.get_node("postcard").visible and not m.home_base.get_node("soda").visible, "fresh home")
	for i in 2:
		for k in m.unpack.box_nodes:
			var remaining: Array = m.unpack.remaining_in(k)
			if not remaining.is_empty():
				m.unpack.take(remaining[0][0])
				m.unpack.place_held()
				break
	st.qualify("Theo* (3A)", "hangout", "%d:0" % today)
	st.qualify("Theo* (3A)", "talk", "%d:1" % today)
	m.day_one.settle_latte()
	m.home_base.refresh()
	check(m.home_base.get_node("postcard").visible and m.home_base.get_node("soda").visible and m.home_base.get_node("coffee").visible, "keepsakes tied to lived events")
	check(not m.home_base.get_node("note").visible and HomeBase.entries(st).size() == 4, "optional Wren story hidden")
	check(MacroSkills.points(st, "social") == 4, "social practice once per person per day")
	# The first morning is untimed. Theo is already on the landing.
	m.player.stand_up(HomeBase.TABLE + Vector3(0, 0.05, 1.25))
	m._update_focus()
	check(m._focus == "beat:home_visit", "kitchen focus")
	m._interact()
	check(m.beats.menu.is_open, "invitation choice")
	m.beats.menu.pick(0)
	check(m.player.seated and m.npc("Theo* (3A)").hold and m.home_base.guest == m.npc("Theo* (3A)"), "Theo sits down in person")
	m.clock.minute = 540.0
	m.beats.tick(0.6)
	check(not m.player.seated and not m.npc("Theo* (3A)").hold and m.beats.mode == "", "Theo leaves for the arcade")
	m.clock.minute = 1050.0
	m.place_npcs()
	m.home_base.invite()
	check(m.beats.menu.options.size() == 2 and m.beats.menu.options[0].contains("Mara"), "Theo cannot repeat and Mara is on break")
	m.beats.menu.pick(0)
	check(m.home_base.guest == m.npc("Mara"), "Mara comes over on break")
	m.save_game()
	m.load_game()
	check(not m.player.seated and not m.npc("Mara").hold and m.home_base.guest == null and m.home_base.focus(HomeBase.TABLE).is_empty(), "loading ends visit and preserves invite limit")
	m.clock.minute = 450.0
	m.place_npcs()
	m.player_build.piece_placed.emit("a", {"by": "agent"})
	check(MacroSkills.points(st, "handiness") == 0, "agent build ignored")
	m.player_build.piece_placed.emit("b", {"by": "player"})
	check(MacroSkills.points(st, "handiness") == 2, "local build credited")
	m.player.skate_event.emit("manual_end", {"t": 3.5, "why": "bail"})
	m.player.skate_event.emit("grind_end", {"dist": 4.5, "why": "water"})
	check(MacroSkills.points(st, "coordination") == 0, "bails don't train")
	m.player.skate_event.emit("land", {"air_t": 0.46, "from": "ground", "spin_deg": 180})
	m.player.skate_event.emit("land", {"air_t": 0.62, "from": "ground", "spin_deg": 180})
	check(MacroSkills.points(st, "athletics") == 2 and is_equal_approx(MacroSkills.progress(st).bests.air, 0.62), "best can improve after daily credit")
	m.player.skate_event.emit("grind_end", {"dist": 3.25, "why": "end"})
	m.player.skate_event.emit("manual_end", {"t": 1.25, "why": "released"})
	check(MacroSkills.rank_of(st, "coordination") == 1 and MacroSkills.points(st, "precision") == 2, "multiple tricks share a rank")
	check(is_equal_approx(m.player.manual_limit, 5.15), "coordination improves manual balance")
	check(m._notice_chime.playing and str(st.flags.notice_log.back().text).contains("Coordination"), "milestone chime and log")
	for i in 30:
		m.toast("Test event %d" % i)
	m.toast("Test event 29")
	check(st.flags.notice_log.size() == 24 and st.flags.notice_log[0].text == "Test event 6", "bounded notice history")
	m.day_summary.open_card(DaySummary.collect(st, 1300.0, today))
	check(m.day_summary.is_open and m.day_summary.root.find_children("*", "Label", true, false).all(func(l): return l.text != "MONEY"), "quiet night screen")
	m.day_summary.wake_up()
	m.toast("Test event 29")
	st.flags.class_scores["python"] = {"right": 2, "total": 3, "passed": true, "day": today}
	await _pause(false)
	check(paused and menu.is_visible_in_tree() and m.needs_hud.is_visible_in_tree(), "keyboard opens Today with needs")
	var saved_flags := st.flags.duplicate(true)
	var cash := st.money
	Needs.set_need(st, "hunger", 7)
	st.money = 3
	m.toast("[b]Ticket[/b]")
	var before := JSON.stringify(st.flags)
	menu.select("Today")
	var brief := Today.snapshot(m)
	pc.run_command("today")
	var screen := pc.output.get_parsed_text()
	var today_labels := menu.rows.find_children("*", "Label", true, false)
	for value in [brief.task[1], brief.tip, brief.last]:
		check(value != "" and screen.contains(value) and today_labels.any(func(l): return l.text == value), "shared Today line " + str(value))
	check(screen.contains("[b]Ticket[/b]") and screen.contains("Bakery"), "literal notice and live budget")
	check(JSON.stringify(st.flags) == before and st.money == 3, "reading Today leaves progress untouched")
	st.flags = saved_flags
	st.money = cash
	var stopped_at := SimTime.ms
	for tab in PauseMenu.PAGES:
		menu.nav[tab].pressed.emit()
		await _frames(4)
		check(menu.page == tab and m.needs_hud.is_visible_in_tree() == (tab == "Today"), "page " + tab)
		check(menu.scroll.get_global_rect().end.x <= root.get_visible_rect().end.x and menu.scroll.get_global_rect().end.y <= root.get_visible_rect().end.y, "fits viewport " + tab)
		check(menu.body.size.x <= menu.scroll.size.x + 1, "content width " + tab)
		var labels := menu.find_children("*", "Label", true, false)
		if tab == "School":
			check(labels.any(func(l): return l.text.contains("2 / 3")), "latest marks")
		if tab == "Notices":
			var right := InputEventKey.new()
			right.physical_keycode = KEY_RIGHT
			right.keycode = KEY_RIGHT
			right.pressed = true
			menu._input(right)
			check(menu.scroll.scroll_vertical > 0, "keyboard can scroll history")
		if tab == "Records":
			check(labels.any(func(l): return l.text == "MONEY") and not m.day_summary.is_open, "last night ledger lives in records")
			check(labels.any(func(l): return l.text.contains("3.25 m")), "grind best")
		print("PAGE ", tab, " content ", menu.body.size, " view ", menu.scroll.size)
	check(SimTime.ms == stopped_at, "simulation frozen")
	await _pause(true)
	check(not paused and not menu.is_visible_in_tree() and not m.needs_hud.is_visible_in_tree(), "controller resumes")
	await _pause(true)
	check(paused and menu.page == "Today", "controller opens")
	await _pause(false)
	check(not paused and not m.touch.menu_open, "keyboard resumes")
	m.save_game()
	m.player.manual_limit = 5.0
	st.flags["macro_skills"] = {}
	st.flags["class_scores"] = {}
	st.flags["unpacked_ids"] = []
	st.flags["unpacked"] = 0
	m.home_base.refresh()
	m.load_game()
	m.player.skate_event.emit("land", {"air_t": 0.58, "from": "ground"})
	check(MacroSkills.points(st, "athletics") == 3 and MacroSkills.rank_of(st, "coordination") == 1, "save preserves daily limits and shared skill")
	check(m.home_base.get_node("postcard").visible and int(st.flags.class_scores.python.right) == 2, "save restores room and scores")
	check(is_equal_approx(m.player.manual_limit, 5.15), "load applies balance perk")
	check(st.flags.notice_log.any(func(e): return e.text == "Test event 29"), "save restores notices")
	m.player.board_action()
	m.touch.context = "town"
	m.touch._layout()
	var manual: Dictionary = m.touch.button("manual")
	check(not manual.is_empty() and m.touch.button("punch").is_empty(), "manual replaces punch while riding")
	if not manual.is_empty():
		m.touch._touch_down(6, manual.c)
		check(Input.is_action_pressed("manual"), "touch manual")
		m.touch.open_menu()
		check(not Input.is_action_pressed("manual"), "pause releases touch manual")
		m.touch.close_menu()
	GameState.delete_save()
	GameState.save_path = GameState.SAVE_PATH
	unload_current_scene()
	# Allow the asynchronous audio driver to release stopped playbacks.
	for i in 12:
		OS.delay_msec(12)
		await process_frame
	print("SKILLS_PAUSE_CHECK ", "PASS" if failed == 0 else "FAIL", " ", passed, "/", passed + failed)
	quit(0 if failed == 0 else 1)
