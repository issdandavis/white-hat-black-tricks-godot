class_name HudNeeds
extends Control
## The four gauges live in Pause / Today. Higher is always better.
const COLORS := {"energy": Color("#F8C657"), "hunger": Color("#F49676"), "social": Color("#7FCEF4"), "fun": Color("#BCACF2")}
const WHERE := {"energy": "A nap or a latte", "hunger": "Noodles or a roll", "social": "Visit a friend", "fun": "Arcade or Dive"}
var values := {}
var lows := []

func _init() -> void:
	name = "Needs"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size.y = 170

func set_values(st: GameState) -> void:
	values = Needs.values(st)
	lows = Needs.low(st)
	queue_redraw()

func _draw() -> void:
	var font := get_theme_default_font()
	var width := (size.x - 36.0) * 0.5
	for i in Needs.KEYS.size():
		var k: String = Needs.KEYS[i]
		var v := clampf(float(values.get(k, 0.0)), 0.0, 100.0)
		var p := Vector2((width + 36) * (i % 2), 23 + (i / 2) * 84)
		var label: String = "Fullness" if k == "hunger" else Needs.LABEL[k]
		var tint: Color = COLORS[k]
		if k in lows:
			label += "   /   " + WHERE[k]
			tint = Color("#FF9874")
		draw_string(font, p, label, HORIZONTAL_ALIGNMENT_LEFT, width - 48, 19, Color("#F3EFE4"))
		draw_string(font, p, str(roundi(v)), HORIZONTAL_ALIGNMENT_RIGHT, width, 20, tint)
		draw_rect(Rect2(p + Vector2(0, 14), Vector2(width, 7)), Color("#344459"))
		draw_rect(Rect2(p + Vector2(0, 14), Vector2(width * v / 100.0, 7)), tint)
