class_name AgentActions
extends RefCounted
## Agent bridge: the actions an AI player can take. Each `run` is a coroutine that lets the game
## play frames until the action completes or `timeout_s` of game (sim) time runs out.
## Design: docs/design/agent_bridge.md. NPCs never follow Jules; nothing here moves an NPC.

const SPEEDS := {"walk": 1.5, "jog": 3.3, "sprint": 5.2}
const HIGH := ["go_to", "interact", "talk", "choose", "board_on", "board_off", "skate_trick", "attack", "parry", "dodge", "wait", "sleep", "close_terminal", "terminal", "save", "load",
	"build_mode", "build_list_pieces", "build_place", "build_remove", "build_undo", "build_save", "build_status", "lan_status", "traffic_set"]
const LOW := ["low"]
const BUTTONS := {"jump": "jump", "run": "run", "interact": "interact", "punch": "punch", "board": "board", "drop_board": "drop_board", "manual": "manual", "ui_cancel": "ui_cancel", "skip_hour": "skip_hour"}

var bridge: Node
var main: Node
var t := 0.0          # sim seconds used by the current action
var timeout := 120.0
var leg_until := INF   # chase_guide: end a go_to leg early (sim seconds) so the target's new position is re-read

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
		"attack":
			return await attack(req)
		"parry":
			return await parry(req)
		"dodge":
			return await dodge(req)
		"wait":
			return await wait(req)
		"sleep":
			return await sleep()
		"close_terminal":
			return await close_terminal()
		"terminal":
			return await terminal_cmd(req)
		"low":
			return await low(req)
		"save", "load":
			return await save_load(action)
		"build_mode", "build_list_pieces", "build_place", "build_remove", "build_undo", "build_save", "build_status":
			return await build_cmd(action, req)
		"traffic_set":
			# Dec 11: {density: off|low|medium|high}; respawns the cars from the reset seed (not saved to settings)
			var tr = main.get("traffic")
			if tr == null:
				return err("unavailable", "no traffic system in this scene")
			var d := str(req.get("density", ""))
			if not d in Traffic.DENSITIES:
				return err("bad_args", "density must be one of off, low, medium, high")
			tr.set_density(d)
			return ok(tr.obs())
		"lan_status":
			var ls := LanMultiplayer.session(main)
			if ls == null:
				return ok({"role": "off", "connected": false, "peers": [], "peer_count": 0})
			var lo := ls.obs()
			if bool(req.get("records", false)):
				lo["build"]["records"] = ls.build_records()
			return ok(lo)
		"self_model", "self_model_edit":
			# Dec 20 AI self-modeling: observation of the first-person self model / edits on it
			var fp = main.get("fp_body")
			if fp == null or not fp._find_model():
				return err("unavailable", "no first-person self-model (detailed hero model not loaded)")
			if action == "self_model_edit":
				var r: Dictionary = fp.ai_edit(req)
				if not bool(r.get("ok", false)):
					return err("bad_args", str(r.get("error", "edit failed")))
			return ok(fp.self_model_observation())
	return err("unknown_action", "Unknown action '%s'. Try: hello, reset, observe, places, quit, %s, low." % [action, ", ".join(HIGH)])

# ------------------------------------------------------------------ helpers
func blocked() -> String:
	if main.day_summary and main.day_summary.is_open:
		return "the day summary is open: choose {index: 0} (Wake up)"
	if lampwell():
		return "Jules is in Lampwell Threshold: use attack / parry / dodge, go_to 'lampwell:next', interact to log out"
	if main.beats.menu.is_open:
		return "a menu is open: use choose {index}"
	if main.dive and main.dive.active != "":
		return "Jules is in the Training Room: use wait"
	if main.beats.busy() and main.beats.mode == "inspect":
		return "an object is being inspected: put it down with low {buttons:{interact:true}} (or ui_cancel)"
	if main.beats.busy():
		return "a scene is playing (%s): use wait or observe" % main.beats.mode
	if main.terminal and main.terminal.is_open:
		return "the PC terminal is open: use close_terminal (or low {buttons:{ui_cancel:true}}) to leave, or terminal {command} to type a CampusOS command (try 'help')"
	return ""

## Let the game run until a menu opens, a Dive starts, or the beat goes quiet.
func settle(min_frames := 3, dive_before := "~") -> String:
	var dive_was: String = (main.dive.active if main.dive else "") if dive_before == "~" else dive_before
	var n := 0
	while true:
		await frame()
		n += 1
		if n < min_frames:
			continue
		if main.beats.menu.is_open:
			return "menu"
		if main.day_summary and main.day_summary.is_open:
			return "summary"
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
	if lampwell():
		return await lw_go(req)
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
	if tid == "ione" and not req.get("_leg", false):
		return await chase_guide(req, o)
	if zone(start) == "room" and zone(goal) != "room":
		return err("in_room", "Jules is inside a room. interact with 'beat:academy:exit' first.")
	if zone(start) != "room" and zone(goal) == "room":
		return err("not_in_room", "That's inside a building. go_to its door and interact to enter first.")
	if d2(start, goal) <= reach and absf(start.y - goal.y) < 2.0 and not req.get("_leg", false):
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
		if t >= leg_until:
			reason = "leg"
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

# ------------------------------------------------------------------ chasing a moving guide (Ione's tour)
## go_to 'ione' used to aim at where she stood when the call started and count as arrived at her 3.5 m reach. But Ione only
## stops, turns and speaks while she is WAITING at a tour stop (day_one._guide_tick), and a go_to that is already in reach
## returns without letting any game time pass, so she never got to walk on or finish. Now the bridge follows her: it re-reads her
## position every ~0.4 s, keeps within ~2 m while she walks, and arrives once she has stopped and Jules is within reach
## (or her stop line has just played). The result says which tour stop that was.
func chase_guide(req: Dictionary, o: Dictionary) -> Dictionary:
	var d1: DayOne = main.day_one
	var pl = main.player
	var reach := float(req.get("reach", o["reach"]))
	var gait := str(req.get("gait", "jog"))
	var ev0: int = d1.log_events.size()
	var walked := 0.0
	var reason := "arrived"
	var said := false
	while true:
		if d1 == null or not d1.active() or not d1.guide.visible:
			reason = "guide_gone"
			break
		for k in range(ev0, d1.log_events.size()):
			if d1.log_events[k][0] == "guide":
				said = true
		if said:
			break
		var g: Vector3 = d1.guide.position
		var dd := d2(pl.global_position, g)
		if dd <= reach and not d1._g_walking and absf(pl.global_position.y - g.y) < 2.0:
			await frame()   # she is waiting and Jules is in reach: one tick lets her turn and speak
			continue
		if main.beats.menu.is_open or main.beats.busy():
			reason = "interrupted"
			break
		if timed_out():
			reason = "timeout"
			break
		if dd <= 2.0:
			await frame()   # close behind her while she walks: let her walk on
			continue
		var p0: Vector3 = pl.global_position
		leg_until = t + 0.4
		var leg := await go_to({"target": "ione", "reach": 1.5, "gait": gait, "_leg": true})
		leg_until = INF
		walked += p0.distance_to(pl.global_position)
		if not leg.get("ok", false) and str(leg.get("error", {}).get("code", "")) not in ["timeout"]:
			return leg
	var stop := -1
	for k in range(ev0, d1.log_events.size()):
		if d1.log_events[k][0] == "guide":
			said = true
			stop = int(d1.log_events[k][1])
	var fin: Vector3 = pl.global_position
	var gp: Vector3 = d1.guide.position
	var res := {"arrived": reason in ["arrived", "guide_gone"], "reason": reason, "target": "ione", "distance": snappedf(fin.distance_to(gp), 0.01), "path_m": snappedf(walked, 0.1),
		"tour_stop": stop, "guide_spoke": said, "tour_done": not (d1.active() and d1.guide.visible)}
	if reason == "timeout":
		return {"ok": false, "error": {"code": "timeout", "message": "Still chasing Ione after %.0f s of game time; send go_to again." % timeout}, "result": res}
	return ok(res)

# ------------------------------------------------------------------ interact / talk / choose
func interact(req: Dictionary, verb: String) -> Dictionary:
	var id := str(req.get("id", req.get("target", "")))
	if lampwell():
		return await lw_logout()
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
	if main.day_summary and main.day_summary.is_open:
		if int(req.get("index", 0)) != 0:
			return err("bad_index", "The summary has one button: index 0 (Wake up).")
		var sd: int = int(main.day_summary.data.get("story_day", 0))
		main.day_summary.wake_up()
		var how0 := await settle()
		return ok({"picked": "Wake up", "summary_day": sd, "then": how0, "day": main.clock.day, "clock": main.clock.clock_text()})
	var menu: ChoiceMenu = main.beats.menu
	if not menu.is_open:
		return err("no_menu", "No menu is open.")
	if not req.has("index"):
		return err("bad_args", "choose needs 'index' (0-based)")
	var i := int(req["index"])
	if i < 0 or i >= menu.options.size():
		return err("bad_index", "index %d is out of range 0..%d" % [i, menu.options.size() - 1])
	var picked := str(menu.options[i])
	var dive_before: String = main.dive.active if main.dive else ""
	menu.pick(i)
	var how := await settle(3, dive_before)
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
	if lampwell():
		# Lampwell Threshold: no autopilot. Time passes; the enemies keep coming.
		var secs := clampf(float(req.get("seconds", mins * 60.0 / maxf(clock.rate(), 0.01))), 0.0, 60.0)
		var m0: int = main.dive.melee.events.size()
		while t < secs and lampwell():
			await frame()
		return ok({"dive": "lampwell", "sim_s": snappedf(t, 0.01), "events": main.dive.melee.events.slice(m0)})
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

## Phase 1: save / load the bridge's own per-port slot (user://agent_saves/port_N.json), like F5 / F9.
func save_load(which: String) -> Dictionary:
	var b := blocked()
	if b != "":
		return err("busy", b)
	if which == "save":
		var okk: bool = main.state.save(main.clock, main.player.global_position, main.player.yaw)
		await frame()
		return ok({"saved": okk, "path": GameState.save_path, "clock": main.clock.clock_text()}) if okk else err("save_failed", "Couldn't write %s" % GameState.save_path)
	if not GameState.has_save():
		return err("no_save", "Nothing saved yet: send save first.")
	main.load_game()
	var how := await settle()
	return ok({"loaded": true, "day": main.clock.day, "clock": main.clock.clock_text(), "then": how})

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
	return ok({"summary": main.day_summary != null and main.day_summary.is_open, "slept": true, "day": main.clock.day, "from_day": day0, "clock": main.clock.clock_text(), "day1_done": bool(main.state.flags.get("day1_done", false))})

# ------------------------------------------------------------------ PC terminal (CampusOS)
func _send_cancel(pressed: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = "ui_cancel"
	ev.pressed = pressed
	Input.parse_input_event(ev)

## Commands `terminal` may type: all local, read-only or sandboxed. `done`/`workshop`/`submit`/`transit` change story state
## and stay human-only for now.
const TERMINAL_OK := ["help", "mail", "hint", "schedule", "classes", "license", "credits", "evidence", "notebook", "status", "run", "clear", "lab", "exit", "quit", "logout"]

## close_terminal: leave the PC (same as Escape).
func close_terminal() -> Dictionary:
	if main.terminal == null or not main.terminal.is_open:
		return ok({"closed": false, "note": "The PC terminal is not open."})
	main.terminal.close()
	await frame()
	return ok({"closed": not main.terminal.is_open, "terminal_open": main.terminal.is_open})

## terminal {command}: type one CampusOS command into the open PC terminal and return what it printed.
func terminal_cmd(req: Dictionary) -> Dictionary:
	if main.terminal == null or not main.terminal.is_open:
		return err("not_open", "The PC terminal is not open: interact 'pc' first.")
	var cmd := str(req.get("command", "")).strip_edges()
	if cmd == "":
		return err("bad_args", "terminal needs 'command', e.g. 'help'. Allowed: %s" % ", ".join(TERMINAL_OK))
	var verb := cmd.split(" ", false)[0].to_lower()
	if not verb in TERMINAL_OK:
		return err("not_allowed", "'%s' isn't available to the bridge. Allowed: %s" % [verb, ", ".join(TERMINAL_OK)])
	var term: CampusTerminal = main.terminal
	var before: String = term.output.get_parsed_text()
	term.run_command(cmd)
	var waited := 0
	while waited < 120 and (verb == "status" or verb == "run") and term.output.get_parsed_text().length() <= before.length() + cmd.length() + 20:
		await frame()   # CampusOS answers over HTTP; give it up to ~2 s of sim time (or the offline note)
		waited += 1
		if timed_out():
			break
	await frame()
	var after: String = term.output.get_parsed_text() if verb != "clear" else ""
	var out := after.substr(before.length()) if after.begins_with(before) else after
	return ok({"command": cmd, "output": out.strip_edges(), "terminal_open": term.is_open})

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
			return err("bad_args", "unknown button '%s' (jump, sprint, run, interact, punch, board, drop_board, manual, ui_cancel, skip_hour)" % k)
	pl.yaw += float(lk[0])
	pl.pitch = clampf(pl.pitch + float(lk[1]), -1.2, 0.25)
	var keep: String = pl.forced_gait
	if sprint:
		pl.set_gait("sprint")
	# "interact" is the game's [E]: main reads it in _process
	# ui_cancel is a UI action (Escape): Input.action_press doesn't reach _unhandled_input, so send a real event.
	var cancel: bool = "ui_cancel" in held
	held.erase("ui_cancel")
	if cancel:
		_send_cancel(true)
	var n := await press(held, Vector2(clampf(float(mv[0]), -1, 1), clampf(float(mv[1]), -1, 1)), frames)
	if cancel:
		_send_cancel(false)
	if sprint:
		pl.set_gait(keep)
	return ok({"frames": n, "terminal_open": main.terminal != null and main.terminal.is_open, "pos": AgentObs.r3(pl.global_position), "speed": snappedf(Vector2(pl.velocity.x, pl.velocity.z).length(), 0.01)})

# ------------------------------------------------------------------ v11: Lampwell Threshold (melee Dive)
func lampwell() -> bool:
	return main.dive != null and main.dive.active == "lampwell"

func _mel() -> DiveMelee:
	return main.dive.melee

func _lw_wait_free(max_s: float) -> void:
	var t0 := t
	while lampwell() and _mel().act != "free" and t - t0 < max_s and not timed_out():
		await frame()

func _lw_enemy(id: String) -> DiveEnemy:
	var m := _mel()
	if id == "" or id == "nearest":
		return m.nearest()
	for e in m.live_enemies():
		if (e as DiveEnemy).uid == id.trim_prefix("lampwell:"):
			return e
	return null

## attack {target?: enemy id | "nearest", heavy?: bool, hits?: 1..3}: walk into reach, then swing
## (a 1-3 hit light chain, or one heavy). Real hits: Plinth Guards block from the front until parried.
func attack(req: Dictionary) -> Dictionary:
	if not lampwell():
		return err("not_available", "attack works inside Lampwell Threshold (Dive Lab rig, Day 2). In the Training Room, 'wait' lets the rig's autopilot play.")
	if not req.has("timeout_s"):
		timeout = 8.0
	var m := _mel()
	var e0 := m.events.size()
	await _lw_wait_free(2.5)
	var tgt := _lw_enemy(str(req.get("target", "nearest")))
	if tgt == null:
		return ok({"swung": 0, "note": "no enemy here: go_to 'lampwell:next' walks to the next part of the floor", "wave": m.wave, "cleared": m.cleared, "events": m.events.slice(e0)})
	var heavy := bool(req.get("heavy", false))
	var hits := clampi(int(req.get("hits", 1)), 1, 3)
	# approach
	while lampwell() and tgt.alive() and not timed_out():
		var dd := Vector2(tgt.position.x - m.pos.x, tgt.position.z - m.pos.z).length()
		if dd <= DiveMelee.REACH + float(tgt.d.get("radius", 0.5)) - 0.35:
			break
		if m.act == "free":
			m.move_target = tgt.position
		await frame()
	m.move_target = Vector3.INF
	if not tgt.alive():
		return ok({"target": tgt.uid, "swung": 0, "events": m.events.slice(e0), "note": "it was already down"})
	var swung := 0
	if m.attack(heavy):
		swung = 1
		var tc := t
		while swung < hits and not heavy and lampwell() and m.act == "attack" and t - tc < 2.0 and not timed_out():
			await frame()
			if m.act == "attack" and m.hit_done and m.attack(false):
				swung += 1
	await _lw_wait_free(2.0)
	return ok({"target": tgt.uid, "swung": swung, "heavy": heavy, "target_hp": tgt.hp, "target_state": tgt.state, "hearts": m.hearts, "events": m.events.slice(e0)})

## parry {at_tell_left?: s (default 0.12), within_s?: s}: read the tells. Waits (up to within_s) until
## an enemy in reach is in its tell with <= at_tell_left seconds to go, then raises the guard. The
## window is 0.22 s; inside the last 0.11 s of the tell it's a perfect parry (0.8 s stun, 2 s on the
## Seneschal's sweep). With at_tell_left < 0 it parries right away.
func parry(req: Dictionary) -> Dictionary:
	if not lampwell():
		return err("not_available", "parry works inside Lampwell Threshold.")
	var m := _mel()
	var lead := float(req.get("at_tell_left", 0.12))
	var within := clampf(float(req.get("within_s", 4.0)), 0.0, 20.0)
	if not req.has("timeout_s"):
		timeout = within + 2.0
	var e0 := m.events.size()
	var who := ""
	if lead >= 0.0:
		var waited := 0.0
		while lampwell() and waited < within:
			var go := false
			for e in m.live_enemies():
				var de := e as DiveEnemy
				if de.state == "tell" and de.tell_left() <= lead and Vector2(de.position.x - m.pos.x, de.position.z - m.pos.z).length() <= float(de.d["reach"]) + 0.8:
					go = true
					who = de.uid
					break
			if go:
				break
			await frame()
			waited += bridge.get_process_delta_time()
		if who == "":
			return ok({"parried": false, "reason": "no tell in reach within %.1f s" % within, "events": m.events.slice(e0)})
	var opened := m.parry()
	var t0 := t
	while lampwell() and t - t0 < 0.35:
		await frame()
	var got := false
	var perfect := false
	for ev in m.events.slice(e0):
		if ev["kind"] == "parried":
			got = true
			perfect = bool(ev["perfect"])
	return ok({"opened": opened, "on": who, "parried": got, "perfect": perfect, "hearts": m.hearts, "events": m.events.slice(e0)})

## dodge {dir?: [x, y] camera-relative stick, rise_step?: bool, at_tell_left?: s, within_s?: s}: 0.28 s i-frames,
## 0.6 s cooldown. With at_tell_left it first waits (up to within_s, default 4) for a tell in reach with
## <= at_tell_left s to go, like parry, so the i-frames cover the hit (reported as a "dodged" event).
## rise_step: the Rise-Step leap (12 s cooldown after passing MATH 98, 18 s otherwise).
func dodge(req: Dictionary) -> Dictionary:
	if not lampwell():
		return err("not_available", "dodge works inside Lampwell Threshold.")
	var m := _mel()
	if not req.has("timeout_s"):
		timeout = 3.0
	var e0 := m.events.size()
	var ok_d := false
	var who := ""
	if req.has("at_tell_left"):
		var lead := float(req["at_tell_left"])
		var within := clampf(float(req.get("within_s", 4.0)), 0.0, 20.0)
		if not req.has("timeout_s"):
			timeout = within + 3.0
		var waited := 0.0
		while lampwell() and waited < within and who == "":
			for e in m.live_enemies():
				var de := e as DiveEnemy
				if de.state == "tell" and de.tell_left() <= lead and Vector2(de.position.x - m.pos.x, de.position.z - m.pos.z).length() <= float(de.d["reach"]) + 0.8:
					who = de.uid
					break
			if who == "":
				await frame()
				waited += bridge.get_process_delta_time()
		if who == "":
			return ok({"dodged": false, "reason": "no tell in reach within %.1f s" % within, "events": m.events.slice(e0)})
	if bool(req.get("rise_step", false)):
		ok_d = m.rise_step()
		if not ok_d:
			return err("cooldown", "Rise-Step is cooling down (%.1f s)." % m.rise_cd, {"rise_cd": snappedf(m.rise_cd, 0.01)})
	else:
		var dv: Array = req.get("dir", [0, 0]) if typeof(req.get("dir", [0, 0])) == TYPE_ARRAY else [0, 0]
		ok_d = m.dodge(Vector2(float(dv[0]), float(dv[1])) if dv.size() == 2 else Vector2.ZERO)
		if not ok_d:
			return err("cooldown", "Dodge isn't ready (%.2f s)." % m.dodge_cd, {"dodge_cd": snappedf(m.dodge_cd, 0.01)})
	await _lw_wait_free(1.0)
	var evaded := false
	for ev in m.events.slice(e0):
		if ev["kind"] == "dodged":
			evaded = true
	return ok({"dodged": ok_d, "on": who, "evaded": evaded, "hearts": m.hearts, "events": m.events.slice(e0)})

## go_to inside the Dive: 'lampwell:next' (the next part of the floor) or an enemy id.
func lw_go(req: Dictionary) -> Dictionary:
	var m := _mel()
	var tid := str(req.get("target", "lampwell:next"))
	if not req.has("timeout_s"):
		timeout = 30.0
	var e0 := m.events.size()
	var goal := Vector3.INF
	if tid == "lampwell:next" or tid == "objective":
		if m.wave >= 0 and m.wave < DiveMelee.WAVES.size():
			goal = DiveMelee.WAVES[m.wave]["at"]
		elif m.cleared:
			return ok({"arrived": true, "note": "floor cleared: interact to log out"})
		else:
			while lampwell() and m.wave < 0 and not timed_out():
				await frame()
			goal = DiveMelee.WAVES[maxi(m.wave, 0)]["at"]
	else:
		var e := _lw_enemy(tid)
		if e == null:
			return err("unknown_target", "In the Dive, go_to takes 'lampwell:next' or an enemy id from obs.dive.enemies.")
		goal = e.position
	var w0 := m.wave_live
	while lampwell() and not timed_out():
		if Vector2(goal.x - m.pos.x, goal.z - m.pos.z).length() < 2.0:
			break
		if not w0 and m.wave_live:
			break      # the next fight started
		if m.act == "free":
			m.move_target = goal
		await frame()
	m.move_target = Vector3.INF
	return ok({"arrived": true, "wave": m.wave, "wave_live": m.wave_live, "events": m.events.slice(e0)})

## interact in the Dive = log out (1.6 s exit). Costs 45 minutes and 30 energy.
func lw_logout() -> Dictionary:
	main.dive.request_lampwell_exit()
	if not timeout:
		timeout = 5.0
	while lampwell() and not timed_out():
		await frame()
	var how := await settle()
	return ok({"logged_out": not lampwell(), "then": how, "clock": main.clock.clock_text(), "energy": int(main.state.flags.get("energy", 0)), "last_dive": main.state.flags.get("last_dive", {})})

# ------------------------------------------------------------------ Dec 10: Player Build Mode (+ LAN authority)
## Codet's PlayerBuildBridgeAdapter (addons/player_build). In a LAN session place / remove / undo / save go to the
## host (scripts/lan_multiplayer.gd); this waits (wall clock, lan_timeout_s, default 5) for the host's answer.
func build_cmd(action: String, req: Dictionary) -> Dictionary:
	var ctl = main.get("player_build")
	var lan := LanMultiplayer.session(main)
	var r := req
	if lan != null and lan.in_session() and not req.has("by"):
		r = req.duplicate()
		r["by"] = lan.bot_name
	var ad := PlayerBuildBridgeAdapter.new(ctl)
	var res: Dictionary = ad.handle(action, r)
	if bool(res.get("ok", false)) and typeof(res.get("result")) == TYPE_DICTIONARY and bool(res["result"].get("pending", false)):
		var seq := int(res["result"]["req"])
		var hr: Dictionary = await lan.wait_result(seq, float(req.get("lan_timeout_s", 5.0)))
		await frame()          # let the broadcast op land locally too
		res = ad._wrap(hr)
		if bool(res.get("ok", false)):
			res["result"]["lan"] = {"authority": "host", "req": seq}
		else:
			res["error"]["lan"] = {"authority": "host", "req": seq}
	if lan != null and bool(res.get("ok", false)) and typeof(res.get("result")) == TYPE_DICTIONARY:
		res["result"]["lan_pieces"] = lan.build_count()
	return res

