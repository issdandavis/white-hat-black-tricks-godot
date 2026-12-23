class_name Phase1Smoke
extends RefCounted
## Phase 1 checks (called from main._smoke): needs decay / refills / persistence, per-NPC memory,
## obs fields, Dive Focus timings. Touches main.state only inside a snapshot restored at the end.

static func run(main: Node, e: Array[String]) -> void:
	var chk := func(ok: bool, what: String) -> void:
		if not ok:
			e.append("phase1: " + what)
	# --- decay: per game hour Energy -4, Hunger -7, Social -3, Fun -4; one 60-min step == 60 one-minute steps
	var a := GameState.new()
	var b := GameState.new()
	Needs.decay(a, 60.0)
	for i in 60:
		Needs.decay(b, 1.0)
	var va := Needs.values(a)
	var vb := Needs.values(b)
	chk.call(is_equal_approx(va["energy"], 96.0) and is_equal_approx(va["hunger"], 73.0) and is_equal_approx(va["social"], 62.0) and is_equal_approx(va["fun"], 61.0), "decay rates %s" % str(va))
	var same := true
	for k in Needs.KEYS:
		same = same and absf(float(va[k]) - float(vb[k])) < 0.0001
	chk.call(same, "decay is step-size independent %s vs %s" % [str(va), str(vb)])
	var h := GameState.new()
	Needs.set_need(h, "hunger", 10.0)
	Needs.decay(h, 60.0)
	chk.call(is_equal_approx(Needs.get_need(h, "energy"), 94.0) and is_equal_approx(Needs.get_need(h, "hunger"), 3.0), "hungry = Energy drains 1.5x (%.2f)" % Needs.get_need(h, "energy"))
	Needs.decay(h, 600.0)
	chk.call(Needs.get_need(h, "hunger") == 0.0 and Needs.low(h).has("hunger"), "clamped at 0 + low flag")
	chk.call(Needs.sprint_mul(h) == 1.0 or Needs.get_need(h, "energy") < 20.0, "heavy legs only under 20")
	Needs.set_need(h, "energy", 10.0)
	chk.call(is_equal_approx(Needs.sprint_mul(h), 0.85), "heavy legs at Energy 10")
	chk.call(Needs.dive_timings(30.0) == [0.18, 0.10] and Needs.dive_timings(85.0) == [0.25, 0.0] and Needs.dive_timings(60.0) == [0.22, 0.0], "Dive Focus timings")
	# --- live clock (snapshot the real state + clock)
	var snap: Dictionary = main.state.flags.duplicate(true)
	var money0: int = main.state.money
	var cm: float = main.clock.minute
	var cd: int = main.clock.day
	var cp: bool = main.clock.paused
	var st: GameState = main.state
	st.flags["needs"] = {}
	st.flags["energy"] = 100.0
	st.flags["npc_memory"] = {}
	main.clock.paused = true          # so nothing else moves the clock while we do
	Needs.sync(st, main.clock)
	main.clock.advance(30.0)
	Needs.tick(st, main.clock)
	chk.call(is_equal_approx(Needs.get_need(st, "energy"), 98.0) and is_equal_approx(Needs.get_need(st, "hunger"), 76.5), "tick: 30 game minutes (%.2f, %.2f)" % [Needs.get_need(st, "energy"), Needs.get_need(st, "hunger")])
	main.clock.advance(600.0)
	Needs.tick(st, main.clock)
	chk.call(is_equal_approx(Needs.get_need(st, "energy"), 98.0), "a 10 h jump re-syncs instead of decaying")
	# refills: free objects have a 30-minute cooldown; stations cost money and refill
	Needs.set_need(st, "fun", 40.0)
	var now := Needs.abs_min(main.clock)
	var u1 := Needs.use_object(st, "couch", now)
	var u2 := Needs.use_object(st, "couch", now + 10.0)
	var u3 := Needs.use_object(st, "couch", now + 31.0)
	chk.call(u1.get("fun", 0) == 3.0 and u2.is_empty() and u3.get("fun", 0) == 3.0, "couch refill + cooldown %s %s %s" % [str(u1), str(u2), str(u3)])
	Needs.set_need(st, "hunger", 20.0)
	st.money = 12
	var r := Needs.use_station(main, "noodles")
	chk.call(bool(r.get("ok", false)) and is_equal_approx(Needs.get_need(st, "hunger"), 60.0) and st.money == 7, "noodles: Hunger 20 -> %.1f, $12 -> $%d" % [Needs.get_need(st, "hunger"), st.money])
	st.money = 0
	var r2 := Needs.use_station(main, "arcade")
	chk.call(not bool(r2.get("ok", true)) and r2.get("reason", "") == "money", "no money, no arcade")
	chk.call(Needs.focus_at(Needs.station_pos("arcade") + Vector3(0.3, 0, 0)) == ["need:arcade", Needs.STATIONS["arcade"]["hint"]], "arcade station focus")
	chk.call(Needs.focus_at(Needs.station_pos("bakery")).size() == 2 and Needs.focus_at(Needs.station_pos("vending")).size() == 2, "bakery + vending focus (ground height)")
	Needs.set_need(st, "energy", 12.0)
	Needs.slept(st, main.clock)
	chk.call(Needs.get_need(st, "energy") == 100.0, "sleep refills Energy")
	# --- memory: talks, tags, repeat-talk acknowledgement
	st.flags["story_day"] = 2
	chk.call(NpcMemory.id_of("Wren* (first-year)") == "wren" and NpcMemory.id_of("Prof. Izack Thorne") == "prof_izack_thorne", "memory ids")
	chk.call(NpcMemory.recall(st, "Wren*") == "", "first meeting: no lead-in")
	var s0 := Needs.get_need(st, "social")
	Meters.saw(st, "Wren* (first-year)", "The quad.")
	chk.call(Needs.get_need(st, "social") - s0 > 5.9, "talking feeds Social")
	chk.call(NpcMemory.recall(st, "Wren*").begins_with("Twice in one day"), "repeat talk today: '%s'" % NpcMemory.recall(st, "Wren*"))
	NpcMemory.tag(st, "Wren*", "id_returned")
	chk.call(NpcMemory.recall(st, "Wren*").begins_with("Still got it"), "tagged beat, same day")
	st.flags["story_day"] = 3
	chk.call(NpcMemory.recall(st, "Wren*").begins_with("ID hero"), "tagged beat, next day: '%s'" % NpcMemory.recall(st, "Wren*"))
	Meters.saw(st, "Dot*", "Laundromat.")
	st.flags["story_day"] = 4
	chk.call(NpcMemory.recall(st, "Dot*") == "Oh, hey, Jules. ", "remembered from an earlier day")
	var we := NpcMemory.entry(st, "Wren*")
	chk.call(int(we["talks"]) == 1 and int(we["fam"]) == 4 and str(we["last_favor"]) == "id_returned" and "first_met" in we["tags"], "Wren* entry %s" % str(we))
	# --- persistence: save -> load round trip, and a v3 save without the new keys
	Needs.set_need(st, "fun", 33.0)
	var path0 := GameState.save_path
	GameState.save_path = "user://phase1_smoke_save.json"
	st.save(main.clock, Vector3.ZERO, 0.0)
	var l := GameState.new()
	var d := l.load_save()
	chk.call(int(d.get("version", 0)) == 4, "save version 4")
	chk.call(is_equal_approx(Needs.get_need(l, "fun"), 33.0) and is_equal_approx(Needs.get_need(l, "hunger"), Needs.get_need(st, "hunger")), "needs survive save/load")
	chk.call(NpcMemory.has_tag(l, "Wren*", "id_returned") and int(NpcMemory.entry(l, "Wren*")["fam"]) == 4 and NpcMemory.recall(l, "Wren*").begins_with("ID hero"), "memory survives save/load")
	var f := FileAccess.open(GameState.save_path, FileAccess.WRITE)
	f.store_string(JSON.stringify({"version": 3, "minute": 600.0, "day": 3, "pos": [0, 0, 0], "yaw": 0.0, "flags": {"energy": 55, "story_day": 2}, "money": 9, "rel": {}}))
	f.close()
	var old := GameState.new()
	old.load_save()
	chk.call(is_equal_approx(Needs.get_need(old, "energy"), 55.0) and is_equal_approx(Needs.get_need(old, "hunger"), 80.0) and NpcMemory.obs(old).is_empty(), "v3 save loads with Phase 1 defaults")
	GameState.delete_save()
	GameState.save_path = path0
	# --- obs + HUD
	var o: Dictionary = AgentObs.build(main, [], 0)
	chk.call(typeof(o.get("needs")) == TYPE_DICTIONARY and o["needs"].has("hunger") and o["needs"].has("low") and o["needs"].has("dive_focus"), "obs.needs")
	chk.call(typeof(o.get("npc_memory")) == TYPE_DICTIONARY and o["npc_memory"].has("wren") and int(o["npc_memory"]["wren"]["talks"]) == 1, "obs.npc_memory")
	chk.call(not AgentObs.find(main, "need:noodles").is_empty(), "stations in the bridge catalog")
	chk.call(main.needs_hud != null and main.touch.menu_root.is_ancestor_of(main.needs_hud) and not main.needs_hud.is_visible_in_tree(), "needs are only shown inside Pause")
	# restore
	main.state.flags = snap
	main.state.money = money0
	main.clock.day = cd
	main.clock.minute = cm
	main.clock.paused = cp
	main.clock.apply()
	main.place_npcs()
	Needs.sync(main.state, main.clock)
	print("PHASE1_SMOKE ", "OK" if e.filter(func(x): return str(x).begins_with("phase1")).is_empty() else "FAIL")
