class_name SaoBuildHud
extends CanvasLayer
## Floating SAO-style Build Mode HUD: a frosted dark-glass menu panel (crisp #5CE1E6 border, soft glow) on the left
## with STRUCTURES / PROPS tabs, an arc of hotbar rows (1-6) with a glowing active-selection pill, SNAP / ROTATE /
## UNDO / SAVE TO WORLD rows, a status card bottom-right, a diamond crosshair, and Cardinal-style toasts
## ("[SYSTEM] Structure materialized - 12 pieces saved"). Pure drawing (no theme, no fonts to ship), 1280x720 base.
## MIT License - original code for White Hat, Black Tricks.

const CYAN := Color("#5CE1E6")
const CYAN_DIM := Color(0.361, 0.882, 0.902, 0.55)
const INK := Color(0.03, 0.06, 0.08)
const WHITE := Color(0.93, 0.98, 1.0)
const RED := Color(0.95, 0.27, 0.32)
const AMBER := Color(1.0, 0.68, 0.25)
const PANEL_POS := Vector2(22, 92)
const PANEL_SIZE := Vector2(272, 476)
const ROW_H := 38.0
const ROWS := 6
const PAD := 12.0

var root: Control
var menu: Control
var panel: ColorRect
var status_panel: ColorRect
var toast_box: Control
var toast_panel: ColorRect
var toast_text := ""
var font: Font
var state := {}
var _toast_tw: Tween
var _t := 0.0
var _styles := {}

func _ready() -> void:
	layer = 20
	font = ThemeDB.fallback_font
	root = Control.new()
	root.name = "SaoHudRoot"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	panel = _glass(PANEL_POS, PANEL_SIZE)
	status_panel = _glass(Vector2.ZERO, Vector2(340, 70))
	menu = Control.new()
	menu.name = "Menu"
	menu.set_anchors_preset(Control.PRESET_FULL_RECT)
	menu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.draw.connect(_draw_menu)
	root.add_child(menu)
	toast_box = Control.new()
	toast_box.name = "Toast"
	toast_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_box.modulate.a = 0.0
	root.add_child(toast_box)
	toast_panel = _glass(Vector2.ZERO, Vector2(560, 44), toast_box)
	var tl := Control.new()
	tl.set_anchors_preset(Control.PRESET_FULL_RECT)
	tl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tl.draw.connect(_draw_toast.bind(tl))
	toast_box.add_child(tl)
	_layout()
	get_viewport().size_changed.connect(_layout)

func _process(delta: float) -> void:
	_t += delta
	if visible:
		menu.queue_redraw()

func _vp() -> Vector2:
	return root.get_viewport_rect().size if root and root.is_inside_tree() else Vector2(1280, 720)

func _layout() -> void:
	var vs := _vp()
	_place_glass(status_panel, Vector2(vs.x - 22 - 340, vs.y - 22 - 70), Vector2(340, 70))
	var tw := clampf(font.get_string_size(toast_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 64, 300, vs.x - 80)
	_place_glass(toast_panel, Vector2((vs.x - tw) / 2.0, 26), Vector2(tw, 44))

func _glass(pos: Vector2, size: Vector2, parent: Node = null) -> ColorRect:
	var cr := ColorRect.new()
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = preload("shaders/sao_glass.gdshader")
	cr.material = m
	(parent if parent else root).add_child(cr)
	_place_glass(cr, pos, size)
	return cr

func _place_glass(cr: ColorRect, pos: Vector2, size: Vector2) -> void:
	cr.position = pos - Vector2(PAD, PAD)
	cr.size = size + Vector2(PAD, PAD) * 2.0
	(cr.material as ShaderMaterial).set_shader_parameter("rect_size", cr.size)
	(cr.material as ShaderMaterial).set_shader_parameter("pad", PAD)

## state keys: category, items [{label, icon}], selected, snap_text, rot_text, count, valid, reason,
## piece_label, level_text, kit (bool), undo (int), active (bool)
func refresh(st: Dictionary) -> void:
	state = st
	if menu:
		menu.queue_redraw()

func toast(text: String, seconds := 2.6) -> void:
	toast_text = text
	if toast_box == null:
		return
	_layout()
	for c in toast_box.get_children():
		if c is Control:
			(c as Control).queue_redraw()
	if _toast_tw and _toast_tw.is_valid():
		_toast_tw.kill()
	_toast_tw = create_tween()
	_toast_tw.tween_property(toast_box, "modulate:a", 1.0, 0.18)
	_toast_tw.tween_interval(seconds)
	_toast_tw.tween_property(toast_box, "modulate:a", 0.0, 0.45)

# ------------------------------------------------------------------ drawing

func _style(key: String, bg: Color, border: Color, bw: int, radius: int) -> StyleBoxFlat:
	if not _styles.has(key):
		var s := StyleBoxFlat.new()
		s.bg_color = bg
		s.border_color = border
		s.set_border_width_all(bw)
		s.set_corner_radius_all(radius)
		s.anti_aliasing = true
		_styles[key] = s
	return _styles[key]

func _text(c: CanvasItem, pos: Vector2, t: String, size: int, col: Color, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0) -> void:
	c.draw_string(font, pos, t, align, width, size, col)

func _draw_menu() -> void:
	var c := menu
	var x0 := PANEL_POS.x
	var y0 := PANEL_POS.y
	var w := PANEL_SIZE.x
	var pulse := 0.5 + 0.5 * sin(_t * 3.0)
	_text(c, Vector2(x0 + 16, y0 + 22), "SYSTEM CALL :: CARDINAL BUILD", 11, CYAN_DIM)
	_text(c, Vector2(x0 + 16, y0 + 50), "BUILD MODE", 24, WHITE)
	_diamond(c, Vector2(x0 + w - 26, y0 + 41), 7.0, CYAN, true, 0.55 + 0.45 * pulse)
	c.draw_line(Vector2(x0 + 16, y0 + 62), Vector2(x0 + w - 16, y0 + 62), CYAN_DIM, 1.0, true)
	# category tabs
	var cat := String(state.get("category", "structures"))
	var tabs := [["STRUCTURES", "structures"], ["PROPS", "props"]]
	for i in 2:
		var r := Rect2(x0 + 16 + i * 124, y0 + 72, 116, 26)
		var on: bool = tabs[i][1] == cat
		c.draw_style_box(_style("tab_on" if on else "tab_off", CYAN if on else Color(CYAN, 0.04), CYAN, 1, 13), r)
		_text(c, Vector2(r.position.x, r.position.y + 18), tabs[i][0], 12, INK if on else CYAN, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	# hotbar rows (arc)
	var items: Array = state.get("items", [])
	var sel := int(state.get("selected", 0))
	var page := int(sel / float(ROWS))
	var pages := maxi(1, ceili(items.size() / float(ROWS)))
	if pages > 1:
		_text(c, Vector2(x0 + w - 60, y0 + 116), "%d/%d" % [page + 1, pages], 11, CYAN_DIM, HORIZONTAL_ALIGNMENT_RIGHT, 44)
	for i in ROWS:
		var idx := page * ROWS + i
		if idx >= items.size():
			break
		var it: Dictionary = items[idx]
		var arc := 12.0 * pow((i - 2.5) / 2.5, 2.0)
		var ry := y0 + 124 + i * ROW_H
		var r := Rect2(x0 + 12 + arc, ry, w - 24 - arc, ROW_H - 6)
		var active := idx == sel
		if active:
			for k in 3:   # soft glow behind the pill
				var g := r.grow(2.0 + k * 2.5)
				c.draw_style_box(_style("glow%d" % k, Color(CYAN, 0.0), Color(CYAN, (0.22 - k * 0.06) * (0.7 + 0.3 * pulse)), 2, 16 + k * 2), g)
			c.draw_style_box(_style("pill_on", Color(CYAN, 0.2), CYAN, 2, 16), r)
		else:
			c.draw_style_box(_style("pill_off", Color(1, 1, 1, 0.025), Color(CYAN, 0.18), 1, 16), r)
		var badge := Rect2(r.position.x + 8, r.position.y + 6, 20, 20)
		c.draw_style_box(_style("badge_on" if active else "badge_off", CYAN if active else Color(0, 0, 0, 0), CYAN, 1, 10), badge)
		_text(c, Vector2(badge.position.x, badge.position.y + 15), str(i + 1), 12, INK if active else CYAN, HORIZONTAL_ALIGNMENT_CENTER, 20)
		_icon(c, String(it.get("icon", "crate")), Vector2(r.position.x + 48, r.position.y + r.size.y / 2.0), WHITE if active else CYAN)
		_text(c, Vector2(r.position.x + 66, r.position.y + 21), String(it.get("label", "?")).to_upper(), 13, WHITE if active else Color(WHITE, 0.78))
	# system rows
	var sy := y0 + 124 + ROWS * ROW_H + 6
	c.draw_line(Vector2(x0 + 16, sy), Vector2(x0 + w - 16, sy), CYAN_DIM, 1.0, true)
	var rows := [[String(state.get("snap_text", "SNAP: GRID 4m")), "G"], [String(state.get("rot_text", "ROTATE 90°")), "R"],
		["UNDO" + ("  (%d)" % int(state.get("undo", 0)) if int(state.get("undo", 0)) > 0 else ""), "Z"], ["SAVE TO WORLD", "Ctrl+S"]]
	for i in rows.size():
		var yy := sy + 22 + i * 26
		_diamond(c, Vector2(x0 + 24, yy - 5), 3.5, CYAN, true, 0.9)
		_text(c, Vector2(x0 + 36, yy), rows[i][0], 13, WHITE)
		_text(c, Vector2(x0 + w - 96, yy), "[%s]" % rows[i][1], 12, CYAN_DIM, HORIZONTAL_ALIGNMENT_RIGHT, 80)
	_draw_status(c)
	_draw_crosshair(c, pulse)

func _draw_status(c: CanvasItem) -> void:
	var vs := _vp()
	var p := Vector2(vs.x - 22 - 340, vs.y - 22 - 70)
	var valid := bool(state.get("valid", true))
	var col := CYAN if valid else (RED if fmod(_t, 0.5) < 0.25 else AMBER)
	_diamond(c, p + Vector2(18, 22), 6.0, col, valid, 1.0)
	var head := "%s  ·  %s" % [String(state.get("piece_label", "")).to_upper(), "READY" if valid else "BLOCKED"]
	_text(c, p + Vector2(34, 27), head, 14, WHITE if valid else col)
	var sub := String(state.get("reason", "")) if not valid else String(state.get("level_text", ""))
	_text(c, p + Vector2(34, 50), sub, 12, Color(WHITE, 0.75) if valid else col)
	_text(c, p + Vector2(340 - 104, 27), "%d PIECES" % int(state.get("count", 0)), 12, CYAN_DIM, HORIZONTAL_ALIGNMENT_RIGHT, 90)
	_text(c, p + Vector2(340 - 104, 50), "KIT" if bool(state.get("kit", false)) else "PRIMS", 11, CYAN_DIM, HORIZONTAL_ALIGNMENT_RIGHT, 90)

func _draw_crosshair(c: CanvasItem, pulse: float) -> void:
	var ctr := _vp() / 2.0
	var col := CYAN if bool(state.get("valid", true)) else RED
	_diamond(c, ctr, 7.0, col, false, 0.9)
	_diamond(c, ctr, 1.8, col, true, 1.0)
	for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		c.draw_line(ctr + d * (12.0 + pulse * 2.0), ctr + d * (18.0 + pulse * 2.0), Color(col, 0.8), 1.5, true)

func _draw_toast(c: Control) -> void:
	if toast_text == "":
		return
	var vs := _vp()
	var tw := clampf(font.get_string_size(toast_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 64, 300, vs.x - 80)
	var x := (vs.x - tw) / 2.0
	var tag := ""
	var rest := toast_text
	if toast_text.begins_with("[SYSTEM]"):
		tag = "[SYSTEM]"
		rest = toast_text.substr(8)
	var tag_w := font.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	var rest_w := font.get_string_size(rest, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	var sx := x + (tw - tag_w - rest_w) / 2.0
	_text(c, Vector2(sx, 26 + 28), tag, 16, CYAN)
	_text(c, Vector2(sx + tag_w, 26 + 28), rest, 16, WHITE)

func _diamond(c: CanvasItem, p: Vector2, r: float, col: Color, filled: bool, a: float) -> void:
	var pts := PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0)])
	if filled:
		c.draw_colored_polygon(pts, Color(col, a))
	else:
		pts.append(pts[0])
		c.draw_polyline(pts, Color(col, a), 1.5, true)

func _icon(c: CanvasItem, kind: String, p: Vector2, col: Color) -> void:
	var w := 1.6
	match kind:
		"wall":
			c.draw_rect(Rect2(p + Vector2(-6, -9), Vector2(12, 18)), col, false, w)
			c.draw_line(p + Vector2(-6, 0), p + Vector2(6, 0), Color(col, 0.6), 1.0)
		"floor":
			c.draw_polyline(PackedVector2Array([p + Vector2(-9, 4), p + Vector2(-3, -4), p + Vector2(9, -4), p + Vector2(3, 4), p + Vector2(-9, 4)]), col, w, true)
		"ramp":
			c.draw_polyline(PackedVector2Array([p + Vector2(-9, 7), p + Vector2(9, 7), p + Vector2(9, -7), p + Vector2(-9, 7)]), col, w, true)
			for k in 3:
				var t := 0.25 + k * 0.25
				c.draw_line(p + Vector2(-9 + 18 * t, 7 - 14 * t), p + Vector2(-9 + 18 * t, 7), Color(col, 0.5), 1.0)
		"roof":
			c.draw_polyline(PackedVector2Array([p + Vector2(-10, 5), p + Vector2(0, -7), p + Vector2(10, 5)]), col, w + 0.4, true)
			c.draw_line(p + Vector2(-7, 5), p + Vector2(7, 5), Color(col, 0.6), 1.0)
		"platform":
			c.draw_rect(Rect2(p + Vector2(-10, 1), Vector2(20, 4)), col, false, w)
			c.draw_line(p + Vector2(-10, -5), p + Vector2(10, -5), col, 1.2)
			for k in 3:
				c.draw_line(p + Vector2(-9 + k * 9, -5), p + Vector2(-9 + k * 9, 1), Color(col, 0.7), 1.0)
		"doorway":
			c.draw_rect(Rect2(p + Vector2(-7, -9), Vector2(14, 18)), col, false, w)
			c.draw_rect(Rect2(p + Vector2(-2.5, -1), Vector2(5, 10)), col, true)
		"tree":
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -10), p + Vector2(7, 4), p + Vector2(-7, 4)]), Color(col, 0.85))
			c.draw_line(p + Vector2(0, 4), p + Vector2(0, 9), col, 2.0)
		"lamp":
			c.draw_polyline(PackedVector2Array([p + Vector2(-4, 10), p + Vector2(-4, -8), p + Vector2(5, -8)]), col, w, true)
			c.draw_circle(p + Vector2(6, -5), 2.5, AMBER)
		"rock":
			var pts := PackedVector2Array()
			for k in 7:
				var a := TAU * k / 7.0
				pts.append(p + Vector2(cos(a) * 9.0, sin(a) * 6.0 + 1.0))
			pts.append(pts[0])
			c.draw_polyline(pts, col, w, true)
		"sign":
			c.draw_rect(Rect2(p + Vector2(-9, -8), Vector2(18, 9)), col, false, w)
			c.draw_line(p + Vector2(-5, 1), p + Vector2(-5, 9), col, 1.5)
			c.draw_line(p + Vector2(5, 1), p + Vector2(5, 9), col, 1.5)
		"bench":
			c.draw_line(p + Vector2(-9, 0), p + Vector2(9, 0), col, 2.0)
			c.draw_line(p + Vector2(-9, -6), p + Vector2(9, -6), col, 1.4)
			c.draw_line(p + Vector2(-7, 0), p + Vector2(-7, 7), col, 1.4)
			c.draw_line(p + Vector2(7, 0), p + Vector2(7, 7), col, 1.4)
		_:
			c.draw_rect(Rect2(p + Vector2(-7, -7), Vector2(14, 14)), col, false, w)
			c.draw_line(p + Vector2(-7, -7), p + Vector2(7, 7), Color(col, 0.6), 1.0)
