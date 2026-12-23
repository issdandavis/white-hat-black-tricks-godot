class_name Beats
extends Node
## The slice's playable beats (design doc, "MVP scope"):
##  - the couch choice right after the Moving Day intro (lasting effect)
##  - the bag on the railing at the cafe steps: punch-up / walk-away / pile-on
##  - the last bus at 23:45 (miss it and it's gone), lingerable ride with Mara
##  - lunch with Mara, protected by the fixed-clock workshop rule
##  - ordering at the counter, Mara's Scripted -> Familiar tier, boundaries
## Sandbox-only, fictional. NPC schedules are never pointed at the player.

const LAST_BUS := 23 * 60 + 42          # dwell 23:42-23:45, gone at 23:45
const DWELL := 3.0

var main: Node
var world: WorldBuilder
var clock: DayNight
var player: CharacterBody3D
var state: GameState
var menu: ChoiceMenu
var amb: Ambience
var mode := ""
var _menu_kind := ""
var _t := 0.0
var _line_i := 0
var _next_line := 0.0
var bus_runs: Array[int] = []
var riding_last := false
var ride_cam: Camera3D
var loop: BusLoop               # the whole-town Harbor Transit loop
var ghost_buses: Array[Node3D] = []
var ride_run := -1
var _exit_stop := {}
var riders: Array[PersonModel] = []
var _was_dwelling := -1
# railing event actors
var senior: PersonModel
var first_year: PersonModel
var bag: Node3D
var senior_hp := 3
var _swing_t := 0.0
var _windup := 0.0
var _senior_down := 0.0
var _railing_seen := false
var _railing_leave_t := -1.0
var wrestle := 0.0

func setup(m: Node) -> void:
	main = m
	world = m.world
	clock = m.clock
	player = m.player
	state = m.state
	amb = m.amb
	menu = ChoiceMenu.new()
	add_child(menu)
	menu.chosen.connect(_on_choice)
	for r in range(6 * 60 + 10, 23 * 60 + 11, 30):
		bus_runs.append(r)
	bus_runs.append(LAST_BUS)
	ride_cam = Camera3D.new()
	ride_cam.fov = 60.0
	m.add_child(ride_cam)
	_build_railing_actors()
	apply_couch_state()
	# the bus windows become see-through so you can see who's riding
	var bus: Node3D = world.refs["bus"]
	loop = BusLoop.new()
	for i in 8:     # other runs' buses out on the loop (same look, no riders)
		var g: Node3D = bus.duplicate()
		g.name = "LoopBus%d" % i
		g.visible = false
		bus.get_parent().add_child(g)
		ghost_buses.append(g)
	var wm: StandardMaterial3D = (bus.get_child(1).get_child(0) as MeshInstance3D).material_override
	wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wm.albedo_color = Color(0.55, 0.85, 1.0, 0.22)
	wm.emission_enabled = false
	wm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in 2:
		var p := PersonModel.new()
		if i == 0:
			_copy_look(p, main.player.model)
		else:
			p.body_color = Color(1.0, 0.55, 0.25); p.accent = Color(1.0, 0.3, 0.8); p.skin = Color(0.9, 0.7, 0.55); p.hair = Color(0.85, 0.2, 0.35); p.outfit = "apron"; p.hair_style = "bun"
		p.build()
		p.sitting = true
		p.position = Vector3(-0.8 + i * 1.1, 0.62, -0.5)
		p.scale = Vector3.ONE * 0.9
		p.rotation.y = PI / 2
		p.visible = false
		bus.add_child(p)
		riders.append(p)

func _copy_look(p: PersonModel, src: PersonModel) -> void:
	for k in ["body_color", "accent", "skin", "hair", "pants", "hat", "hair_style", "outfit", "backpack", "eye_color", "brow", "bottom", "shoes"]:
		p.set(k, src.get(k))

func abs_min() -> float:
	return (clock.day - 1) * 1440.0 + clock.minute

func shift_key(npc: String) -> String:
	var n: TownNPC = main.npc(npc)
	return "%d:%d" % [clock.day, int(n.entry_for(clock.minute)[0]) if n else 0]

func busy() -> bool:
	return mode != "" or menu.is_open

# ---------------- couch ----------------
func apply_couch_state() -> void:
	var c: String = state.flags["couch_choice"]
	var home: StaticBody3D = world.refs["couch"]
	var jam: StaticBody3D = world.refs["landing_couch"]
	home.visible = c == "wrestle"
	home.collision_layer = 1 if home.visible else 0
	jam.visible = c != "wrestle"
	jam.collision_layer = 1 if jam.visible else 0
	world.refs["couch_note"].set_meta("wanted", c != "wrestle")
	world.refs["couch_note"].visible = HudClean.debug and c != "wrestle"
	world.refs["couch_seat"] = Vector3(-1, WorldBuilder.FLOOR_Y, -6.3) if c == "wrestle" else Vector3(9999, 0, 0)

func start_couch_choice(ask := true) -> void:
	clock.minute = 21 * 60 + 50
	clock.apply()
	player.global_position = Vector3(7.0, WorldBuilder.FLOOR_Y + 0.1, -10.9)
	player.yaw = 1.0
	player.pitch = -0.35
	player.model.rotation.y = PI
	var mara: TownNPC = main.npc("Mara")
	mara.scene_place(world.refs["landing_sit_pos"] + Vector3(0, 0, 0.75), "landing", PI / 2)
	mara.model.sitting = true
	var theo: TownNPC = main.npc("Theo* (3A)")
	theo.scene_place(Vector3(6.75, WorldBuilder.FLOOR_Y, -13.2), "landing", 0.3)
	theo.model.gesture(0.5)
	player.frozen = true
	if ask:
		_ask("couch", "The couch is jammed on the landing. Mara's sitting on it. Your upstairs neighbor is holding out a soda.",
			["Keep wrestling the couch", "Sit and meet him"])

## v10: the Moving Day cutscene's last panel asks the same question; its answer lands here.
func couch_from_cutscene(i: int) -> void:
	_couch_decided(clampi(i, 0, 1))

func _couch_decided(i: int) -> void:
	var mara: TownNPC = main.npc("Mara")
	var theo: TownNPC = main.npc("Theo* (3A)")
	theo.model.gesture(0.0)
	if i == 0:
		mode = "wrestle"
		wrestle = 0.0
		mara.model.sitting = false
		mara.position = Vector3(6.6, WorldBuilder.FLOOR_Y, -10.8)
		main.say("MARA", "Okay, okay, I'm up. On three. ...THREE!")
	else:
		state.flags["couch_choice"] = "sit"
		state.flags["latte_bet"] = "jules_owes"
		mode = "hang_landing"
		_t = 0.0
		_line_i = 0
		_next_line = 1.0
		player.frozen = false
		player.sit_at(world.refs["landing_sit_pos"], PI / 2)
		state.qualify("Theo* (3A)", "hangout", shift_key("Theo* (3A)"))
		apply_couch_state()

func _wrestle_tick(delta: float) -> void:
	var jam: Node3D = world.refs["landing_couch"]
	if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("punch"):
		wrestle += 0.11
		amb.play_take("res://audio/sfx/moving_day/couch_creak", 3, -6.0)
	wrestle = maxf(0.0, wrestle - delta * 0.05)
	player.model.carry = true
	jam.rotation_degrees = Vector3(sin(_t * 18.0) * 4.0 * wrestle, 90, 9 + sin(_t * 23.0) * 6.0 * wrestle)
	var bar := int(wrestle * 12.0)
	main.hint("[E] PUSH!  " + "█".repeat(bar) + "░".repeat(maxi(0, 12 - bar)))
	if wrestle >= 1.0:
		mode = ""
		player.model.carry = false
		state.flags["couch_choice"] = "wrestle"
		state.flags["latte_bet"] = "mara_owes"
		MacroSkills.record(state, "couch", clock.day)
		jam.rotation_degrees = Vector3(0, 90, 9)
		main.fade_flash()
		apply_couch_state()
		player.frozen = false
		player.global_position = Vector3(1.0, WorldBuilder.FLOOR_Y + 0.1, -6.8)
		main.npc("Mara").release()
		main.npc("Theo* (3A)").release()
		main.say("MARA", "It's IN. ...Fine. I owe you a latte. Shift's calling!")
		amb.play("res://audio/sfx/moving_day/couch_labor_sting.ogg", -4.0)

func _hang_landing_tick(delta: float) -> void:
	# Lingerable: the game never ends this for you. [E] gets up.
	var lines := [
		["UPSTAIRS NEIGHBOR (Theo*)", "Theo. 3A. The couch can be the landing's now. Like a porch."],
		["MARA", "He's been here since this was a video store."],
		["THEO*", "Rent was cheaper when it was a video store."],
		["MARA", "Okay — shift's calling. You owe me a latte, new kid."],
		["THEO*", "The last bus goes by at 23:45. Best show on the block."],
		["THEO*", "...You can just sit. Nobody's timing you."],
	]
	if _t >= _next_line:
		if _line_i < lines.size():
			main.say(lines[_line_i][0], lines[_line_i][1])
			if _line_i == 3:
				main.npc("Mara").release()
			_line_i += 1
			_next_line = _t + 5.0
		else:
			_next_line = _t + 30.0
	main.hint("[E] get up (whenever you want)")
	if Input.is_action_just_pressed("interact") and _t > 0.5:
		mode = ""
		player.stand_up(Vector3(6.8, WorldBuilder.FLOOR_Y + 0.1, -11.3))
		main.npc("Mara").release()
		main.npc("Theo* (3A)").release()
		if not state.flags.get("_landing_toast", false):
			state.flags["_landing_toast"] = true
			main.toast("Couch: stays on the landing as a hangout spot. Theo* remembers you sat.")

# ---------------- bag on the railing ----------------
func _build_railing_actors() -> void:
	senior = PersonModel.new()
	senior.display_name = "Tanner* (senior)"
	senior.body_color = Color(0.85, 0.15, 0.25); senior.accent = Color(1, 1, 1); senior.outfit = "jacket"; senior.hair_style = "spiky"
	senior.hair = Color(0.9, 0.75, 0.3); senior.skin = Color(0.95, 0.75, 0.6); senior.height = 1.08
	senior.build()
	first_year = PersonModel.new()
	first_year.display_name = "Pip* (first-year)"
	first_year.body_color = Color(0.4, 0.85, 0.6); first_year.accent = Color(1, 0.8, 0.2); first_year.outfit = "hoodie"
	first_year.hair_style = "short"; first_year.accessory = "glasses"; first_year.height = 0.86; first_year.skin = Color(0.55, 0.38, 0.28)
	first_year.build()
	bag = Node3D.new()
	world.box(bag, Vector3(0.42, 0.38, 0.2), Vector3.ZERO, Color(0.3, 0.45, 0.95), false)
	world.box(bag, Vector3(0.3, 0.04, 0.21), Vector3(0, 0.08, 0), Color(1, 0.8, 0.2), false)
	world.cyl(bag, 0.015, 0.35, Vector3(0, 0.3, 0), Color(0.9, 0.85, 0.7))
	for n in [senior, first_year, bag]:
		main.add_child(n)
		n.visible = false

func railing_window() -> bool:
	return state.flags["railing"] == "" and clock.minute >= 16 * 60 and clock.minute <= 22 * 60 + 30

func _railing_tick(delta: float) -> void:
	var active: bool = railing_window() or mode == "fight" or _railing_leave_t > 0.0
	var pip_regular: bool = state.flags["railing"] == "punch_up" and clock.minute >= 14 * 60 and clock.minute < 17 * 60
	senior.visible = active
	first_year.visible = active or pip_regular
	bag.visible = active and state.flags["railing"] == ""
	if not active and not pip_regular:
		return
	if pip_regular and not active:
		first_year.position = Vector3(17.7 + 0.8, 0, -6.4)
		first_year.sitting = true
		first_year.animate(delta, 0.0)
		return
	var rail: Vector3 = world.refs["railing"]
	bag.position = rail + Vector3(0, 1.0, 0)
	bag.rotation.z = sin(_t * 3.0) * 0.15
	if mode != "fight" and _railing_leave_t < 0.0:
		senior.position = Vector3(17.3, 0, -2.2)
		senior.rotation.y = 2.4
		senior.talking = fmod(_t, 6.0) < 2.0
		senior.animate(delta, 0.0)
	first_year.sitting = false
	first_year.position = Vector3(18.9, 0, -2.45)
	first_year.rotation.y = PI
	first_year.gesture(0.6 + 0.3 * sin(_t * 6.0) if state.flags["railing"] == "" else 0.0)
	first_year.animate(delta, 0.0)
	var d := player.global_position.distance_to(rail)
	if d < 9.0 and state.flags["railing"] == "" and mode == "":
		if not _railing_seen:
			_railing_seen = true
			main.say("TANNER* (senior)", "Jump for it, freshman! Higher!")
		elif fmod(_t, 9.0) < delta:
			main.say("PIP* (first-year)", "C'mon, my laptop's in there...")
	if _railing_seen and state.flags["railing"] == "" and d > 20.0 and mode == "":
		_resolve_railing(1)   # walking away counts as walking away
	if _railing_leave_t > 0.0:
		_railing_leave_t -= delta
		senior.position += Vector3(2.5 * delta, 0, 0)
		senior.rotation.y = PI / 2
		senior.animate(delta, 2.5)
		if _railing_leave_t <= 0.0:
			senior.visible = false

func _start_fight() -> void:
	mode = "fight"
	senior_hp = 3
	_swing_t = 1.5
	_windup = 0.0
	_senior_down = 0.0
	_fight_t = 0.0
	_yielded = false
	# v6 (brief §3): knightly trash talk before the brawl
	main.say("JULES", "Unhand the satchel, foul knave!")
	amb.play("res://audio/sfx/fight/duel_start.ogg", -3.0)
	get_tree().create_timer(2.2).timeout.connect(func():
		if mode == "fight":
			main.say("TANNER* (senior)", "Did you just call me a KNAVE? On the cafe steps?")
			amb.play("res://audio/sfx/fight/taunt_flourish.ogg", -5.0))
	main.toast("PUNCH-UP: [F] punch (get close) · move or jump to dodge his swing")

var _fight_t := 0.0
var _yielded := false

## Tanner* at 1 heart can yield like a defeated knight (honorable end, brief §3).
func _fight_yield() -> void:
	_yielded = true
	state.flags["railing_yield"] = true
	senior.play_gesture("Dramatic Bow")
	amb.play("res://audio/sfx/fight/yield_kneel.ogg", -3.0)
	main.say("TANNER*", "I yield! I YIELD. Take the bag, Sir Whoever-You-Are.")
	get_tree().create_timer(2.0).timeout.connect(func():
		amb.play("res://audio/sfx/fight/knighted_baguette.ogg", -3.0)
		main.say("PIP* (first-year)", "*taps your shoulder with a baguette* Arise, Sir Jules of the Laundromat.")
		state.r("Mara")["rapport"] += 1)
	_senior_down = 2.6

func _fight_tick(delta: float) -> void:
	_fight_t += delta
	# never soft-locks: after a minute Tanner* just gives up
	if _fight_t > 60.0 and _senior_down <= 0.0:
		main.say("TANNER*", "Ugh. This is taking forever. Keep the stupid bag.")
		_senior_down = 1.4
	if senior_hp == 1 and _senior_down <= 0.0 and not _yielded and Input.is_action_just_pressed("interact"):
		_fight_yield()
	var to := player.global_position - senior.position
	to.y = 0
	var dist := to.length()
	senior.rotation.y = atan2(to.x, to.z)
	if _senior_down > 0.0:
		_senior_down -= delta
		senior.rotation.x = lerpf(senior.rotation.x, 0.25 if _yielded else -1.3, 0.2)   # v6: a yield is a knightly kneel, not a fall
		senior.animate(delta, 0.0)
		if _senior_down <= 0.0:
			senior.rotation.x = 0.0
			_resolve_railing(0)
		return
	if dist > 1.3:
		senior.position += to.normalized() * minf(1.6 * delta, dist - 1.3)
		senior.animate(delta, 1.6)
	else:
		senior.animate(delta, 0.0)
	_swing_t -= delta
	if _swing_t <= 0.0 and _windup <= 0.0:
		_windup = 0.6
		main.say("TANNER*", "Hnnngh—")
	if _windup > 0.0:
		_windup -= delta
		senior.gesture(1.0 - _windup / 0.6)
		if _windup <= 0.0:
			senior.punch(1.0)
			_swing_t = 2.2
			if dist < 1.6 and player.is_on_floor():
				var push := to.normalized() * 8.0
				player.velocity = Vector3(push.x, 3.5, push.z)
				amb.play("res://audio/sfx/fight/hurt_oof_1.ogg", -2.0)
				main.say("TANNER*", "Sit DOWN, hero.")
			else:
				amb.play_take("res://audio/sfx/fight/whiff", 3, -4.0)
				main.say("TANNER*", "Whoa— missed!")
	main.hint("Tanner* " + "♥".repeat(senior_hp) + "   [F] punch   (dodge when he winds up!)" + ("   [E] let him yield" if senior_hp == 1 and not _yielded else ""))
	if Input.is_action_just_pressed("punch"):
		player.model.punch(1.0)
		if dist < 1.7:
			senior_hp -= 1
			amb.play("res://audio/sfx/fight/punch_heavy_1.ogg" if senior_hp <= 0 else "res://audio/sfx/fight/punch_light_%d.ogg" % randi_range(1, 3), -1.0)
			senior.position -= to.normalized() * 1.1     # knockback (Chaos stand-in)
			_windup = 0.0
			_swing_t = 1.4
			if senior_hp <= 0:
				_senior_down = 1.4
				main.say("TANNER*", "Okay! OKAY! It's just a bag!")

func _resolve_railing(i: int) -> void:
	mode = ""
	match i:
		0:
			state.flags["railing"] = "punch_up"
			state.flags["standing_first_years"] += 1
			state.flags["standing_seniors"] -= 1
			state.flags["free_drink"] = true
			state.r("Mara")["rapport"] += 1
			main.say("PIP* (first-year)", "You got it down! Thank you. I owe you one.")
			main.toast("Mara saw you stick up for Pip. Your next drink’s free.")
			amb.play("res://audio/sfx/fight/pigeons_scatter.ogg", -4.0)
		1:
			state.flags["railing"] = "walk_away"
			main.say("PIP* (first-year)", "...Thanks for nothing.")
			main.toast("You walked past. Pip* will remember.")
		2:
			state.flags["railing"] = "pile_on"
			state.flags["standing_first_years"] -= 1
			state.flags["standing_seniors"] += 1
			state.r("Mara")["boundary_until"] = abs_min() + 1440.0
			state.r("Mara")["rapport"] -= 2
			main.say("TANNER* (senior)", "Ha! You're alright, new kid.")
			main.toast("Mara saw you pile on. She won't talk to you for a day.")
	_railing_leave_t = 4.0

# ---------------- the bus ----------------
## Where the Cafe Row bus is: the newest run that's on the road (approaching,
## dwelling at the stop, or out on the loop). Hidden (far below the map) when
## no run is out, e.g. after the last bus has done its loop.
func bus_position(m: float) -> Vector3:
	var run := main_run(m)
	if run < 0:
		return Vector3(-500, -50, 2.6)
	return loop.sample(loop.trip_s(run, m, DWELL))[0]

func main_run(m: float) -> int:
	var best := -1
	for r in bus_runs:
		if loop.trip_s(r, m, DWELL) >= 0.0:
			best = r     # bus_runs is sorted, so this ends on the newest active run
	if best == -1:
		return -1
	return best

func _place_bus(b: Node3D, s: float, run := -1) -> void:
	# Dec 11 systems pass: with traffic on, the bus drives physically (right-hand lane, brakes, catches up)
	if run >= 0 and main.get("traffic") != null and main.traffic.place_bus(b, run, s):
		return
	var smp: Array = loop.sample(s)
	b.position = smp[0]
	var d: Vector3 = smp[1]
	b.rotation.y = atan2(-d.z, d.x)
	b.visible = true

func _place_loop_buses(m: float) -> void:
	var main_r := ride_run if mode == "ride" else main_run(m)
	var gi := 0
	for r in bus_runs:
		if r == main_r:
			continue
		var s := loop.trip_s(r, m, DWELL)
		if s >= 0.0 and gi < ghost_buses.size():
			_place_bus(ghost_buses[gi], s, r)
			gi += 1
	for k in range(gi, ghost_buses.size()):
		ghost_buses[k].visible = false

func dwelling_run(m: float) -> int:
	for r in bus_runs:
		if m >= r and m < r + DWELL:
			return r
	return -1

func last_bus_gone(m: float) -> bool:
	return m >= LAST_BUS + DWELL or m < 6 * 60

func _start_ride(run: int) -> void:
	mode = "ride"
	_gus_done_ride = false
	_gus_asked = []
	_open_gus_later = false
	ride_run = run
	_exit_stop = {}
	if player.board_state == "ride":
		player.board_action()
	riding_last = run == LAST_BUS
	_t = 0.0
	_line_i = 0
	_next_line = 1.5
	player.visible = false
	player.frozen = true
	riders[0].visible = true
	var mara: TownNPC = main.npc("Mara")
	var mara_rides := riding_last and mara.target_spot(clock.minute) in ["bus_stop", "on_bus"]
	riders[1].visible = mara_rides
	if mara_rides:
		mara.scene_place(Vector3(-12.2, 0, 1.2), "on_bus")
		mara.visible = false
	ride_cam.current = true
	amb.chime.play()
	if riding_last:
		state.flags["rode_last_bus"] = true
		main.toast("You caught the LAST BUS. Ride as long as you like.")

func _ride_tick(delta: float) -> void:
	var bus: Node3D = world.refs["bus"]
	var s := loop.trip_s(ride_run, clock.minute, DWELL)
	if s < 0.0:
		_end_ride()      # the trip ends at the depot shed, right by Cafe Row
		return
	_place_bus(bus, s, ride_run)
	ride_cam.global_position = bus.to_global(Vector3(-1.2, 2.4, -4.2))
	ride_cam.look_at(bus.to_global(Vector3(0.2, 1.6, -0.4)), Vector3.UP)
	if not _exit_stop.is_empty() and float(_exit_stop["s"]) > 0.0 and s >= float(_exit_stop["s"]) - 6.0:
		_end_ride(_exit_stop)
		return
	var lines: Array
	if riders[1].visible:
		lines = [["MARA", "Every night. Me, the dish guy, two nurses off the clinic shift."],
			["MARA", "See the rider counter by the door? Dead for weeks. Beeps, then nothing."],
			["MARA", "Driver keeps a clipboard tally. Nobody ever asks for it."],
			["MARA", "So when the dean says 'empty'... he means 'not counted.'"],
			["MARA", "...You can just ride. I like the quiet part."]]
	else:
		lines = [["DRIVER", "Harbor loop. Sit anywhere."], ["DRIVER", "Counter's broken again. I keep tally on the clipboard."], ["JULES", "(The town slides by in neon. Nobody's rushing you.)"]]
	if _t >= _next_line:
		if _line_i < lines.size():
			main.say(lines[_line_i][0], lines[_line_i][1])
			if riders[1].visible and _line_i == 0:
				main.hearing.add_evidence("closers")      # Mara names who rides it
			if riders[1].visible and _line_i == 1:
				state.flags["heard_bus_detail"] = true
			_line_i += 1
			_next_line = _t + 6.0
	if riding_last and not ("closers" in state.evidence) and not _gus_done_ride and _line_i >= lines.size() and _t >= _next_line - 3.0 and not menu.is_open and not riders[1].visible:
		if _open_gus_later or _gus_asked.is_empty():
			_open_gus_later = false
			_open_gus()
	var here := _stop_near(s, 14.0)
	if not _exit_stop.is_empty():
		main.hint("Stop requested: %s   (no rush, you can stay on as long as you like)" % _exit_stop["name"])
	elif not here.is_empty():
		main.hint("[E] get off at %s   (no rush, you can stay on as long as you like)" % here["name"])
	else:
		main.hint("[E] request the next stop: %s   (or just ride the loop)" % loop.next_stop(s)["name"])
	if Input.is_action_just_pressed("interact") and _t > 1.0:
		if not here.is_empty():
			_end_ride(here)
		elif _exit_stop.is_empty():
			_exit_stop = loop.next_stop(s)
			amb.chime.play()

# v7: interview the driver, Gus*, as a real (short) interview. Asking about the riders gives the
# "closers" evidence card; the clipboard question gives the funny epic voyage.
var _gus_asked: Array = []
const GUS_OPTS := ["Ask about the clipboard tally", "Ask who rides at night", "Ask how long he has driven it", "That's enough, thanks"]
func _open_gus() -> void:
	var opts := []
	for i in 3:
		opts.append(("(asked) " if i in _gus_asked else "") + GUS_OPTS[i])
	opts.append(GUS_OPTS[3])
	_ask("gus", "Gus*, the driver, glances at you in the big mirror. 'Go on. Nobody ever asks.'", opts)
	player.frozen = true

func _gus_choice(i: int) -> void:
	player.frozen = true      # still on the bus
	match i:
		0:
			main.say("GUS*", "Six on the clipboard tonight. Six! The counter says zero, because the counter is a liar with a beep.")
			_gus_asked.append(0)
		1:
			main.say("GUS*", "The cafe closers. The dish guy. Two nurses off the clinic shift. Every night, like the tide.")
			_gus_asked.append(1)
			main.hearing.add_evidence("closers")
		2:
			main.say("GUS*", "Twenty-eight nights I sailed that loop, like Odysseus, except the Cyclops is the dean and I have a thermos.")
			_gus_asked.append(2)
		3:
			_gus_done_ride = true
			return
	if _gus_asked.size() >= 3:
		_gus_done_ride = true
		return
	_next_line = _t + 4.0
	_open_gus_later = true

var _open_gus_later := false
var _gus_done_ride := false

func _stop_near(s: float, within: float) -> Dictionary:
	for st in loop.stops:
		var d := absf(wrapf(s - float(st["s"]), -loop.length * 0.5, loop.length * 0.5))
		if d < within:
			return st
	return {}

func _end_ride(at_stop := {}) -> void:
	if riding_last and main.hearing:
		main.hearing.add_evidence("clipboard_count")   # the tally by the door: 6 riders, counter says 0
	mode = ""
	main.fade_flash()
	for p in riders:
		p.visible = false
	if riders[1].visible or riding_last:
		pass
	var mara: TownNPC = main.npc("Mara")
	if riding_last and mara.hold:
		state.qualify("Mara", "bus_ride", "%d:bus" % clock.day)
		mara.release()
	ride_cam.current = false
	player.camera.current = true
	player.visible = true
	player.frozen = false
	ride_run = -1
	_exit_stop = {}
	if at_stop.is_empty() or at_stop["name"] == "Cafe Row":
		player.global_position = Vector3(-11.5, 0.1, -1.4)
	else:
		player.global_position = at_stop["walk"] + Vector3(0, 0.1, 0)
	main.toast(("Got off at %s. " % at_stop["name"] if not at_stop.is_empty() else "Rode the bus. ") + ("Mara's detail about the broken counter is in your notes." if state.flags["heard_bus_detail"] else ""))

# ---------------- cafe: counter, lunch ----------------
func _mara_at(spot: String) -> bool:
	var m: TownNPC = main.npc("Mara")
	return m and m.visible and m.arrived() and m.target_spot(clock.minute) == spot

func _open_counter() -> void:
	if state.withdrawn("Mara", abs_min()):
		main.say("MARA", "Not today. ...I'm still working, just not for you.")
		return
	var fam := state.tier("Mara") != "Scripted"
	var opts := []
	var usual: String = state.r("Mara")["usual"]
	if fam and usual != "":
		opts.append("The usual (%s) — $1 off" % usual)
	else:
		opts.append("Latte ($4)")
	opts.append("Tea ($3)")
	opts.append("Mara's mystery muffin ($?)")
	if state.flags["latte_bet"] == "jules_owes":
		opts.append("Pay off the latte bet ($4)")
	elif state.flags["latte_bet"] == "mara_owes":
		opts.append("Collect your bet latte (free)")
	else:
		opts.append("Just chat")
	var greet := "Jules! The usual?" if fam else "What can I get you?"
	_ask("counter", "MARA: \"%s\"" % greet, opts)

func _counter_choice(i: int) -> void:
	var r := state.r("Mara")
	var item := ""
	var price := 0
	var usual: String = r["usual"]
	match i:
		0:
			item = usual if (usual != "" and state.tier("Mara") != "Scripted") else "latte"
			price = 3 if item == usual and state.tier("Mara") != "Scripted" else 4
		1:
			item = "tea"; price = 3
		2:
			item = "mystery muffin"; price = randi_range(2, 5)
		3:
			match state.flags["latte_bet"]:
				"jules_owes":
					if state.money < 4:
						main.say("MARA", "Broke? The bet can wait. I'm patient. Mostly.")
						return
					state.money -= 4
					state.flags["latte_bet"] = "settled"
					state.qualify("Mara", "bet", shift_key("Mara"))
					main.say("MARA", "A man who pays his couch debts. Okay, Jules. Okay.")
					return
				"mara_owes":
					state.flags["latte_bet"] = "settled"
					state.qualify("Mara", "bet", shift_key("Mara"))
					main.say("MARA", "Bet's a bet. One couch-victory latte.")
					return
				_:
					var q := state.qualify("Mara", "talk", shift_key("Mara"))
					main.say("MARA", NpcMemory.recall(state, "Mara") + _mara_chat() + ("" if q else "  (already caught up this shift)"))
					Meters.saw(state, "Mara", "Cafe counter. Just chatting.")     # Phase 1: a talk (memory + Social)
					return
	if state.flags.get("free_drink", false):
		price = 0
		state.flags["free_drink"] = false
	if state.money < price:
		main.say("MARA", "You're $%d short. Tab's not a thing yet." % (price - state.money))
		return
	state.money -= price
	r["usual"] = item
	# Phase 1 needs: coffee/tea = Energy, the muffin = Hunger; Mara remembers her regulars
	var nd := {"hunger": 22.0, "energy": 2.0} if item == "mystery muffin" else {"energy": 10.0, "hunger": 4.0}
	Needs.toast_delta(main, Needs.apply(state, nd))
	Meters.saw(state, "Mara", "Cafe counter. One %s." % item)
	if int(NpcMemory.entry(state, "Mara")["talks"]) >= 3:
		NpcMemory.tag(state, "Mara", "regular")
	var counted := state.qualify("Mara", "order", shift_key("Mara"))
	main.say("MARA", "One %s%s. %s" % [item, " (on the house)" if price == 0 else "", "" if counted else "Again? Caffeine's not a personality."])
	amb.play("res://audio/ui_blip.wav")

func _mara_chat() -> String:
	if state.flags["railing"] == "punch_up":
		return "That thing with the bag on the railing? People noticed. Good people."
	if state.flags["heard_bus_detail"]:
		return "Told you. We ride it. Count us."
	if state.flags["workshops"] > 0:
		return "How's the essay? Workshop lets out at eleven sharp, so — lunch?"
	return "Lunch is at noon. Workshop people always make it — eleven sharp, every time."

func _offer_lunch() -> void:
	if state.withdrawn("Mara", abs_min()):
		main.say("MARA", "I'm on lunch. Alone, today.")
		return
	_ask("lunch", "Mara's on lunch at the window table.", ["Sit and have lunch with Mara", "Just say hi"])

func _lunch_choice(i: int) -> void:
	if i == 1:
		main.say("MARA", NpcMemory.recall(state, "Mara") + main.npc("Mara").current_line(clock.minute))
		state.qualify("Mara", "talk", shift_key("Mara"))
		Meters.saw(state, "Mara", "Lunch table. Just said hi.")
		return
	mode = "lunch"
	_t = 0.0
	_line_i = 0
	_next_line = 0.5
	player.frozen = false
	player.sit_at(world.refs["lunch_seat"], PI / 2)
	var mara: TownNPC = main.npc("Mara")
	mara.model.sitting = true
	state.qualify("Mara", "lunch", shift_key("Mara"))
	state.flags["lunch_with_mara_day"] = clock.day
	# Phase 1: lunch is the big one: Hunger +35, and Mara's company
	Meters.saw(state, "Mara", "Lunch at the window table.")
	NpcMemory.tag(state, "Mara", "lunch")
	Needs.toast_delta(main, Needs.apply(state, {"hunger": 35.0, "social": 6.0}), "Lunch with Mara · ")

func _lunch_tick(delta: float) -> void:
	var lines := []
	if int(state.flags["workshop_day"]) == clock.day:
		lines.append(["MARA", "Workshop out at eleven sharp, right? See — fixed clock. You still made lunch."])
	lines.append_array([["MARA", "Half this block is people who were 'just passing through.'"],
		["MARA", "The dean wants a four-year sign. I want a bus at midnight. We'll see who wins."],
		["JULES", "(Nobody's rushing you. Stay as long as you like.)"]])
	var mara: TownNPC = main.npc("Mara")
	if mara.target_spot(clock.minute) == "cafe_table" and mara.arrived():
		mara.model.sitting = true
		mara.model.rotation.y = -PI / 2
		mara.say_anim(0.1)
	elif _line_i < 99:
		mara.model.sitting = false
		main.say("MARA", "Back on bar! Stay as long as you want — the table's yours.")
		_line_i = 99
	if _t >= _next_line and _line_i < lines.size():
		main.say(lines[_line_i][0], lines[_line_i][1])
		mara.say_anim(3.0)
		_line_i += 1
		_next_line = _t + 6.0
	main.hint("[E] hang out: stories, myth trivia, gesture judging... or get up (whenever you want)")
	if Input.is_action_just_pressed("interact") and _t > 0.6 and not menu.is_open:
		_ask("hangout", "Lunch with Mara. Nobody's rushing you.", HANGOUT_OPTS)

func _lunch_get_up() -> void:
	mode = ""
	main.npc("Mara").model.sitting = false
	player.stand_up(world.refs["lunch_seat"] + Vector3(0.3, 0.1, 1.0))

# ---------------- v6 step 5: hanging out (gameplay brief §5) ----------------
const HANGOUT_OPTS := ["Trade stories", "Myth trivia", "Ask Mara to judge a gesture", "Just sit", "Get up"]
const STORIES := [
	[["MARA", "First week here I mixed up the salt and sugar. Sold forty 'savory lattes.' Three people asked for seconds."], ["JULES", "Bold. Very Greek tragedy."]],
	[["MARA", "The pigeon on the steps? Gus. He's been here longer than the dean. He has a better attendance record too."], ["JULES", "Gus for dean."]],
	[["MARA", "My grandma said the harbor fog is Poseidon napping. When it lifts, he's awake and grumpy. Bring a jacket."], ["JULES", "Noted. Jacket for grumpy sea gods."]],
	[["JULES", "My old dorm had a vending machine that only took exact change and prayers."], ["MARA", "Ours just takes the prayers. Keeps the change too."]],
	[["MARA", "Dot* at the laundromat once found a sock that's been in Dryer 4 since 1998. She calls it 'the relic.'"], ["JULES", "Museum of Lost Socks. I'd visit."]],
]
const TRIVIA := [
	["Who stole fire from the gods and gave it to people?", ["Prometheus", "Gary from IT", "The espresso machine"], 0, "Prometheus. Gary only steals the good stapler."],
	["What did Hermes wear to deliver messages fast?", ["Winged sandals", "Rollerblades", "A really confident walk"], 0, "Winged sandals. Rollerblades came later. Probably."],
	["Who had to hold up the sky?", ["Atlas", "The night-shift janitor", "Zeus, on weekends"], 0, "Atlas. Re-rack your planets, people."],
	["What's the name of King Arthur's sword?", ["Excalibur", "Stabby McStabface", "The Pointy Bit"], 0, "Excalibur. Theo* says the landing couch is 'Excalibur's sofa.' He's wrong."],
	["In the stories, what came out of Pandora's box last?", ["Hope", "A coupon", "Seventeen tiny moths"], 0, "Hope. Also, I assume, packing peanuts."],
]
var _trivia_i := -1

func _hangout_choice(i: int) -> void:
	var mara: TownNPC = main.npc("Mara")
	match i:
		0:
			var st: Array = STORIES[randi() % STORIES.size()]
			main.say(st[0][0], st[0][1])
			mara.say_anim(3.0)
			get_tree().create_timer(4.5).timeout.connect(func(): if mode == "lunch": main.say(st[1][0], st[1][1]))
			_hangout_counted("stories")
		1:
			_trivia_i = randi() % TRIVIA.size()
			var q: Array = TRIVIA[_trivia_i]
			var opts: Array = (q[1] as Array).duplicate()
			_ask("trivia", "MARA: " + q[0], opts)
		2:
			_ask("judge", "Which gesture? Mara holds up an imaginary scorecard.", GestureWheel.GESTURES)
		3:
			main.say("JULES", "(You just sit. The window's warm. That's the whole activity.)")
		4:
			_lunch_get_up()

func _hangout_counted(kind: String) -> void:
	if state.qualify("Mara", kind, shift_key("Mara")):
		Needs.apply(state, {"fun": 8.0, "social": 5.0})     # Phase 1: hanging out is Fun + Social
	else:
		Needs.apply(state, {"fun": 2.0})

func _trivia_choice(i: int) -> void:
	var q: Array = TRIVIA[_trivia_i]
	var right: bool = i == int(q[2])
	main.say("MARA", ("Correct! " if right else "Ha! No. ") + str(q[3]))
	main.npc("Mara").say_anim(3.0)
	amb.play("res://audio/sfx/gestures/reaction_delighted.ogg" if right else "res://audio/sfx/lab/lab_fail_funny.ogg", -5.0)
	_hangout_counted("trivia")

func _judge_choice(i: int) -> void:
	var g: String = GestureWheel.GESTURES[i]
	player.model.play_gesture(g)
	amb.play("res://audio/sfx/gestures/gesture_%s.ogg" % GestureWheel.SOUNDS[g], -4.0)
	get_tree().create_timer(1.2).timeout.connect(func():
		if mode == "lunch":
			main.say("MARA", GestureWheel.MARA_SCORES[g])
			main.npc("Mara").model.mood = -0.6 if g in ["Fart", "Point & Laugh"] else 1.0)
	_hangout_counted("gesture")

# ---------------- fixed-clock workshop (called from the PC terminal) ----------------
const ESSAY_PROMPT := "Should Harbor State cut the last bus?\n\nMy claim:\n\nMy evidence (who did the count leave out? how do I know?):\n\n"

func workshop_start() -> String:
	var m := clock.minute
	if int(state.flags["workshop_day"]) == clock.day:
		return "You already did today's workshop. Same time tomorrow: 10:00-11:00."
	if m >= 9 * 60 and m < 10 * 60:
		clock.minute = 10 * 60
		clock.apply()
		main.place_npcs()
	elif m < 10 * 60 or m >= 11 * 60:
		return "Summer Writing Workshop runs 10:00-11:00 (online, from this PC). It's %s now." % clock.clock_text()
	clock.paused = true
	return ""

func workshop_done(text: String) -> String:
	var changed := text.strip_edges() != state.essay.strip_edges()
	state.essay = text
	state.flags["workshops"] = int(state.flags["workshops"]) + 1
	state.flags["workshop_day"] = clock.day
	if main.academy:
		var credited: bool = main.academy.award(1, "Summer Writing Workshop", "workshop:%d" % clock.day)
		# Closing the editor submits the draft too. Only practice written by the player counts.
		if credited and changed and not text.strip_edges().is_empty() and text.strip_edges() != ESSAY_PROMPT.strip_edges():
			MacroSkills.record(state, "workshop", clock.day)
	clock.paused = false
	clock.minute = 11 * 60
	clock.apply()
	main.place_npcs()
	var low := text.to_lower()
	var ev := 0
	for w in ["count", "clipboard", "sensor", "cafe row", "closers", "rider", "manual", "broken"]:
		if w in low:
			ev += 1
	var fb := "Workshop over at 11:00 sharp (fixed clock — however long you took). "
	if ev >= 3:
		fb += "Feedback: strong — your claim points at evidence (%d evidence words)." % ev
	elif ev >= 1:
		fb += "Feedback: getting there — name WHO the count left out and HOW you know."
	else:
		fb += "Feedback: it's an opinion so far. What evidence would change the dean's mind?"
	if not state.flags["heard_bus_detail"]:
		fb += " (Tip: some evidence only shows up if you ride the last bus.)"
	if state.flags.get("hearing_done", false) == false:
		fb += " HEARING NOTICE: the Student Union (Learning Commons lobby) sits 1:00 to 6:00 PM. Bring evidence you actually found (type evidence)."
	return fb + " Lunch with Mara is at 12:00 — you've got time."

# ---------------- sleep / radio ----------------
func _sleep_choice(i: int) -> void:
	if i != 0:
		return
	main.fade_flash()
	var turn_min := clock.minute
	var turn_day := clock.day
	var to_seven := fmod(7.0 * 60.0 - clock.minute + 1440.0, 1440.0)
	clock.advance(to_seven)
	main.place_npcs()
	player.global_position = world.refs["bed"] + Vector3(0, 0.2, 0.6)
	if main.day_one:
		main.day_one.on_slept()     # v10: finishes FIRST DAY, or starts it after moving day
	if main.day_two:
		main.day_two.on_slept()     # v11: finishes DAY TWO
	Needs.slept(state, clock)       # Phase 1: Energy back to 100, wake up a little hungry (no decay over the night)
	# v11: the night summary card, once per sleep, for any story day (then the save)
	if main.day_summary and int(state.flags.get("story_day", 0)) >= 1:
		Meters.close_day(state, turn_min)
		main.day_summary.open_card(DaySummary.collect(state, turn_min, turn_day))
	main.save_game()
	main.toast("Slept until 07:00. Game saved.")

# ---------------- routing ----------------
func _ask(kind: String, title: String, opts: Array) -> void:
	_menu_kind = kind
	player.frozen = true
	menu.open(title, opts)

func _on_choice(i: int) -> void:
	player.frozen = false
	amb.play("res://audio/ui_blip.wav")
	match _menu_kind:
		"home_visit":
			main.home_base.choose(i)
		"day_two":
			main.day_two.on_choice(i)
		"couch":
			_couch_decided(i)
		"railing":
			if i == 0:
				_start_fight()
			else:
				_resolve_railing(i)
				if i == 2:
					player.model.gesture(1.0)
		"counter":
			_counter_choice(i)
		"lunch":
			_lunch_choice(i)
		"hangout":
			_hangout_choice(i)
		"trivia":
			_trivia_choice(i)
		"judge":
			_judge_choice(i)
		"sleep":
			_sleep_choice(i)
		"unpack":
			main.unpack.on_choice(i)
		"hearing":
			main.hearing.on_choice(i)
		"academy":
			main.academy.on_choice(i)
		"gus":
			_gus_choice(i)
		"loop":
			main.free_loop.on_choice(i)
		"gig":
			main.daily_gigs.on_choice(i)

## What can Jules do right here? Returns [key, hint] or [] (main falls back to PC/NPC talk).
func focus() -> Array:
	var p := player.global_position
	var m := clock.minute
	if main.get("interiors") and main.interiors:     # Dec 12: interior doors + the free-play loop
		var itf: Array = main.interiors.focus(p)
		if not itf.is_empty():
			return itf
	if main.get("daily_gigs") and main.daily_gigs:     # Dec 22: today's gig (goes first at Mara's counter)
		var ggf: Array = main.daily_gigs.focus(p)
		if not ggf.is_empty():
			return ggf
	if main.get("free_loop") and main.free_loop:
		var lpf: Array = main.free_loop.focus(p)
		if not lpf.is_empty():
			return lpf
	if main.day_one:
		var df: Array = main.day_one.focus(p)
		if not df.is_empty():
			return df
	if main.day_two:
		var d2: Array = main.day_two.focus(p)
		if not d2.is_empty():
			return d2
	if main.academy:
		var af: Array = main.academy.focus(p)
		if not af.is_empty():
			return af
	if main.unpack:
		var u: Array = main.unpack.focus(p)
		if not u.is_empty():
			return u
	if main.inspect:
		var iv: Array = main.inspect.focus(p)
		if not iv.is_empty():
			return iv
	if main.hearing:
		var hf: Array = main.hearing.focus(p)
		if not hf.is_empty():
			return hf
	if main.home_base:
		var home: Array = main.home_base.focus(p)
		if not home.is_empty():
			return home
	if main.get("gadgets") and main.gadgets:     # Dec 16: gadget bench / parts crate / scanner in the bedroom
		var gf: Array = main.gadgets.focus(p)
		if not gf.is_empty():
			return gf
	var run := dwelling_run(m)
	if run >= 0 and p.distance_to(Vector3(-11.5, 0, -0.5)) < 3.2:
		return ["bus", "[E] ride the %s" % ("LAST BUS (leaves 23:45)" if run == LAST_BUS else "bus around the Harbor loop")]
	if p.distance_to(world.refs["bus_stop"]) < 2.6:
		return ["stop", "[E] check the timetable"]
	if railing_window() and p.distance_to(world.refs["railing"]) < 3.6:
		return ["railing", "[E] deal with the bag on the railing"]
	if _mara_at("cafe_counter") and p.distance_to(world.refs["cafe_counter_front"]) < 1.9:
		return ["counter", "[E] order from Mara"]
	if _mara_at("cafe_table") and p.distance_to(main.npc("Mara").global_position) < 2.4:
		return ["lunch", "[E] Mara's on lunch"]
	if state.flags["couch_choice"] == "sit" and p.distance_to(world.refs["landing_seat"]) < 1.3:
		return ["landing_sit", "[E] sit on the landing couch"]
	if p.distance_to(world.refs["bed"]) < 1.5:
		return ["bed", "[E] sleep"]
	if p.distance_to(world.refs["radio"]) < 1.4:
		return ["radio", "[E] radio %s" % ("off" if state.flags["radio_on"] else "on")]
	return []

func interact(key: String) -> void:
	if key.begins_with("interior:"):
		main.interiors.interact(key)
		return
	if key.begins_with("gadget:"):
		main.gadgets.interact(key)
		return
	if key.begins_with("gig:"):
		main.daily_gigs.interact(key)
		return
	if key.begins_with("loop:"):
		main.free_loop.interact(key)
		return
	if key.begins_with("day1:"):
		main.day_one.interact(key)
		return
	if key.begins_with("day2:"):
		main.day_two.interact(key)
		return
	if key.begins_with("academy:"):
		main.academy.interact(key)
		return
	if key.begins_with("unpack"):
		main.unpack.interact(key)
		return
	if key.begins_with("hearing"):
		main.hearing.interact(key)
		return
	if key.begins_with("inspect:"):
		main.inspect.interact(key)
		return
	match key:
		"home_visit":
			main.home_base.invite()
		"bus":
			_start_ride(dwelling_run(clock.minute))
		"stop":
			if last_bus_gone(clock.minute):
				main.say("TIMETABLE", "The last bus left at 23:45. It's gone. Next bus 06:10.")
			else:
				var nxt := -1
				for r in bus_runs:
					if r >= clock.minute:
						nxt = r
						break
				main.say("TIMETABLE", "Next bus %02d:%02d · LAST BUS 23:45 (after that, it's gone)" % [nxt / 60, nxt % 60])
		"railing":
			_ask("railing", "A senior tied a first-year's bag to the cafe railing. People are watching.",
				["Stand up to him (punch-up)", "Walk past", "Pile on (tug the strap higher)"])
		"counter":
			_open_counter()
		"lunch":
			_offer_lunch()
		"landing_sit":
			mode = "hang_landing"
			_t = 0.0
			_line_i = 99
			_next_line = 99999.0
			player.sit_at(world.refs["landing_sit_pos"], PI / 2)
		"bed":
			_ask("sleep", "Sleep until 07:00? (The game saves.)", ["Sleep", "Not yet"])
		"radio":
			state.flags["radio_on"] = not state.flags["radio_on"]
			amb.set_radio(state.flags["radio_on"])

func tick(delta: float) -> void:
	_t += delta
	var bus: Node3D = world.refs["bus"]
	if mode != "ride":
		var mr := main_run(clock.minute)
		if mr >= 0:
			_place_bus(bus, loop.trip_s(mr, clock.minute, DWELL), mr)
		else:
			bus.position = Vector3(-500, -50, 2.6)
	# v6: MELON DIABLO's bus sounds. Arrive when a run pulls in, depart when its dwell
	# ends (the last bus: in at 23:42, out at 23:45 on the dot, ridden or not).
	var run := dwelling_run(clock.minute)
	if run != _was_dwelling:
		if run >= 0 and mode != "ride":
			amb.bus_event("arrive", clock.minute)
		elif _was_dwelling >= 0 and (absf(clock.minute - (_was_dwelling + DWELL)) < 1.5):
			amb.bus_event("depart", clock.minute)
	_was_dwelling = run
	_place_loop_buses(clock.minute)
	# missed-the-last-bus bookkeeping (once per night)
	if clock.minute >= LAST_BUS + DWELL and clock.minute < LAST_BUS + DWELL + 1.0 and not state.flags.get("_missed_marked_%d" % clock.day, false):
		state.flags["_missed_marked_%d" % clock.day] = true
		if not state.flags["rode_last_bus"] or mode != "ride":
			if player.global_position.distance_to(world.refs["bus_stop"]) < 25.0 and mode != "ride":
				main.toast("The last bus just left. It's gone until 06:10.")
	_railing_tick(delta)
	match mode:
		"home_visit":
			main.home_base.tick_visit(delta)
		"wrestle":
			_wrestle_tick(delta)
		"hang_landing":
			_hang_landing_tick(delta)
		"fight":
			_fight_tick(delta)
		"ride":
			_ride_tick(delta)
		"lunch":
			_lunch_tick(delta)
