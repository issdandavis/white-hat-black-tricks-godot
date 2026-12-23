class_name ScannerHud
extends PanelContainer
## Dec 16 (Graphy 2): Book Scanner HUD bar matching the Gemini still. Same texts as Gadgets._ui_refresh().
## Usage: hud.set_state(title, counter, progress_0_1, status, status_color)

var title: Label
var counter: Label
var bar_bg: Panel
var bar_fill: Panel
var status: RichTextLabel
var _p := 0.0

func _ready() -> void:
	add_theme_stylebox_override("panel", preload("res://assets/props/dorm_workbench/ui/scanner_hud_panel.tres"))
	custom_minimum_size = Vector2(640, 0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	title = _lbl(v, 22, Color(0.55, 0.95, 0.9))
	counter = _lbl(v, 26, Color(1, 1, 1))
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(0, 12)
	v.add_child(holder)
	bar_bg = Panel.new()
	bar_bg.add_theme_stylebox_override("panel", _sb(Color(1, 1, 1, 0.12)))
	holder.add_child(bar_bg)
	bar_fill = Panel.new()
	bar_fill.add_theme_stylebox_override("panel", _sb(Color(0.4, 0.9, 1.0)))
	holder.add_child(bar_fill)
	holder.resized.connect(_layout_bar.bind(holder))
	status = RichTextLabel.new()
	status.bbcode_enabled = true
	status.fit_content = true
	status.scroll_active = false
	status.add_theme_font_size_override("normal_font_size", 22)
	v.add_child(status)

func _lbl(p: Node, s: int, c: Color) -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", s)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("shadow_offset_y", 2)
	p.add_child(l)
	return l

func _sb(c: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(4)
	return s

func _layout_bar(h: Control) -> void:
	var w := h.size.x * 0.72
	bar_bg.position = Vector2((h.size.x - w) * 0.5, 2)
	bar_bg.size = Vector2(w, 8)
	bar_fill.position = bar_bg.position
	bar_fill.size = Vector2(w * _p, 8)

func set_state(t: String, c: String, progress: float, s: String, sc := Color(1.0, 0.45, 0.4)) -> void:
	title.text = t
	counter.text = c
	_p = clampf(progress, 0.0, 1.0)
	# [E] renders as a small key cap
	var keycap := "[bgcolor=#e8e8e8][color=#111] E [/color][/bgcolor]"
	status.text = "[center][color=#%s]%s[/color][/center]" % [sc.to_html(false), s.replace("[E]", "[/color]" + keycap + "[color=#" + sc.to_html(false) + "]")]
	if bar_bg.get_parent():
		_layout_bar(bar_bg.get_parent())
