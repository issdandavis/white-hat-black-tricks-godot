class_name V10Demo
extends RefCounted
## v10 automation: the FIRST DAY mission (day_one.gd).
##   -- --shots_v10 [--shots_base=259]     screenshots of the Day 1 beats + polished spots
##   -- --movie_v10                         the Day 1 clip (renders/v10_first_day.mp4)

const DIR := "/workspace/college-hacker-game/screenshots-town"

static func _save(main: Node, cnt: Array, name: String, frames := 3) -> void:
	await main._shot(DIR.path_join("%03d_v10_%s.png" % [cnt[0], name]), frames)
	cnt[0] += 1

static func _answers(main: Node) -> Array:
	var out := []
	for r in 3:
		var rot: int = (main.clock.day + r) % 3
		var order := [0, 1, 2]
		order = order.slice(rot) + order.slice(0, rot)
		out.append(order.find(0))
	return out

## Fresh day-one start for demos: a quiet weekday, couch decided, save untouched.
static func fresh(main: Node) -> void:
	GameState.delete_save()
	main.beats.mode = ""
	main.state.flags["couch_choice"] = "wrestle"
	main.state.flags["latte_bet"] = "mara_owes"
	main.beats.apply_couch_state()
	main.clock.day = 9
	main.day_one.begin()
	main.hud_help.visible = false

## Walk the player (physics off) from a to b over secs, animating the legs.
static func walk(main: Node, a: Vector3, b: Vector3, secs: float) -> void:
	var p: CharacterBody3D = main.player
	var t := 0.0
	var dir := b - a
	p.model.rotation.y = atan2(dir.x, dir.z)
	var spd := dir.length() / secs
	p.model.gait_hint = "sprint" if spd > 4.0 else ("jog" if spd > 2.2 else "walk")
	while t < secs:
		var k := t / secs
		p.global_position = a.lerp(b, k)
		p.model.animate(main.get_process_delta_time(), dir.length() / secs)
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	p.global_position = b

static func _g(x: float, z: float, up := 0.1) -> Vector3:
	return Vector3(x, TownData.ground_y(x, z) + up, z)

# ---------------------------------------------------------------- screenshots
static func shots_v10(main: Node) -> void:
	var cnt := [int(V8Demo._arg("--shots_base=", "259"))]
	fresh(main)
	var d1: DayOne = main.day_one
	main.player.set_physics_process(false)
	# 1. the room at 07:30, tracker + beacon over the boxes
	main.player.global_position = Vector3(-1.5, WorldBuilder.FLOOR_Y + 0.1, -9.0)
	V8Demo.view(main, Vector3(-0.2, WorldBuilder.FLOOR_Y + 2.1, -7.2), Vector3(-3.5, WorldBuilder.FLOOR_Y + 0.6, -11.5), 62.0)
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "day1_room_tracker")
	# 2. phone + ID on the desk
	d1._enter_step(1)
	V8Demo.view(main, d1.phone_prop.global_position + Vector3(0.5, 0.45, 0.55), d1.phone_prop.global_position, 40.0)
	d1.set_planner(true)
	await _save(main, cnt, "day1_phone_planner")
	d1.set_planner(false)
	# 3. Cafe Row stop: signpost + Mara waving, morning
	d1._enter_step(2)
	main.player.global_position = _g(-6.0, 1.5)
	d1._mara_tick(main.player.global_position)
	V8Demo.view(main, Vector3(-2.0, 2.2, 8.5), Vector3(-13.0, 1.6, 2.0), 55.0)
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "day1_cafe_row_stop")
	# 4. College Hill arrival: Ione waits by the signpost
	d1.ride_up()
	main.player.global_position = _g(146.0, -194.0)
	V8Demo.view(main, _g(150.0, -190.0, 2.2), _g(140.0, -199.0, 1.2), 55.0)
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "day1_hill_arrival_ione")
	# 5. the quad signpost
	V8Demo.view(main, _g(95.0, -168.0, 2.4), _g(86.0, -177.0, 1.8), 55.0)
	await _save(main, cnt, "day1_quad_signpost")
	# 6. class in the Computer Lab
	d1._enter_step(4)
	main.clock.paused = false
	main._set_time(8 * 60 + 20)
	main.player.set_physics_process(true)
	main.player.visible = true
	main.academy.enter("lab")
	var info: Dictionary = main.academy.rooms["lab"]
	main.player.stand_up(info["origin"] + info["seats"][int(info["player_seat"])] + Vector3(0, 0.1, 0.9))
	main._player_cam()
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "day1_lab_seat_beacon")
	main.academy.exit_room()
	# 7. Dive Lab door from the path, beacon on
	d1._enter_step(5)
	var dd: Vector3 = Academy.DOORS["dive"]["door"]
	main.player.stand_up(dd + Vector3(6, 0.2, 14))
	main._player_cam()
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "day1_dive_lab_path")
	# 8. free roam: Mill Square street at 17:40, then golden hour on the town street
	d1._enter_step(6)
	main._set_time(17 * 60 + 40)
	main.player.stand_up(_g(64.0, -18.0, 0.2))
	main._player_cam()
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "day1_free_roam_mill_square")
	main._set_time(18 * 60 + 50)
	main.player.set_physics_process(false)
	main.player.visible = false
	V8Demo.view(main, Vector3(-34.0, 2.6, 0.5), Vector3(20.0, 2.2, -1.0), 58.0)
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "day1_golden_hour_cafe_row")
	# 9. dusk over the harbor edge (mist check, v9b's foreground plane)
	main._set_time(20 * 60 + 40)
	V8Demo.view(main, Vector3(228, 3.2, 8), Vector3(250, 2, -10), 60.0)
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "dusk_outskirts_mist_check")
	V8Demo.view(main, Vector3(300, 4.0, -60), Vector3(340, 3, -120), 60.0)
	await _save(main, cnt, "dusk_outskirts_mist_check2")
	# 10. Graphy 2 checks: TOWN_SHOT_NOTES #5 (caps stack) and #4 (Mara's fringe)
	main._set_time(10 * 60)
	main.clock.paused = true
	var fy := WorldBuilder.FLOOR_Y
	V8Demo.view(main, Vector3(-4.2, fy + 1.15, -6.7), Vector3(-5.6, fy + 0.5, -7.75), 45.0)
	await V8Demo._wait(main, 0.4)
	await _save(main, cnt, "graphy_caps_stack_check")
	var mara: TownNPC = main.npc("Mara")
	mara.scene_place(Vector3(-9.0, 0, 1.4), "cafe_steps", PI * 0.5)
	var mh := mara.global_position + Vector3(0, 1.55, 0)
	V8Demo.view(main, mh + Vector3(1.1, 0.05, 0.25), mh, 35.0)
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "graphy_mara_fringe_check")
	mara.release()
	main.get_tree().quit()

# ---------------------------------------------------------------- the clip
static func movie_v10(main: Node) -> void:
	fresh(main)
	var d1: DayOne = main.day_one
	var p: CharacterBody3D = main.player
	main.clock.min_per_sec = 2.0
	main.hud_help.visible = false
	# 0. a few seconds of the Moving Day cutscene (arrival + latte bet), then Day 1
	print("MOVIE_BEAT cutscene")
	d1.demo_hidden = true
	var cs: CutscenePlayer = main.cutscenes
	cs.auto = false
	cs.play("moving_day")
	await V8Demo._wait(main, 2.2)
	cs._next = true
	await V8Demo._wait(main, 1.8)
	cs._next = true
	await V8Demo._wait(main, 1.6)
	cs._next = true
	await V8Demo._wait(main, 1.6)
	cs.cancel(0)
	d1.demo_hidden = false
	# 1. 07:30 in the room: two things out of the boxes
	print("MOVIE_BEAT room")
	p.set_physics_process(false)
	p.visible = true
	var fy := WorldBuilder.FLOOR_Y
	p.global_position = Vector3(-2.2, fy + 0.1, -9.5)
	V8Demo.view(main, Vector3(0.4, fy + 2.0, -6.8), Vector3(-3.4, fy + 0.7, -11.6), 60.0)
	await V8Demo._wait(main, 1.4)
	for i in 2:
		for k in main.unpack.box_nodes:
			var rem: Array = main.unpack.remaining_in(k)
			if not rem.is_empty():
				main.unpack.take(rem[0][0])
				break
		await V8Demo._wait(main, 1.0)
		main.unpack.place_held()
		await V8Demo._wait(main, 0.7)
	await V8Demo._wait(main, 0.8)
	# 2. phone + student ID (planner opens)
	V8Demo.view(main, d1.phone_prop.global_position + Vector3(0.7, 0.6, 0.8), d1.phone_prop.global_position, 42.0)
	print("MOVIE_BEAT phone")
	await V8Demo._wait(main, 1.0)
	d1.take_phone()
	await V8Demo._wait(main, 1.8)
	# 3. out the door, run for the stop; Mara waves
	var a := _g(4.0, -0.5)
	var b := _g(-11.0, 1.8)
	print("MOVIE_BEAT bus")
	V8Demo.view(main, Vector3(2.0, 2.4, 9.0), Vector3(-9.0, 1.2, 0.5), 56.0)
	await walk(main, a, b, 3.6)
	d1._mara_tick(p.global_position)
	await V8Demo._wait(main, 1.8)
	d1.ride_up()
	# 4. College Hill: Ione waits ahead, Jules catches up, she walks on
	p.global_position = _g(146.0, -201.0)
	print("MOVIE_BEAT tour")
	V8Demo.view(main, _g(150.0, -191.0, 2.6), _g(139.0, -199.0, 1.2), 56.0)
	await V8Demo._wait(main, 1.0)
	await walk(main, p.global_position, _g(141.5, -198.5), 1.0)
	await V8Demo._wait(main, 1.6)
	var cam := V8Demo.cam_of(main)
	var t := 0.0
	var leg_t := 0.0
	var leg := d1._g_idx
	while d1.step_id() == "tour" and t < 8.0:
		var dt := main.get_process_delta_time()
		if d1._g_idx != leg:
			leg = d1._g_idx
			leg_t = 0.0
		leg_t += dt
		if d1._g_walking and leg_t > 2.5:
			# movie cut: skip the rest of the stroll to the next waypoint
			var tp: Vector2 = DayOne.TOUR_PTS[d1._g_idx]
			d1.guide.position = Vector3(tp.x, TownData.ground_y(tp.x, tp.y), tp.y)
			d1._g_walking = false
			var back: Vector3 = p.global_position - d1.guide.position
			back.y = 0.0
			if back.length() < 0.05:
				back = Vector3(0, 0, 1)
			p.global_position = _g(tp.x + back.normalized().x * 9.0, tp.y + back.normalized().z * 9.0)
			cam.position = p.global_position + Vector3(4.5, 3.0, 6.5)
		var gp: Vector3 = d1.guide.position
		var to := gp - p.global_position
		to.y = 0.0
		if to.length() > 4.0:
			var spd := 3.3 if to.length() > 8.0 else 1.5
			p.model.gait_hint = "jog" if spd > 2.0 else "walk"
			p.global_position += to.normalized() * spd * dt
			p.global_position.y = TownData.ground_y(p.global_position.x, p.global_position.z) + 0.1
			p.model.rotation.y = atan2(to.x, to.z)
			p.model.animate(dt, spd)
		else:
			p.model.animate(dt, 0.0)
		cam.position = cam.position.lerp(p.global_position + Vector3(4.5, 3.0, 6.5), 0.04)
		cam.look_at(gp.lerp(p.global_position, 0.5) + Vector3(0, 1.2, 0), Vector3.UP)
		await main.get_tree().process_frame
		t += dt
	if d1.step_id() == "tour":
		d1._bell()
	await V8Demo._wait(main, 1.0)
	# 5. the first class (shortened talk), first credit
	print("MOVIE_BEAT class")
	main.academy.enter("lab")
	main.academy.time_scale = 0.15
	main.academy.auto_answers = _answers(main)
	p.set_physics_process(true)
	main._player_cam()
	main.academy.attend("python")
	t = 0.0
	while main.academy.in_class != "" and t < 6.0:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	await V8Demo._wait(main, 1.0)
	main.academy.exit_room()
	# 6. Dive Lab Training Room taste
	print("MOVIE_BEAT dive")
	main.academy.enter("dive")
	var dv: Dictionary = main.academy.rooms["dive"]
	p.stand_up(dv["origin"] + dv["rigs"][0] + Vector3(0, 0.1, 0.4))
	main._player_cam()
	await V8Demo._wait(main, 1.0)
	main.dive.auto = true
	main.dive.auto_secs = 3.5
	main.dive.start("training")
	t = 0.0
	while main.dive.active != "" and t < 5.0:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	await V8Demo._wait(main, 1.0)
	main.academy.exit_room()
	# 7. free time: a gull staring contest at Mill Square, then Cedar Ridge
	print("MOVIE_BEAT roam")
	main._set_time(17 * 60 + 30)
	main.clock.min_per_sec = 2.0
	p.set_physics_process(false)
	var gs: Array = main.gulls.gulls
	var g4: Node3D = gs[4]["node"] if gs.size() > 4 else null
	if g4:
		var gp4 := g4.global_position
		p.global_position = gp4 + Vector3(6.0, 0.1, 1.5)
		p.model.rotation.y = atan2(-6.0, -1.5)
		V8Demo.view(main, gp4 + Vector3(2.0, 1.6, 5.5), gp4 + Vector3(3.0, 0.6, 0.5), 50.0)
		await V8Demo._wait(main, 2.4)
	p.global_position = _g(232.0, -10.0)
	V9Demo._fly(main, Vector3(226, 4.0, 10), Vector3(236, 3.0, -4), Vector3(250, 2, -10), Vector3(270, 2, -30), 3.0)
	await V8Demo._wait(main, 2.4)
	# 8. golden hour: the town street goes amber, home to bed, FIRST DAY done
	print("MOVIE_BEAT golden")
	main._set_time(18 * 60 + 29)
	main.clock.min_per_sec = 2.0
	p.global_position = Vector3(30.0, 0.1, -60.0)
	V8Demo.view(main, Vector3(-34.0, 2.6, 0.5), Vector3(18.0, 2.2, -1.0), 58.0)
	await V8Demo._wait(main, 2.4)
	p.global_position = main.world.refs["bed"] + Vector3(0.3, 0.2, 0.9)
	main._set_time(22 * 60 + 40)
	V8Demo.view(main, Vector3(0.4, fy + 2.0, -7.6), main.world.refs["bed"] + Vector3(0, 0.6, 0), 60.0)
	await V8Demo._wait(main, 1.0)
	main.fade_flash()
	d1.on_slept()          # same hook the bed uses (no save written by the clip)
	main._set_time(7 * 60)
	await V8Demo._wait(main, 2.2)
	print("MOVIE_BEAT done")
	main.get_tree().quit()

# ---------------------------------------------------------------- locomotion clip
## -- --movie_v10_loco: the new gaits with real input (renders/v10_locomotion.mp4)
static func _loco_cam(main: Node, cam: Camera3D, side := 5.5) -> void:
	var p: CharacterBody3D = main.player
	var want: Vector3 = p.global_position + Vector3(0.0, 1.25, side)
	cam.position = cam.position.lerp(want, 0.12)
	cam.look_at(p.global_position + Vector3(0, 0.85, 0), Vector3.UP)

static func _hold(main: Node, cam: Camera3D, actions: Array, secs: float) -> void:
	for a in actions:
		Input.action_press(a)
	var t := 0.0
	while t < secs:
		await main.get_tree().process_frame
		_loco_cam(main, cam)
		t += main.get_process_delta_time()
	for a in actions:
		Input.action_release(a)

static func _loco_reset(main: Node, cam: Camera3D, x: float) -> void:
	var p: CharacterBody3D = main.player
	p.stand_up(_g(x, -1.2))
	p.model.rotation.y = PI * 0.5
	p.velocity = Vector3.ZERO
	cam.position = p.global_position + Vector3(0.0, 1.25, 5.5)
	await _hold(main, cam, [], 0.4)

static func movie_loco(main: Node) -> void:
	fresh(main)
	main.day_one.demo_hidden = true
	main.day_one.marker_on = false
	main.day_one.beacon.visible = false
	main._set_time(10 * 60)
	main.clock.paused = true
	var p: CharacterBody3D = main.player
	p.set_physics_process(true)
	p.yaw = 0.0
	var cam := V8Demo.cam_of(main)
	cam.fov = 50.0
	cam.current = true
	await _loco_reset(main, cam, -40.0)
	main.toast("WALK — brisk by default (1.5 m/s, clip x1.0)")
	await _hold(main, cam, [], 0.8)
	await _hold(main, cam, ["move_right"], 3.2)
	await _hold(main, cam, [], 1.2)                      # walk_stop
	main.toast("TURN IN PLACE — turn_l90 / pivot_180, finished in code")
	await _hold(main, cam, ["move_back"], 0.5)            # face the camera: 90° turn
	await _hold(main, cam, [], 0.8)
	await _hold(main, cam, ["move_forward"], 0.5)         # about-face: pivot_180
	await _hold(main, cam, [], 0.8)
	await _loco_reset(main, cam, -40.0)
	main.toast("JOG — hold Shift (3.3 m/s)")
	await _hold(main, cam, [], 0.6)
	await _hold(main, cam, ["move_right", "run"], 3.4)
	await _hold(main, cam, [], 1.2)
	await _loco_reset(main, cam, -44.0)
	main.toast("SPRINT — tap Shift, then hold (5.2 m/s) · let go = skid")
	await _hold(main, cam, [], 0.6)
	await _hold(main, cam, ["run"], 0.08)
	await _hold(main, cam, [], 0.1)
	await _hold(main, cam, ["move_right", "run"], 3.6)
	await _hold(main, cam, [], 1.8)                      # run_stop skid
	await _loco_reset(main, cam, -40.0)
	main.toast("JUMP — take-off, air, land")
	Input.action_press("move_right")
	await _hold(main, cam, [], 0.6)
	await _hold(main, cam, ["jump"], 0.05)
	await _hold(main, cam, [], 1.4)
	Input.action_release("move_right")
	await _hold(main, cam, [], 0.8)
	p.model.rotation.y = 0.0
	main.toast("POINT & LAUGH — the laugh clip")
	p.model.play_gesture("Point & Laugh")
	await _hold(main, cam, [], 3.0)
	p.model.stop_shot()
	p.model.gesture_name = ""
	main.toast("IDLE — a yawn after 8–15 s standing still")
	p.model._idle_t = p.model._fidget_at - 0.4
	await _hold(main, cam, [], 4.0)
	main.get_tree().quit()


# ---------------------------------------------------------------- cutscene shots
## -- --shots_v10_cutscene [--shots_base=280]: the Moving Day opener, one frame per panel beat
static func shots_cutscene(main: Node) -> void:
	var cnt := [int(V8Demo._arg("--shots_base=", "280"))]
	GameState.delete_save()
	main.hud_clock.get_parent().visible = false
	var cs: CutscenePlayer = main.cutscenes
	cs.auto = false
	var done := [false]
	cs.finished.connect(func(_c: int) -> void: done[0] = true)
	cs.play("moving_day")
	await V8Demo._wait(main, 2.5)
	cs._next = true
	await V8Demo._wait(main, 1.5)
	await _save(main, cnt, "cutscene_p1_arrival")
	for i in 7:
		cs._next = true
		await V8Demo._wait(main, 0.3)
	await V8Demo._wait(main, 1.4)
	cs._next = true
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "cutscene_p6_couch_jam")
	for i in 3:
		cs._next = true
		await V8Demo._wait(main, 0.3)
	await V8Demo._wait(main, 1.0)
	for i in 3:
		cs._next = true
		await V8Demo._wait(main, 0.4)
	await V8Demo._wait(main, 2.0)
	await _save(main, cnt, "cutscene_p8_choice")
	cs._pick(0)
	await V8Demo._wait(main, 1.0)
	main.get_tree().quit()
