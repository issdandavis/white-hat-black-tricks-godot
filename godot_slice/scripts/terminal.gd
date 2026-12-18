class_name CampusTerminal
extends CanvasLayer
## Jules's in-world PC: a CampusOS terminal. Sandbox only, fictional data,
## no real network. Commands are routed to the Python backend via CampusBridge.

signal closed

const STARTER := """import statistics

def analyze(rows):
    # rows: list of dicts, every value is a string (like a raw CSV).
    # The dean says the last bus runs "empty". Prove or disprove it.
    # Hints: filter route == "LAST"; look at sensor_ok; manual_count is the driver's clipboard.
    return {"dean_avg": 0.0, "faulty_rows": 0, "corrected_avg_by_stop": {}, "busiest_stop": ""}
"""

var bridge: CampusBridge
var panel: PanelContainer
var output: RichTextLabel
var input: LineEdit
var editor: CodeEdit
var editor_box: VBoxContainer
var is_open := false
var host: Node = null          # main.gd (for the fixed-clock workshop)
var essay_mode := false
var revise_mode := false      # v7: the one chance to revise after the hearing
var lab_code := STARTER
var editor_label: Label
var profile_override := ""   # only used by automated screenshots, so they don't touch your save

# v6 step 5 (gameplay brief §2): lab brief "mail", an oracle hint ladder (no penalty), and sounds
const LAB_MAIL := [
	"[color=#ffd84a]From:[/color] Prof. Ada* (CS 101)    [color=#ffd84a]Subject:[/color] Lab 1, 'Does the last bus run empty?'",
	"Jules, the dean says the LAST bus averages under one rider per stop and wants to cut it.",
	"The rider counter by the door has been flaky for weeks. The driver keeps a clipboard tally (manual_count).",
	"Write analyze(rows): the dean's average, how many LAST rows had a broken sensor, the corrected average",
	"per stop (use the clipboard where the sensor failed), and the busiest stop. Then [b]submit[/b].",
	"Stuck? Type [b]hint[/b]. The oracles are free. (No grade penalty, I promise. -A.)"]
const HINTS := [
	"The Oracle of Delphi says: only rows where [b]route == \"LAST\"[/b] count. Every value is a string, so int() the numbers.",
	"The Oracle of Dodona says: the dean's number is the plain mean of [b]boardings[/b] over those LAST rows, rounded to 2 places.",
	"The Oracle of Siwa says: a row with [b]sensor_ok == \"0\"[/b] is the broken counter. Count those for faulty_rows.",
	"The Oracle of Gary-from-IT says: for the corrected numbers, use [b]manual_count[/b] on the broken rows (when it isn't blank), then average per stop.",
	"The last oracle (it's a pigeon) says: busiest_stop is the stop with the biggest corrected average. max(d, key=d.get). Coo."]
var hints_used := 0

func _sfx(name: String, db := -4.0) -> void:
	if host and host.amb:
		host.amb.play("res://audio/sfx/lab/%s.ogg" % name, db)

func _ready() -> void:
	layer = 10
	bridge = CampusBridge.new()
	add_child(bridge)
	bridge.finished.connect(_on_bridge)
	_build_ui()
	panel.visible = false

func _style(bg: Color, border: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(12)
	return sb

func _build_ui() -> void:
	panel = PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _style(Color(0.04, 0.03, 0.12, 0.96), Color(0.2, 0.95, 1.0)))
	panel.anchor_left = 0.06
	panel.anchor_right = 0.94
	panel.anchor_top = 0.06
	panel.anchor_bottom = 0.94
	add_child(panel)
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["DejaVu Sans Mono", "Consolas", "Menlo", "monospace"])
	var v := VBoxContainer.new()
	panel.add_child(v)
	var title := Label.new()
	title.text = "  CampusOS v0.1  ·  Jules's PC  ·  SANDBOX (fake files, no real network)      [Esc] close"
	title.add_theme_color_override("font_color", Color(1.0, 0.3, 0.8))
	title.add_theme_font_override("font", font)
	v.add_child(title)
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	output = RichTextLabel.new()
	output.bbcode_enabled = true
	output.scroll_following = true
	output.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	output.size_flags_vertical = Control.SIZE_EXPAND_FILL
	output.add_theme_font_override("normal_font", font)
	output.add_theme_font_override("bold_font", font)
	output.add_theme_font_size_override("normal_font_size", 15)
	output.add_theme_color_override("default_color", Color(0.6, 1.0, 0.95))
	h.add_child(output)
	editor_box = VBoxContainer.new()
	editor_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	editor_box.visible = false
	h.add_child(editor_box)
	var el := Label.new()
	editor_label = el
	el.text = "last_bus_lab.py  —  edit, then type `submit`"
	el.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3))
	editor_box.add_child(el)
	editor = CodeEdit.new()
	editor.text = STARTER
	editor.size_flags_vertical = Control.SIZE_EXPAND_FILL
	editor.add_theme_font_override("font", font)
	editor.add_theme_font_size_override("font_size", 14)
	editor.gutters_draw_line_numbers = true
	editor.indent_automatic = true
	editor_box.add_child(editor)
	input = LineEdit.new()
	input.placeholder_text = "type a command (try: help)"
	input.add_theme_font_override("font", font)
	input.add_theme_stylebox_override("normal", _style(Color(0.08, 0.05, 0.2), Color(1.0, 0.3, 0.8)))
	input.text_submitted.connect(_on_command)
	v.add_child(input)
	_println("[color=#ff4fd8]Welcome home, Jules.[/color] Fresh apartment, fresh shell.")
	_println("Type [b]help[/b] to see what this box can do. You have [b]1 new mail[/b] (type [b]mail[/b]).")

func open() -> void:
	is_open = true
	panel.visible = true
	input.grab_focus()
	bridge.request("health_quiet", "/health")

func close() -> void:
	if essay_mode or revise_mode:
		_done()   # leaving the PC hands the draft in; the fixed clock still ends at 11:00
	is_open = false
	panel.visible = false
	input.release_focus()
	editor.release_focus()
	closed.emit()

func _unhandled_input(event: InputEvent) -> void:
	if is_open and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()

func _input(event: InputEvent) -> void:
	if is_open and event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		close()
		get_viewport().set_input_as_handled()

func _println(s: String) -> void:
	output.append_text(s + "\n")

func run_command(cmd: String) -> void:
	_on_command(cmd)

func _on_command(raw: String) -> void:
	input.text = ""
	var cmd := raw.strip_edges()
	if cmd == "":
		return
	_println("[color=#ffd84a]jules@harbor:~$[/color] " + cmd)
	var parts := cmd.split(" ", false)
	match parts[0].to_lower():
		"help":
			_println("  [b]status[/b]    is CampusOS (the Python backend) running?")
			_println("  [b]mail[/b]      read Prof. Ada*'s lab brief")
			_println("  [b]lab[/b]       open the Intro to Python lab: 'The last bus runs empty?'")
			_println("  [b]hint[/b]      ask an oracle for the next hint (free, no penalty)")
			_println("  [b]submit[/b]    send your lab code to the grader (runs in the sandbox)")
			_println("  [b]transit[/b]   run harbornet_transit_log_parser (unlocks when you pass the lab)")
			_println("  [b]run[/b] EXPR  evaluate tiny Python in the sandbox, e.g.  run 6*7")
			_println("  [b]workshop[/b]  Summer Writing Workshop, 10:00-11:00 (fixed clock: ends at 11 sharp)")
			_println("  [b]done[/b]      hand in your workshop draft")
			_println("  [b]evidence[/b]  your evidence notebook (cards for the hearing)")
			_println("  [b]schedule[/b]  today's classes      [b]license[/b]  your credits + Dive license")
			_println("  [b]web[/b]       HarborNet browser (offline, in-game sites only)   [b]web N[/b] open site N")
			_println("  [b]clear[/b]     clear the screen      [b]exit[/b]  close the PC")
		"status":
			bridge.request("health", "/health")
		"lab":
			if essay_mode:
				_println("Finish the workshop first (type [b]done[/b]).")
				return
			editor_box.visible = true
			_println("Lab open on the right. The dean says the last bus averages under one rider per stop.")
			_println("Your job: find who the headline number left out. Then type [b]submit[/b].")
		"mail":
			for l in LAB_MAIL:
				_println(l)
			if host and int(host.state.flags.get("workshops", 0)) > 0 and not bool(host.state.flags.get("hearing_done", false)):
				_println("")
				_println("[color=#ffd84a]From:[/color] Student Union office    [color=#ffd84a]Subject:[/color] HEARING NOTICE: the last-bus question")
				_println("The Summer Hearing sits in the Student Union (Learning Commons lobby, College Hill), 1:00 to 6:00 PM. Bring evidence you actually found.")
		"hint":
			if hints_used >= HINTS.size():
				_println("  The oracles are out of hints. (They said you've got this.)")
			else:
				_println("  [color=#9fe8ff]%s[/color]" % HINTS[hints_used])
				hints_used += 1
				_sfx("lab_hint_oracle", -6.0)
				if host:
					host.state.flags["lab_hints"] = hints_used
		"schedule", "classes":
			if host and host.academy:
				for l in host.academy.schedule_text().split("\n"):
					_println("  " + l)
		"license", "credits":
			if host and host.academy:
				var ac = host.academy
				_println("  [color=#ffd84a]DIVE LICENSE: %s[/color] · %d credits" % [ac.license_name(), ac.credits()])
				_println("  TRAINEE: Training Room sim · CADET (%d credits): Pixel Arcade Neon Joust · FULL DIVER (%d): Aethermoor" % [ac.CADET_AT, ac.FULL_AT])
				_println("  Credits: pass a class (+1), writing workshop (+1), the Python lab (+2), the hearing (+2).")
		"evidence", "notebook":
			_evidence_list()
		"workshop":
			_workshop()
		"done":
			_done()
		"submit":
			if essay_mode:
				_println("That's your essay — type [b]done[/b] to hand it in.")
				return
			_println("Submitting to the sandbox grader...")
			bridge.request("lab", "/lab/submit", _with_profile({"code": editor.text}))
		"transit":
			bridge.request("transit", "/tool/transit", _with_profile({}))
		"run":
			var expr := cmd.substr(4)
			bridge.request("run", "/run", {"code": "def f():\n    return " + expr + "\n", "entry": "f", "args": []})
		"web", "surf", "browse", "go":
			web(parts[1] if parts.size() > 1 else "")
		"scans", "scan":   # Dec 16: books scanned with the Book Scanner gadget (fictional, local)
			var which := parts[1] if parts.size() > 1 else ""
			if host and host.get("gadgets") and host.gadgets:
				for l in host.gadgets.scans_text(which):
					_println(l)
			else:
				_println("  scanner offline")
		"brews", "brew":   # Dec 17: dorm chemistry set brews
			if host and host.get("gadgets") and host.gadgets:
				for l in host.gadgets.brews_text():
					_println(l)
			else:
				_println("  chem bench offline")
		"clear":
			output.clear()
		"exit", "quit", "logout":
			close()
		_:
			_println("  not a command here. try [b]help[/b]")

func _workshop() -> void:
	if host == null:
		_println("Workshop isn't available here.")
		return
	var msg: String = host.beats.workshop_start()
	if msg != "":
		_println("[color=#ffb84a]%s[/color]" % msg)
		return
	essay_mode = true
	lab_code = editor.text
	editor_box.visible = true
	editor_label.text = "essay_draft.txt  —  workshop 10:00-11:00 · clock is FIXED, take your time · type `done`"
	var e: String = host.state.essay
	editor.text = e if e != "" else Beats.ESSAY_PROMPT
	_println("[color=#ff4fd8]Summer Writing Workshop[/color] is live. Prompt: [i]Should Harbor State cut the last bus?[/i]")
	_println("Fixed-clock rule: the workshop ends at 11:00 no matter how long you sit here. Lunch is safe.")

## v7: the hearing's one revision. Opens the essay with the evidence you found listed.
func open_revise(cards: Array) -> void:
	revise_mode = true
	lab_code = editor.text
	editor_box.visible = true
	editor_label.text = "essay_REVISION.txt  —  your one chance to revise · type `done` (or close the PC) to hand it in"
	var e: String = host.state.essay
	var tail := "\n\n--- REVISION (one chance) ---\nWhich card answers WHICH claim? Claim 1 'nobody rides it': the riders or the clipboard count. Claim 2 'the sensor is accurate': the sensor drop or the clipboard count.\nWrite who the count left out, and how you know:\n"
	for c in cards:
		tail += "  >> %s\n" % c["label"]
	if cards.is_empty():
		tail += "  (no evidence cards yet: ride the last bus, ask the driver, run the parser)\n"
	editor.text = (e if e != "" else "Should Harbor State cut the last bus?\n") + tail
	_println("[color=#ff4fd8]Revision[/color]: the cards you found are highlighted below. You get ONE revision.")
	for c in cards:
		_println("  [color=#ffd84a]>> %s[/color]" % c["label"])
	open()

func _done() -> void:
	if revise_mode:
		revise_mode = false
		var txt := editor.text
		editor.text = lab_code
		editor_label.text = "last_bus_lab.py  —  edit, then type `submit`"
		editor_box.visible = false
		is_open = false
		panel.visible = false
		input.release_focus()
		editor.release_focus()
		closed.emit()
		host.hearing.revise_done(txt)
		return
	if not essay_mode:
		_println("Nothing to hand in. (Try [b]workshop[/b] between 10:00 and 11:00.)")
		return
	essay_mode = false
	var fb: String = host.beats.workshop_done(editor.text)
	editor.text = lab_code
	editor_label.text = "last_bus_lab.py  —  edit, then type `submit`"
	editor_box.visible = false
	_println("[color=#7dff7a]%s[/color]" % fb)

func _evidence_list() -> void:
	if host == null:
		return
	_println("[color=#ff4fd8]EVIDENCE NOTEBOOK[/color] (for the Student Union hearing)")
	for e in host.hearing.evidence_defs:
		var have: bool = e["id"] in host.state.evidence
		_println("  %s [color=%s]%s[/color]  [color=#888](%s)[/color]" % ["[color=#7dff7a]✔[/color]" if have else "[color=#888]·[/color]", "#ffd84a" if have else "#777777", e["label"] if have else "???  (not found yet)", {"ride": "ride the last bus", "parser": "run the parser (transit)", "interview": "ask the driver"}.get(e["source"], "")])

func _with_profile(d: Dictionary) -> Dictionary:
	if profile_override != "":
		d["profile"] = profile_override
	return d

func _offline(data: Dictionary) -> void:
	_sfx("lab_offline_deflate", -8.0)
	_println("[color=#ff7a7a]CampusOS is offline[/color] (%s)." % data.get("error", "no connection"))
	_println("  On the computer running the game, open a terminal in the college-hacker-game folder and run:")
	_println("  [b]python3 -m campus_os serve[/b]   then try again. (Nothing else is affected.)")

func _on_bridge(tag: String, ok: bool, data: Dictionary) -> void:
	if data.get("offline", false):
		if tag != "health_quiet":
			_offline(data)
		else:
			_println("[color=#888]( CampusOS backend not detected yet — type status for help )[/color]")
		return
	match tag:
		"health", "health_quiet":
			_println("[color=#7dff7a]CampusOS online[/color] · service=%s" % data.get("service", "?"))
		"lab":
			if data.has("error") and not data.has("passed"):
				_println("[color=#ff7a7a]%s[/color]" % str(data))
				return
			var score := float(data.get("score", 0.0))
			_println("Score: [b]%.2f[/b]   passed: %s" % [score, str(data.get("passed", false))])
			var checks: Dictionary = data.get("checks", {})
			for k in checks:
				_println("  %s %s" % ["[color=#7dff7a]✔[/color]" if checks[k] else "[color=#ff7a7a]✘[/color]", k])
			if data.has("error"):
				_println("  sandbox said: %s %s" % [data.get("error"), data.get("detail", "")])
			var rec: Dictionary = data.get("receipt", {})
			if rec.has("finding"):
				_println("EVIDENCE: [color=#ffd84a]%s[/color]" % rec["finding"])
			if data.get("passed", false):
				_println("[color=#ff4fd8]★ NEW ARTIFACT ACQUIRED ★[/color]  [b]Hermes' Ledger[/b]  [color=#888](a.k.a. harbornet_transit_log_parser)[/color]")
				_println("[color=#ff4fd8]TOOL UNLOCKED: harbornet_transit_log_parser[/color]  (type transit)")
				_sfx("lab_artifact_acquired", -2.0)
				if host and host.academy and host.academy.award(2, "Intro to Python lab (green suite)", "python_lab"):
					MacroSkills.record(host.state, "python_lab", host.clock.day)
			else:
				_sfx("lab_fail_funny", -5.0)
				if hints_used < HINTS.size():
					_println("  Not yet! Type [b]hint[/b] for a free nudge from the oracles.")
		"transit":
			if data.get("locked", false) or not data.get("ok", false):
				_println("[color=#ffb84a]%s[/color]" % data.get("message", "locked"))
			else:
				_println("[color=#9fe8ff]%s[/color]" % data.get("summary", ""))
				if host and host.hearing.add_evidence("sensor_drop"):
					_println("[color=#ff4fd8]EVIDENCE CARD[/color] added to your notebook: %s" % host.hearing.def_of("sensor_drop")["label"])
		"run":
			if data.get("ok", false):
				_println("  => %s" % str(data.get("result")))
			else:
				_println("  [color=#ff7a7a]%s[/color] %s" % [data.get("error", "error"), data.get("detail", "")])

# ------------------------------------------------------------------ HarborNet (Dec 12)
## The in-game web: a handful of fictional Harbor End sites, all text baked in here. No network access at
## all (it never touches the CampusOS bridge either). Opened from the PC or from Jules's laptop ([L]).
const SITES := [
	["harbornet.home", "HarborNet · home", ["Good morning, Harbor End. 61°F, fog lifting by noon.", "Trending: SAVE THE LAST BUS petition passes 400 names.", "Sites: type [b]web 1[/b] .. [b]web 6[/b]"]],
	["cafe-row.coffee", "Cafe Row Coffee", ["Open 06:00-23:00 · latte 4 · drip 3 · Mara's mystery muffin ?", "\"The window table is reserved for Rook. It has always been reserved for Rook.\""]],
	["pixelarcade.gg", "Pixel Arcade · high scores", ["NEON JOUST  1. JUL 48,200   2. KIP 47,950   3. ??? 12", "Wi-Fi status: [color=#7dff7d]UP[/color] (thanks, whoever swapped the amber cable)"]],
	["harborstate.edu/board", "Harbor State · student board", ["SELLING: mini fridge, smells fine now.", "LOST: one (1) ferret named Professor. Answers to 'Professor'.", "Band needs drummer (no drums pls)."]],
	["transit.harbor", "Harbor Transit", ["Loop: Cafe Row · College Hill · Larkspur · Cedar Spur · Ferry Landing", "Last bus from Cafe Row 23:45. Buses now drive on the right. You're welcome."]],
	["pawnbook.harbor", "Harbor Pawn & Loan · listings", ["Electric guitar, 3 strings, character: $25", "Trophy: 'Most Improved 2009' (whose? unknown): $4", "Laptops: SOLD OUT (one lucky first-year got the last one)"]],
	["gigs.harbor", "Harbor Gigs", ["ROOK*: fix arcade router · $20 · [color=#7dff7d]DONE[/color]", "NOODLE BAR: tablet keeps rebooting mid-order · $25 · open", "COPY + PRINT 24H: printer 'possessed' · $15 · open"]],
]
var web_visits: Array = []

func web(which: String) -> void:
	var i := 0
	if which != "":
		if which.is_valid_int():
			i = clampi(int(which), 0, SITES.size() - 1)
		else:
			for k in SITES.size():
				if str(SITES[k][0]).begins_with(which.to_lower()):
					i = k
	var site: Array = SITES[i]
	_println("[color=#9fe8ff]━━ %s ━━[/color]  [color=#888]harbornet://%s[/color]" % [site[1], site[0]])
	for l in site[2]:
		_println("  " + str(l))
	if i == 0:
		for k in range(1, SITES.size()):
			_println("  [b]%d[/b]  %s  [color=#888]%s[/color]" % [k, SITES[k][1], SITES[k][0]])
	web_visits.append(str(site[0]))
	if host and host.get("free_loop") and host.free_loop:
		host.free_loop.on_surf(str(site[0]))

## Open straight onto HarborNet (Jules's laptop).
func open_web() -> void:
	open()
	_println("[color=#ff4fd8]laptop[/color] · HarborNet (in-game web, offline)")
	web("")
