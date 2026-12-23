class_name TillTap
extends CanvasLayer
## "The double-charge" Tap (Peyton's CAFE_LOOP_SPEC_DEC12 §4): a 4x4 grid of receipt tiles from Cafe Row Coffee's
## till. Three orders were charged twice; tap one copy of each double, then REFUND. 45 s soft timer: running out
## reshuffles, no penalty. A wrong tap costs 2 s, and three wrong taps reshuffle. Nothing fails for good.
## Touch-friendly (plain Buttons). Teaches nothing real: it's spot-the-pair on fictional receipts.
## Deterministic: the shuffle is seeded from (day, attempt), and the timer uses tick delta.

signal solved
signal closed

var p := {"grid": [4, 4], "doubles": 3, "soft_timer_s": 45.0, "wrong_penalty_s": 2.0, "reshuffle_after_wrong": 3}
var tiles: Array = []          # [{"t": "10:14", "amt": 425, "pair": -1 or pair id}]
var found: Array = []          # pair ids found
var wrong := 0
var time_left := 45.0
var attempt := 0
var seed_base := 0
var is_open := false
var log_events: Array = []

var _btns: Array[Button] = []
var _lbl_time: Label
var _lbl_info: Label
var _refund: Button
var _shake := {}

func setup(params: Dictionary, seed_value: int) -> TillTap:
	for k in params:
		p[k] = params[k]
	seed_base = seed_value
	layer = 30
	_build()
	visible = false
	return self

func open() -> void:
	is_open = true
	visible = true
	attempt = 0
	_shuffle()

func close() -> void:
	is_open = false
	visible = false
	closed.emit()

func n_tiles() -> int:
	return int(p["grid"][0]) * int(p["grid"][1])

func _shuffle() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_base * 7919 + attempt * 104729 + 17
	var uniq := n_tiles() - int(p["doubles"])
	var base: Array = []
	var used := {}
	var minute := 8 * 60 + rng.randi_range(0, 30)
	while base.size() < uniq:
		minute += rng.randi_range(2, 9)
		var amt := rng.randi_range(8, 39) * 25          # $2.00 .. $9.75
		var key := "%d|%d" % [minute, amt]
		if used.has(key):
			continue
		used[key] = true
		base.append({"t": "%02d:%02d" % [minute / 60, minute % 60], "amt": amt, "pair": -1})
	var idx := range(uniq)
	for i in range(idx.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = idx[i]; idx[i] = idx[j]; idx[j] = tmp
	tiles = base.duplicate(true)
	for k in int(p["doubles"]):
		tiles[idx[k]]["pair"] = k
		var copy: Dictionary = tiles[idx[k]].duplicate()
		tiles.append(copy)
	for i in range(tiles.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = tiles[i]; tiles[i] = tiles[j]; tiles[j] = tmp
	found.clear()
	wrong = 0
	time_left = float(p["soft_timer_s"])
	log_events.append(["shuffle", attempt])
	attempt += 1
	_refresh()

## Index of one tile per still-unfound double (what a perfect player taps). Tests use this.
func answer() -> Array:
	var out: Array = []
	var seen := {}
	for i in tiles.size():
		var pr: int = tiles[i]["pair"]
		if pr >= 0 and not seen.has(pr) and not found.has(pr):
			seen[pr] = true
			out.append(i)
	return out

func press(i: int) -> bool:
	if not is_open or i < 0 or i >= tiles.size():
		return false
	var pr: int = tiles[i]["pair"]
	if pr >= 0 and not found.has(pr):
		found.append(pr)
		log_events.append(["hit", i])
		_refresh()
		return true
	if pr >= 0:
		return false            # already found: no penalty
	wrong += 1
	time_left -= float(p["wrong_penalty_s"])
	_shake[i] = 0.35
	log_events.append(["wrong", i])
	if wrong >= int(p["reshuffle_after_wrong"]):
		_lbl_info.text = "Three wrong taps. The till reprints the roll."
		_shuffle()
	else:
		_refresh()
	return false

func can_refund() -> bool:
	return found.size() >= int(p["doubles"])

func refund() -> bool:
	if not is_open or not can_refund():
		return false
	log_events.append(["refund", attempt])
	close()
	solved.emit()
	return true

func tick(delta: float) -> void:
	if not is_open:
		return
	time_left -= delta
	for k in _shake.keys():
		_shake[k] -= delta
		var b := _btns[k]
		b.position.x = sin(_shake[k] * 60.0) * 4.0 if _shake[k] > 0.0 else 0.0
		if _shake[k] <= 0.0:
			_shake.erase(k)
	if time_left <= 0.0:
		_lbl_info.text = "Time. Soft reset: new roll, no penalty."
		_shuffle()
	_lbl_time.text = "%02d s" % maxi(0, int(ceil(time_left)))

func _amt(c: int) -> String:
	return "$%d.%02d" % [c / 100, c % 100]

func _refresh() -> void:
	if _btns.is_empty():
		return
	for i in _btns.size():
		var b := _btns[i]
		var tl: Dictionary = tiles[i] if i < tiles.size() else {"t": "--", "amt": 0, "pair": -1}
		b.text = "%s\n%s" % [tl["t"], _amt(tl["amt"])]
		var hit: bool = int(tl["pair"]) >= 0 and found.has(int(tl["pair"]))
		b.modulate = Color(0.55, 1.0, 0.6) if hit else Color(1, 1, 1)
	_refund.disabled = not can_refund()
	_lbl_info.text = "Found %d / %d doubles  ·  wrong taps %d/%d" % [found.size(), int(p["doubles"]), wrong, int(p["reshuffle_after_wrong"])]

func _build() -> void:
	var root := PanelContainer.new()
	root.name = "TillTap"
	root.set_anchors_preset(Control.PRESET_CENTER)
	root.custom_minimum_size = Vector2(560, 470)
	root.position = Vector2(-280, -250)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.97, 0.95, 0.88, 0.97)
	sb.border_color = Color(1.0, 0.45, 0.65)
	sb.set_border_width_all(3)
	sb.set_content_margin_all(12)
	root.add_theme_stylebox_override("panel", sb)
	add_child(root)
	var v := VBoxContainer.new()
	root.add_child(v)
	var top := HBoxContainer.new()
	v.add_child(top)
	var title := Label.new()
	title.text = "TAP · CAFE ROW COFFEE TILL · tap the 3 double charges"
	title.add_theme_color_override("font_color", Color(0.25, 0.1, 0.2))
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	_lbl_time = Label.new()
	_lbl_time.add_theme_color_override("font_color", Color(0.8, 0.1, 0.3))
	_lbl_time.add_theme_font_size_override("font_size", 22)
	top.add_child(_lbl_time)
	var g := GridContainer.new()
	g.columns = int(p["grid"][0])
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	for i in n_tiles():
		var b := Button.new()
		b.custom_minimum_size = Vector2(124, 70)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(press.bind(i))
		var c := Control.new()       # holder so the shake offset doesn't fight the grid layout
		c.custom_minimum_size = b.custom_minimum_size
		c.add_child(b)
		g.add_child(c)
		_btns.append(b)
	_lbl_info = Label.new()
	_lbl_info.add_theme_color_override("font_color", Color(0.2, 0.2, 0.25))
	v.add_child(_lbl_info)
	var row := HBoxContainer.new()
	v.add_child(row)
	_refund = Button.new()
	_refund.text = "REFUND the doubles"
	_refund.focus_mode = Control.FOCUS_NONE
	_refund.pressed.connect(refund)
	_refund.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_refund)
	var x := Button.new()
	x.text = "Walk away (Esc)"
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(close)
	row.add_child(x)

func _unhandled_key_input(event: InputEvent) -> void:
	if is_open and event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		close()
