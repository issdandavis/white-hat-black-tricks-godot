extends SceneTree
## Dec 9 controls check: Lampwell sword input goes through the InputMap (keyboard, mouse, gamepad),
## a busy press is buffered 0.15 s, and attack held 0.40 s then released is a heavy.
##   godot --headless --path . -s res://tools/agent_client/sword_input_check.gd
var main: Node
var fails := 0

func _ok(c: bool, what: String) -> void:
	print(("PASS " if c else "FAIL ") + what)
	if not c:
		fails += 1

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _secs(s: float) -> void:
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()

func _key(k: Key, down: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = down
	Input.parse_input_event(e)

func _btn(b: JoyButton, down: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = down
	Input.parse_input_event(e)

func _mouse(b: MouseButton, down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = b
	e.pressed = down
	Input.parse_input_event(e)

func _free(m) -> void:
	var t := 0.0
	while m.act != "free" and t < 3.0:
		await process_frame
		t += root.get_process_delta_time()

func _initialize() -> void:
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	await _frames(30)
	main.academy.enter("dive")
	main.dive.start_lampwell()
	var m = main.dive.melee
	await _secs(2.4)
	_ok(m.active and m.act == "free", "Lampwell active, free (act=%s)" % m.act)
	m._clear_enemies()
	m.auto = false
	# tap = light, on release
	_key(KEY_F, true); await _frames(3); _key(KEY_F, false); await _frames(2)
	_ok(m.act == "attack" and not m.heavy, "F tap -> light (act=%s heavy=%s)" % [m.act, m.heavy])
	await _free(m)
	# hold 0.45 s, release = heavy
	_mouse(MOUSE_BUTTON_LEFT, true); await _frames(2)
	await _secs(0.43); _mouse(MOUSE_BUTTON_LEFT, false); await _frames(2)
	_ok(m.act == "attack" and m.heavy, "LMB hold 0.45 s + release -> heavy (heavy=%s)" % m.heavy)
	await _free(m)
	# Shift + click stays a heavy, at once
	_key(KEY_SHIFT, true); await _frames(1); _mouse(MOUSE_BUTTON_LEFT, true); await _frames(2)
	_ok(m.act == "attack" and m.heavy, "Shift+LMB -> heavy on press")
	_mouse(MOUSE_BUTTON_LEFT, false); _key(KEY_SHIFT, false)
	await _free(m)
	# gamepad: X tap = light, LB = parry, A = dodge
	_btn(JOY_BUTTON_X, true); await _frames(2); _btn(JOY_BUTTON_X, false); await _frames(2)
	_ok(m.act == "attack" and not m.heavy, "pad X tap -> light")
	await _free(m)
	await _secs(0.4)
	var p0: float = m.parry_t
	_btn(JOY_BUTTON_LEFT_SHOULDER, true); await _frames(2); _btn(JOY_BUTTON_LEFT_SHOULDER, false)
	_ok(m.parry_t < 0.2 and m.parry_cd > 0.0, "pad LB -> parry (parry_t %.2f -> %.2f)" % [p0, m.parry_t])
	await _secs(0.5)
	_btn(JOY_BUTTON_A, true); await _frames(2); _btn(JOY_BUTTON_A, false)
	_ok(m.act == "dodge", "pad A -> dodge (act=%s)" % m.act)
	await _free(m)
	# buffer: dodge pressed 0.10 s before the dodge cooldown ends still fires; 0.30 s early does not
	await _secs(0.7)
	m.dodge(Vector2.ZERO); await _free(m)
	while m.dodge_cd > 0.10:
		await process_frame
	_key(KEY_SPACE, true); await _frames(1); _key(KEY_SPACE, false)
	var fired := false
	var t := 0.0
	while t < 0.2:
		await process_frame
		t += root.get_process_delta_time()
		if m.act == "dodge":
			fired = true
	_ok(fired, "Space 0.10 s early (cooling down) -> buffered dodge fires")
	await _free(m); await _secs(0.7)
	m.dodge(Vector2.ZERO); await _free(m)
	while m.dodge_cd > 0.30:
		await process_frame
	_key(KEY_SPACE, true); await _frames(1); _key(KEY_SPACE, false)
	fired = false
	t = 0.0
	while t < 0.4:
		await process_frame
		t += root.get_process_delta_time()
		if m.act == "dodge":
			fired = true
	_ok(not fired, "Space 0.30 s early -> dropped (buffer is 0.15 s)")
	# log out: a tap of E does nothing, a 0.6 s hold logs out
	await _free(m)
	_key(KEY_E, true); await _frames(2); _key(KEY_E, false); await _secs(0.3)
	_ok(m.act != "exit", "E tap -> stays in the floor (act=%s)" % m.act)
	_btn(JOY_BUTTON_Y, true); await _secs(0.65)
	_ok(m.act == "exit", "pad Y held 0.65 s -> log out (act=%s)" % m.act)
	_btn(JOY_BUTTON_Y, false)
	print("SWORD_INPUT_CHECK fails=%d" % fails)
	quit(1 if fails > 0 else 0)
