# controls_driver.gd - generic scripted-input driver for Godot 4 (SceneTree script).
#
#   godot --headless --path <project> --fixed-fps 60 --script <this file> -- \
#         --ctrl-script=<compiled.json> --ctrl-out=<trace.json> [game args...]
#
# Loads the project's main scene unchanged, then plays a *compiled* input script
# (see FORMAT.md): on a fixed physics-tick timeline it injects input (Input.action_press,
# real InputEventKey / mouse / joypad events), samples "probes" (node + property
# expression) every tick, counts signals, and writes a trace JSON. It never judges
# pass/fail; controls_regression.py does that from the trace (so the maths is pytest-able).
# It never edits the project. License: MIT (original work).
extends SceneTree

const FORMAT := "controls-regression/1"

var spec := {}
var out_path := ""
var main: Node
var tick := 0
var phase := "boot"           # boot -> run -> done
var scen_i := -1
var scen := {}
var scen_tick := 0
var scen_end := 0
var pre_left := 0
var tl: Array = []
var tl_i := 0
var samples: Array = []
var sig_events: Array = []
var sig_links: Array = []
var errors: Array = []
var warned := {}
var hz := 60
var results := {}
var held_actions := {}
var held_keys := {}
var held_buttons := {}
var held_axes := {}
var hard_limit := 0
var boot_ticks := 120


func _initialize() -> void:
	var script_path := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ctrl-script="):
			script_path = a.substr(14)
		elif a.begins_with("--ctrl-out="):
			out_path = a.substr(11)
	if script_path == "" or out_path == "":
		printerr("CTRL_FATAL need --ctrl-script=<json> and --ctrl-out=<json> after --")
		quit(2)
		return
	var f := FileAccess.open(script_path, FileAccess.READ)
	if f == null:
		printerr("CTRL_FATAL cannot read script %s" % script_path)
		quit(2)
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY or parsed.get("format", "") != FORMAT:
		printerr("CTRL_FATAL script is not a compiled %s file" % FORMAT)
		quit(2)
		return
	spec = parsed
	hz = int(spec.get("physics_hz", 60))
	Engine.physics_ticks_per_second = hz
	seed(int(spec.get("seed", 0)))
	Input.use_accumulated_input = false
	boot_ticks = int(spec.get("boot_ticks", 120))
	var total := boot_ticks + 600
	for s in spec.get("scenarios", []):
		total += int(s.get("pre_ticks", 3)) + int(s.get("duration_ticks", 0)) + 30
	hard_limit = total
	# Headless windows are tiny; with stretch mode canvas_items that scales mouse 'relative' by
	# window/base size. Pin the window so mouse deltas mean what they mean for a player.
	_apply_window()
	print("CTRL_WINDOW size=%s content_scale=%s mode=%d" % [root.size, root.content_scale_size, root.content_scale_mode])
	var ps = load(String(spec.get("main_scene", "res://scenes/main.tscn")))
	if ps == null:
		printerr("CTRL_FATAL cannot load main scene %s" % spec.get("main_scene", ""))
		quit(2)
		return
	main = ps.instantiate()
	root.add_child(main)
	current_scene = main
	print("CTRL_BOOT main=%s hz=%d seed=%d boot_ticks=%d" % [main.name, hz, int(spec.get("seed", 0)), boot_ticks])


func _physics_process(_delta: float) -> bool:
	tick += 1
	if tick > hard_limit:
		_err("hard tick limit %d exceeded (phase=%s)" % [hard_limit, phase])
		_finish(4)
		return false
	match phase:
		"boot":
			if tick >= boot_ticks:
				_apply_window()
				for op in spec.get("setup", []):
					_do_op(op)
				_next_scenario()
		"pre":
			pre_left -= 1
			if pre_left <= 0:
				phase = "run"
		"run":
			_run_tick()
	return false


func _apply_window() -> void:
	var ws: Array = spec.get("window_size", [])
	if ws.size() == 2:
		DisplayServer.window_set_size(Vector2i(int(ws[0]), int(ws[1])))
		root.size = Vector2i(int(ws[0]), int(ws[1]))


func _next_scenario() -> void:
	if scen_i < 0:
		print("CTRL_WINDOW at start: root.size=%s display=%s final_transform=%s" % [root.size, DisplayServer.window_get_size(), root.get_final_transform()])
	scen_i += 1
	if scen_i >= spec.get("scenarios", []).size():
		_finish(0)
		return
	scen = spec["scenarios"][scen_i]
	_release_all()
	for op in scen.get("setup", []):
		_do_op(op)
	_connect_signals()
	samples = []
	sig_events = []
	tl = scen.get("timeline", []).duplicate()
	tl_i = 0
	scen_tick = 0
	scen_end = int(scen.get("duration_ticks", 0))
	pre_left = int(scen.get("pre_ticks", 3))
	phase = "pre" if pre_left > 0 else "run"


func _run_tick() -> void:
	_sample()
	while tl_i < tl.size() and int(tl[tl_i].get("tick", 0)) <= scen_tick:
		_do_op(tl[tl_i])
		tl_i += 1
	scen_tick += 1
	if scen_tick > scen_end:
		_disconnect_signals()          # count only what the timeline caused, not our own teardown
		for op in scen.get("teardown", []):
			_do_op(op)
		_release_all()
		results[String(scen["id"])] = {"ticks": scen_tick - 1, "samples": samples, "signals": sig_events}
		print("CTRL_SCENARIO id=%s ticks=%d samples=%d" % [scen["id"], scen_tick - 1, samples.size()])
		_next_scenario()


# ------------------------------------------------------------------ sampling
func _sample() -> void:
	var rec := {"k": scen_tick, "t": snappedf(float(scen_tick) / float(hz), 0.000001)}
	var probes: Dictionary = spec.get("probes", {})
	for name in probes:
		var p: Dictionary = probes[name]
		var v = null
		var n := _node(String(p.get("node", ".")))
		if n != null:
			v = _eval(n, String(p.get("expr", "")))
		if v == null and scen_tick == 0 and not warned.has(name):
			warned[name] = true
			_err("probe '%s' (%s :: %s) resolved to null" % [name, p.get("node", "."), p.get("expr", "")])
		rec[name] = _enc(v)
	samples.append(rec)


func _enc(v) -> Variant:
	match typeof(v):
		TYPE_NIL, TYPE_BOOL, TYPE_INT, TYPE_STRING, TYPE_STRING_NAME:
			return v if typeof(v) != TYPE_STRING_NAME else String(v)
		TYPE_FLOAT:
			return snappedf(v, 0.000001)
		TYPE_VECTOR2:
			return [snappedf(v.x, 0.000001), snappedf(v.y, 0.000001)]
		TYPE_VECTOR3:
			return [snappedf(v.x, 0.000001), snappedf(v.y, 0.000001), snappedf(v.z, 0.000001)]
		TYPE_ARRAY:
			return v.map(func(x): return _enc(x))
		_:
			return str(v)


func _node(path: String) -> Node:
	if path == "." or path == "":
		return main
	var n: Node = null
	if path.begins_with("$"):
		# "$player" / "$world.root": a property chain read from the main scene's root script
		var v = _eval(main, path.substr(1))
		n = v if v is Node else null
	elif path.begins_with("/"):
		n = root.get_node_or_null(path)
	else:
		n = main.get_node_or_null(path)
	if n == null and not warned.has("node:" + path):
		warned["node:" + path] = true
		_err("node not found: %s" % path)
	return n


## "a.b.c": properties on Objects, components on vectors, keys on dictionaries; "name()" calls a no-arg method.
func _eval(obj, expr: String) -> Variant:
	var cur = obj
	if expr == "":
		return cur
	for tok in expr.split("."):
		if cur == null:
			return null
		if tok.ends_with("()"):
			var m := tok.trim_suffix("()")
			if cur is Object and cur.has_method(m):
				cur = cur.call(m)
			elif typeof(cur) == TYPE_VECTOR3 or typeof(cur) == TYPE_VECTOR2:
				cur = cur.length() if m == "length" else null
			elif (typeof(cur) == TYPE_ARRAY or typeof(cur) == TYPE_DICTIONARY or typeof(cur) == TYPE_STRING) and (m == "size" or m == "length"):
				cur = cur.size() if typeof(cur) != TYPE_STRING else cur.length()
			else:
				return null
			continue
		var idx := -1
		if tok.ends_with("]") and tok.contains("["):
			idx = int(tok.substr(tok.find("[") + 1, tok.length() - tok.find("[") - 2))
			tok = tok.substr(0, tok.find("["))
		match typeof(cur):
			TYPE_OBJECT:
				cur = cur.get(tok)
			TYPE_DICTIONARY:
				cur = cur.get(tok)
			TYPE_VECTOR2, TYPE_VECTOR3, TYPE_COLOR:
				cur = cur[tok]
			_:
				return null
		if idx >= 0:
			if (typeof(cur) == TYPE_ARRAY or typeof(cur) == TYPE_PACKED_VECTOR3_ARRAY) and idx < cur.size():
				cur = cur[idx]
			else:
				return null
	return cur


# ------------------------------------------------------------------ ops
func _dec(v) -> Variant:
	if typeof(v) == TYPE_DICTIONARY:
		if v.has("from"):
			# {"from": {"node": ..., "expr": ...}, "add": {"v3": [..]}} = a value read from the running game
			var src: Dictionary = v["from"]
			var n := _node(String(src.get("node", ".")))
			var got = _eval(n, String(src.get("expr", ""))) if n != null else null
			if got == null:
				_err("runtime value %s :: %s resolved to null" % [src.get("node", "."), src.get("expr", "")])
			elif v.has("add"):
				got += _dec(v["add"])
			return got
		if v.has("v3"):
			return Vector3(v["v3"][0], v["v3"][1], v["v3"][2])
		if v.has("v2"):
			return Vector2(v["v2"][0], v["v2"][1])
		var d := {}
		for k in v:
			d[k] = _dec(v[k])
		return d
	if typeof(v) == TYPE_ARRAY:
		return v.map(func(x): return _dec(x))
	return v


func _do_op(op: Dictionary) -> void:
	var kind := String(op.get("op", ""))
	match kind:
		"press":
			Input.action_press(String(op["action"]), float(op.get("strength", 1.0)))
			held_actions[String(op["action"])] = true
		"release":
			Input.action_release(String(op["action"]))
			held_actions.erase(String(op["action"]))
		"key":
			var code := OS.find_keycode_from_string(String(op["key"]))
			if code == KEY_NONE:
				_err("unknown key name '%s'" % op["key"])
				return
			var ev := InputEventKey.new()
			ev.physical_keycode = code
			ev.keycode = code
			ev.pressed = bool(op.get("pressed", true))
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
			if ev.pressed:
				held_keys[code] = true
			else:
				held_keys.erase(code)
		"mouse_button":
			var idx := _mouse_button(String(op.get("button", "right")))
			var ev := InputEventMouseButton.new()
			ev.button_index = idx
			ev.pressed = bool(op.get("pressed", true))
			ev.position = Vector2(640, 360)
			ev.global_position = ev.position
			if ev.pressed:
				held_buttons[idx] = true
			else:
				held_buttons.erase(idx)
			ev.button_mask = _button_mask()
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
		"mouse_motion":
			var ev := InputEventMouseMotion.new()
			ev.relative = Vector2(float(op.get("dx", 0.0)), float(op.get("dy", 0.0)))
			ev.velocity = ev.relative * float(hz)
			ev.position = Vector2(640, 360)
			ev.global_position = ev.position
			ev.button_mask = _button_mask()
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
		"joy_axis":
			var ev := InputEventJoypadMotion.new()
			ev.axis = _joy_axis(String(op.get("axis", "left_x")))
			ev.axis_value = float(op.get("value", 0.0))
			held_axes[ev.axis] = ev.axis_value != 0.0
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
		"joy_button":
			var ev := InputEventJoypadButton.new()
			ev.button_index = int(op.get("button", 0))
			ev.pressed = bool(op.get("pressed", true))
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
		"set":
			var n := _node(String(op.get("node", ".")))
			if n != null:
				var parts := String(op["prop"]).split(".")
				var tgt = n
				for i in range(parts.size() - 1):
					tgt = tgt.get(parts[i]) if tgt is Object else null
				if tgt is Object:
					tgt.set(parts[parts.size() - 1], _dec(op.get("value")))
				else:
					_err("set: cannot resolve %s" % op["prop"])
		"call":
			var n := _node(String(op.get("node", ".")))
			if n != null:
				if n.has_method(String(op["method"])):
					n.callv(String(op["method"]), _dec(op.get("args", [])))
				else:
					_err("call: %s has no method %s" % [op.get("node", "."), op["method"]])
		"release_all":
			_release_all()
		"note":
			print("CTRL_NOTE %s" % op.get("text", ""))
		_:
			_err("unknown op '%s'" % kind)


func _button_mask() -> int:
	var m := 0
	for b in held_buttons:
		m |= 1 << (int(b) - 1)
	return m


func _mouse_button(n: String) -> int:
	return {"left": MOUSE_BUTTON_LEFT, "right": MOUSE_BUTTON_RIGHT, "middle": MOUSE_BUTTON_MIDDLE}.get(n, MOUSE_BUTTON_RIGHT)


func _joy_axis(n: String) -> int:
	return {"left_x": JOY_AXIS_LEFT_X, "left_y": JOY_AXIS_LEFT_Y, "right_x": JOY_AXIS_RIGHT_X,
			"right_y": JOY_AXIS_RIGHT_Y, "trigger_left": JOY_AXIS_TRIGGER_LEFT, "trigger_right": JOY_AXIS_TRIGGER_RIGHT}.get(n, JOY_AXIS_LEFT_X)


func _release_all() -> void:
	for a in held_actions.keys():
		Input.action_release(a)
	held_actions.clear()
	for c in held_keys.keys():
		var ev := InputEventKey.new()
		ev.physical_keycode = c
		ev.keycode = c
		ev.pressed = false
		Input.parse_input_event(ev)
	held_keys.clear()
	for b in held_buttons.keys():
		var mb := InputEventMouseButton.new()
		mb.button_index = b
		mb.pressed = false
		Input.parse_input_event(mb)
	held_buttons.clear()
	for ax in held_axes.keys():
		var jm := InputEventJoypadMotion.new()
		jm.axis = ax
		jm.axis_value = 0.0
		Input.parse_input_event(jm)
	held_axes.clear()
	Input.flush_buffered_events()


# ------------------------------------------------------------------ signals
func _connect_signals() -> void:
	sig_links = []
	for s in spec.get("signals", []):
		var n := _node(String(s.get("node", ".")))
		if n == null:
			continue
		var nm := StringName(String(s["signal"]))
		if not n.has_signal(nm):
			_err("signal %s not found on %s" % [s["signal"], s.get("node", ".")])
			continue
		var id := String(s["id"])
		var cb := func(_a = null, _b = null, _c = null, _d = null): sig_events.append({"id": id, "k": scen_tick})
		n.connect(nm, cb)
		sig_links.append([n, nm, cb])


func _disconnect_signals() -> void:
	for l in sig_links:
		if is_instance_valid(l[0]) and l[0].is_connected(l[1], l[2]):
			l[0].disconnect(l[1], l[2])
	sig_links = []


# ------------------------------------------------------------------ bindings / output
func _bindings() -> Dictionary:
	var out := {}
	for a in spec.get("bindings", {}):
		var evs: Array = []
		var exists := InputMap.has_action(a)
		if exists:
			for ev in InputMap.action_get_events(a):
				if ev is InputEventKey:
					evs.append(OS.get_keycode_string(ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode))
				elif ev is InputEventJoypadButton:
					evs.append("JOY_BTN_%d" % ev.button_index)
				elif ev is InputEventJoypadMotion:
					evs.append("JOY_AXIS_%d%s" % [ev.axis, "+" if ev.axis_value > 0 else "-"])
				elif ev is InputEventMouseButton:
					evs.append("MOUSE_%d" % ev.button_index)
		out[a] = {"exists": exists, "events": evs, "deadzone": InputMap.action_get_deadzone(a) if exists else -1.0}
	return out


func _err(msg: String) -> void:
	errors.append(msg)
	printerr("CTRL_ERROR %s" % msg)


func _finish(code: int) -> void:
	if phase == "done":
		return
	phase = "done"
	var vi := Engine.get_version_info()
	var out := {"format": "controls-trace/1", "name": spec.get("name", ""), "physics_hz": hz,
		"seed": int(spec.get("seed", 0)), "godot": String(vi.get("string", "")), "ticks_run": tick,
		"errors": errors, "bindings": _bindings(), "scenarios": results, "completed": code == 0}
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	if f == null:
		printerr("CTRL_FATAL cannot write %s" % out_path)
		quit(2)
		return
	f.store_string(JSON.stringify(out))
	f.close()
	print("CTRL_DONE scenarios=%d errors=%d code=%d" % [results.size(), errors.size(), code])
	quit(code)
