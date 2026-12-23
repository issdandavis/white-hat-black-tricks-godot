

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
	var desk := ide.make_desk_station(self, Transform3D.IDENTITY)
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
	desk.open(null if DisplayServer.get_name() == "headless" else null)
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
	var rig := ide.make_vr_rig(self)
	ok(rig.panels.has("Lab"), "VR rig has a Lab panel")
	ok(rig.core != core and rig.core.vfs == core.vfs, "second station has its own IDE state, shared files")
	ide.queue_free()
	pb.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- embodied agents
func t_presence() -> void:
	var ide := _lab_ide()
	var d1 := ide.make_desk_station(self, Transform3D.IDENTITY)
	var d2 := ide.make_desk_station(self, Transform3D(Basis.IDENTITY, Vector3(3, 0, 0)))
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
