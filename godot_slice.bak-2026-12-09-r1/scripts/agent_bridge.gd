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
	port = int(_arg(args, "--port", "8765"))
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
		"moves": main.player.log_moves}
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
			"profile":
				res = await _profile(req) if main else actions.err("not_ready", "Send reset first.")
			"places":
				res = actions.ok({"places": _places()}) if main else actions.err("not_ready", "Send reset first.")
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
		if typeof(vw) == TYPE_ARRAY and not vw.is_empty() and views:
			var sz := AgentViews.DEFAULT_SIZE
			var rs = req.get("view_size", null)
			if typeof(rs) == TYPE_ARRAY and rs.size() == 2:
				sz = Vector2i(clampi(int(rs[0]), 64, 1920), clampi(int(rs[1]), 64, 1080))
			obs["views"] = await views.capture(vw, step, sz)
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
		"session": ["hello", "reset", "observe", "places", "quit"], "high": AgentActions.HIGH, "low": AgentActions.LOW,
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
