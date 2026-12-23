class_name AgentActions
extends RefCounted
## Agent bridge: the actions an AI player can take. Each `run` is a coroutine that lets the game
## play frames until the action completes or `timeout_s` of game (sim) time runs out.
## Design: docs/design/agent_bridge.md. NPCs never follow Jules; nothing here moves an NPC.

const SPEEDS := {"walk": 1.5, "jog": 3.3, "sprint": 5.2}
const HIGH := ["go_to", "interact", "talk", "choose", "board_on", "board_off", "skate_trick", "attack", "parry", "dodge", "wait", "sleep"]
const LOW := ["low"]
const BUTTONS := {"jump": "jump", "run": "run", "interact": "interact", "punch": "punch", "board": "board", "drop_board": "drop_board", "manual": "manual"}

var bridge: Node
var main: Node
var t := 0.0          # sim seconds used by the current action
var timeout := 120.0

func _init(b: Node) -> void:
	bridge = b

func ok(result := {}) -> Dictionary:
	return {"ok": true, "result": result}

func err(code: String, message: String, extra := {}) -> Dictionary:
	var e := {"code": code, "message": message}
	e.merge(extra)
	return {"ok": false, "error": e}

func frame() -> void:
	await bridge.get_tree().process_frame
	t += bridge.get_process_delta_time()

func timed_out() -> bool:
	return t >= timeout

func run(m: Node, action: String, req: Dictionary) -> Dictionary:
	main = m
	t = 0.0
	timeout = clampf(float(req.get("timeout_s", 120.0)), 0.05, 7200.0)
	match action:
		"go_to":
			return await go_to(req)
		"interact", "talk":
			return await interact(req, action)
		"choose":
			return await choose(req)
		"board_on":
			return await board(true)
		"board_off":
			return await board(false)
		"skate_trick":
			return await skate_trick(req)
		"attack", "parry", "dodge":
			return err("not_available", "Dive combat (Lampwell Threshold: attack / parry / dodge) isn't built yet. In the Training Room, 'wait' lets the rig's training autopilot play.")
		"wait":
			return await wait(req)
		"sleep":
			return await sleep()
		"low":
			return await low(req)
	return err("unknown_action", "Unknown action '%s'. Try: hello, reset, observe, places, quit, %s, low." % [action, ", ".join(HIGH)])

# ------------------------------------------------------------------ helpers
func blocked() -> String:
	if main.beats.menu.is_open:
		return "a menu is open: use choose {index}"
	if main.dive and main.dive.active != "":
		return "Jules is in the Training Room: use wait"
	if main.beats.busy():
		return "a scene is playing (%s): use wait or observe" % main.beats.mode
	if main.terminal and main.terminal.is_open:
		return "the PC terminal is open"
	return ""

## Let the game run until a menu opens, a Dive starts, or the beat goes quiet.
func settle(min_frames := 3) -> String:
	var dive_was: String = main.dive.active if main.dive else ""
	var n := 0
	while true:
		await frame()
		n += 1
		if n < min_frames:
			continue
		if main.beats.menu.is_open:
			return "menu"
		var dv: String = main.dive.active if main.dive else ""
		if dv != "" and dive_was == "":
			return "dive_started"
		if dv == "" and not main.beats.busy() and (main.academy == null or main.academy.in_class == ""):
			return "settled"
		if timed_out():
			return "timeout"
	return "settled"

static func zone(p: Vector3) -> String:
	if p.x > 4000.0:
		return "room"
	if p.y > 2.5 and p.x < 6.05 and p.x > -6.3 and p.z < -3.9 and p.z > -14.3:
		return "apt"
	if p.y > 2.5 and p.x >= 6.05 and p.x < 9.0 and p.z < -9.0 and p.z > -14.3:
		return "landing"
	return "out"

## Points from inside the apartment or the landing down to the street (the block's exits).
static func chain_down(z: String) -> Array:
	var fy := WorldBuilder.FLOOR_Y
	var c: Array = []
	if z == "apt":
		c.append(Vector3(4.8, fy, -11.7))
		c.append(Vector3(7.2, fy, -11.7))
	if z == "apt" or z == "landing":
		c.append(Vector3(7.2, fy, -10.2))
		c.append(Vector3(7.2, 0.0, -1.6))
	return c

func plan(a: Vector3, b: Vector3) -> Array:
	var za := zone(a)
	var zb := zone(b)
	if za == zb and za != "out":
		return [a, b]
	if za == "room" or zb == "room":
		return []
	var pts: Array = [a]
	pts.append_array(chain_down(za))
	var up := chain_down(zb)
	up.reverse()
	var s: Vector3 = pts[-1]
	var e: Vector3 = up[0] if not up.is_empty() else b
	if d2(s, e) > 6.0 and main.town:
		# the sidewalk graph, unless it detours a lot more than walking straight across (plazas, the quad)
		var route: Array = main.town.route_between(s, e)
		var L := 0.0
		var prev := s
		for q in route:
			L += d2(prev, q)
			prev = q
		L += d2(prev, e)
		if L <= d2(s, e) * 1.6 + 10.0:
			pts.append_array(route)
	pts.append_array(up)
	pts.append(b)
	return pts

static func d2(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

func _y(a: Vector3, b: Vector3, k: float, x: float, z: float) -> float:
	if a.y < 1.0 and b.y < 1.0 and zone(a) == "out" and zone(b) == "out":
		return TownData.ground_y(x, z)
	return lerpf(a.y, b.y, k)

# ------------------------------------------------------------------ go_to
func go_to(req: Dictionary) -> Dictionary:
	var tid := str(req.get("target", ""))
	if tid == "objective":
		tid = AgentObs.objective_target(main)
		if tid == "":
			return err("no_objective", "There is no objective target right now.")
	var o := AgentObs.find(main, tid)
	if o.is_empty():
		return err("unknown_target", "No object or place '%s'. Use ids from obs.nearby, obs.objective.target_id or the 'places' action." % tid)
	if str(req.get("via", "")) == "bus":
		return err("not_available", "go_to never rides the bus by itself. Walk, or go_to the stop and interact with 'beat:bus' while it waits (last bus 23:45).")
	var b := blocked()
	if b != "":
		return err("busy", b)
	var gait := str(req.get("gait", "jog"))
	if not SPEEDS.has(gait):
		return err("bad_args", "gait must be walk, jog or sprint")
	var pl = main.player
	if pl.seated:
		pl.stand_up(pl.global_position + Vector3(0, 0.1, 0.6))
	if pl.board_state == "ride":
		pl.board_action()
	var goal: Vector3 = o["pos"]
	var reach: float = float(req.get("reach", o["reach"]))
	var start: Vector3 = pl.global_position
	if zone(start) == "room" and zone(goal) != "room":
		return err("in_room", "Jules is inside a room. interact with 'beat:academy:exit' first.")
	if zone(start) != "room" and zone(goal) == "room":
		return err("not_in_room", "That's inside a building. go_to its door and interact to enter first.")
	if d2(start, goal) <= reach and absf(start.y - goal.y) < 2.0:
		return ok({"arrived": true, "target": tid, "distance": snappedf(start.distance_to(goal), 0.01), "path_m": 0.0})
	var pts := plan(start, goal)
	var spd: float = SPEEDS[gait]
	var walked := 0.0
	var reason := "arrived"
	pl.set_physics_process(false)
	pl.velocity = Vector3.ZERO
	pl.model.gait_hint = gait
	var pos := start
	var i := 1
	var seg_k := 0.0
	while i < pts.size():
		var a: Vector3 = pts[i - 1]
		var c: Vector3 = pts[i]
		var seg := Vector3(c.x - a.x, 0, c.z - a.z)
		var L := seg.length()
		if L < 0.01:
			i += 1
			seg_k = 0.0
			continue
		await frame()
		var dt: float = bridge.get_process_delta_time()
		seg_k = minf(1.0, seg_k + spd * dt / L)
		var x := lerpf(a.x, c.x, seg_k)
		var z := lerpf(a.z, c.z, seg_k)
		pos = Vector3(x, _y(a, c, seg_k, x, z), z)
		walked += spd * dt
		pl.global_position = pos + Vector3(0, 0.05, 0)
		pl.model.rotation.y = atan2(seg.x, seg.z)
		pl.yaw = atan2(-seg.x, -seg.z)
		pl.model.animate(dt, spd)
		pl._update_cam(dt)
		if seg_k >= 1.0:
			i += 1
			seg_k = 0.0
		if i >= pts.size() - 1 and d2(pos, goal) <= reach and absf(pos.y - goal.y) < 2.0:
			break
		if main.beats.menu.is_open or main.beats.busy():
			reason = "interrupted"
			break
		if timed_out():
			reason = "timeout"
			break
	pl.model.gait_hint = ""
	pl.stand_up(pl.global_position + Vector3(0, 0.05, 0))
	pl.set_physics_process(true)
	await frame()
	var fin: Vector3 = pl.global_position
	var res := {"arrived": reason == "arrived", "reason": reason, "target": tid, "distance": snappedf(fin.distance_to(goal), 0.01), "path_m": snappedf(walked, 0.1)}
	if reason == "timeout":
		return {"ok": false, "error": {"code": "timeout", "message": "Still on the way after %.0f s of game time; send go_to again." % timeout}, "result": res}
	return ok(res)

# ------------------------------------------------------------------ interact / talk / choose
func interact(req: Dictionary, verb: String) -> Dictionary:
	var id := str(req.get("id", req.get("target", "")))
	if id == "":
		return err("bad_args", "%s needs an 'id' (use obs.focus.id or an id from obs.nearby)" % verb)
	var b := blocked()
	if b != "":
		return err("busy", b)
	var key := id.split("#")[0]
	main._update_focus()
	if main._focus != key:
		var o := AgentObs.find(main, id)
		if o.is_empty():
			return err("unknown_id", "No object '%s' here. Current focus: '%s'." % [id, main._focus])
		var dist: float = main.player.global_position.distance_to(o["pos"])
		if dist > float(o["reach"]) + 2.5:
			return err("too_far", "'%s' is %.1f m away: go_to it first." % [id, dist], {"distance": snappedf(dist, 0.01)})
		# close: step right up to it, then look again
		var r := await go_to({"target": id, "reach": minf(0.45, float(o["reach"])), "gait": "walk", "timeout_s": 10.0})
		main._update_focus()
		if main._focus != key:
			return err("not_in_focus", "Standing by '%s' but [E] would do '%s' here." % [id, main._focus], {"focus": main._focus, "hint": main.hud_hint.text})
	if verb == "talk" and not (key.begins_with("npc:") or key.begins_with("town:") or key == "beat:academy:bram" or key == "beat:counter" or key == "beat:lunch"):
		return err("not_a_person", "'%s' isn't someone to talk to; use interact." % id)
	main._interact()
	var how := await settle()
	return ok({"used": key, "then": how})

func choose(req: Dictionary) -> Dictionary:
	var menu: ChoiceMenu = main.beats.menu
	if not menu.is_open:
		return err("no_menu", "No menu is open.")
	if not req.has("index"):
		return err("bad_args", "choose needs 'index' (0-based)")
	var i := int(req["index"])
	if i < 0 or i >= menu.options.size():
		return err("bad_index", "index %d is out of range 0..%d" % [i, menu.options.size() - 1])
	var picked := str(menu.options[i])
	menu.pick(i)
	var how := await settle()
	return ok({"picked": picked, "then": how})

# ------------------------------------------------------------------ board / skate
func board(on: bool) -> Dictionary:
	var pl = main.player
	var b := blocked()
	if b != "":
		return err("busy", b)
	if zone(pl.global_position) != "out":
		return err("not_here", "No skating indoors.")
	if on:
		if pl.board_state == "ride":
			return ok({"board": "ride"})
		if pl.board_state != "carry":
			return err("no_board", "Jules isn't carrying the board (state: %s)." % pl.board_state)
	elif pl.board_state != "ride":
		return ok({"board": pl.board_state})
	pl.board_action()
	for k in 6:
		await frame()
	return ok({"board": pl.board_state})

func skate_trick(req: Dictionary) -> Dictionary:
	var pl = main.player
	if pl.board_state != "ride":
		return err("not_riding", "board_on first.")
	var name := str(req.get("name", ""))
	var held: Array = []
	var frames := 0
	match name:
		"ollie":
			held = ["jump"]
			frames = 45
		"manual":
			held = ["manual"]
			frames = 90
		"push":
			held = ["move_forward"]
			frames = 30
		_:
			return err("bad_args", "skate_trick name: ollie, manual or push")
	var r := await press(held, Vector2.ZERO, frames, name == "ollie")
	return ok({"trick": pl.trick_text, "speed": snappedf(pl.speed, 0.01)})

func press(held: Array, stick: Vector2, frames: int, tap := false) -> int:
	var n := 0
	for k in frames:
		for a in held:
			if not tap or k == 0:
				Input.action_press(a)
			elif tap and k == 1:
				Input.action_release(a)
		_stick(stick)
		await bridge.get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		n += 1
	for a in held:
		Input.action_release(a)
	_stick(Vector2.ZERO)
	return n

func _stick(v: Vector2) -> void:
	for a in ["move_left", "move_right", "move_forward", "move_back"]:
		Input.action_release(a)
	if v.x < -0.01:
		Input.action_press("move_left", clampf(-v.x, 0, 1))
	if v.x > 0.01:
		Input.action_press("move_right", clampf(v.x, 0, 1))
	if v.y < -0.01:
		Input.action_press("move_forward", clampf(-v.y, 0, 1))
	if v.y > 0.01:
		Input.action_press("move_back", clampf(v.y, 0, 1))

# ------------------------------------------------------------------ wait / sleep
func wait(req: Dictionary) -> Dictionary:
	var mins := float(req.get("minutes", 1.0))
	if (mins <= 0.0 or mins > 24.0 * 60.0) and not req.has("seconds"):
		return err("bad_args", "minutes must be in 0..1440 (or pass seconds of game time)")
	var clock: DayNight = main.clock
	if main.dive and main.dive.active != "":
		# the Training Room: the rig's autopilot plays until the run ends
		main.dive.auto = true
		if not req.has("timeout_s"):
			timeout = 300.0
		while main.dive.active != "" and not timed_out():
			await frame()
		main.dive.auto = false
		var how := await settle()
		return ok({"dive": "ended" if main.dive.active == "" else "running", "then": how})
	if main.beats.menu.is_open:
		return err("busy", "a menu is open: use choose {index}")
	var start := clock.day * 1440.0 + clock.minute
	if bool(req.get("skip", false)):
		if clock.paused:
			return err("clock_off", "The clock is off (FIRST DAY morning); skip works once the bell rings.")
		var left := mins
		while left > 0.0:
			var h := minf(60.0, left)
			clock.advance(h)
			main.place_npcs()
			left -= h
			for k in 2:
				await frame()
			if main.beats.menu.is_open:
				break
		return ok({"waited_min": snappedf(clock.day * 1440.0 + clock.minute - start, 0.01), "skipped": true})
	var sim_needed := mins / maxf(clock.rate(), 0.01)
	if req.has("seconds"):
		sim_needed = clampf(float(req["seconds"]), 0.0, 3600.0)
		mins = 1e9 if clock.paused else sim_needed * clock.rate()
	if not req.has("timeout_s"):
		timeout = sim_needed * 3.0 + 5.0
	var reason := "done"
	while true:
		await frame()
		var gone: float = clock.day * 1440.0 + clock.minute - start
		if clock.paused and t >= sim_needed:
			break
		if not clock.paused and gone >= mins:
			break
		if main.beats.menu.is_open:
			reason = "menu"
			break
		if timed_out():
			reason = "timeout"
			break
	return ok({"waited_min": snappedf(clock.day * 1440.0 + clock.minute - start, 0.01), "reason": reason, "sim_s": snappedf(t, 0.01)})

func sleep() -> Dictionary:
	var b := blocked()
	if b != "":
		return err("busy", b)
	main._update_focus()
	if main._focus != "beat:bed" and main.player.global_position.distance_to(main.world.refs["bed"]) < 4.0:
		await go_to({"target": "beat:bed", "reach": 0.45, "gait": "walk", "timeout_s": 10.0})
		main._update_focus()
	if main._focus != "beat:bed":
		var dist: float = main.player.global_position.distance_to(main.world.refs["bed"])
		return err("not_at_bed", "Jules has to be at the bed (%.1f m away): go_to 'beat:bed'." % dist, {"distance": snappedf(dist, 0.01)})
	var day0: int = main.clock.day
	main._interact()
	await frame()
	if not main.beats.menu.is_open:
		return err("no_menu", "The bed didn't offer sleep.")
	main.beats.menu.pick(0)
	await settle()
	return ok({"slept": true, "day": main.clock.day, "from_day": day0, "clock": main.clock.clock_text(), "day1_done": bool(main.state.flags.get("day1_done", false))})

# ------------------------------------------------------------------ low level
func low(req: Dictionary) -> Dictionary:
	var frames := clampi(int(req.get("frames", 6)), 1, 600)
	var mv: Array = req.get("move", [0, 0]) if typeof(req.get("move", [0, 0])) == TYPE_ARRAY else [0, 0]
	var lk: Array = req.get("look", [0, 0]) if typeof(req.get("look", [0, 0])) == TYPE_ARRAY else [0, 0]
	if mv.size() != 2 or lk.size() != 2:
		return err("bad_args", "move and look are [x, y] pairs")
	var btn = req.get("buttons", {})
	if typeof(btn) != TYPE_DICTIONARY:
		return err("bad_args", "buttons is an object like {\"jump\": true}")
	var held: Array = []
	var pl = main.player
	var sprint := false
	for k in btn:
		if not bool(btn[k]):
			continue
		if k == "sprint":
			sprint = true
		elif BUTTONS.has(k):
			held.append(BUTTONS[k])
		else:
			return err("bad_args", "unknown button '%s' (jump, sprint, run, interact, punch, board, drop_board, manual)" % k)
	pl.yaw += float(lk[0])
	pl.pitch = clampf(pl.pitch + float(lk[1]), -1.2, 0.25)
	var keep: String = pl.forced_gait
	if sprint:
		pl.set_gait("sprint")
	# "interact" is the game's [E]: main reads it in _process
	var n := await press(held, Vector2(clampf(float(mv[0]), -1, 1), clampf(float(mv[1]), -1, 1)), frames)
	if sprint:
		pl.set_gait(keep)
	return ok({"frames": n, "pos": AgentObs.r3(pl.global_position), "speed": snappedf(Vector2(pl.velocity.x, pl.velocity.z).length(), 0.01)})
