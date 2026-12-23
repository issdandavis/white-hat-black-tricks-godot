extends Node3D
## White Hat, Black Tricks — first zone: Cafe Row (Godot prototype).
## Controls: WASD/left stick move · Shift/RB run · Space/A jump · mouse (click to
## capture), arrows or right stick camera · E/X interact · F/Y punch ·
## T skip one hour · [ ] clock speed · F5 save · F9 load · F8 new game · F1 help.

var world: WorldBuilder
var clock: DayNight
var state := GameState.new()
var amb: Ambience
var player: CharacterBody3D
var npcs: Array[TownNPC] = []
var terminal: CampusTerminal
var beats: Beats
var hud_clock: Label
var hud_info: Label
var hud_hint: Label
var hud_talk: Label
var hud_toast: Label
var hud_help: Label
var fade: ColorRect
var _talk_timer := 0.0
var _toast_timer := 0.0
var _focus := ""
var _hint_override := ""
var automation := ""
var _tour_t := 0.0
var tour_cam: Camera3D

static func setup_input() -> void:
	var keys := {
		"move_forward": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
		"cam_left": [KEY_LEFT], "cam_right": [KEY_RIGHT], "cam_up": [KEY_UP], "cam_down": [KEY_DOWN],
		"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E], "punch": [KEY_F], "skip_hour": [KEY_T],
		"slower": [KEY_BRACKETLEFT], "faster": [KEY_BRACKETRIGHT], "help": [KEY_F1],
		"save": [KEY_F5], "load": [KEY_F9], "new_game": [KEY_F8]}
	var pads := {"jump": JOY_BUTTON_A, "interact": JOY_BUTTON_X, "punch": JOY_BUTTON_Y, "run": JOY_BUTTON_RIGHT_SHOULDER,
		"save": JOY_BUTTON_BACK, "help": JOY_BUTTON_START, "skip_hour": JOY_BUTTON_LEFT_SHOULDER}
	var axes := {"move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0],
		"move_forward": [JOY_AXIS_LEFT_Y, -1.0], "move_back": [JOY_AXIS_LEFT_Y, 1.0],
		"cam_left": [JOY_AXIS_RIGHT_X, -1.0], "cam_right": [JOY_AXIS_RIGHT_X, 1.0],
		"cam_up": [JOY_AXIS_RIGHT_Y, -1.0], "cam_down": [JOY_AXIS_RIGHT_Y, 1.0]}
	for a in keys:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, 0.25)
		for k in keys[a]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(a, ev)
		if pads.has(a):
			var jb := InputEventJoypadButton.new()
			jb.button_index = pads[a]
			InputMap.action_add_event(a, jb)
		if axes.has(a):
			var jm := InputEventJoypadMotion.new()
			jm.axis = axes[a][0]
			jm.axis_value = axes[a][1]
			InputMap.action_add_event(a, jm)

func _ready() -> void:
	setup_input()
	var args := OS.get_cmdline_user_args()
	for a in ["--shots", "--smoke", "--tour"]:
		if a in args:
			automation = a
	world = WorldBuilder.new(self)
	world.build()
	clock = DayNight.new()
	clock.neon = world.neon_mats
	clock.lamps = world.lamps
	add_child(clock)
	clock.setup(self)
	amb = Ambience.new()
	add_child(amb)
	amb.setup(world, self)
	player = preload("res://scripts/player.gd").new()
	player.name = "Jules"
	add_child(player)
	player.global_position = Vector3(2, 0.1, -1.5)
	for r in NpcRoster.roster():
		var n := TownNPC.new().setup(r["name"], r["schedule"], world.spots, r["look"], r["speed"])
		n.overrides = r.get("overrides", [])
		add_child(n)
		npcs.append(n)
	place_npcs()
	terminal = CampusTerminal.new()
	terminal.host = self
	add_child(terminal)
	terminal.closed.connect(func(): player.frozen = false)
	_build_hud()
	beats = Beats.new()
	add_child(beats)
	beats.setup(self)
	if automation != "":
		GameState.pending = {}
		call_deferred({"--shots": "_take_screenshots", "--smoke": "_smoke", "--tour": "_tour_start"}[automation])
	elif GameState.pending.get("post_intro", false):
		GameState.pending = {}
		beats.start_couch_choice()
	elif GameState.has_save():
		load_game()
	else:
		beats.start_couch_choice()

func _exit_tree() -> void:
	PersonModel._mat_cache.clear()

# ---------- helpers other scripts call ----------
func npc(n: String) -> TownNPC:
	for x in npcs:
		if x.npc_name == n:
			return x
	return null

func place_npcs() -> void:
	for n in npcs:
		n.day = clock.day
		if not n.hold:
			n.place_at(clock.minute)

func say(who: String, line: String) -> void:
	hud_talk.text = "%s: \"%s\"" % [who, line]
	_talk_timer = 3.0 + line.length() * 0.045
	var n := npc(who.capitalize()) if who == "MARA" else null
	if n:
		n.say_anim(2.5)

func hint(text: String) -> void:
	_hint_override = text

func toast(text: String) -> void:
	hud_toast.text = text
	_toast_timer = 5.0

func fade_flash() -> void:
	var tw := create_tween()
	fade.color.a = 1.0
	tw.tween_property(fade, "color:a", 0.0, 0.8)

func save_game() -> void:
	if state.save(clock, player.global_position, player.yaw):
		toast("Game saved (F9 loads).")

func load_game() -> void:
	var d := state.load_save()
	if d.is_empty():
		toast("No save yet (F5 saves).")
		return
	clock.minute = float(d.get("minute", 840.0))
	clock.day = int(d.get("day", 1))
	clock.apply()
	var p: Array = d.get("pos", [2, 0.1, -1.5])
	player.stand_up(Vector3(p[0], p[1] + 0.1, p[2]))
	player.yaw = float(d.get("yaw", 0.0))
	for n in npcs:
		n.release()
	place_npcs()
	beats.mode = ""
	beats.apply_couch_state()
	amb.set_radio(state.flags["radio_on"])
	toast("Loaded: Day %d, %s." % [clock.day, clock.clock_text()])

# ---------- HUD ----------
func _build_hud() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	hud_clock = _hud_label(c, Vector2(18, 12), 26, Color(0.2, 0.95, 1.0))
	hud_info = _hud_label(c, Vector2(18, 46), 17, Color(1.0, 0.85, 0.3))
	hud_help = _hud_label(c, Vector2(18, 72), 15, Color(0.95, 0.9, 1.0))
	hud_help.text = "WASD/stick move · Shift run · Space jump · click+mouse / arrows: camera · E talk/use · F punch\nT +1 hour · [ ] clock speed · F5 save · F9 load · F8 new game · F1 hide help · Esc free mouse"
	hud_hint = _bottom(c, -64, 22, Color(1, 0.85, 0.3))
	hud_talk = _bottom(c, -128, 22, Color(1, 1, 1))
	hud_toast = _hud_label(c, Vector2(0, 0), 19, Color(0.6, 1.0, 0.7))
	hud_toast.anchor_left = 0.5
	hud_toast.anchor_right = 0.5
	hud_toast.offset_left = -480
	hud_toast.offset_right = 480
	hud_toast.offset_top = 112
	hud_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_toast.autowrap_mode = TextServer.AUTOWRAP_WORD
	fade = ColorRect.new()
	fade.color = Color(0.03, 0.01, 0.08, 0.0)
	fade.anchor_right = 1.0
	fade.anchor_bottom = 1.0
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(fade)

func _bottom(c: CanvasLayer, top: int, size: int, col: Color) -> Label:
	var l := _hud_label(c, Vector2.ZERO, size, col)
	l.anchor_left = 0.5
	l.anchor_right = 0.5
	l.anchor_top = 1.0
	l.anchor_bottom = 1.0
	l.offset_top = top
	l.offset_left = -560
	l.offset_right = 560
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	return l

func _hud_label(c: CanvasLayer, pos: Vector2, size: int, col: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.04, 0.25))
	l.add_theme_constant_override("outline_size", 8)
	c.add_child(l)
	return l

func _info_text() -> String:
	var s := "$%d · Mara: %s (%d visits)" % [state.money, state.tier("Mara"), state.r("Mara")["visits"]]
	if state.withdrawn("Mara", beats.abs_min()):
		s += " · Mara is withdrawn today"
	var m := clock.minute
	if m >= 22 * 60 and m < Beats.LAST_BUS + Beats.DWELL:
		var left := int(Beats.LAST_BUS + Beats.DWELL - m)
		s += " · LAST BUS leaves 23:45 (in %d:%02d)" % [left / 60, left % 60]
	elif beats.last_bus_gone(m) and m >= Beats.LAST_BUS:
		s += " · last bus: gone"
	return s

# ---------- frame ----------
func _process(delta: float) -> void:
	if automation == "--tour":
		_tour_tick(delta)
	var spd_txt := "" if clock.min_per_sec <= 2.0 else "  (%dx)" % int(clock.min_per_sec / 2.0)
	hud_clock.text = "SUMMER · YEAR ONE · DAY %d    %s%s%s" % [clock.day, clock.clock_text(), spd_txt, "  ⏸ fixed clock" if clock.paused and automation == "" else ""]
	hud_info.text = _info_text()
	for n in npcs:
		n.day = clock.day
		n.tick(delta, clock.minute)
	_hint_override = ""
	beats.tick(delta)
	_animate_world(delta)
	amb.set_daylight(clock.daylight())
	if _talk_timer > 0.0:
		_talk_timer -= delta
		if _talk_timer <= 0.0:
			hud_talk.text = ""
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer <= 0.0:
			hud_toast.text = ""
	if terminal.is_open or automation == "--tour":
		hud_hint.text = ""
		return
	_update_focus()
	if Input.is_action_just_pressed("save"):
		save_game()
	if Input.is_action_just_pressed("load"):
		load_game()
	if Input.is_action_just_pressed("new_game"):
		GameState.delete_save()
		get_tree().change_scene_to_file("res://scenes/intro.tscn")
		return
	if Input.is_action_just_pressed("help"):
		hud_help.visible = not hud_help.visible
	if beats.busy():
		return
	if Input.is_action_just_pressed("interact"):
		_interact()
	if Input.is_action_just_pressed("punch"):
		player.model.punch(1.0)
	if Input.is_action_just_pressed("skip_hour"):
		clock.advance(60.0)
		place_npcs()
	if Input.is_action_just_pressed("faster"):
		clock.min_per_sec = minf(clock.min_per_sec * 2.0, 64.0)
	if Input.is_action_just_pressed("slower"):
		clock.min_per_sec = maxf(clock.min_per_sec / 2.0, 0.5)

func _animate_world(delta: float) -> void:
	for d in world.spinners:
		d.rotation.z += delta * float(d.get_meta("speed"))
	var night := 1.0 - clock.daylight()
	for b in world.blinkers:
		var on := fmod(Time.get_ticks_msec() / 1000.0, 3.7) > 0.25
		b.emission_energy_multiplier = (2.5 + 2.0 * night) if on else 0.2
	for l in world.interior_lights:
		l.light_energy = 0.35 + 0.9 * night
	var tv: Node3D = world.refs["tv_screen"]
	var tm: StandardMaterial3D = (tv.get_child(0) as MeshInstance3D).material_override
	tm.emission = Color.from_hsv(fmod(Time.get_ticks_msec() / 4000.0, 1.0), 0.5, 1.0)
	var sig: Node3D = world.refs["walk_signal"]
	var sm: StandardMaterial3D = (sig.get_child(0) as MeshInstance3D).material_override
	var walk := fmod(clock.minute, 4.0) < 2.0
	sm.albedo_color = WorldBuilder.NEON_LIME if walk else Color(1.0, 0.35, 0.2)
	sm.emission = sm.albedo_color

func _unhandled_input(event: InputEvent) -> void:
	if terminal.is_open:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _update_focus() -> void:
	_focus = ""
	if _hint_override != "":
		hud_hint.text = _hint_override
		return
	if beats.busy():
		hud_hint.text = ""
		return
	var p := player.global_position
	if player.seated:
		hud_hint.text = "[E] get up"
		_focus = "couch"
		return
	var f := beats.focus()
	if not f.is_empty():
		_focus = "beat:" + f[0]
		hud_hint.text = f[1]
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
	if _focus.begins_with("beat:"):
		beats.interact(_focus.substr(5))
	elif _focus == "pc":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		player.frozen = true
		terminal.open()
	elif _focus == "couch":
		if player.seated:
			player.stand_up(world.refs["couch_seat"] + Vector3(0, 0.1, 0))
		else:
			player.sit_at(world.refs["couch_sit_pos"], PI)
			say("JULES", "This couch is hideous. It's perfect.")
	elif _focus.begins_with("npc:"):
		var n := npc(_focus.substr(4))
		if n == null:
			return
		if n.npc_name == "Mara" and state.withdrawn("Mara", beats.abs_min()):
			say("MARA", "I'm working. Just... not for you today.")
			return
		var line := n.current_line(clock.minute)
		if n.npc_name == "Mara" and state.tier("Mara") != "Scripted":
			line = "Jules! " + line
		if n.npc_name.begins_with("Theo") and state.flags["couch_choice"] == "wrestle":
			line = "You and that couch. Respect. " + line
		if n.arrived():
			state.qualify(n.npc_name, "talk", beats.shift_key(n.npc_name))
		n.say_anim(2.5)
		say(n.npc_name, line)

# ---------- automation: smoke test, screenshots, tour ----------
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

func _check(errors: Array, cond: bool, what: String) -> void:
	if not cond:
		errors.append(what)

func _smoke() -> void:
	for i in 20:
		await get_tree().process_frame
	var e: Array[String] = []
	_check(e, npcs.size() >= 4, "npcs")
	for n in npcs:
		for s in n.schedule:
			_check(e, world.spots.has(s[1]), "bad spot " + str(s[1]))
	# no-stalking guardrail: schedules only name spots, never the player
	for n in npcs:
		for s in n.schedule:
			_check(e, not "player" in str(s[1]) and not "jules" in str(s[1]).to_lower(), "schedule targets player")
	# Moving Day override: Day 1 evening Mara is on the landing; Day 2 she's at the cafe
	var mara := npc("Mara")
	mara.day = 1
	_check(e, mara.target_spot(19 * 60) == "landing" and mara.target_spot(22 * 60 + 10) == "cafe_counter", "moving day override")
	mara.day = 2
	_check(e, mara.target_spot(19 * 60) == "cafe_counter", "override is day 1 only")
	mara.day = clock.day
	# couch choice -> lasting effect
	beats.start_couch_choice()
	beats.menu.pick(1)
	_check(e, state.flags["couch_choice"] == "sit" and state.flags["latte_bet"] == "jules_owes", "couch sit")
	_check(e, world.refs["landing_couch"].visible and not world.refs["couch"].visible, "couch placement")
	beats.mode = ""
	player.stand_up(Vector3(2, 0.1, -1.5))
	for n in npcs:
		n.release()
	# bus timetable: last bus dwells 23:42-23:45 and is gone after
	_check(e, beats.dwelling_run(23 * 60 + 43) == Beats.LAST_BUS, "last bus dwell")
	_check(e, beats.dwelling_run(23 * 60 + 46) == -1 and beats.last_bus_gone(23 * 60 + 50), "last bus gone")
	_check(e, beats.bus_position(23 * 60 + 58).x < -100.0, "bus hidden after last run")
	# fixed-clock workshop
	clock.minute = 10 * 60 + 20
	_check(e, beats.workshop_start() == "" and clock.paused, "workshop start")
	clock.advance(0.0)
	var fb := beats.workshop_done("The clipboard count shows closers at Cafe Row ride; the sensor is broken.")
	_check(e, absf(clock.minute - 660.0) < 0.01 and not clock.paused and "strong" in fb, "workshop fixed clock")
	_check(e, beats.workshop_start() != "", "one workshop per day")
	# Mara tiers + one qualifying visit per shift
	var st := GameState.new()
	st.qualify("Mara", "order", "1:a")
	st.qualify("Mara", "order", "1:a")
	_check(e, st.r("Mara")["visits"] == 1, "one visit per shift")
	st.qualify("Mara", "talk", "1:b")
	st.qualify("Mara", "lunch", "2:a")
	_check(e, st.tier("Mara") == "Familiar", "familiar tier")
	# railing: pile-on makes Mara withdraw for a day
	clock.minute = 18 * 60
	_check(e, beats.railing_window(), "railing window")
	beats._resolve_railing(2)
	_check(e, state.withdrawn("Mara", beats.abs_min() + 60.0) and not state.withdrawn("Mara", beats.abs_min() + 1500.0), "boundary")
	# save / load round trip
	state.flags["athletic"] = 7
	var saved := state.save(clock, Vector3(1, 2, 3), 0.5)
	var st2 := GameState.new()
	var d := st2.load_save()
	_check(e, saved and st2.flags["athletic"] == 7 and st2.flags["railing"] == "pile_on" and int(d["day"]) == clock.day, "save/load")
	GameState.delete_save()
	print("SMOKE ", "OK" if e.is_empty() else "FAIL " + str(e), " npcs=", npcs.size(), " spots=", world.spots.size())
	get_tree().quit(0 if e.is_empty() else 1)

func _shot(path: String, frames := 10) -> void:
	for i in frames:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)

func _set_time(m: float) -> void:
	clock.minute = m
	clock.apply()
	for n in npcs:
		n.release()
	place_npcs()

func _cam(pos: Vector3, yaw: float, pitch: float, dist: float) -> void:
	player.stand_up(pos)
	player.yaw = yaw
	player.pitch = pitch
	player.spring.spring_length = dist

func _take_screenshots() -> void:
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-slice")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	GameState.delete_save()
	# 06 couch choice right after the intro
	beats.start_couch_choice()
	player.spring.spring_length = 5.5
	await _shot(dir.path_join("06_couch_choice.png"), 20)
	beats.menu.pick(1)
	await _shot(dir.path_join("07_sit_and_meet_neighbor.png"), 40)
	beats.mode = ""
	for n in npcs:
		n.release()
	# 08 street by day
	_set_time(12 * 60 + 20)
	_cam(Vector3(4, 0.1, 1.8), 0.25, -0.3, 14.0)
	await _shot(dir.path_join("08_cafe_row_street_day.png"))
	# 09 laundromat interior
	_set_time(10 * 60 + 40)
	_cam(Vector3(-1.0, 0.1, -9.5), -0.4, -0.35, 4.5)
	await _shot(dir.path_join("09_laundromat_interior.png"))
	# 10 apartment rooms (dollhouse view)
	_set_time(20 * 60 + 40)
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	_cam(Vector3(0, WorldBuilder.FLOOR_Y + 0.1, -7.5), 0.0, -0.95, 9.0)
	await _shot(dir.path_join("10_apartment_rooms.png"))
	# 11 cafe interior: lunch with Mara
	_set_time(12 * 60 + 5)
	for i in 5:
		await get_tree().process_frame
	beats._lunch_choice(0)
	player.yaw = 2.6
	player.pitch = -0.4
	player.spring.spring_length = 4.5
	await _shot(dir.path_join("11_cafe_lunch_with_mara.png"), 30)
	beats.mode = ""
	player.stand_up(Vector3(15, 0.1, -6))
	# 12 bag on the railing (menu)
	_set_time(18 * 60 + 30)
	_cam(Vector3(16.2, 0.1, -1.2), 0.9, -0.25, 5.0)
	await _shot(dir.path_join("12_bag_on_the_railing.png"), 20)
	beats.interact("railing")
	await _shot(dir.path_join("13_railing_choice.png"), 10)
	beats.menu.pick(0)
	player.global_position = Vector3(17.3, 0.1, -1.0)
	for i in 30:
		await get_tree().process_frame
	await _shot(dir.path_join("14_punch_up.png"), 1)
	beats.mode = ""
	# 15 last bus ride with Mara
	_set_time(23 * 60 + 43)
	_cam(Vector3(-11.5, 0.1, -0.6), 1.3, -0.2, 6.0)
	await _shot(dir.path_join("15_last_bus_boarding.png"), 15)
	beats.interact("bus")
	for i in 150:
		await get_tree().process_frame
	await _shot(dir.path_join("16_last_bus_ride_with_mara.png"), 1)
	beats._end_ride()
	# 17 missed it: it's gone
	_set_time(23 * 60 + 52)
	_cam(Vector3(-12.5, 0.1, -1.8), 0.9, -0.2, 5.5)
	beats.interact("stop")
	await _shot(dir.path_join("17_last_bus_gone.png"), 15)
	# 18 character lineup
	_set_time(15 * 60)
	var line := [npc("Mara"), npc("Dot*"), npc("Rex*"), npc("Theo* (3A)")]
	for i in line.size():
		line[i].scene_place(Vector3(-2.2 + i * 1.3, 0, -2.2), "bench", 0.0)
	_cam(Vector3(0.2, 0.1, -2.6), 0.0, -0.12, 4.6)
	player.model.rotation.y = 0.0
	await _shot(dir.path_join("18_character_lineup.png"), 15)
	# 19 workshop on the PC (fixed clock)
	_set_time(10 * 60 + 15)
	_cam(world.refs["pc"] + Vector3(0, 0.1, 0.3), 0.6, -0.6, 5.0)
	terminal.open()
	terminal.run_command("workshop")
	await _shot(dir.path_join("19_workshop_fixed_clock.png"), 20)
	terminal.close()
	GameState.delete_save()
	get_tree().quit()

# --- tour: a ~44 s walkthrough for Movie Maker ---
const TOUR := [
	# [start, end, minute_from, minute_to, cam_from, cam_to, look_from, look_to, title]
	[0.0, 6.0, 12 * 60 + 5, 12 * 60 + 12, Vector3(-22, 6, 10), Vector3(22, 4.5, 9), Vector3(-10, 1.5, -5), Vector3(14, 2, -6), "FIRST ZONE · CAFE ROW"],
	[6.0, 12.0, 10 * 60 + 30, 10 * 60 + 36, Vector3(4.5, 2.2, -5.0), Vector3(-3.5, 2.0, -5.5), Vector3(0, 1.0, -13), Vector3(-4, 1.2, -10), "Harbor Coin Laundry · Dot* on shift"],
	[12.0, 19.0, 20 * 60 + 30, 20 * 60 + 40, Vector3(6, 9.5, -1.5), Vector3(-5, 9.0, -3.0), Vector3(1, 3.5, -10), Vector3(-2, 3.5, -10), "Jules's apartment · bedroom + PC · bath · kitchen · living room"],
	[19.0, 26.0, 12 * 60 + 8, 12 * 60 + 14, Vector3(18.8, 2.3, -4.8), Vector3(12.0, 2.3, -4.8), Vector3(15, 1.0, -10), Vector3(12.5, 0.9, -7), "Cafe Row Coffee · lunch with Mara (fixed clock: workshop ends 11:00 sharp)"],
	[26.0, 32.0, 18 * 60 + 30, 18 * 60 + 36, Vector3(22, 2.0, 2.5), Vector3(20, 1.8, 0.8), Vector3(18.4, 1.0, -3), Vector3(18.2, 1.0, -3), "Cafe steps · the bag on the railing"],
	[32.0, 44.0, 23 * 60 + 39, 23 * 60 + 47, Vector3(-5.5, 2.0, -2.8), Vector3(-6.5, 3.5, -3.6), Vector3(-13, 1.5, 0), Vector3(-12, 1.5, 1.5), "Cafe Row stop · LAST BUS 23:45 — miss it and it's gone"],
]
var _tour_seg := -1
var tour_title: Label

func _tour_start() -> void:
	GameState.delete_save()
	hud_help.visible = false
	clock.paused = true
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	tour_cam = Camera3D.new()
	tour_cam.fov = 60.0
	add_child(tour_cam)
	tour_cam.current = true
	player.set_physics_process(false)
	tour_title = _bottom(hud_clock.get_parent(), -190, 30, Color(1.0, 0.35, 0.8))
	fade.color.a = 1.0

func _tour_tick(delta: float) -> void:
	_tour_t += delta
	var seg := -1
	for i in TOUR.size():
		if _tour_t >= TOUR[i][0] and _tour_t < TOUR[i][1]:
			seg = i
	if seg == -1:
		get_tree().quit()
		return
	var s: Array = TOUR[seg]
	var u := clampf((_tour_t - s[0]) / (s[1] - s[0]), 0.0, 1.0)
	var su := u * u * (3.0 - 2.0 * u)
	clock.minute = lerpf(s[2], s[3], u)
	clock.apply()
	if seg != _tour_seg:
		_tour_seg = seg
		place_npcs()
		tour_title.text = s[8]
		if seg == 1:
			player.global_position = Vector3(-2.0, 0, -6.5)
		elif seg == 2:
			player.global_position = world.refs["pc"]
		elif seg == 3:
			player.global_position = Vector3(14.0, 0, -7.6)
		elif seg == 4:
			player.global_position = Vector3(15.0, 0, -1.2)
		elif seg == 5:
			player.global_position = Vector3(-10.0, 0, -1.6)
	if seg == 0:
		player.global_position = Vector3(lerpf(-8, 10, u), 0, -1.6)
		player.model.rotation.y = PI / 2
		player.model.animate(delta, 3.6)
	else:
		player.model.animate(delta, 0.0)
	if seg == 4 and fmod(_tour_t, 3.0) < delta:
		say("TANNER* (senior)" if int(_tour_t / 3.0) % 2 == 0 else "PIP* (first-year)", "Jump for it, freshman!" if int(_tour_t / 3.0) % 2 == 0 else "C'mon, my laptop's in there...")
	if seg == 3 and absf(_tour_t - 20.0) < delta:
		say("MARA", "Workshop out at eleven sharp, right? See — fixed clock. You still made lunch.")
	if seg == 5 and absf(_tour_t - 40.5) < delta:
		say("TIMETABLE", "The last bus left at 23:45. It's gone. Next bus 06:10.")
	tour_cam.global_position = s[4].lerp(s[5], su)
	tour_cam.look_at(s[6].lerp(s[7], su), Vector3.UP)
	var edge := minf(_tour_t - s[0], s[1] - _tour_t)
	fade.color.a = clampf(1.0 - edge / 0.45, 0.0, 1.0) if seg != 0 or _tour_t > 0.5 else 1.0 - _tour_t / 0.5
