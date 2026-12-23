class_name IdeCodeView
extends CodeEdit
## The editor surface (MIT, original). It only DISPLAYS the core's buffer: every key goes to IdePanel.handle_key(),
## which turns it into an IdeCore command. Mouse clicks, drags and wheel scrolling stay native (caret placement,
## selection, scroll) and the resulting caret/selection is pushed back into the core.

var panel = null            # IdePanel
var _sync := false


func _ready() -> void:
	syntax_highlighter = IdeTheme.highlighter()
	gutters_draw_line_numbers = true
	minimap_draw = false
	wrap_mode = TextEdit.LINE_WRAPPING_NONE
	indent_size = 4
	indent_use_spaces = true
	context_menu_enabled = false
	drag_and_drop_selection_enabled = false     # text must only change through the core
	middle_mouse_paste_enabled = false
	virtual_keyboard_enabled = false
	shortcut_keys_enabled = false
	caret_blink = true
	highlight_current_line = true
	scroll_smooth = false
	caret_changed.connect(_on_caret_changed)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventKey and (event.pressed or event.echo):
		if panel != null and panel.handle_key(event):
			accept_event()
		elif event.keycode != KEY_ESCAPE:
			accept_event()             # never let a stray key edit the text natively


## Show a buffer from the core without echoing it back.
func show_buffer(b: IdeBuffer) -> void:
	_sync = true
	if b == null:
		if text != "":
			text = ""
		editable = false
		_sync = false
		return
	editable = true
	if text != b.text:
		var vs := scroll_vertical
		var hs := scroll_horizontal
		text = b.text
		scroll_vertical = vs
		scroll_horizontal = hs
	deselect()
	if b.has_selection():
		var a := b.offset_to_lc(b.anchor)
		var c := b.get_cursor_lc()
		select(a.x, a.y, c.x, c.y)
	var lc := b.get_cursor_lc()
	set_caret_line(lc.x, false)
	set_caret_column(lc.y, false)
	adjust_viewport_to_caret()
	_sync = false


func _on_caret_changed() -> void:
	if _sync or panel == null:
		return
	panel.view_caret_changed(self)
