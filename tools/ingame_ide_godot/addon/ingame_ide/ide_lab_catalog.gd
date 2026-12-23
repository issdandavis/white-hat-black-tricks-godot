class_name IdeLabCatalog
extends RefCounted
## Lab mode data (MIT, original). Reads the game's EXISTING lab definitions, in their current format, without
## changing them, and turns them into one plain dictionary per lab:
##   godot_slice/scripts/terminal.gd     the story lab "last_bus" (STARTER, LAB_MAIL, HINTS) + labs/last_bus_lab.py (grader)
##   tools/campusos/labs.py              the CampusOS teaching labs (intro_python_01, harbornet_diag_00)
## Lookups: res://scripts/terminal.gd (inside the game), then ../labs and ../tools/campusos next to the project, then
## the absolute dev path. If a source is missing, the baked copy below (taken from those files on Dec 16 2026) is used.

const DEV_ROOT := "/workspace/college-hacker-game"
const PASS_PERCENT := 70.0

var labs := {}              # id -> lab dict
var sources := {}           # id -> "file path" or "baked"
var order: Array[String] = []


static func read_text(path: String) -> String:
	if path == "" or not FileAccess.file_exists(path):
		return ""
	return FileAccess.get_file_as_string(path)


static func find_source(rel_in_game: String, rel_in_repo: String) -> String:
	var cands: Array[String] = []
	if rel_in_game != "":
		cands.append(ProjectSettings.globalize_path("res://" + rel_in_game))
	var root := ProjectSettings.globalize_path("res://").trim_suffix("/")
	if rel_in_repo != "":
		cands.append(root.path_join("..").path_join(rel_in_repo).simplify_path())
		cands.append(root.path_join(rel_in_repo))
		cands.append(DEV_ROOT.path_join(rel_in_repo))
	for c in cands:
		if FileAccess.file_exists(c):
			return c
	return ""


func load_all(overrides := {}) -> void:
	labs.clear()
	sources.clear()
	order.clear()
	var term_path := str(overrides.get("terminal", find_source("scripts/terminal.gd", "godot_slice/scripts/terminal.gd")))
	var grader_path := str(overrides.get("last_bus", find_source("", "labs/last_bus_lab.py")))
	var campus_path := str(overrides.get("campusos", find_source("", "tools/campusos/labs.py")))
	var lb := parse_last_bus(read_text(term_path), read_text(grader_path), grader_path.get_base_dir())
	if lb.is_empty():
		lb = baked_last_bus()
		sources["last_bus"] = "baked"
	else:
		sources["last_bus"] = "%s + %s" % [term_path, grader_path]
	_add(lb)
	var cl := parse_campusos(read_text(campus_path))
	if cl.is_empty():
		cl = baked_campusos()
		for l in cl:
			sources[l["id"]] = "baked"
	else:
		for l in cl:
			sources[l["id"]] = campus_path
	for l in cl:
		_add(l)


func _add(l: Dictionary) -> void:
	labs[l["id"]] = l
	order.append(l["id"])


# ---------------- tiny Python literal reader (strings, lists, tuples, dicts, numbers, True/False) ----------------
class PyLit:
	var s := ""
	var i := 0
	var ok := true
	func _init(src: String, at := 0) -> void:
		s = src
		i = at
	func ws() -> void:
		while i < s.length():
			var c := s[i]
			if c == "#":
				while i < s.length() and s[i] != "\n":
					i += 1
			elif c == " " or c == "\n" or c == "	" or c == "\n":
				i += 1
			else:
				break
	func string() -> String:
		var q := s[i]
		var bs := String.chr(92)
		var triple := i + 2 < s.length() and s[i + 1] == q and s[i + 2] == q
		i += 3 if triple else 1
		var out := ""
		while i < s.length():
			var c := s[i]
			if c == bs:
				var n := s[i + 1] if i + 1 < s.length() else ""
				out += {"n": "\n", "t": "\t", "r": "\r"}.get(n, n)
				i += 2
				continue
			if triple and i + 2 < s.length() and s[i + 1] == q and s[i + 2] == q and c == q:
				i += 3
				return out
			if not triple and c == q:
				i += 1
				return out
			out += c
			i += 1
		ok = false
		return out
	func value():
		ws()
		if i >= s.length():
			ok = false
			return null
		var c := s[i]
		if c == "\"" or c == '"':
			return string()
		if c == "[" or c == "(":
			var close := "]" if c == "[" else ")"
			i += 1
			var arr: Array = []
			ws()
			while ok and i < s.length() and s[i] != close:
				arr.append(value())
				ws()
				if i < s.length() and s[i] == ",":
					i += 1
					ws()
			if i < s.length() and s[i] == close:
				i += 1
			else:
				ok = false
			return arr
		if c == "{":
			i += 1
			var d := {}
			ws()
			while ok and i < s.length() and s[i] != "}":
				var k = value()
				ws()
				if i < s.length() and s[i] == ":":
					i += 1
				d[str(k)] = value()
				ws()
				if i < s.length() and s[i] == ",":
					i += 1
					ws()
			if i < s.length() and s[i] == "}":
				i += 1
			else:
				ok = false
			return d
		var j := i
		while j < s.length() and not s[j] in [",", ")", "]", "}", ":", " ", "\n"]:
			j += 1
		var w := s.substr(i, j - i)
		i = j
		if w == "True": return true
		if w == "False": return false
		if w == "None": return null
		if w.is_valid_int(): return w.to_int()
		if w.is_valid_float(): return w.to_float()
		ok = false
		return null


## Text of a Python/GDScript assignment  NAME = """..."""  or  NAME := """...""".
static func Q3() -> String:
	return String.chr(34) + String.chr(34) + String.chr(34)


static func triple(src: String, name: String) -> String:
	var tq := Q3()
	var rx := RegEx.create_from_string("(?m)^(?:const )?" + name + "\\s*:?=\\s*(" + tq + "|''')")
	var m := rx.search(src)
	if m == null:
		return ""
	var q := m.get_string(1)
	var start := m.get_end()
	var end := src.find(q, start)
	if end < 0:
		return ""
	var body := src.substr(start, end - start)
	return body.replace("\"", "\"").replace("\'", "'")


static func literal_after(src: String, marker: String, from := 0):
	var at := src.find(marker, from)
	if at < 0:
		return null
	var p := PyLit.new(src, at + marker.length())
	var v = p.value()
	return v if p.ok else null


## GDScript array literal  const NAME := [ "a", "b" ]  (strings only).
static func gd_string_array(src: String, name: String) -> Array:
	var at := src.find("const " + name)
	if at < 0:
		return []
	var open := src.find("[", at)
	var p := PyLit.new(src, open)
	var v = p.value()
	var out: Array = []
	if p.ok and v is Array:
		for x in v:
			out.append(strip_bbcode(str(x)))
	return out


static func strip_bbcode(s: String) -> String:
	var rx := RegEx.create_from_string("\\[/?[a-zA-Z][^\\]]*\\]")
	return rx.sub(s, "", true)


static func parse_csv(text: String) -> Array:
	var rows: Array = []
	var lines := text.replace(String.chr(13), "").split("\n", false)
	if lines.size() < 2:
		return rows
	var head := lines[0].split(",")
	for k in range(1, lines.size()):
		var cells := lines[k].split(",")
		var d := {}
		for c in head.size():
			d[head[c]] = cells[c] if c < cells.size() else ""
		rows.append(d)
	return rows


# ---------------- last_bus (story lab) ----------------
static func parse_last_bus(terminal_src: String, grader_src: String, grader_dir: String) -> Dictionary:
	if terminal_src == "" or grader_src == "":
		return {}
	var starter := triple(terminal_src, "STARTER")
	var mail := gd_string_array(terminal_src, "LAB_MAIL")
	var hints := gd_string_array(terminal_src, "HINTS")
	var checks = literal_after(grader_src, "CHECKS = ")
	var csv := read_text(grader_dir.path_join("data/last_bus_ridership.csv"))
	if starter == "" or mail.is_empty() or not (checks is Array) or csv == "":
		return {}
	var weights := {}
	for c in checks:
		if c is Array and c.size() == 2:
			weights[str(c[0])] = float(c[1])
	var pass_rx := RegEx.create_from_string("PASS_SCORE\\s*=\\s*([0-9.]+)")
	var pm := pass_rx.search(grader_src)
	return {
		"id": "last_bus", "title": "Does the last bus run empty?", "course": "CS 101 Intro to Python (Prof. Ada*)",
		"kind": "analyze_rows", "fn": "analyze", "shell": true,
		"brief": "\n".join(PackedStringArray(mail)), "hints": hints,
		"starters": {"python": starter, "harbor": HARBOR_LAST_BUS_STARTER},
		"files": {"python": "last_bus_lab.py", "harbor": "last_bus_lab.harbor"},
		"rows": parse_csv(csv), "weights": weights, "pass_score": float(pm.get_string(1)) if pm else 0.75,
		"languages": ["python", "harbor"], "unlock_tool": "harbornet_transit_log_parser",
		"rewards": "Hermes' Ledger (harbornet_transit_log_parser) + 2 academy credits",
	}


# ---------------- CampusOS teaching labs ----------------
static func parse_campusos(src: String) -> Array:
	if src == "":
		return []
	var consts := {}
	var tq3 := Q3()
	var rx := RegEx.create_from_string("(?m)^([A-Z_]+) = " + "(" + tq3 + "|''')")
	for m in rx.search_all(src):
		consts[m.get_string(1)] = triple(src, m.get_string(1))
	var out: Array = []
	var at := src.find("LABS")
	if at < 0:
		return []
	var lab_rx := RegEx.create_from_string("Lab\\(\\s*id=\"([a-z0-9_]+)\"")
	for m in lab_rx.search_all(src, at):
		var seg_start := m.get_start()
		var nxt := src.find("Lab(", m.get_end())
		var end := src.find("\nclass ", seg_start)
		var seg_end: int = src.length()
		for e in [nxt, end]:
			if e > 0 and e < seg_end:
				seg_end = e
		var seg := src.substr(seg_start, seg_end - seg_start)
		var l := {"id": m.get_string(1), "kind": "calls", "languages": ["python", "harbor"], "rewards": ""}
		for key in ["title", "course", "solution_file", "unlock_tool", "unlock_description"]:
			var v = literal_after(seg, key + "=")
			l[key] = str(v) if v != null else ""
		var sf_at := seg.find("starter_files=")
		var files := {}
		if sf_at >= 0:
			var p := PyLit.new(seg, seg.find("{", sf_at))
			# values may be constant names, so read key/value pairs by hand
			p.i += 1
			while p.ok:
				p.ws()
				if p.i >= seg.length() or seg[p.i] == "}":
					break
				var k := str(p.value())
				p.ws()
				p.i += 1     # ':'
				p.ws()
				var val := ""
				if seg[p.i] == "\"" or seg[p.i] == '"':
					val = p.string()
				else:
					var j := p.i
					while j < seg.length() and (seg[j] == "_" or (seg[j] >= "A" and seg[j] <= "Z") or (seg[j] >= "0" and seg[j] <= "9")):
						j += 1
					val = str(consts.get(seg.substr(p.i, j - p.i), ""))
					p.i = j
				files[k] = val
				p.ws()
				if p.i < seg.length() and seg[p.i] == ",":
					p.i += 1
		l["starter_files"] = files
		var tests: Array = []
		var t_at := seg.find("hidden_tests=")
		if t_at >= 0:
			var hrx := RegEx.create_from_string("HiddenTest\\(")
			for hm in hrx.search_all(seg, t_at):
				var hp := PyLit.new(seg, hm.get_end())
				var fn := str(hp.value())
				hp.ws(); hp.i += 1
				var args = hp.value()
				hp.ws(); hp.i += 1
				var exp = hp.value()
				hp.ws()
				var w := 1
				if hp.i < seg.length() and seg[hp.i] == ",":
					hp.i += 1
					var wv = hp.value()
					if typeof(wv) == TYPE_INT:
						w = wv
				tests.append({"fn": fn, "args": args if args is Array else [], "expected": exp, "weight": w})
		l["tests"] = tests
		var sol := str(l["solution_file"])
		var base := sol.get_basename()
		l["files"] = {"python": sol, "harbor": base + ".harbor"}
		var py_starter := str(files.get(sol, ""))
		l["starters"] = {"python": py_starter, "harbor": HARBOR_STARTERS.get(l["id"], harbor_stub(tests))}
		var brief := str(files.get("README.txt", ""))
		l["brief"] = brief
		l["hints"] = []
		l["shell"] = brief.contains("ping ") or brief.contains("in the shell")
		l["pass_percent"] = PASS_PERCENT
		if py_starter == "" or tests.is_empty():
			return []
		out.append(l)
	return out


static func harbor_stub(tests: Array) -> String:
	var fns := {}
	var s := "# HarborScript starter\n"
	for t in tests:
		var f := str(t["fn"])
		if not fns.has(f):
			fns[f] = true
			var ps: PackedStringArray = []
			for k in (t["args"] as Array).size():
				ps.append("a%d" % k)
			s += "fn %s(%s) {
    # TODO
    return nil
}
" % [f, ", ".join(ps)]
	return s


# ---------------- baked copies (used only when the source files are not on disk) ----------------
const BAKED_LAST_BUS_STARTER := "import statistics\n\ndef analyze(rows):\n    # rows: list of dicts, every value is a string (like a raw CSV).\n    # The dean says the last bus runs \"empty\". Prove or disprove it.\n    # Hints: filter route == \"LAST\"; look at sensor_ok; manual_count is the driver's clipboard.\n    return {\"dean_avg\": 0.0, \"faulty_rows\": 0, \"corrected_avg_by_stop\": {}, \"busiest_stop\": \"\"}\n"
const BAKED_LAST_BUS_MAIL := ["From: Prof. Ada* (CS 101)    Subject: Lab 1, 'Does the last bus run empty?'", "Jules, the dean says the LAST bus averages under one rider per stop and wants to cut it.", "The rider counter by the door has been flaky for weeks. The driver keeps a clipboard tally (manual_count).", "Write analyze(rows): the dean's average, how many LAST rows had a broken sensor, the corrected average", "per stop (use the clipboard where the sensor failed), and the busiest stop. Then submit.", "Stuck? Type hint. The oracles are free. (No grade penalty, I promise. -A.)"]
const BAKED_LAST_BUS_HINTS := ["The Oracle of Delphi says: only rows where route == \"LAST\" count. Every value is a string, so int() the numbers.", "The Oracle of Dodona says: the dean's number is the plain mean of boardings over those LAST rows, rounded to 2 places.", "The Oracle of Siwa says: a row with sensor_ok == \"0\" is the broken counter. Count those for faulty_rows.", "The Oracle of Gary-from-IT says: for the corrected numbers, use manual_count on the broken rows (when it isn't blank), then average per stop.", "The last oracle (it's a pigeon) says: busiest_stop is the stop with the biggest corrected average. max(d, key=d.get). Coo."]
const BAKED_LAST_BUS_CSV := "date,weekday,route,trip_id,depart,stop,boardings,sensor_ok,manual_count\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Library Loop,0,1,\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Union Steps,1,1,\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Cafe Row,4,1,\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Laundry Corner,2,1,\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Dorm Gate,1,1,\n2026-09-01,Tue,LAST,2026-09-01-LAST,23:50,Old Clinic,0,1,\n2026-09-01,Tue,DAY,2026-09-01-DAY,13:10,Library Loop,38,1,\n2026-09-01,Tue,DAY,2026-09-01-DAY,13:10,Union Steps,34,1,\n2026-09-01,Tue,DAY,2026-09-01-DAY,13:10,Cafe Row,27,1,\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Library Loop,0,1,\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Union Steps,0,1,\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Cafe Row,0,0,4\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Laundry Corner,1,1,\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Dorm Gate,1,1,\n2026-09-02,Wed,LAST,2026-09-02-LAST,23:50,Old Clinic,0,1,\n2026-09-02,Wed,DAY,2026-09-02-DAY,13:10,Library Loop,20,1,\n2026-09-02,Wed,DAY,2026-09-02-DAY,13:10,Union Steps,35,1,\n2026-09-02,Wed,DAY,2026-09-02-DAY,13:10,Cafe Row,30,1,\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Library Loop,0,1,\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Union Steps,1,1,\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Cafe Row,0,0,6\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Laundry Corner,2,1,\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Dorm Gate,1,1,\n2026-09-03,Thu,LAST,2026-09-03-LAST,23:50,Old Clinic,0,1,\n2026-09-03,Thu,DAY,2026-09-03-DAY,13:10,Library Loop,36,1,\n2026-09-03,Thu,DAY,2026-09-03-DAY,13:10,Union Steps,40,1,\n2026-09-03,Thu,DAY,2026-09-03-DAY,13:10,Cafe Row,22,1,\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Library Loop,1,1,\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Union Steps,0,1,\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Cafe Row,0,0,6\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Laundry Corner,1,1,\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Dorm Gate,1,1,\n2026-09-04,Fri,LAST,2026-09-04-LAST,23:50,Old Clinic,0,1,\n2026-09-04,Fri,DAY,2026-09-04-DAY,13:10,Library Loop,20,1,\n2026-09-04,Fri,DAY,2026-09-04-DAY,13:10,Union Steps,31,1,\n2026-09-04,Fri,DAY,2026-09-04-DAY,13:10,Cafe Row,31,1,\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Library Loop,1,1,\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Union Steps,1,1,\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Cafe Row,0,0,4\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Laundry Corner,2,1,\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Dorm Gate,0,1,\n2026-09-05,Sat,LAST,2026-09-05-LAST,23:50,Old Clinic,0,1,\n2026-09-05,Sat,DAY,2026-09-05-DAY,13:10,Library Loop,33,1,\n2026-09-05,Sat,DAY,2026-09-05-DAY,13:10,Union Steps,36,1,\n2026-09-05,Sat,DAY,2026-09-05-DAY,13:10,Cafe Row,39,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Library Loop,1,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Union Steps,1,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Cafe Row,1,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Laundry Corner,2,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Dorm Gate,0,1,\n2026-09-06,Sun,LAST,2026-09-06-LAST,23:50,Old Clinic,0,1,\n2026-09-06,Sun,DAY,2026-09-06-DAY,13:10,Library Loop,38,1,\n2026-09-06,Sun,DAY,2026-09-06-DAY,13:10,Union Steps,27,1,\n2026-09-06,Sun,DAY,2026-09-06-DAY,13:10,Cafe Row,24,1,\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Library Loop,0,1,\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Union Steps,0,1,\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Cafe Row,0,0,1\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Laundry Corner,2,1,\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Dorm Gate,0,1,\n2026-09-07,Mon,LAST,2026-09-07-LAST,23:50,Old Clinic,0,1,\n2026-09-07,Mon,DAY,2026-09-07-DAY,13:10,Library Loop,23,1,\n2026-09-07,Mon,DAY,2026-09-07-DAY,13:10,Union Steps,40,1,\n2026-09-07,Mon,DAY,2026-09-07-DAY,13:10,Cafe Row,34,1,\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Library Loop,1,1,\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Union Steps,1,1,\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Cafe Row,0,0,7\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Laundry Corner,2,1,\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Dorm Gate,1,1,\n2026-09-08,Tue,LAST,2026-09-08-LAST,23:50,Old Clinic,0,1,\n2026-09-08,Tue,DAY,2026-09-08-DAY,13:10,Library Loop,32,1,\n2026-09-08,Tue,DAY,2026-09-08-DAY,13:10,Union Steps,33,1,\n2026-09-08,Tue,DAY,2026-09-08-DAY,13:10,Cafe Row,26,1,\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Library Loop,1,1,\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Union Steps,1,1,\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Cafe Row,0,0,4\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Laundry Corner,2,1,\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Dorm Gate,1,1,\n2026-09-09,Wed,LAST,2026-09-09-LAST,23:50,Old Clinic,0,1,\n2026-09-09,Wed,DAY,2026-09-09-DAY,13:10,Library Loop,31,1,\n2026-09-09,Wed,DAY,2026-09-09-DAY,13:10,Union Steps,26,1,\n2026-09-09,Wed,DAY,2026-09-09-DAY,13:10,Cafe Row,28,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Library Loop,1,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Union Steps,1,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Cafe Row,7,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Laundry Corner,1,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Dorm Gate,1,1,\n2026-09-10,Thu,LAST,2026-09-10-LAST,23:50,Old Clinic,0,1,\n2026-09-10,Thu,DAY,2026-09-10-DAY,13:10,Library Loop,30,1,\n2026-09-10,Thu,DAY,2026-09-10-DAY,13:10,Union Steps,34,1,\n2026-09-10,Thu,DAY,2026-09-10-DAY,13:10,Cafe Row,23,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Library Loop,1,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Union Steps,1,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Cafe Row,7,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Laundry Corner,1,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Dorm Gate,1,1,\n2026-09-11,Fri,LAST,2026-09-11-LAST,23:50,Old Clinic,0,1,\n2026-09-11,Fri,DAY,2026-09-11-DAY,13:10,Library Loop,35,1,\n2026-09-11,Fri,DAY,2026-09-11-DAY,13:10,Union Steps,22,1,\n2026-09-11,Fri,DAY,2026-09-11-DAY,13:10,Cafe Row,40,1,\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Library Loop,1,1,\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Union Steps,1,1,\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Cafe Row,0,0,6\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Laundry Corner,2,1,\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Dorm Gate,0,1,\n2026-09-12,Sat,LAST,2026-09-12-LAST,23:50,Old Clinic,0,1,\n2026-09-12,Sat,DAY,2026-09-12-DAY,13:10,Library Loop,34,1,\n2026-09-12,Sat,DAY,2026-09-12-DAY,13:10,Union Steps,20,1,\n2026-09-12,Sat,DAY,2026-09-12-DAY,13:10,Cafe Row,22,1,\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Library Loop,0,1,\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Union Steps,1,1,\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Cafe Row,0,0,0\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Laundry Corner,1,1,\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Dorm Gate,0,1,\n2026-09-13,Sun,LAST,2026-09-13-LAST,23:50,Old Clinic,0,1,\n2026-09-13,Sun,DAY,2026-09-13-DAY,13:10,Library Loop,23,1,\n2026-09-13,Sun,DAY,2026-09-13-DAY,13:10,Union Steps,39,1,\n2026-09-13,Sun,DAY,2026-09-13-DAY,13:10,Cafe Row,21,1,\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Library Loop,1,1,\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Union Steps,1,1,\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Cafe Row,0,0,0\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Laundry Corner,2,1,\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Dorm Gate,0,1,\n2026-09-14,Mon,LAST,2026-09-14-LAST,23:50,Old Clinic,0,1,\n2026-09-14,Mon,DAY,2026-09-14-DAY,13:10,Library Loop,37,1,\n2026-09-14,Mon,DAY,2026-09-14-DAY,13:10,Union Steps,27,1,\n2026-09-14,Mon,DAY,2026-09-14-DAY,13:10,Cafe Row,35,1,\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Library Loop,0,1,\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Union Steps,1,1,\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Cafe Row,0,0,4\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Laundry Corner,1,1,\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Dorm Gate,0,1,\n2026-09-15,Tue,LAST,2026-09-15-LAST,23:50,Old Clinic,0,1,\n2026-09-15,Tue,DAY,2026-09-15-DAY,13:10,Library Loop,38,1,\n2026-09-15,Tue,DAY,2026-09-15-DAY,13:10,Union Steps,29,1,\n2026-09-15,Tue,DAY,2026-09-15-DAY,13:10,Cafe Row,36,1,\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Library Loop,1,1,\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Union Steps,1,1,\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Cafe Row,0,0,5\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Laundry Corner,1,1,\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Dorm Gate,1,1,\n2026-09-16,Wed,LAST,2026-09-16-LAST,23:50,Old Clinic,0,1,\n2026-09-16,Wed,DAY,2026-09-16-DAY,13:10,Library Loop,20,1,\n2026-09-16,Wed,DAY,2026-09-16-DAY,13:10,Union Steps,23,1,\n2026-09-16,Wed,DAY,2026-09-16-DAY,13:10,Cafe Row,32,1,\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Library Loop,0,1,\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Union Steps,0,1,\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Cafe Row,0,0,6\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Laundry Corner,1,1,\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Dorm Gate,0,1,\n2026-09-17,Thu,LAST,2026-09-17-LAST,23:50,Old Clinic,0,1,\n2026-09-17,Thu,DAY,2026-09-17-DAY,13:10,Library Loop,36,1,\n2026-09-17,Thu,DAY,2026-09-17-DAY,13:10,Union Steps,35,1,\n2026-09-17,Thu,DAY,2026-09-17-DAY,13:10,Cafe Row,30,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Library Loop,1,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Union Steps,1,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Cafe Row,6,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Laundry Corner,2,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Dorm Gate,1,1,\n2026-09-18,Fri,LAST,2026-09-18-LAST,23:50,Old Clinic,0,1,\n2026-09-18,Fri,DAY,2026-09-18-DAY,13:10,Library Loop,38,1,\n2026-09-18,Fri,DAY,2026-09-18-DAY,13:10,Union Steps,39,1,\n2026-09-18,Fri,DAY,2026-09-18-DAY,13:10,Cafe Row,25,1,\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Library Loop,0,1,\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Union Steps,0,1,\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Cafe Row,0,0,7\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Laundry Corner,2,1,\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Dorm Gate,0,1,\n2026-09-19,Sat,LAST,2026-09-19-LAST,23:50,Old Clinic,0,1,\n2026-09-19,Sat,DAY,2026-09-19-DAY,13:10,Library Loop,22,1,\n2026-09-19,Sat,DAY,2026-09-19-DAY,13:10,Union Steps,37,1,\n2026-09-19,Sat,DAY,2026-09-19-DAY,13:10,Cafe Row,32,1,\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Library Loop,0,1,\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Union Steps,0,1,\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Cafe Row,0,0,0\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Laundry Corner,1,1,\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Dorm Gate,1,1,\n2026-09-20,Sun,LAST,2026-09-20-LAST,23:50,Old Clinic,0,1,\n2026-09-20,Sun,DAY,2026-09-20-DAY,13:10,Library Loop,40,1,\n2026-09-20,Sun,DAY,2026-09-20-DAY,13:10,Union Steps,26,1,\n2026-09-20,Sun,DAY,2026-09-20-DAY,13:10,Cafe Row,35,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Library Loop,0,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Union Steps,0,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Cafe Row,0,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Laundry Corner,1,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Dorm Gate,0,1,\n2026-09-21,Mon,LAST,2026-09-21-LAST,23:50,Old Clinic,0,1,\n2026-09-21,Mon,DAY,2026-09-21-DAY,13:10,Library Loop,25,1,\n2026-09-21,Mon,DAY,2026-09-21-DAY,13:10,Union Steps,32,1,\n2026-09-21,Mon,DAY,2026-09-21-DAY,13:10,Cafe Row,28,1,\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Library Loop,1,1,\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Union Steps,1,1,\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Cafe Row,0,0,4\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Laundry Corner,1,1,\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Dorm Gate,1,1,\n2026-09-22,Tue,LAST,2026-09-22-LAST,23:50,Old Clinic,0,1,\n2026-09-22,Tue,DAY,2026-09-22-DAY,13:10,Library Loop,25,1,\n2026-09-22,Tue,DAY,2026-09-22-DAY,13:10,Union Steps,28,1,\n2026-09-22,Tue,DAY,2026-09-22-DAY,13:10,Cafe Row,34,1,\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Library Loop,1,1,\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Union Steps,1,1,\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Cafe Row,0,0,6\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Laundry Corner,2,1,\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Dorm Gate,1,1,\n2026-09-23,Wed,LAST,2026-09-23-LAST,23:50,Old Clinic,0,1,\n2026-09-23,Wed,DAY,2026-09-23-DAY,13:10,Library Loop,34,1,\n2026-09-23,Wed,DAY,2026-09-23-DAY,13:10,Union Steps,23,1,\n2026-09-23,Wed,DAY,2026-09-23-DAY,13:10,Cafe Row,36,1,\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Library Loop,1,1,\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Union Steps,0,1,\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Cafe Row,0,0,5\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Laundry Corner,1,1,\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Dorm Gate,1,1,\n2026-09-24,Thu,LAST,2026-09-24-LAST,23:50,Old Clinic,0,1,\n2026-09-24,Thu,DAY,2026-09-24-DAY,13:10,Library Loop,40,1,\n2026-09-24,Thu,DAY,2026-09-24-DAY,13:10,Union Steps,30,1,\n2026-09-24,Thu,DAY,2026-09-24-DAY,13:10,Cafe Row,33,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Library Loop,0,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Union Steps,0,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Cafe Row,6,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Laundry Corner,2,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Dorm Gate,0,1,\n2026-09-25,Fri,LAST,2026-09-25-LAST,23:50,Old Clinic,0,1,\n2026-09-25,Fri,DAY,2026-09-25-DAY,13:10,Library Loop,23,1,\n2026-09-25,Fri,DAY,2026-09-25-DAY,13:10,Union Steps,39,1,\n2026-09-25,Fri,DAY,2026-09-25-DAY,13:10,Cafe Row,28,1,\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Library Loop,0,1,\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Union Steps,1,1,\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Cafe Row,0,0,6\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Laundry Corner,1,1,\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Dorm Gate,0,1,\n2026-09-26,Sat,LAST,2026-09-26-LAST,23:50,Old Clinic,0,1,\n2026-09-26,Sat,DAY,2026-09-26-DAY,13:10,Library Loop,28,1,\n2026-09-26,Sat,DAY,2026-09-26-DAY,13:10,Union Steps,23,1,\n2026-09-26,Sat,DAY,2026-09-26-DAY,13:10,Cafe Row,33,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Library Loop,0,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Union Steps,0,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Cafe Row,0,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Laundry Corner,1,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Dorm Gate,0,1,\n2026-09-27,Sun,LAST,2026-09-27-LAST,23:50,Old Clinic,0,1,\n2026-09-27,Sun,DAY,2026-09-27-DAY,13:10,Library Loop,36,1,\n2026-09-27,Sun,DAY,2026-09-27-DAY,13:10,Union Steps,30,1,\n2026-09-27,Sun,DAY,2026-09-27-DAY,13:10,Cafe Row,28,1,\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Library Loop,0,1,\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Union Steps,1,1,\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Cafe Row,0,0,1\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Laundry Corner,2,1,\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Dorm Gate,0,1,\n2026-09-28,Mon,LAST,2026-09-28-LAST,23:50,Old Clinic,0,1,\n2026-09-28,Mon,DAY,2026-09-28-DAY,13:10,Library Loop,20,1,\n2026-09-28,Mon,DAY,2026-09-28-DAY,13:10,Union Steps,33,1,\n2026-09-28,Mon,DAY,2026-09-28-DAY,13:10,Cafe Row,28,1,\n"
const BAKED_CAMPUSOS := [{"id": "intro_python_01", "title": "Grade Calculator", "course": "CS 101 Intro to Python", "solution_file": "grade_calc.py", "starter_files": {"README.txt": "Intro to Python (CS 101) - Lab 1: Grade Calculator\nEdit grade_calc.py, then:  run grade_calc.py   and   submit intro_python_01\n\naverage([90, 80, 70])      -> 80.0   (average([]) -> 0)\nletter_grade(93)           -> \"A\"    (90 A, 80 B, 70 C, 60 D, else F)\ncount_passing([55, 70, 91], 60) -> 2  (scores >= cutoff)\nPassing this lab needs 70% of the (hidden) tests.\n", "grade_calc.py": "# Intro to Python - Lab 1: Grade Calculator\ndef average(scores):\n    # TODO: return the mean of scores, or 0 if the list is empty\n    return 0\n\n\ndef letter_grade(avg):\n    # TODO: 90+ A, 80+ B, 70+ C, 60+ D, otherwise F\n    return \"F\"\n\n\ndef count_passing(scores, cutoff):\n    # TODO: how many scores are >= cutoff?\n    return 0\n\n\nprint(letter_grade(average([90, 80, 70])))\n"}, "tests": [{"fn": "average", "args": [[90, 80, 70]], "expected": 80.0, "weight": 1}, {"fn": "average", "args": [[]], "expected": 0, "weight": 1}, {"fn": "average", "args": [[100]], "expected": 100.0, "weight": 1}, {"fn": "average", "args": [[1, 2]], "expected": 1.5, "weight": 1}, {"fn": "letter_grade", "args": [93], "expected": "A", "weight": 1}, {"fn": "letter_grade", "args": [89.9], "expected": "B", "weight": 1}, {"fn": "letter_grade", "args": [70], "expected": "C", "weight": 1}, {"fn": "letter_grade", "args": [60], "expected": "D", "weight": 1}, {"fn": "letter_grade", "args": [12], "expected": "F", "weight": 1}, {"fn": "count_passing", "args": [[55, 70, 91], 60], "expected": 2, "weight": 1}, {"fn": "count_passing", "args": [[], 60], "expected": 0, "weight": 1}, {"fn": "count_passing", "args": [[60, 60], 60], "expected": 2, "weight": 1}], "unlock_tool": "grade_checker", "unlock_description": "A phone/PC shortcut that checks your own grades against the LMS (HarborNet only)."}, {"id": "harbornet_diag_00", "title": "Ping Report", "course": "Curiosity Club: HarborNet Diagnostics", "solution_file": "diag.py", "starter_files": {"README.txt": "HarborNet Diagnostic 00 - read a ping report\nUse 'ping <host>' in the shell on lms/union/lab04/annex.harborstate.edu, then\nfinish diag.py:  reachable(results) takes [[host, \"up\"|\"down\"], ...] and returns\nthe sorted list of hosts that are up.  slowest(ms_by_host) returns the host with\nthe largest latency (or \"\" for an empty dict).\nsubmit harbornet_diag_00 when you're done. Fictional HarborNet hosts only.\n", "diag.py": "# HarborNet Diagnostic 00\ndef reachable(results):\n    # TODO: sorted list of hosts whose status is \"up\"\n    return []\n\n\ndef slowest(ms_by_host):\n    # TODO: name of the host with the highest latency, \"\" if empty\n    return \"\"\n\n\nprint(reachable([[\"lms.harborstate.edu\", \"up\"], [\"annex.harborstate.edu\", \"down\"]]))\n"}, "tests": [{"fn": "reachable", "args": [[["lms.harborstate.edu", "up"], ["annex.harborstate.edu", "down"]]], "expected": ["lms.harborstate.edu"], "weight": 1}, {"fn": "reachable", "args": [[["b", "up"], ["a", "up"]]], "expected": ["a", "b"], "weight": 1}, {"fn": "reachable", "args": [[]], "expected": [], "weight": 1}, {"fn": "reachable", "args": [[["x", "down"]]], "expected": [], "weight": 1}, {"fn": "slowest", "args": [{"a": 3, "b": 17, "c": 9}], "expected": "b", "weight": 1}, {"fn": "slowest", "args": [{}], "expected": "", "weight": 1}], "unlock_tool": "ping_sweep", "unlock_description": "Sweep every fictional HarborNet host and print a report."}]


const HARBOR_LAST_BUS_STARTER := "# Does the LAST bus run empty? Prove or disprove the dean.\n# rows: a list of dicts, every value is a string (like a raw CSV).\n# Hints: filter route == \"LAST\"; look at sensor_ok; manual_count is the driver's clipboard.\nfn analyze(rows) {\n    return {\"dean_avg\": 0.0, \"faulty_rows\": 0, \"corrected_avg_by_stop\": {}, \"busiest_stop\": \"\"}\n}\n"

const HARBOR_STARTERS := {
	"intro_python_01": "# Intro to Python - Lab 1: Grade Calculator (HarborScript)\nfn average(scores) {\n    # TODO: return the mean of scores, or 0 if the list is empty\n    return 0\n}\n\nfn letter_grade(avg) {\n    # TODO: 90+ A, 80+ B, 70+ C, 60+ D, otherwise F\n    return \"F\"\n}\n\nfn count_passing(scores, cutoff) {\n    # TODO: how many scores are >= cutoff?\n    return 0\n}\n\nprint(letter_grade(average([90, 80, 70])))\n",
	"harbornet_diag_00": "# HarborNet Diagnostic 00 (HarborScript)\nfn reachable(results) {\n    # TODO: sorted list of hosts whose status is \"up\"\n    return []\n}\n\nfn slowest(ms_by_host) {\n    # TODO: name of the host with the highest latency, \"\" if empty\n    return \"\"\n}\n\nprint(reachable([[\"lms.harborstate.edu\", \"up\"], [\"annex.harborstate.edu\", \"down\"]]))\n",
}


func baked_last_bus() -> Dictionary:
	return {
		"id": "last_bus", "title": "Does the last bus run empty?", "course": "CS 101 Intro to Python (Prof. Ada*)",
		"kind": "analyze_rows", "fn": "analyze", "shell": true, "brief": "\n".join(PackedStringArray(BAKED_LAST_BUS_MAIL)),
		"hints": BAKED_LAST_BUS_HINTS.duplicate(), "starters": {"python": BAKED_LAST_BUS_STARTER, "harbor": HARBOR_LAST_BUS_STARTER},
		"files": {"python": "last_bus_lab.py", "harbor": "last_bus_lab.harbor"}, "rows": parse_csv(BAKED_LAST_BUS_CSV),
		"weights": {"dean_avg": 0.2, "faulty_rows": 0.2, "busiest_stop": 0.3, "corrected_avg_by_stop": 0.3}, "pass_score": 0.75,
		"languages": ["python", "harbor"], "unlock_tool": "harbornet_transit_log_parser",
		"rewards": "Hermes' Ledger (harbornet_transit_log_parser) + 2 academy credits",
	}


func baked_campusos() -> Array:
	var out: Array = []
	for b in BAKED_CAMPUSOS:
		var l: Dictionary = (b as Dictionary).duplicate(true)
		var sol := str(l["solution_file"])
		var files: Dictionary = l["starter_files"]
		var brief := str(files.get("README.txt", ""))
		l["kind"] = "calls"
		l["languages"] = ["python", "harbor"]
		l["files"] = {"python": sol, "harbor": sol.get_basename() + ".harbor"}
		l["starters"] = {"python": str(files.get(sol, "")), "harbor": HARBOR_STARTERS.get(l["id"], harbor_stub(l["tests"]))}
		l["brief"] = brief
		l["hints"] = []
		l["shell"] = brief.contains("ping ") or brief.contains("in the shell")
		l["pass_percent"] = PASS_PERCENT
		l["rewards"] = "unlocks " + str(l["unlock_tool"])
		out.append(l)
	return out
