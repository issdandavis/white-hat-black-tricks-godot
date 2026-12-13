class_name DayTwo
extends Node
## v11: DAY TWO (Tuesday), the Day 2 slice of docs/design/core_loop.md v2.
## Morning class (MATH 98) -> afternoon town choice (Wren*'s dropped student ID) -> evening Dive
## (Lampwell Threshold, Bram's supervised floor) -> home before the 23:45 -> night summary card.
## Mirrors day_one.gd and reuses its tracker panel and beacon. PG, punching up: selling the ID is
## punching down, so it costs the most (Cold +2, Rebel +2) and earns only $10. NPCs never follow
## Jules: Wren* keeps her own schedule (the player has to find her) and the Icarus sophomore stays put.

const STEPS := [
	{"id": "class", "title": "Morning class: MATH 98", "goal": "Lecture Hall 101, 10:00 sharp. Prof. Izack Thorne, Lesson 2: slope. Your seat has the gold square.", "teach": "[1] [2] [3] answer · the clock runs all day today · [T] skip an hour"},
	{"id": "id", "title": "Afternoon on the Hill", "goal": "Free time. Something's lying on the path between Lecture Hall 101 and the quad.", "teach": "[E] when you're looking right at it · there's no default answer"},
	{"id": "dive", "title": "Evening: Lampwell Threshold", "goal": "Dive Lab, west end of the Hill. Bram's supervised floor opens at 5 PM: 1 credit + this morning's class.", "teach": "in the Dive: [LMB/F] attack · [RMB/C] parry late in a tell · [Space] dodge · [R] Rise-Step"},
	{"id": "home", "title": "Home before the last bus (23:45)", "goal": "Back to your room over the laundromat. Sleep: the day summary, then it saves.", "teach": "[E] at your bed: sleep"},
]
const ID_SPOT := Vector3(60.0, 0.0, -179.5)      # on the path, Lecture Hall 101 -> the quad
const ICARUS_SPOT := Vector3(-4.5, 0.0, -183.0)  # by the Rec Center steps
const ICARUS_FROM := 13 * 60
const ICARUS_TO := 19 * 60
const LOSTFOUND := Vector3(40.0, 0.0, -185.4)    # Learning Commons steps (lost-and-found box)
const WREN := "Wren* (first-year)"
const LAST_BUS_GONE := 23 * 60 + 45
const ICARUS_LOOK := {"outfit": "jacket", "hair_style": "short", "body_color": Color(0.55, 0.12, 0.12), "accent": Color(1.0, 0.75, 0.2), "skin": Color(0.88, 0.7, 0.58), "hair": Color(0.85, 0.7, 0.35), "accessory": "glasses", "pants": Color(0.85, 0.82, 0.75)}

var main: Node
var state: GameState
var clock: DayNight
var player: CharacterBody3D
var root: Node3D
var id_prop: Node3D
var icarus: PersonModel
var lostfound: Node3D
var poster: Label3D
var hook_icarus: PersonModel
var log_events: Array = []
var _last_abs := -1.0
var _bus_warned := false
var _dive_mark := 0

func setup(m: Node) -> DayTwo:
	main = m
	state = m.state
	clock = m.clock
	player = m.player
	root = Node3D.new()
	root.name = "DayTwo"
	m.add_child(root)
	_build_id()
	_build_icarus()
	_build_lostfound()
	return self

# ------------------------------------------------------------------ state
func step() -> int:
	return int(state.flags.get("day2_step", -1))

func active() -> bool:
	return step() >= 0 and step() < STEPS.size() and not bool(state.flags.get("day2_done", false))

func step_id() -> String:
	return STEPS[step()]["id"] if active() else ""

func held() -> bool:
	return bool(state.flags.get("id_held", false))

## Day 2 starts at 07:00 the morning after FIRST DAY (the Wake up button on Day 1's summary).
func begin() -> void:
	state.flags["day2_step"] = 0
	state.flags["day2_done"] = false
	state.flags["id_choice"] = ""
	state.flags["id_held"] = false
	state.flags["id_intent"] = ""
	clock.paused = false
	Meters.open_day(state, 2, clock.minute)
	_enter_step(0)
	main.place_npcs()
	main.toast("DAY TWO · %s · MATH 98 at 10:00 in Lecture Hall 101. The clock runs all day now." % Meters.weekday(2))
	log_events.append(["begin", clock.day])

func _enter_step(i: int) -> void:
	state.flags["day2_step"] = i
	log_events.append(["step", STEPS[i]["id"] if i < STEPS.size() else "done"])
	if i >= STEPS.size():
		return
	if main.day_one:
		main.day_one.teach_t = DayOne.TEACH_S     # pacing P1-1: the NEW: line shows for the first 20 s of each step
	match STEPS[i]["id"]:
		"dive":
			_dive_mark = main.dive.log_events.size()
			var why: String = main.dive.lampwell_gate(false)   # the 5 PM opening is a wait, not a lock
			if why != "":
				main.toast("Lampwell Threshold is locked today (%s). The evening's yours: head home before the 23:45." % why)
				log_events.append(["dive_locked", why])
				state.flags["day2_step"] = i + 1
				log_events.append(["step", "home"])
	main.amb.play("res://audio/ui_blip.wav")

func advance() -> void:
	var i := step() + 1
	if i < STEPS.size():
		main.toast("✔ %s  ·  NEXT: %s" % [STEPS[i - 1]["title"], STEPS[i]["title"]])
	_enter_step(i)

func complete() -> void:
	state.flags["day2_done"] = true
	state.flags["day2_step"] = STEPS.size()
	log_events.append(["done", str(state.flags.get("id_choice", ""))])

## Beats calls this when Jules sleeps (before the summary and the save).
func on_slept() -> void:
	if active():
		complete()

## Agent bridge `reset {start: "day2"}` (and tests): a standard FIRST DAY behind Jules (Intro to
## Python passed = 1 credit, the Training Room tried, latte bet settled), then DAY TWO at 07:00.
func agent_start_after_day1() -> void:
	var ac: Academy = main.academy
	var d1: DayOne = main.day_one
	state.flags["has_phone"] = true
	state.flags["day1_finds"] = ["latte"]
	Meters.money(state, "First latte of term", -4)
	Meters.saw(state, "Ione", "The Hill tour. She walked ahead; you caught up.")
	NpcMemory.tag(state, "Ione", "tour_done")
	Meters.saw(state, "Prof. Ada*", "Intro to Python, 2 of 3.")
	ac.award(1, "Intro to Python", "class:%d:python" % clock.day)
	(state.flags["classes_done"] as Array).append("%d:python" % clock.day)
	state.flags["dives"] = 1
	d1.complete()
	Meters.close_day(state, 23 * 60)
	clock.day += 1
	clock.minute = 7.0 * 60.0
	clock.paused = false
	clock.apply()
	player.stand_up(main.world.refs["bed"] + Vector3(0.3, 0.2, 0.9))
	main.place_npcs()
	begin()

func sync_after_load() -> void:
	_update_props()

# ------------------------------------------------------------------ props + people
func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, TownData.ground_y(p.x, p.z), p.z)

func _build_id() -> void:
	id_prop = Node3D.new()
	id_prop.name = "WrenID"
	root.add_child(id_prop)
	var card := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.086, 0.004, 0.054)       # a real ID card, lying flat
	card.mesh = bm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#F4EFE6")
	m.emission_enabled = true
	m.emission = Color("#FFE9A8")
	m.emission_energy_multiplier = 0.25
	card.material_override = m
	card.rotation.y = 0.5
	id_prop.add_child(card)
	var stripe := MeshInstance3D.new()
	var sb := BoxMesh.new()
	sb.size = Vector3(0.086, 0.005, 0.012)
	stripe.mesh = sb
	var sm := StandardMaterial3D.new()
	sm.albedo_color = Color("#4A6B62")
	stripe.material_override = sm
	stripe.position = Vector3(0, 0.0005, -0.016)
	card.add_child(stripe)
	var lan := MeshInstance3D.new()
	var lm := BoxMesh.new()
	lm.size = Vector3(0.012, 0.003, 0.32)
	lan.mesh = lm
	var lmat := StandardMaterial3D.new()
	lmat.albedo_color = Color("#B6E36A")     # Wren's lime accent
	lan.material_override = lmat
	lan.position = Vector3(0.02, -0.001, 0.17)
	lan.rotation.y = 0.3
	card.add_child(lan)
	id_prop.position = _ground(ID_SPOT) + Vector3(0, 0.03, 0)
	id_prop.visible = false

func _build_icarus() -> void:
	icarus = PersonModel.new()
	for k in ICARUS_LOOK:
		icarus.set(k, ICARUS_LOOK[k])
	icarus.display_name = "ICARUS HOUSE sophomore*"
	icarus.build()
	root.add_child(icarus)
	icarus.position = _ground(ICARUS_SPOT)
	icarus.rotation.y = PI * 0.5
	icarus.visible = false

func _build_lostfound() -> void:
	lostfound = Node3D.new()
	lostfound.name = "LostAndFound"
	root.add_child(lostfound)
	var box := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.5, 0.45, 0.4)
	box.mesh = bm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#4A6B62")
	box.material_override = m
	box.position.y = 0.225
	lostfound.add_child(box)
	var l := Label3D.new()
	l.text = "LOST + FOUND"
	l.font_size = 28
	l.pixel_size = 0.004
	l.position = Vector3(0, 0.36, 0.205)
	l.modulate = Color("#F4EFE6")
	lostfound.add_child(l)
	lostfound.position = _ground(LOSTFOUND)
	poster = Label3D.new()
	poster.text = "LOST: student ID\nheadphones, orange hair\nplease: Learning Commons desk"
	poster.font_size = 26
	poster.pixel_size = 0.0045
	poster.modulate = Color("#1C1B1A")
	poster.outline_modulate = Color("#F4EFE6")
	poster.outline_size = 14
	poster.position = _ground(LOSTFOUND) + Vector3(1.2, 1.5, -0.5)
	poster.visible = false
	root.add_child(poster)

func icarus_here() -> bool:
	return int(state.flags.get("story_day", 0)) == 2 and clock.minute >= ICARUS_FROM and clock.minute < ICARUS_TO and (held() or step_id() == "id")

func wren_walker() -> TownWalker:
	for w in main.town_npcs:
		if w.npc_name == WREN:
			return w
	return null

func _update_props() -> void:
	var sid := step_id()
	id_prop.visible = sid == "id" and not held() and str(state.flags.get("id_choice", "")) == "" and clock.minute >= 650.0
	icarus.visible = icarus_here()
	var ch := str(state.flags.get("id_choice", ""))
	poster.visible = Meters.day(state) >= 3 and (ch == "keep" or ch == "sell")

# ------------------------------------------------------------------ focus / interact (beats chain)
func _looking_at(p: Vector3, at: Vector3, cos_min := 0.55) -> bool:
	var f: Vector3 = player.facing()
	var dv := Vector2(at.x - p.x, at.z - p.z)
	if dv.length() < 0.6:
		return true
	return Vector2(f.x, f.z).normalized().dot(dv.normalized()) >= cos_min

func focus(p: Vector3) -> Array:
	if not active() or main.academy.current != "":
		return []
	if id_prop.visible and p.distance_to(id_prop.global_position) < 1.8 and _looking_at(p, id_prop.global_position):
		return ["day2:id", "[E] pick up the student ID on the path"]
	if held():
		var w := wren_walker()
		if w and w.visible and p.distance_to(w.global_position) < 2.2:
			return ["day2:return_wren", "[E] give Wren* her student ID back"]
		if p.distance_to(lostfound.global_position) < 1.8:
			return ["day2:return_box", "[E] drop the ID in the Learning Commons lost-and-found"]
		if icarus.visible and p.distance_to(icarus.global_position) < 2.2:
			return ["day2:sell", "[E] sell the ID to the Icarus House sophomore ($10)"]
	return []

func interact(key: String) -> void:
	match key:
		"day2:id":
			pick_up()
		"day2:return_wren":
			give_back(true)
		"day2:return_box":
			give_back(false)
		"day2:sell":
			sell()

var _menu := ""
func pick_up() -> void:
	main.say("JULES", "A student ID. WREN* · first-year · Harbor State. Headphones in the photo, orange hair, mid-laugh.")
	_menu = "id"
	main.beats._ask("day_two", "Wren*'s student ID. What do you do with it?", [
		"Return it (find Wren*: maker lab, the quad bench from 13:00, Annex B at 16:00; or the Commons lost-and-found)",
		"Keep it",
		"Sell it to Icarus House (a sophomore by the Rec steps after 13:00, $10)"])

func on_choice(i: int) -> void:
	if _menu != "id":
		return
	_menu = ""
	id_prop.visible = false
	state.flags["id_held"] = true
	log_events.append(["id_pick", i])
	match i:
		0:
			state.flags["id_intent"] = "return"
			main.toast("Wren*'s ID is in your pocket. She keeps her own schedule: quad bench 13:00-16:00, Annex B door 16:00. Or the Learning Commons lost-and-found.")
		1:
			_resolve("keep")
		2:
			state.flags["id_intent"] = "sell"
			main.toast("The Icarus House sophomore hangs around the Rec Center steps from 13:00. You could still change your mind.")

func give_back(in_person: bool) -> void:
	if in_person:
		var w := wren_walker()
		if w:
			w.say_anim(2.5)
		main.say("WREN*", "My ID! I have checked every bench on this hill twice. You are my favourite person this week. Wait, do you Dive? Bram's letting first-years try Floor 1 tonight. I'm in rig two.")
		Meters.saw(state, "Wren*", "The quad. You gave her ID back; she's in rig two tonight.")
	else:
		main.say("JULES", "(Into the lost-and-found box, photo side up. Someone'll match it to her by dinner.)")
		Meters.saw(state, "Wren*", "Not in person. Her ID went in the lost-and-found.", false)
	_resolve("return")

func sell() -> void:
	if not icarus.visible:
		return
	main.say("ICARUS*", "A first-year ID? Ten bucks. We'll put it on the wall with the others. Don't look at me like that, it's tradition. Probably.")
	Meters.saw(state, "Icarus House sophomore*", "Rec steps. Ten dollars, and a nod.")
	_resolve("sell")

func _resolve(choice: String) -> void:
	if str(state.flags.get("id_choice", "")) != "":
		return      # idempotent: the card is gone
	state.flags["id_choice"] = choice
	state.flags["id_held"] = false
	match choice:
		"return":
			MacroSkills.record(state, "return_id", clock.day)
			Meters.deed(state, "id_return", 1, -1, "You walked Wren*'s ID back to her.")
			NpcMemory.tag(state, "Wren*", "id_returned")
			var pe: Array = state.flags.get("party_eligible", [])
			if not "wren" in pe:
				pe.append("wren")
			state.flags["party_eligible"] = pe
		"keep":
			Meters.deed(state, "id_keep", -1, 1, "You kept Wren*'s ID.")
			NpcMemory.tag(state, "Wren*", "id_kept")
			state.flags["id_hook"] = "keep"        # later hook: the poster, Wren* searching the bench
			main.say("JULES", "(It goes in the back pocket. Might be useful. Might just be a card.)")
		"sell":
			Meters.deed(state, "id_sell", -2, 2, "You sold Wren*'s ID to Icarus House.")
			NpcMemory.tag(state, "Wren*", "id_sold")
			NpcMemory.tag(state, "Icarus House sophomore*", "bought_id")
			Meters.money(state, "Sold a student ID", 10)
			state.flags["icarus_sold_id"] = true     # consequence flag (Annex B door, the Icarus nod)
	log_events.append(["id_choice", choice])
	main.amb.play("res://audio/ui_blip.wav")
	if step_id() == "id":
		advance()

# ------------------------------------------------------------------ per-frame
func tick(delta: float) -> void:
	_time_tick()
	_update_props()
	if icarus.visible:
		icarus.animate(delta, 0.0)
	if hook_icarus and hook_icarus.visible:
		hook_icarus.animate(delta, 0.0)
	if not active():
		return
	match step_id():
		"class":
			if main.academy.done_today("math98"):
				advance()
			elif clock.minute >= 650.0 and main.academy.in_class == "":
				# skipped: never gates the evening, but it costs (Rebel +1, the long Rise-Step)
				Meters.deed(state, "math_skip", 0, 1, "You skipped MATH 98.")
				var sk: Array = state.flags.get("dive_skills", [])
				if not "rise_step_long" in sk and not "rise_step" in sk:
					sk.append("rise_step_long")
				state.flags["dive_skills"] = sk
				main.toast("MATH 98's over. Skipped: Bram will hear about it (and the evening floor needs the class).")
				advance()
		"id":
			pass
		"dive":
			for i in range(_dive_mark, main.dive.log_events.size()):
				var ev: Array = main.dive.log_events[i]
				if ev[0] == "result" and ev[1] == "lampwell":
					advance()
					break
		"home":
			if clock.minute >= LAST_BUS_GONE and not _bus_warned and player.global_position.distance_to(main.world.refs["bed"]) > 40.0:
				_bus_warned = true
				main.toast("The 23:45 left without you. Walk home over the hill; the bed's still there.")
	_hud()

## Time bar bookkeeping (both days): small per-frame clock steps go to Town / Travel / Dive; Class is
## logged by the class itself, and Open is whatever is left of the awake span.
func _time_tick() -> void:
	var now := clock.day * 1440.0 + clock.minute
	if _last_abs < 0.0 or int(state.flags.get("story_day", 0)) <= 0:
		_last_abs = now
		return
	var dm := now - _last_abs
	_last_abs = now
	if dm <= 0.0 or dm > 5.0:
		return
	if main.dive.active != "":
		Meters.add_time(state, "Dive", dm)
	elif main.beats.mode == "ride":
		Meters.add_time(state, "Travel", dm)
	elif main.academy.in_class != "":
		pass
	elif main.academy.current == "" and AgentActions.zone(player.global_position) == "out":
		Meters.add_time(state, "Town", dm)

func target() -> Vector3:
	var ac: Academy = main.academy
	match step_id():
		"class":
			if ac.current == "lecture":
				var info: Dictionary = ac.rooms["lecture"]
				return info["origin"] + info["seats"][int(info["player_seat"])]
			return Academy.DOORS["lecture"]["door"]
		"id":
			if held():
				if str(state.flags.get("id_intent", "")) == "sell" and icarus.visible:
					return icarus.global_position
				var w := wren_walker()
				if w and w.visible:
					return w.global_position
				return lostfound.global_position
			if id_prop.visible:
				return id_prop.global_position
			return _ground(ID_SPOT)
		"dive":
			if ac.current == "dive":
				var dv: Dictionary = ac.rooms["dive"]
				return dv["origin"] + dv["rigs"][0]
			if afternoon_free():
				return Vector3.INF      # pacing P1-5: no beacon on a locked Dive Lab; the card says free time instead
			return Academy.DOORS["dive"]["door"]
		"home":
			return main.world.refs["bed"]
	return Vector3.INF

## Pacing P1-5: step "dive" before Bram's 17:00 floor is free time, not "go to the Dive Lab and get told no".
func afternoon_free() -> bool:
	return step_id() == "dive" and clock.minute < float(Dive.LW_OPEN_MIN)

func hud_lines() -> Array:
	var s: Dictionary = STEPS[step()]
	var goal: String = s["goal"]
	if s["id"] == "id" and held():
		goal = "Wren*'s ID is in your pocket. " + ("The Icarus sophomore is by the Rec steps (13:00-19:00)." if str(state.flags.get("id_intent", "")) == "sell" else "Find Wren* (quad bench 13:00, Annex B 16:00) or use the Commons lost-and-found.")
	if s["id"] == "id" and not held() and clock.minute < 650.0:
		goal = "Free time until the path clears after class. (Something will turn up.)"
	if afternoon_free():
		goal = "Free time until 17:00, when Bram opens the Lampwell floor. Optional: 14:00 Workshop, 16:00 Composition, Mara's counter. [T] skips ahead."
	return ["DAY TWO %d/%d · %s" % [step() + 1, STEPS.size(), s["title"]], goal, "NEW: " + s["teach"]]

func _hud() -> void:
	var d1: DayOne = main.day_one
	if d1 == null or d1.active():
		return
	var panel: PanelContainer = d1.panel
	panel.visible = (not main.beats.busy() or main.academy.in_class == "") and main.dive.active == "" and not d1.demo_hidden
	var hl := hud_lines()
	d1.l_title.text = hl[0]
	d1.l_goal.text = hl[1]
	d1.goal_cap = 3 if afternoon_free() else 2
	d1.l_teach.text = hl[2]
	var t := target()
	var p := player.global_position
	if t == Vector3.INF and afternoon_free():
		d1.l_way.text = "free time · Dive Lab opens 17:00   [B] marker %s" % ("on" if d1.marker_on else "off")
	if t != Vector3.INF:
		var dist := Vector2(t.x - p.x, t.z - p.z).length()
		d1.l_way.text = "%d m · %s   [B] marker %s" % [int(dist), ["Lecture Hall 101", "the path / Wren*", "Dive Lab", "your bed"][step()], "on" if d1.marker_on else "off"]
	d1.l_plan.visible = false
	var b: Node3D = d1.beacon
	var in_room: bool = main.academy.current != ""
	var t_in_room := t != Vector3.INF and t.x > 4000.0
	b.visible = d1.marker_on and t != Vector3.INF and in_room == t_in_room and not main.beats.busy() and main.dive.active == ""
	if b.visible:
		b.global_position = t
		(b.get_child(0) as MeshInstance3D).visible = p.distance_to(t) >= 4.0
		b.get_child(1).rotation.y += 0.02

# ------------------------------------------------------------------ the morning after (Day 3, 07:00)
## One change you can see the next morning, driven by id_choice (no cutscene).
func morning_hook() -> void:
	var ch := str(state.flags.get("id_choice", ""))
	state.flags["morning_hook"] = ch
	log_events.append(["morning_hook", ch])
	var w := wren_walker()
	match ch:
		"return":
			if w:
				w.hold = true
				w.position = _ground(DayOne.HILL_STOP + Vector3(1.4, 0, 0.8))
				w.visible = true
			main.toast("Morning. Wren* is waiting at the College Hill stop with a thank-you bun from June*'s. The 'found' notice is gone from the Commons board.")
		"keep":
			if w:
				w.hold = true
				w.position = _ground(Vector3(80.0, 0, -168.0))
				w.visible = true
			main.toast("Morning. A handwritten poster is up at the Commons: LOST student ID, headphones, orange hair. Wren* is searching the quad bench.")
		"sell":
			if w:
				w.hold = true
				w.position = _ground(Academy.DOORS["lab"]["door"] + Vector3(10.0, 0, 1.2))
				w.visible = true
			if hook_icarus == null:
				hook_icarus = PersonModel.new()
				for k in ICARUS_LOOK:
					hook_icarus.set(k, ICARUS_LOOK[k])
				hook_icarus.display_name = "ICARUS HOUSE sophomore*"
				hook_icarus.build()
				root.add_child(hook_icarus)
			hook_icarus.position = _ground(ICARUS_SPOT)
			hook_icarus.visible = true
			main.toast("Morning. The LOST poster is up. On the Rec steps an Icarus member nods: \"you know where we are.\" Wren* is stuck at Annex B's ID-only side door.")
	_update_props()
