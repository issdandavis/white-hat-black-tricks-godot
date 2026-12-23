class_name Day2Shots
extends RefCounted
## Day 2 stills + a short Lampwell clip for renders/day2/ (no save is written).
##   xvfb-run ... godot --path . --resolution 1280x720 res://scenes/main.tscn -- --shots_day2 [--day2_clip]
## Writes <repo>/renders/day2/NN_*.png; with --day2_clip also frames/ (ffmpeg -> dive_clip.mp4, see tools/day2/render_day2.sh).

static func out_dir() -> String:
	var d := ProjectSettings.globalize_path("res://").path_join("../renders/day2").simplify_path()
	DirAccess.make_dir_recursive_absolute(d)
	return d

static func _frames(main: Node, n: int) -> void:
	for i in n:
		await main.get_tree().process_frame

static func _snap(main: Node, name: String) -> void:
	await RenderingServer.frame_post_draw
	var p := out_dir().path_join(name + ".png")
	main.get_viewport().get_texture().get_image().save_png(p)
	print("DAY2_SHOT ", p)

static func _g(p: Vector3, up := 0.0) -> Vector3:
	return Vector3(p.x, TownData.ground_y(p.x, p.z) + up, p.z)

static func _face(main: Node, at: Vector3) -> void:
	var pp: Vector3 = main.player.global_position
	main.player.model.rotation.y = atan2(at.x - pp.x, at.z - pp.z)

static func run(main: Node) -> void:
	var clip := V8Demo._has("--day2_clip")
	var st: GameState = main.state
	main.clock.paused = true
	await _frames(main, 30)
	var d2: DayTwo = main.day_two
	d2.agent_start_after_day1()
	main.clock.paused = true
	# MATH 98 passed (the class itself is covered by play_day2 + the smoke)
	main.academy.award(1, "MATH 98", "class:%d:math98" % main.clock.day)
	(st.flags["classes_done"] as Array).append("%d:math98" % main.clock.day)
	Meters.deed(st, "math98_pass", 0, -1, "You showed up and did the math.")
	Meters.add_time(st, "Class", 50.0)
	Meters.saw(st, "Prof. Izack Thorne", "MATH 98. Rise over run, 2 of 2.")
	d2.advance()
	main.player.set_physics_process(false)
	# 01: the ID on the path
	main._set_time(11.0 * 60.0 + 10.0)
	main.clock.paused = true
	var idp: Vector3 = d2.id_prop.global_position
	main.player.stand_up(_g(idp + Vector3(-1.1, 0, 0.9), 0.1))
	_face(main, idp)
	d2.tick(0.016)
	V8Demo.view(main, _g(idp + Vector3(-3.6, 0, 3.4), 1.9), _g(idp + Vector3(0.0, 0, -0.6), 0.5), 55.0)
	await _frames(main, 40)
	d2.pick_up()
	await _frames(main, 30)
	await _snap(main, "01_wren_id_found")
	main.beats.menu.pick(0)
	await _frames(main, 10)
	# 02: handing it back to Wren* on the quad bench
	main._set_time(13.0 * 60.0 + 40.0)
	main.clock.paused = true
	await _frames(main, 20)
	var w := d2.wren_walker()
	if w:
		var wp: Vector3 = w.global_position
		var side := Vector3(1.2, 0, 0.6)
		main.player.stand_up(_g(wp + side, 0.1))
		_face(main, wp)
		var mid: Vector3 = (wp + main.player.global_position) * 0.5
		V8Demo.view(main, _g(mid + Vector3(2.6, 0, 3.2), 1.7), _g(mid, 1.1), 50.0)
		d2.give_back(true)
		await _frames(main, 45)
		await _snap(main, "02_wren_returned")
	else:
		print("DAY2_SHOT_WARN no Wren walker visible at 13:40")
		d2.give_back(false)
	# 03-05: Lampwell Threshold (Bram's supervised floor, 17:30)
	main._set_time(17.0 * 60.0 + 30.0)
	main.academy.enter("dive")
	main.dive.start_lampwell()
	var m: DiveMelee = main.dive.melee
	m.auto = true
	await _frames(main, 20)
	var fdir := out_dir().path_join("frames")
	if clip:
		DirAccess.make_dir_recursive_absolute(fdir)
	var k := 0
	var got_tell := false
	var got_ring := false
	var got_deres := false
	for i in 1500:
		await main.get_tree().process_frame
		if clip and i % 2 == 0:
			await RenderingServer.frame_post_draw
			main.get_viewport().get_texture().get_image().save_jpg(fdir.path_join("f%05d.jpg" % k), 0.9)
			k += 1
		if not got_tell:
			for e in m.live_enemies():
				var de := e as DiveEnemy
				if de.state == "tell" and de.tell_left() < 0.2:
					got_tell = true
					await _snap(main, "03_dive_tell_parry")
					break
		if not got_deres and m.bits.size() > 0:
			got_deres = true
			await _frames(main, 4)
			await _snap(main, "04_dive_deres")
		# after the first colonnade, jump the clip to The Ring (the Seneschal)
		if m.wave >= 1 and m.wave < 3 and not got_ring:
			m._clear_enemies()
			m.wave = 2
			m._next_wave()
			m.pos = DiveMelee.WAVES[3]["at"] + Vector3(0, 0, -5)
		if m.wave == 3 and not got_ring:
			for e in m.live_enemies():
				var de := e as DiveEnemy
				if de.kind == "seneschal" and de.state in ["tell", "strike"]:
					got_ring = true
					await _snap(main, "05_dive_seneschal")
					break
		if got_ring and (i > 900 or not clip):   # stills only: stop once the Ring shot is in
			break
	print("DAY2_CLIP_FRAMES ", k, " tell ", got_tell, " deres ", got_deres, " ring ", got_ring)
	main.dive._finish_lampwell("shots")
	# 06: the night summary card
	main._set_time(21.0 * 60.0 + 5.0)
	main.clock.paused = true
	d2.on_slept()
	Meters.close_day(st, main.clock.minute)
	var data := DaySummary.collect(st, main.clock.minute, main.clock.day)
	main.day_summary.open_card(data)
	await _frames(main, 20)
	await _snap(main, "06_summary_card")
	print("DAY2_SHOTS_DONE ", out_dir())
	main.get_tree().quit()
