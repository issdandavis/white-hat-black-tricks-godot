class_name IdeLabPanel
extends PanelContainer
## Lab mode side panel (MIT, original): lab list, brief / objective, language choice (Python / HarborScript),
## Check, Hint, and the terminal pane for labs that used the old CampusOS terminal commands.
## Every button goes through core.execute(..., source), the same path as keyboard, VR, API and MCP.
## mode: "full" (brief + buttons + terminal), "brief" (brief + buttons), "terminal" (terminal only).

var core: IdeCore
var source := "kbm"
var mode := "full"
var brief: RichTextLabel
var result: Label
var title: Label
var list_box: VBoxContainer
var term_out: RichTextLabel
var term_in: LineEdit
var btn_py: Button
var btn_hs: Button
var btn_check: Button
var _labs_key := ""


func setup(c: IdeCore, opts := {}) -> IdeLabPanel:
	core = c
	source = str(opts.get("source", "kbm"))
	mode = str(opts.get("mode", "full"))
	name = "LabPanel"
	add_theme_stylebox_override("panel", IdeTheme.box(Color(0.05, 0.06, 0.1, 0.92), IdeTheme.TEAL, 1, 8, 8))
	custom_minimum_size = Vector2(330, 0)
	_build()
	core.event.connect(_on_event)
	refresh()
	return self


func _btn(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _build() -> void:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	add_child(v)
	title = Label.new()
	title.text = "LABS"
	title.add_theme_color_override("font_color", IdeTheme.GOLD)
	v.add_child(title)
	if mode != "terminal":
		list_box = VBoxContainer.new()
		v.add_child(list_box)
		brief = RichTextLabel.new()
		brief.bbcode_enabled = false
		brief.size_flags_vertical = Control.SIZE_EXPAND_FILL
		brief.custom_minimum_size = Vector2(0, 120)
		brief.scroll_active = true
		v.add_child(brief)
		var row := HBoxContainer.new()
		v.add_child(row)
		btn_py = _btn(row, "Python", func(): core.execute("lab_language", {"language": "python"}, source))
		btn_hs = _btn(row, "HarborScript", func(): core.execute("lab_language", {"language": "harbor"}, source))
		btn_check = _btn(row, "Check", func(): core.execute("lab_submit", {}, source))
		_btn(row, "Hint", func(): core.execute("lab_hint", {}, source))
		_btn(row, "Term", func(): _toggle_terminal())
		_btn(row, "Close", func(): core.execute("lab_close", {}, source))
		result = Label.new()
		result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		result.add_theme_color_override("font_color", IdeTheme.TEAL)
		v.add_child(result)
	if mode != "brief":
		term_out = RichTextLabel.new()
		term_out.scroll_following = true
		term_out.custom_minimum_size = Vector2(0, 110)
		term_out.size_flags_vertical = Control.SIZE_EXPAND_FILL if mode == "terminal" else Control.SIZE_FILL
		v.add_child(term_out)
		var tr := HBoxContainer.new()
		v.add_child(tr)
		var prompt := Label.new()
		prompt.text = "$"
		prompt.add_theme_color_override("font_color", IdeTheme.GOLD)
		tr.add_child(prompt)
		term_in = LineEdit.new()
		term_in.placeholder_text = "lab, mail, hint, submit, ping <host>, help"
		term_in.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		term_in.text_submitted.connect(_on_term_submit)
		tr.add_child(term_in)
		_btn(tr, "Send", func(): _on_term_submit(term_in.text))


func _toggle_terminal() -> void:
	if core.labs == null:
		return
	core.labs.terminal_open = not core.labs.terminal_open
	refresh()


func _on_term_submit(t: String) -> void:
	term_in.text = ""
	core.execute("terminal", {"command": t}, source)
	term_in.grab_focus()


func _on_event(n: String, _d: Dictionary) -> void:
	if n.begins_with("lab_") or n in ["terminal_output", "seat_changed"]:
		refresh()


func refresh() -> void:
	if core == null or core.labs == null:
		visible = false
		return
	var labs := core.labs
	var st := labs.status()
	var active := str(st["active"])
	visible = active != "" or labs.terminal_open or labs.panel_open
	if mode == "terminal":
		visible = true
	if list_box:
		var key := JSON.stringify(labs.list_labs()) + active
		if key != _labs_key:
			_labs_key = key
			for c in list_box.get_children():
				c.queue_free()
			for e in labs.list_labs():
				var id := str(e["id"])
				var b := _btn(list_box, "%s %s%s" % [">" if id == active else " ", e["title"], "  [passed]" if e["passed"] else ""],
					func(): core.execute("lab_start", {"lab": id}, source))
				b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if active == "":
		title.text = "LABS  (pick one, or type: lab)"
		if brief:
			brief.text = "Story labs live here now. Pick a lab above, or open the terminal and type  lab list."
		if term_out:
			_fill_term(labs)
		return
	title.text = "LAB: %s" % str(st["title"]).to_upper()
	if brief:
		brief.text = str(st["brief"])
		btn_py.disabled = str(st["language"]) == "python"
		btn_hs.disabled = str(st["language"]) == "harbor"
		btn_check.disabled = bool(st["checking"])
		var lr: Dictionary = st["last_result"]
		if lr.is_empty() or str(lr.get("lab", "")) != active:
			result.text = "Language: %s. Edit the file, then Check." % st["language"]
		elif lr.get("passed", false):
			result.text = "PASSED (%s). %s" % [lr.get("language", ""), lr.get("finding", "Unlocked: " + str(lr.get("unlock_tool", "")))]
		elif lr.has("score"):
			result.text = "Not yet. Score %.2f. %s" % [float(lr["score"]), lr.get("error", "")]
		elif lr.has("percent"):
			result.text = "Not yet. Grade %s (%.0f%%). %s" % [lr.get("grade", ""), float(lr["percent"]), lr.get("error", "")]
		else:
			result.text = "Not yet. %s" % lr.get("error", "")
	if term_out:
		term_out.visible = labs.terminal_open or mode == "terminal"
		term_in.get_parent().visible = term_out.visible
		_fill_term(labs)


func _fill_term(labs: IdeLabs) -> void:
	term_out.clear()
	for l in labs.term_lines.slice(maxi(0, labs.term_lines.size() - 200)):
		term_out.add_text(l + "\n")
