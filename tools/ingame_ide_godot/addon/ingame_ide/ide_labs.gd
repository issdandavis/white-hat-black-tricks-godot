class_name IdeLabs
extends RefCounted
## Lab mode for the in-game IDE (MIT, original). One IdeLabs per station IDE (IdeCore.labs), sharing progress
## (passed labs, unlocked tools) through a small state dict so every PC sees the same story progress.
##
##   core.execute("lab_start", {"lab": "last_bus", "language": "harbor"})
##   core.execute("lab_submit")          -> runs the lab's checks, then lab_passed / lab_failed
##   core.execute("terminal", {"command": "submit"})
## Signals reach the game through IdeCore.event (names lab_started, lab_passed, lab_failed, lab_closed, lab_hint,
## terminal_output) and through IngameIde's signals of the same names.

const LAB_COMMANDS := ["lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"]
const MARK := "__harbor_lab_result_"
const DIR := "/home/jules/labs"

var _core_ref: WeakRef       # weak: the core owns this IdeLabs (no reference cycle)
var core: IdeCore:
	get:
		return _core_ref.get_ref() if _core_ref != null else null
var catalog: IdeLabCatalog
var shared := {"passed": {}, "unlocked": [], "hints": {}}     # shared across stations
var active := ""
var language := "python"
var checking := false
var last_result := {}
var term_lines: Array[String] = []
var panel_open := false       # side panel visible
var terminal_open := false

# python checking (async through the CampusOS bridge)
var _py_jobs: Array = []
var _py_results: Array = []
var _py_tag := ""
var _py_bridge: Object = null
var _py_wait := 0.0
var _counter := 0
var _recorded: Array = []
var _record_name := ""


func setup(c: IdeCore, cat: IdeLabCatalog, shared_state: Dictionary) -> IdeLabs:
	_core_ref = weakref(c)
	catalog = cat
	shared = shared_state
	return self


func lab_dir(id: String) -> String:
	return DIR + "/" + id


func lab_path(id: String, lang: String) -> String:
	return lab_dir(id) + "/" + str(catalog.labs[id]["files"][lang])


func _lang_of(path: String) -> String:
	if path.ends_with(".py"):
		return "python"
	if path.ends_with(".harbor"):
		return "harbor"
	return ""


func _term(line: String) -> void:
	for l in line.split("\n"):
		term_lines.append(l)
		core._print_line(l)
	if term_lines.size() > 400:
		term_lines = term_lines.slice(term_lines.size() - 400)
	core.emit_event("terminal_output", {"line": line})


func status() -> Dictionary:
	var d := {"active": active, "language": language, "checking": checking, "panel_open": panel_open,
		"terminal_open": terminal_open, "passed": shared["passed"].keys(), "unlocked": shared["unlocked"].duplicate(),
		"last_result": last_result, "hints_used": int(shared["hints"].get(active, 0))}
	if active != "":
		var l: Dictionary = catalog.labs[active]
		d["title"] = l["title"]
		d["brief"] = l["brief"]
		d["languages"] = l["languages"]
		d["shell"] = l["shell"]
		d["files"] = {"python": lab_path(active, "python"), "harbor": lab_path(active, "harbor")}
		d["hints_total"] = (l["hints"] as Array).size()
	return d


func list_labs() -> Array:
	var out: Array = []
	for id in catalog.order:
		var l: Dictionary = catalog.labs[id]
		out.append({"id": id, "title": l["title"], "course": l["course"], "languages": l["languages"], "shell": l["shell"],
			"passed": shared["passed"].has(id), "source": catalog.sources.get(id, "")})
	return out


## Commands from core.execute. Returns a result dictionary.
func command(cmd: String, args: Dictionary, source: String) -> Dictionary:
	match cmd:
		"lab_list":
			return IdeCore.ok({"labs": list_labs(), "status": status()})
		"lab_status":
			return IdeCore.ok(status())
		"lab_start":
			return start(str(args.get("lab", args.get("lab_id", ""))), str(args.get("language", "")), source)
		"lab_language":
			return set_language(str(args.get("language", "")), source)
		"lab_hint":
			return hint(source)
		"lab_close":
			if active == "":
				return IdeCore.ok({"active": ""})
			var was := active
			active = ""
			panel_open = false
			terminal_open = false
			core.emit_event("lab_closed", {"lab": was, "source": source})
			return IdeCore.ok({"closed": was})
		"lab_submit":
			return submit(source)
		"terminal":
			return terminal(str(args.get("command", "")), source)
	return IdeCore.err("unknown_command", cmd)


func start(id: String, lang: String, source: String) -> Dictionary:
	if not catalog.labs.has(id):
		return IdeCore.err("unknown_lab", id)
	if checking:
		return IdeCore.err("lab_checking", "wait for the current check to finish")
	var l: Dictionary = catalog.labs[id]
	if lang == "":
		lang = _lang_of(core.active_path)
	if lang == "" or not lang in l["languages"]:
		lang = "python"
	active = id
	language = lang
	panel_open = true
	terminal_open = bool(l["shell"])
	var seeded: Array = []
	for lg in l["languages"]:
		var p := lab_path(id, lg)
		if not core.vfs.exists(p):
			core.vfs.write(p, str(l["starters"][lg]), true)
			seeded.append(p)
	var readme := lab_dir(id) + "/README.txt"
	if not core.vfs.exists(readme):
		core.vfs.write(readme, str(l["title"]) + "\n\n" + str(l["brief"]) + "\n", true)
		core.vfs.read_only[readme] = true
	core._persist()
	core.execute("open_file", {"path": lab_path(id, lang)}, "local")
	core.emit_event("files_changed", {"path": lab_dir(id), "kind": "lab", "source": source})
	var info := {"lab": id, "title": l["title"], "language": lang, "seeded": seeded, "source": source, "shell": l["shell"]}
	core.emit_event("lab_started", info)
	_term("Lab open: %s (%s). Language: %s. Press Check (or type submit)." % [l["title"], id, lang])
	return IdeCore.ok(info)


func set_language(lang: String, source: String) -> Dictionary:
	if active == "":
		return IdeCore.err("no_lab", "start a lab first")
	if not lang in catalog.labs[active]["languages"]:
		return IdeCore.err("bad_language", lang)
	_save_open_lab_files()
	language = lang
	core.execute("open_file", {"path": lab_path(active, lang)}, "local")
	core.emit_event("lab_changed", {"lab": active, "language": lang, "source": source})
	return IdeCore.ok({"lab": active, "language": lang, "path": lab_path(active, lang)})


func hint(source: String) -> Dictionary:
	if active == "":
		return IdeCore.err("no_lab", "start a lab first")
	var hints: Array = catalog.labs[active]["hints"]
	var used := int(shared["hints"].get(active, 0))
	if hints.is_empty():
		_term("  No hints for this lab. Read the brief.")
		return IdeCore.ok({"hint": "", "used": 0, "total": 0})
	if used >= hints.size():
		_term("  The oracles are out of hints. (They said you've got this.)")
		return IdeCore.ok({"hint": "", "used": used, "total": hints.size()})
	shared["hints"][active] = used + 1
	_term("  " + str(hints[used]))
	core.emit_event("lab_hint", {"lab": active, "used": used + 1, "total": hints.size(), "source": source})
	return IdeCore.ok({"hint": hints[used], "used": used + 1, "total": hints.size()})


func _save_open_lab_files() -> void:
	for p in core.buffers:
		if str(p).begins_with(DIR + "/") and core.buffers[p].dirty:
			core.vfs.write(p, core.buffers[p].text)
			core.buffers[p].dirty = false
	core._persist()


## The code to grade: the open buffer for this lab + language if there is one, else the file.
func _solution(id: String, lang: String) -> Dictionary:
	var p := lab_path(id, lang)
	var lg := _lang_of(core.active_path)
	if lg != "" and lg != lang and core.active_path.begins_with(lab_dir(id) + "/"):
		lang = lg
		language = lg
		p = core.active_path
	if core.buffers.has(p):
		return {"path": p, "text": core.buffers[p].text, "language": lang}
	var r := core.vfs.read(p)
	if not r["ok"]:
		return {"path": p, "text": "", "language": lang, "missing": true}
	return {"path": p, "text": str(r["text"]), "language": lang}


var _submit_source := "local"

func submit(source: String) -> Dictionary:
	if active == "":
		return IdeCore.err("no_lab", "start a lab first")
	if checking:
		return IdeCore.err("lab_checking", "already checking")
	_save_open_lab_files()
	var sol := _solution(active, language)
	_submit_source = source
	var l: Dictionary = catalog.labs[active]
	_term("> checking %s (%s, %s)" % [l["title"], active, sol["language"]])
	if sol.get("missing", false):
		_finish(false, {"error": "missing " + str(sol["path"])})
		return IdeCore.ok({"checking": false})
	checking = true
	core.emit_event("lab_checking", {"lab": active, "language": sol["language"], "source": source})
	if sol["language"] == "harbor":
		_check_harbor(l, str(sol["text"]))
	else:
		_check_python(l, str(sol["text"]))
	return IdeCore.ok({"checking": checking, "lab": active, "language": sol["language"]})


# ---------------- HarborScript ----------------
static func hs_literal(v) -> String:
	match typeof(v):
		TYPE_NIL: return "nil"
		TYPE_BOOL: return "true" if v else "false"
		TYPE_INT: return str(v)
		TYPE_FLOAT: return str(v)
		TYPE_STRING: return JSON.stringify(v)
		TYPE_ARRAY:
			var parts: PackedStringArray = []
			for x in v:
				parts.append(hs_literal(x))
			return "[" + ", ".join(parts) + "]"
		TYPE_DICTIONARY:
			var parts2: PackedStringArray = []
			for k in v:
				parts2.append(JSON.stringify(str(k)) + ": " + hs_literal(v[k]))
			return "{" + ", ".join(parts2) + "}"
	return "nil"


func _record(v):
	_recorded.append(v)
	return null


func _check_harbor(l: Dictionary, text: String) -> void:
	_record_name = MARK + str(Time.get_ticks_usec() % 100000) + str(randi() % 1000)
	_recorded = []
	var harness := "\n\n# ---- lab check (added at run time, never shown) ----\n"
	if l["kind"] == "analyze_rows":
		harness += "%s(%s(%s))\n" % [_record_name, l["fn"], hs_literal(l["rows"])]
	else:
		for t in l["tests"]:
			var args: PackedStringArray = []
			for a in t["args"]:
				args.append(hs_literal(a))
			harness += "%s(%s(%s))\n" % [_record_name, t["fn"], ", ".join(args)]
	var vm := HarborScript.new()
	vm.max_steps = 2000000
	vm.max_output_lines = 500
	var c := vm.compile(text + harness)
	if not c["ok"]:
		checking = false
		_finish(false, {"error": str(c.get("error", "compile error"))})
		return
	var host := core.host_functions.duplicate()
	host[_record_name] = _record
	vm.start({"print": Callable(core, "_print_line"), "vfs": core.vfs, "host": host})
	var st := "running"
	var t0 := Time.get_ticks_msec()
	while st == "running" and Time.get_ticks_msec() - t0 < 5000:
		st = vm.step(20000, Time.get_ticks_usec() + 20000)
	checking = false
	if st != "done":
		_finish(false, {"error": vm.error if vm.error != "" else "time limit reached"})
		return
	_grade(l, _recorded, "")


# ---------------- Python through the CampusOS sandbox ----------------
func _bridge() -> Object:
	for a in core.adapters:
		if a is IdeCampusAdapter and a.bridge != null:
			return a.bridge
	return null


func _check_python(l: Dictionary, text: String) -> void:
	_py_bridge = _bridge()
	if _py_bridge == null or not _py_bridge.has_method("request") or not _py_bridge.has_signal("finished"):
		checking = false
		_finish(false, {"error": "CampusOS bridge not connected (Python checks need the CampusOS backend)"})
		return
	_py_jobs = []
	if l["kind"] == "analyze_rows":
		_py_jobs.append({"fn": l["fn"], "args": [l["rows"]]})
	else:
		for t in l["tests"]:
			_py_jobs.append({"fn": t["fn"], "args": t["args"]})
	_py_results = []
	_py_wait = 0.0
	if not _py_bridge.is_connected("finished", _on_py):
		_py_bridge.connect("finished", _on_py)
	_py_next(text)


var _py_text := ""

func _py_next(text := "") -> void:
	if text != "":
		_py_text = text
	if _py_results.size() >= _py_jobs.size():
		checking = false
		_grade(catalog.labs[active], _py_results, "")
		return
	var job: Dictionary = _py_jobs[_py_results.size()]
	_counter += 1
	_py_tag = "ingame_ide_lab_%d" % _counter
	_py_wait = 0.0
	_py_bridge.call("request", _py_tag, "/run", {"code": _py_text, "entry": job["fn"], "args": job["args"], "timeout": 5})


func _on_py(tag: String, ok: bool, data: Dictionary) -> void:
	if tag != _py_tag or not checking:
		return
	_py_tag = ""
	if data.get("offline", false):
		checking = false
		_finish(false, {"error": "CampusOS is offline (start it with: python3 -m campus_os serve)"})
		return
	if not ok or data.get("ok", true) == false:
		checking = false
		_finish(false, {"error": "%s %s" % [str(data.get("error", "error")), str(data.get("detail", "")).left(300)]})
		return
	_py_results.append({"ok": true, "value": data.get("result")})
	_py_next()


## Called by IdeCore.tick so a lost CampusOS reply cannot hang the check.
func tick(delta: float) -> void:
	if checking and _py_tag != "":
		_py_wait += delta
		if _py_wait > 15.0:
			_py_tag = ""
			checking = false
			_finish(false, {"error": "CampusOS did not answer in 15 s"})


# ---------------- grading (same rules as the original graders) ----------------
static func _num(v) -> bool:
	return (typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT) and typeof(v) != TYPE_BOOL


static func _close(a, b, tol := 0.011) -> bool:
	return _num(a) and absf(float(a) - float(b)) <= tol


static func _norm(v):
	## JSON numbers arrive as floats; compare 2 == 2.0 like Python does.
	if typeof(v) == TYPE_FLOAT and v == floor(v) and absf(v) < 1e15:
		return int(v)
	if v is Array:
		var a: Array = []
		for x in v:
			a.append(_norm(x))
		return a
	if v is Dictionary:
		var d := {}
		for k in v:
			d[str(k)] = _norm(v[k])
		return d
	return v


static func _int_eq(a, b) -> bool:
	if _num(a) and _num(b):
		return float(a) == float(b)
	return typeof(a) == typeof(b) and a == b


func last_bus_truth(rows: Array) -> Dictionary:
	var last: Array = []
	for r in rows:
		if str(r.get("route", "")) == "LAST":
			last.append(r)
	var tot := {}
	var sum_b := 0.0
	var faulty := 0
	for r in last:
		var n := str(r.get("boardings", "0")).to_int()
		sum_b += n
		if str(r.get("sensor_ok", "")) == "0":
			faulty += 1
			if str(r.get("manual_count", "")) != "":
				n = str(r.get("manual_count", "")).to_int()
		var s := str(r.get("stop", ""))
		if not tot.has(s):
			tot[s] = []
		tot[s].append(n)
	var avg := {}
	var best := ""
	for s in tot:
		var t := 0.0
		for n in tot[s]:
			t += n
		avg[s] = snappedf(t / tot[s].size(), 0.01)
		if best == "" or avg[s] > avg[best]:
			best = s
	return {"dean_avg": snappedf(sum_b / maxf(last.size(), 1), 0.01), "faulty_rows": faulty, "corrected_avg_by_stop": avg, "busiest_stop": best}


func _grade(l: Dictionary, results: Array, err: String) -> void:
	if l["kind"] == "analyze_rows":
		var want := last_bus_truth(l["rows"])
		var res = results[0] if not results.is_empty() else null
		if res is Dictionary and res.has("value") and res.has("ok"):
			res = res["value"]
		var checks := {"dean_avg": false, "faulty_rows": false, "busiest_stop": false, "corrected_avg_by_stop": false}
		if res is Dictionary:
			checks["dean_avg"] = _close(res.get("dean_avg"), want["dean_avg"])
			checks["faulty_rows"] = _int_eq(res.get("faulty_rows"), want["faulty_rows"])
			checks["busiest_stop"] = str(res.get("busiest_stop", "")) == str(want["busiest_stop"]) and res.get("busiest_stop") is String
			var got = res.get("corrected_avg_by_stop")
			if got is Dictionary:
				var same: bool = got.size() == (want["corrected_avg_by_stop"] as Dictionary).size()
				for s in want["corrected_avg_by_stop"]:
					if not got.has(s) or not _close(got[s], want["corrected_avg_by_stop"][s]):
						same = false
				checks["corrected_avg_by_stop"] = same
		var score := 0.0
		for k in checks:
			if checks[k]:
				score += float(l["weights"].get(k, 0.0))
		score = snappedf(score, 0.01)
		var passed: bool = score >= float(l["pass_score"]) and checks["busiest_stop"] and checks["corrected_avg_by_stop"]
		var finding := ("Late-shift riders at %s were averaged away by the headline number." % want["busiest_stop"]) if passed else "Evidence incomplete."
		_finish(passed, {"score": score, "checks": checks, "finding": finding, "error": err})
		return
	var earned := 0
	var total := 0
	var failed := 0
	var tests: Array = l["tests"]
	for i in tests.size():
		var t: Dictionary = tests[i]
		total += int(t["weight"])
		var r = results[i] if i < results.size() else null
		var good := false
		if r is Dictionary and r.get("ok", false):
			good = _norm(r["value"]) == _norm(t["expected"])
		elif r != null and not (r is Dictionary and r.has("ok")):
			good = _norm(r) == _norm(t["expected"])
		if good:
			earned += int(t["weight"])
		else:
			failed += 1
	var pct := snappedf(100.0 * earned / maxf(total, 1), 0.1)
	var letter := "F"
	for cut in [[90, "A"], [80, "B"], [70, "C"], [60, "D"]]:
		if pct >= cut[0]:
			letter = cut[1]
			break
	_finish(pct >= float(l.get("pass_percent", 70.0)), {"percent": pct, "grade": letter, "failed_tests": failed, "error": err})


func _finish(passed: bool, data: Dictionary) -> void:
	checking = false
	var l: Dictionary = catalog.labs.get(active, {})
	var res := {"lab": active, "title": l.get("title", ""), "language": language, "passed": passed, "source": _submit_source}
	res.merge(data, true)
	var first: bool = passed and not shared["passed"].has(active)
	if passed:
		shared["passed"][active] = language
		var tool := str(l.get("unlock_tool", ""))
		if tool != "" and not tool in shared["unlocked"]:
			shared["unlocked"].append(tool)
		res["unlock_tool"] = tool
	res["first_pass"] = first
	last_result = res
	if res.has("score"):
		_term("Score: %.2f   passed: %s" % [float(res["score"]), str(passed)])
		for k in res["checks"]:
			_term("  %s %s" % ["+" if res["checks"][k] else "x", k])
	elif res.has("percent"):
		_term("Grade: %s (%.1f%%)   passed: %s   failed tests: %d (hidden)" % [res["grade"], float(res["percent"]), str(passed), int(res["failed_tests"])])
	if str(res.get("error", "")) != "":
		_term("! " + str(res["error"]))
	if passed:
		_term("LAB PASSED: %s. %s" % [res["title"], str(res.get("finding", "Unlocked: " + str(res.get("unlock_tool", ""))))])
	else:
		_term("Not yet. Fix the code and check again." + ("  (type hint)" if not (l.get("hints", []) as Array).is_empty() else ""))
	core.emit_event("lab_passed" if passed else "lab_failed", res)


# ---------------- the terminal pane (old CampusOS terminal lab commands) ----------------
const PING_HOSTS := {"lms.harborstate.edu": [true, 12], "union.harborstate.edu": [true, 31], "lab04.harborstate.edu": [false, 0],
	"annex.harborstate.edu": [true, 8]}

func terminal(raw: String, source: String) -> Dictionary:
	var cmd := raw.strip_edges()
	if cmd == "":
		return IdeCore.ok({"lines": []})
	terminal_open = true
	var before := term_lines.size()
	_term("jules@harbor:~$ " + cmd)
	var parts := cmd.split(" ", false)
	var head := parts[0].to_lower()
	match head:
		"help":
			_term("  labs              list the labs\n  lab [id]          open a lab (default last_bus)\n  lab start <id>    same\n  mail              read the lab brief\n  hint              next free hint\n  submit            check your lab code\n  python | harbor   pick the language\n  ping <host>       fictional HarborNet hosts only\n  transit           run harbornet_transit_log_parser (after the lab)\n  clear             clear the terminal")
		"labs", "lab list":
			for e in list_labs():
				_term("  %s  %s: %s%s" % [e["id"], e["course"], e["title"], "  [passed]" if e["passed"] else ""])
		"lab":
			var id := "last_bus"
			if parts.size() >= 3 and parts[1] == "start":
				id = parts[2]
			elif parts.size() == 2 and parts[1] != "list":
				id = parts[1]
			if parts.size() == 2 and parts[1] == "list":
				return terminal("labs", source)
			var r := start(id, "", source)
			if not r["ok"]:
				_term("  " + str(r["error"]) + ": " + str(r.get("detail", "")))
		"mail":
			if active == "":
				start("last_bus", "", source)
			for l in str(catalog.labs[active]["brief"]).split("\n"):
				_term(l)
		"hint":
			var r := hint(source)
			if not r["ok"]:
				_term("  start a lab first (lab)")
		"submit":
			var r := submit(source)
			if not r["ok"]:
				_term("  start a lab first (lab)")
		"python", "harbor", "harborscript":
			var r := set_language("python" if head == "python" else "harbor", source)
			if not r["ok"]:
				_term("  " + str(r["error"]))
			else:
				_term("  language: " + language)
		"ping":
			var host := parts[1] if parts.size() > 1 else ""
			if PING_HOSTS.has(host):
				var h: Array = PING_HOSTS[host]
				_term("  %s: %s" % [host, ("up, %d ms" % h[1]) if h[0] else "down (no reply)"])
			else:
				_term("  ping: only fictional HarborNet hosts: " + ", ".join(PackedStringArray(PING_HOSTS.keys())))
		"transit":
			if "harbornet_transit_log_parser" in shared["unlocked"]:
				var t := last_bus_truth(catalog.labs["last_bus"]["rows"])
				_term("  harbornet_transit_log_parser: corrected averages by stop %s; busiest %s" % [JSON.stringify(t["corrected_avg_by_stop"]), t["busiest_stop"]])
				core.emit_event("lab_tool_used", {"tool": "harbornet_transit_log_parser", "source": source})
			else:
				_term("  transit: locked. Pass the last bus lab first.")
		"clear":
			term_lines.clear()
			core.emit_event("terminal_output", {"line": "", "clear": true})
		_:
			_term("  not a command here. try help")
	return IdeCore.ok({"lines": term_lines.slice(mini(before, term_lines.size())), "checking": checking})
