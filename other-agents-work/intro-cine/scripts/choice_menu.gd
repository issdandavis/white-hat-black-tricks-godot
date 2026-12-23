class_name ChoiceMenu
extends CanvasLayer
## Small "what does Jules do?" menu. Keys 1-4, up/down + E/Enter, or a gamepad.

signal chosen(index: int)

var panel: PanelContainer
var title_l: Label
var rows: Array[Label] = []
var options: Array = []
var sel := 0
var is_open := false
var _cool := 0.0

func _ready() -> void:
	layer = 8
	panel = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.03, 0.16, 0.9)
	sb.border_color = Color(0.2, 0.95, 1.0)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(12)
	sb.set_content_margin_all(16)
	panel.add_theme_stylebox_override("panel", sb)
	panel.anchor_left = 0.56
	panel.anchor_right = 0.96
	panel.anchor_top = 0.28
	panel.anchor_bottom = 0.28
	add_child(panel)
	var v := VBoxContainer.new()
	panel.add_child(v)
	title_l = Label.new()
	title_l.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3))
	title_l.add_theme_font_size_override("font_size", 20)
	title_l.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(title_l)
	for i in 7:   # v6: up to 7 options (gesture judging)
		var l := Label.new()
		l.add_theme_font_size_override("font_size", 23)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		v.add_child(l)
		rows.append(l)
		l.gui_input.connect(_row_input.bind(i))   # Dec 10 mobile: rows are tappable while touch controls are on
	panel.visible = false

func open(title: String, opts: Array) -> void:
	title_l.text = title
	options = opts
	sel = 0
	is_open = true
	_cool = 0.25
	panel.visible = true
	_refresh()

func close() -> void:
	is_open = false
	panel.visible = false

func _refresh() -> void:
	var touch := TouchControls.is_active()
	for i in rows.size():
		# Dec 10 mobile: generous tap rows with touch controls; desktop keeps the old click-through labels
		rows[i].mouse_filter = Control.MOUSE_FILTER_STOP if touch else Control.MOUSE_FILTER_IGNORE
		rows[i].custom_minimum_size.y = 56.0 if touch else 0.0
		rows[i].vertical_alignment = VERTICAL_ALIGNMENT_CENTER if touch else VERTICAL_ALIGNMENT_TOP
		rows[i].visible = i < options.size()
		if i < options.size():
			rows[i].text = ("▶ " if i == sel else "   ") + "%d. %s" % [i + 1, options[i]]
			rows[i].add_theme_color_override("font_color", Color(1.0, 0.35, 0.8) if i == sel else Color(0.9, 0.9, 1.0))

func pick(i: int) -> void:
	if not is_open or i < 0 or i >= options.size():
		return
	close()
	chosen.emit(i)

## Dec 10 mobile: a tap (touch -> emulated left click) on a row picks it. The open() cool-down (0.25 s) keeps one
## tap from also answering a menu that opens right after.
func _row_input(ev: InputEvent, i: int) -> void:
	if is_open and _cool <= 0.0 and TouchControls.is_active() and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		sel = i
		get_viewport().set_input_as_handled()
		pick(i)

func _process(delta: float) -> void:
	_cool -= delta
	if not is_open or _cool > 0.0:
		return
	if Input.is_action_just_pressed("ui_down") or Input.is_action_just_pressed("move_back"):
		sel = (sel + 1) % options.size()
		_refresh()
	elif Input.is_action_just_pressed("ui_up") or Input.is_action_just_pressed("move_forward"):
		sel = (sel - 1 + options.size()) % options.size()
		_refresh()
	elif Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("ui_accept"):
		pick(sel)

func _unhandled_key_input(event: InputEvent) -> void:
	if is_open and event is InputEventKey and event.pressed and _cool <= 0.0:
		var k: int = event.physical_keycode
		if k >= KEY_1 and k <= KEY_7:
			pick(k - KEY_1)
			get_viewport().set_input_as_handled()
