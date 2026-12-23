class_name Day2Smoke
extends RefCounted
## v11 Day 2 slice checks (called from main._smoke). Touches main.state only inside a flags
## snapshot that is restored at the end.

static func run(main: Node, e: Array[String]) -> void:
	var chk := func(ok: bool, what: String) -> void:
		if not ok:
			e.append("day2: " + what)
	# meters: at most 2 per axis per story day, clamp at ±3, every deed logs its reason
	var st := GameState.new()
	st.flags["story_day"] = 2
	for i in 4:
		Meters.deed(st, "k%d" % i, 1, -1, "test")
	chk.call(Meters.kc(st) == 2 and Meters.rr(st) == -2, "meters per-day cap (%d,%d)" % [Meters.kc(st), Meters.rr(st)])
	for dd in [3, 4, 5]:
		st.flags["story_day"] = dd
		Meters.deed(st, "big%d" % dd, 2, -2, "test")
	chk.call(Meters.kc(st) == 3 and Meters.rr(st) == -3, "meters clamp ±3")
	chk.call((st.flags["meter_log"] as Array).size() == 7 and str(st.flags["meter_log"][0]["reason"]) == "test", "meter reasons logged")
	# tells read in 0.45-0.60 s; parry 0.22 (perfect 0.11); dodge 0.28 i-frames / 0.6 cooldown
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://data/dive_enemies.json"))
	var tells := 0
	for k in data["enemies"]:
		for tn in data["enemies"][k]["tells"]:
			var ts := float(data["enemies"][k]["tells"][tn]["tell_s"])
			tells += 1
			chk.call(ts >= 0.45 and ts <= 0.60, "tell %s/%s = %.3f s" % [k, tn, ts])
	chk.call(tells == 5, "five tells (wickrunner, plinth, kite, seneschal x2)")
	chk.call(is_equal_approx(DiveMelee.PARRY_WIN, 0.22) and is_equal_approx(float(data["parry_window_s"]), 0.22) and is_equal_approx(float(data["perfect_parry_s"]), 0.11), "parry window 0.22 / perfect 0.11")
	chk.call(is_equal_approx(DiveMelee.DODGE_I, 0.28) and is_equal_approx(DiveMelee.DODGE_CD, 0.60), "dodge 0.28 / 0.60")
	chk.call(is_equal_approx(DiveMelee.ARM, 3.8) and is_equal_approx(DiveMelee.FOV, 58.0), "Lampwell camera arm 3.8 / fov 58")
	# summary: the time bar slices add up to the awake span
	var s2 := GameState.new()
	Meters.open_day(s2, 2, 420.0)
	Meters.add_time(s2, "Class", 50.0)
	Meters.add_time(s2, "Dive", 45.0)
	Meters.add_time(s2, "Town", 200.0)
	Meters.add_time(s2, "Travel", 20.0)
	Meters.close_day(s2, 21.0 * 60.0)
	var sm := DaySummary.collect(s2, 21.0 * 60.0, 2)
	var tot := 0.0
	for k in sm["slices"]:
		tot += float(sm["slices"][k])
	chk.call(absf(tot - float(sm["span"])) < 0.5 and absf(float(sm["span"]) - 840.0) < 0.5, "summary slices %.1f = span %.1f" % [tot, float(sm["span"])])
	chk.call(str(sm["weekday"]) == "Tuesday" and str(sm["wake_text"]) == "7:00 AM", "summary header")
	# gate + Wren*: snapshot the live flags, try each branch, restore
	var snap: Dictionary = main.state.flags.duplicate(true)
	var clock_min: float = main.clock.minute
	var dv: Dive = main.dive
	main.state.flags["story_day"] = 1
	chk.call(dv.lampwell_gate() != "", "Lampwell closed on Day 1")
	dv._open_menu_ids_for_test()
	chk.call(not "lampwell" in dv._menu_ids, "no Lampwell option on Day 1")
	main.state.flags["story_day"] = 2
	main.state.flags["credits"] = 0
	main.state.flags["credit_log"] = []
	chk.call(dv.lampwell_gate(false) == "needs 1 credit", "Lampwell needs a credit (%s)" % dv.lampwell_gate(false))
	var d2: DayTwo = main.day_two
	for choice in ["return", "keep", "sell"]:
		main.state.flags = snap.duplicate(true)
		main.state.flags["story_day"] = 2
		main.state.flags["id_choice"] = ""
		main.state.flags["party_eligible"] = []
		main.state.flags["day2_step"] = 1
		var m0 := main.state.money if "money" in main.state else 0
		d2._resolve(choice)
		chk.call(main.dive.melee.party() == (choice == "return"), "Wren* in the party only on return (%s)" % choice)
		if choice == "sell":
			chk.call(bool(main.state.flags.get("icarus_sold_id", false)), "sell sets the consequence flag")
	main.state.flags = snap
	main.clock.minute = clock_min
	main.clock.apply()
