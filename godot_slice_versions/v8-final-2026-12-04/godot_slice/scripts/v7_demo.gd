class_name V7Demo
extends RefCounted
## v7 automation: before/after screenshots, the unpacking + hearing clip, the close-up cast
## benchmark. Run through main.gd modes:
##   -- --shots_v7 [--no-props --before] [--shots_base=134]    screenshots-town/NNN_*.png
##   -- --movie_v7                                             (with --write-movie ... --fixed-fps 30)
##   -- --shots_theo [--theo3d] [--shots_base=N] [--tag=x]      smirk close-ups of Jules, Mara, Theo (mouth/hair shadow check)
##   -- --shots_interiors [--no-props --before] [--shots_base=N]   shop-window cards\n##   -- --bench_close [--no-hero] [--cast=2|6]                 prints BENCH_CLOSE {json}

const DIR := "/workspace/college-hacker-game/screenshots-town"
const Y0 := WorldBuilder.FLOOR_Y

static func _arg(prefix: String, default: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(prefix):
			return a.substr(prefix.length())
	return default

static func _has(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()

static func cam_of(main: Node) -> Camera3D:
	var c := main.get_node_or_null("V7Cam") as Camera3D
	if c == null:
		c = Camera3D.new()
		c.name = "V7Cam"
		c.far = 2600.0
		main.add_child(c)
	return c

static func view(main: Node, pos: Vector3, look: Vector3, fov := 60.0) -> void:
	var c := cam_of(main)
	c.fov = fov
	c.position = pos
	c.current = true
	c.look_at(look, Vector3.UP)

static func prep(main: Node, hide_hud := true) -> void:
	main.clock.paused = true
	GameState.delete_save()
	if hide_hud:
		main.hud_clock.get_parent().visible = false
	main.beats.mode = ""
	main.player.set_physics_process(false)
	for t in main.npcs:
		t.visible = false
	for w in main.town_npcs:
		w.visible = false
	main.state.flags["couch_choice"] = "wrestle"
	main.beats.apply_couch_state()

# ---------------- screenshots ----------------
static func shots(main: Node) -> void:
	prep(main)
	var before := _has("--before")
	var cnt := [int(_arg("--shots_base=", "134"))]
	var u: Unpacking = main.unpack
	if before:
		u.root.visible = false
	var p: CharacterBody3D = main.player
	var save := func(name: String, frames := 14) -> void:
		await main._shot(DIR.path_join("%03d_%s.png" % [cnt[0], name]), frames)
		cnt[0] += 1
	# 1. Mara's counter at golden hour
	main._set_time(17 * 60 + 10)
	p.visible = false
	view(main, Vector3(14.9, 1.5, -8.9), Vector3(15.1, 1.18, -10.0), 48.0)
	await save.call(("before_" if before else "after_") + "cafe_counter")
	# 2. mountains, midday and golden hour, from the quiet end of Front St
	main._set_time(13 * 60)
	view(main, Vector3(10, 38.0, 30), Vector3(-90, 95, -700), 62.0)
	await save.call(("before_" if before else "after_") + "mountains_noon")
	main._set_time(18 * 60 + 5)
	await save.call(("before_" if before else "after_") + "mountains_golden")
	# 3. the bedroom corner (boxes before unpacking)
	main._set_time(19 * 60 + 30)
	p.stand_up(Vector3(-2.6, Y0 + 0.1, -10.4))
	p.visible = false
	view(main, Vector3(-2.7, Y0 + 2.0, -9.9), Vector3(-5.3, Y0 + 0.7, -12.0), 78.0)
	await save.call(("before_" if before else "after_") + "bedroom_corner_boxes")
	if before:
		main.get_tree().quit()
		return
	# 4. holding the Crucial stick: gold outline on the desk + label
	p.stand_up(Vector3(-4.5, Y0 + 0.1, -12.1))
	p.visible = true
	u.take("crucial-ddr4-16gb")
	view(main, Vector3(-2.7, Y0 + 1.9, -10.6), Vector3(-4.9, Y0 + 0.9, -12.6), 58.0)
	await save.call("after_unpack_holding_gold_outline")
	u.place_held()
	p.visible = false
	# 5. shelf + desk close
	u.debug_place("sandisk-portable-ssd-2tb")
	u.debug_place("ruggard-case")
	view(main, Vector3(-4.2, Y0 + 1.75, -11.5), Vector3(-5.6, Y0 + 1.3, -12.6), 50.0)
	await save.call("after_unpack_shelf_desk_closeup")
	# 6. the whole corner, all unpacked
	u.debug_place("build_plan")
	u.debug_place("case-fractal-north-xl")
	u.debug_place("mailers")
	view(main, Vector3(-2.7, Y0 + 2.0, -9.9), Vector3(-5.3, Y0 + 0.7, -12.0), 78.0)
	await save.call("after_unpack_done_corner")
	view(main, Vector3(-4.3, Y0 + 0.75, -9.9), Vector3(-5.5, Y0 + 0.55, -10.7), 52.0)
	await save.call("after_unpack_ghost_tower_tags")
	# 7. hearing
	main.hearing._build_stage()
	var h: Hearing = main.hearing
	h.dean.animate(0.03, 0.0)
	h.cam.current = true
	h.shot_wide()
	await save.call("after_hearing_wide", 20)
	h.shot_dean()
	h._thunder()
	for i in 6:
		await main.get_tree().process_frame
	await save.call("after_hearing_dean_thunder", 4)
	h._show_holo(h.def_of("sensor_drop"))
	h.shot_over_shoulder()
	await save.call("after_hearing_holo_card", 16)
	main.get_tree().quit()

# ---------------- the clip: unpacking, then the hearing ----------------
static func movie(main: Node) -> void:
	prep(main)
	var u: Unpacking = main.unpack
	var h: Hearing = main.hearing
	h.time_scale = 0.62
	main._set_time(19 * 60 + 30)
	var p: CharacterBody3D = main.player
	p.stand_up(Vector3(-4.6, Y0 + 0.1, -11.7))
	p.visible = true
	var T := 0.0
	var step := func(secs: float, pos: Vector3, look: Vector3, fov: float, drift := Vector3.ZERO) -> void:
		var t0 := 0.0
		while t0 < secs:
			view(main, pos + drift * (t0 / secs), look, fov)
			await main.get_tree().process_frame
			t0 += 1.0 / 30.0
	# establishing: the two boxes
	await step.call(2.6, Vector3(-2.7, Y0 + 2.0, -9.9), Vector3(-5.0, Y0 + 0.7, -11.2), 74.0, Vector3(0.4, 0, 0))
	main.toast("Two boxes by the partition wall. Unpack whenever you like: nothing here is timed.")
	u.open_box("A")
	await step.call(1.4, Vector3(-3.2, Y0 + 1.5, -10.0), Vector3(-5.0, Y0 + 0.4, -10.2), 50.0)
	main.beats.menu.pick(0)
	await step.call(2.4, Vector3(-3.3, Y0 + 1.7, -11.0), Vector3(-5.0, Y0 + 0.9, -13.0), 62.0)
	p.stand_up(Vector3(-4.7, Y0 + 0.1, -12.4))
	u.place_held()
	await step.call(2.6, Vector3(-3.6, Y0 + 1.5, -11.6), Vector3(-5.2, Y0 + 0.95, -13.05), 46.0)
	u.take("sandisk-portable-ssd-2tb")
	await step.call(1.6, Vector3(-3.6, Y0 + 1.9, -11.6), Vector3(-5.6, Y0 + 1.3, -12.6), 56.0)
	u.place_held()
	await step.call(1.8, Vector3(-4.2, Y0 + 1.75, -11.5), Vector3(-5.6, Y0 + 1.3, -12.5), 46.0)
	u.take("ruggard-case")
	await step.call(1.0, Vector3(-4.2, Y0 + 1.75, -11.5), Vector3(-5.6, Y0 + 1.3, -12.4), 46.0)
	u.place_held()
	await step.call(1.8, Vector3(-4.2, Y0 + 1.75, -11.5), Vector3(-5.6, Y0 + 1.3, -12.4), 46.0)
	u.open_box("C")
	await step.call(1.0, Vector3(-3.2, Y0 + 1.5, -10.0), Vector3(-4.4, Y0 + 0.4, -10.2), 50.0)
	main.beats.menu.pick(0)
	await step.call(0.6, Vector3(-3.2, Y0 + 1.5, -10.0), Vector3(-4.4, Y0 + 0.4, -10.2), 50.0)
	u.place_held()
	await step.call(1.6, Vector3(-3.4, Y0 + 1.5, -10.4), Vector3(-5.85, Y0 + 1.5, -10.6), 56.0)
	u.take("case-fractal-north-xl")
	await step.call(1.6, Vector3(-3.2, Y0 + 1.8, -10.4), Vector3(-5.45, Y0 + 0.5, -10.5), 60.0)
	u.place_held()
	await step.call(3.0, Vector3(-4.3, Y0 + 0.95, -9.8), Vector3(-5.5, Y0 + 0.5, -10.7), 52.0, Vector3(-0.3, 0.1, 0.0))
	u.take("mailers")
	u.place_held()
	await step.call(3.0, Vector3(-2.7, Y0 + 2.0, -9.9), Vector3(-5.3, Y0 + 0.7, -12.0), 78.0, Vector3(0.6, 0, 0))
	# the hearing, played by the real code with scripted picks
	main.state.flags["workshops"] = 1
	main.state.evidence.clear()
	for id in ["clipboard_count", "sensor_drop", "closers"]:
		h.add_evidence(id, false)
	h.start()
	var picks := [2, 1]      # claim 1: the closers card, claim 2: the sensor drop
	var pi := 0
	var guard := 0
	while h.running and guard < 4000:
		guard += 1
		if main.beats.menu.is_open and main.beats.menu._cool <= 0.0 and pi < picks.size():
			await main.get_tree().create_timer(1.2 * h.time_scale).timeout
			main.beats.menu.pick(picks[pi])
			pi += 1
		await main.get_tree().process_frame
	await main.get_tree().create_timer(1.0).timeout
	main.get_tree().quit()

# ---------------- close-up cast benchmark ----------------
static func bench_close(main: Node) -> void:
	main.clock.paused = true
	main.hud_help.visible = false
	main.player.set_physics_process(false)
	for t in main.npcs:
		t.visible = false
	for w in main.town_npcs:
		w.visible = false
	var cast := int(_arg("--cast=", "2"))
	var base := Vector3(6.0, 0.0, 5.6)
	var heroes: Array[PersonModel] = []
	var mara_look: Dictionary = NpcRoster.roster()[0]["look"]
	main.player.stand_up(base + Vector3(0, 0.1, 0))
	main.player.model.rotation.y = PI / 2
	heroes.append(main.player.model)
	var mara := PersonModel.create(mara_look)
	mara.build()
	main.add_child(mara)
	mara.global_position = base + Vector3(1.3, 0, 0)
	mara.rotation.y = PI / 2
	heroes.append(mara)
	for i in range(2, cast):
		var m := PersonModel.create(mara_look if i % 2 == 1 else {"hero": "jules"})
		m.build()
		main.add_child(m)
		m.global_position = base + Vector3(-1.3 * float((i + 1) / 2) if i % 2 == 0 else 1.3 + 1.3 * float((i + 1) / 2), 0, 1.2 * float(i % 3) - 1.2)
		m.rotation.y = PI / 2 + 0.3 * float(i)
		heroes.append(m)
	var cam := cam_of(main)
	cam.fov = 55.0
	cam.current = true
	var out := {}
	for phase in [["day", 15 * 60], ["night", 22 * 60 + 10]]:
		main._set_time(phase[1])
		for m in heroes:
			(m as PersonModel).mood = 0.6
		var frames := 160
		var times: Array[float] = []
		var dc := 0.0
		var prims := 0.0
		var objs := 0.0
		for i in 12:
			await main.get_tree().process_frame
		var last := Time.get_ticks_usec()
		for i in frames:
			var u := float(i) / frames
			# the camera swings around the group and pushes in from 6 m to 1.6 m and back out
			var ang := PI * 0.5 + sin(u * TAU) * 0.9
			var dist := 3.8 + 2.2 * cos(u * TAU * 1.0)
			var c := base + Vector3(0.65, 1.45, 0.0) + Vector3(sin(ang), 0, cos(ang)) * dist
			cam.global_position = c
			cam.look_at(base + Vector3(0.65, 1.3, 0.0), Vector3.UP)
			for k in heroes.size():
				heroes[k].animate(1.0 / 30.0, 0.0)
			await main.get_tree().process_frame
			var now := Time.get_ticks_usec()
			times.append((now - last) / 1000.0)
			last = now
			dc += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			prims += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
			objs += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
		var sum := 0.0
		for t in times:
			sum += t
		times.sort()
		out[phase[0]] = {"avg_ms": snappedf(sum / frames, 0.1), "p95_ms": snappedf(times[int(frames * 0.95)], 0.1),
			"draw_calls": int(dc / frames), "triangles": int(prims / frames), "objects": int(objs / frames), "fps": snappedf(1000.0 / (sum / frames), 0.01)}
	print("BENCH_CLOSE ", JSON.stringify({"cast": cast, "hero": HeroModel.allowed(), "quality": main.clock.quality, "result": out}))
	main.get_tree().quit()


## Smirk close-ups of the three 3D people: the mouth/hair-card shadow check and the Theo flag check.
static func shots_theo(main: Node) -> void:
	prep(main)
	main.player.visible = false
	var cnt := [int(_arg("--shots_base=", "149"))]
	var tag := _arg("--tag=", "")
	var save := func(name: String, frames := 12) -> void:
		await main._shot(DIR.path_join("%03d_%s%s.png" % [cnt[0], name, tag]), frames)
		cnt[0] += 1
	var base := Vector3(6.0, 0.0, 5.6)
	var looks := [{"hero": "jules"}, NpcRoster.roster()[0]["look"], null]
	for r in NpcRoster.roster():
		if str(r["name"]).begins_with("Theo"):
			looks[2] = r["look"]
	var people: Array[PersonModel] = []
	for i in 3:
		var m := PersonModel.create(looks[i])
		m.build()
		main.add_child(m)
		m.global_position = base + Vector3(0, 0, -1.4 + 1.4 * i)
		m.rotation.y = PI / 2
		m.mood = 0.8
		if m is HeroModel:
			(m as HeroModel).hold_expression = "smirk"
		people.append(m)
	print("THEO_3D ", people[2] is HeroModel)
	var c := cam_of(main)
	for t in [14 * 60, 17 * 60 + 40]:
		main._set_time(t)
		var tn := "noon" if t < 900 else "golden"
		view(main, base + Vector3(5.0, 1.6, 0.0), base + Vector3(0, 1.0, 0), 38.0)
		await save.call("cast3_lineup_" + tn)
		for i in 3:
			var names := ["jules", "mara", "theo"]
			var y := 1.72 if i != 1 else 1.55
			view(main, base + Vector3(0.95, y, -1.4 + 1.4 * i), base + Vector3(0, y - 0.02, -1.4 + 1.4 * i), 30.0)
			await save.call("face_%s_smirk_%s" % [names[i], tn])
	if _has("--hobby"):
		for pp in people:
			pp.visible = false
		main._set_time(19 * 60 + 30)
		main.player.stand_up(Vector3(-2.6, Y0 + 0.1, -9.4))
		for t in main.npcs:
			t.visible = false
		view(main, Vector3(-2.6, Y0 + 1.9, -6.6), Vector3(-5.3, Y0 + 0.5, -8.6), 70.0)
		await save.call("hobby_corner_floor")
		view(main, Vector3(-4.2, Y0 + 1.75, -9.6), Vector3(-5.8, Y0 + 1.45, -12.2), 66.0)
		await save.call("hobby_shelf_ship_knight")
		view(main, Vector3(-3.4, Y0 + 1.1, -7.0), Vector3(-5.5, Y0 + 0.2, -8.0), 55.0)
		await save.call("hobby_cases_amp_kits")
	main.get_tree().quit()


## Shop-window cards: night and noon, straight on and angled, at the arcade + noodle bar across Front St.
static func shots_interiors(main: Node) -> void:
	prep(main)
	main.player.visible = false
	var cnt := [int(_arg("--shots_base=", "168"))]
	var tag := "before" if _has("--before") else "after"
	var save := func(name: String, frames := 14) -> void:
		await main._shot(DIR.path_join("%03d_%s_%s.png" % [cnt[0], tag, name]), frames)
		cnt[0] += 1
	main._set_time(22 * 60)
	view(main, Vector3(-11.0, 1.7, 6.0), Vector3(-11.0, 1.6, 13.0), 62.0)
	await save.call("shop_windows_night_straight")
	view(main, Vector3(-3.5, 1.7, 7.5), Vector3(-14.0, 1.8, 13.0), 62.0)
	await save.call("shop_windows_night_angled")
	main._set_time(13 * 60)
	view(main, Vector3(-11.0, 1.7, 6.0), Vector3(-11.0, 1.6, 13.0), 62.0)
	await save.call("shop_windows_noon")
	main.get_tree().quit()
