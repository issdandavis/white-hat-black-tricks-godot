extends SceneTree
## Dec 22: the Pixel Arcade on the real main scene: when the door opens and when it does not, what is inside, a paid go on
## a machine with a score that stays, the Lyceum Wall, saving inside, and the way out.
##   godot --headless --fixed-fps 60 --path . -s res://tools/arcade_door_check.gd
const ID := "pixel_arcade"
const GAME := "parry_pulse"

var passes := 0
var fails: Array = []
var m: Node
var it: Interiors
var pl: Node3D

func ok(c: bool, label: String) -> void:
	if c:
		passes += 1
	else:
		fails.append(label)
	print("ARCADE_DOOR_%s " % ("OK  " if c else "FAIL"), label)

func _initialize() -> void:
	_run.call_deferred()

func _phys(n: int) -> void:
	for i in n:
		await physics_frame

func _at(p: Vector3) -> Array:
	pl.stand_up(p)
	return m.beats.focus()

func _key(p: Vector3) -> String:
	var f := _at(p)
	return "" if f.is_empty() else str(f[0])

func _hour(minute: float) -> void:
	m.clock.minute = minute
	m.clock.apply()

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == "res://scenes/main.tscn" and cs.get("free_loop") != null:
			m = cs
			break
	await _phys(30)
	it = m.interiors
	pl = m.player
	m.clock.paused = true
	ok(Interiors.DOORS.has(ID), "the Pixel Arcade has a door")
	if not Interiors.DOORS.has(ID):
		_end()
		return
	var door: Vector3 = Interiors.DOORS[ID]["door"]
	var front := Vector3(-16.0, 0.1, 11.6)
	# before free play the street machine works as it always did
	_hour(720.0)
	ok(_key(front) == "", "before free play: no door prompt")
	await _phys(3)
	ok(not it._open_signs[ID].visible and not it.replaces_station("arcade"), "before free play: no OPEN sign, the machine in the street stays")
	m.free_loop.start_loop()
	m.free_loop.data().merge({"step": FreeLoop.STEPS.size(), "done": true}, true)
	for h in [[180.0, false], [539.0, false], [540.0, true], [780.0, true], [1439.0, true]]:
		_hour(h[0])
		await _phys(2)
		var k := _key(front)
		ok(k == ("interior:enter:" if h[1] else "interior:closed:") + ID and it._open_signs[ID].visible == h[1], "%02d:%02d %s (%s)" % [int(h[0]) / 60, int(h[0]) % 60, "open" if h[1] else "closed", k])
	ok(it.replaces_station("arcade") and not it.replaces_station("noodles"), "in free play the door takes the place of the street machine, the noodle bar stays")
	ok(front.distance_to(FreeLoop.ROUTER) > Interiors.REACH and not _key(FreeLoop.ROUTER + Vector3(0, 0.1, 0)).begins_with("interior"), "the router box beside it is not covered by the door")
	# go in
	_hour(840.0)
	_at(front)
	it.interact("interior:enter:" + ID)
	await _phys(40)
	ok(it.current == ID and it.node != null, "inside")
	var room: Node3D = it.node
	ok(absf(pl.global_position.y - Interiors.BASE.y) < 0.25, "standing on the floor (y %.2f)" % (pl.global_position.y - Interiors.BASE.y))
	for d in [Vector3(1, 0, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 0, -1)]:
		pl.stand_up(Interiors.BASE + Vector3(0.6, 0.1, 0.4))
		await _phys(4)
		for i in 240:
			pl.velocity = d * 5.0 + Vector3(0, pl.velocity.y, 0)
			pl.move_and_slide()
			await physics_frame
		var lp: Vector3 = it.local(pl.global_position)
		ok(absf(lp.x) < 6.0 and absf(lp.z) < 4.5 and lp.y > -0.3, "a wall or a machine stops him towards %s (%.1f, %.1f)" % [str(d), lp.x, lp.z])
	for x in [-5.5, -4.31, -3.07, -1.7, -0.46, 1.0, 2.24, 3.6]:      # the gaps between the machines
		pl.stand_up(Interiors.BASE + Vector3(x, 0.1, -2.0))
		await _phys(4)
		for i in 150:
			pl.velocity = Vector3(0, pl.velocity.y, -5.0)
			pl.move_and_slide()
			await physics_frame
		var z: float = it.local(pl.global_position).z
		ok(z > -3.7 or absf(x) > 3.4, "nobody gets behind the machines at x %.2f (z %.2f)" % [x, z])
	# everything in the room answers, and nothing hides behind something else
	var notes := {}
	var keys: Array = []
	for s in room.spots:
		var k := _key(Interiors.BASE + s[1] + Vector3(0, 0.1, 0))
		keys.append(k)
		ok(k == "interior:room:" + str(s[0]), "prompt at %s (%s)" % [str(s[0]), k])
	for d in room.words["machines"]:
		if d.has("note"):
			notes[d["note"]] = true
			ok(str(d.get("look", "")) != "" and str(d["note"]) != "", "%s has a note and a line" % d["name"])
	ok(notes.size() == 4, "four machines are off, each with its own note")
	var heard := []
	for i in 2:
		m.beats.interact("interior:room:note:ROCKET")
		heard.append(m.hud_talk.text)
	ok(heard[0].contains("It launched") and heard[1].begins_with("JULES"), "[E] reads the note, then Jules has a thought")
	var wide := []
	for l in room.find_children("*", "Label3D", true, false):
		var at: Vector3 = l.global_position - Interiors.BASE
		if at.z < -3.0 and at.y < 2.2 and l.get_aabb().size.x > 0.75:
			wide.append(l.text)
	ok(wide.is_empty(), "every text fits its machine %s" % str(wide))
	ok(room._hi.keys() == ["fry_guard", "parry_pulse"], "two machines work (%s)" % str(room._hi.keys()))
	m.free_loop.data().merge({"done": false}, true)
	for i in FreeLoop.STEPS.size():
		m.free_loop.data()["step"] = i
		var t: Vector3 = m.free_loop.target()
		if m.free_loop.step_id() != "surf":
			ok(t.distance_to(Interiors.BASE + room.exit_door) < 0.1, "loop step %s: the way leads out of the arcade" % m.free_loop.step_id())
	m.free_loop.data().merge({"step": FreeLoop.STEPS.size(), "done": true}, true)
	# no money, no game
	var at_game: Vector3
	for s in room.spots:
		if s[0] == "play:" + GAME:
			at_game = Interiors.BASE + s[1] + Vector3(0, 0.1, 0)
	_at(at_game)
	m.state.money = 0
	m.beats.interact("interior:room:play:" + GAME)
	ok(m.state.money == 0 and (m.arcade_host == null or not m.arcade_host.is_open), "no money: a line, no game")
	m.state.money = 5
	m.beats.interact("interior:room:play:" + GAME)
	var host: ArcadeHost = m.arcade_host
	ok(host != null and host.is_open and pl.frozen and m.state.money == 4, "one dollar: the game is open, Jules stands still (money %d)" % m.state.money)
	# play it: a hand that parries, until the run ends
	var guard := 0
	while host.is_open and host.session.active and not host.session.sim.is_done() and guard < 20000:
		guard += 1
		var o: Dictionary = host.session.sim.observe()
		var soon: bool = o["phase"] == "tell" and float(o["time_to_strike"]) < 0.1
		for a in [["dive_parry", soon and o["kind"] == "pulse"], ["dive_dodge", soon and o["kind"] == "ring"]]:
			if a[1]:
				Input.action_press(a[0])
			else:
				Input.action_release(a[0])
		await physics_frame
	Input.action_release("dive_parry")
	Input.action_release("dive_dodge")
	ok(host.session.sim.is_done(), "the run ends (score %d)" % host.session.sim.score())
	await _phys(90)
	Input.action_press("interact")
	await _phys(3)
	Input.action_release("interact")
	await _phys(6)
	var hi: int = room.best_score(GAME)
	ok(not host.is_open and not pl.frozen, "stepped back, Jules can move again")
	ok(hi > 0 and room._hi[GAME].text.contains(room.num(hi)), "the score is on the machine (%s)" % room._hi[GAME].text)
	# the other machine: opens, listens, can be left in the middle
	for s in room.spots:
		if s[0] == "play:fry_guard":
			_at(Interiors.BASE + s[1] + Vector3(0, 0.1, 0))
	m.beats.interact("interior:room:play:fry_guard")
	await _phys(3)
	ok(host.is_open and host.session.cabinet == "fry_guard" and m.state.money == 3, "FRY GUARD opens for another dollar")
	var silent := []
	for k in host.session.manifest["sounds"]:
		if not ResourceLoader.exists(str(host.session.manifest["sounds"][k])):
			silent.append(k)
	ok(host.session.manifest["sounds"].size() == 6 and silent.is_empty(), "all its sounds are there %s" % str(silent))
	for turn in [["move_left", -1], ["move_right", 1]]:
		Input.action_press(turn[0])
		await _phys(4)
		Input.action_release(turn[0])
		await _phys(4)
		ok(int(host.session.sim.observe()["look"]) == turn[1], "%s turns the guard" % turn[0])
	Input.action_press("dive_attack")
	await _phys(3)
	Input.action_release("dive_attack")
	await _phys(3)
	ok(not host._sounds.is_empty(), "a stomp can be heard")
	Input.action_press("ui_cancel")
	await _phys(3)
	Input.action_release("ui_cancel")
	await _phys(6)
	ok(not host.is_open and not pl.frozen, "Esc walks away from it")
	m.state.flags["arcade"]["hi"].erase("fry_guard")
	# the wall takes whole names
	ok(room.keeper_here() and room.unwritten() == GAME, "14:00: Marlow is there and asks for the name")
	_at(Interiors.BASE + room.counter_front + Vector3(0, 0.1, 0))
	m.beats.interact("interior:room:keeper")
	await _phys(2)
	ok(room.unwritten() == "" and int(room.chalked()[GAME]) == hi, "chalked up")
	ok(room._board.get_child_count() == 1 and room._board.get_child(0).text.contains("Jules") and room._board.get_child(0).text.contains(room.num(hi)), "Jules is on the Lyceum Wall")
	var said := {}
	for i in 3:
		m.beats.interact("interior:room:keeper")
		said[m.hud_talk.text] = true
	ok(said.size() == 3, "Marlow has more than one line")
	_hour(600.0)
	await _phys(3)
	ok(not room.keeper.visible and room._away.visible and room._away_label.text.contains("13:15"), "10:00: nobody at the counter, a sign says when (%s)" % room._away_label.text.replace("\n", " / "))
	ok(_key(Interiors.BASE + room.counter_front + Vector3(0, 0.1, 0)) == "", "nothing to do there then")
	m.state.flags["arcade"]["hi"][GAME] = hi + 50
	ok(_key(Interiors.BASE + room.counter_front + Vector3(0, 0.1, 0)) == "interior:room:keeper", "a better score can be chalked up without him")
	m.beats.interact("interior:room:keeper")
	ok(int(room.chalked()[GAME]) == hi + 50, "and it is")
	# save inside, load: back on the street, the scores are kept
	m.save_game()
	m.state.flags["arcade"] = {"hi": {}, "plays": 0}
	m.load_game()
	await _phys(20)
	var a: Dictionary = m.state.flags["arcade"]
	ok(it.current == "" and pl.global_position.distance_to(Interiors.DOORS[ID]["out"]) < 1.0, "a save made inside loads in front of the door")
	ok(int(a["hi"][GAME]) == hi + 50 and int(a["wall"][GAME]) == hi + 50, "score and wall survive the save")
	# in and out once more
	_hour(840.0)
	it.enter(ID)
	await _phys(10)
	ok(it.node._board.get_child_count() == 1, "the name is still on the wall")
	ok(_key(Interiors.BASE + it.node.exit_door + Vector3(0, 0.1, -0.6)) == "interior:exit", "the way out has a prompt")
	it.interact("interior:exit")
	await _phys(20)
	ok(it.current == "" and pl.global_position.distance_to(Interiors.DOORS[ID]["out"]) < 1.0 and pl.global_position.y > -0.2, "back on Front St (%s)" % str(pl.global_position.snapped(Vector3.ONE * 0.1)))
	ok(door.z > pl.global_position.z, "in front of the building, not in it")
	GameState.delete_save()
	_end()

func _end() -> void:
	if fails.is_empty():
		print("ARCADE_DOOR_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("ARCADE_DOOR_CHECK FAIL %d of %d: %s" % [fails.size(), passes + fails.size(), "; ".join(fails)])
		quit(1)
