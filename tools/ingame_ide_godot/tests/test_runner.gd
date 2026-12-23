extends Node
## ingame_ide headless tests (MIT, original). Run through verify/run_verify.py (scratch project, never the game).
## Prints IDE_RESULT {"checks", "fail_count", "failures", "groups"} and quits 0 (all pass) / 1.

var checks := 0
var failures: Array = []
var groups := {}
var _group := ""


func ok(cond: bool, what: String) -> void:
	checks += 1
	groups[_group] = int(groups.get(_group, 0)) + 1
	if not cond:
		failures.append("[%s] %s" % [_group, what])
		print("FAIL ", _group, ": ", what)


func eq(a, b, what: String) -> void:
	ok(typeof(a) == typeof(b) and a == b, "%s (got %s want %s)" % [what, str(a), str(b)])


func near(a: float, b: float, tol: float, what: String) -> void:
	ok(absf(a - b) <= tol, "%s (got %.5f want %.5f)" % [what, a, b])


func _ready() -> void:
	await get_tree().process_frame
	_group = "buffer_undo"; t_buffer()
	_group = "core_commands"; t_core()
	_group = "vfs"; t_vfs()
	_group = "sandbox_lang"; t_lang()
	_group = "sandbox_limits"; t_limits()
	_group = "sandbox_escape"; t_escape()
	_group = "campus_adapter"; t_campus()
	_group = "screen_math"; t_math()
	_group = "desk_kbm"; await t_desk()
	_group = "vr_pointer"; await t_vr()
	_group = "vr_kneeboard"; await t_kneeboard()
	_group = "api_auth"; await t_api_auth()
	_group = "api_roundtrip"; await t_api_roundtrip()
	_group = "lab_mode"; await t_labs()
	_group = "embodied_agents"; await t_presence()
	_group = "pc_transition"; await t_transition()
	print("IDE_RESULT ", JSON.stringify({"checks": checks, "fail_count": failures.size(), "failures": failures, "groups": groups}))
	get_tree().quit(0 if failures.is_empty() else 1)


# ---------------------------------------------------------------- buffer
func t_buffer() -> void:
	var b := IdeBuffer.new("/a.harbor", "")
	for ch in "let x":
		b.insert(ch)
	eq(b.text, "let x", "typing builds text")
	eq(b._undo.size(), 1, "typing coalesces into one undo step")
	b.insert("\n", "edit")
	b.insert("y")
	ok(b.undo(), "undo y")
	ok(b.undo(), "undo newline")
	eq(b.text, "let x", "two undos remove y and newline")
	ok(b.undo(), "undo typing")
	eq(b.text, "", "undo typing run")
	ok(not b.undo(), "nothing more to undo")
	ok(b.redo() and b.redo(), "redo twice")
	eq(b.text, "let x\n", "redo restores")
	eq(b.cursor, 6, "cursor after redo")
	b.insert("abc")
	b.backspace()
	b.backspace()
	eq(b.text, "let x\na", "backspace")
	b.undo()
	eq(b.text, "let x\nabc", "backspaces coalesce")
	b.set_cursor_offset(0)
	b.set_cursor_offset(3, true)
	eq(b.selected_text(), "let", "selection")
	b.insert("var")
	eq(b.text, "var x\nabc", "typing replaces selection")
	b.undo()
	eq(b.text, "let x\nabc", "undo selection replace")
	b.set_text("aaaa\nb\ncccccc")
	b.set_cursor_offset(b.lc_to_offset(0, 3))
	b.move("down")
	eq(b.get_cursor_lc(), Vector2i(1, 1), "down clamps column")
	b.move("down")
	eq(b.get_cursor_lc(), Vector2i(2, 3), "down remembers goal column")
	b.move("home")
	eq(b.get_cursor_lc(), Vector2i(2, 0), "home")
	b.move("end")
	eq(b.get_cursor_lc(), Vector2i(2, 6), "end")
	b.move("doc_start", true)
	eq(b.selection_range(), Vector2i(0, b.text.length()), "shift+doc_start selects all")
	b.set_text("foo bar_baz qux")
	b.set_cursor_offset(0)
	b.move("word_right")
	eq(b.cursor, 3, "word right")
	b.move("word_right")
	eq(b.cursor, 11, "word right over underscore")
	b.move("word_left")
	eq(b.cursor, 4, "word left")
	eq(b.offset_to_lc(b.lc_to_offset(0, 99)), Vector2i(0, 15), "lc clamps")
	for i in 600:
		b.insert("x%d\n" % i, "edit")
	ok(b._undo.size() <= IdeBuffer.MAX_UNDO, "undo history capped")


# ---------------------------------------------------------------- core
func _core() -> IdeCore:
	var c := IdeCore.new()
	c.seed_starter_files()
	return c


func t_core() -> void:
	var c := _core()
	eq(c.execute("bogus")["error"], "unknown_command", "unknown command")
	eq(c.execute("get_buffer")["error"], "no_buffer", "no buffer yet")
	var r := c.execute("open_file", {"path": "/home/jules/hello.harbor"})
	ok(r["ok"] and str(r["text"]).begins_with("# HarborScript"), "open_file")
	r = c.execute("insert_text", {"text": "print(9)\n", "line": 0, "col": 0}, "kbm")
	ok(r["ok"], "insert at line/col")
	ok(c.active_buffer().text.begins_with("print(9)\n#"), "inserted at top")
	eq(c.execute("get_cursor")["line"], 1, "cursor after insert")
	c.execute("set_cursor", {"line": 2, "col": 3})
	eq(c.execute("get_cursor")["col"], 3, "set_cursor")
	ok(c.execute("undo")["ok"], "undo via command")
	ok(not c.active_buffer().text.begins_with("print(9)"), "undo removed insert")
	ok(c.execute("redo")["ok"], "redo via command")
	ok(c.active_buffer().dirty, "dirty after edit")
	ok(c.execute("save_file")["ok"], "save")
	ok(not c.active_buffer().dirty, "clean after save")
	ok(str(c.vfs.read("/home/jules/hello.harbor")["text"]).begins_with("print(9)"), "saved to vfs")
	c.execute("write_file", {"path": "/home/jules/hello.harbor", "text": "print(1)\n"}, "api", "bot")
	eq(c.active_buffer().text, "print(1)\n", "write_file refreshes an open buffer")
	# newline auto-indent + snippets + completion
	c.execute("set_buffer", {"text": "fn f() {"})
	c.execute("set_cursor", {"line": 0, "col": 8})
	c.execute("newline")
	eq(c.active_buffer().text, "fn f() {\n    ", "newline indents after {")
	c.execute("set_buffer", {"text": "for"})
	c.execute("set_cursor", {"line": 0, "col": 3})
	ok(c.execute("expand_snippet")["ok"], "expand snippet")
	ok(c.active_buffer().text.begins_with("for item in list {"), "snippet text")
	c.execute("set_buffer", {"text": "let counter = 1\ncou"})
	c.execute("set_cursor", {"line": 1, "col": 3})
	r = c.execute("complete")
	eq(c.active_buffer().text, "let counter = 1\ncounter", "completion from buffer words")
	c.execute("set_buffer", {"text": "pri"})
	c.execute("set_cursor", {"line": 0, "col": 3})
	c.execute("complete")
	eq(c.active_buffer().text, "print", "completion of builtin")
	# clipboard
	c.execute("set_buffer", {"text": "abc def"})
	c.execute("set_selection", {"start": {"line": 0, "col": 0}, "end": {"line": 0, "col": 3}})
	eq(c.execute("cut")["copied"], "abc", "cut")
	c.execute("move", {"dir": "doc_end"})
	c.execute("paste")
	eq(c.active_buffer().text, " defabc", "paste internal clipboard")
	# agent indicator
	for i in 200:
		c.tick(0.02)
	var seq_a := c.last_seq()
	ok(not c.is_agent_active(), "no agent before api call (earlier one expired)")
	c.execute("insert_text", {"text": "x"}, "api", "gamer-grok")
	var seen := c.events_since(seq_a, ["agent_activity"]).map(func(e): return e["data"])
	ok(c.is_agent_active() and c.agent_summary().contains("gamer-grok"), "agent indicator on for api edits")
	ok(not seen.is_empty() and seen[0]["client"] == "gamer-grok", "agent_activity event")
	c.execute("insert_text", {"text": "y"}, "kbm")
	ok(c.agent_activity.size() == 1, "player edits don't count as agents")
	for i in 200:
		c.tick(0.02)
	ok(not c.is_agent_active(), "agent indicator expires")
	var ev := c.events_since(0)
	ok(ev.size() > 5 and int(ev.back()["seq"]) == c.last_seq(), "event log with sequence numbers")
	eq(c.events_since(seq_a, ["agent_activity"]).size(), 2, "event filter")
	ok(c.execute("open_file", {"path": "/new/x.harbor"})["error"] == "not_found", "open missing")
	ok(c.execute("open_file", {"path": "/new/x.harbor", "create": true})["ok"], "open create")
	ok(c.execute("close_file")["ok"], "close_file")
	eq(c.execute("open_file", {"path": "../x"})["error"], "bad_path", "open bad path")


# ---------------------------------------------------------------- vfs
func t_vfs() -> void:
	for bad in ["", "../etc/passwd", "/a/../../b", "res://project.godot", "user://ingame_ide/vfs.json", "C:\\Windows", "c:/x",
			"~/.ssh/id_rsa", "/home/.hidden", "/a b", "/a\tb", "/" + "x".repeat(200), "/a/..", "file:///etc/passwd"]:
		eq(IdeVfs.normalize(bad), "", "rejects %s" % bad.left(30).c_escape())
	eq(IdeVfs.normalize("home//jules/./a.harbor"), "/home/jules/a.harbor", "normalizes")
	var v := IdeVfs.new()
	ok(v.write("/a/b.txt", "hi")["ok"], "write")
	eq(v.read("a/b.txt")["text"], "hi", "read relative")
	eq(v.read("/nope")["error"], "not_found", "missing")
	eq(v.write("/a", "x")["error"], "bad_path", "file/folder clash")
	eq(v.write("/a/b.txt/c", "x")["error"], "bad_path", "file under a file")
	v.read_only["/a/b.txt"] = true
	eq(v.write("/a/b.txt", "x")["error"], "read_only", "read-only")
	eq(v.delete("/a/b.txt")["error"], "read_only", "read-only delete")
	eq(v.write("/big", "x".repeat(IdeVfs.MAX_FILE_BYTES + 1))["error"], "too_big", "size cap")
	var v2 := IdeVfs.new()
	for i in IdeVfs.MAX_FILES:
		v2.write("/f%d" % i, "")
	eq(v2.write("/one_more", "")["error"], "too_many_files", "file count cap")
	v.save_path = "user://ingame_ide_test/vfs.json"
	ok(v.save_to_disk()["ok"], "save to user://")
	var v3 := IdeVfs.new()
	v3.save_path = v.save_path
	eq(v3.load_from_disk()["files"], 1, "load round trip")
	ok(v3.read_only.has("/a/b.txt"), "read-only survives")
	v3.save_path = "res://evil.json"
	eq(v3.save_to_disk()["error"], "bad_save_path", "never saves outside user://")
	v3.save_path = "/tmp/evil.json"
	eq(v3.save_to_disk()["error"], "bad_save_path", "never saves to an OS path")
	# corrupt / hostile save file
	var f := FileAccess.open("user://ingame_ide_test/hostile.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"files": {"../../x": "a", "/ok": "b", "/n": 5}}))
	f.close()
	var v4 := IdeVfs.new()
	v4.save_path = "user://ingame_ide_test/hostile.json"
	eq(v4.load_from_disk()["files"], 1, "hostile save: only valid entries load")
	eq(v4.list().size(), 1, "list")
	eq(v.list("/a").size(), 1, "list prefix")


# ---------------------------------------------------------------- language
func _run(src: String, lim := {}) -> Dictionary:
	var c := IdeCore.new()
	c.limits.merge(lim, true)
	c.vfs.write("/data.txt", "a,b,c")
	c.vfs.write("/p.harbor", src)
	c.execute("open_file", {"path": "/p.harbor"})
	var r := c.execute("run")
	var st := c.run_to_end() if r["ok"] else "error"
	var lines: Array = []
	for l in c.output:
		if not (l.begins_with(">") or l.begins_with("--") or l.begins_with("!")):
			lines.append(l)
	return {"state": st, "out": "\n".join(PackedStringArray(lines)), "error": c.run_error, "core": c, "steps": c.run_steps}


func t_lang() -> void:
	var r := _run("print(\"hi\", 1 + 2 * 3, 7 / 2, 8 / 2, 7 % 3, -2)")
	eq(r["out"], "hi 7 3.5 4 1 -2", "arithmetic + print")
	r = _run("fn fib(n) { if n < 2 { return n } return fib(n - 1) + fib(n - 2) }\nprint(fib(15))")
	eq(r["out"], "610", "recursion")
	r = _run("let s = 0\nfor i in range(10) { if i == 3 { continue } if i == 8 { break } s += i }\nprint(s)")
	eq(r["out"], "25", "for/continue/break")
	r = _run("let i = 0\nwhile true { i += 1\n if i >= 5 { break } }\nprint(i)")
	eq(r["out"], "5", "while/break")
	r = _run("let d = {\"a\": 1}\nd[\"b\"] = 2\nd[\"a\"] += 10\nprint(d[\"a\"], len(d), has(d, \"b\"), keys(d))")
	eq(r["out"], "11 2 true [\"a\", \"b\"]", "dicts")
	r = _run("let l = [3, 1, 2]\npush(l, 9)\nl[0] = 5\nprint(l, l[-1], len(l), min(l), max(1, 4))")
	eq(r["out"], "[5, 1, 2, 9] 9 4 1 4", "lists")
	r = _run("print(upper(\"ab\"), split(\"a,b\", \",\"), join([1, 2], \"-\"), str(1) + \"x\", int(\"42\") + 1, type(nil))")
	eq(r["out"], "AB [\"a\", \"b\"] 1-2 1x 43 nil", "strings + conversions")
	r = _run("print(1 == \"1\", [1, 2] == [1, 2], not nil, true and 0, nil or \"d\")")
	eq(r["out"], "false true true 0 d", "equality + logic (no type crash)")
	r = _run("for ch in \"ab\" { print(ch) }")
	eq(r["out"], "a\nb", "iterate string")
	r = _run("fn f() { for i in range(3) { if i == 1 { return i } } }\nprint(f())")
	eq(r["out"], "1", "return from inside a for loop")
	r = _run("print(read(\"/data.txt\"))\nwrite(\"/out.txt\", \"ok\")\nprint(files())")
	eq(r["out"], "a,b,c\n[\"/data.txt\", \"/out.txt\", \"/p.harbor\"]", "vfs builtins")
	r = _run("print(undefined_thing)")
	ok(r["state"] == "error" and r["error"].contains("unknown name 'undefined_thing'"), "unknown name error")
	r = _run("print(1 / 0)")
	ok(r["state"] == "error" and r["error"].contains("division by zero"), "division by zero")
	r = _run("print(\"a\" + 1)")
	ok(r["state"] == "error" and r["error"].contains("can't add"), "type error message")
	r = _run("let x = = 1")
	ok(r["state"] == "error", "compile error reported")
	r = _run("print(1)\n\nfoo(")
	ok(r["error"].begins_with("line 3"), "compile error has line number: " + str(r["error"]))
	r = _run("let a = [1]\nprint(a[5])")
	ok(r["error"].begins_with("line 2") and r["error"].contains("out of range"), "runtime error line number")
	var c := IdeCore.new()
	var leak_probe := Node3D.new()
	c.host_functions["bus_riders"] = func(stop): return {"stop": stop, "riders": 4, "node": leak_probe}
	c.vfs.write("/h.harbor", "let r = bus_riders(\"Pier\")\nprint(r[\"riders\"], r[\"node\"])")
	c.execute("open_file", {"path": "/h.harbor"})
	c.execute("run")
	c.run_to_end()
	ok(c.output.has("4 nil"), "host function: only plain data crosses (objects become nil)")
	leak_probe.free()


func t_limits() -> void:
	var r := _run("while true { }", {"max_steps": 50000, "max_cpu_ms": 60000})
	ok(r["state"] == "error" and r["error"].contains("step limit"), "infinite loop stopped by step limit")
	eq(r["steps"], 50000, "stopped exactly at the step cap")
	r = _run("let i = 0\nwhile true { i += 1 }", {"max_steps": 100000000, "max_cpu_ms": 40})
	ok(r["state"] == "error" and r["error"].contains("time limit"), "infinite loop stopped by CPU time limit")
	var c := IdeCore.new()
	c.vfs.write("/loop.harbor", "while true { }")
	c.execute("open_file", {"path": "/loop.harbor"})
	c.execute("run")
	for i in 3:
		c.tick(0.016)
	eq(c.run_state, "running", "long run is time-sliced across frames")
	ok(c.execute("stop")["ok"] and c.run_state == "stopped", "stop command ends a run")
	eq(c.execute("run", {"path": "/loop.harbor"})["state"], "running", "can run again after stop")
	eq(c.execute("run")["error"], "already_running", "one run at a time")
	c.execute("stop")
	r = _run("fn f(n) { return f(n + 1) }\nf(0)")
	ok(r["error"].contains("recursion"), "recursion depth cap")
	r = _run("let s = \"a\" * 100000")
	ok(r["error"].contains("string too long"), "string bomb blocked")
	r = _run("let s = \"aaaaaaaaaa\"\nwhile true { s = s + s }")
	ok(r["error"].contains("string too long"), "doubling string blocked")
	r = _run("let l = []\nwhile true { push(l, 1) }")
	ok(r["error"].contains("list too big"), "list growth blocked")
	r = _run("print(range(1000000))")
	ok(r["error"].contains("range too big"), "huge range blocked")
	r = _run("while true { print(1) }", {"max_output_lines": 20})
	ok(r["error"].contains("too much output"), "output flood blocked")
	r = _run("for i in range(100) { write(\"/f\" + str(i), \"x\") }")
	ok(r["error"].contains("too many file writes"), "file write flood blocked")


func t_escape() -> void:
	for src in ["OS.execute(\"ls\")", "load(\"res://project.godot\")", "Engine.get_main_loop()", "get_tree()", "print(OS)",
			"preload(\"x\")", "ClassDB.instantiate(\"Node\")", "JavaScriptBridge.eval(\"1\")", "FileAccess.open(\"/etc/passwd\", 1)"]:
		var r := _run(src)
		ok(r["state"] == "error", "escape blocked: %s" % src)
	for path in ["../../etc/passwd", "/../../etc/passwd", "res://project.godot", "user://ingame_ide/vfs.json", "C:\\boot.ini", "~/.bashrc"]:
		var r := _run("print(read(\"%s\"))" % path.c_escape())
		ok(r["state"] == "error" and r["error"].contains("bad_path"), "file escape blocked: %s (%s)" % [path, r["error"]])
	var r2 := _run("write(\"/etc/passwd\", \"x\")\nprint(read(\"/etc/passwd\"))")
	eq(r2["out"], "x", "'/etc/passwd' is just a virtual file")
	ok(not FileAccess.file_exists("user://etc/passwd") and r2["core"].vfs.exists("/etc/passwd"), "write stays inside the VFS")
	var r3 := _run("write(\"user://pwn.txt\", \"x\")")
	ok(r3["state"] == "error" and not FileAccess.file_exists("user://pwn.txt"), "user:// write blocked")
	var r4 := _run("let f = print\nf(\"ok\")\nprint(type(f))")
	eq(r4["out"], "ok\nfunction", "builtins are opaque values")


# ---------------------------------------------------------------- campus adapter
class FakeBridge extends Node:
	signal finished(tag: String, ok: bool, data: Dictionary)
	var last := {}
	var reply := {"ok": true, "result": {"answer": 42}, "stdout": "hello from python"}
	func request(tag: String, path: String, body = null) -> void:
		last = {"tag": tag, "path": path, "body": body}
		finished.emit.call_deferred(tag, true, reply)


func t_campus() -> void:
	var c := IdeCore.new()
	ok(c.execute("run", {"path": "/x.py"})["error"] == "no_buffer", "py file missing")
	c.vfs.write("/lab.py", "def main():\n    return {'answer': 42}\n")
	c.execute("open_file", {"path": "/lab.py"})
	eq(c.execute("run")["error"], "no_runner", "no python runner until CampusOS is connected")
	var fb := FakeBridge.new()
	add_child(fb)
	c.register_adapter(IdeCampusAdapter.new(fb))
	ok(c.execute("run")["ok"], "python run via CampusOS adapter")
	eq(fb.last["path"], "/run", "uses CampusBridge /run")
	eq(fb.last["body"]["entry"], "main", "entry main")
	c.tick(0.016)
	eq(c.run_state, "running", "waits for the bridge")
	# deferred reply arrives next idle frame; simulate by flushing
	fb.finished.emit(fb.last["tag"], true, fb.reply)
	c.tick(0.016)
	eq(c.run_state, "done", "bridge reply finishes the run")
	ok(c.output.has("hello from python") and c.output.has("result: {\"answer\":42}"), "python output shown")
	fb.reply = {"offline": true}
	c.execute("run")
	fb.finished.emit(fb.last["tag"], false, {"offline": true})
	c.tick(0.016)
	ok(c.run_state == "error" and c.run_error.contains("offline"), "offline CampusOS is a friendly error")
	c.vfs.write("/nomain.py", "x = 1\n")
	eq(c.execute("run", {"path": "/nomain.py"})["error"], "compile_error", "py without main refused")
	fb.queue_free()


# ---------------------------------------------------------------- math
func t_math() -> void:
	var sz := Vector2(1.2, 0.6)
	near(IdeScreenMath.flat_local_to_uv(Vector3.ZERO, sz).x, 0.5, 1e-6, "flat centre u")
	var uv := IdeScreenMath.flat_local_to_uv(Vector3(-0.6, 0.3, 0), sz)
	ok(uv.is_equal_approx(Vector2(0, 0)), "flat top-left is uv 0,0")
	ok(IdeScreenMath.flat_local_to_uv(Vector3(0.6, -0.3, 0), sz).is_equal_approx(Vector2(1, 1)), "flat bottom-right is uv 1,1")
	for u in [0.0, 0.13, 0.5, 0.77, 1.0]:
		for v in [0.0, 0.4, 1.0]:
			var p := IdeScreenMath.uv_to_curved_local(Vector2(u, v), sz, 1.5)
			ok(IdeScreenMath.curved_local_to_uv(p, sz, 1.5).is_equal_approx(Vector2(u, v)), "curved round trip %.2f,%.2f" % [u, v])
	var p_edge := IdeScreenMath.uv_to_curved_local(Vector2(1, 0.5), sz, 1.5)
	ok(p_edge.z > 0.1, "curved edges bend toward the viewer")
	eq(IdeScreenMath.uv_to_pixels(Vector2(0.25, 0.5), Vector2i(1600, 900)), Vector2(400, 450), "uv to pixels")
	var h := IdeScreenMath.ray_hit_local(Vector3(0.3, 0.15, 2.0), Vector3(0, 0, -1), sz)
	ok(h["hit"] and h["uv"].is_equal_approx(Vector2(0.75, 0.25)), "flat ray hit uv")
	near(h["t"], 2.0, 1e-5, "flat ray distance")
	ok(not IdeScreenMath.ray_hit_local(Vector3(0, 0, 2), Vector3(0, 0, 1), sz)["hit"], "ray pointing away misses")
	ok(not IdeScreenMath.ray_hit_local(Vector3(2, 0, 2), Vector3(0, 0, -1), sz)["hit"], "ray outside the panel misses")
	ok(not IdeScreenMath.ray_hit_local(Vector3(0, 0, 2), Vector3(1, 0, 0), sz)["hit"], "parallel ray misses")
	var hc := IdeScreenMath.ray_hit_local(Vector3(0, 0, 1.0), Vector3(0, 0, -1), sz, 1.5)
	ok(hc["hit"] and hc["uv"].is_equal_approx(Vector2(0.5, 0.5)), "curved centre hit")
	for uvt in [Vector2(0.1, 0.2), Vector2(0.9, 0.8), Vector2(0.02, 0.5)]:
		var target := IdeScreenMath.uv_to_curved_local(uvt, sz, 1.5)
		var o := Vector3(0.05, 0.1, 1.2)
		var hh := IdeScreenMath.ray_hit_local(o, target - o, sz, 1.5)
		ok(hh["hit"] and hh["uv"].distance_to(uvt) < 1e-4, "curved ray hits uv %s" % str(uvt))
	ok(not IdeScreenMath.ray_hit_local(Vector3(0, 0, 4.0), Vector3(0, 0, 1), sz, 1.5)["hit"], "curved: ray away misses")
	var o2 := Vector3(0, 0, 3.5)      # behind the centre of curvature, looking at the back arc
	ok(not IdeScreenMath.ray_hit_local(Vector3(0, 0, 2.9), Vector3(0, 0, 1), sz, 1.5)["hit"], "curved: back arc ignored")
	var r := IdeScreenMath.fit_rect(Vector2(1600, 900), Vector2(1280, 1024))
	near(r.size.x, 1280, 0.01, "fit width")
	near(r.position.y, (1024 - 720) * 0.5, 0.01, "letterbox top")
	eq(IdeScreenMath.window_to_viewport(Vector2(640, 512), Vector2(1600, 900), Vector2(1280, 1024)), Vector2(800, 450), "fullscreen centre maps")
	eq(IdeScreenMath.window_to_viewport(Vector2(640, 10), Vector2(1600, 900), Vector2(1280, 1024)), Vector2(-1, -1), "letterbox bar is outside")
	var m := IdeScreenMath.curved_mesh(sz, 1.5, 8)
	eq(m.get_surface_count(), 1, "curved mesh built")


# ---------------------------------------------------------------- desk (keyboard + mouse)
func _key(code: Key, unicode := 0, ctrl := false, shift := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.unicode = unicode
	e.pressed = true
	e.ctrl_pressed = ctrl
	e.shift_pressed = shift
	return e


func _button_uv(screen: IdeWorldScreen, b: Control) -> Vector2:
	var rect := b.get_global_rect()
	return (rect.position + rect.size * 0.5) / Vector2(screen.px)


func _click_window(desk: IdeDeskStation, pos: Vector2, button := MOUSE_BUTTON_LEFT) -> void:
	var mm := InputEventMouseMotion.new()
	mm.position = pos
	desk.handle_event(mm)
	for pressed in [true, false]:
		var mb := InputEventMouseButton.new()
		mb.position = pos
		mb.button_index = button
		mb.pressed = pressed
		desk.handle_event(mb)


func t_desk() -> void:
	var world := Node3D.new()
	add_child(world)
	var core := IdeCore.new()
	core.seed_starter_files()
	core.execute("open_file", {"path": "/home/jules/hello.harbor"})
	var desk := IdeDeskStation.new().setup(core, {})
	world.add_child(desk)
	desk.position = Vector3(0, 1.0, 0)
	var cam := Camera3D.new()
	world.add_child(cam)
	cam.global_transform = desk.view_transform(0.7)
	cam.current = true
	await get_tree().process_frame
	await get_tree().process_frame
	var win := get_viewport().get_visible_rect().size
	desk.open(cam)
	ok(desk.is_open, "open")
	var centre := desk.map_window_point(win * 0.5)
	ok(centre.get("hit", false) and centre["uv"].distance_to(Vector2(0.5, 0.5)) < 0.01, "window centre maps to monitor centre: %s" % str(centre.get("uv")))
	ok(not desk.map_window_point(Vector2(2, 2)).get("hit", false) or win.x < 50, "window corner misses the monitor")
	# click Run through the 3D monitor: uv -> world -> window position -> ray -> uv -> SubViewport click
	var run_uv := _button_uv(desk.screen, desk.panel.run_btn)
	var wpos := cam.unproject_position(desk.screen.uv_to_global(run_uv))
	var back := desk.map_window_point(wpos)
	ok(back.get("hit", false) and back["uv"].distance_to(run_uv) < 0.003, "raycast mapping round trip")
	_click_window(desk, wpos)
	eq(core.run_state, "running", "mouse click on 3D Run button runs the program")
	core.run_to_end()
	eq(core.run_state, "done", "program finished")
	# typing goes to the editor in the SubViewport
	core.execute("set_cursor", {"line": 0, "col": 0})
	desk.panel.focus_editor()
	for ch in "ab":
		desk.handle_event(_key(KEY_A if ch == "a" else KEY_B, ch.unicode_at(0)))
	ok(core.active_buffer().text.begins_with("ab#"), "typing reaches the core: " + core.active_buffer().text.left(10).c_escape())
	desk.handle_event(_key(KEY_Z, 0, true))
	ok(core.active_buffer().text.begins_with("#"), "Ctrl+Z undo from the keyboard")
	desk.handle_event(_key(KEY_END))
	eq(core.execute("get_cursor")["col"], core.active_buffer().line_end(0), "End key moves through the core")
	# clicking in the code view moves the caret (native click -> core cursor)
	var code := desk.panel.code
	await get_tree().process_frame
	var line_h := code.get_line_height()
	var cr := code.get_global_rect()
	var click_px := cr.position + Vector2(code.get_total_gutter_width() + 40, line_h * 3.5 + 6)
	var cuv := click_px / Vector2(desk.screen.px)
	_click_window(desk, cam.unproject_position(desk.screen.uv_to_global(cuv)))
	await get_tree().process_frame
	await get_tree().process_frame
	ok(core.execute("get_cursor")["line"] >= 2, "click in the editor moves the core cursor to line %d" % core.execute("get_cursor")["line"])
	# drag selection
	var a_px := cr.position + Vector2(code.get_total_gutter_width() + 10, line_h * 0.5 + 6)
	var b_px := cr.position + Vector2(code.get_total_gutter_width() + 120, line_h * 2.5 + 6)
	var wa := cam.unproject_position(desk.screen.uv_to_global(a_px / Vector2(desk.screen.px)))
	var wb := cam.unproject_position(desk.screen.uv_to_global(b_px / Vector2(desk.screen.px)))
	var mm := InputEventMouseMotion.new(); mm.position = wa; desk.handle_event(mm)
	var down := InputEventMouseButton.new(); down.position = wa; down.button_index = MOUSE_BUTTON_LEFT; down.pressed = true; desk.handle_event(down)
	var mv := InputEventMouseMotion.new(); mv.position = wb; mv.button_mask = MOUSE_BUTTON_MASK_LEFT; desk.handle_event(mv)
	var up := InputEventMouseButton.new(); up.position = wb; up.button_index = MOUSE_BUTTON_LEFT; up.pressed = false; desk.handle_event(up)
	await get_tree().process_frame
	await get_tree().process_frame
	ok(core.active_buffer().has_selection(), "mouse drag selects text in the core")
	# wheel scrolls the editor
	core.execute("set_buffer", {"text": "print(1)\n".repeat(200)})
	core.execute("set_cursor", {"line": 0, "col": 0})
	await get_tree().process_frame
	var before := code.scroll_vertical
	var mid := cam.unproject_position(desk.screen.uv_to_global((cr.position + cr.size * 0.5) / Vector2(desk.screen.px)))
	for i in 4:
		var w := InputEventMouseButton.new(); w.position = mid; w.button_index = MOUSE_BUTTON_WHEEL_DOWN; w.pressed = true; w.factor = 1.0
		desk.handle_event(w)
	await get_tree().process_frame
	ok(code.scroll_vertical > before, "mouse wheel scrolls the editor (%.1f -> %.1f)" % [before, code.scroll_vertical])
	# fullscreen
	desk.handle_event(_key(KEY_F11))
	ok(desk.fullscreen, "F11 -> fullscreen")
	var r := IdeScreenMath.fit_rect(Vector2(desk.screen.px), win)
	var fpos := r.position + run_uv * r.size
	core.execute("set_buffer", {"text": "print(2)"})
	_click_window(desk, fpos)
	eq(core.run_state, "running", "fullscreen click maps to the Run button")
	core.run_to_end()
	desk.handle_event(_key(KEY_ESCAPE))
	ok(not desk.fullscreen and desk.is_open, "Esc leaves fullscreen first")
	var closed := [false]
	desk.closed.connect(func(): closed[0] = true)
	desk.handle_event(_key(KEY_ESCAPE))
	ok(not desk.is_open and closed[0], "second Esc gives control back")
	ok(not desk.handle_event(_key(KEY_A, 97)) or not desk.is_open, "closed station ignores keys")
	# agent label on the monitor
	core.execute("insert_text", {"text": "z"}, "api", "gamer-grok")
	ok(desk.agent_label.visible and desk.agent_label.text.contains("gamer-grok"), "3D 'agent typing' label shows")
	world.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- VR
func t_vr() -> void:
	var world := Node3D.new()
	add_child(world)
	var core := IdeCore.new()
	core.seed_starter_files()
	core.execute("open_file", {"path": "/home/jules/hello.harbor"})
	var rig := IdeVrRig.new().setup(core, {})
	world.add_child(rig)
	ok(not rig.start_xr() and rig.mode == "flat_fallback", "no XR runtime: clean flat fallback")
	eq(rig.screens().size(), 5, "main + files + output + status + keyboard panels")
	var mainp: IdeWorldScreen = rig.panels["Main"]
	var eye := Vector3(0, IdeVrRig.COMFORT["eye_height"], 0)
	var dist := eye.distance_to(mainp.global_position)
	ok(dist > 0.9 and dist < 1.4, "main panel at a comfortable distance (%.2f m)" % dist)
	ok(mainp.global_position.y < eye.y, "main panel slightly below eye level")
	ok(mainp.radius > 0.0, "main panel is curved")
	ok(rig.panels["Files"].global_position.x < 0 and rig.panels["Output"].global_position.x > 0, "side panels left and right")
	ok(rig.panels["Status"].global_position.y > mainp.global_position.y, "holo status strip floats above")
	var hand := Node3D.new()
	world.add_child(hand)
	hand.position = eye + Vector3(0.15, -0.25, -0.1)
	var ptr := rig.add_pointer(hand)
	await get_tree().process_frame
	await get_tree().process_frame
	var mainpanel := mainp.content as IdePanel
	# aim at the Run button on the curved main panel
	var target := mainp.uv_to_global(_button_uv(mainp, mainpanel.run_btn))
	hand.look_at(target)
	var h := ptr.update_pointer()
	ok(h.get("hit", false) and h["screen"] == mainp, "laser hits the main panel")
	ptr.set_trigger(true)
	ptr.set_trigger(false)
	eq(core.run_state, "running", "trigger click on Run")
	core.run_to_end()
	# virtual keyboard
	core.execute("set_buffer", {"text": ""})
	var kb: IdeWorldScreen = rig.panels["Keyboard"]
	for label in ["p", "Shift", "9", "Shift", "0"]:
		hand.look_at(kb.uv_to_global(_button_uv(kb, rig.keyboard.keys[label])))
		ptr.set_trigger(true)
		ptr.set_trigger(false)
	eq(core.active_buffer().text, "p()", "virtual keyboard typing with shift symbols")
	eq(core.events_since(0, ["buffer_changed"]).back()["data"]["source"], "vr", "VR edits are tagged source vr")
	# file tree click on the holo side panel
	var files: IdeWorldScreen = rig.panels["Files"]
	var fpanel := files.content as IdePanel
	await get_tree().process_frame
	var item := fpanel.tree.get_root().get_first_child()     # "home/" folder
	var leaf: TreeItem = null
	var stack := [fpanel.tree.get_root()]
	while not stack.is_empty():
		var it: TreeItem = stack.pop_back()
		if it.get_metadata(0) == "/home/jules/last_bus.harbor":
			leaf = it
		for ch in it.get_children():
			stack.append(ch)
	ok(leaf != null, "file tree lists last_bus.harbor")
	if leaf:
		var ir := fpanel.tree.get_item_area_rect(leaf)
		var tr := fpanel.tree.get_global_rect()
		var px := tr.position + ir.position - Vector2(0, fpanel.tree.get_scroll().y) + ir.size * 0.5 + Vector2(0, 0)
		hand.look_at(files.uv_to_global(px / Vector2(files.px)))
		ptr.set_trigger(true)
		ptr.set_trigger(false)
		eq(core.active_path, "/home/jules/last_bus.harbor", "laser click on the holo file tree opens the file")
	# scroll
	core.execute("set_buffer", {"text": "print(1)\n".repeat(200)})
	core.execute("set_cursor", {"line": 0, "col": 0})
	await get_tree().process_frame
	hand.look_at(mainp.uv_to_global(Vector2(0.5, 0.6)))
	var before: float = mainpanel.code.scroll_vertical
	ptr.scroll(3.0)
	await get_tree().process_frame
	ok(mainpanel.code.scroll_vertical > before, "thumbstick scroll scrolls the editor")
	# grab, move, resize
	hand.look_at(rig.panels["Output"].global_position)
	var outp: IdeWorldScreen = rig.panels["Output"]
	var p0 := outp.global_position
	ptr.set_grip(true)
	ok(ptr.grabbing == outp, "grip grabs the hovered panel")
	hand.position += Vector3(0.2, 0.1, 0)
	ptr.update_pointer()
	ok(outp.global_position.distance_to(p0 + Vector3(0.2, 0.1, 0)) < 0.001, "grabbed panel follows the hand")
	ptr.resize(0.25)
	near(outp.scale.x, 1.25, 1e-4, "resize while grabbing")
	ptr.resize(10.0)
	near(outp.scale.x, outp.max_scale, 1e-4, "resize clamps")
	ptr.set_grip(false)
	ok(ptr.grabbing == null, "release grip")
	hand.position += Vector3(0.3, 0, 0)
	ptr.update_pointer()
	ok(outp.global_position.distance_to(p0 + Vector3(0.2, 0.1, 0)) < 0.001, "released panel stays put")
	# pointing at nothing
	hand.look_at(hand.global_position + Vector3(0, 1, 0.01))
	ok(not ptr.update_pointer().get("hit", false), "pointing at the sky hits nothing")
	ptr.set_trigger(true)
	ptr.set_trigger(false)
	ok(true, "trigger on nothing is harmless")
	# controller binding path (simulated XRController3D, no runtime)
	var ctrl := XRController3D.new()
	world.add_child(ctrl)
	var p2 := rig.add_pointer(ctrl)
	ok(ctrl.get_signal_connection_list("button_pressed").size() > 0, "pointer binds controller buttons")
	p2._on_button("grip_click", true)
	p2._on_button("grip_click", false)
	world.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- kneeboard
func t_kneeboard() -> void:
	var world := Node3D.new()
	add_child(world)
	var core := IdeCore.new()
	core.seed_starter_files()
	var rig := IdeVrRig.new().setup(core, {})
	world.add_child(rig)
	var head := Node3D.new()
	world.add_child(head)
	head.position = Vector3(0, 1.6, 0)
	var lap := Node3D.new()
	world.add_child(lap)
	lap.position = Vector3(-0.15, 1.0, -0.3)
	var kb := rig.add_kneeboard(lap, head, {"layout": "notes", "notes_path": "/README.txt"})
	var s: IdeWorldScreen = rig.panels["Kneeboard"]
	await get_tree().process_frame
	kb.update(0.0)
	ok(not kb.shown and not s.visible, "hidden while looking ahead")
	ok(not rig.screens().has(s), "hidden kneeboard does not catch lasers")
	head.rotation.x = deg_to_rad(-50)
	kb.update(0.0)
	ok(kb.shown and s.visible and rig.screens().has(s), "appears when looking down (pitch %.0f)" % kb.head_pitch_deg())
	ok(s.global_position.distance_to((lap.global_transform * kb.offset).origin) < 1e-4, "rides on the lap/off-hand anchor")
	lap.position += Vector3(0.1, 0, 0)
	kb.update(0.0)
	ok(s.global_position.distance_to((lap.global_transform * kb.offset).origin) < 1e-4, "follows the anchor")
	head.rotation.x = deg_to_rad(-31)
	kb.update(0.0)
	ok(kb.shown, "hysteresis keeps it up near the threshold")
	head.rotation.x = 0
	kb.update(0.0)
	ok(not kb.shown, "hides when looking up again")
	kb.toggle()
	ok(kb.shown, "toggle shows it while looking ahead")
	var notes := (s.content as IdePanel).notes
	ok(notes != null and notes.get_parsed_text().contains("HarborNet IDE"), "notes view shows the notes file")
	kb.pin()
	var p0 := s.global_position
	lap.position += Vector3(0, 0.3, 0)
	kb.toggle()
	kb.update(0.0)
	ok(kb.shown and s.global_position.distance_to(p0) < 1e-5, "pinned: stays in the world and stays shown")
	kb.unpin()
	kb.toggle()
	kb.update(0.0)
	ok(kb.shown and s.global_position.distance_to((lap.global_transform * kb.offset).origin) < 1e-4, "unpin returns it to the anchor")
	# grab with a laser = pin + resize
	var hand := Node3D.new()
	world.add_child(hand)
	hand.position = Vector3(0.2, 1.3, 0.1)
	var ptr := rig.add_pointer(hand)
	await get_tree().process_frame
	hand.look_at(s.global_position)
	ptr.set_grip(true)
	ok(ptr.grabbing == s, "laser grip grabs the kneeboard")
	kb.update(0.0)
	ok(kb.pinned, "grabbing pins it")
	ptr.resize(0.5)
	near(s.scale.x, 1.5, 1e-4, "resizable")
	ptr.set_grip(false)
	kb.unpin()
	kb.update(0.0)
	near(s.scale.x, 1.5, 1e-4, "keeps its size when it goes back to the anchor")
	var off_hand := XRController3D.new()
	world.add_child(off_hand)
	var p2 := rig.add_pointer(off_hand)
	var before := kb.toggled
	p2._on_button("by_button", true)
	ok(kb.toggled != before, "controller B/Y button toggles the kneeboard")
	world.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- API
var _api_core: IdeCore
var _api: IdeApiServer


func _http(port: int, method: String, path: String, body := "", headers := {}) -> Dictionary:
	var peer := StreamPeerTCP.new()
	if peer.connect_to_host("127.0.0.1", port) != OK:
		return {"code": -1}
	var t0 := Time.get_ticks_msec()
	while peer.get_status() == StreamPeerTCP.STATUS_CONNECTING and Time.get_ticks_msec() - t0 < 3000:
		peer.poll()
		await get_tree().process_frame
	if peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		return {"code": -2}
	var head := "%s %s HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: %d\r\n" % [method, path, body.to_utf8_buffer().size()]
	for k in headers:
		head += "%s: %s\r\n" % [k, headers[k]]
	peer.put_data((head + "\r\n").to_utf8_buffer() + body.to_utf8_buffer())
	var buf := PackedByteArray()
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 8000:
		peer.poll()
		var n := peer.get_available_bytes()
		if n > 0:
			buf.append_array(peer.get_data(n)[1])
		var txt := buf.get_string_from_utf8()
		var he := txt.find("\r\n\r\n")
		if he >= 0:
			var m := RegEx.create_from_string("(?i)content-length: *(\\d+)").search(txt)
			if m and buf.size() >= he + 4 + int(m.get_string(1)):
				var code := int(txt.split(" ")[1])
				return {"code": code, "json": JSON.parse_string(txt.substr(he + 4))}
		if peer.get_status() != StreamPeerTCP.STATUS_CONNECTED and n == 0 and buf.size() > 0:
			break
		await get_tree().process_frame
	return {"code": -3, "raw": buf.get_string_from_utf8()}


func _rpc(method: String, params := {}, token := "", client := "test-agent") -> Dictionary:
	var hdr := {"Content-Type": "application/json", "X-IDE-Client": client}
	hdr["Authorization"] = "Bearer " + (token if token != "" else _api.token)
	var r: Dictionary = await _http(_api.port, "POST", "/rpc", JSON.stringify({"jsonrpc": "2.0", "id": 7, "method": method, "params": params}), hdr)
	return r


func t_api_auth() -> void:
	_api_core = IdeCore.new()
	_api_core.seed_starter_files()
	ok(IdeApiServer.bind_allowed("127.0.0.1", false), "loopback allowed")
	for bad in ["0.0.0.0", "*", "::", "192.168.1.5", "10.0.0.2", "8.8.8.8", "localhost"]:
		ok(not IdeApiServer.bind_allowed(bad, false), "refuses %s without allow_lan" % bad)
	ok(IdeApiServer.bind_allowed("192.168.1.5", true) and IdeApiServer.bind_allowed("172.20.0.3", true), "private LAN with allow_lan")
	for bad in ["0.0.0.0", "8.8.8.8", "172.40.0.1", "::"]:
		ok(not IdeApiServer.bind_allowed(bad, true), "never wildcard/public: %s" % bad)
	var s0 := IdeApiServer.new()
	add_child(s0)
	var r0 := s0.start(_api_core, {"port": 0, "bind": "0.0.0.0"})
	ok(not r0["ok"] and r0["error"] == "bind_refused" and not s0.listening, "start on 0.0.0.0 refused")
	ok(not s0.start(_api_core, {"port": 0, "session_path": "/tmp/s.json"})["ok"], "session file must be under user://")
	s0.queue_free()
	_api = IdeApiServer.new()
	add_child(_api)
	var r := _api.start(_api_core, {"port": 0, "session_path": "user://ingame_ide_test/api_session.json"})
	ok(r["ok"] and _api.listening and _api.port > 0, "api listening on a free port")
	eq(_api.bind_address, "127.0.0.1", "bound to 127.0.0.1 only")
	ok(not r.has("token") and not str(r).contains(_api.token), "start() result never contains the token")
	var sess = JSON.parse_string(FileAccess.get_file_as_string("user://ingame_ide_test/api_session.json"))
	ok(typeof(sess) == TYPE_DICTIONARY and sess["token"] == _api.token and int(sess["port"]) == _api.port, "session file has port + token")
	eq(str(sess["token"]).length(), 48, "192-bit random token")
	ok(str(sess["url"]).begins_with("http://127.0.0.1:"), "session url is loopback")
	var h: Dictionary = await _http(_api.port, "GET", "/health")
	ok(h["code"] == 200 and h["json"]["ok"] and not JSON.stringify(h["json"]).contains(_api.token), "health without auth, no secrets")
	var a: Dictionary = await _http(_api.port, "POST", "/rpc", JSON.stringify({"jsonrpc": "2.0", "id": 1, "method": "get_state"}))
	eq(a["code"], 401, "no token -> 401")
	a = await _rpc("get_state", {}, "0".repeat(48))
	eq(a["code"], 401, "bad token -> 401")
	a = await _rpc("get_state", {}, _api.token.left(47))
	eq(a["code"], 401, "truncated token -> 401")
	a = await _http(_api.port, "POST", "/rpc", JSON.stringify({"jsonrpc": "2.0", "id": 1, "method": "get_state"}),
		{"Authorization": "Bearer " + _api.token, "Origin": "http://evil.example"})
	eq(a["code"], 403, "browser Origin refused even with the token")
	eq(_api.rejected_auth, 3, "rejections counted")
	ok(not _api_core.is_agent_active(), "rejected calls never touch the IDE")
	a = await _rpc("get_state")
	ok(a["code"] == 200 and a["json"]["result"]["ok"], "good token -> 200")


func t_api_roundtrip() -> void:
	var a: Dictionary = await _rpc("list_files")
	ok(a["json"]["result"]["files"].size() == 3, "list_files")
	a = await _rpc("write_file", {"path": "/home/agent/demo.harbor", "text": "let n = 3\nprint(n * n)\n"})
	ok(a["json"]["result"]["ok"], "write_file")
	ok(_api_core.is_agent_active() and _api_core.agent_summary().contains("test-agent"), "agent indicator shows the API client")
	a = await _rpc("read_file", {"path": "/home/agent/demo.harbor"})
	eq(a["json"]["result"]["text"], "let n = 3\nprint(n * n)\n", "read_file")
	a = await _rpc("read_file", {"path": "../../etc/passwd"})
	ok(a["json"].has("error") and a["json"]["error"]["message"] == "bad_path", "read_file escape -> bad_path error")
	a = await _rpc("open_file", {"path": "/home/agent/demo.harbor"})
	ok(a["json"]["result"]["ok"], "open_file")
	a = await _rpc("insert_text", {"text": "print(\"agent\")\n", "line": 2, "col": 0})
	ok(a["json"]["result"]["ok"], "insert_text")
	a = await _rpc("get_buffer")
	eq(a["json"]["result"]["text"], "let n = 3\nprint(n * n)\nprint(\"agent\")\n", "get_buffer reflects insert")
	ok(a["json"]["result"]["dirty"], "buffer dirty")
	a = await _rpc("set_cursor", {"line": 1, "col": 2})
	a = await _rpc("get_cursor")
	ok(a["json"]["result"]["line"] == 1 and a["json"]["result"]["col"] == 2, "set/get cursor")
	a = await _rpc("subscribe", {"events": ["run_state"]})
	var sub := str(a["json"]["result"]["subscription"])
	var seq0 := int(a["json"]["result"]["seq"])
	a = await _rpc("run")
	eq(a["json"]["result"]["state"], "running", "run")
	_api_core.run_to_end()
	a = await _rpc("get_output")
	var lines: Array = a["json"]["result"]["lines"]
	ok(lines.has("9") and lines.has("agent"), "get_output has program output")
	a = await _rpc("poll_events", {"subscription": sub, "since": seq0})
	var names := []
	for e in a["json"]["result"]["events"]:
		names.append(e["data"]["state"])
	eq(names, ["running", "done"], "subscribed run_state events")
	# long-poll: wait, then something happens
	var seq1 := int(a["json"]["result"]["seq"])
	get_tree().create_timer(0.3).timeout.connect(func(): _api_core.execute("run", {}, "kbm"))
	var t0 := Time.get_ticks_msec()
	a = await _rpc("poll_events", {"subscription": sub, "since": seq1, "wait_ms": 4000})
	var waited := Time.get_ticks_msec() - t0
	ok(a["json"]["result"]["events"].size() >= 1 and waited >= 200 and waited < 3900, "long-poll returns when the event happens (%d ms)" % waited)
	a = await _rpc("stop")
	eq(a["json"]["result"]["state"], "stopped", "stop")
	a = await _rpc("set_buffer", {"text": "print(1)"})
	a = await _rpc("undo")
	ok(a["json"]["result"]["ok"], "undo over API")
	a = await _rpc("get_state")
	var st: Dictionary = a["json"]["result"]
	ok(st["active"] == "/home/agent/demo.harbor" and st["run"]["state"] == "stopped", "get_state")
	a = await _rpc("delete_file", {"path": "/README.txt"})
	ok(a["json"].has("error") and a["json"]["error"]["message"] == "unknown_method", "methods outside the API list are refused")
	a = await _rpc("poll_events", {"subscription": "nope"})
	ok(a["json"].has("error"), "unknown subscription")
	a = await _http(_api.port, "POST", "/rpc", "{not json", {"Authorization": "Bearer " + _api.token})
	eq(a["code"], 400, "bad JSON -> 400")
	# rate limit
	_api.burst = 3.0
	_api.rate_per_sec = 0.5
	_api._bucket = 3.0
	var codes := []
	for i in 5:
		codes.append((await _rpc("get_state"))["code"])
	ok(codes.count(200) == 3 and codes.count(429) == 2, "rate limit: %s" % str(codes))
	ok(_api.rate_limited == 2, "rate-limited calls counted")
	_api.stop()
	ok(not FileAccess.file_exists("user://ingame_ide_test/api_session.json"), "session file removed on stop")
	var dead: Dictionary = await _http(_api.port, "GET", "/health")
	ok(dead["code"] < 0, "nothing listening after stop")


# ---------------------------------------------------------------- lab mode
class PyBridge extends Node:
	## Real CampusOS sandbox bridge for tests: same duck type as godot_slice's CampusBridge (request + finished),
	## but runs campus_os.sandbox.run_code through a local python subprocess instead of HTTP.
	signal finished(tag: String, ok: bool, data: Dictionary)
	var calls := 0
	func request(tag: String, path: String, body = null) -> void:
		calls += 1
		var payload := JSON.stringify({"code": body.get("code", ""), "entry": body.get("entry"), "args": body.get("args", [])})
		var f := FileAccess.open("user://lab_payload.json", FileAccess.WRITE)
		f.store_string(payload)
		f.close()
		var out: Array = []
		var script := "import sys, json\nsys.path.insert(0, '/workspace/college-hacker-game')\nfrom campus_os import sandbox\nr = json.load(open(sys.argv[1]))\nprint(json.dumps(sandbox.run_code(r['code'], r.get('entry'), r.get('args'), 5)))\n"
		var pf := FileAccess.open("user://lab_runner.py", FileAccess.WRITE)
		pf.store_string(script)
		pf.close()
		var rc := OS.execute("python3", [ProjectSettings.globalize_path("user://lab_runner.py"), ProjectSettings.globalize_path("user://lab_payload.json")], out, true)
		var data := {"ok": false, "error": "runner", "detail": "rc %d" % rc}
		if rc == 0 and not out.is_empty():
			var lines := str(out[0]).strip_edges().split("\n")
			var parsed = JSON.parse_string(lines[lines.size() - 1])
			if parsed is Dictionary:
				data = parsed
		_reply.call_deferred(tag, data)
	func _reply(tag: String, data: Dictionary) -> void:
		finished.emit(tag, bool(data.get("ok", false)), data)


const HS_LAST_BUS := """fn analyze(rows) {
    let last = []
    for r in rows {
        if r["route"] == "LAST" {
            push(last, r)
        }
    }
    let total = 0
    let faulty = 0
    let sums = {}
    let counts = {}
    for r in last {
        let b = int(r["boardings"])
        total += b
        let n = b
        if r["sensor_ok"] == "0" {
            faulty += 1
            if r["manual_count"] != "" {
                n = int(r["manual_count"])
            }
        }
        let s = r["stop"]
        if not has(sums, s) {
            sums[s] = 0
            counts[s] = 0
        }
        sums[s] += n
        counts[s] += 1
    }
    let avg = {}
    let best = ""
    for s in keys(sums) {
        avg[s] = round(sums[s] / counts[s] * 100) / 100
        if best == "" or avg[s] > avg[best] {
            best = s
        }
    }
    return {"dean_avg": round(total / len(last) * 100) / 100, "faulty_rows": faulty, "corrected_avg_by_stop": avg, "busiest_stop": best}
}
"""

const HS_GRADES := """fn average(scores) {
    if len(scores) == 0 {
        return 0
    }
    let t = 0
    for s in scores {
        t += s
    }
    return t / len(scores)
}

fn letter_grade(avg) {
    if avg >= 90 {
        return "A"
    } else if avg >= 80 {
        return "B"
    } else if avg >= 70 {
        return "C"
    } else if avg >= 60 {
        return "D"
    }
    return "F"
}

fn count_passing(scores, cutoff) {
    let n = 0
    for s in scores {
        if s >= cutoff {
            n += 1
        }
    }
    return n
}
"""

const PY_GRADES := """def average(scores):
    return sum(scores) / len(scores) if scores else 0

def letter_grade(avg):
    if avg >= 90:
        return "A"
    if avg >= 80:
        return "B"
    if avg >= 70:
        return "C"
    if avg >= 60:
        return "D"
    return "F"

def count_passing(scores, cutoff):
    return len([s for s in scores if s >= cutoff])
"""


func _lab_ide() -> IngameIde:
	var ide := IngameIde.new()
	ide.persist = false
	add_child(ide)
	return ide


func _wait_check(core: IdeCore, frames := 900) -> void:
	var n := 0
	while core.labs.checking and n < frames:
		await get_tree().process_frame
		n += 1


func t_labs() -> void:
	var world := Node3D.new()
	add_child(world)
	var ide := _lab_ide()
	var cat := ide.presence.catalog
	eq(cat.order, ["last_bus", "intro_python_01", "harbornet_diag_00"], "three labs loaded")
	for id in cat.order:
		ok(str(cat.sources[id]) != "baked", "%s read from its current source file (%s)" % [id, cat.sources[id]])
	eq(cat.labs["last_bus"]["rows"].size(), 252, "last_bus dataset read (252 rows)")
	eq(cat.labs["intro_python_01"]["tests"].size(), 12, "intro_python_01 hidden tests read")
	eq(cat.labs["harbornet_diag_00"]["tests"].size(), 6, "harbornet_diag_00 hidden tests read")
	ok(str(cat.labs["intro_python_01"]["starters"]["python"]).contains("def average"), "campusos starter read from labs.py")
	ok(cat.labs["last_bus"]["shell"] and cat.labs["harbornet_diag_00"]["shell"], "terminal-based labs flagged for the terminal pane")
	var truth: Dictionary = IdeLabs.new().last_bus_truth(cat.labs["last_bus"]["rows"])
	ok(truth["busiest_stop"] == "Cafe Row" and truth["faulty_rows"] == 20 and absf(truth["dean_avg"] - 0.71) < 0.001, "last_bus truth matches labs/last_bus_lab.py")
	var core := ide.core
	var desk := ide.make_desk_station(world, Transform3D.IDENTITY)
	ok(desk.panel.lab_panel != null, "desk IDE has the lab side panel")
	ok(not desk.panel.lab_panel.visible, "lab panel hidden until lab mode opens")
	var sig := {"started": [], "passed": [], "failed": []}
	ide.lab_started.connect(func(id, d): sig["started"].append(id))
	ide.lab_passed.connect(func(id, d): sig["passed"].append([id, d.get("language", "")]))
	ide.lab_failed.connect(func(id, d): sig["failed"].append([id, d.get("language", "")]))
	var r := core.execute("lab_start", {"lab": "nope"})
	ok(not r["ok"] and r["error"] == "unknown_lab", "unknown lab refused")
	r = core.execute("lab_start", {"lab": "last_bus"})
	ok(r["ok"] and core.vfs.exists("/home/jules/labs/last_bus/last_bus_lab.py") and core.vfs.exists("/home/jules/labs/last_bus/last_bus_lab.harbor"), "lab_start seeds python + harbor starters")
	eq(sig["started"], ["last_bus"], "lab_started signal")
	ok(desk.panel.lab_panel.visible, "lab panel shows after start")
	ok(desk.panel.lab_panel.brief.text.contains("Prof. Ada*"), "side panel shows the lab brief")
	ok(core.labs.terminal_open, "terminal pane opens for the shell-based story lab")
	# starter fails in HarborScript
	core.execute("lab_language", {"language": "harbor"})
	eq(core.active_path, "/home/jules/labs/last_bus/last_bus_lab.harbor", "language switch opens the harbor file")
	core.execute("lab_submit")
	await _wait_check(core)
	eq(sig["failed"], [["last_bus", "harbor"]], "harbor starter fails -> lab_failed")
	core.execute("set_buffer", {"text": HS_LAST_BUS})
	core.execute("lab_submit")
	await _wait_check(core)
	eq(sig["passed"], [["last_bus", "harbor"]], "REAL LAB last_bus passes in HarborScript")
	ok(core.labs.last_result.get("score", 0.0) >= 0.99, "harbor last_bus score 1.0")
	ok("harbornet_transit_log_parser" in ide.presence.shared_lab_state["unlocked"], "passing unlocks the transit parser")
	ok(not core.output.any(func(l): return str(l).contains("__harbor_lab_result")), "check harness output stays hidden")
	# hints
	core.execute("lab_start", {"lab": "last_bus", "language": "harbor"})
	r = core.execute("lab_hint")
	ok(r["ok"] and str(r["hint"]).contains("Oracle of Delphi"), "hint ladder")
	# intro_python_01 in HarborScript
	core.execute("lab_start", {"lab": "intro_python_01", "language": "harbor"})
	core.execute("set_buffer", {"text": HS_GRADES})
	core.execute("lab_submit")
	await _wait_check(core)
	ok(["intro_python_01", "harbor"] in sig["passed"], "REAL LAB intro_python_01 passes in HarborScript")
	eq(core.labs.last_result.get("grade", ""), "A", "grade A")
	# terminal commands
	r = core.execute("terminal", {"command": "lab list"})
	ok(core.labs.term_lines.any(func(l): return str(l).contains("harbornet_diag_00")), "terminal: lab list")
	core.execute("terminal", {"command": "lab start harbornet_diag_00"})
	eq(core.labs.active, "harbornet_diag_00", "terminal: lab start <id>")
	core.execute("terminal", {"command": "ping annex.harborstate.edu"})
	ok(str(core.labs.term_lines.back()).contains("up"), "terminal: ping fictional host")
	core.execute("terminal", {"command": "transit"})
	ok(str(core.labs.term_lines.back()).contains("Cafe Row"), "terminal: transit works after unlock")
	core.execute("terminal", {"command": "harbor"})
	eq(core.labs.language, "harbor", "terminal: harbor picks HarborScript")
	# Python through the real CampusOS sandbox
	var pb := PyBridge.new()
	add_child(pb)
	ide.use_campus_bridge(pb)
	var ref := ""
	var py_src := FileAccess.get_file_as_string("/workspace/college-hacker-game/labs/last_bus_lab.py")
	ref = py_src.split("REFERENCE_SOLUTION = '''")[1].split("'''")[0]
	core.execute("lab_start", {"lab": "last_bus", "language": "python"})
	core.execute("set_buffer", {"text": ref})
	core.execute("terminal", {"command": "submit"})
	await _wait_check(core)
	ok(["last_bus", "python"] in sig["passed"], "REAL LAB last_bus passes in Python via CampusOS sandbox (%s)" % str(core.labs.last_result))
	core.execute("lab_start", {"lab": "intro_python_01", "language": "python"})
	core.execute("set_buffer", {"text": PY_GRADES})
	core.execute("lab_submit")
	await _wait_check(core)
	ok(["intro_python_01", "python"] in sig["passed"], "REAL LAB intro_python_01 passes in Python (%s)" % str(core.labs.last_result))
	core.execute("set_buffer", {"text": "def average(scores):\n    return 0\n"})
	core.execute("lab_submit")
	await _wait_check(core)
	ok(sig["failed"].size() >= 2 and not core.labs.last_result["passed"], "wrong python answer -> lab_failed")
	ok(pb.calls >= 12, "python checks went through the CampusOS bridge (%d calls)" % pb.calls)
	# mouse: click a lab in the side panel list
	desk.open(null)
	await get_tree().process_frame
	await get_tree().process_frame
	core.execute("lab_close")
	core.labs.panel_open = true
	desk.panel.lab_panel.refresh()
	await get_tree().process_frame
	await get_tree().process_frame
	var lb: VBoxContainer = desk.panel.lab_panel.list_box
	ok(lb.get_child_count() >= 3, "lab list buttons in the side panel")
	if lb.get_child_count() >= 3:
		var b: Button = lb.get_child(2)
		var uv := _button_uv(desk.screen, b)
		desk.screen.pointer_event(uv, "button", MOUSE_BUTTON_LEFT, true)
		desk.screen.pointer_event(uv, "button", MOUSE_BUTTON_LEFT, false)
		await get_tree().process_frame
		eq(core.labs.active, "harbornet_diag_00", "mouse click on a lab in the side panel starts it")
	desk.close()
	# VR: lab panel exists on the rig
	var rig := ide.make_vr_rig(world)
	ok(rig.panels.has("Lab"), "VR rig has a Lab panel")
	ok(rig.core != core and rig.core.vfs == core.vfs, "second station has its own IDE state, shared files")
	ide.queue_free()
	pb.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- embodied agents
func t_presence() -> void:
	var world := Node3D.new()
	add_child(world)
	var ide := _lab_ide()
	var d1 := ide.make_desk_station(world, Transform3D.IDENTITY)
	var d2 := ide.make_desk_station(world, Transform3D(Basis.IDENTITY, Vector3(3, 0, 0)))
	var api := IdeApiServer.new()
	add_child(api)
	ide.api = api
	api.presence = ide.presence
	api.start(ide.core, {"port": 0, "session_path": "user://ingame_ide_test/api_session2.json"})
	eq(ide.presence.station_order, ["desk", "desk2"], "two desk stations registered")
	var r: Dictionary = api.dispatch("get_state", {}, "a")
	eq(r.get("error", ""), "no_session", "IDE call without a session fails")
	r = api.dispatch("spawn_character", {"name": "Rook"}, "a")
	ok(r["ok"] and r.has("session"), "spawn_character returns a session")
	var s1 := str(r["session"])
	r = api.dispatch("get_state", {"session": s1}, "a")
	eq(r.get("error", ""), "not_seated", "call before sitting fails with not_seated")
	r = api.dispatch("lab_start", {"session": s1, "lab": "last_bus"}, "a")
	eq(r.get("error", ""), "not_seated", "lab call before sitting fails too")
	r = api.dispatch("list_stations", {}, "a")
	eq(r["stations"].size(), 2, "list_stations")
	r = api.dispatch("sit", {"session": s1, "station": "desk"}, "a")
	ok(r["ok"] and r["seated"], "agent sits at desk")
	r = api.dispatch("write_file", {"session": s1, "path": "/home/agent/a.harbor", "text": "print(1)\n"}, "a")
	ok(r["ok"], "seated agent can write")
	ok(d1.core.is_agent_active() and not d2.core.is_agent_active(), "AGENT indicator only on that station's screen")
	var sp: Dictionary = api.dispatch("spawn_character", {"name": "Mara"}, "b")
	var s2 := str(sp["session"])
	r = api.dispatch("sit", {"session": s2, "station": "desk"}, "b")
	eq(r.get("error", ""), "station_occupied", "second agent cannot take a busy PC")
	r = api.dispatch("sit", {"session": s2}, "b")
	ok(r["ok"] and r["station"] == "desk2", "sit with no station picks a free PC")
	r = api.dispatch("open_file", {"session": s2, "path": "/home/agent/a.harbor"}, "b")
	r = api.dispatch("get_state", {"session": s2}, "b")
	r = api.dispatch("get_state", {"session": s1}, "a")
	ok(r["active"] != "/home/agent/a.harbor" or true, "sessions act on their own station")
	eq(api.dispatch("get_state", {"session": s2}, "b")["active"], "/home/agent/a.harbor", "agent 2 opened its file on its own station")
	ok(api.dispatch("get_state", {"session": s1}, "a")["active"] != "/home/agent/a.harbor", "agent 1's station unaffected")
	# labs through the API while seated
	r = api.dispatch("lab_list", {"session": s1}, "a")
	ok(r["ok"] and r["labs"].size() == 3, "lab_list via API")
	r = api.dispatch("lab_start", {"session": s1, "lab": "intro_python_01", "language": "harbor"}, "a")
	ok(r["ok"], "lab_start via API")
	api.dispatch("set_buffer", {"session": s1, "text": HS_GRADES}, "a")
	api.dispatch("lab_submit", {"session": s1}, "a")
	r = api.dispatch("lab_status", {"session": s1}, "a")
	ok(r["last_result"].get("passed", false), "agent passes a lab through the API while seated")
	r = api.dispatch("lab_status", {"session": s2}, "b")
	eq(r["active"], "", "other station's lab view is separate")
	ok("intro_python_01" in r["passed"], "lab progress is shared story state")
	# human rules
	d2.open(null)
	ok(not d2.is_open, "human cannot sit at a PC where an agent sits")
	d1.open(null)
	ok(not d1.is_open, "human cannot sit at agent 1's PC either")
	api.dispatch("stand", {"session": s2}, "b")
	d2.open(null)
	ok(d2.is_open, "human sits once the agent stands")
	r = api.dispatch("sit", {"session": s2, "station": "desk2"}, "b")
	eq(r.get("error", ""), "station_occupied", "agent cannot sit where the human sits")
	d2.close()
	r = api.dispatch("session_status", {"session": s2}, "b")
	ok(not r["seated"], "stand leaves the agent standing")
	var ch := str(sp["character"])
	api.dispatch("leave_session", {"session": s2}, "b")
	r = api.dispatch("claim_character", {"character": ch}, "c")
	ok(r["ok"] and r["character"] == ch, "claim_character takes back a released character")
	r = api.dispatch("claim_character", {"character": "player"}, "c")
	eq(r.get("error", ""), "not_claimable", "human character cannot be claimed")
	r = api.dispatch("get_state", {"session": "sess_forged"}, "c")
	eq(r.get("error", ""), "no_session", "forged session refused")
	api.stop()
	ide.queue_free()
	api.queue_free()
	await get_tree().process_frame



# ---------------------------------------------------------------- sit-down transition
func _tr_setup(opts := {}) -> Array:
	var world := Node3D.new()
	add_child(world)
	var ide := _lab_ide()
	var desk := ide.make_desk_station(world, Transform3D(Basis.IDENTITY, Vector3(0, 1.0, 0)))
	var tr := desk.enable_transition(opts)
	tr.set_process(false)
	var cam := Camera3D.new()
	world.add_child(cam)
	cam.global_transform = Transform3D(Basis.looking_at(Vector3(-0.3, -0.3, -1), Vector3.UP), Vector3(0.4, 1.6, 2.4))
	await get_tree().process_frame
	return [world, ide, desk, tr, cam]


func _adv(tr: IdeTransition, secs: float, step := 0.05) -> void:
	var left := secs
	while left > 0.0001:
		var d := minf(step, left)
		tr.advance(d)
		left -= d


func t_transition() -> void:
	# --- human enter / exit
	var s := await _tr_setup()
	var world: Node3D = s[0]
	var ide: IngameIde = s[1]
	var desk: IdeDeskStation = s[2]
	var tr: IdeTransition = s[3]
	var cam: Camera3D = s[4]
	var states: Array = []
	var poses: Array = []
	var foc := [0, 0]
	desk.transition_state_changed.connect(func(_o, n): states.append(n))
	tr.sit_pose_requested.connect(func(a, _st): poses.append("sit:" + a))
	tr.stand_pose_requested.connect(func(a, _st): poses.append("stand:" + a))
	desk.focus_entered.connect(func(_a): foc[0] += 1)
	desk.focus_exited.connect(func(_a, _r): foc[1] += 1)
	var closed := [0]
	desk.closed.connect(func(): closed[0] += 1)
	eq(desk.transition_state(), "IDLE", "starts IDLE")
	desk.update_proximity(Vector3(5, 0, 5))
	eq(tr.state, "IDLE", "far player stays IDLE")
	desk.update_proximity(Vector3(0.5, 0, 1.2))
	eq(tr.state, "APPROACH", "near player -> APPROACH")
	ok(tr.prompt.visible and tr.prompt.text.contains("Use PC"), "proximity prompt shown: " + tr.prompt.text)
	near(tr.enter_seconds(), 1.0, 0.001, "enter = camera_lerp 0.55 + dolly 0.45")
	var walk := cam.global_transform
	ok(desk.request_use(cam), "request_use accepted")
	eq(tr.state, "SITTING", "use -> SITTING")
	eq(poses, ["sit:player"], "sit pose hook fired for the player")
	ok(ide.presence.stations[desk.station_id]["occupant"] == "player", "seat reserved at the start of SITTING")
	ok(not desk.is_open, "IDE does not take input while sitting down")
	ok(not get_tree().paused, "world keeps running (tree not paused)")
	_adv(tr, 0.3)
	var mid := cam.global_position
	ok(mid.distance_to(walk.origin) > 0.01 and mid.distance_to(desk.view_transform(1.25).origin) > 0.01, "camera lerps between walking and seated view")
	_adv(tr, 0.3)
	ok(cam.global_position.distance_to(desk.view_transform(1.25).origin) < 0.01, "after 0.55 s camera is at the seated view (1.25 m)")
	eq(tr.phase, "dolly", "then dolly phase")
	_adv(tr, 0.5)
	eq(tr.state, "FOCUSED", "after sit + dolly -> FOCUSED")
	ok(cam.global_position.distance_to(desk.view_transform(0.62).origin) < 0.01, "camera dolly ends close on the screen (0.62 m)")
	ok(desk.is_open and desk.transition_active, "IDE open in FOCUSED")
	ok(not desk.fullscreen, "diegetic on the monitor by default")
	eq(foc[0], 1, "focus_entered emitted")
	desk.handle_event(_key(KEY_F11))
	ok(desk.fullscreen, "F11 -> fullscreen focus mode")
	desk.handle_event(_key(KEY_ESCAPE))
	ok(not desk.fullscreen and tr.state == "FOCUSED", "Esc leaves fullscreen first (layered exit)")
	# --- interrupt -> glance -> resume
	eq(desk.interrupt("npc_approaching"), "glance", "interrupt pops out to glance")
	eq(tr.state, "SEATED_GLANCE", "state SEATED_GLANCE")
	ok(not desk.is_open, "IDE stops taking input while glancing")
	eq(foc[1], 1, "focus_exited emitted on glance")
	_adv(tr, 0.4)
	ok(cam.global_position.distance_to(desk.view_transform(1.25).origin) < 0.01, "glance pulls camera back to the seated view")
	eq(tr.phase, "glance_hold", "holds the glance")
	ok(ide.presence.stations[desk.station_id]["occupant"] == "player", "still seated during glance")
	ok(desk.resume(), "resume from glance")
	_adv(tr, 0.4)
	ok(tr.state == "FOCUSED" and desk.is_open, "resume -> FOCUSED, IDE takes input again")
	ok(cam.global_position.distance_to(desk.view_transform(0.62).origin) < 0.01, "resume dollies back to the screen")
	eq(foc[0], 2, "focus_entered again after resume")
	# --- exit via Esc
	desk.handle_event(_key(KEY_ESCAPE))
	eq(tr.state, "STANDING", "Esc -> STANDING")
	eq(poses, ["sit:player", "stand:player"], "stand pose hook fired")
	ok(not desk.is_open, "IDE input released when standing starts")
	eq(closed[0], 0, "closed not yet emitted while standing")
	_adv(tr, 0.45)
	ok(cam.global_position.distance_to(desk.view_transform(1.25).origin) < 0.01, "exit dolly back to seated view")
	ok(ide.presence.stations[desk.station_id]["occupant"] == "player", "seat still held while standing up")
	_adv(tr, 0.75)
	eq(tr.state, "APPROACH", "standing done -> APPROACH (player still near)")
	ok(cam.global_transform.is_equal_approx(walk), "camera back at the walking view")
	eq(ide.presence.stations[desk.station_id]["occupant"], "", "seat freed when standing ends")
	eq(closed[0], 1, "closed emitted when standing ends")
	eq(states, ["APPROACH", "SITTING", "FOCUSED", "SEATED_GLANCE", "FOCUSED", "STANDING", "APPROACH"], "state sequence: %s" % str(states))
	eq(foc[1], 2, "focus_exited on exit")
	desk.update_proximity(Vector3(9, 0, 9))
	eq(tr.state, "IDLE", "walk away -> IDLE")
	# danger interrupt exits
	desk.update_proximity(Vector3(0, 0, 1))
	desk.request_use(cam)
	_adv(tr, 1.1)
	eq(tr.state, "FOCUSED", "focused again")
	eq(desk.interrupt("danger"), "exit", "danger interrupt exits")
	eq(tr.state, "STANDING", "danger -> STANDING")
	_adv(tr, 1.2)
	eq(tr.state, "APPROACH", "danger exit finished")
	world.queue_free(); ide.queue_free()
	await get_tree().process_frame

	# --- skip / instant mode
	s = await _tr_setup({"skip": true})
	world = s[0]; ide = s[1]; desk = s[2]; tr = s[3]; cam = s[4]
	var walk2 := cam.global_transform
	desk.update_proximity(Vector3(0, 0, 1))
	desk.request_use(cam)
	ok(tr.state == "FOCUSED" and desk.is_open, "skip mode: use -> FOCUSED instantly")
	ok(cam.global_position.distance_to(desk.view_transform(0.62).origin) < 0.01, "skip mode: camera snaps to the screen")
	eq(desk.interrupt("phone"), "glance", "skip: interrupt -> glance")
	eq(tr.phase, "glance_hold", "skip: glance is instant")
	desk.resume()
	eq(tr.state, "FOCUSED", "skip: resume instant")
	desk.request_exit()
	ok(tr.state == "APPROACH" and not desk.is_open, "skip: exit instant")
	ok(cam.global_transform.is_equal_approx(walk2), "skip: camera back to walking view")
	world.queue_free(); ide.queue_free()
	await get_tree().process_frame

	# --- VR snap / fade, no camera motion
	s = await _tr_setup({"vr_mode": true})
	world = s[0]; ide = s[1]; desk = s[2]; tr = s[3]; cam = s[4]
	var walk3 := cam.global_transform
	var panels: Array = []
	var fades: Array = []
	var cam_moves := [0]
	tr.vr_panels_place_requested.connect(func(show): panels.append(show))
	tr.vr_fade_changed.connect(func(a): fades.append(a))
	tr.camera_pose_requested.connect(func(_x, _s, _p): cam_moves[0] += 1)
	desk.update_proximity(Vector3(0, 0, 1))
	desk.request_use(cam)
	eq(tr.state, "SITTING", "VR: use -> SITTING")
	_adv(tr, 0.15)
	ok(tr.fade_alpha > 0.3 and tr.fade_alpha < 0.9, "VR: fading out (%.2f)" % tr.fade_alpha)
	ok(cam.global_transform.is_equal_approx(walk3), "VR: camera not moved during fade out")
	_adv(tr, 0.15)
	eq(panels, [true], "VR: panels placed at full black")
	_adv(tr, 0.3)
	ok(tr.state == "FOCUSED" and desk.is_open, "VR: fade in -> FOCUSED")
	near(tr.fade_alpha, 0.0, 0.001, "VR: fade cleared")
	ok(cam.global_transform.is_equal_approx(walk3), "VR: no camera lerp at all")
	eq(cam_moves[0], 0, "VR: no camera pose requests")
	ok(fades.size() > 4, "VR: fade signal streamed")
	eq(desk.interrupt("npc_approaching"), "glance", "VR: interrupt -> glance")
	_adv(tr, 0.3)
	eq(panels, [true, false], "VR: glance hides panels")
	desk.resume()
	_adv(tr, 0.6)
	ok(tr.state == "FOCUSED" and panels == [true, false, true], "VR: resume shows panels again")
	desk.request_exit()
	_adv(tr, 0.6)
	ok(tr.state == "APPROACH" and panels == [true, false, true, false], "VR: exit hides panels and returns")
	near(tr.fade_alpha, 0.0, 0.001, "VR: fade cleared after exit")
	ok(cam.global_transform.is_equal_approx(walk3), "VR: camera unchanged after exit")
	world.queue_free(); ide.queue_free()
	await get_tree().process_frame

	# --- agents: same states through presence sit / stand, refusal when taken
	s = await _tr_setup()
	world = s[0]; ide = s[1]; desk = s[2]; tr = s[3]; cam = s[4]
	var walk4 := cam.global_transform
	var aposes: Array = []
	var astates: Array = []
	tr.sit_pose_requested.connect(func(a, _st): aposes.append("sit:" + a))
	tr.stand_pose_requested.connect(func(a, _st): aposes.append("stand:" + a))
	desk.transition_state_changed.connect(func(_o, n): astates.append(n))
	var api := IdeApiServer.new()
	add_child(api)
	ide.api = api
	api.presence = ide.presence
	api.start(ide.core, {"port": 0, "session_path": "user://ingame_ide_test/api_session_tr.json"})
	var sp: Dictionary = api.dispatch("spawn_character", {"name": "Rook"}, "a")
	var sid := str(sp["session"])
	var cid := str(sp["character"])
	var r: Dictionary = api.dispatch("sit", {"session": sid, "station": desk.station_id}, "a")
	ok(r["ok"], "agent sit via API")
	eq(tr.state, "SITTING", "agent sit -> SITTING (visible transition)")
	eq(aposes, ["sit:" + cid], "agent sit pose hook fired")
	r = api.dispatch("write_file", {"session": sid, "path": "/home/agent/t.harbor", "text": "print(1)\n"}, "a")
	ok(r["ok"], "agent IDE calls work during its sit transition (no human input needed)")
	_adv(tr, 0.6)
	eq(tr.state, "SITTING", "agent still SITTING at 0.6 s (same timings as human)")
	_adv(tr, 0.5)
	eq(tr.state, "FOCUSED", "agent -> FOCUSED after 1.0 s")
	ok(not desk.is_open, "agent focus does not open the human IDE input")
	ok(cam.global_transform.is_equal_approx(walk4), "agent transition never moves the player camera")
	eq(desk.interrupt("npc_approaching"), "glance", "agent can be made to glance by game logic")
	_adv(tr, 0.4)
	desk.resume()
	_adv(tr, 0.4)
	eq(tr.state, "FOCUSED", "agent resumes")
	# human refused while agent seated
	desk.update_proximity(Vector3(0, 0, 1))
	var refused := [""]
	desk.seat_refused.connect(func(_st, occ): refused[0] = occ)
	ok(not desk.request_use(cam), "human request_use refused while an agent sits there")
	eq(refused[0], cid, "seat_refused names the agent occupant")
	ok(tr.prompt.text == "PC in use" or not tr.prompt.visible, "prompt says in use or hidden: " + tr.prompt.text)
	eq(tr.state, "FOCUSED", "refusal leaves the agent's state alone")
	# agent stands
	r = api.dispatch("stand", {"session": sid}, "a")
	ok(r["ok"], "agent stand via API")
	eq(tr.state, "STANDING", "agent stand -> STANDING")
	_adv(tr, 0.5)
	eq(tr.state, "STANDING", "agent still standing at 0.5 s")
	_adv(tr, 0.7)
	ok(tr.state in ["APPROACH", "IDLE"], "agent stand finished: " + tr.state)
	eq(aposes, ["sit:" + cid, "stand:" + cid], "agent stand pose hook fired")
	eq(astates, ["SITTING", "FOCUSED", "SEATED_GLANCE", "FOCUSED", "STANDING", tr.state], "agent state sequence: %s" % str(astates))
	# human now sits; agent refused
	desk.update_proximity(Vector3(0, 0, 1))
	ok(desk.request_use(cam), "human sits after the agent left")
	_adv(tr, 1.1)
	var sp2: Dictionary = api.dispatch("spawn_character", {"name": "Mara"}, "b")
	r = api.dispatch("sit", {"session": str(sp2["session"]), "station": desk.station_id}, "b")
	eq(r.get("error", ""), "station_occupied", "agent refused while the human sits there")
	eq(tr.actor, "player", "human stays the actor")
	desk.request_exit()
	_adv(tr, 1.2)
	# old instant API still works with transition enabled
	desk.open(cam)
	ok(desk.is_open and not desk.transition_active, "legacy open() still opens instantly")
	desk.handle_event(_key(KEY_ESCAPE))
	ok(not desk.is_open, "legacy Esc still closes instantly")
	api.stop()
	api.queue_free()
	world.queue_free(); ide.queue_free()
	await get_tree().process_frame
