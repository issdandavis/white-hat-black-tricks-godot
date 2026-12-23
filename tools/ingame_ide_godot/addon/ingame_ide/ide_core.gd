class_name IdeCore
extends RefCounted
## The one in-game IDE core (MIT, original): buffers + undo/redo, the virtual filesystem, the run controller and the
## event bus. It knows nothing about input. Keyboard/mouse, VR, the local API and MCP all call execute(), so every
## front-end behaves identically and the core is testable headless.
##
##   core.execute("insert_text", {"text": "print(1)"}, "kbm")          -> {"ok": true, ...}
##   core.execute("run", {}, "api", "gamer-grok")                        -> shows the agent indicator in game
##   core.tick(delta)                                                    -> call every frame (IngameIde does)

signal event(name: String, data: Dictionary)

const PLAYER_SOURCES := ["kbm", "vr", "pad", "local"]
const AGENT_INDICATOR_S := 2.5
const MAX_OUTPUT := 1000
const MAX_EVENTS := 500
const SNIPPETS := {
	"fn": "fn name(a) {\n    return a\n}",
	"if": "if cond {\n    \n}",
	"ife": "if cond {\n    \n} else {\n    \n}",
	"while": "while cond {\n    \n}",
	"for": "for item in list {\n    print(item)\n}",
	"forr": "for i in range(10) {\n    print(i)\n}",
	"let": "let name = 0",
	"pr": "print()",
}
const COMMANDS := ["list_files", "read_file", "write_file", "delete_file", "open_file", "close_file", "save_file", "get_buffer",
	"set_buffer", "insert_text", "backspace", "delete", "newline", "move", "set_cursor", "get_cursor", "set_selection",
	"select_all", "copy", "cut", "paste", "undo", "redo", "complete", "expand_snippet", "run", "stop", "get_output",
	"clear_output", "get_state", "get_events",
	"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"]

var vfs := IdeVfs.new()
var buffers := {}                # path -> IdeBuffer
var active_path := ""
var clipboard := ""
var output: Array[String] = []
var output_seq := 0              # total lines ever printed (for get_output since=)
var persist := false             # save the VFS to user:// after writes
var host_functions := {}         # name -> Callable, the game's whitelisted HarborScript extensions
var limits := {"max_steps": 200000, "max_output_lines": 500, "steps_per_frame": 4000, "frame_usec": 4000,
	"max_cpu_ms": 3000, "max_wall_ms": 12000}

# run controller
var run_state := "idle"          # idle | running | done | error | stopped
var run_error := ""
var run_path := ""
var run_adapter: IdeLanguageAdapter = null
var run_cpu_usec := 0
var run_wall_ms := 0.0
var run_steps := 0
var adapters: Array = []         # IdeLanguageAdapter

# agents (anything that isn't the player) are always visible in game
var agent_activity := {}         # client -> {"action": String, "left": float}
var labs: IdeLabs = null         # lab mode for this station's IDE (set by IngameIde)
var _events: Array = []
var _seq := 0


func _init() -> void:
	adapters.append(IdeHarborAdapter.new())


func register_adapter(a: IdeLanguageAdapter) -> void:
	adapters.push_front(a)


func adapter_for(path: String) -> IdeLanguageAdapter:
	for a in adapters:
		for ext in a.extensions():
			if path.ends_with(ext):
				return a
	return null


# ---------------- events ----------------
func emit_event(name: String, data := {}) -> void:
	_seq += 1
	var e := {"seq": _seq, "name": name, "data": data, "t_ms": Time.get_ticks_msec()}
	_events.append(e)
	if _events.size() > MAX_EVENTS:
		_events.pop_front()
	event.emit(name, data)


func last_seq() -> int:
	return _seq


func events_since(since: int, names: Array = []) -> Array:
	var out: Array = []
	for e in _events:
		if int(e["seq"]) > since and (names.is_empty() or e["name"] in names):
			out.append(e)
	return out


func is_agent_active() -> bool:
	return not agent_activity.is_empty()


func agent_summary() -> String:
	var parts: PackedStringArray = []
	for c in agent_activity:
		parts.append("%s: %s" % [c, agent_activity[c]["action"]])
	return ", ".join(parts)


# ---------------- frame ----------------
func tick(delta: float) -> void:
	for c in agent_activity.keys():
		agent_activity[c]["left"] = float(agent_activity[c]["left"]) - delta
		if agent_activity[c]["left"] <= 0.0:
			agent_activity.erase(c)
			emit_event("agent_activity", {"client": c, "active": false})
	if labs != null:
		labs.tick(delta)
	if run_state != "running" or run_adapter == null:
		return
	run_wall_ms += delta * 1000.0
	var t0 := Time.get_ticks_usec()
	var st := run_adapter.step(int(limits["steps_per_frame"]), t0 + int(limits["frame_usec"]))
	run_cpu_usec += Time.get_ticks_usec() - t0
	run_steps = run_adapter.steps_used()
	if st == "running":
		if not run_adapter.is_async() and run_cpu_usec > int(limits["max_cpu_ms"]) * 1000:
			run_adapter.stop()
			_finish("error", "time limit reached (%d ms of CPU). Infinite loop?" % int(limits["max_cpu_ms"]))
		elif run_wall_ms > float(limits["max_wall_ms"]):
			run_adapter.stop()
			_finish("error", "time limit reached (%d ms)" % int(limits["max_wall_ms"]))
		return
	_finish(st, run_adapter.last_error())


## Run synchronously to the end (tests / tools). Capped by the same limits.
func run_to_end(max_frames := 10000) -> String:
	var n := 0
	while run_state == "running" and n < max_frames:
		tick(1.0 / 60.0)
		n += 1
	return run_state


func _finish(st: String, err: String) -> void:
	run_state = st
	run_error = err
	if st == "error":
		_print_line("! " + err)
	elif st == "done":
		_print_line("-- finished (%d steps)" % run_steps)
	elif st == "stopped":
		_print_line("-- stopped")
	emit_event("run_state", {"state": st, "error": err, "path": run_path, "steps": run_steps})


func _print_line(s: String) -> void:
	output.append(s)
	output_seq += 1
	if output.size() > MAX_OUTPUT:
		output.pop_front()
	emit_event("output", {"line": s, "n": output_seq})


# ---------------- commands ----------------
static func ok(extra := {}) -> Dictionary:
	var d := {"ok": true}
	d.merge(extra)
	return d


static func err(code: String, detail := "") -> Dictionary:
	return {"ok": false, "error": code, "detail": detail}


func active_buffer() -> IdeBuffer:
	return buffers.get(active_path)


func _buf(args: Dictionary) -> IdeBuffer:
	var p := str(args.get("path", ""))
	if p.is_empty():
		return active_buffer()
	return buffers.get(IdeVfs.normalize(p))


func _cursor_info(b: IdeBuffer) -> Dictionary:
	var lc := b.get_cursor_lc()
	var d := {"line": lc.x, "col": lc.y, "offset": b.cursor, "has_selection": b.has_selection()}
	if b.has_selection():
		var r := b.selection_range()
		var s := b.offset_to_lc(r.x)
		var e := b.offset_to_lc(r.y)
		d["selection"] = {"start": {"line": s.x, "col": s.y}, "end": {"line": e.x, "col": e.y}}
	return d


func _buffer_info(b: IdeBuffer, with_text := true) -> Dictionary:
	var d := {"path": b.path, "version": b.version, "dirty": b.dirty, "lines": b.line_count(),
		"cursor": _cursor_info(b), "can_undo": b.can_undo(), "can_redo": b.can_redo()}
	if with_text:
		d["text"] = b.text
	return d


func _changed(b: IdeBuffer, source: String, action: String) -> void:
	emit_event("buffer_changed", {"path": b.path, "version": b.version, "source": source, "action": action,
		"cursor": _cursor_info(b)})


## The single command entry point. source: "kbm" | "vr" | "pad" | "local" (the player) or "api" | "mcp" (agents).
## client: an agent's display name (shown in the in-game "agent typing" chip).
func execute(cmd: String, args: Dictionary = {}, source := "local", client := "") -> Dictionary:
	if not cmd in COMMANDS:
		return err("unknown_command", cmd)
	if not source in PLAYER_SOURCES and not cmd in ["get_state", "get_events", "get_output", "get_buffer", "get_cursor", "list_files", "read_file"]:
		var who := client if client != "" else source
		var was := agent_activity.has(who)
		agent_activity[who] = {"action": cmd, "left": AGENT_INDICATOR_S}
		emit_event("agent_activity", {"client": who, "action": cmd, "active": true, "new": not was})
	var b: IdeBuffer
	match cmd:
		"list_files":
			return ok({"files": vfs.list(str(args.get("prefix", "/")))})
		"read_file":
			var p := IdeVfs.normalize(str(args.get("path", "")))
			if buffers.has(p) and bool(args.get("from_buffer", false)):
				return ok({"path": p, "text": buffers[p].text})
			return vfs.read(str(args.get("path", "")))
		"write_file":
			var r := vfs.write(str(args.get("path", "")), str(args.get("text", "")))
			if r["ok"]:
				if buffers.has(r["path"]):
					var ob: IdeBuffer = buffers[r["path"]]
					ob.set_text(str(args.get("text", "")))
					ob.dirty = false
					_changed(ob, source, "write_file")
				emit_event("files_changed", {"path": r["path"], "kind": "write", "source": source})
				_persist()
			return r
		"delete_file":
			var r := vfs.delete(str(args.get("path", "")))
			if r["ok"]:
				buffers.erase(r["path"])
				if active_path == r["path"]:
					active_path = "" if buffers.is_empty() else str(buffers.keys()[0])
				emit_event("files_changed", {"path": r["path"], "kind": "delete", "source": source})
				_persist()
			return r
		"open_file":
			var p := IdeVfs.normalize(str(args.get("path", "")))
			if p.is_empty():
				return err("bad_path", str(args.get("path", "")).left(80))
			if not buffers.has(p):
				var r := vfs.read(p)
				if not r["ok"]:
					if not bool(args.get("create", false)):
						return r
					var w := vfs.write(p, "")
					if not w["ok"]:
						return w
					emit_event("files_changed", {"path": p, "kind": "write", "source": source})
					r = {"text": ""}
				buffers[p] = IdeBuffer.new(p, str(r["text"]))
			active_path = p
			emit_event("active_changed", {"path": p, "source": source})
			return ok(_buffer_info(buffers[p]))
		"close_file":
			b = _buf(args)
			if b == null:
				return err("no_buffer")
			buffers.erase(b.path)
			if active_path == b.path:
				active_path = "" if buffers.is_empty() else str(buffers.keys()[0])
			emit_event("active_changed", {"path": active_path, "source": source})
			return ok({"active": active_path})
		"save_file":
			b = _buf(args)
			if b == null:
				return err("no_buffer")
			var r := vfs.write(b.path, b.text)
			if r["ok"]:
				b.dirty = false
				emit_event("saved", {"path": b.path, "source": source})
				_persist()
			return r
		"get_output":
			var since := int(args.get("since", 0))
			var first := output_seq - output.size()       # seq of output[0] is first + 1
			var lines_out: Array = []
			for i in output.size():
				if first + i + 1 > since:
					lines_out.append(output[i])
			return ok({"lines": lines_out, "next": output_seq, "state": run_state})
		"clear_output":
			output.clear()
			emit_event("output_cleared", {"source": source})
			return ok()
		"get_state":
			return ok(get_state())
		"get_events":
			return ok({"events": events_since(int(args.get("since", 0)), args.get("names", [])), "seq": _seq})
		"run":
			return _run(args, source)
		"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal":
			if labs == null:
				return err("no_lab_mode", "lab mode is not set up")
			return labs.command(cmd, args, source)
		"stop":
			if run_state != "running":
				return ok({"state": run_state})
			run_adapter.stop()
			_finish("stopped", "")
			return ok({"state": run_state})
	# everything below edits or inspects a buffer
	b = _buf(args)
	if b == null:
		return err("no_buffer", "open a file first")
	match cmd:
		"get_buffer":
			return ok(_buffer_info(b))
		"get_cursor":
			return ok(_cursor_info(b))
		"set_buffer":
			b.set_text(str(args.get("text", "")))
			_changed(b, source, cmd)
		"insert_text":
			var t := str(args.get("text", ""))
			if t.length() > 100000:
				return err("too_big", "insert at most 100000 characters")
			if args.has("line"):
				b.set_cursor_offset(b.lc_to_offset(int(args["line"]), int(args.get("col", 0))))
			b.insert(t, "type" if t.length() == 1 else "edit")
			_changed(b, source, cmd)
		"newline":
			var ind := b.current_indent()
			var before := b.text.substr(b.line_start(b.get_cursor_lc().x), b.cursor - b.line_start(b.get_cursor_lc().x))
			if before.strip_edges(false, true).ends_with("{"):
				ind += "    "
			b.insert("\n" + ind, "edit")
			_changed(b, source, cmd)
		"backspace":
			b.backspace()
			_changed(b, source, cmd)
		"delete":
			b.delete_forward()
			_changed(b, source, cmd)
		"move":
			b.move(str(args.get("dir", "right")), bool(args.get("select", false)))
			emit_event("cursor", {"path": b.path, "source": source, "cursor": _cursor_info(b)})
		"set_cursor":
			b.set_cursor_offset(b.lc_to_offset(int(args.get("line", 0)), int(args.get("col", 0))), bool(args.get("select", false)))
			emit_event("cursor", {"path": b.path, "source": source, "cursor": _cursor_info(b)})
		"set_selection":
			var s: Dictionary = args.get("start", {})
			var e: Dictionary = args.get("end", {})
			b.set_cursor_offset(b.lc_to_offset(int(s.get("line", 0)), int(s.get("col", 0))))
			b.set_cursor_offset(b.lc_to_offset(int(e.get("line", 0)), int(e.get("col", 0))), true)
			emit_event("cursor", {"path": b.path, "source": source, "cursor": _cursor_info(b)})
		"select_all":
			b.select_all()
			emit_event("cursor", {"path": b.path, "source": source, "cursor": _cursor_info(b)})
		"copy", "cut":
			if not b.has_selection():
				return ok({"copied": ""})
			clipboard = b.selected_text()
			if cmd == "cut":
				b.insert("", "edit")
				_changed(b, source, cmd)
			return ok({"copied": clipboard})
		"paste":
			var t := str(args.get("text", clipboard))
			b.insert(t, "edit")
			_changed(b, source, cmd)
		"undo":
			if not b.undo():
				return err("nothing_to_undo")
			_changed(b, source, cmd)
		"redo":
			if not b.redo():
				return err("nothing_to_redo")
			_changed(b, source, cmd)
		"complete":
			var pre := b.word_before_cursor()
			var cands := completions(pre, b.text)
			if cands.size() == 1 and SNIPPETS.has(cands[0]) and cands[0] == pre:
				return execute("expand_snippet", args, source, client)
			var common := _common_prefix(cands)
			if common.length() > pre.length():
				b.insert(common.substr(pre.length()), "edit")
				_changed(b, source, cmd)
			return ok({"prefix": pre, "candidates": cands.slice(0, 12), "inserted": common.substr(pre.length()) if common.length() > pre.length() else ""})
		"expand_snippet":
			var word := b.word_before_cursor()
			if not SNIPPETS.has(word):
				return err("no_snippet", word)
			var ind := b.current_indent()
			var body := str(SNIPPETS[word]).replace("\n", "\n" + ind)
			b.replace(b.cursor - word.length(), b.cursor, body, "edit")
			_changed(b, source, cmd)
			return ok({"snippet": word})
	return ok({"cursor": _cursor_info(b), "version": b.version})


func completions(prefix: String, text := "") -> Array:
	var pool := {}
	for w in HarborScript.KEYWORDS + HarborScript.BUILTINS + SNIPPETS.keys() + host_functions.keys():
		pool[w] = true
	var rx := RegEx.create_from_string("[A-Za-z_][A-Za-z0-9_]{2,}")
	for m in rx.search_all(text.left(20000)):
		if m.get_string() != prefix:          # the half-typed word itself is not a suggestion
			pool[m.get_string()] = true
	var out: Array = []
	for w in pool:
		if prefix != "" and str(w).begins_with(prefix):
			out.append(str(w))
	out.sort()
	return out


static func _common_prefix(words: Array) -> String:
	if words.is_empty():
		return ""
	var p := str(words[0])
	for w in words:
		while not str(w).begins_with(p):
			p = p.left(p.length() - 1)
	return p


func _run(args: Dictionary, source: String) -> Dictionary:
	if run_state == "running":
		return err("already_running", run_path)
	var b := _buf(args)
	var path := b.path if b else ""
	var src := b.text if b else ""
	if b == null:
		var rf := vfs.read(str(args.get("path", "")))
		if not rf["ok"]:
			return err("no_buffer", "open a file first")
		path = rf["path"]
		src = rf["text"]
	var a := adapter_for(path)
	if a == null:
		return err("no_runner", "no in-game language runs %s files" % path.get_extension())
	run_path = path
	run_adapter = a
	run_cpu_usec = 0
	run_wall_ms = 0.0
	run_steps = 0
	run_error = ""
	_print_line("> run %s (%s)" % [path, a.id()])
	var r := a.start(src, {"print": Callable(self, "_print_line"), "vfs": vfs, "host": host_functions, "limits": limits, "path": path})
	if not r["ok"]:
		run_state = "error"
		run_error = str(r.get("error", "error"))
		_print_line("! " + run_error)
		emit_event("run_state", {"state": "error", "error": run_error, "path": path, "steps": 0, "source": source})
		return err("compile_error", run_error)
	run_state = "running"
	emit_event("run_state", {"state": "running", "path": path, "source": source})
	return ok({"state": "running", "path": path, "runner": a.id()})


func get_state() -> Dictionary:
	var b := active_buffer()
	var open: Array = []
	for p in buffers:
		open.append({"path": p, "dirty": buffers[p].dirty})
	return {"active": active_path, "open": open, "run": {"state": run_state, "path": run_path, "error": run_error,
		"steps": run_steps}, "cursor": _cursor_info(b) if b else {}, "version": b.version if b else 0,
		"output_lines": output_seq, "agents": agent_activity.keys(), "event_seq": _seq,
		"runners": adapters.map(func(x): return {"id": x.id(), "extensions": x.extensions()}),
		"lab": labs.status() if labs != null else {}}


func _persist() -> void:
	if persist:
		vfs.save_to_disk()


## Starter files for a fresh save (fictional, original).
func seed_starter_files() -> void:
	if not vfs.list().is_empty():
		return
	vfs.write("/README.txt", "HarborNet IDE\n\nCtrl+Enter runs, Ctrl+. stops, Ctrl+Space completes, Tab expands snippets (fn, if, for, while).\nEsc gives control back. Files here live only inside the game.\n")
	vfs.read_only["/README.txt"] = true
	vfs.write("/home/jules/hello.harbor", "# HarborScript: the language of Harbor State's lab PCs\nlet name = \"Jules\"\nprint(\"hello, \" + name)\n\nfn square(n) {\n    return n * n\n}\nfor i in range(4) {\n    print(i, square(i))\n}\n")
	vfs.write("/home/jules/last_bus.harbor", "# Does the LAST bus run empty? Count riders per stop.\nlet rides = [[\"Pier\", 3], [\"Library\", 0], [\"Pier\", 5], [\"Dorms\", 2]]\nlet per_stop = {}\nfor r in rides {\n    let stop = r[0]\n    if not has(per_stop, stop) {\n        per_stop[stop] = 0\n    }\n    per_stop[stop] += r[1]\n}\nprint(per_stop)\n")
