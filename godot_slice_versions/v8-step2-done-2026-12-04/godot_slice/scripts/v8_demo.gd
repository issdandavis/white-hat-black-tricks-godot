class_name V8Demo
extends RefCounted
## v8 automation (academy): campus shots before/after, room shots, the school-day clip, bench.
##   -- --shots_campus [--before] [--shots_base=174]

const DIR := "/workspace/college-hacker-game/screenshots-town"

static func _arg(prefix: String, default: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(prefix):
			return a.substr(prefix.length())
	return default

static func _has(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()

static func cam_of(main: Node) -> Camera3D:
	var c := main.get_node_or_null("V8Cam") as Camera3D
	if c == null:
		c = Camera3D.new()
		c.name = "V8Cam"
		c.far = 2600.0
		main.add_child(c)
	return c

static func view(main: Node, pos: Vector3, look: Vector3, fov := 60.0) -> void:
	var c := cam_of(main)
	c.fov = fov
	c.position = pos
	c.current = true
	c.look_at(look, Vector3.UP)

static func prep(main: Node) -> void:
	GameState.delete_save()
	main.hud_clock.get_parent().visible = false
	main.beats.mode = ""
	main.player.set_physics_process(false)
	main.player.visible = false
	main.state.flags["couch_choice"] = "wrestle"
	main.beats.apply_couch_state()

## Let the town run for a few in-game minutes so walkers and the campus crowd spread out.
static func settle(main: Node, minute: float, secs := 2.0) -> void:
	main._set_time(minute)
	main.clock.paused = false
	main.clock.min_per_sec = 2.0
	var t := 0.0
	while t < secs:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	main.clock.paused = true

static func shots_campus(main: Node) -> void:
	prep(main)
	var tag := "before" if _has("--before") else "after"
	var cnt := [int(_arg("--shots_base=", "174"))]
	var save := func(name: String, frames := 16) -> void:
		await main._shot(DIR.path_join("%03d_%s_%s.png" % [cnt[0], tag, name]), frames)
		cnt[0] += 1
	await settle(main, 8 * 60 + 22)
	view(main, Vector3(120, 46, -120), Vector3(55, 8, -215), 55.0)
	await save.call("campus_aerial_class_change")
	view(main, Vector3(64, 7.7, -160), Vector3(64, 7.0, -205), 62.0)
	await save.call("quad_from_gate_0822")
	view(main, Vector3(40, 7.6, -170), Vector3(40, 9.0, -190), 64.0)
	await save.call("learning_commons_front")
	view(main, Vector3(106, 7.6, -155), Vector3(112, 8.0, -170), 64.0)
	await save.call("annex_b_front")
	view(main, Vector3(8, 7.6, -250), Vector3(0, 8.5, -268), 64.0)
	await save.call("maker_dive_lab_front")
	await settle(main, 20 * 60 + 40)
	view(main, Vector3(64, 7.7, -160), Vector3(64, 7.0, -205), 62.0)
	await save.call("quad_night_2040")
	main.get_tree().quit()

## Inside the five academy rooms, each at a busy hour, plus a class in progress with the question menu.
##   -- --shots_rooms [--shots_base=180]
static func shots_rooms(main: Node) -> void:
	prep(main)
	var ac = main.academy
	var cnt := [int(_arg("--shots_base=", "180"))]
	var save := func(name: String, frames := 16) -> void:
		await main._shot(DIR.path_join("%03d_after_%s.png" % [cnt[0], name]), frames)
		cnt[0] += 1
	# room id, minute, half depth, height, shot name
	var plan := [["lecture", 14 * 60 + 5, 8.0, 5.0, "lecture_hall_okafor_1405"],
		["lab", 8 * 60 + 35, 6.5, 4.0, "python_lab_ada_0835"],
		["library", 16 * 60 + 5, 7.5, 5.5, "library_seminar_vale_1605"],
		["counselor", 11 * 60, 3.5, 3.4, "counselor_sandforson_1100"],
		["dive", 15 * 60, 6.5, 4.5, "dive_lab_rigs_bram_1500"]]
	for p in plan:
		main._set_time(p[1])
		ac.enter(p[0])
		main.player.visible = false
		var o: Vector3 = ac.rooms[p[0]]["origin"]
		var hz: float = p[2]
		view(main, o + Vector3(-hz * 0.55, float(p[3]) - 0.7, hz - 0.6), o + Vector3(hz * 0.15, 1.1, -hz), 70.0)
		for k in 20:
			ac.tick(0.05)
			await main.get_tree().process_frame
		await save.call(p[4])
		ac.exit_room()
	# campus door markers with their hours
	main._set_time(8 * 60 + 25)
	var d: Vector3 = ac.DOORS["lab"]["door"]
	view(main, d + Vector3(-4.5, 2.2, 7.0), d + Vector3(1.5, 1.6, -1.0), 60.0)
	await save.call("annex_b_doors_python_lab_counselor")
	d = ac.DOORS["lecture"]["door"]
	view(main, d + Vector3(12.0, 2.6, 10.0), d + Vector3(10.0, 1.8, -1.0), 64.0)
	await save.call("learning_commons_doors_lecture_library")
	# a class in progress: seated, HUD on, the question menu open
	main.hud_clock.get_parent().visible = true
	main.player.visible = true
	main._set_time(8 * 60 + 26)
	ac.enter("lab")
	ac.time_scale = 0.25
	ac.attend("python")
	var t := 0.0
	while not main.beats.menu.is_open and t < 30.0:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	main.player.model.sitting = true
	var info: Dictionary = ac.rooms["lab"]
	var seat: Vector3 = info["origin"] + info["seats"][int(info["player_seat"])]
	view(main, seat + Vector3(1.2, 1.9, 2.4), seat + Vector3(-0.6, 1.0, -4.5), 62.0)
	await save.call("python_class_question_hud", 20)
	main.get_tree().quit()

## The Dive license gate and the three Dives.  -- --shots_dive [--shots_base=188]
static func shots_dive(main: Node) -> void:
	prep(main)
	var ac = main.academy
	var dv = main.dive
	var cnt := [int(_arg("--shots_base=", "188"))]
	var save := func(name: String, frames := 16) -> void:
		await main._shot(DIR.path_join("%03d_after_%s.png" % [cnt[0], name]), frames)
		cnt[0] += 1
	main.hud_clock.get_parent().visible = true
	main.player.visible = true
	main.player.set_physics_process(true)
	main._set_time(15 * 60)
	ac.state.flags["credits"] = 1
	ac.refresh_dive_board()
	ac.enter("dive")
	var info: Dictionary = ac.rooms["dive"]
	var rig: Vector3 = info["origin"] + info["rigs"][1]
	main.player.stand_up(rig + Vector3(0, 0.1, 0.5))
	main.player.yaw = 0.0
	ac.interact("academy:rig")
	await save.call("dive_rig_menu_trainee")
	main.beats.menu.pick(1)
	await save.call("dive_gate_neon_joust_locked", 12)
	# the training sim
	dv.auto = true
	dv.auto_secs = 9.0
	ac.interact("academy:rig")
	main.beats.menu.pick(0)
	await _wait(main, 3.2)
	await save.call("dive_training_room_first_person", 2)
	await _wait(main, 7.0)
	# earn the unlocks (a class + the workshop), then the arcade
	ac.award(1, "Intro to Python", "demo_a")
	ac.award(1, "Summer Writing Workshop", "demo_b")
	await save.call("dive_license_up_cadet", 12)
	ac.interact("academy:rig")
	main.beats.menu.pick(1)
	await _wait(main, 3.0)
	await save.call("dive_neon_joust_cadet", 2)
	dv.log_out("demo")
	ac.award(2, "Intro to Python lab (green suite)", "demo_c")
	ac.award(1, "The hearing: one rebuttal", "demo_d")
	ac.interact("academy:rig")
	main.beats.menu.pick(2)
	await _wait(main, 1.0)
	await save.call("dive_aethermoor_polly_lobby", 2)
	await _wait(main, 3.0)
	await save.call("dive_aethermoor_run", 2)
	dv.log_out("demo")
	await _wait(main, 0.5)
	view(main, info["origin"] + Vector3(-3.5, 2.6, 5.5), info["origin"] + Vector3(0, 2.0, -6.4), 60.0)
	await save.call("dive_license_board_full_diver")
	main.get_tree().quit()

static func _wait(main: Node, secs: float) -> void:
	var t := 0.0
	while t < secs:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
