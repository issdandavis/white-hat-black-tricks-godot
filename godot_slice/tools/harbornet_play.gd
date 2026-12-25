extends SceneTree
## Run with --fixed-fps 15 -s res://tools/harbornet_play.gd -- --day1 --default-input
## --capture adds rendered frames under user://club-capture in a graphical session.
var capture := false
var frame_id := 0
var checks := 0
var failed := 0
var m: Node
var menu: PauseMenu
var keys := {}

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, what: String) -> void:
	if ok:
		checks += 1
	else:
		print("PLAY_FAIL ", what)
		failed += 1

func frames(n: int) -> void:
	for i in n:
		await process_frame
		if capture:
			await RenderingServer.frame_post_draw
			var path := "user://club-capture/f%04d.png" % frame_id
			if root.get_texture().get_image().save_png(path) != OK:
				quit(1)
				return
		frame_id += 1

func key(code: Key, down: bool) -> void:
	if keys.get(code, false) == down:
		return
	keys[code] = down
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.physical_keycode = code
	ev.pressed = down
	Input.parse_input_event(ev)

func tap(code: Key) -> void:
	key(code, true)
	await frames(1)
	key(code, false)
	await frames(2)

func click(caption: String) -> void:
	for btn in menu.find_children("*", "Button", true, false):
		if btn.is_visible_in_tree() and btn.text == caption:
			btn.grab_focus()
			await frames(2)
			print("CLICK ", frame_id, " ", caption)
			await tap(KEY_ENTER)
			return
	check(false, "missing button " + caption)

func hold(name: String, count: int) -> void:
	print("SHOT ", name, " ", frame_id)
	if capture:
		await frames(count)

func _run() -> void:
	GameState.save_path = "user://club-test-%d.json" % Time.get_ticks_usec()
	change_scene_to_file("res://scenes/main.tscn")
	await frames(9)
	m = current_scene
	menu = m.touch.menu_root
	# Start at College Hill with a hungry student, then use game inputs.
	m.player.stand_up(Vector3(38, 6.15, -159))
	m.player.yaw = 0.0
	m.player.pitch = -0.12
	m.clock.minute = 1060
	m.clock.apply()
	m.place_npcs()
	m.clear_toasts()
	Needs.set_need(m.state, "hunger", 8)
	m.day_one.demo_hidden = true
	await frames(9)
	capture = "--capture" in OS.get_cmdline_user_args() and DisplayServer.get_name() != "headless"
	if capture:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://club-capture"))
	frame_id = 0
	var start: Vector3 = m.player.position
	key(KEY_W, true)
	key(KEY_SHIFT, true)
	await frames(40)
	key(KEY_W, false)
	key(KEY_SHIFT, false)
	await frames(5)
	print("WALK ", start, " ", m.player.position)
	check(start.distance_to(m.player.position) > 3, "Jules moved")
	await tap(KEY_ESCAPE)
	check(paused and menu.visible and menu.page == "Today", "opened Today")
	check(menu.rows.find_children("*", "Label", true, false).any(func(l): return l.text.contains("Bakery")), "budget hint")
	var frozen: Vector3 = m.player.position
	var clock: float = m.clock.minute
	var original := root.get_camera_3d()
	await hold("today", 35)
	await click("HarborNet")
	await hold("feed", 40)
	await click("Motor Club")
	check(menu.web.site == 2 and menu.web.run == null, "locked club")
	await hold("lock", 18)
	await click("Gates offline    /    Open relay")
	await hold("puzzle", 27)
	await click("A   +   B")
	await hold("first", 6)
	await click("B   +   C")
	await hold("second", 6)
	await click("C")
	await hold("third", 6)
	await click("C")
	check(bool(m.state.flags.get("club_relay", false)) and m.club_quad.line.text == "GATES ONLINE", "relay solved")
	await hold("online", 25)
	await click("Enter Motor Club")
	await hold("club", 29)
	await click("Start practice run")
	var race = menu.web.run
	if race == null:
		print("PLAY_FAIL no car")
		quit(1)
		return
	check(root.get_camera_3d() == race.cam and not menu.visible, "chase camera")
	await hold("drive", 14)
	var car: Vehicle = race.car
	for i in 230:
		if race.next == 4:
			break
		var x := car.pos2.x
		var angle := car.fwd2.angle()
		var turn := x >= 36.4 and angle < 1.40
		key(KEY_D, turn)
		key(KEY_W, x < 23 or angle > 1.38 or car.speed < 8.5)
		key(KEY_S, x >= 23 and angle < 1.38 and car.speed > 9.2)
		if i % 5 == 0:
			print("DRIVE ", i, " ", car.pos2, " %.2f %.2f " % [angle,car.speed], race.next)
		await frames(1)
	for k in [KEY_W, KEY_D, KEY_S]:
		key(k, false)
	check(race.next == 4 and m.state.flags.has("club_best"), "all gates")
	print("FINISH ", frame_id, " ", race.elapsed)
	await hold("result", 26)
	await tap(KEY_ESCAPE)
	check(paused and menu.visible and menu.web.run == null, "return to club")
	check(root.get_camera_3d() == original and m.player.visible, "camera restored")
	check(m.player.position == frozen and m.clock.minute == clock, "Jules and time preserved")
	check(not PlayerDriver.licensed(m.state), "no road licence granted")
	await hold("record", 22)
	if not capture:
		# Repeat the run and intentionally overshoot the turn before retrying.
		var previous_best: float = m.state.flags.get("club_best", 0)
		await click("Start practice run")
		race = menu.web.run
		if race == null:
			print("PLAY_FAIL cannot restart")
			quit(1)
			return
		key(KEY_W, true)
		await frames(90)
		key(KEY_W, false)
		check(race.next == 2 and race.message.begins_with("Curb hit"), "missed the corner and reset")
		await tap(KEY_R)
		check(race.next == 0 and race.elapsed == 0 and race.car.speed == 0, "restart resets car")
		key(KEY_S, true)
		await frames(6)
		key(KEY_S, false)
		check(race.car.speed < 0 and race.car.pos2.x < -42, "reverse")
		key(KEY_SPACE, true)
		await frames(7)
		key(KEY_SPACE, false)
		check(race.car.speed == 0, "handbrake")
		await tap(KEY_ESCAPE)
		check(m.state.flags.get("club_best", 0) == previous_best and menu.visible, "cancel preserves record")
	await click("Today")
	await hold("notice", 30)
	await tap(KEY_ESCAPE)
	check(not paused and not menu.visible, "resume")
	check(m.club_quad.line.text.begins_with("JULES"), "campus board updates")
	key(KEY_W, true)
	await frames(21)
	key(KEY_W, false)
	await hold("quad", 34)
	capture = false
	m.terminal.open()
	m.terminal.input.text = "net"
	await tap(KEY_ENTER)
	check(paused and not m.terminal.is_open and menu.visible and menu.page == "HarborNet", "PC links to HarborNet")
	await tap(KEY_ESCAPE)
	check(not paused and not m.player.frozen, "leave terminal browser")
	check(m.state.save(m.clock, m.player.position, m.player.yaw), "save")
	var restored := GameState.new()
	restored.load_save()
	check(restored.flags.get("club_relay", false) and float(restored.flags.get("club_best",0)) > 0, "load relay and best")
	GameState.delete_save()
	GameState.save_path = GameState.SAVE_PATH
	var builder: WeakRef = weakref(m.town)
	var art: WeakRef = weakref(m.town.art)
	unload_current_scene()
	# The audio mixer uses wall time even when test frames advance instantly.
	for i in 12:
		OS.delay_msec(12)
		await process_frame
	await frames(5)
	check(builder.get_ref() == null and art.get_ref() == null, "town and art released")
	print("HARBORNET ", "PASS" if not failed else "FAIL", " ", checks, "/", failed + checks)
	quit(1 if failed else 0)
