extends Node
## Arcade Lab main scene. Three modes:
##   (default)        play a cabinet with keyboard / pad (C or LB parry, Space or A dodge, F or X attack; R restart, Esc quit)
##   --bot <kind>     watch a seeded bot play it
##   --arcade-bridge  standalone lock-step NDJSON bridge on 127.0.0.1:--port (default 8775); same arcade_* actions and
##                    obs.arcade block as godot_slice's AgentBridge, plus screenshot:true (rendered mode only).
##                    observe {screenshot: true, juice: false} or {variant: "no_juice"} captures the no-juice view of the
##                    same paused state (V3 A/B); the bridge turns off the headless idle sleep (about 10x faster steps).
## Args: --cabinet parry_pulse --seed 1 --tuning file.json

const PROTOCOL := "wbt-arcade/1"

var session := ArcadeSession.new("res://cabinets")
var vp: SubViewport
var view: Control
var bot = null
var mode := "play"
var cab := "parry_pulse"
var seed_used := 1
var tuning := {}
var _server: TCPServer
var _peer: StreamPeerTCP
var _bytes := PackedByteArray()
var _step := 0
var _busy := false
var port := 8775

static func _arg(args: PackedStringArray, name: String, def: String) -> String:
	for i in args.size():
		if args[i] == name and i + 1 < args.size():
			return args[i + 1]
		if args[i].begins_with(name + "="):
			return args[i].substr(name.length() + 1)
	return def

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	cab = _arg(args, "--cabinet", "parry_pulse")
	seed_used = int(_arg(args, "--seed", "1"))
	var tp := _arg(args, "--tuning", "")
	if tp != "":
		var d = JSON.parse_string(FileAccess.get_file_as_string(tp))
		if typeof(d) == TYPE_DICTIONARY:
			tuning = d.get("tunables", d)
	_inputs()
	var cont := SubViewportContainer.new()
	cont.stretch = true
	cont.set_anchors_preset(Control.PRESET_FULL_RECT)
	cont.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(cont)
	vp = SubViewport.new()
	vp.size = Vector2i(480, 270)
	vp.disable_3d = true
	vp.transparent_bg = false
	cont.add_child(vp)
	if "--arcade-bridge" in args:
		mode = "bridge"
		OS.low_processor_usage_mode_sleep_usec = 0   # headless idle frames otherwise sleep ~6.9 ms, capping steps at ~7 ms
		port = int(_arg(args, "--port", "8775"))
		_server = TCPServer.new()
		if _server.listen(port, "127.0.0.1") != OK:
			printerr("ARCADE_BRIDGE_LISTEN_FAILED port=%d" % port)
			get_tree().quit(3)
			return
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		print("ARCADE_BRIDGE_READY port=%d headless=%s cabinets=%s" % [port, DisplayServer.get_name() == "headless", session.ids()])
		return
	var bk := _arg(args, "--bot", "")
	if bk != "":
		mode = "bot"
		var bp := "res://cabinets/%s/bots.gd" % cab
		if FileAccess.file_exists(bp):
			bot = load(bp).new().setup(bk, seed_used)
	_begin()

func _inputs() -> void:
	var binds := {"arc_parry": [KEY_C, JOY_BUTTON_LEFT_SHOULDER], "arc_dodge": [KEY_SPACE, JOY_BUTTON_A], "arc_attack": [KEY_F, JOY_BUTTON_X], "arc_restart": [KEY_R, JOY_BUTTON_START]}
	for a in binds:
		if not InputMap.has_action(a):
			InputMap.add_action(a, 0.3)
		var k := InputEventKey.new()
		k.physical_keycode = binds[a][0]
		InputMap.action_add_event(a, k)
		var j := InputEventJoypadButton.new()
		j.button_index = binds[a][1]
		InputMap.action_add_event(a, j)
	var m := InputEventMouseButton.new()
	m.button_index = MOUSE_BUTTON_RIGHT
	InputMap.action_add_event("arc_parry", m)
	var m2 := InputEventMouseButton.new()
	m2.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("arc_attack", m2)

func _make_view(id: String) -> void:
	if view:
		view.queue_free()
		view = null
	var man = ArcadeSession._json("res://cabinets/%s/cabinet.json" % id)
	var vpath := "res://cabinets/%s/%s" % [id, str(man.get("view", "view.tscn")) if typeof(man) == TYPE_DICTIONARY else "view.tscn"]
	if ResourceLoader.exists(vpath):
		view = (load(vpath) as PackedScene).instantiate()
		vp.add_child(view)
		view.set("sim", session.sim)

func _begin() -> void:
	session.start(cab, seed_used, tuning)
	_make_view(cab)
	if bot and bot.has_method("setup"):
		bot.setup(bot.kind, seed_used)

func _physics_process(_d: float) -> void:
	if mode == "bridge" or session.sim == null:
		return
	if Input.is_action_just_pressed("ui_cancel"):
		get_tree().quit(0)
		return
	if Input.is_action_just_pressed("arc_restart") and (session.sim.is_done() or mode == "bot"):
		seed_used += 1
		_begin()
		return
	if session.sim.is_done():
		if session.active:
			print("ARCADE_RESULT " + JSON.stringify(session.stop(), "", true))
		return
	var inp := {}
	if bot:
		inp = bot.act(session.sim.observe())
	else:
		inp = {"parry": Input.is_action_pressed("arc_parry"), "dodge": Input.is_action_pressed("arc_dodge"), "attack": Input.is_action_pressed("arc_attack")}
	var r := session.step(inp, 1)
	if view and view.has_method("show_events"):
		view.show_events(r.get("events", []))

# ------------------------------------------------------------------ standalone bridge
func _process(_d: float) -> void:
	if mode != "bridge" or _busy:
		return
	if _server.is_connection_available():
		var c := _server.take_connection()
		if _peer != null and _peer.get_status() == StreamPeerTCP.STATUS_CONNECTED:
			c.put_data("{\"ok\":false,\"error\":{\"code\":\"busy\",\"message\":\"one client at a time\"}}\n".to_utf8_buffer())
			c.disconnect_from_host()
		else:
			_peer = c
			_peer.set_no_delay(true)
			_bytes = PackedByteArray()
	if _peer == null:
		OS.delay_usec(1000)
		return
	_peer.poll()
	if _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		_peer = null
		return
	var n := _peer.get_available_bytes()
	if n > 0:
		var r := _peer.get_partial_data(n)
		if r[0] == OK:
			_bytes.append_array(r[1])
	var i := _bytes.find(10)
	if i < 0:
		OS.delay_usec(300)
		return
	var line := _bytes.slice(0, i).get_string_from_utf8().strip_edges()
	_bytes = _bytes.slice(i + 1)
	if line != "":
		_busy = true
		_handle(line)

func _handle(line: String) -> void:
	var req = JSON.parse_string(line)
	var res := {}
	if typeof(req) != TYPE_DICTIONARY or not req.has("action"):
		res = {"ok": false, "error": {"code": "bad_request", "message": "One JSON object per line with an 'action' field."}}
		req = {}
	else:
		res = ArcadeBridgeOps.handle(session, req)
		match str(req["action"]):
			"hello":
				res = {"ok": true, "result": {"protocol": PROTOCOL, "standalone": true, "headless": DisplayServer.get_name() == "headless",
					"actions": ArcadeBridgeOps.ACTIONS + ["hello", "observe", "quit"], "cabinets": session.ids()}}
			"observe":
				res = {"ok": true, "result": {}}
			"arcade_start":
				if res.get("ok", false):
					_make_view(session.cabinet)
			"quit":
				_reply(req, {"ok": true, "result": {"bye": true}}, false)
				await get_tree().process_frame
				get_tree().quit(0)
				return
	if view and view.has_method("show_events") and res.get("ok", false) and typeof(res.get("result")) == TYPE_DICTIONARY:
		view.show_events(res["result"].get("events", []))
	# Juice variant for this reply's capture (before _reply renders). Any request may ask with juice:false / variant:"no_juice";
	# an observe that doesn't ask goes back to the default (juice on), so plain observe {screenshot:true} is always the juiced frame.
	var shot := bool(req.get("screenshot", false))
	var asked := ArcadeBridgeOps.juice_choice(req) != null
	if asked or (str(req.get("action", "")) == "observe" and shot):
		var juice_rep := ArcadeBridgeOps.apply_juice(view, req if asked else {"juice": true})
		if asked and res.get("ok", false) and typeof(res.get("result")) == TYPE_DICTIONARY:
			(res["result"] as Dictionary).merge(juice_rep)
	_reply(req, res, shot)

func _reply(req: Dictionary, res: Dictionary, shot: bool) -> void:
	var out := res.duplicate()
	if req.has("id"):
		out["id"] = req["id"]
	out["step"] = _step
	var obs := {"arcade": ArcadeBridgeOps.obs_block(session, {})}
	if shot:
		obs["screenshot_path"] = await _shot()
	out["obs"] = obs
	var h := obs.duplicate()
	h.erase("screenshot_path")
	out["obs_hash"] = JSON.stringify(ArcadeSim.canon(h), "", true).sha256_text()
	if _peer:
		_peer.put_data((JSON.stringify(out, "", true) + "\n").to_utf8_buffer())
	_step += 1
	_busy = false

func _shot() -> String:
	if DisplayServer.get_name() == "headless" or view == null:
		return ""
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	var dir := ProjectSettings.globalize_path("user://arcade_shots")
	DirAccess.make_dir_recursive_absolute(dir)
	var p := "%s/p%d_s%05d_t%06d.png" % [dir, port, _step, session.sim.tick if session.sim else 0]
	img.save_png(p)
	return p
