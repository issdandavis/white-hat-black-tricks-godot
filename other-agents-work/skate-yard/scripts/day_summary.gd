class_name DaySummary
extends CanvasLayer
## The wake screen shows one story beat. Pause / Records holds the night summary card (Graphy 2's DAY_SUMMARY_MOCKUP.png, core_loop.md v2).
## One column: weekday + "Day N" + turn-in time; TODAY'S SHIFT meter diamond (Kind top, Cold
## bottom, Rule-keeper left, Rebel right) with the wake ghost, a gold arrow, the strongest deed's
## italic reason line and the day's deltas; PEOPLE YOU SAW; MONEY ledger; TIME bar (Class, Town,
## Dive, Travel, Open) that sums to the awake span; a Wake up button. Paper #F4EFE6, ink #1C1B1A,
## poles Kind #C9A227 / Cold #5A6E80 / Rule #4A6B62 / Rebel #C4844A, gold #FFCC40, no coral.
## Fonts: SystemFont (nothing bundled), serif for the title and the reason line.

signal woke

const PAPER := Color("#F4EFE6")
const INK := Color("#1C1B1A")
const SUB := Color("#5E5A55")
const KIND := Color("#C9A227")
const COLD := Color("#5A6E80")
const RULE := Color("#4A6B62")
const REBEL := Color("#C4844A")
const GOLD := Color("#FFCC40")
const BTN := Color("#2B2A33")
const TIME_COL := {"Class": Color("#4A6B62"), "Town": Color("#C9A227"), "Dive": Color("#3F8F94"), "Travel": Color("#C4844A"), "Open": Color("#B3ADA4")}
const COLUMN := 440.0

var main: Node
var is_open := false
var data := {}
var last := {}
var root: Control
var col: VBoxContainer
var btn: Button
var serif: SystemFont
var serif_it: SystemFont
var sans: SystemFont
var sans_b: SystemFont
var mono: SystemFont
var log_events: Array = []

func setup(m: Node) -> DaySummary:
	main = m
	layer = 20
	serif = SystemFont.new()
	serif.font_names = PackedStringArray(["IBM Plex Serif", "Georgia", "Times New Roman", "DejaVu Serif", "serif"])
	serif_it = serif.duplicate()
	serif_it.font_italic = true
	sans = SystemFont.new()
	sans.font_names = PackedStringArray(["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans", "sans-serif"])
	sans_b = sans.duplicate()
	sans_b.font_weight = 600
	mono = SystemFont.new()
	mono.font_names = PackedStringArray(["IBM Plex Mono", "Consolas", "Menlo", "DejaVu Sans Mono", "monospace"])
	visible = false
	return self

static func clock12(m: float) -> String:
	var mm := int(round(m)) % 1440
	var h := mm / 60
	var ap := "AM" if h < 12 else "PM"
	var h12 := h % 12
	if h12 == 0:
		h12 = 12
	return "%d:%02d %s" % [h12, mm % 60, ap]

static func hm(minutes: float) -> String:
	var m := int(round(minutes))
	if m < 60:
		return "%dm" % m
	return "%dh" % (m / 60) if m % 60 == 0 else "%dh %dm" % [m / 60, m % 60]

## Gather the card's data from the save (the story day that just ended).
static func collect(st: GameState, turn_min: float, turn_abs_day: int) -> Dictionary:
	var d := Meters.day(st)
	var dm: Dictionary = st.flags.get("day_meters", {}).get(str(d), {})
	var wake: Array = dm.get("wake", [0, 0])
	var wake_min := float(dm.get("wake_min", st.flags.get("wake_minute", 420)))
	var turn := turn_min
	if turn < wake_min:
		turn += 1440.0      # turned in after midnight
	var span := maxf(1.0, turn - wake_min)
	var tl: Dictionary = Meters.time_today(st)
	var slices := {}
	var used := 0.0
	for k in ["Class", "Town", "Dive", "Travel"]:
		var v := float(tl.get(k, 0.0))
		slices[k] = v
		used += v
	if used > span:           # never overflow: scale the logged parts into the span
		for k in slices:
			slices[k] = slices[k] * span / used
		used = span
	slices["Open"] = span - used
	var dk := 0
	var dr := 0
	for e in Meters.deeds_today(st, d):
		dk += int(e["d_kind"])
		dr += int(e["d_rebel"])
	var best := Meters.strongest(st, d)
	var money_start := int(st.flags.get("money_start_%d" % d, st.money))
	var ledger: Array = []
	for e in Meters.money_today(st):
		ledger.append({"label": str(e["label"]), "amount": int(e["amount"])})
	var dive_note := ""
	var ld: Dictionary = st.flags.get("last_dive", {})
	if float(slices["Dive"]) > 0.0:
		if str(ld.get("world", "")) == "lampwell" and Meters.day(st) >= 2:
			dive_note = "Dive was Lampwell Threshold%s, %s." % [" with Wren*" if bool(ld.get("party", false)) else "", hm(float(slices["Dive"]))]
		else:
			dive_note = "Dive was the Training Room, %s." % hm(float(slices["Dive"]))
	return {"story_day": d, "weekday": Meters.weekday(d), "turn_min": turn_min, "turn_text": clock12(turn_min), "wake_min": wake_min,
		"wake_text": clock12(wake_min), "span": span, "wake": [int(wake[0]), int(wake[1])], "now": [Meters.kc(st), Meters.rr(st)],
		"d_kind": dk, "d_rebel": dr, "reason": str(best.get("reason", "")), "people": Meters.people_today(st).slice(0, 4),
		"money": st.money, "money_start": money_start, "ledger": ledger, "slices": slices, "dive_note": dive_note,
		"id_choice": str(st.flags.get("id_choice", "")), "abs_day": turn_abs_day}

func open_card(d: Dictionary) -> void:
	data = d
	last = d
	main.state.flags["last_summary"] = d.duplicate(true)
	is_open = true
	visible = true
	main.state.flags["summary_pending"] = true
	log_events.append(["open", d["story_day"]])
	_build()

func wake_up() -> void:
	if not is_open:
		return
	is_open = false
	visible = false
	main.state.flags["summary_pending"] = false
	log_events.append(["wake", data.get("story_day", 0)])
	if root:
		root.queue_free()
		root = null
	woke.emit()

func _unhandled_input(event: InputEvent) -> void:
	if is_open and event is InputEventKey and event.pressed and not event.echo and event.physical_keycode in [KEY_E, KEY_ENTER, KEY_SPACE]:
		get_viewport().set_input_as_handled()
		wake_up()

# ------------------------------------------------------------------ layout
func _lab(parent: Control, text: String, font: Font, size: int, c: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.horizontal_alignment = align
	# labels inside a row (HBox) get no width of their own; wrapping there stacks one letter per line
	l.autowrap_mode = TextServer.AUTOWRAP_OFF if parent is HBoxContainer else TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l

func _card(parent: Control, title: String) -> VBoxContainer:
	var pc := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = PAPER
	sb.set_corner_radius_all(14)
	sb.content_margin_left = 18
	sb.content_margin_right = 18
	sb.content_margin_top = 14
	sb.content_margin_bottom = 16
	sb.shadow_color = Color(0, 0, 0, 0.35)
	sb.shadow_size = 6
	pc.add_theme_stylebox_override("panel", sb)
	parent.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	pc.add_child(v)
	if title != "":
		_lab(v, title, sans_b, 12, SUB)
	return v

func _build() -> void:
	if root:
		root.queue_free()
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var bg := ColorRect.new()
	bg.color = Color("#1E1915")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)
	var vign := ColorRect.new()
	vign.color = Color(0.25, 0.19, 0.13, 0.35)
	vign.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(vign)
	var sc := ScrollContainer.new()
	sc.set_anchors_preset(Control.PRESET_FULL_RECT)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(sc)
	var center := CenterContainer.new()
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.add_child(center)
	col = VBoxContainer.new()
	col.custom_minimum_size = Vector2(COLUMN, 0)
	col.add_theme_constant_override("separation", 12)
	center.add_child(col)
	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(0, 18)
	col.add_child(spacer)
	# header
	var head := HBoxContainer.new()
	col.add_child(head)
	var hv := VBoxContainer.new()
	hv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hv.add_theme_constant_override("separation", 0)
	head.add_child(hv)
	_lab(hv, str(data["weekday"]).to_upper(), sans_b, 12, Color("#E9E2D6"))
	_lab(hv, "Day %d" % int(data["story_day"]), serif, 44, Color("#F4EFE6"))
	_lab(hv, "You turned in at %s" % data["turn_text"], sans, 15, Color("#E9E2D6"))
	var av := _Avatar.new()
	av.letter = "J"
	av.ring = GOLD
	av.fill = Color("#3A3D44")
	av.custom_minimum_size = Vector2(84, 84)
	head.add_child(av)
	var memory: String = data.get("reason", "")
	if memory == "" and not data.people.is_empty():
		memory = str(data.people.back().line)
	if memory == "":
		memory = "The last dryer goes quiet downstairs."
	_lab(col, memory, serif_it, 21, PAPER, HORIZONTAL_ALIGNMENT_CENTER)
	_lab(col, "Full day recap in Pause / Records", sans, 16, GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	# wake up
	btn = Button.new()
	btn.text = "Wake up"
	btn.custom_minimum_size = Vector2(COLUMN, 74)
	var bs := StyleBoxFlat.new()
	bs.bg_color = BTN
	bs.set_corner_radius_all(14)
	btn.add_theme_stylebox_override("normal", bs)
	btn.add_theme_stylebox_override("hover", bs)
	btn.add_theme_stylebox_override("pressed", bs)
	btn.add_theme_stylebox_override("focus", bs)
	btn.add_theme_font_override("font", sans_b)
	btn.add_theme_font_size_override("font_size", 22)
	btn.add_theme_color_override("font_color", GOLD)
	btn.add_theme_color_override("font_hover_color", GOLD)
	btn.add_theme_color_override("font_pressed_color", GOLD)
	btn.pressed.connect(wake_up)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 8)
	col.add_child(gap)
	col.add_child(btn)
	btn.grab_focus()
	var tail := Control.new()
	tail.custom_minimum_size = Vector2(0, 24)
	col.add_child(tail)

## Draw the snapshot in Pause without reopening the sleep flow or firing woke.
func add_report(parent: VBoxContainer, report: Dictionary) -> void:
	# today's shift
	var c1 := _card(parent, "TODAY'S SHIFT")
	var dia := _Diamond.new()
	dia.wake = report["wake"]
	dia.now = report["now"]
	dia.f = sans_b
	dia.custom_minimum_size = Vector2(COLUMN - 36, 170)
	c1.add_child(dia)
	var reason: String = report["reason"] if report["reason"] != "" else "A quiet day. Nothing moved."
	_lab(c1, reason, serif_it, 19, INK, HORIZONTAL_ALIGNMENT_CENTER)
	var deltas := HBoxContainer.new()
	deltas.alignment = BoxContainer.ALIGNMENT_CENTER
	deltas.add_theme_constant_override("separation", 22)
	c1.add_child(deltas)
	var dk := int(report["d_kind"])
	var dr := int(report["d_rebel"])
	if dk != 0:
		_lab(deltas, "%s %+d" % ["Kind" if dk > 0 else "Cold", absi(dk)], sans_b, 13, KIND if dk > 0 else COLD)
	if dr != 0:
		_lab(deltas, "%s %+d" % ["Rebel" if dr > 0 else "Rule-keeper", absi(dr)], sans_b, 13, REBEL if dr > 0 else RULE)
	if dk == 0 and dr == 0:
		_lab(deltas, "no change", sans, 13, SUB)
	# people
	var c2 := _card(parent, "PEOPLE YOU SAW")
	var ppl: Array = report["people"]
	if ppl.is_empty():
		_lab(c2, "Nobody stopped to talk today. Tomorrow's another bus.", sans, 14, SUB)
	for p in ppl:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		c2.add_child(row)
		var pa := _Avatar.new()
		pa.letter = str(p["name"]).substr(0, 1)
		pa.ring = Color("#2B2A33")
		pa.fill = _person_col(str(p["name"]))
		pa.custom_minimum_size = Vector2(58, 58)
		row.add_child(pa)
		var pv := VBoxContainer.new()
		pv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pv.add_theme_constant_override("separation", 0)
		row.add_child(pv)
		_lab(pv, str(p["name"]), sans_b, 18, INK)
		_lab(pv, str(p["line"]), sans, 14, SUB)
	# money + time (two columns)
	var c3 := _card(parent, "")
	var mt := HBoxContainer.new()
	mt.add_theme_constant_override("separation", 18)
	c3.add_child(mt)
	var mv := VBoxContainer.new()
	mv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mv.custom_minimum_size.x = 160
	mt.add_child(mv)
	_lab(mv, "MONEY", sans_b, 12, SUB)
	var mrow := HBoxContainer.new()
	mrow.add_theme_constant_override("separation", 10)
	mv.add_child(mrow)
	_lab(mrow, "$%d" % int(report["money"]), sans_b, 28, INK)
	_lab(mrow, "from $%d" % int(report["money_start"]), mono, 13, SUB)
	var led: Array = report["ledger"]
	if led.is_empty():
		_lab(mv, "Nothing spent, nothing earned.", sans, 13, SUB)
	for e in led:
		var lr := HBoxContainer.new()
		mv.add_child(lr)
		var ll := _lab(lr, str(e["label"]), sans, 13, INK)
		ll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var a := int(e["amount"])
		_lab(lr, ("+$%d" % a) if a > 0 else (("-$%d" % -a) if a < 0 else "$0"), sans_b, 13, INK)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.custom_minimum_size.x = 190
	mt.add_child(tv)
	_lab(tv, "TIME", sans_b, 12, SUB)
	_lab(tv, "%s - %s" % [report["wake_text"], report["turn_text"]], mono, 13, INK)
	var bar := _Bar.new()
	bar.slices = report["slices"]
	bar.span = float(report["span"])
	bar.custom_minimum_size = Vector2(190, 16)
	tv.add_child(bar)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 10)
	tv.add_child(grid)
	for k in Meters.TIME_KINDS:
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 5)
		grid.add_child(hb)
		var sw := ColorRect.new()
		sw.color = TIME_COL[k]
		sw.custom_minimum_size = Vector2(9, 9)
		sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(sw)
		_lab(hb, "%s %s" % [k, hm(float(report["slices"][k]))], sans, 12, INK)
	if str(report["dive_note"]) != "":
		_lab(tv, str(report["dive_note"]), mono, 11, SUB)

static func _person_col(n: String) -> Color:
	var cols := [Color("#6F7F92"), Color("#8A6A4A"), Color("#4A6B62"), Color("#7A5A7A"), Color("#5A6E80"), Color("#9A7A3A")]
	return cols[absi(hash(n)) % cols.size()]

# ------------------------------------------------------------------ drawn parts
class _Avatar extends Control:
	var letter := "J"
	var ring := Color.WHITE
	var fill := Color.GRAY
	func _draw() -> void:
		var r := minf(size.x, size.y) * 0.5
		var c := size * 0.5
		draw_circle(c, r, ring)
		draw_circle(c, r - 3.0, fill)
		var f := ThemeDB.fallback_font
		var fs := int(r * 0.9)
		var w := f.get_string_size(letter, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(f, c + Vector2(-w * 0.5, fs * 0.35), letter, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#F4EFE6"))

class _Diamond extends Control:
	var wake := [0, 0]
	var now := [0, 0]
	var f: Font
	func _pt(c: Vector2, s: float, kc: int, rr: int) -> Vector2:
		return c + Vector2(float(rr), -float(kc)) * (s / 3.0) * 0.5 * 0.92
	func _draw() -> void:
		var c := Vector2(size.x * 0.5, size.y * 0.52)
		var s := minf(size.y - 34.0, 150.0)
		var h := s * 0.5
		var pts := PackedVector2Array([c + Vector2(0, -h), c + Vector2(h, 0), c + Vector2(0, h), c + Vector2(-h, 0), c + Vector2(0, -h)])
		draw_polyline(pts, Color("#1C1B1A", 0.45), 1.2, true)
		draw_line(c + Vector2(-h, 0), c + Vector2(h, 0), Color("#1C1B1A", 0.35), 1.0)
		draw_line(c + Vector2(0, -h), c + Vector2(0, h), Color("#1C1B1A", 0.35), 1.0)
		for i in range(-3, 4):
			if i == 0:
				continue
			var o := float(i) * h / 3.0 * 0.92
			draw_line(c + Vector2(o, -4), c + Vector2(o, 4), Color("#1C1B1A", 0.5), 1.0)
			draw_line(c + Vector2(-4, o), c + Vector2(4, o), Color("#1C1B1A", 0.5), 1.0)
		var fs := 12
		var ff: Font = f if f else ThemeDB.fallback_font
		var tw := func(t: String) -> float: return ff.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(ff, c + Vector2(-tw.call("KIND") * 0.5, -h - 8), "KIND", HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#C9A227"))
		draw_string(ff, c + Vector2(-tw.call("COLD") * 0.5, h + 18), "COLD", HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#5A6E80"))
		draw_string(ff, c + Vector2(-h - 12 - tw.call("RULE-KEEPER"), 4), "RULE-KEEPER", HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#4A6B62"))
		draw_string(ff, c + Vector2(h + 12, 4), "REBEL", HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#C4844A"))
		var a := _pt(c, s, int(wake[0]), int(wake[1]))
		var b := _pt(c, s, int(now[0]), int(now[1]))
		draw_arc(a, 5.0, 0, TAU, 20, Color("#1C1B1A", 0.7), 1.5, true)     # the wake ghost
		if a.distance_to(b) > 1.0:
			draw_line(a, b, Color("#E0A800"), 2.0, true)
			var dir := (b - a).normalized()
			var side := Vector2(-dir.y, dir.x)
			draw_colored_polygon(PackedVector2Array([b, b - dir * 9 + side * 4.5, b - dir * 9 - side * 4.5]), Color("#E0A800"))
		draw_circle(b, 8.0, Color("#FFCC40"))
		draw_arc(b, 8.0, 0, TAU, 20, Color("#1C1B1A", 0.6), 1.0, true)

class _Bar extends Control:
	var slices := {}
	var span := 1.0
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color("#B3ADA4")
		sb.set_corner_radius_all(int(size.y * 0.5))
		draw_style_box(sb, r)
		var x := 0.0
		var cols := {"Class": Color("#4A6B62"), "Town": Color("#C9A227"), "Dive": Color("#3F8F94"), "Travel": Color("#C4844A"), "Open": Color("#B3ADA4")}
		for k in ["Class", "Town", "Dive", "Travel", "Open"]:
			var w := float(slices.get(k, 0.0)) / maxf(span, 1.0) * size.x
			if w <= 0.0:
				continue
			draw_rect(Rect2(x, 0, w, size.y), cols[k])
			x += w
