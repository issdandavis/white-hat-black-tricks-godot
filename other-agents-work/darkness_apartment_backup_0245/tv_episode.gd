extends Control
## Original diegetic TV episode: "The Night Shift at Pier Nine", a little cartoon about a
## night-shift security guard at the Harbor End ferry pier and a very determined seagull.
## Drawn procedurally; no film footage. Loops. Time follows the TV clock passed in by the scene.

var t := 0.0
var font: Font
var font_b: Font

const W := 512.0
const H := 384.0

func _ready() -> void:
	font = load("res://assets/fonts/DejaVuSans.ttf")
	font_b = load("res://assets/fonts/DejaVuSerif-Bold.ttf")
	custom_minimum_size = Vector2(W, H)
	size = Vector2(W, H)

func _process(delta: float) -> void:
	t += delta
	queue_redraw()

func _caption(text: String, y: float) -> void:
	var fs := 22
	var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var x := (W - w) * 0.5
	draw_rect(Rect2(x - 10, y - 22, w + 20, 30), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(x, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 0.97, 0.85))

func _sky(night := true) -> void:
	var top := Color(0.05, 0.07, 0.18) if night else Color(0.95, 0.62, 0.42)
	var bot := Color(0.16, 0.2, 0.36) if night else Color(0.98, 0.84, 0.6)
	for i in 24:
		var f := i / 23.0
		draw_rect(Rect2(0, f * 250.0, W, 250.0 / 23.0 + 1), top.lerp(bot, f))
	if night:
		draw_circle(Vector2(420, 60), 26, Color(0.95, 0.93, 0.8))
		draw_circle(Vector2(431, 53), 23, Color(0.06, 0.08, 0.19))
		for i in 30:
			var sx := fmod(i * 97.0, W)
			var sy := fmod(i * 53.0, 150.0)
			draw_circle(Vector2(sx, sy), 1.3, Color(1, 1, 1, 0.5 + 0.4 * sin(t * 2.0 + i)))

func _water(y := 250.0) -> void:
	draw_rect(Rect2(0, y, W, H - y), Color(0.07, 0.12, 0.22))
	for i in 14:
		var yy := y + 8 + i * 9
		var off := sin(t * 1.3 + i) * 12.0
		for k in 5:
			draw_line(Vector2(k * 110 + off, yy), Vector2(k * 110 + 40 + off, yy), Color(0.35, 0.45, 0.6, 0.35), 2.0)

func _pier(y := 262.0) -> void:
	draw_rect(Rect2(0, y, W, 22), Color(0.32, 0.22, 0.14))
	for i in 12:
		draw_line(Vector2(i * 44, y), Vector2(i * 44, y + 22), Color(0.2, 0.13, 0.08), 2)
	for i in 6:
		var px := 30 + i * 90
		draw_rect(Rect2(px, y + 22, 10, 100), Color(0.22, 0.15, 0.1))
	# lamp post
	draw_rect(Rect2(372, y - 120, 6, 120), Color(0.12, 0.12, 0.13))
	draw_circle(Vector2(375, y - 124), 12, Color(1.0, 0.85, 0.5))
	draw_colored_polygon(PackedVector2Array([Vector2(363, y - 124), Vector2(387, y - 124), Vector2(470, y), Vector2(280, y)]), Color(1.0, 0.85, 0.5, 0.08))

func _booth() -> void:
	draw_rect(Rect2(40, 150, 110, 112), Color(0.45, 0.36, 0.26))
	draw_colored_polygon(PackedVector2Array([Vector2(30, 152), Vector2(95, 112), Vector2(160, 152)]), Color(0.3, 0.2, 0.15))
	draw_rect(Rect2(58, 168, 74, 50), Color(0.98, 0.82, 0.45))
	draw_rect(Rect2(70, 222, 40, 40), Color(0.25, 0.17, 0.12))

func _guard(p: Vector2, walk := 0.0, face := 1.0, arms_up := false) -> void:
	var bob: float = abs(sin(walk * 8.0)) * 3.0
	var b := p + Vector2(0, -bob)
	# legs
	var sw := sin(walk * 8.0) * 10.0 if walk > 0.0 else 0.0
	draw_line(b + Vector2(-6, -34), b + Vector2(-7 + sw, 0), Color(0.12, 0.14, 0.25), 9)
	draw_line(b + Vector2(6, -34), b + Vector2(7 - sw, 0), Color(0.12, 0.14, 0.25), 9)
	# body coat
	draw_colored_polygon(PackedVector2Array([b + Vector2(-17, -36), b + Vector2(17, -36), b + Vector2(22, -84), b + Vector2(-22, -84)]), Color(0.2, 0.3, 0.45))
	# arms
	if arms_up:
		draw_line(b + Vector2(-18, -78), b + Vector2(-34, -104), Color(0.2, 0.3, 0.45), 8)
		draw_line(b + Vector2(18, -78), b + Vector2(34, -104), Color(0.2, 0.3, 0.45), 8)
	else:
		draw_line(b + Vector2(-18, -78), b + Vector2(-22 - sw * 0.4, -44), Color(0.2, 0.3, 0.45), 8)
		draw_line(b + Vector2(18, -78), b + Vector2(22 + sw * 0.4, -44), Color(0.2, 0.3, 0.45), 8)
	# head
	draw_circle(b + Vector2(0, -98), 15, Color(0.86, 0.66, 0.5))
	draw_circle(b + Vector2(5 * face, -100), 2.2, Color(0.05, 0.05, 0.05))
	draw_arc(b + Vector2(4 * face, -93), 5, 0.2, 2.9, 8, Color(0.3, 0.15, 0.1), 1.5)
	# cap
	draw_rect(Rect2(b + Vector2(-16, -116), Vector2(32, 9)), Color(0.1, 0.12, 0.22))
	draw_rect(Rect2(b + Vector2(-4 if face > 0 else -22, -109), Vector2(26, 4)), Color(0.08, 0.09, 0.16))
	draw_circle(b + Vector2(0, -111), 2.5, Color(0.9, 0.75, 0.3))

func _gull(p: Vector2, flap := 0.0, face := -1.0, sandwich := false) -> void:
	var wing := sin(flap * 14.0) * 16.0
	draw_colored_polygon(PackedVector2Array([p + Vector2(-4, -2), p + Vector2(-34, -6 - wing), p + Vector2(-10, 6)]), Color(0.75, 0.77, 0.8))
	draw_colored_polygon(PackedVector2Array([p + Vector2(4, -2), p + Vector2(34, -6 - wing), p + Vector2(10, 6)]), Color(0.75, 0.77, 0.8))
	draw_circle(p, 15, Color(0.95, 0.95, 0.93), true)
	draw_circle(p + Vector2(0, 3), 13, Color(0.95, 0.95, 0.93))
	var h := p + Vector2(13 * face, -12)
	draw_circle(h, 9, Color(0.97, 0.97, 0.95))
	draw_circle(h + Vector2(3 * face, -2), 1.8, Color(0.05, 0.05, 0.05))
	draw_colored_polygon(PackedVector2Array([h + Vector2(7 * face, 0), h + Vector2(20 * face, 3), h + Vector2(7 * face, 5)]), Color(0.95, 0.7, 0.15))
	if sandwich:
		var s := h + Vector2(22 * face, 6)
		draw_rect(Rect2(s + Vector2(-12, -5), Vector2(24, 10)), Color(0.9, 0.75, 0.45))
		draw_rect(Rect2(s + Vector2(-12, -1), Vector2(24, 3)), Color(0.4, 0.65, 0.3))

func _draw() -> void:
	var loop := fmod(t, 120.0)
	if loop < 6.0:
		# title card
		draw_rect(Rect2(0, 0, W, H), Color(0.08, 0.07, 0.1))
		var a: float = clamp(min(loop / 1.0, (6.0 - loop) / 1.0), 0.0, 1.0)
		var c := Color(0.95, 0.85, 0.6, a)
		var title := "THE NIGHT SHIFT AT PIER NINE"
		var w := font_b.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		draw_string(font_b, Vector2((W - w) * 0.5, 180), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, c)
		var sub := "Episode 4:  The Gull Who Knew Too Much"
		w = font.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
		draw_string(font, Vector2((W - w) * 0.5, 220), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.8, 0.75, 0.65, a))
		draw_string(font, Vector2(16, 366), "HARBOR END PUBLIC TELEVISION", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.6, 0.6, 0.6, a))
	elif loop < 30.0:
		var lt := loop - 6.0
		_sky()
		_water()
		_pier()
		_booth()
		var gx: float = lerp(-40.0, 250.0, clamp(lt / 14.0, 0.0, 1.0))
		_guard(Vector2(gx, 262), lt if lt < 14.0 else 0.0, 1.0)
		if lt > 16.0:
			_caption("Another quiet night on Pier Nine.", 340)
	elif loop < 56.0:
		var lt := loop - 30.0
		_sky()
		_water()
		_pier()
		_booth()
		_guard(Vector2(250, 262), 0.0, 1.0)
		# sandwich on the bench
		if lt < 12.0:
			draw_rect(Rect2(290, 236, 60, 8), Color(0.35, 0.24, 0.15))
			draw_rect(Rect2(306, 226, 28, 10), Color(0.9, 0.75, 0.45))
		var gull_p: Vector2
		if lt < 8.0:
			gull_p = Vector2(lerp(560.0, 322.0, lt / 8.0), 120 + sin(lt * 3.0) * 10.0)
		elif lt < 12.0:
			gull_p = Vector2(322, lerp(120.0, 210.0, (lt - 8.0) / 4.0))
		else:
			gull_p = Vector2(lerp(322.0, 600.0, (lt - 12.0) / 8.0), lerp(210.0, 70.0, (lt - 12.0) / 8.0))
		_gull(gull_p, lt, -1.0, lt >= 12.0)
		if lt > 4.0 and lt < 12.0:
			_caption("His sandwich. His only sandwich.", 340)
		elif lt >= 12.0 and lt < 20.0:
			_caption("HEY! That's my lunch!", 340)
		elif lt >= 20.0:
			_caption("The gull said nothing. Gulls never do.", 340)
	elif loop < 84.0:
		var lt := loop - 56.0
		_sky()
		_water()
		_pier()
		_booth()
		var gx: float = 250.0 + sin(lt * 1.5) * 60.0
		_guard(Vector2(gx, 262), lt, 1.0 if cos(lt * 1.5) > 0 else -1.0, lt > 14.0)
		var gp := Vector2(256 + cos(lt * 0.9) * 170.0, 80 + sin(lt * 1.7) * 30.0)
		_gull(gp, lt, -1.0, true)
		if lt < 12.0:
			_caption("A long negotiation followed.", 340)
		else:
			_caption("The guard offered a trade: one shiny button.", 340)
	elif loop < 108.0:
		var lt := loop - 84.0
		_sky()
		_water()
		_pier()
		_booth()
		_guard(Vector2(250, 262), 0.0, 1.0)
		var gp := Vector2(lerp(520.0, 318.0, clamp(lt / 8.0, 0.0, 1.0)), 200 + sin(lt * 4.0) * 4.0)
		_gull(gp, lt * 0.4, -1.0, lt < 10.0)
		if lt > 10.0:
			draw_rect(Rect2(290, 236, 60, 8), Color(0.35, 0.24, 0.15))
			draw_rect(Rect2(300, 226, 28, 10), Color(0.9, 0.75, 0.45))
			# button beside gull
			draw_circle(Vector2(330, 256), 4, Color(0.9, 0.75, 0.3))
		if lt > 12.0:
			_caption("Deal.", 340)
	else:
		var lt := loop - 108.0
		_sky(false)
		_water()
		_pier()
		_booth()
		_guard(Vector2(230, 262), 0.0, 1.0)
		_gull(Vector2(300, 236), 0.0, -1.0, false)
		draw_rect(Rect2(262, 232, 12, 8), Color(0.9, 0.75, 0.45))
		_caption("And the morning ferry came in.", 340)
		if lt > 6.0:
			draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, clamp((lt - 6.0) / 4.0, 0.0, 0.85)))
			draw_string(font_b, Vector2(170, 200), "NEXT WEEK...", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color(1, 1, 1, clamp((lt - 6.0) / 2.0, 0.0, 1.0)))
	# slight CRT scanlines
	for y in range(0, int(H), 4):
		draw_rect(Rect2(0, y, W, 1), Color(0, 0, 0, 0.08))
