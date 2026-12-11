class_name DayOne
extends Node
## v10: FIRST DAY, Jules's first day of term in Harbor End / Harbor State (Issac, Dec 5, 11:42 AM:
## "think of the first mission of bully, and how we want the character to have the day in the
## college town"). Structure only is borrowed (docs/research/first_day_mission_research.md):
## an off-the-clock start, one new control per beat, a guide who waits AHEAD (never follows),
## the clock switching on at the first-class bell, and real free time on day one.
## Everything here is original: names, lines, places. PG, sandboxed, punching up.

const STEPS := [
	{"id": "unpack", "title": "Unpack a little", "goal": "Put 2 things away from the boxes. A gold outline shows where each goes.", "teach": "WASD walk (a brisk walk is the default) · [E] use · pick up · put down"},
	{"id": "phone", "title": "Grab your phone + student ID", "goal": "They're charging on the desk by your PC.", "teach": "[J] open / close this day planner"},
	{"id": "bus", "title": "Catch the 07:40 up the Hill", "goal": "Downstairs, out the door, left to the Cafe Row stop. Mara's out front.", "teach": "hold [Shift] = jog"},
	{"id": "tour", "title": "Find Ione, your orientation guide", "goal": "She waits ahead at each stop. Catch up and she moves on.", "teach": "tap [Shift], then hold it = SPRINT (let go to skid) · signposts point the way"},
	{"id": "class", "title": "First class: Intro to Python", "goal": "Computer Lab, Annex B. Your seat has the gold square.", "teach": "[1] [2] [3] (or W/S + E) answer"},
	{"id": "dive", "title": "Dive Lab: a Training Room taste", "goal": "Dive Lab, west end of the Hill. Lie back in a rig, pick Training.", "teach": "[B] soft marker on/off · in the sim: mouse aim, click pulse, right-click focus"},
	{"id": "roam", "title": "Free time in Harbor End", "goal": "Three small first-day finds (all optional). Golden hour starts 18:30.", "teach": "[M] town map · [Q] skateboard · [T] skip an hour"},
	{"id": "home", "title": "Home before the last bus (23:45)", "goal": "Back to your room over the laundromat. Sleep: it saves.", "teach": "[E] at your bed: sleep + save"},
]
const FINDS := {
	"latte": "Settle the latte bet at Mara's counter (Cafe Row)",
	"gull": "Win (or lose) a staring contest with a gull (boardwalk, Mill Square or the Hill edge)",
	"lookout": "Walk out to the Cedar Ridge outskirts (east of town)",
}
# Dec 10 pacing P1-3: the HUD card shows the finds as one short chips row (the full lines stay in hud_lines() and the planner)
const FIND_SHORT := {"latte": "Mara's latte bet", "gull": "gull stare-down", "lookout": "Cedar Ridge"}
# Dec 10 pacing P1-4: the classes the "class" step accepts, in the order the HUD names them
const DAY1_CLASSES := ["python", "workshop_demo", "comp"]
# Show each new task briefly. The planner can reopen the card at any time.
const TEACH_S := 8.0
const START_MIN := 7 * 60 + 30
const BELL_MIN := 8 * 60 + 15
const GOLDEN_MIN := 18 * 60 + 30
const LAST_BUS_GONE := 23 * 60 + 45
const BUS_STOP := Vector3(-13.5, 0, 2.6)
const HILL_STOP := Vector3(141.5, 0, -200.0)
# Ione waits at these points, in order (x, z). Ground height comes from TownData.
const TOUR_PTS := [Vector2(139.0, -197.0), Vector2(86.0, -174.0), Vector2(104.0, -165.0)]
const TOUR_LINES := [
	["IONE", "You're Jules? Off-campus kid, laundromat penthouse. I'm Ione, orientation. I walk ahead, you catch up. Tap-tap-hold Shift if you fall behind. Nobody gets lost. Probably."],
	["IONE", "The quad. Every signpost here points somewhere useful, except the one that says DESTINY. Classics club prank. Ignore it. Or don't."],
	["IONE", "Annex B. Computer Lab. Prof. Ada starts at 08:30 sharp. Not 08:31. She owns a sundial and she is not afraid to use it."],
]
const ARROWS := ["↑", "↗", "→", "↘", "↓", "↙", "←", "↖"]

var main: Node
var state: GameState
var clock: DayNight
var player: CharacterBody3D
var root: Node3D
var guide: PersonModel
var _g_idx := 0
var _g_walking := false
var _g_said := -1
var beacon: Node3D
var phone_prop: Node3D
var signs: Array[Label3D] = []
var marker_on := true
var demo_hidden := false      # clips: hide the tracker panel
var planner_open := false
var _planner_t := 0.0
var _placed0 := 0
var _dive_mark := 0
var _gull_t := 0.0
var _mara_waved := false
var _last_bus_warned := false
var _golden_said := false
var log_events: Array = []
var teach_t := 0.0
var goal_cap := 2
var _last_goal := ""
# HUD
var panel: PanelContainer
var l_title: Label
var l_goal: Label
var l_teach: Label
var l_way: Label
var l_plan: Label

func setup(m: Node) -> DayOne:
	main = m
	state = m.state
	clock = m.clock
	player = m.player
	root = Node3D.new()
	root.name = "DayOne"
	m.add_child(root)
	for a in [["planner", KEY_J], ["marker", KEY_B]]:
		if not InputMap.has_action(a[0]):
			InputMap.add_action(a[0])
			var ev := InputEventKey.new()
			ev.physical_keycode = a[1]
			InputMap.action_add_event(a[0], ev)
	_build_guide()
	_build_beacon()
	_build_phone()
	_build_signposts()
	_build_welcome()
	_build_hud()
	return self

# ------------------------------------------------------------------ state
func step() -> int:
	return int(state.flags.get("day1_step", -1))

func active() -> bool:
	return step() >= 0 and step() < STEPS.size() and not bool(state.flags.get("day1_done", false))

func step_id() -> String:
	return STEPS[step()]["id"] if active() else ""

func finds() -> Array:
	if not state.flags.has("day1_finds"):
		state.flags["day1_finds"] = []
	return state.flags["day1_finds"]

func off_clock() -> bool:
	return active() and step() <= 3

## New day-one run: 07:30 in Jules's room, clock off until the first-class bell.
func begin() -> void:
	if state.flags.get("couch_choice", "") == "":
		state.flags["couch_choice"] = "sit"
		main.beats.apply_couch_state()
	state.flags["day1_step"] = 0
	state.flags["day1_done"] = false
	state.flags["day1_finds"] = []
	state.flags["has_phone"] = false
	clock.minute = float(START_MIN)
	clock.apply()
	clock.paused = true
	Meters.open_day(state, 1, float(START_MIN))   # v11: the summary card's day
	main.place_npcs()
	player.stand_up(main.world.refs["bed"] + Vector3(0.3, 0.2, 0.9))
	phone_prop.visible = true
	_enter_step(0)
	main.fade_flash()
	main.toast("FIRST DAY · Harbor State, first-years. The clock is off until the first-class bell. Nothing here is timed yet.")
	log_events.append(["begin", clock.day])

func _enter_step(i: int) -> void:
	state.flags["day1_step"] = i
	log_events.append(["step", STEPS[i]["id"] if i < STEPS.size() else "done"])
	if i >= STEPS.size():
		return
	var s: Dictionary = STEPS[i]
	teach_t = TEACH_S
	match s["id"]:
		"unpack":
			_placed0 = main.unpack.placed_ids().size()
		"class":
			Meters.saw(state, "Ione", "The Hill tour. She walked ahead; you caught up.")
			NpcMemory.tag(state, "Ione", "tour_done")
		"tour":
			_g_idx = 0
			_g_said = -1
			_g_walking = false
			_place_guide(TOUR_PTS[0])
			guide.visible = true
		"dive":
			_dive_mark = main.dive.log_events.size()
		"roam":
			_golden_said = false
	main.amb.play("res://audio/ui_blip.wav")

func advance() -> void:
	var i := step() + 1
	if i < STEPS.size():
		main.toast("NEXT: %s" % STEPS[i]["title"])
	_enter_step(i)

func complete() -> void:
	state.flags["day1_done"] = true
	state.flags["day1_step"] = STEPS.size()
	guide.visible = false
	beacon.visible = false
	log_events.append(["done", finds().size()])
	set_planner(false)
	main.toast("First day done. Day two starts at 07:00.")

## Beats calls this when Jules sleeps (before the save).
func on_slept() -> void:
	if active() and step() >= 6:
		complete()
	elif step() < 0 and clock.day >= 2 and state.flags.get("couch_choice", "") != "":
		begin()

func sync_after_load() -> void:
	set_planner(false)
	_last_goal = ""
	guide.visible = active() and step_id() == "tour"
	if guide.visible:
		_place_guide(TOUR_PTS[_g_idx])
	phone_prop.visible = not bool(state.flags.get("has_phone", false)) and active()
	if off_clock():
		clock.paused = true

# ------------------------------------------------------------------ focus / interact (beats chain)
func focus(p: Vector3) -> Array:
	if not active():
		return []
	match step_id():
		"phone":
			if phone_prop.visible and p.distance_to(phone_prop.global_position) < 1.5:
				return ["day1:phone", "[E] grab your phone + student ID"]
		"bus":
			if Vector2(p.x - BUS_STOP.x, p.z - BUS_STOP.z).length() < 3.2 and p.y < 2.0:
				return ["day1:bus", "[E] hop on the 07:40 to College Hill"]
		"roam":
			if not "latte" in finds() and p.distance_to(main.world.refs["cafe_counter_front"]) < 2.0:
				return ["day1:latte", "[E] settle the latte bet with Mara"]
	return []

func interact(key: String) -> void:
	match key:
		"day1:phone":
			take_phone()
		"day1:bus":
			ride_up()
		"day1:latte":
			settle_latte()

func take_phone() -> void:
	phone_prop.visible = false
	state.flags["has_phone"] = true
	main.say("PHONE", "CampusOS Pocket: schedule synced. STUDENT ID · JULES · first-year · Harbor State. Photo: blinking. Classic.")
	set_planner(true, 6.0)
	advance()

func ride_up() -> void:
	main.fade_flash()
	main.npc("Mara").release()
	player.stand_up(_ground3(HILL_STOP.x, HILL_STOP.z) + Vector3(0, 0.15, 0))
	player.yaw = PI * 0.5
	main.place_npcs()
	main.toast("Harbor Transit · COLLEGE HILL. The bus sighs, the doors fold, a gull on the roof looks unimpressed.")
	log_events.append(["arrive_hill"])
	advance()

func settle_latte() -> void:
	var bet: String = str(state.flags.get("latte_bet", ""))
	if bet == "mara_owes":
		main.say("MARA", "Couch champion! One latte, on the house. I pay my debts. Eventually. Today, actually.")
	elif bet == "jules_owes":
		Meters.money(state, "Latte debt, paid", -4)
		main.say("MARA", "A man of his word. Four bucks. Oat milk's extra, but I'll allow it, because the couch.")
	else:
		Meters.money(state, "First latte of term", -4)
		main.say("MARA", "First latte of term. That's practically a tradition. It is now, anyway.")
	Meters.saw(state, "Mara", "Cafe counter. The latte bet, settled.")
	MacroSkills.record(state, "meet", clock.day, "mara")
	NpcMemory.tag(state, "Mara", "latte_bet")
	Needs.apply(state, {"energy": 8.0, "hunger": 4.0})     # Phase 1: a latte is a latte
	_find("latte")

func _find(id: String) -> void:
	if id in finds():
		return
	finds().append(id)
	log_events.append(["find", id])
	var lines := {"latte": "FIRST-DAY FIND: the latte bet is settled. Mara remembers. Mara always remembers.",
		"gull": "FIRST-DAY FIND: staring contest with a gull. You lost, with dignity. It now considers you a rival.",
		"lookout": "FIRST-DAY FIND: Cedar Ridge. From out here the whole town fits behind your thumb."}
	main.toast(lines[id])
	main.amb.play("res://audio/ui_blip.wav")

# ------------------------------------------------------------------ per-frame
func tick(delta: float) -> void:
	_keys()
	if not active():
		panel.visible = false
		beacon.visible = false
		return
	var p := player.global_position
	var sid := step_id()
	match sid:
		"unpack":
			if main.unpack.all_done() or main.unpack.placed_ids().size() >= _placed0 + 2:
				main.say("JULES", "Two things unpacked. That's a home now. Legally.")
				advance()
		"bus":
			_mara_tick(p)
		"tour":
			_guide_tick(delta, p)
		"class":
			if _any_class_done():
				main.say("PROF. ADA*", "First credit, first-year. The Dive Lab is open till late. Go see what all the fuss is about.")
				advance()
		"dive":
			for i in range(_dive_mark, main.dive.log_events.size()):
				var ev: Array = main.dive.log_events[i]
				if ev[0] == "result" and ev[1] == "training":
					main.say("BRAM", "Not bad, trainee. Full Dives are for people with six credits and a signed waiver. Come back with both.")
					advance()
					break
		"roam":
			_finds_tick(delta, p)
			if clock.minute >= GOLDEN_MIN:
				main.toast("GOLDEN HOUR. Harbor End goes amber. Head home before the last bus at 23:45.")
				advance()
		"home":
			_finds_tick(delta, p)
			if clock.minute >= LAST_BUS_GONE and not _last_bus_warned and p.distance_to(main.world.refs["bed"]) > 40.0:
				_last_bus_warned = true
				main.toast("The 23:45 left without you. Harbor End's a walking town. Your bed's over the laundromat (no penalty, just sore feet).")
	_update_beacon()
	_update_hud()

func _keys() -> void:
	if main.photo and main.photo.active:
		return
	if main.terminal and main.terminal.is_open:
		return
	if Input.is_action_just_pressed("planner"):
		set_planner(not planner_open)
	if Input.is_action_just_pressed("marker"):
		set_marker(not marker_on)

func set_planner(on: bool, secs := 0.0) -> void:
	planner_open = on
	_planner_t = secs

func set_marker(on: bool) -> void:
	marker_on = on
	if on:
		teach_t = TEACH_S
	main.toast("Marker on." if on else "Marker off.")

func _any_class_done() -> bool:
	for c in Academy.CLASSES:
		if main.academy.done_today(c["id"]):
			return true
	return false

func _mara_tick(p: Vector3) -> void:
	if _mara_waved or p.y > 2.0:
		return
	if Vector2(p.x - BUS_STOP.x, p.z - BUS_STOP.z).length() < 26.0:
		_mara_waved = true
		var mara: TownNPC = main.npc("Mara")
		if mara:
			mara.scene_place(Vector3(-9.0, 0, 1.4), "cafe_steps", -PI * 0.5)
			mara.visible = true
			mara.model.gesture(1.0)
		main.say("MARA", "Morning, new kid! The 07:40 up the Hill is the one with the gull on the roof. RUN! (It'll wait. It won't tell you that.)")

func _finds_tick(delta: float, p: Vector3) -> void:
	if not "lookout" in finds() and main.district_at(p) == "Cedar Ridge Outskirts":
		_find("lookout")
	if not "gull" in finds():
		var near := false
		for g in main.gulls.gulls:
			var gn: Node3D = g["node"]
			if gn.global_position.distance_to(p) < 7.0:
				near = true
		_gull_t = _gull_t + delta if near else 0.0
		if _gull_t > 3.0:
			_find("gull")

# ------------------------------------------------------------------ the guide (waits ahead, never follows)
func _build_guide() -> void:
	guide = PersonModel.new()
	var look := {"body_color": Color(0.16, 0.5, 0.48), "outfit": "jacket", "hair_style": "short", "skin": Color(0.5, 0.33, 0.24),
		"hair": Color(0.85, 0.42, 0.14), "accent": Color(1.0, 0.85, 0.3), "accessory": "headphones"}
	for k in look:
		guide.set(k, look[k])
	guide.display_name = "IONE · orientation"
	guide.build()
	guide.visible = false
	root.add_child(guide)

func _ground3(x: float, z: float) -> Vector3:
	return Vector3(x, TownData.ground_y(x, z), z)

func _place_guide(pt: Vector2) -> void:
	guide.position = _ground3(pt.x, pt.y)

func _guide_tick(delta: float, p: Vector3) -> void:
	var d := guide.position.distance_to(p)
	if _g_walking:
		var tgt := _ground3(TOUR_PTS[_g_idx].x, TOUR_PTS[_g_idx].y)
		var to := tgt - guide.position
		var spd := 1.6 if d < 22.0 else 0.0     # a brisk walk (Jules can jog past); too far ahead? she waits
		if to.length() < 0.3:
			guide.position = tgt
			_g_walking = false
		elif spd > 0.0:
			guide.position += to.normalized() * minf(spd * delta, to.length())
			guide.position.y = TownData.ground_y(guide.position.x, guide.position.z)
			guide.rotation.y = lerp_angle(guide.rotation.y, atan2(to.x, to.z), 8.0 * delta)
		guide.animate(delta, spd)
		return
	# waiting at a point: turn to face Jules, talk when Jules arrives
	var fp := p - guide.position
	guide.rotation.y = lerp_angle(guide.rotation.y, atan2(fp.x, fp.z), 4.0 * delta)
	guide.animate(delta, 0.0)
	if d < 6.0 and _g_said < _g_idx:
		_g_said = _g_idx
		main.say(TOUR_LINES[_g_idx][0], TOUR_LINES[_g_idx][1])
		guide.gesture(1.0)
		log_events.append(["guide", _g_idx])
		if _g_idx == 1:
			main.toast("The quad signpost says YOU ARE HERE (it's right). [M] opens the town map any time.")
		if _g_idx < TOUR_PTS.size() - 1:
			_g_idx += 1
			_g_walking = true
		else:
			_bell()

func _bell() -> void:
	clock.minute = float(BELL_MIN)
	clock.apply()
	clock.paused = false
	main.place_npcs()
	if ResourceLoader.exists("res://audio/sfx/lab/lab_check_pass_soft.ogg"):
		main.amb.play("res://audio/sfx/lab/lab_check_pass_soft.ogg")
	main.toast("BELL · Intro to Python at 08:30. Check the planner for the time.")
	log_events.append(["bell", clock.minute])
	guide.visible = false
	advance()

# ------------------------------------------------------------------ props, signposts, beacon
func _build_phone() -> void:
	var w: WorldBuilder = main.world
	phone_prop = Node3D.new()
	phone_prop.name = "Day1Phone"
	root.add_child(phone_prop)
	phone_prop.position = Vector3(-4.0, WorldBuilder.FLOOR_Y + 0.86, -12.95)
	w.box(phone_prop, Vector3(0.08, 0.012, 0.16), Vector3.ZERO, Color(0.08, 0.08, 0.1), false, 0.0)
	w.box(phone_prop, Vector3(0.068, 0.002, 0.14), Vector3(0, 0.007, 0), Color(0.2, 0.95, 1.0), false, 1.2)
	w.box(phone_prop, Vector3(0.086, 0.004, 0.054), Vector3(0.14, 0.0, 0.02), Color(0.95, 0.92, 0.85), false, 0.0, Vector3(0, 12, 0))
	w.box(phone_prop, Vector3(0.024, 0.002, 0.03), Vector3(0.125, 0.003, 0.02), Color(0.9, 0.3, 0.55), false, 0.3, Vector3(0, 12, 0))
	phone_prop.visible = false

## Wayfinding signposts (original): a post with arrow boards at the places Day 1 goes.
func _build_signposts() -> void:
	var defs := [
		[Vector2(-20.2, -0.8), 90.0, "◀ COLLEGE HILL BUS\nHarbor State · every 30 min\nLAST BUS 23:45"],
		[Vector2(144.5, -203.5), 180.0, "▲ QUAD · ANNEX B ▶\n◀ DIVE LAB · CEDAR HALL\n▼ BUS TO TOWN"],
		[Vector2(88.5, -177.0), 160.0, "YOU ARE HERE: THE QUAD\n▶ ANNEX B (Computer Lab)\n◀ LEARNING COMMONS · DIVE LAB"],
		[Vector2(40.0, -205.0), 200.0, "◀ DIVE LAB (Maker Lab)\n▶ QUAD"],
		[Vector2(72.5, -22.0), 30.0, "◀ BOARDWALK · PIER END\n▲ COLLEGE HILL\n▶ CEDAR RIDGE"],
		[Vector2(158.0, 2.0), 270.0, "▶ CEDAR RIDGE OUTSKIRTS\n◀ OLD MILL SQUARE"],
	]
	var w: WorldBuilder = main.world
	for d in defs:
		var pt: Vector2 = d[0]
		var base := _ground3(pt.x, pt.y)
		var post := Node3D.new()
		post.position = base
		post.rotation_degrees.y = float(d[1])
		root.add_child(post)
		w.box(post, Vector3(0.12, 2.6, 0.12), Vector3(0, 1.3, 0), Color(0.18, 0.2, 0.26), true)
		w.box(post, Vector3(1.9, 0.86, 0.06), Vector3(0, 2.25, 0), Color(0.12, 0.3, 0.34), false)
		w.box(post, Vector3(1.96, 0.05, 0.08), Vector3(0, 2.7, 0), Color(1.0, 0.8, 0.35), false, 0.6)   # gold cap
		var l := w.make_sign(post, str(d[2]), Vector3(0, 2.25, 0.04), Color(1.0, 0.95, 0.85), 22, 0.0)
		l.double_sided = true
		signs.append(l)

## Welcome-week dressing on the spots Day 1 shows most (original): a banner at the College Hill
## stop, bunting over the quad path and along Cafe Row, a chalkboard by the cafe. One merged mesh
## per spot (ArtKit), no lights, no shadows from the flags.
func _build_welcome() -> void:
	var w: WorldBuilder = main.world
	var cols := [Color(1.0, 0.8, 0.25), Color(0.2, 0.85, 0.95), Color(1.0, 0.45, 0.4), Color(0.95, 0.93, 0.85), Color(0.55, 0.85, 0.45)]
	var runs := [
		[Vector2(132.0, -207.0), Vector2(132.0, -193.0), 4.6],     # College Hill stop, across the path
		[Vector2(70.0, -178.0), Vector2(98.0, -178.0), 4.4],        # the quad path
		[Vector2(-30.0, 5.2), Vector2(30.0, 5.2), 5.2],             # Cafe Row, along the shop fronts
	]
	for r in runs:
		var a2: Vector2 = r[0]
		var b2: Vector2 = r[1]
		var h: float = r[2]
		var a := _ground3(a2.x, a2.y)
		var b := _ground3(b2.x, b2.y)
		var kit := ArtKit.new()
		for e in [a, b]:
			kit.box(e + Vector3(0, h * 0.5, 0), Vector3(0.12, h, 0.12), Color(0.2, 0.22, 0.28))
			kit.box(e + Vector3(0, h + 0.05, 0), Vector3(0.22, 0.1, 0.22), Color(1.0, 0.8, 0.25))
		var n := int(a.distance_to(b) / 0.9)
		var dir := (b - a).normalized()
		var yaw := atan2(dir.x, dir.z)
		for i in range(1, n):
			var k := float(i) / float(n)
			var q := a.lerp(b, k)
			q.y += h - 0.15 - sin(k * PI) * 0.9                    # a soft sag
			kit.box_yaw(q, Vector3(0.03, 0.03, 0.9), Color(0.25, 0.25, 0.3), yaw)
			kit.box_yaw(q - Vector3(0, 0.22, 0), Vector3(0.02, 0.38, 0.36), cols[i % cols.size()], yaw)
		var holder := Node3D.new()
		root.add_child(holder)
		var mi := kit.commit(holder, ArtKit.vc_mat(0.8), false)
		if mi:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# banner at the College Hill stop
	var bp := _ground3(132.0, -200.0)
	var ban := Node3D.new()
	ban.position = bp + Vector3(0, 3.3, 0)
	ban.rotation_degrees.y = 90.0
	root.add_child(ban)
	w.box(ban, Vector3(6.0, 1.0, 0.05), Vector3.ZERO, Color(0.12, 0.3, 0.34), false)
	w.box(ban, Vector3(6.1, 0.08, 0.07), Vector3(0, 0.52, 0), Color(1.0, 0.8, 0.35), false, 0.5)
	var bl := w.make_sign(ban, "WELCOME, FIRST-YEARS · HARBOR STATE", Vector3(0, 0, 0.04), Color(1.0, 0.95, 0.85), 34, 0.0)
	bl.double_sided = true
	# chalkboard by the cafe steps
	var cb := Node3D.new()
	cb.position = _ground3(13.2, 3.4)
	cb.rotation_degrees.y = 20.0
	root.add_child(cb)
	w.box(cb, Vector3(0.7, 1.0, 0.05), Vector3(0, 0.62, 0), Color(0.1, 0.13, 0.12), true, 0.0, Vector3(-8, 0, 0))
	w.box(cb, Vector3(0.78, 0.06, 0.08), Vector3(0, 1.14, -0.07), Color(0.75, 0.5, 0.3), false)
	var cl := w.make_sign(cb, "FIRST-YEAR\nLATTE $4\n(couch stories\nfree)", Vector3(0, 0.64, 0.04), Color(0.95, 0.95, 0.9), 15, 0.0)
	cl.rotation_degrees.x = -8.0

func _build_beacon() -> void:
	beacon = Node3D.new()
	beacon.name = "Day1Beacon"
	root.add_child(beacon)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = Color(1.0, 0.78, 0.35, 0.16)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.no_depth_test = false
	var col := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.18
	cm.bottom_radius = 0.42
	cm.height = 26.0
	cm.radial_segments = 12
	cm.cap_top = false
	cm.cap_bottom = false
	col.mesh = cm
	col.material_override = mat
	col.position.y = 13.0
	col.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beacon.add_child(col)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.75
	tm.outer_radius = 0.9
	ring.mesh = tm
	var rm := mat.duplicate() as StandardMaterial3D
	rm.albedo_color = Color(1.0, 0.82, 0.4, 0.5)
	ring.material_override = rm
	ring.position.y = 0.06
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beacon.add_child(ring)
	beacon.visible = false

## Where the current objective is, in world space (null-ish: Vector3.INF when none).
func target() -> Vector3:
	var ac: Academy = main.academy
	match step_id():
		"unpack":
			for k in main.unpack.box_nodes:
				if not main.unpack.remaining_in(k).is_empty():
					return (main.unpack.box_nodes[k] as Node3D).global_position
		"phone":
			return phone_prop.global_position
		"bus":
			return BUS_STOP
		"tour":
			return guide.position
		"class":
			var room := class_room()
			if ac.current == room:
				var info: Dictionary = ac.rooms[room]
				return info["origin"] + info["seats"][int(info["player_seat"])]
			return Academy.DOORS[room]["door"]
		"dive":
			if ac.current == "dive":
				var dv: Dictionary = ac.rooms["dive"]
				return dv["origin"] + dv["rigs"][0]
			return Academy.DOORS["dive"]["door"]
		"roam", "home":
			if step_id() == "home" or finds().size() >= 3:
				return main.world.refs["bed"]
			var best := Vector3.INF
			var p := player.global_position
			var cands := []
			if not "latte" in finds():
				cands.append(main.world.refs["cafe_counter_front"])
			if not "gull" in finds():
				for g in main.gulls.gulls:
					cands.append((g["node"] as Node3D).global_position)
			if not "lookout" in finds():
				cands.append(_ground3(205.0, -20.0))
			for c in cands:
				if best == Vector3.INF or p.distance_to(c) < p.distance_to(best):
					best = c
			return best
	return Vector3.INF

func _target_name() -> String:
	match step_id():
		"unpack": return "your boxes"
		"phone": return "the desk"
		"bus": return "Cafe Row stop"
		"tour": return "Ione"
		"class":
			var room := class_room()
			if room == "lab":
				return "Computer Lab seat" if main.academy.current == "lab" else "Annex B · Computer Lab"
			return ("%s seat" if main.academy.current == room else "%s") % Academy.DOORS[room]["title"]
		"dive": return "a rig" if main.academy.current == "dive" else "Dive Lab"
		"home": return "your bed"
	return "nearest find" if finds().size() < 3 else "your bed"

func _update_beacon() -> void:
	var t := target()
	var in_room: bool = main.academy.current != ""
	var t_in_room := t != Vector3.INF and t.x > 4000.0
	beacon.visible = marker_on and t != Vector3.INF and in_room == t_in_room and step_id() != "tour" and not main.beats.busy()
	if beacon.visible:
		beacon.global_position = t
		var near := player.global_position.distance_to(t) < 4.0
		(beacon.get_child(0) as MeshInstance3D).visible = not near
		beacon.get_child(1).rotation.y += 0.02

# ------------------------------------------------------------------ HUD
func _build_hud() -> void:
	var c := CanvasLayer.new()
	c.layer = 2
	add_child(c)
	panel = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.03, 0.14, 0.62)
	sb.border_color = Color(1.0, 0.8, 0.35, 0.8)
	sb.border_width_left = 3
	sb.corner_radius_top_left = 6
	sb.corner_radius_bottom_left = 6
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	panel.add_theme_stylebox_override("panel", sb)
	panel.anchor_left = 1.0
	panel.anchor_right = 1.0
	panel.offset_left = -440
	panel.offset_right = -14
	panel.offset_top = 196        # below the toast line
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(panel)
	var v := VBoxContainer.new()
	panel.add_child(v)
	l_title = _lab(v, 19, Color(1.0, 0.85, 0.4))
	l_goal = _lab(v, 15, Color(0.95, 0.95, 1.0))
	l_teach = _lab(v, 15, Color(0.55, 1.0, 0.8))
	l_way = _lab(v, 15, Color(0.75, 0.9, 1.0))
	l_plan = _lab(v, 14, Color(0.9, 0.85, 1.0))
	panel.visible = false

func _lab(v: VBoxContainer, size: int, col: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.1, 0.03, 0.2))
	l.add_theme_constant_override("outline_size", 6)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	l.custom_minimum_size.x = 400
	v.add_child(l)
	return l

func way_text() -> String:
	var t := target()
	if t == Vector3.INF:
		return ""
	var cam := get_viewport().get_camera_3d()
	var p := player.global_position
	var dist := Vector2(t.x - p.x, t.z - p.z).length()
	var arrow := "·"
	if cam and dist > 3.0:
		var local := cam.global_transform.basis.inverse() * (t - cam.global_position)
		var ang := atan2(local.x, -local.z)
		arrow = ARROWS[posmod(int(round(ang / (PI / 4.0))), 8)]
	return "%s %d m · %s   [B] marker %s · [J] planner" % [arrow, int(dist), _target_name(), "on" if marker_on else "off"]

## Pacing P1-4: the class the "class" step should send Jules to now: the first of DAY1_CLASSES whose seat
## is still offered (academy.gd offers it until 10 min before the end). Late in the day: the last one.
func class_pick() -> Dictionary:
	for id in DAY1_CLASSES:
		var c: Dictionary = main.academy.class_by_id(id)
		if clock.minute < float(c["end"]) - 10.0:
			return c
	return main.academy.class_by_id(DAY1_CLASSES[-1])

func class_room() -> String:
	return str(class_pick().get("room", "lab"))

## The 08:30 Python seat is gone (same cut-off the seat uses, 09:10).
func lab_missed() -> bool:
	return clock.minute >= float(main.academy.class_by_id("python")["end"]) - 10.0

func hud_lines() -> Array:
	var s: Dictionary = STEPS[step()]
	var goal: String = s["goal"]
	if s["id"] == "class" and lab_missed():
		goal = "Missed 08:30? Any class today counts: 14:00 Workshop demo (Lecture Hall) or 16:00 Composition (Library)."
	if s["id"] == "roam" or s["id"] == "home":
		var fl := []
		for k in FINDS:
			fl.append(("✔ " if k in finds() else "○ ") + FINDS[k])
		goal += "\n" + "\n".join(fl)
	return ["FIRST DAY %d/%d · %s" % [step() + 1, STEPS.size(), s["title"]], goal, "NEW: " + s["teach"]]

func _update_hud() -> void:
	panel.visible = not main.beats.busy() or main.academy.in_class == ""
	if demo_hidden or main.dive.active != "" or (main.photo and main.photo.active) or main.automation in ["--tour", "--tour2", "--tour4"]:
		panel.visible = false
	var hl := hud_lines()
	l_title.text = hl[0]
	l_goal.text = hl[1]
	goal_cap = 2
	if step_id() == "roam" or step_id() == "home":
		# pacing P1-3: the long find lines were cut off by the 2-line card; show them as one chips row
		var chips := []
		for k in FINDS:
			chips.append(("✔ " if k in finds() else "○ ") + FIND_SHORT[k])
		l_goal.text = str(STEPS[step()]["goal"]) + "\n" + "  ·  ".join(chips)
		goal_cap = 4
	l_teach.text = hl[2]
	l_way.text = way_text()

## HudClean calls this after both days have written to the same card. The goal can
## change within a step, such as when Bram opens the floor at 17:00 on Day Two.
func present_objective(delta: float, debug: bool) -> void:
	if not panel.visible:
		return
	if _last_goal != l_goal.text:
		_last_goal = l_goal.text
		teach_t = TEACH_S
	if _planner_t > 0.0:
		_planner_t = maxf(0.0, _planner_t - delta)
		if _planner_t <= 0.0:
			planner_open = false
	teach_t = maxf(0.0, teach_t - delta)
	panel.visible = debug or planner_open or teach_t > 0.0
	l_goal.max_lines_visible = -1 if planner_open else goal_cap
	l_teach.visible = panel.visible and l_teach.text != ""
	l_way.visible = panel.visible and (debug or marker_on)
	l_plan.visible = planner_open
	if not planner_open:
		return
	var lines := ["DAY PLANNER · " + clock.clock_text()]
	var first_day := active()
	var steps: Array = STEPS if first_day else DayTwo.STEPS
	var current: int = step() if first_day else main.day_two.step()
	for i in steps.size():
		lines.append(("✔ " if i < current else ("▶ " if i == current else "   ")) + steps[i]["title"])
	if first_day:
		lines.append("Classes: 08:30 Python (Annex B) · 14:00 Workshop demo (Lecture Hall) · 16:00 Composition (Library)")
		if step_id() == "roam" or step_id() == "home":
			for k in FINDS:
				lines.append(("✔ " if k in finds() else "○ ") + FINDS[k])
	else:
		lines.append("10:00 MATH 98 · 14:00 Workshop · 16:00 Composition · 17:00 Lampwell opens")
	lines.append("Last bus 23:45 · quiet hours 23:00 · sleep saves")
	l_plan.text = "\n".join(lines)
