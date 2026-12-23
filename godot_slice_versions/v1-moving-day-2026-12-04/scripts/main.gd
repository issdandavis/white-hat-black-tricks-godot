extends Node3D
## White Hat, Black Tricks — Harbor State one-block slice (Godot prototype).
## Controls: WASD move · Shift run · Space jump · mouse (click to capture) or
## arrow keys for camera · E interact · T skip one hour · [ ] clock speed ·
## F1 help · Esc release mouse / close PC.

var world: WorldBuilder
var clock: DayNight
var player: CharacterBody3D
var npcs: Array[TownNPC] = []
var terminal: CampusTerminal
var hud_clock: Label
var hud_hint: Label
var hud_talk: Label
var hud_help: Label
var _talk_timer := 0.0
var _focus := ""
var bus_runs: Array[int] = []

static func setup_input() -> void:
	var map := {
		"move_forward": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
		"cam_left": [KEY_LEFT], "cam_right": [KEY_RIGHT], "cam_up": [KEY_UP], "cam_down": [KEY_DOWN],
		"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E], "skip_hour": [KEY_T],
		"slower": [KEY_BRACKETLEFT], "faster": [KEY_BRACKETRIGHT], "help": [KEY_F1]}
	for a in map:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a)
		for k in map[a]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(a, ev)

func _ready() -> void:
	setup_input()
	world = WorldBuilder.new(self)
	world.build()
	clock = DayNight.new()
	clock.neon = world.neon_mats
	clock.lamps = world.lamps
	add_child(clock)
	clock.setup(self)
	for r in range(6 * 60 + 10, 23 * 60 + 41, 30):
		bus_runs.append(r)
	bus_runs.append(23 * 60 + 45)   # the last bus
	player = preload("res://scripts/player.gd").new()
	player.name = "Jules"
	add_child(player)
	player.global_position = Vector3(2, 0.1, -1.5)
	for r in NpcRoster.roster():
		var n := TownNPC.new().setup(r["name"], r["schedule"], world.spots, r["look"], r["speed"])
		add_child(n)
		n.place_at(clock.minute)
		npcs.append(n)
	terminal = CampusTerminal.new()
	add_child(terminal)
	terminal.closed.connect(func(): player.frozen = false)
	_build_hud()
	var args := OS.get_cmdline_user_args()
	if "--shots" in args:
		_take_screenshots.call_deferred()
	elif "--smoke" in args:
		_smoke.call_deferred()

func _build_hud() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	hud_clock = _hud_label(c, Vector2(18, 14), 26, Color(0.2, 0.95, 1.0))
	hud_hint = _hud_label(c, Vector2(0, 0), 22, Color(1, 0.85, 0.3))
	hud_hint.anchor_left = 0.5
	hud_hint.anchor_right = 0.5
	hud_hint.anchor_top = 1.0
	hud_hint.anchor_bottom = 1.0
	hud_hint.offset_top = -60
	hud_hint.offset_left = -300
	hud_hint.offset_right = 300
	hud_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_talk = _hud_label(c, Vector2(0, 0), 22, Color(1, 1, 1))
	hud_talk.anchor_left = 0.5
	hud_talk.anchor_right = 0.5
	hud_talk.anchor_top = 1.0
	hud_talk.anchor_bottom = 1.0
	hud_talk.offset_top = -120
	hud_talk.offset_left = -520
	hud_talk.offset_right = 520
	hud_talk.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_talk.autowrap_mode = TextServer.AUTOWRAP_WORD
	hud_help = _hud_label(c, Vector2(18, 54), 16, Color(0.95, 0.9, 1.0))
	hud_help.text = "WASD move · Shift run · Space jump · click+mouse / arrows: camera\nE talk/use · T +1 hour · [ ] clock speed · F1 hide help · Esc free mouse"

func _hud_label(c: CanvasLayer, pos: Vector2, size: int, col: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.04, 0.25))
	l.add_theme_constant_override("outline_size", 8)
	c.add_child(l)
	return l

func bus_position(m: float) -> Vector3:
	# each run: drive in for 4 min, dwell 3 min at Cafe Row, drive out for 4 min
	var stop_x := -13.0
	for r in bus_runs:
		var t := m - (r - 4)
		if t >= 0.0 and t <= 11.0:
			var x: float
			if t < 4.0:
				x = lerpf(-80.0, stop_x, ease(t / 4.0, 0.4))
			elif t < 7.0:
				x = stop_x
			else:
				x = lerpf(stop_x, 90.0, ease((t - 7.0) / 4.0, 2.2))
			return Vector3(x, 0, 2.6)
	return Vector3(-200, 0, 2.6)

func _process(delta: float) -> void:
	hud_clock.text = "SUMMER · YEAR ONE · DAY %d    %s    %s" % [clock.day, clock.clock_text(), "" if clock.min_per_sec <= 2.0 else "(%dx)" % int(clock.min_per_sec / 2.0)]
	world.refs["bus"].position = bus_position(clock.minute)
	for n in npcs:
		n.tick(delta, clock.minute)
	if _talk_timer > 0.0:
		_talk_timer -= delta
		if _talk_timer <= 0.0:
			hud_talk.text = ""
	_update_focus()
	if terminal.is_open:
		return
	if Input.is_action_just_pressed("interact"):
		_interact()
	if Input.is_action_just_pressed("skip_hour"):
		clock.advance(60.0)
		for n in npcs:
			n.place_at(clock.minute)
	if Input.is_action_just_pressed("faster"):
		clock.min_per_sec = minf(clock.min_per_sec * 2.0, 64.0)
	if Input.is_action_just_pressed("slower"):
		clock.min_per_sec = maxf(clock.min_per_sec / 2.0, 0.5)
	if Input.is_action_just_pressed("help"):
		hud_help.visible = not hud_help.visible

func _unhandled_input(event: InputEvent) -> void:
	if terminal.is_open:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _update_focus() -> void:
	_focus = ""
	var p := player.global_position
	if player.seated:
		hud_hint.text = "[E] get up"
		_focus = "couch"
		return
	if p.distance_to(world.refs["pc"]) < 1.6:
		_focus = "pc"
		hud_hint.text = "[E] use your PC (CampusOS)"
		return
	if p.distance_to(world.refs["couch_seat"]) < 1.6:
		_focus = "couch"
		hud_hint.text = "[E] sit on the green couch"
		return
	for n in npcs:
		if n.visible and p.distance_to(n.global_position) < 2.0:
			_focus = "npc:" + n.npc_name
			hud_hint.text = "[E] talk to %s" % n.npc_name
			return
	hud_hint.text = ""

func _interact() -> void:
	if _focus == "pc":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		player.frozen = true
		terminal.open()
	elif _focus == "couch":
		player.seated = not player.seated
		if player.seated:
			player.global_position = world.refs["couch_seat"] + Vector3(0, 0.05, 0)
			player.model.rotation.y = 0.0
			_say("Jules", "This couch is hideous. It's perfect.")
	elif _focus.begins_with("npc:"):
		for n in npcs:
			if n.npc_name == _focus.substr(4):
				_say(n.npc_name, n.current_line(clock.minute))

func _say(who: String, line: String) -> void:
	hud_talk.text = "%s: \"%s\"" % [who, line]
	_talk_timer = 5.0

# ---------- automation: smoke test + screenshots ----------
## A worked answer typed in only by the screenshot script (players write their own).
const SHOT_SOLUTION := """def analyze(rows):
    last = [r for r in rows if r["route"] == "LAST"]
    dean = sum(int(r["boardings"]) for r in last) / len(last)
    faulty = [r for r in last if r["sensor_ok"] == "0"]
    totals, counts = {}, {}
    for r in last:
        n = int(r["boardings"])
        if r["sensor_ok"] == "0" and r["manual_count"] != "":
            n = int(r["manual_count"])
        totals[r["stop"]] = totals.get(r["stop"], 0) + n
        counts[r["stop"]] = counts.get(r["stop"], 0) + 1
    avg = {s: round(totals[s] / counts[s], 2) for s in totals}
    return {"dean_avg": round(dean, 2), "faulty_rows": len(faulty),
            "corrected_avg_by_stop": avg, "busiest_stop": max(avg, key=avg.get)}
"""

func _smoke() -> void:
	for i in 30:
		await get_tree().process_frame
	var errors: Array[String] = []
	if npcs.size() < 4: errors.append("npcs")
	if world.spots.size() < 10: errors.append("spots")
	for n in npcs:
		for s in n.schedule:
			if not world.spots.has(s[1]): errors.append("bad spot " + str(s[1]))
	print("SMOKE ", "OK" if errors.is_empty() else "FAIL " + str(errors), " clock=", clock.clock_text(), " npcs=", npcs.size())
	get_tree().quit(0 if errors.is_empty() else 1)

func _shot(path: String) -> void:
	for i in 8:
		await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(path)
	print("saved ", path)

func _set_time(m: float) -> void:
	clock.minute = m
	clock.apply()
	for n in npcs:
		n.place_at(m)

func _take_screenshots() -> void:
	var out := "res://../screenshots-slice/"
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-slice")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	hud_help.visible = true
	# 1) afternoon on the block
	_set_time(12 * 60 + 20)
	player.global_position = Vector3(6, 0.1, 1.5)
	player.yaw = 0.35
	player.pitch = -0.32
	player.spring.spring_length = 13.0
	await _shot(dir.path_join("01_block_afternoon.png"))
	# 2) night: neon, Mara at the last-bus stop, bus pulling in
	_set_time(23 * 60 + 42)
	player.global_position = Vector3(-9.5, 0.1, -2.6)
	player.yaw = 1.25
	player.pitch = -0.18
	player.spring.spring_length = 7.5
	await _shot(dir.path_join("02_last_bus_night.png"))
	# 3) Jules at his PC upstairs, terminal open
	_set_time(20 * 60 + 30)
	player.global_position = world.refs["pc"] + Vector3(0, 0.1, 0.3)
	player.yaw = 0.6
	player.pitch = -0.6
	player.spring.spring_length = 5.0
	await _shot(dir.path_join("03_apartment_pc.png"))
	terminal.open()
	terminal.profile_override = "/tmp/whbt_screenshot_profile.json"
	DirAccess.remove_absolute(terminal.profile_override)
	terminal.run_command("status")
	terminal.run_command("lab")
	for i in 30:
		await get_tree().process_frame
	await _shot(dir.path_join("04_campusos_lab.png"))
	terminal.editor.text = SHOT_SOLUTION
	terminal.run_command("submit")
	for i in 90:
		await get_tree().process_frame
	terminal.run_command("transit")
	for i in 90:
		await get_tree().process_frame
	await _shot(dir.path_join("05_campusos_lab_passed_transit.png"))
	get_tree().quit()
