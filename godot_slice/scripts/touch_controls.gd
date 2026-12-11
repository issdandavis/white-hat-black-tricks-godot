class_name TouchControls
extends CanvasLayer
## Dec 10 mobile: on-screen touch controls for phones / tablets (web build on a Galaxy Tab S, or any touchscreen).
## Original vector UI (StyleBoxFlat + draw_* calls), no third-party assets. Drives the SAME InputMap actions the
## keyboard and pad use (Input.action_press / action_release), so nothing downstream needed a touch branch.
##
## Mode (user://controls_settings.json "touch_controls_mode", also in the Menu):
##   "auto" (default) = hidden and inert until DisplayServer.is_touchscreen_available(), a real InputEventScreenTouch /
##                      ScreenDrag, or the -- --touch-ui flag. Scripted runs (automation / agent bridge) only with --touch-ui.
##   "on" / "off"     = forced. In "off" on a touchscreen a small "Touch" chip stays top-right to get back to the Menu.
## While active: the mouse is never captured (main/dive skip MOUSE_MODE_CAPTURED), and mouse-button bindings
## (LMB = dive_attack, RMB = dive_parry) are lifted from the InputMap so the OS's touch->mouse emulation can't
## fire a sword swing when you drag the camera. They come back when touch turns off.
##
## Layout (1280x720 canvas, safe-area inset):
##   left thumb  : floating analog stick (move_*), Sprint toggle beside it; a full push = jog
##   right side  : drag anywhere open = camera look (player yaw/pitch, Dive camera); multi-touch by event.index
##   right thumb : context buttons. Town: Interact (shows the verb) / Jump / Board / Punch.
##                 Lampwell Dive: Attack (tap light, hold 0.40 s heavy, charge ring) / Parry / Dodge / Rise / Log Out (hold 0.5 s).
##                 Sim Dives: Fire / Aim / Log Out. Parry Pulse: big Parry / Dodge / Attack + Exit.
##                 Choice menus: stick + buttons hidden, rows are tappable (choice_menu.gd). PC: Close. Night card: Wake up.
##   top-right   : Menu (pause: touch mode, map, help, save/load, graphics) + Planner in town.

const MODES := ["auto", "on", "off"]
const W := 1280.0
const H := 720.0
const STICK_R := 96.0         # ring radius
const PUCK_R := 42.0
const STICK_DEAD := 0.12      # own deadzone; output is rescaled past the InputMap's 0.25
const JOG_AT := 0.92          # full push = jog
const LOOK_TOWN := Vector2(0.0068, 0.0052)   # rad per canvas px
const LOOK_DIVE := 1.35       # x the Dive's own mouse scale
const MIN_HOLD_S := 0.06      # a tap stays pressed at least this long (polled just_pressed always sees it)
const HEAVY_S := 0.40         # dive_melee.heavy_hold_s
const LOGOUT_S := 0.5         # dive.LOGOUT_HOLD_S
const MOVE := ["move_left", "move_right", "move_forward", "move_back"]

static var instance: TouchControls

var main: Node
var active := false
var forced := false           # -- --touch-ui
var seen_touch := false       # a real touch arrived (auto mode)
var context := ""
var buttons: Array = []       # [{id, label, sub, action, kind, c, r, accent, call}]
var menu_open := false
var inset := Vector2(30, 26)
var stick_rest := Vector2.ZERO
var stick_center := Vector2.ZERO
var stick_vec := Vector2.ZERO
var stick_index := -1
var sprint_on := false
var look_total := Vector2.ZERO   # checks read this
var _touch := {}              # index -> {role, id, t}
var _held := {}               # action -> true while we hold it
var _release_at := {}         # action -> remaining min-hold before release
var _held_t := {}             # action -> seconds since we pressed it
var _btn_t := {}              # button id -> seconds held
var _stripped := {}           # action -> [InputEvent] mouse events lifted while touch is on
var _flash := {}              # button id -> pressed flash time
var paint: Control
var menu_root: Control
var menu_mode_btn: Button
var _font: Font

static func is_active() -> bool:
	return instance != null and is_instance_valid(instance) and instance.active

func setup(m: Node) -> TouchControls:
	main = m
	name = "TouchControls"
	layer = 60                 # above the arcade modal (40) and choice menu (8)
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = -100    # run before the game's polls, so a release made here is seen as just_released this frame
	instance = self
	forced = "--touch-ui" in OS.get_cmdline_user_args()
	_font = ThemeDB.fallback_font
	paint = Control.new()
	paint.name = "Paint"
	paint.set_anchors_preset(Control.PRESET_FULL_RECT)
	paint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	paint.draw.connect(_paint)
	add_child(paint)
	_build_menu()
	visible = false
	return self

func _exit_tree() -> void:
	release_all()
	_restore_mouse_bindings()
	if instance == self:
		instance = null

# ------------------------------------------------------------------ mode
func scripted() -> bool:
	return main != null and (main.automation_on() or main.agent_bridge_on())

func want_active() -> bool:
	if scripted():
		return forced
	match InputConfig.touch_mode:
		"on":
			return true
		"off":
			return false
	return forced or seen_touch or DisplayServer.is_touchscreen_available()

func set_mode(mode: String) -> void:
	if not mode in MODES:
		return
	InputConfig.touch_mode = mode
	InputConfig.save_settings()
	_refresh_active()
	if menu_mode_btn:
		menu_mode_btn.text = "Touch controls: %s" % mode.capitalize()

func cycle_mode() -> void:
	set_mode(MODES[(MODES.find(InputConfig.touch_mode) + 1) % MODES.size()])

func _refresh_active() -> void:
	var w := want_active()
	if w == active:
		return
	active = w
	release_all()
	if active:
		_compute_inset()
		_strip_mouse_bindings()
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE   # captured pointers break mobile browsers
	else:
		_restore_mouse_bindings()
	_show_chip_or_hide()

## "off" on a touch device keeps a small chip so the player can get back into the Menu.
func _chip_only() -> bool:
	return not active and not scripted() and InputConfig.touch_mode == "off" \
		and (seen_touch or DisplayServer.is_touchscreen_available())

func _show_chip_or_hide() -> void:
	visible = active or _chip_only() or menu_open
	paint.queue_redraw()

func _strip_mouse_bindings() -> void:
	for a in InputMap.get_actions():
		var a_s := str(a)
		if a_s.begins_with("ui_"):
			continue
		for ev in InputMap.action_get_events(a):
			if ev is InputEventMouseButton:
				if not _stripped.has(a_s):
					_stripped[a_s] = []
				_stripped[a_s].append(ev)
				InputMap.action_erase_event(a, ev)

func _restore_mouse_bindings() -> void:
	for a in _stripped:
		if InputMap.has_action(a):
			for ev in _stripped[a]:
				if not InputMap.action_has_event(a, ev):
					InputMap.action_add_event(a, ev)
	_stripped.clear()

func _compute_inset() -> void:
	inset = Vector2(30, 26)
	var safe := DisplayServer.get_display_safe_area()
	var win := get_viewport().get_visible_rect()
	var ws := DisplayServer.window_get_size()
	var wp := DisplayServer.window_get_position()
	if safe.size.x <= 0 or ws.x <= 0 or win.size.x <= 0:
		return
	var sx := win.size.x / float(ws.x)
	var sy := win.size.y / float(ws.y)
	var l := maxf(0.0, safe.position.x - wp.x) * sx
	var r := maxf(0.0, (wp.x + ws.x) - (safe.position.x + safe.size.x)) * sx
	var t := maxf(0.0, safe.position.y - wp.y) * sy
	var b := maxf(0.0, (wp.y + ws.y) - (safe.position.y + safe.size.y)) * sy
	inset = Vector2(maxf(30.0, maxf(l, r) + 18.0), maxf(26.0, maxf(t, b) + 14.0))

# ------------------------------------------------------------------ held actions
func hold(action: String, strength := 1.0) -> void:
	if not InputMap.has_action(action):
		return
	Input.action_press(action, clampf(strength, 0.0, 1.0))
	if not _held.has(action):
		_held_t[action] = 0.0
	_held[action] = true
	_release_at.erase(action)

func let_go(action: String, now := false) -> void:
	if not _held.has(action):
		return
	var left := MIN_HOLD_S - float(_held_t.get(action, MIN_HOLD_S))
	if now or left <= 0.0:
		Input.action_release(action)
		_held.erase(action)
		_held_t.erase(action)
		_release_at.erase(action)
	else:
		_release_at[action] = left    # a very quick tap stays down MIN_HOLD_S in total

func release_all() -> void:
	for a in _held.keys():
		Input.action_release(a)
	_held.clear()
	_held_t.clear()
	_release_at.clear()
	_touch.clear()
	_btn_t.clear()
	stick_index = -1
	stick_vec = Vector2.ZERO
	stick_center = stick_rest
	_push_gait()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		release_all()

# ------------------------------------------------------------------ context + layout
func _context() -> String:
	if menu_open:
		return "menu"
	if main.cutscenes and main.cutscenes.playing:
		return "cutscene"
	if main.day_summary and main.day_summary.is_open:
		return "summary"
	if main.terminal and main.terminal.is_open:
		return "pc"
	if main.arcade_host != null and is_instance_valid(main.arcade_host) and main.arcade_host.is_open:
		var s = main.arcade_host.session
		return "arcade" if s.active and s.sim != null and not s.sim.is_done() else "arcade_done"
	if main.dive and main.dive.active == "lampwell":
		return "dive"
	if main.dive and main.dive.active != "":
		return "sim"
	if main.beats and main.beats.menu.is_open:
		return "dialogue"
	if main.inspect and main.inspect.active != "":
		return "inspect"
	return "town"

func has_stick() -> bool:
	return context in ["town", "dive", "sim"]

func has_look() -> bool:
	return context in ["town", "dive", "sim"]

func _btn(id: String, label: String, action: String, c: Vector2, r: float, kind := "hold", accent := Color(0.35, 0.9, 1.0), sub := "", call := Callable()) -> Dictionary:
	return {"id": id, "label": label, "sub": sub, "action": action, "kind": kind, "c": c, "r": r, "accent": accent, "call": call}

func _layout() -> void:
	buttons.clear()
	var C := Vector2(W - inset.x, H - inset.y)       # bottom-right corner (inside safe area)
	var L := Vector2(inset.x, H - inset.y)            # bottom-left
	stick_rest = L + Vector2(STICK_R + 36, -STICK_R - 92)   # clear of the needs strip (bottom-left)
	if stick_index < 0:
		stick_center = stick_rest
	var gold := Color(1.0, 0.8, 0.3)
	var teal := Color(0.35, 0.9, 1.0)
	var rose := Color(1.0, 0.45, 0.55)
	var lime := Color(0.6, 1.0, 0.45)
	# top-right bar (pills: r = half height, kind "pill")
	var top := Vector2(W - inset.x, inset.y + 64)          # under the district label (top-right)
	buttons.append(_btn("menu", "Menu", "", top + Vector2(-52, 0), 24, "call", Color(0.85, 0.9, 1.0), "", open_menu))
	match context:
		"town":
			buttons.append(_btn("planner", "Planner", "planner", top + Vector2(-170, 0), 24, "hold", gold))
			buttons.append(_btn("interact", interact_label(), "interact", C + Vector2(-205, -70), 50, "hold", gold))
			buttons.append(_btn("jump", "Jump", "jump", C + Vector2(-78, -86), 54, "hold", teal, "ollie"))
			buttons.append(_btn("board", "Board", "board", C + Vector2(-92, -222), 42, "hold", lime))
			buttons.append(_btn("punch", "Punch", "punch", C + Vector2(-212, -196), 36, "hold", rose))
			buttons.append(_btn("sprint", "Sprint", "", stick_rest + Vector2(STICK_R + 70, -STICK_R + 6), 38, "toggle", lime))
		"dive":
			buttons.append(_btn("attack", "Attack", "dive_attack", C + Vector2(-84, -92), 60, "hold", gold, "hold = heavy"))
			buttons.append(_btn("parry", "Parry", "dive_parry", C + Vector2(-218, -64), 48, "hold", teal))
			buttons.append(_btn("dodge", "Dodge", "dive_dodge", C + Vector2(-96, -238), 48, "hold", lime))
			buttons.append(_btn("rise", "Rise", "dive_rise_step", C + Vector2(-222, -196), 40, "hold", Color(0.75, 0.6, 1.0), "step"))
			buttons.append(_btn("logout", "Log Out", "dive_logout", top + Vector2(-60, 92), 34, "hold", rose, "hold"))
		"sim":
			buttons.append(_btn("fire", "Fire", "punch", C + Vector2(-84, -92), 60, "hold", gold))
			buttons.append(_btn("aim", "Aim", "board", C + Vector2(-218, -64), 46, "hold", teal))
			buttons.append(_btn("simrun", "Run", "run", C + Vector2(-96, -238), 40, "hold", lime))
			buttons.append(_btn("simout", "Log Out", "interact", top + Vector2(-60, 92), 34, "hold", rose))
		"arcade":
			buttons.append(_btn("a_parry", "PARRY", "dive_parry", Vector2(maxf(84.0, inset.x + 54), 300), 66, "hold", teal))
			buttons.append(_btn("a_dodge", "DODGE", "dive_dodge", Vector2(maxf(84.0, inset.x + 54), 480), 66, "hold", lime))
			buttons.append(_btn("a_attack", "ATTACK", "dive_attack", Vector2(minf(W - 84.0, W - inset.x - 54), 390), 72, "hold", gold, "hold = heavy"))
			buttons.append(_btn("a_exit", "Exit", "ui_cancel", top + Vector2(-170, 0), 24, "hold", rose))
		"arcade_done":
			buttons.append(_btn("a_back", "Back", "interact", Vector2(minf(W - 84.0, W - inset.x - 54), 390), 66, "hold", gold))
		"pc":
			buttons.append(_btn("pc_close", "Close PC", "", top + Vector2(-190, 0), 24, "call", rose, "", func(): main.terminal.close()))
		"summary":
			buttons.append(_btn("wake", "Wake up", "", C + Vector2(-110, -90), 60, "call", gold, "", func(): main.day_summary.wake_up()))
		"inspect":
			buttons.append(_btn("inspect_back", "Back", "ui_cancel", C + Vector2(-90, -90), 52, "hold", gold))

## The Interact button shows the verb of the current prompt ("[E] talk to Mara" -> "Talk").
func interact_label() -> String:
	var t: String = main.hud_hint.text if main.hud_hint else ""
	var i := t.find("]")
	if t.begins_with("[") and i > 0:
		var rest := t.substr(i + 1).strip_edges()
		if rest != "":
			var w := rest.split(" ")[0]
			if w in ["pick", "get", "put", "log"] and rest.split(" ").size() > 1:
				w += " " + rest.split(" ")[1]
			return w.capitalize().left(12)
	return "Interact"

func button(id: String) -> Dictionary:
	for b in buttons:
		if b["id"] == id:
			return b
	return {}

# ------------------------------------------------------------------ input
func _input(event: InputEvent) -> void:
	if not (event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	if not seen_touch:
		seen_touch = true
		_refresh_active()
		if active:
			context = _context()
			_layout()
	if menu_open:
		return                      # the menu's Buttons take the (emulated) clicks
	if not active:
		if _chip_only() and event is InputEventScreenTouch and event.pressed:
			if (event.position - _chip_pos()).length() < 46.0:
				open_menu()
				get_viewport().set_input_as_handled()
		return
	if event is InputEventScreenTouch:
		if event.pressed:
			_touch_down(event.index, event.position)
		else:
			_touch_up(event.index)
	else:
		_touch_drag(event.index, event.position, event.relative)

func _hit(p: Vector2) -> Dictionary:
	for b in buttons:
		var pad := 10.0
		if b["r"] <= 26.0:     # pills
			if Rect2(b["c"] - Vector2(_pill_w(b) * 0.5 + pad, 24 + pad), Vector2(_pill_w(b) + pad * 2, 48 + pad * 2)).has_point(p):
				return b
		elif p.distance_to(b["c"]) <= b["r"] + pad:
			return b
	return {}

func _touch_down(idx: int, p: Vector2) -> void:
	var b := _hit(p)
	if not b.is_empty():
		_touch[idx] = {"role": "button", "id": b["id"]}
		_flash[b["id"]] = 0.12
		match b["kind"]:
			"hold":
				hold(b["action"])
				_btn_t[b["id"]] = 0.0
			"toggle":
				if b["id"] == "sprint":
					sprint_on = not sprint_on
					_push_gait()
			"call":
				(b["call"] as Callable).call()
		paint.queue_redraw()
		return
	if has_stick() and stick_index < 0 and p.x < W * 0.4 and p.y > H * 0.34:
		stick_index = idx
		stick_center = Vector2(clampf(p.x, inset.x + STICK_R * 0.7, W * 0.4 - STICK_R * 0.5), clampf(p.y, H * 0.34 + STICK_R * 0.4, H - inset.y - STICK_R * 0.6))
		_touch[idx] = {"role": "stick"}
		_stick_to(p)
		return
	if has_look():
		_touch[idx] = {"role": "look"}

func _touch_drag(idx: int, p: Vector2, rel: Vector2) -> void:
	var t: Dictionary = _touch.get(idx, {})
	match t.get("role", ""):
		"stick":
			_stick_to(p)
		"look":
			look(rel)
		_:
			pass

func _touch_up(idx: int) -> void:
	var t: Dictionary = _touch.get(idx, {})
	_touch.erase(idx)
	match t.get("role", ""):
		"stick":
			stick_index = -1
			stick_vec = Vector2.ZERO
			stick_center = stick_rest
			_apply_stick()
		"button":
			var b := button(str(t["id"]))
			if not b.is_empty() and b["kind"] == "hold":
				let_go(b["action"])
			elif b.is_empty():
				for a in _held.keys():          # its context changed under the finger: let go of anything not on screen
					if not a in MOVE:
						let_go(a)
			_btn_t.erase(t["id"])
	paint.queue_redraw()

func _stick_to(p: Vector2) -> void:
	var d := (p - stick_center) / STICK_R
	if d.length() > 1.0:
		d = d.normalized()
	stick_vec = d
	_apply_stick()

func _apply_stick() -> void:
	var v := stick_vec
	var n := v.length()
	var out := Vector2.ZERO
	if n > STICK_DEAD:
		out = v.normalized() * lerpf(0.27, 1.0, clampf((n - STICK_DEAD) / (1.0 - STICK_DEAD), 0.0, 1.0))
	var want := {"move_left": maxf(0.0, -out.x), "move_right": maxf(0.0, out.x), "move_forward": maxf(0.0, -out.y), "move_back": maxf(0.0, out.y)}
	for a in MOVE:
		if want[a] > 0.01:
			hold(a, want[a])
		else:
			let_go(a, true)
	_push_gait()
	paint.queue_redraw()

func _push_gait() -> void:
	if main == null or not is_instance_valid(main) or main.player == null or not is_instance_valid(main.player):
		return
	var g := ""
	if active and has_stick():
		if sprint_on:
			g = "sprint"
		elif stick_vec.length() >= JOG_AT:
			g = "jog"
	main.player.touch_gait = g

## Camera look from a right-side drag (canvas px). Town: Jules's orbit camera. Dive: the Dive cameras' own look.
func look(rel: Vector2) -> void:
	look_total += rel
	match context:
		"dive":
			main.dive.melee._mouse += rel * LOOK_DIVE
		"sim":
			main.dive._mouse += rel * LOOK_DIVE
		"town":
			main.player.touch_look(Vector2(rel.x * LOOK_TOWN.x, rel.y * LOOK_TOWN.y))

# ------------------------------------------------------------------ per frame
func _process(delta: float) -> void:
	if main == null:
		return
	_refresh_active()
	if not active:
		if visible != (_chip_only() or menu_open):
			_show_chip_or_hide()
		if visible:
			paint.queue_redraw()
		return
	var c := _context()
	if c != context:
		_switch(c)
	_layout()
	for a in _release_at.keys():
		_release_at[a] -= delta
		if _release_at[a] <= 0.0:
			_release_at.erase(a)
			if _held.has(a):
				Input.action_release(a)
				_held.erase(a)
				_held_t.erase(a)
	for a in _held_t.keys():
		_held_t[a] += delta
	for id in _btn_t.keys():
		_btn_t[id] += delta
	for id in _flash.keys():
		_flash[id] -= delta
		if _flash[id] <= 0.0:
			_flash.erase(id)
	_push_gait()
	paint.queue_redraw()

func _switch(c: String) -> void:
	var was := context
	context = c
	if was != "":
		release_all()       # nothing sticks across Town / Dive / arcade / menus
	if not c in ["town", "dialogue", "menu"]:
		sprint_on = false   # Sprint is a town toggle; Dive / arcade / PC start without it

# ------------------------------------------------------------------ menu
func open_menu() -> void:
	release_all()
	menu_open = true
	menu_root.visible = true
	visible = true
	if menu_mode_btn:
		menu_mode_btn.text = "Touch controls: %s" % InputConfig.touch_mode.capitalize()
	get_tree().paused = true
	paint.queue_redraw()

func close_menu() -> void:
	menu_open = false
	menu_root.visible = false
	get_tree().paused = false
	_show_chip_or_hide()

func _build_menu() -> void:
	menu_root = Control.new()
	menu_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu_root.mouse_filter = Control.MOUSE_FILTER_STOP
	menu_root.visible = false
	add_child(menu_root)
	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.02, 0.05, 0.6)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu_root.add_child(dim)
	var panel := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.07, 0.12, 0.94)
	sb.border_color = Color(0.35, 0.9, 1.0, 0.9)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(18)
	sb.set_content_margin_all(22)
	panel.add_theme_stylebox_override("panel", sb)
	panel.position = Vector2(W * 0.5 - 230, 70)
	panel.custom_minimum_size = Vector2(460, 0)
	menu_root.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	panel.add_child(v)
	var title := Label.new()
	title.text = "Paused"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 28)
	title.add_theme_color_override("font_color", Color(1.0, 0.85, 0.35))
	v.add_child(title)
	_menu_btn(v, "Resume", close_menu)
	menu_mode_btn = _menu_btn(v, "Touch controls: Auto", cycle_mode)
	_menu_btn(v, "Town map", func(): main.map_layer.visible = not main.map_layer.visible; close_menu())
	_menu_btn(v, "Help + debug lines", func(): HudClean.toggle_debug(main); close_menu())
	if OS.has_feature("web") or OS.has_feature("mobile"):
		_menu_btn(v, "Full screen on / off", func():
			var fs := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if fs else DisplayServer.WINDOW_MODE_FULLSCREEN))
	_menu_btn(v, "Graphics quality", func(): main.toast("Graphics: %s" % main.clock.cycle_quality()))
	if main.get("traffic") != null:
		_menu_btn(v, "Traffic density", func(): main.toast("Traffic: %s" % main.traffic.cycle_density()))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	v.add_child(row)
	var s := _menu_btn(row, "Save", func(): main.save_game(); close_menu())
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var l := _menu_btn(row, "Load", func(): close_menu(); main.load_game())
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL

func _menu_btn(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 62)
	b.add_theme_font_size_override("font_size", 24)
	for st in ["normal", "hover", "pressed", "focus"]:
		var f := StyleBoxFlat.new()
		f.bg_color = Color(0.12, 0.16, 0.26, 0.95) if st != "pressed" else Color(0.35, 0.9, 1.0, 0.9)
		f.border_color = Color(0.35, 0.9, 1.0, 0.55 if st == "normal" else 0.95)
		f.set_border_width_all(2)
		f.set_corner_radius_all(14)
		b.add_theme_stylebox_override(st, f)
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

# ------------------------------------------------------------------ drawing
func _chip_pos() -> Vector2:
	return Vector2(W - inset.x - 52, inset.y + 64)

func _pill_w(b: Dictionary) -> float:
	return maxf(84.0, _font.get_string_size(str(b["label"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 34.0)

func _paint() -> void:
	if menu_open:
		return
	if not active:
		if _chip_only():
			_pill(_chip_pos(), "Touch", Color(0.85, 0.9, 1.0), false, 84.0)
		return
	if has_stick():
		var ring := Color(1, 1, 1, 0.22 if stick_index < 0 else 0.4)
		paint.draw_circle(stick_center, STICK_R, Color(0.04, 0.05, 0.09, 0.28))
		paint.draw_arc(stick_center, STICK_R, 0, TAU, 64, ring, 3.0, true)
		paint.draw_arc(stick_center, STICK_R * JOG_AT, 0, TAU, 64, Color(1, 1, 1, 0.08), 1.5, true)
		var pk := stick_center + stick_vec * (STICK_R - PUCK_R * 0.45)
		paint.draw_circle(pk, PUCK_R, Color(0.85, 0.92, 1.0, 0.42 if stick_index >= 0 else 0.26))
		paint.draw_arc(pk, PUCK_R, 0, TAU, 48, Color(1, 1, 1, 0.75), 2.0, true)
		if stick_index < 0 and context == "town":
			_text(stick_center + Vector2(0, STICK_R + 22), "move", 15, Color(1, 1, 1, 0.45))
	for b in buttons:
		var on := false
		for t in _touch.values():
			if t.get("id", "") == b["id"]:
				on = true
		on = on or _flash.has(b["id"])
		if b["id"] == "sprint":
			on = sprint_on
		if b["id"] == "board" and main.player and main.player.board_state == "ride":
			on = true
		if b["r"] <= 26.0:
			_pill(b["c"], str(b["label"]), b["accent"], on, _pill_w(b))
		else:
			_round(b, on)

func _round(b: Dictionary, on: bool) -> void:
	var c: Vector2 = b["c"]
	var r: float = b["r"]
	var acc: Color = b["accent"]
	paint.draw_circle(c + Vector2(0, 3), r, Color(0, 0, 0, 0.22))
	paint.draw_circle(c, r, Color(acc.r * 0.6, acc.g * 0.6, acc.b * 0.6, 0.62) if on else Color(0.05, 0.06, 0.11, 0.46))
	paint.draw_arc(c, r, 0, TAU, 64, Color(acc, 0.95 if on else 0.7), 3.0, true)
	# hold-charge ring: Attack (heavy at 0.40 s) and Log Out (0.5 s)
	var need := HEAVY_S if b["id"] in ["attack", "a_attack"] else (LOGOUT_S if b["id"] == "logout" else 0.0)
	if need > 0.0 and _btn_t.has(b["id"]):
		var k := clampf(float(_btn_t[b["id"]]) / need, 0.0, 1.0)
		paint.draw_arc(c, r + 7, -PI * 0.5, -PI * 0.5 + TAU * k, 64, Color(1.0, 0.95, 0.6, 0.95) if k >= 1.0 else Color(acc, 0.9), 5.0, true)
	var fs := 22 if r >= 50 else 19
	var lab := str(b["label"])
	if _font.get_string_size(lab, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > r * 1.8:
		fs = 16
	_text(c + Vector2(0, -2 if b["sub"] != "" else 0), lab, fs, Color(1, 1, 1, 0.97))
	if b["sub"] != "":
		_text(c + Vector2(0, fs * 0.5 + 9), str(b["sub"]), 13, Color(1, 1, 1, 0.6))

func _pill(c: Vector2, label: String, acc: Color, on: bool, w: float) -> void:
	var rect := Rect2(c - Vector2(w * 0.5, 22), Vector2(w, 44))
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(acc.r * 0.55, acc.g * 0.55, acc.b * 0.55, 0.7) if on else Color(0.05, 0.06, 0.11, 0.55)
	sb.border_color = Color(acc, 0.85)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(22)
	sb.shadow_color = Color(0, 0, 0, 0.25)
	sb.shadow_size = 3
	paint.draw_style_box(sb, rect)
	_text(c, label, 20, Color(1, 1, 1, 0.95))

func _text(c: Vector2, s: String, fs: int, col: Color) -> void:
	var sz := _font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
	var base := c + Vector2(-sz.x * 0.5, _font.get_ascent(fs) * 0.5 - _font.get_descent(fs) * 0.25)
	paint.draw_string_outline(_font, base, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(0, 0, 0, 0.55))
	paint.draw_string(_font, base, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
