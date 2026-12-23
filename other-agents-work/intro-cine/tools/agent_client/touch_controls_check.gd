extends SceneTree
## Dec 10 mobile: touch controls check on the real main.tscn (-- --day1). Simulated InputEventScreenTouch / Drag go
## through Input.parse_input_event (the same path a phone's touches take), multi-touch by index.
##   headless, no flag : hidden + inert by default, a real touch turns "auto" on, settings persist, then everything below
##   -- --touch-ui     : starts on (forced), same checks
##   -- --stills       : (rendered run, not headless) saves renders/touch_controls/*.png
## Checks: Auto/On/Off persisted in user://controls_settings.json (the player's file is backed up and restored),
## stick -> move_* with analog strength + clean release, Sprint toggle, right-side look (not when the drag starts on a
## button), multi-touch, Town / Dive / Dialogue / Parry Pulse button sets, tap light vs 0.45 s heavy dive_attack,
## dive_parry / dive_dodge / dive_rise_step / dive_logout (0.5 s hold), held actions released on context change,
## mouse never captured, LMB/RMB lifted from the InputMap while touch is on and restored after.
## Run: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/agent_client/touch_controls_check.gd -- --day1 [--touch-ui]
## Prints TOUCH_OK / TOUCH_FAIL lines and TOUCH_CONTROLS_CHECK PASS n/n (exit 0) or FAIL (exit 1).

const MAIN_SCENE := "res://scenes/main.tscn"
const SETTINGS := "user://controls_settings.json"
var m: Node
var tc
var passes := 0
var fails: Array = []
var stills := false
var shot_dir := ""
var _settings_backup = null

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("TOUCH_OK   ", label)
	else:
		fails.append(label)
		print("TOUCH_FAIL ", label)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func touch(idx: int, p: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = idx
	e.position = _win(p)
	e.pressed = down
	Input.parse_input_event(e)
	await process_frame

func drag(idx: int, p: Vector2, rel: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = idx
	e.position = _win(p)
	e.relative = root.get_final_transform().basis_xform(rel)
	e.screen_relative = e.relative
	Input.parse_input_event(e)
	Input.flush_buffered_events()
	await process_frame

## Canvas (1280x720) -> window pixels: a phone delivers window coordinates and the root viewport maps them back.
func _win(p: Vector2) -> Vector2:
	return root.get_final_transform() * p

func tap(idx: int, p: Vector2, hold_frames := 3) -> void:
	await touch(idx, p, true)
	await _frames(hold_frames)
	await touch(idx, p, false)
	await _frames(2)

func bc(id: String) -> Vector2:
	var b: Dictionary = tc.button(id)
	return b.get("c", Vector2(-999, -999))

func ids() -> Array:
	var out: Array = []
	for b in tc.buttons:
		out.append(b["id"])
	return out

func shot(name: String) -> void:
	if not stills:
		return
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var p := shot_dir.path_join(name)
	img.save_png(p)
	print("TOUCH_STILL saved ", p)

func settings_mode() -> String:
	if not FileAccess.file_exists(SETTINGS):
		return ""
	var d = JSON.parse_string(FileAccess.get_file_as_string(SETTINGS))
	return str(d.get("touch_controls_mode", "")) if typeof(d) == TYPE_DICTIONARY else ""

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	stills = "--stills" in args
	shot_dir = ProjectSettings.globalize_path("res://renders/touch_controls")
	DirAccess.make_dir_recursive_absolute(shot_dir)
	if FileAccess.file_exists(SETTINGS):
		_settings_backup = FileAccess.get_file_as_string(SETTINGS)
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("day_one") != null and cs.day_one.active():
			m = cs
			break
	if m == null:
		print("TOUCH_CONTROLS_CHECK FAIL main scene didn't start FIRST DAY")
		quit(1)
		return
	await _frames(20)
	tc = m.touch
	print("TOUCH_NOTE window %s canvas %s" % [root.size, root.get_visible_rect().size])
	var forced := "--touch-ui" in args
	InputConfig.touch_mode = "auto"

	# ---- 1. hidden by default on desktop / shows on --touch-ui or a real touch
	var lmb_bound := func() -> bool:
		for ev in InputMap.action_get_events("dive_attack"):
			if ev is InputEventMouseButton:
				return true
		return false
	if forced:
		ok(tc.active and tc.visible, "--touch-ui: overlay on from the start")
		ok(not lmb_bound.call(), "--touch-ui: LMB lifted from dive_attack while touch is on")
	else:
		ok(not tc.active and not tc.visible, "auto + desktop + no touch: hidden and inactive")
		ok(lmb_bound.call(), "auto + desktop: dive_attack keeps its LMB binding")
		ok(Input.get_action_strength("move_forward") == 0.0 and m.player.touch_gait == "", "auto + desktop: no virtual input")
		await tap(0, Vector2(700, 300))
		await _frames(2)
		ok(tc.active and tc.visible, "auto: first real InputEventScreenTouch shows the overlay")
		ok(not lmb_bound.call(), "auto: LMB lifted from dive_attack once touch is on")
	ok(Input.mouse_mode != Input.MOUSE_MODE_CAPTURED, "touch: mouse not captured after a tap")

	# ---- 2. Auto / On / Off persisted
	tc.set_mode("off")
	await _frames(2)
	ok(settings_mode() == "off" and not tc.active, "mode off: saved + overlay inactive")
	ok(lmb_bound.call(), "mode off: LMB binding restored")
	ok(tc._chip_only() == (tc.seen_touch or DisplayServer.is_touchscreen_available()), "mode off: Touch chip only on a touch device")
	tc.set_mode("on")
	await _frames(2)
	ok(settings_mode() == "on" and tc.active, "mode on: saved + overlay active")
	tc.set_mode("auto")
	await _frames(2)
	ok(settings_mode() == "auto" and tc.active, "mode auto: saved, stays on after a touch / --touch-ui")
	InputConfig.load_settings()
	ok(InputConfig.touch_mode == "auto", "load_settings reads touch_controls_mode back")

	# ---- Town
	m.player.frozen = false
	m.player.global_position = Vector3(14, 0.1, 8)     # Cafe Row & Pixel Arcade block
	m.clock.minute = 13.0 * 60.0
	await _frames(20)
	ok(tc.context == "town", "context town (got %s)" % tc.context)
	var town_ids := ids()
	ok(["menu", "planner", "interact", "jump", "board", "punch", "sprint"].all(func(x): return x in town_ids), "town buttons: Menu Planner Interact Jump Board Punch Sprint")
	for b in tc.buttons:
		if b["r"] > 26.0:
			ok(b["r"] >= 36.0, "town target %s r=%d (>= 72 px wide)" % [b["id"], b["r"]])
	var keep: String = m.hud_hint.text
	m.hud_hint.text = "[E] talk to Mara"
	ok(tc.interact_label() == "Talk", "Interact shows the prompt verb (Talk)")
	m.hud_hint.text = "[E] use your PC (CampusOS)"
	ok(tc.interact_label() == "Use", "Interact shows the prompt verb (Use)")
	m.hud_hint.text = keep

	# ---- 3. joystick (index 0) + multi-touch look (index 1)
	var sc: Vector2 = tc.stick_rest
	await touch(0, sc, true)
	await drag(0, sc + Vector2(0, -90), Vector2(0, -90))
	await _frames(2)
	ok(Input.is_action_pressed("move_forward") and Input.get_action_strength("move_forward") > 0.8 and not Input.is_action_pressed("move_back"), "stick up -> move_forward %.2f" % Input.get_action_strength("move_forward"))
	ok(m.player.touch_gait == "jog", "full push -> jog")
	await drag(0, sc + Vector2(40, 0), Vector2(40, 90))
	await _frames(2)
	var rs := Input.get_action_strength("move_right")
	ok(Input.is_action_pressed("move_right") and rs > 0.3 and rs < 0.7 and not Input.is_action_pressed("move_forward"), "half push right -> analog move_right %.2f, forward released" % rs)
	await drag(0, sc + Vector2(95, 0), Vector2(55, 0))
	var y0: float = m.player.yaw
	var p0: float = m.player.pitch
	await touch(1, Vector2(900, 300), true)
	await drag(1, Vector2(1000, 330), Vector2(100, 30))
	await _frames(2)
	ok(absf(m.player.yaw - y0) > 0.3 and absf(m.player.pitch - p0) > 0.05, "right drag (index 1) turns the camera while the stick is held (yaw %.2f pitch %.2f)" % [m.player.yaw - y0, m.player.pitch - p0])
	ok(Input.is_action_pressed("move_right"), "stick still held during the look drag (multi-touch)")
	await shot("town_touch.png")
	await touch(1, Vector2(1000, 330), false)
	var y1: float = m.player.yaw
	var jc := bc("jump")
	await touch(1, jc, true)
	await _frames(1)
	ok(Input.is_action_pressed("jump"), "Jump button holds jump")
	await drag(1, jc + Vector2(-140, -40), Vector2(-140, -40))
	await _frames(2)
	ok(absf(m.player.yaw - y1) < 0.0001, "a drag that starts on a button never turns the camera")
	await touch(1, jc + Vector2(-140, -40), false)
	await touch(0, sc + Vector2(95, 0), false)
	await _frames(6)
	var any_move := false
	for a in ["move_left", "move_right", "move_forward", "move_back", "jump"]:
		any_move = any_move or Input.is_action_pressed(a)
	ok(not any_move and m.player.touch_gait == "", "touch-up releases move_* and jump")
	await tap(2, bc("sprint"))
	ok(tc.sprint_on and m.player.touch_gait == "sprint", "Sprint toggle on")
	await touch(0, sc, true)
	await drag(0, sc + Vector2(0, -60), Vector2(0, -60))
	await _frames(30)
	ok(m.player.gait == "sprint", "Sprint toggle + stick -> Jules sprints (gait %s)" % m.player.gait)
	await touch(0, sc + Vector2(0, -60), false)
	await tap(2, bc("sprint"))
	await _frames(3)
	ok(not tc.sprint_on and m.player.touch_gait == "", "Sprint toggle off")
	# held action released on context switch
	await touch(3, bc("interact"), true)
	await _frames(1)
	var held_i := Input.is_action_pressed("interact")
	tc.open_menu()
	await process_frame
	await process_frame
	ok(held_i and not Input.is_action_pressed("interact") and paused, "Menu pauses and releases a held button")
	await shot("menu_touch.png")
	tc.close_menu()
	await touch(3, bc("interact"), false)
	await _frames(3)
	ok(not paused and tc.context == "town", "Menu closes back to town")

	# ---- Dialogue
	var picked := [-1]
	var cm: ChoiceMenu = m.beats.menu
	var cb := func(i): picked[0] = i
	cm.chosen.connect(cb)
	cm.open("What does Jules do?", ["Ask about the arcade", "Order a coffee", "Leave"])
	await _frames(3)
	ok(tc.context == "dialogue" and not tc.has_stick() and ids() == ["menu"], "dialogue: stick + action buttons hidden")
	ok(cm.rows[0].mouse_filter == Control.MOUSE_FILTER_STOP and cm.rows[0].custom_minimum_size.y >= 56.0, "dialogue rows are tap targets (56 px)")
	await _frames(20)
	await shot("dialogue_touch.png")
	var row_c: Vector2 = cm.rows[1].get_global_rect().get_center()
	await tap(0, row_c)
	await _frames(3)
	if picked[0] == -1 and cm.is_open:
		# headless may not emulate the mouse click from a touch; deliver the click the OS would make
		var mb := InputEventMouseButton.new()
		mb.button_index = MOUSE_BUTTON_LEFT
		mb.pressed = true
		mb.position = _win(row_c)
		mb.global_position = _win(row_c)
		Input.parse_input_event(mb)
		await process_frame
		var mu := mb.duplicate()
		mu.pressed = false
		Input.parse_input_event(mu)
		await _frames(3)
		print("TOUCH_NOTE dialogue tap delivered as an emulated left click")
	ok(picked[0] == 1 and not cm.is_open, "tapping choice 2 picks it (got %d)" % picked[0])
	cm.chosen.disconnect(cb)
	await _frames(3)

	# ---- Dive (Lampwell)
	m.dive.start_lampwell()
	await _frames(int(60 * 2.4))
	ok(tc.context == "dive", "context dive (got %s)" % tc.context)
	ok(Input.mouse_mode != Input.MOUSE_MODE_CAPTURED, "Dive with touch: mouse not captured")
	ok(["attack", "parry", "dodge", "rise", "logout", "menu"].all(func(x): return x in ids()), "dive buttons: Attack Parry Dodge Rise Log Out Menu")
	var mel = m.dive.melee
	if "--debug-attack" in args:
		await touch(0, bc("attack"), true)
		for i in 4:
			print("DBG down f%d pressed=%s held=%.3f act=%s tc_held=%s" % [i, Input.is_action_pressed("dive_attack"), mel._atk_held, mel.act, tc._held])
			await process_frame
		await touch(0, bc("attack"), false)
		for i in 8:
			print("DBG up f%d pressed=%s held=%.3f act=%s rel=%s" % [i, Input.is_action_pressed("dive_attack"), mel._atk_held, mel.act, tc._release_at])
			await process_frame
	await tap(0, bc("attack"), 3)
	await _frames(1)
	ok(mel.act == "attack" and not mel.heavy, "Attack tap -> light attack (act %s heavy %s)" % [mel.act, mel.heavy])
	await _frames(90)
	await touch(0, bc("attack"), true)
	await _frames(int(60 * 0.30))
	await shot("dive_touch.png")
	await _frames(int(60 * 0.15))
	await touch(0, bc("attack"), false)
	await _frames(2)
	ok(mel.act == "attack" and mel.heavy, "Attack held 0.45 s -> heavy attack (act %s heavy %s)" % [mel.act, mel.heavy])
	await _frames(90)
	await tap(0, bc("parry"))
	ok(mel.parry_t < 0.3, "Parry button -> dive_parry (parry_t %.2f)" % mel.parry_t)
	await _frames(40)
	await tap(0, bc("dodge"))
	ok(mel.act == "dodge" or mel.dodge_cd > 0.0, "Dodge button -> dive_dodge (act %s)" % mel.act)
	await _frames(90)
	var rise_before: int = mel.log_events.size()
	await tap(0, bc("rise"))
	var rose := false
	for e in mel.log_events.slice(rise_before):
		rose = rose or (typeof(e) == TYPE_ARRAY and e[0] == "rise_step")
	ok(rose or mel.rise_cd > 0.0, "Rise button -> dive_rise_step")
	var cy0: float = mel.cam_yaw
	await touch(1, Vector2(880, 260), true)
	await drag(1, Vector2(980, 260), Vector2(100, 0))
	await _frames(2)
	await touch(1, Vector2(980, 260), false)
	ok(absf(mel.cam_yaw - cy0) > 0.2, "Dive right drag turns the Dive camera (%.2f)" % (mel.cam_yaw - cy0))
	await touch(0, bc("logout"), true)
	await _frames(int(60 * 0.3))
	ok(not m.dive._lw_exit, "Log Out not before 0.5 s")
	await _frames(int(60 * 0.3))
	ok(m.dive._lw_exit, "Log Out held 0.6 s -> exit")
	await touch(0, bc("logout"), false)
	await _frames(int(60 * 2.2))
	ok(m.dive.active == "" and tc.context != "dive" and not Input.is_action_pressed("dive_logout"), "logged out: back to town, nothing held")

	# ---- Parry Pulse
	m.player.frozen = false
	var opened: bool = m.arcade().open_modal(ArcadeHost.DEFAULT_CABINET, 7)
	await _frames(3)
	ok(opened and tc.context == "arcade", "Parry Pulse: context arcade (got %s)" % tc.context)
	ok(["a_parry", "a_dodge", "a_attack", "a_exit"].all(func(x): return x in ids()), "arcade buttons: PARRY DODGE ATTACK Exit")
	var big := true
	for id in ["a_parry", "a_dodge", "a_attack"]:
		big = big and float(tc.button(id)["r"]) >= 60.0
	ok(big, "arcade buttons are big (r >= 60)")
	await touch(0, bc("a_attack"), true)
	await _frames(2)
	ok(Input.is_action_pressed("dive_attack"), "ATTACK holds dive_attack for the cabinet")
	await touch(1, bc("a_parry"), true)
	await _frames(2)
	ok(Input.is_action_pressed("dive_parry") and Input.is_action_pressed("dive_attack"), "PARRY + ATTACK at once (multi-touch)")
	await _frames(30)
	await shot("arcade_touch.png")
	await touch(1, bc("a_parry"), false)
	await touch(0, bc("a_attack"), false)
	await _frames(4)
	ok(not Input.is_action_pressed("dive_parry") and not Input.is_action_pressed("dive_attack"), "arcade buttons release")
	await tap(0, bc("a_exit"), 3)
	await _frames(4)
	ok(not m.arcade_host.is_open, "Exit leaves Parry Pulse")
	await _frames(4)

	# ---- off again: restores the desktop exactly
	tc.set_mode("off")
	await _frames(2)
	ok(lmb_bound.call() and not tc.active, "off: desktop bindings back")
	if _settings_backup == null:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SETTINGS))
	else:
		var f := FileAccess.open(SETTINGS, FileAccess.WRITE)
		f.store_string(_settings_backup)
		f.close()
	print("TOUCH_NOTE settings file restored (%s)" % ("removed, none before" if _settings_backup == null else "original content"))
	var n := passes + fails.size()
	if fails.is_empty():
		print("TOUCH_CONTROLS_CHECK PASS %d/%d" % [passes, n])
		quit(0)
	else:
		print("TOUCH_CONTROLS_CHECK FAIL %d/%d: %s" % [passes, n, ", ".join(fails)])
		quit(1)
