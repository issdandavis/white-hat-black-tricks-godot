class_name WorkbenchBadge
extends Control
## Dec 16 (Graphy 2): the WORKBENCH callout from the Gemini target. Dark translucent chamfered pill,
## gold border + thin inner gold line, gold caps text, a downward pointer tip with a dot.
## Floats over a 3D anchor (e.g. GadgetBench/BadgeAnchor) and scales with camera distance.
## Drop-in for the Label3D made by Gadgets._label(): add one to a CanvasLayer, set anchor_node + camera.

@export var text := "WORKBENCH"
@export var style: StyleBoxFlat = preload("res://assets/props/dorm_workbench/ui/workbench_badge_style.tres")
@export var font_size := 30
@export var ref_distance := 1.4      # distance at which the badge is drawn at scale 1
@export var min_scale := 0.45
@export var max_scale := 1.35
var anchor_node: Node3D
var camera: Camera3D
var _font: Font
var _gold := Color(1.0, 0.84, 0.46)

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fv := FontVariation.new()
	fv.base_font = ThemeDB.fallback_font
	fv.variation_embolden = 0.7
	fv.spacing_glyph = 1
	_font = fv

func _process(_dt: float) -> void:
	if anchor_node == null or camera == null:
		return
	var p := anchor_node.global_position
	visible = not camera.is_position_behind(p)
	if not visible:
		return
	var d := camera.global_position.distance_to(p)
	var s := clampf(ref_distance / maxf(d, 0.01), min_scale, max_scale)
	scale = Vector2(s, s)
	var sz := _size()
	position = camera.unproject_position(p) - Vector2(sz.x * 0.5, sz.y + 22.0) * s
	queue_redraw()

func _size() -> Vector2:
	var tw := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	return Vector2(tw + style.content_margin_left + style.content_margin_right, font_size + style.content_margin_top + style.content_margin_bottom)

func _draw() -> void:
	var sz := _size()
	var r := Rect2(Vector2.ZERO, sz)
	style.draw(get_canvas_item(), r)
	var inner := style.duplicate() as StyleBoxFlat
	inner.bg_color = Color(0, 0, 0, 0)
	inner.shadow_size = 0
	inner.set_border_width_all(1)
	inner.border_color = Color(_gold, 0.45)
	inner.set_corner_radius_all(8)
	inner.draw(get_canvas_item(), r.grow(-5.0))
	var asc := _font.get_ascent(font_size)
	var tw := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	var base := Vector2((sz.x - tw) * 0.5, style.content_margin_top + asc - 2.0)
	draw_string(_font, base + Vector2(0, 2), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0, 0, 0, 0.55))
	draw_string(_font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, _gold)
	# pointer tip + dot
	var cx := sz.x * 0.5
	var tip := PackedVector2Array([Vector2(cx - 11, sz.y - 1), Vector2(cx + 11, sz.y - 1), Vector2(cx, sz.y + 12)])
	draw_colored_polygon(tip, style.bg_color)
	draw_polyline(PackedVector2Array([Vector2(cx - 11, sz.y), Vector2(cx, sz.y + 12), Vector2(cx + 11, sz.y)]), style.border_color, 2.0, true)
	draw_circle(Vector2(cx, sz.y + 17), 3.2, _gold)
