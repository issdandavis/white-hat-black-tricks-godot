class_name MathClass
extends CanvasLayer
## v11 Step C: MATH 98 (Prof. Izack Thorne, Lecture Hall 101, 10:00-10:50), Lesson 2: slope.
## A short minigame on top of the Academy class flow: the two points are plotted on a grid,
## the rise and run arrows grow in, Jules picks the slope. Items come from data/math98_day2.json,
## which only references lessons/math98/lessons.md (no second copy of the lesson).

const DATA := "res://data/math98_day2.json"
static var _items: Array = []
var panel: Control
var item := {}
var reveal := 0.0
var answered := -1      # -1 waiting, 0 wrong, 1 right

static func items() -> Array:
	if _items.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(DATA))
		if typeof(d) == TYPE_DICTIONARY:
			_items = d.get("items", [])
	return _items

## The question as the Academy class bank wants it: [title, options (first right), right line, wrong line]
static func bank() -> Array:
	var out: Array = []
	for it in items():
		var a: Array = it["a"]
		var b: Array = it["b"]
		out.append(["Slope through (%d, %d) and (%d, %d)?\nm = (y2 - y1) / (x2 - x1)" % [a[0], a[1], b[0], b[1]], it["opts"], it["right"], it["wrong"], it])
	return out

func _ready() -> void:
	layer = 6
	panel = Control.new()
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.draw.connect(_draw_panel)
	add_child(panel)
	visible = false

func show_item(it: Dictionary) -> void:
	item = it
	reveal = 0.0
	answered = -1
	visible = true

func mark(ok: bool) -> void:
	answered = 1 if ok else 0
	panel.queue_redraw()

func hide_panel() -> void:
	visible = false
	item = {}

func _process(delta: float) -> void:
	if not visible:
		return
	reveal = minf(1.0, reveal + delta * 0.8)
	panel.queue_redraw()

func _draw_panel() -> void:
	if item.is_empty():
		return
	var vp := panel.get_viewport_rect().size
	var w := 360.0
	var h := 300.0
	var o := Vector2(vp.x - w - 36.0, 90.0)
	panel.draw_rect(Rect2(o, Vector2(w, h)), Color("#F4EFE6"))
	panel.draw_rect(Rect2(o, Vector2(w, h)), Color("#1C1B1A"), false, 2.0)
	var f := ThemeDB.fallback_font
	panel.draw_string(f, o + Vector2(14, 26), "MATH 98 · Lesson 2 · rise over run", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("#1C1B1A"))
	# grid -2..7 x -3..12
	var g0 := o + Vector2(30, 44)
	var gs := Vector2(w - 60, h - 80)
	var xr := Vector2(-2, 7)
	var yr := Vector2(-3, 12)
	var to := func(x: float, y: float) -> Vector2:
		return g0 + Vector2((x - xr.x) / (xr.y - xr.x) * gs.x, gs.y - (y - yr.x) / (yr.y - yr.x) * gs.y)
	for x in range(int(xr.x), int(xr.y) + 1):
		panel.draw_line(to.call(x, yr.x), to.call(x, yr.y), Color(0, 0, 0, 0.12 if x != 0 else 0.5), 1.0)
	for y in range(int(yr.x), int(yr.y) + 1):
		panel.draw_line(to.call(xr.x, y), to.call(xr.y, y), Color(0, 0, 0, 0.12 if y != 0 else 0.5), 1.0)
	var a: Array = item["a"]
	var b: Array = item["b"]
	var pa: Vector2 = to.call(float(a[0]), float(a[1]))
	var pb: Vector2 = to.call(float(b[0]), float(b[1]))
	var corner: Vector2 = to.call(float(b[0]), float(a[1]))
	var t1 := clampf(reveal * 2.0, 0.0, 1.0)
	var t2 := clampf(reveal * 2.0 - 1.0, 0.0, 1.0)
	panel.draw_line(pa, pa.lerp(corner, t1), Color("#4A6B62"), 3.0)          # run
	panel.draw_line(corner, corner.lerp(pb, t2), Color("#C4844A"), 3.0)      # rise
	if t2 >= 1.0:
		panel.draw_string(f, (pa + corner) * 0.5 + Vector2(-16, 18), "run %d" % (int(b[0]) - int(a[0])), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#4A6B62"))
		panel.draw_string(f, (corner + pb) * 0.5 + Vector2(8, 0), "rise %d" % (int(b[1]) - int(a[1])), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#C4844A"))
	var lc := Color("#FFCC40") if answered == 1 else (Color("#5A6E80") if answered == 0 else Color("#1C1B1A"))
	panel.draw_line(pa, pb, lc, 2.0 if answered < 0 else 4.0)
	for p in [pa, pb]:
		panel.draw_circle(p, 6.0, Color("#1C1B1A"))
	panel.draw_string(f, pa + Vector2(8, -8), "(%d, %d)" % [a[0], a[1]], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#1C1B1A"))
	panel.draw_string(f, pb + Vector2(8, -8), "(%d, %d)" % [b[0], b[1]], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#1C1B1A"))
	var foot := "Rise over run, divide and you're done."
	if answered == 1:
		foot = "Laurel stays on. Rise-Step: logged."
	elif answered == 0:
		foot = "A leaf falls off the laurel. No game over."
	panel.draw_string(f, o + Vector2(14, h - 14), foot, HORIZONTAL_ALIGNMENT_LEFT, w - 28, 14, Color("#1C1B1A"))
