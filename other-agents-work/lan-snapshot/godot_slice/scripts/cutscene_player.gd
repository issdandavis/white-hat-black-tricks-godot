class_name CutscenePlayer
extends CanvasLayer
## v10: data-driven still-panel cutscenes (manhwa / webtoon style).
## One JSON per cutscene in res://data/cutscenes/<id>.json: panels with a slow pan + zoom (Tween, sine ease),
## speech bubbles and captions, SFX words, pop-in gag inserts, and an optional 2-choice prompt on the last panel.
## [E] / Space / click = next line · [Esc] = skip to the choice (or the end) · [1] [2] or click = choose.
## Pan/zoom maths adapted from Graphy 2's panel_player_example.gd (masters are 1.15x of 1920x1080).

signal finished(choice: int)

const VIEW := Vector2(1920, 1080)
const INK := Color("2b1e4a")            # deep violet ink, never black
const PAPER := Color("fff8ec")
const CAPTION := Color("ffe7a8")
const CORAL := Color("ff3d6b")
const GOLD := Color("ffcc40")

var data: Dictionary = {}
var auto := false                 # tests / clips: lines advance on a timer, auto_choice is picked
var auto_choice := 0
var auto_line_secs := -1.0        # < 0: by text length
var playing := false
var panel_i := -1
var line_i := -1
var choice := -1
var log_events: Array = []

var _stage: Control
var _clip: Control
var _art: TextureRect
var _fx: Control                  # bubbles, inserts, sfx for this panel
var _hint: Label
var _choice_box: Control
var _tween: Tween
var _breathe: Tween
var _master := Vector2(2208, 1242)
var _next := false
var _skip := false

static func load_data(id: String) -> Dictionary:
	var path := "res://data/cutscenes/%s.json" % id
	if not FileAccess.file_exists(path):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if d is Dictionary else {}

func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	var back := ColorRect.new()
	back.color = Color("120c1e")
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(back)
	_stage = Control.new()
	_stage.size = VIEW
	add_child(_stage)
	_clip = Control.new()
	_clip.size = VIEW
	_clip.clip_contents = true
	_stage.add_child(_clip)
	_art = TextureRect.new()
	_art.stretch_mode = TextureRect.STRETCH_KEEP
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.add_child(_art)
	_fx = Control.new()
	_fx.size = VIEW
	_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.add_child(_fx)
	_hint = Label.new()
	_hint.text = "[E] next   ·   [Esc] skip"
	_hint.position = Vector2(1500, 1030)
	_hint.add_theme_font_size_override("font_size", 24)
	_hint.add_theme_color_override("font_color", Color(1, 1, 1, 0.75))
	_hint.add_theme_color_override("font_outline_color", INK)
	_hint.add_theme_constant_override("outline_size", 6)
	_stage.add_child(_hint)
	visible = false
	get_viewport().size_changed.connect(_fit)
	_fit()

func _fit() -> void:
	var vs := get_viewport().get_visible_rect().size
	var k := minf(vs.x / VIEW.x, vs.y / VIEW.y)
	_stage.scale = Vector2(k, k)
	_stage.position = (vs - VIEW * k) * 0.5

## Plays the cutscene; returns the choice index (or -1 when it has no choice).
func play(id: String) -> int:
	data = load_data(id)
	if data.is_empty():
		push_warning("cutscene %s: no data" % id)
		return -1
	playing = true
	visible = true
	choice = -1
	_skip = false
	log_events.append(["start", id])
	var panels: Array = data.get("panels", [])
	for i in panels.size():
		var last := i == panels.size() - 1
		if _skip and not last:
			continue
		await _play_panel(i, panels[i])
		if not playing:
			break
	visible = false
	playing = false
	log_events.append(["end", id, choice])
	finished.emit(choice)
	return choice

func skip() -> void:
	_skip = true
	_next = true
	log_events.append(["skip", panel_i])

## Stop at once (movie opener, tests). pick is used if a choice never happened.
func cancel(pick := 0) -> void:
	_skip = true
	_next = true
	if choice < 0:
		choice = pick
	if _tween:
		_tween.kill()
	if _breathe:
		_breathe.kill()
	if _choice_box:
		_choice_box.queue_free()
		_choice_box = null
	visible = false
	playing = false
	log_events.append(["cancel", panel_i, choice])

func _input(ev: InputEvent) -> void:
	if not playing:
		return
	if ev.is_action_pressed("ui_cancel"):
		skip()
	elif ev.is_action_pressed("interact") or ev.is_action_pressed("ui_accept") or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT and _choice_box == null):
		_next = true
	elif _choice_box and ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode == KEY_1:
			_pick(0)
		elif ev.keycode == KEY_2:
			_pick(1)
	else:
		return
	get_viewport().set_input_as_handled()

func _play_panel(i: int, p: Dictionary) -> void:
	panel_i = i
	log_events.append(["panel", i])
	for c in _fx.get_children():
		c.queue_free()
	var tex: Texture2D = load(String(data.get("dir", "")) + String(p["tex"]))
	_art.texture = tex
	_master = tex.get_size()
	_art.size = _master
	_art.pivot_offset = Vector2.ZERO
	var from := _v2(p.get("from", [0.5, 0.5]))
	var to := _v2(p.get("to", [0.5, 0.5]))
	var z0 := float(p.get("z0", 1.0))
	var z1 := float(p.get("z1", 1.0))
	_apply(from, z0)
	if String(p.get("in", "fade")) == "fade":
		_clip.modulate.a = 0.0
		create_tween().tween_property(_clip, "modulate:a", 1.0, 0.5)
	else:
		_clip.modulate.a = 1.0          # jokes are hard cuts
	if _tween:
		_tween.kill()
	if _breathe:
		_breathe.kill()
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_method(func(v: float) -> void: _apply(from.lerp(to, v), lerpf(z0, z1, v)), 0.0, 1.0, float(p.get("secs", 6.0)))
	if p.get("breathe", false):
		# the choice hold: a slow breath back and forth, never auto-advances
		_tween.finished.connect(func() -> void:
			if panel_i == i and playing:
				_breathe = create_tween().set_loops().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
				_breathe.tween_method(func(v: float) -> void: _apply(to.lerp(from, v), lerpf(z1, z0, v)), 0.0, 1.0, float(p.get("secs", 6.0)))
				_breathe.tween_method(func(v: float) -> void: _apply(from.lerp(to, v), lerpf(z0, z1, v)), 0.0, 1.0, float(p.get("secs", 6.0))))
	if p.has("sfx"):
		_sfx(p["sfx"])
	for ins in p.get("inserts", []):
		_insert(ins)
	await get_tree().create_timer(0.6 if String(p.get("in", "fade")) == "fade" else 0.25).timeout
	var lines: Array = p.get("lines", [])
	var shown: Array[Control] = []
	for li in lines.size():
		if _skip:
			break
		line_i = li
		var ln: Dictionary = lines[li]
		# a new line from the same speaker / slot replaces the old bubble there
		for s in shown:
			if is_instance_valid(s) and s.get_meta("at") == ln.get("at"):
				s.queue_free()
		var b := _bubble(ln)
		shown.append(b)
		log_events.append(["line", i, li, String(ln.get("who", ""))])
		await _wait_next(String(ln.get("text", "")))
	if p.has("choice"):
		await _ask(p["choice"])

func _wait_next(text: String) -> void:
	_next = false
	var t := 0.0
	var need := auto_line_secs if auto_line_secs >= 0.0 else 1.1 + 0.045 * text.length()
	while not _next and playing:
		await get_tree().process_frame
		t += get_process_delta_time()
		if auto and t >= need:
			break
	_next = false

func _ask(c: Dictionary) -> void:
	_hint.text = "[1] [2] choose"
	_choice_box = Control.new()
	_choice_box.size = VIEW
	_choice_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_choice_box.modulate.a = 0.0
	_stage.add_child(_choice_box)
	var pr := _box(String(c.get("prompt", "")), CAPTION, 720.0, 30)
	pr.position = Vector2(60, 820)
	_choice_box.add_child(pr)
	var opts: Array = c.get("options", [])
	for k in opts.size():
		var bt := Button.new()
		bt.text = "%d · %s" % [k + 1, opts[k]]
		bt.add_theme_font_size_override("font_size", 32)
		var sb := StyleBoxFlat.new()
		sb.bg_color = PAPER
		sb.border_color = GOLD if k == 0 else CORAL
		sb.set_border_width_all(4)
		sb.set_corner_radius_all(16)
		sb.content_margin_left = 26
		sb.content_margin_right = 26
		sb.content_margin_top = 12
		sb.content_margin_bottom = 12
		bt.add_theme_stylebox_override("normal", sb)
		var sh := sb.duplicate() as StyleBoxFlat
		sh.bg_color = Color("ffe7a8")
		bt.add_theme_stylebox_override("hover", sh)
		bt.add_theme_stylebox_override("focus", sh)
		bt.add_theme_color_override("font_color", INK)
		bt.add_theme_color_override("font_hover_color", INK)
		bt.position = Vector2(1180, 800 + k * 96)
		bt.custom_minimum_size = Vector2(680, 0)
		bt.pressed.connect(_pick.bind(k))
		_choice_box.add_child(bt)
	create_tween().tween_property(_choice_box, "modulate:a", 1.0, 0.4).set_delay(1.0)
	log_events.append(["choice_shown"])
	var t := 0.0
	while choice < 0 and playing:
		await get_tree().process_frame
		t += get_process_delta_time()
		if auto and t > 2.0:
			_pick(auto_choice)
	_choice_box.queue_free()
	_choice_box = null
	_hint.text = "[E] next   ·   [Esc] skip"

func _pick(k: int) -> void:
	if choice >= 0:
		return
	choice = k
	log_events.append(["choice", k])

# ---------------------------------------------------------------- drawing
func _box(text: String, col: Color, width: float, font := 30, who := "") -> PanelContainer:
	var pc := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = col
	sb.border_color = INK
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(4 if col == CAPTION else 26)
	sb.content_margin_left = 22
	sb.content_margin_right = 22
	sb.content_margin_top = 12
	sb.content_margin_bottom = 14
	sb.shadow_color = Color(INK, 0.35)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(4, 5)
	pc.add_theme_stylebox_override("panel", sb)
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 2)
	pc.add_child(vb)
	if who != "":
		var n := Label.new()
		n.text = who
		n.add_theme_font_size_override("font_size", 20)
		n.add_theme_color_override("font_color", CORAL)
		vb.add_child(n)
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(minf(width, 120.0 + text.length() * font * 0.52), 0)
	l.add_theme_font_size_override("font_size", font)
	l.add_theme_color_override("font_color", INK)
	vb.add_child(l)
	return pc

func _bubble(ln: Dictionary) -> Control:
	var cap := String(ln.get("kind", "bubble")) == "caption"
	var b := _box(String(ln.get("text", "")), CAPTION if cap else PAPER, 640.0 if cap else 560.0, 28 if cap else 32, "" if cap else String(ln.get("who", "")))
	var at := _v2(ln.get("at", [0.05, 0.08]))
	b.position = at * VIEW
	b.set_meta("at", ln.get("at"))
	b.pivot_offset = Vector2(40, 30)
	b.scale = Vector2(0.85, 0.85)
	b.modulate.a = 0.0
	_fx.add_child(b)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(b, "scale", Vector2.ONE, 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(b, "modulate:a", 1.0, 0.12)
	return b

func _sfx(s: Dictionary) -> void:
	var l := Label.new()
	l.text = String(s.get("text", ""))
	l.add_theme_font_size_override("font_size", 120)
	l.add_theme_color_override("font_color", GOLD)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 22)
	l.position = _v2(s.get("at", [0.5, 0.2])) * VIEW
	l.rotation = deg_to_rad(-8.0)
	l.pivot_offset = Vector2(160, 60)
	l.scale = Vector2(1.6, 1.6)
	_fx.add_child(l)
	create_tween().tween_property(l, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	log_events.append(["sfx", l.text])

func _insert(ins: Dictionary) -> void:
	var tex: Texture2D = load(String(data.get("dir", "")) + String(ins["tex"]))
	var w := float(ins.get("w", 0.2)) * VIEW.x
	var sz := Vector2(w, w * tex.get_size().y / tex.get_size().x)
	var frame := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = PAPER
	sb.border_color = INK
	sb.set_border_width_all(6)
	sb.set_content_margin_all(8)
	sb.shadow_color = Color(INK, 0.4)
	sb.shadow_size = 8
	frame.add_theme_stylebox_override("panel", sb)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tr := TextureRect.new()
	tr.texture = tex
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	tr.custom_minimum_size = sz
	frame.add_child(tr)
	frame.position = _v2(ins.get("at", [0.7, 0.5])) * VIEW
	frame.pivot_offset = sz * 0.5
	frame.scale = Vector2.ZERO
	frame.rotation = deg_to_rad(4.0 if frame.position.x > VIEW.x * 0.5 else -4.0)
	_fx.add_child(frame)
	# pop with a 0.15 s scale overshoot (Graphy 2's notes)
	var tw := create_tween()
	tw.tween_interval(float(ins.get("delay", 0.3)))
	tw.tween_property(frame, "scale", Vector2(1.12, 1.12), 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(frame, "scale", Vector2.ONE, 0.08)
	log_events.append(["insert", String(ins["tex"])])

## centre = normalised crop centre on the master, zoom = how far in (1.0 = a 1920x1080 window of the master)
func _apply(centre: Vector2, zoom: float) -> void:
	_art.scale = Vector2.ONE * zoom
	var c := centre * _master
	var half := VIEW * 0.5 / zoom
	c = c.clamp(half, _master - half)
	_art.position = VIEW * 0.5 - c * zoom

static func _v2(a: Variant) -> Vector2:
	if a is Array and a.size() >= 2:
		return Vector2(float(a[0]), float(a[1]))
	return Vector2(0.5, 0.5)
