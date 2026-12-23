class_name HudNeeds
extends Control
## Phase 1: the compact needs strip (bottom-left, above the F1 tip). Four thin bars with a letter
## and a number; a bar under its low line turns amber (red under 10) and the word for it
## ("Hungry") shows on one small line under the bars with where to fix it. Calm by default:
## 70% opacity, full when something is low. Hidden with the rest of the HUD (Dive, cutscenes).

const W := 214.0
const ROW := 15.0
const BAR_X := 66.0
const BAR_W := 108.0
const COLS := {"energy": Color("#F2C14E"), "hunger": Color("#E9875B"), "social": Color("#7FC8F8"), "fun": Color("#B39DDB")}
const WHERE := {"energy": "bed / latte", "hunger": "noodles / bakery", "social": "talk to someone", "fun": "arcade / Dive"}

var vals := {"energy": 100, "hunger": 80, "social": 65, "fun": 65}
var lows: Array = []
var _font: Font

static func create(parent: Node) -> HudNeeds:
	var h := HudNeeds.new()
	h.name = "NeedsStrip"
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.anchor_top = 1.0
	h.anchor_bottom = 1.0
	h.offset_left = 14
	h.offset_top = -124
	h.offset_right = 14 + W
	h.offset_bottom = -40
	parent.add_child(h)
	return h

func set_values(st: GameState) -> void:
	var nv := {}
	for k in Needs.KEYS:
		nv[k] = int(round(Needs.get_need(st, k)))
	var nl := Needs.low(st)
	if nv != vals or nl != lows:
		vals = nv
		lows = nl
		modulate.a = 1.0 if not lows.is_empty() else 0.72
		queue_redraw()

func _draw() -> void:
	if _font == null:
		_font = get_theme_default_font()
	var h := 8.0 + ROW * 4.0 + (16.0 if not lows.is_empty() else 0.0)
	draw_style_box(HudClean.band(0.55, 8), Rect2(0, size.y - h, W, h))
	var y0 := size.y - h + 6.0
	var i := 0
	for k in Needs.KEYS:
		var y := y0 + ROW * i
		var v := float(vals.get(k, 0))
		var is_low: bool = k in lows
		var tc := Color(1, 0.82, 0.45) if is_low else Color("#F2EBDD")
		draw_string(_font, Vector2(8, y + 11), Needs.LABEL[k], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, tc)
		draw_rect(Rect2(BAR_X, y + 4, BAR_W, 7), Color(1, 1, 1, 0.13))
		var c: Color = COLS[k]
		if is_low:
			c = Color("#E5484D") if v < 10.0 else Color("#F5A524")
		draw_rect(Rect2(BAR_X, y + 4, BAR_W * clampf(v / 100.0, 0.0, 1.0), 7), c)
		draw_line(Vector2(BAR_X + BAR_W * float(Needs.LOW[k]) / 100.0, y + 3), Vector2(BAR_X + BAR_W * float(Needs.LOW[k]) / 100.0, y + 12), Color(1, 1, 1, 0.35), 1.0)
		draw_string(_font, Vector2(BAR_X + BAR_W + 8, y + 11), "%d" % int(v), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, tc)
		i += 1
	if not lows.is_empty():
		var words: Array = []
		for k in lows:
			words.append(Needs.LOW_WORD[k])
		var tip: String = " · ".join(words) + (" — " + WHERE[lows[0]] if lows.size() == 1 else "")
		draw_string(_font, Vector2(8, y0 + ROW * 4 + 11), tip, HORIZONTAL_ALIGNMENT_LEFT, W - 12, 12, Color(1, 0.82, 0.45))
