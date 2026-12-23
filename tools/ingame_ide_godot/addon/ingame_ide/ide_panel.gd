class_name IdePanel
extends PanelContainer
## IDE user interface (MIT, original), drawn inside a SubViewport (desk monitor, fullscreen, VR panels).
## layout: "full" (files + editor + output), "editor", "files", "output", "status" (the floating holo strip).
## Several panels can show one IdeCore at once (VR side panels); they all just render core state and send commands.

signal fullscreen_requested

var core: IdeCore
var layout := "full"
var source := "kbm"          # what the core records as the input source
var holo := false
var code: IdeCodeView
var tree: Tree
var out: RichTextLabel
var status: Label
var file_label: Label
var agent_chip: PanelContainer
var agent_label: Label
var run_btn: Button
var stop_btn: Button
var full_btn: Button
var hint: Label
var _dot: Control
var _pointer := Vector2(-1, -1)
var _pushing := false
var _out_seq := 0
var notes_path := "/README.txt"
var lab_panel: IdeLabPanel    # lab mode side panel (full layout)
var notes: RichTextLabel


func setup(c: IdeCore, opts := {}) -> IdePanel:
	core = c
	layout = str(opts.get("layout", "full"))
	source = str(opts.get("source", "kbm"))
	holo = bool(opts.get("holo", false))
	notes_path = str(opts.get("notes_path", notes_path))
	theme = IdeTheme.make_theme(holo, int(opts.get("font_size", 18)))
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_PASS
	_build()
	core.event.connect(_on_core_event)
	refresh_all()
	return self


func _build() -> void:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	if layout in ["full", "editor", "status"]:
		var top := HBoxContainer.new()
		top.add_theme_constant_override("separation", 10)
		v.add_child(top)
		var title := Label.new()
		title.text = "HARBORNET // IDE" if layout != "status" else "HARBORNET"
		title.add_theme_color_override("font_color", IdeTheme.GOLD)
		top.add_child(title)
		file_label = Label.new()
		file_label.add_theme_color_override("font_color", IdeTheme.TEAL)
		file_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		file_label.clip_text = true
		top.add_child(file_label)
		agent_chip = PanelContainer.new()
		agent_chip.add_theme_stylebox_override("panel", IdeTheme.box(Color(IdeTheme.GOLD, 0.18), IdeTheme.GOLD, 1, 10, 4))
		agent_label = Label.new()
		agent_label.add_theme_color_override("font_color", IdeTheme.GOLD)
		agent_chip.add_child(agent_label)
		agent_chip.visible = false
		top.add_child(agent_chip)
		if layout != "status":
			run_btn = _button(top, "Run", func(): core.execute("run", {}, source))
			stop_btn = _button(top, "Stop", func(): core.execute("stop", {}, source))
			full_btn = _button(top, "Full", func(): fullscreen_requested.emit())
			if core.labs != null:
				_button(top, "Labs", func(): _toggle_labs())
	if layout == "status":
		status = Label.new()
		status.add_theme_color_override("font_color", IdeTheme.TEAL)
		v.add_child(status)
	else:
		var body: Control
		if layout == "full":
			var hs := HSplitContainer.new()
			hs.size_flags_vertical = Control.SIZE_EXPAND_FILL
			v.add_child(hs)
			tree = _make_tree()
			tree.custom_minimum_size = Vector2(230, 0)
			hs.add_child(tree)
			var vs := VSplitContainer.new()
			vs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			hs.add_child(vs)
			code = _make_code()
			vs.add_child(code)
			out = _make_out()
			out.custom_minimum_size = Vector2(0, 150)
			vs.add_child(out)
			if core.labs != null:
				lab_panel = IdeLabPanel.new().setup(core, {"source": source, "mode": "full"})
				hs.add_child(lab_panel)
		elif layout == "editor":
			code = _make_code()
			v.add_child(code)
		elif layout == "files":
			_header(v, "FILES")
			tree = _make_tree()
			v.add_child(tree)
		elif layout == "notes":
			_header(v, "NOTES  " + notes_path)
			notes = _make_out()
			notes.scroll_following = false
			v.add_child(notes)
		elif layout == "output":
			_header(v, "OUTPUT")
			out = _make_out()
			v.add_child(out)
		if layout in ["full", "editor"]:
			var bar := HBoxContainer.new()
			v.add_child(bar)
			status = Label.new()
			status.add_theme_color_override("font_color", IdeTheme.DIM)
			status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			bar.add_child(status)
			hint = Label.new()
			hint.add_theme_color_override("font_color", IdeTheme.TEAL)
			bar.add_child(hint)
	_dot = Control.new()
	_dot.set_anchors_preset(Control.PRESET_FULL_RECT)
	_dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dot.top_level = true
	_dot.draw.connect(_draw_dot)
	add_child(_dot)


func _header(parent: Control, text: String) -> void:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", IdeTheme.GOLD)
	parent.add_child(l)


func _button(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _make_tree() -> Tree:
	var t := Tree.new()
	t.hide_root = true
	t.size_flags_vertical = Control.SIZE_EXPAND_FILL
	t.focus_mode = Control.FOCUS_NONE
	t.item_selected.connect(_on_tree_selected)
	return t


func _make_code() -> IdeCodeView:
	var c := IdeCodeView.new()
	c.panel = self
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return c


func _make_out() -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = false
	r.scroll_following = true
	r.selection_enabled = true
	r.size_flags_vertical = Control.SIZE_EXPAND_FILL
	r.focus_mode = Control.FOCUS_NONE
	return r


func focus_editor() -> void:
	if code:
		code.grab_focus()


# ---------- pointer dot (VR laser / desk mouse) ----------
func set_pointer(pos: Vector2) -> void:
	_pointer = pos
	if _dot:
		_dot.queue_redraw()


func _draw_dot() -> void:
	if _pointer.x < 0:
		return
	_dot.draw_circle(_pointer, 7.0, Color(IdeTheme.TEAL, 0.35))
	_dot.draw_circle(_pointer, 3.0, IdeTheme.GOLD)


# ---------- core -> view ----------
func refresh_all() -> void:
	_refresh_tree()
	_refresh_code()
	_refresh_status()
	_refresh_agent()
	_refresh_notes()
	if out:
		out.clear()
		for l in core.output:
			out.add_text(l + "\n")
	_out_seq = core.output_seq


func _on_core_event(name: String, data: Dictionary) -> void:
	match name:
		"buffer_changed", "active_changed":
			_refresh_code()
			_refresh_status()
		"cursor":
			if not _pushing:
				_refresh_code()
			_refresh_status()
		"files_changed", "saved":
			_refresh_tree()
			_refresh_notes()
			_refresh_status()
		"output":
			if out:
				var line := str(data.get("line", ""))
				if line.begins_with("!"):
					out.push_color(IdeTheme.ERROR)
					out.add_text(line + "\n")
					out.pop()
				elif line.begins_with(">") or line.begins_with("--"):
					out.push_color(IdeTheme.GOLD)
					out.add_text(line + "\n")
					out.pop()
				else:
					out.add_text(line + "\n")
		"output_cleared":
			if out:
				out.clear()
		"run_state":
			_refresh_status()
		"agent_activity":
			_refresh_agent()


func _refresh_notes() -> void:
	if notes == null:
		return
	var r := core.vfs.read(notes_path)
	notes.clear()
	notes.add_text(str(r["text"]) if r["ok"] else "(no notes at %s)" % notes_path)


func _refresh_code() -> void:
	if code:
		code.show_buffer(core.active_buffer())
	if file_label:
		var b := core.active_buffer()
		file_label.text = "" if b == null else (b.path + (" *" if b.dirty else ""))


func _refresh_tree() -> void:
	if tree == null:
		return
	tree.clear()
	var root := tree.create_item()
	var folders := {}
	for e in core.vfs.list():
		var p := str(e["path"])
		var parent := root
		var acc := ""
		var parts := p.split("/", false)
		for i in parts.size() - 1:
			acc += "/" + parts[i]
			if not folders.has(acc):
				var fi := tree.create_item(parent)
				fi.set_text(0, parts[i] + "/")
				fi.set_custom_color(0, IdeTheme.TEAL)
				fi.set_selectable(0, false)
				folders[acc] = fi
			parent = folders[acc]
		var it := tree.create_item(parent)
		it.set_text(0, parts[parts.size() - 1] + (" (ro)" if e["read_only"] else ""))
		it.set_metadata(0, p)
		if p == core.active_path:
			it.set_custom_color(0, IdeTheme.GOLD)


func _refresh_status() -> void:
	if status == null:
		return
	var b := core.active_buffer()
	var lc := b.get_cursor_lc() if b else Vector2i.ZERO
	var run := core.run_state
	if run == "error":
		run = "error: " + core.run_error.left(60)
	if layout == "status":
		status.text = "%s   run: %s   %s" % [core.active_path, run, ("agents: " + core.agent_summary()) if core.is_agent_active() else ""]
	else:
		status.text = "Ln %d, Col %d   %s   %s" % [lc.x + 1, lc.y + 1, run, "[%s]" % source]
	if run_btn:
		run_btn.disabled = core.run_state == "running"
		stop_btn.disabled = core.run_state != "running"


func _refresh_agent() -> void:
	if agent_chip == null:
		return
	agent_chip.visible = core.is_agent_active()
	agent_label.text = "AGENT  " + core.agent_summary()
	_refresh_status()


func _on_tree_selected() -> void:
	var it := tree.get_selected()
	if it and it.get_metadata(0) != null:
		core.execute("open_file", {"path": str(it.get_metadata(0))}, source)


# ---------- view -> core ----------
func view_caret_changed(view: IdeCodeView) -> void:
	var b := core.active_buffer()
	if b == null:
		return
	# caret_changed arrives deferred: skip echoes of what the core already has
	var vc := b.lc_to_offset(view.get_caret_line(), view.get_caret_column())
	if view.has_selection():
		var vo := b.lc_to_offset(view.get_selection_origin_line(), view.get_selection_origin_column())
		if b.has_selection() and b.anchor == vo and b.cursor == vc:
			return
	elif not b.has_selection() and b.cursor == vc:
		return
	_pushing = true
	if view.has_selection():
		core.execute("set_selection", {"start": {"line": view.get_selection_origin_line(), "col": view.get_selection_origin_column()},
			"end": {"line": view.get_caret_line(), "col": view.get_caret_column()}}, source)
	else:
		core.execute("set_cursor", {"line": view.get_caret_line(), "col": view.get_caret_column()}, source)
	_pushing = false


## Keyboard -> core command. Returns true when the key was used. Shared by desk, fullscreen and VR hardware keyboards.
func handle_key(ev: InputEventKey) -> bool:
	var ctrl := ev.ctrl_pressed or ev.meta_pressed
	var shift := ev.shift_pressed
	var k := ev.keycode
	if ctrl:
		match k:
			KEY_Z: return _cmd("redo" if shift else "undo")
			KEY_Y: return _cmd("redo")
			KEY_S: return _cmd("save_file")
			KEY_ENTER, KEY_KP_ENTER: return _cmd("run")
			KEY_PERIOD: return _cmd("stop")
			KEY_SPACE: return _cmd("complete")
			KEY_A: return _cmd("select_all")
			KEY_C, KEY_X:
				var r := core.execute("copy" if k == KEY_C else "cut", {}, source)
				if source == "kbm" and str(r.get("copied", "")) != "" and DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
					DisplayServer.clipboard_set(r["copied"])
				return true
			KEY_V:
				var t := core.clipboard
				if source == "kbm" and DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
					t = DisplayServer.clipboard_get()
				return _cmd("paste", {"text": t})
			KEY_LEFT: return _cmd("move", {"dir": "word_left", "select": shift})
			KEY_RIGHT: return _cmd("move", {"dir": "word_right", "select": shift})
			KEY_HOME: return _cmd("move", {"dir": "doc_start", "select": shift})
			KEY_END: return _cmd("move", {"dir": "doc_end", "select": shift})
		return false
	match k:
		KEY_BACKSPACE: return _cmd("backspace")
		KEY_DELETE: return _cmd("delete")
		KEY_ENTER, KEY_KP_ENTER: return _cmd("newline")
		KEY_TAB:
			var b := core.active_buffer()
			if b and IdeCore.SNIPPETS.has(b.word_before_cursor()):
				return _cmd("expand_snippet")
			return _cmd("insert_text", {"text": "    "})
		KEY_LEFT: return _cmd("move", {"dir": "left", "select": shift})
		KEY_RIGHT: return _cmd("move", {"dir": "right", "select": shift})
		KEY_UP: return _cmd("move", {"dir": "up", "select": shift})
		KEY_DOWN: return _cmd("move", {"dir": "down", "select": shift})
		KEY_HOME: return _cmd("move", {"dir": "home", "select": shift})
		KEY_END: return _cmd("move", {"dir": "end", "select": shift})
		KEY_PAGEUP: return _cmd("move", {"dir": "page_up", "select": shift})
		KEY_PAGEDOWN: return _cmd("move", {"dir": "page_down", "select": shift})
		KEY_ESCAPE: return false
	if ev.unicode >= 32:
		var r := core.execute("insert_text", {"text": char(ev.unicode)}, source)
		_update_hint()
		return r["ok"]
	return false


func _cmd(cmd: String, a: Dictionary = {}) -> bool:
	core.execute(cmd, a, source)
	return true


func _update_hint() -> void:
	if hint == null:
		return
	var b := core.active_buffer()
	var pre := b.word_before_cursor() if b else ""
	if pre.length() < 2:
		hint.text = ""
		return
	var cands := core.completions(pre, b.text)
	hint.text = ("Ctrl+Space: " + ", ".join(PackedStringArray(cands.slice(0, 4)))) if not cands.is_empty() else ""


func _toggle_labs() -> void:
	if core.labs == null:
		return
	if core.labs.active == "":
		core.labs.panel_open = not core.labs.panel_open
		core.labs.terminal_open = core.labs.panel_open
	else:
		core.execute("lab_close", {}, source)
	if lab_panel:
		lab_panel.refresh()
