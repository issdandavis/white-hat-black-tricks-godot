extends Node
## AgentBridge (autoload): lets an AI play Jules over newline-delimited JSON on 127.0.0.1.
## Inert unless Godot gets `-- --agent-bridge`. Lock-step: the tree is paused between steps; each
## request runs the game until its action completes (or timeout_s of game time), then one reply.
## Design + protocol: docs/design/agent_bridge.md. Resume notes: docs/agent_bridge_status.md.

const PROTOCOL := "wbt-agent/1"
const MAIN_SCENE := "res://scenes/main.tscn"

var active := false
var fast := false
var port := 8765
var default_seed := 0
var log_path := ""
var main: Node
var actions: AgentActions
var step := 0
var seed_used := 0

var _server: TCPServer
var _peer: StreamPeerTCP
var _bytes := PackedByteArray()
var _busy := false
var _log: FileAccess
var _events: Array = []
var _cursor := {}
var _last_talk := ""
var _last_toast := ""
var _prev_obs := {}
var perception := PerceptionBus.new()
var views: AgentViews
var _seen := {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	if not "--agent-bridge" in args:
		set_process(false)
		return
	active = true
	SimTime.bridge_on = true
	fast = "--agent-fast" in args
	port = int(_arg(args, "--agent-port", _arg(args, "--port", "8765")))   # Dec 10: --agent-port for LAN clients
	default_seed = int(_arg(args, "--agent-seed", "0"))
	GameState.save_path = "user://agent_saves/port_%d.json" % port
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://agent_saves"))
	log_path = _arg(args, "--agent-log", "")
	if log_path == "":
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://agent_runs"))
		log_path = ProjectSettings.globalize_path("user://agent_runs/port_%d.jsonl" % port)
	DirAccess.make_dir_recursive_absolute(log_path.get_base_dir())
	_log = FileAccess.open(log_path, FileAccess.WRITE)
	actions = AgentActions.new(self)
	_server = TCPServer.new()
	var e := _server.listen(port, "127.0.0.1")
	if e != OK:
		printerr("AGENT_BRIDGE_LISTEN_FAILED port=%d err=%d" % [port, e])
		get_tree().quit(3)
		return
	get_tree().paused = true
	print("AGENT_BRIDGE_READY port=%d fast=%s headless=%s log=%s" % [port, fast, DisplayServer.get_name() == "headless", log_path])

static func _arg(args: PackedStringArray, name: String, def: String) -> String:
	for i in args.size():
		if args[i] == name and i + 1 < args.size():
			return args[i + 1]
		if args[i].begins_with(name + "="):
			return args[i].substr(name.length() + 1)
	return def

func _process(_delta: float) -> void:
	if not active:
		return
	if _busy:
		_watch()
		return
	if _server.is_connection_available():
		var c := _server.take_connection()
		if _peer != null and _peer.get_status() == StreamPeerTCP.STATUS_CONNECTED:
			c.put_data(("{\"ok\":false,\"error\":{\"code\":\"busy\",\"message\":\"one client at a time\"}}\n").to_utf8_buffer())
			c.disconnect_from_host()
		else:
			_peer = c
			_peer.set_no_delay(true)
			_bytes = PackedByteArray()
			print("AGENT_BRIDGE_CLIENT connected")
	if _peer == null:
		if fast:
			OS.delay_usec(1000)
		return
	_peer.poll()
	if _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		_peer = null
		print("AGENT_BRIDGE_CLIENT gone")
		return
	var n := _peer.get_available_bytes()
	if n > 0:
		var r := _peer.get_partial_data(n)
		if r[0] == OK:
			_bytes.append_array(r[1])
	var i := _bytes.find(10)
	if i < 0:
		if fast:
			OS.delay_usec(500)
		return
	var line := _bytes.slice(0, i).get_string_from_utf8().strip_edges()
	_bytes = _bytes.slice(i + 1)
	if line == "":
		return
	_busy = true
	_handle(line)

## Collect lines and toasts as they appear (a long action can show several).
func _watch() -> void:
	if main == null or not is_instance_valid(main) or main.hud_talk == null:
		return
	var tk: String = main.hud_talk.text
	if tk != _last_talk:
		_last_talk = tk
		if tk != "":
			_events.append(["say", tk])
	var ts: String = main.hud_toast.text
	if ts != _last_toast:
		_last_toast = ts
		if ts != "":
			_events.append(["toast", ts])

func _drain_logs() -> void:
	if main == null:
		return
	var src := {"day1": main.day_one.log_events, "academy": main.academy.log_events, "dive": main.dive.log_events if main.dive else [],
		"moves": main.player.log_moves, "voice": VoiceHooks.events}
	for k in src:
		var arr: Array = src[k]
		var c: int = _cursor.get(k, 0)
		if c > arr.size():
			c = 0
		for j in range(c, arr.size()):
			var ev = arr[j]
			var row: Array = [k]
			if typeof(ev) == TYPE_ARRAY:
				for x in ev:
					row.append(x if typeof(x) in [TYPE_STRING, TYPE_INT, TYPE_BOOL] else (snappedf(x, 0.01) if typeof(x) == TYPE_FLOAT else str(x)))
			elif typeof(ev) == TYPE_DICTIONARY:
				row.append(ev.duplicate())
			else:
				row.append(str(ev))
			_events.append(row)
		_cursor[k] = arr.size()

func _handle(line: String) -> void:
	var jp := JSON.new()
	var req = jp.data if jp.parse(line) == OK else null
	var res := {}
	var want_shot := false
	var rid = null
	if typeof(req) != TYPE_DICTIONARY or not req.has("action"):
		res = actions.err("bad_request", "Send one JSON object per line with an 'action' field.")
		req = {"raw": line.left(200)}
	else:
		rid = req.get("id", null)
		want_shot = bool(req.get("screenshot", false))
		var act := str(req["action"])
		match act:
			"hello":
				res = actions.ok(_hello())
			"reset":
				res = await _reset(req)
			"observe":
				res = actions.ok({})
			"self_model", "self_model_edit":
				res = await actions.run(main, act, req) if main else actions.err("not_ready", "Send reset first.")
			"profile":
				res = await _profile(req) if main else actions.err("not_ready", "Send reset first.")
			"places":
				res = actions.ok({"places": _places()}) if main else actions.err("not_ready", "Send reset first.")
			"char":
				res = await _char(req) if main else actions.err("not_ready", "Send reset first.")
			"arcade_list", "arcade_start", "arcade_step", "arcade_stop":
				res = _arcade(req) if main != null and is_instance_valid(main) else actions.err("not_ready", "Send reset first.")
			"quit":
				_reply(rid, actions.ok({"bye": true}), req, false)
				await get_tree().process_frame
				get_tree().quit(0)
				return
			_:
				if main == null or not is_instance_valid(main):
					res = actions.err("not_ready", "Send {\"action\":\"reset\",\"seed\":1,\"start\":\"day1\"} first.")
				else:
					get_tree().paused = false
					res = await actions.run(main, act, req)
					get_tree().paused = true
					res["sim_s"] = snappedf(actions.t, 0.001)
	_reply(rid, res, req, want_shot)

func _reply(rid, res: Dictionary, req: Dictionary, want_shot: bool) -> void:
	var out := res.duplicate()
	if rid != null:
		out["id"] = rid
	out["step"] = step
	if main != null and is_instance_valid(main):
		_watch()
		_drain_logs()
		_perceive()
		var obs := AgentObs.build(main, _events, step)
		obs["view"] = "zero_person"
		obs["perceived"] = perception.take("jules")
		_events = []
		if want_shot:
			obs["screenshot_path"] = await _shot()
		var vw = req.get("views", [])
		if typeof(vw) == TYPE_ARRAY and "arcade" in vw:
			# Dec 9 harness ask 1: juice:false / variant:"no_juice" captures the no-juice arcade frame; otherwise juice on
			var ah = main.get("arcade_host")
			var asked := ArcadeBridgeOps.juice_choice(req) != null
			if ah != null and is_instance_valid(ah):
				var jr := ArcadeBridgeOps.apply_juice((ah as ArcadeHost).view, req if asked else {"juice": true})
				if asked and res.get("ok", false) and typeof(res.get("result")) == TYPE_DICTIONARY:
					(res["result"] as Dictionary).merge(jr)
		if typeof(vw) == TYPE_ARRAY and not vw.is_empty() and views:
			var sz := AgentViews.DEFAULT_SIZE
			var rs = req.get("view_size", null)
			if typeof(rs) == TYPE_ARRAY and rs.size() == 2:
				sz = Vector2i(clampi(int(rs[0]), 64, 1920), clampi(int(rs[1]), 64, 1080))
			var focus: Variant = null
			if req.has("views_target"):
				var tw: Node = AgenticCast.walker(main, str(req["views_target"]))
				if tw != null:
					focus = tw.global_position + Vector3(0, 1.5, 0)
			obs["views"] = await views.capture(vw, step, sz, focus)
		out["obs"] = obs
		out["obs_hash"] = _hash(obs)
		out["reward_hints"] = _hints(obs, res)
		_prev_obs = obs
	if _log:
		var row := {"t": Time.get_datetime_string_from_system(false, true), "step": step, "sim_s": snappedf(SimTime.ms / 1000.0, 0.001),
			"action": req, "ok": res.get("ok", false), "result": res.get("result", res.get("error", {})),
			"obs": out.get("obs", null), "obs_hash": out.get("obs_hash", ""), "reward_hints": out.get("reward_hints", {})}
		_log.store_line(JSON.stringify(row, "", true))
		_log.flush()
	if _peer != null:
		_peer.put_data((JSON.stringify(out, "", true) + "\n").to_utf8_buffer())
	step += 1
	_busy = false

## Dec 9 arcade: arcade_list / arcade_start {cabinet, seed, tuning, pay?} / arcade_step {inputs, frames} / arcade_stop.
## Pure-sim lock-step: the cabinet advances exactly `frames` 1/60 s ticks per request; the town does NOT run and the
## clock does not move (pay:true charges the machine's flat $1 / 15 min / Fun +20 / Energy -2 first, like [E]).
## A finished run (done, or stopped) is recorded once in flags.arcade {hi, plays}.
func _arcade(req: Dictionary) -> Dictionary:
	var host: ArcadeHost = main.arcade()
	var act := str(req["action"])
	var paid := {}
	if act == "arcade_start" and bool(req.get("pay", false)):
		paid = Needs.use_station(main, "arcade")
		if not bool(paid.get("ok", false)):
			return actions.err("no_money", "The arcade costs $1 and Jules has $%d." % main.state.money)
	var res := ArcadeBridgeOps.handle(host.session, req)
	if not res.get("ok", false):
		return res
	var r: Dictionary = res["result"]
	match act:
		"arcade_start":
			host.attach_view()
			if not paid.is_empty():
				r["paid"] = paid
		"arcade_step":
			if host.view and host.view.has_method("show_events"):
				host.view.show_events(r.get("events", []))
			if bool(r.get("done", false)) and not host.session.recorded:
				var fin := host.session.sim.result()
				fin["cabinet"] = host.session.cabinet
				host.session.recorded = true
				r["new_high"] = ArcadeHost.record(main.state, fin)
		"arcade_stop":
			if not host.session.recorded and int(r.get("ticks", 0)) > 0:
				host.session.recorded = true
				r["new_high"] = ArcadeHost.record(main.state, r)
	return res

## Time the game logic for N frames: Godot's monitors + main._process sections (+ other hot nodes).
func _profile(req: Dictionary) -> Dictionary:
	var frames := clampi(int(req.get("frames", 300)), 10, 6000)
	main.prof = {}
	main.prof_on = true
	get_tree().paused = false
	var tp := 0.0
	var tph := 0.0
	var t0 := Time.get_ticks_usec()
	for i in frames:
		await get_tree().process_frame
		tp += Performance.get_monitor(Performance.TIME_PROCESS)
		tph += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
	var wall := (Time.get_ticks_usec() - t0) / 1000.0
	get_tree().paused = true
	main.prof_on = false
	var secs := {}
	var total_us := 0
	for k in main.prof:
		total_us += int(main.prof[k])
	var keys: Array = main.prof.keys()
	keys.sort_custom(func(a, b): return int(main.prof[a]) > int(main.prof[b]))
	for k in keys:
		secs[k] = snappedf(int(main.prof[k]) / 1000.0 / frames, 0.001)
	return actions.ok({"frames": frames, "ms_per_frame_wall": snappedf(wall / frames, 0.01),
		"time_process_ms": snappedf(tp * 1000.0 / frames, 0.01), "time_physics_ms": snappedf(tph * 1000.0 / frames, 0.01),
		"main_process_sections_ms": secs, "main_process_total_ms": snappedf(total_us / 1000.0 / frames, 0.01),
		"nodes": Performance.get_monitor(Performance.OBJECT_NODE_COUNT), "objects": Performance.get_monitor(Performance.OBJECT_COUNT),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), "where": main.district_at(main.player.global_position)})

## Feed the shared PerceptionBus: who Jules sees and hears, and who sees Jules (NPC witnesses).
func _perceive() -> void:
	var p: Vector3 = main.player.global_position
	var tmin: float = main.clock.day * 1440.0 + main.clock.minute
	var jd := PerceptionBus.describe(main, "jules")
	var now := {}
	var people: Array = []
	for n in main.npcs:
		if n.visible:
			people.append([n.npc_name, n.global_position, n.model.rotation.y if n.model else 0.0])
	for t in main.town_npcs:
		if t.visible and not t.far:
			people.append([t.npc_name, t.global_position, (t.get("model") as Node3D).rotation.y if t.get("model") is Node3D else t.global_rotation.y])
	for c in people:
		var d: float = p.distance_to(c[1])
		if d > AgentObs.NEAR_R:
			continue
		now[c[0]] = true
		if not _seen.has(c[0]):
			perception.emit("sight", "jules", c[0], PerceptionBus.describe(main, c[0]), c[1], tmin)
			# do they see him back? (facing within ~70 degrees and close)
			var fwd := Vector3(sin(c[2]), 0, cos(c[2]))
			var to := (p - (c[1] as Vector3))
			to.y = 0
			if d < 10.0 and to.length() > 0.01 and fwd.dot(to.normalized()) > 0.34:
				perception.emit("sight", c[0], "jules", jd, p, tmin)
	_seen = now
	for e in _events:
		if e[0] == "say":
			var line: String = e[1]
			var who := line.substr(0, maxi(0, line.find(":")))
			perception.emit("hearing", "jules", who, {"line": line}, p, tmin)
			if who == "JULES":
				for c in people:
					if p.distance_to(c[1]) < 12.0:
						perception.emit("hearing", c[0], "jules", {"line": line, "jacket": jd["jacket"]}, p, tmin)

static func _hash(obs: Dictionary) -> String:
	var o := obs.duplicate()
	o.erase("screenshot_path")
	o.erase("views")
	return JSON.stringify(o, "", true).sha256_text()

func _hints(obs: Dictionary, res: Dictionary) -> Dictionary:
	var h := {}
	if not res.get("ok", false):
		h["error"] = true
	if _prev_obs.is_empty():
		return h
	var po: Dictionary = _prev_obs["objective"]
	var no: Dictionary = obs["objective"]
	if int(no.get("step_index", -1)) > int(po.get("step_index", -1)) or (no.get("step", "") == "done" and po.get("step", "") != "done"):
		h["step_advanced"] = no.get("step", "")
	if (no.get("finds", []) as Array).size() > (po.get("finds", []) as Array).size():
		h["find"] = true
	if int(obs["credits"]) > int(_prev_obs["credits"]):
		h["credit"] = int(obs["credits"]) - int(_prev_obs["credits"])
	if obs["done"] and not _prev_obs["done"]:
		h["done"] = true
	if no.get("target_dist") != null and po.get("target_dist") != null and no.get("target_id") == po.get("target_id"):
		h["objective_dist_delta"] = snappedf(float(no["target_dist"]) - float(po["target_dist"]), 0.01)
	return h

func _shot() -> String:
	if DisplayServer.get_name() == "headless":
		return ""
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://agent_shots"))
	var p := ProjectSettings.globalize_path("user://agent_shots/p%d_s%05d.png" % [port, step])
	img.save_png(p)
	return p

func _hello() -> Dictionary:
	return {"protocol": PROTOCOL, "schema_version": AgentObs.SCHEMA_VERSION, "port": port, "fast": fast,
		"headless": DisplayServer.get_name() == "headless", "log": log_path,
		"session": ["hello", "reset", "observe", "places", "char", "quit"], "high": AgentActions.HIGH, "low": AgentActions.LOW, "arcade": ArcadeBridgeOps.ACTIONS,
		"notes": "Lock-step NDJSON. reset {seed, start:'day1'} first. Errors come back as ok:false with error.code."}

func _places() -> Array:
	var out: Array = []
	for o in AgentObs.places(main):
		out.append({"id": o["id"], "name": o["name"], "pos": AgentObs.r3(o["pos"])})
	return out

func _reset(req: Dictionary) -> Dictionary:
	var st := str(req.get("start", "day1"))
	if st != "day1" and st != "day2":
		return actions.err("bad_args", "start must be 'day1' or 'day2' (DAY TWO from 07:00, after a standard FIRST DAY)")
	seed_used = int(req.get("seed", default_seed))
	seed(seed_used)
	GameState.pending = {}
	if GameState.has_save():
		GameState.delete_save()
	main = null
	_events = []
	_cursor = {}
	VoiceHooks.events.clear()
	AgenticCast._talks.clear()
	_prev_obs = {}
	_last_talk = ""
	_last_toast = ""
	get_tree().paused = false
	# free the old scene first so the old and new worlds never sit in memory together (a rendered
	# copy on a busy box got OOM-killed during the overlap)
	if get_tree().current_scene:
		get_tree().unload_current_scene()
		for i in 3:
			await get_tree().process_frame
	get_tree().change_scene_to_file(MAIN_SCENE)
	var m: Node = null
	for i in 3000:
		await get_tree().process_frame
		var cs := get_tree().current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("day_one") != null and cs.day_one.active():
			m = cs
			break
	if m == null:
		get_tree().paused = true
		return actions.err("reset_failed", "main scene didn't start FIRST DAY")
	m.set_meta("agent_start", st)
	if st == "day2":
		m.day_two.agent_start_after_day1()
		for i in 3:
			await get_tree().process_frame
	seed(seed_used)
	_reseed(m)
	for i in 5:
		await get_tree().process_frame
	get_tree().paused = true
	main = m
	views = AgentViews.new().setup(main, port)
	main.add_child(views)
	perception = PerceptionBus.new()
	_seen = {}
	SimTime.ms = 0.0
	_drain_logs()
	_events = []
	_last_talk = main.hud_talk.text
	_last_toast = main.hud_toast.text
	step = 0
	return actions.ok({"seed": seed_used, "start": st, "protocol": PROTOCOL})

## Every RandomNumberGenerator kept on a node gets a seed from the reset seed + its tree order.
func _reseed(root: Node) -> void:
	var idx := [0]
	var walk := func(n: Node, f: Callable) -> void:
		idx[0] += 1
		for prop in ["_rng", "rng"]:
			var v = n.get(prop)
			if v is RandomNumberGenerator:
				(v as RandomNumberGenerator).seed = hash("%d:%d:%s" % [seed_used, idx[0], prop])
		for c in n.get_children():
			f.call(c, f)
	walk.call(root, walk)


# ------------------------------------------------------------------ Dec 9: character test harness
## Session command for tools/agent_client/test_character.py (test-only; play/replay scripts never send it).
##   {"action":"char","id":"dez","op":"locate"}                      where they are, LOD, brain state, smart uses
##   {"action":"char","id":"dez","op":"step","minute":540}            pause the clock, jump to minute, let the brain pick, snap
##   {"action":"char","id":"dez","op":"observer","dist":3.0}          stand Jules dist m from them, facing them (near / far LOD)
## Never moves the NPC toward Jules: only the clock and Jules move.
func _char_info(w: Node, id: String) -> Dictionary:
	var drv: Node = AgenticCast.driver(main, id)
	var info := {"found": true, "id": id, "name": w.npc_name, "obs_id": "town:" + w.npc_name, "pos": AgentObs.r3(w.global_position),
		"spot": w._current_spot, "target_spot": w.target_spot(main.clock.minute), "arrived": w.arrived(), "far": w.far,
		"visible": w.visible, "lod": "data" if w.far else "rendered", "dist_to_jules": snappedf(w.global_position.distance_to(main.player.global_position), 0.01),
		"area": main.district_at(w.global_position), "smart_uses": (w.smart_uses as Array).duplicate(true),
		"day": main.clock.day, "minute": snappedf(main.clock.minute, 0.1), "clock": main.clock.clock_text(), "driven": drv != null,
		"spot_object": SmartProps.object_at(str(w._current_spot)),
		"fixed_slot": str(AgenticCast.fixed_now(w, main.clock.minute).get("fixed", "")),
		"spot_hidden": bool(w.spots.get(w._current_spot, {}).get("hidden", false))}
	if drv != null and drv.world != null:
		var wds := ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
		info["weekday"] = wds[(wds.find(str(drv.world.start_weekday)) + int(main.clock.day) - 1) % 7]
	if drv != null:
		var ds: Dictionary = drv.debug_state()
		info["brain"] = {"doing": ds.get("doing", ""), "location": ds.get("location", ""), "goal": ds.get("goal", ""), "intent": ds.get("intent", {}),
			"guardrail_trips": ds.get("guardrail_trips", 0)}
	return info

func _char(req: Dictionary) -> Dictionary:
	var id := str(req.get("id", ""))
	var w: Node = AgenticCast.walker(main, id)
	if w == null:
		return actions.err("no_character", "No kit-built character '%s' (launch with --agentic-npcs; ids: %s)." % [id, ", ".join(AgenticCast.cast().keys())])
	get_tree().paused = false
	var op := str(req.get("op", "locate"))
	match op:
		"locate":
			pass
		"step":
			main.clock.paused = true
			var m := float(req.get("minute", main.clock.minute))
			# the harness jumps the clock in a few frames, so let this brain think every frame (the 2 s
			# off-screen throttle would otherwise leave its intent a tick stale and the body on its
			# authored fallback plan); restored right after
			var drv0: Node = AgenticCast.driver(main, id)
			var oi := 2.0
			if drv0 != null:
				oi = drv0.offscreen_interval
				drv0.offscreen_interval = 0.0
			if req.has("day"):        # forward to another day (the brain only runs forward in time)
				main.clock.day = int(req["day"])
			main._set_time(m)
			for i in 4:
				await get_tree().process_frame
			if bool(req.get("snap", true)):
				main._set_time(m)      # snap everyone onto the spot the brain just chose
			for i in int(req.get("frames", 6)):
				await get_tree().process_frame
			if drv0 != null:
				drv0.offscreen_interval = oi
		"observer":
			var dist := float(req.get("dist", 3.0))
			var wp: Vector3 = w.global_position
			var dir := Vector3(1, 0, 0.35).normalized()
			if req.has("from_dir") and typeof(req["from_dir"]) == TYPE_ARRAY:
				dir = Vector3(float(req["from_dir"][0]), 0, float(req["from_dir"][1])).normalized()
			var pp := wp + dir * dist
			pp.y = TownData.ground_y(pp.x, pp.z) + 0.1
			main.player.stand_up(pp)
			var to := wp - pp
			main.player.model.rotation.y = atan2(to.x, to.z)
			main.player.yaw = atan2(-to.x, -to.z)
			main.player.velocity = Vector3.ZERO
			for i in int(req.get("frames", 8)):
				await get_tree().process_frame
		_:
			get_tree().paused = true
			return actions.err("bad_args", "op must be locate, step or observer")
	get_tree().paused = true
	return actions.ok(_char_info(w, id))
