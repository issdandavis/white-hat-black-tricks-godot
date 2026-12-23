class_name GestureWheel
extends Node
## v6 step 5 (first_playable_gameplay_brief.md §0): the Fable-style expression wheel.
## R opens it (D-pad right on a pad). Pick with the mouse, A/D or the number keys,
## then R / click / E to do it (Esc closes). Whoever's close by reacts: likes and
## dislikes per person, Mara scores you like a judge, and a liked gesture counts as
## one rapport visit per shift (state.qualify, same rule as every other hangout).

const GESTURES := ["Thumbs Up", "Point & Laugh", "Victory Pose", "Heroic Salute", "Dramatic Bow", "Shrug", "Fart"]
const SOUNDS := {"Thumbs Up": "thumbs_up", "Point & Laugh": "point_laugh", "Victory Pose": "victory_pose",
	"Heroic Salute": "heroic_salute", "Dramatic Bow": "dramatic_bow", "Shrug": "shrug", "Fart": "fart_disqualified"}
const ICONS := {"Thumbs Up": "👍", "Point & Laugh": "☝", "Victory Pose": "✌", "Heroic Salute": "⚔", "Dramatic Bow": "🎩", "Shrug": "¯\\_(ツ)_/¯", "Fart": "💨"}
## who likes what (default for anyone not listed)
const TASTE := {
	"Mara": {"likes": ["Dramatic Bow", "Heroic Salute", "Thumbs Up", "Victory Pose"], "dislikes": ["Point & Laugh", "Fart"]},
	"Theo* (3A)": {"likes": ["Heroic Salute", "Victory Pose", "Dramatic Bow"], "dislikes": ["Shrug"]},
	"Dot*": {"likes": ["Thumbs Up", "Shrug"], "dislikes": ["Fart", "Victory Pose"]},
	"Rex*": {"likes": ["Victory Pose", "Thumbs Up"], "dislikes": ["Dramatic Bow"]},
	"": {"likes": ["Thumbs Up", "Heroic Salute", "Dramatic Bow"], "dislikes": ["Point & Laugh", "Fart"]},
}
## Mara judges (brief §5: "Dramatic Bow: 9/10. Fart: Disqualified.")
const MARA_SCORES := {"Dramatic Bow": "Dramatic Bow: 9/10. The cape was implied.", "Heroic Salute": "Heroic Salute: 8/10. Arise, Sir Jules of the Laundromat.",
	"Victory Pose": "Victory Pose: 7/10. Very Mount Olympus.", "Thumbs Up": "Thumbs Up: 6/10. Solid. Dad energy.", "Shrug": "Shrug: 5/10. Relatable.",
	"Point & Laugh": "Point & Laugh: 2/10. Rude. Funny, but rude.", "Fart": "Fart: Disqualified."}
const LIKED := ["Ha! Okay, that was good.", "Respect.", "Do that again sometime.", "...I'm telling everyone about that."]
const MEH := ["Uh. Sure.", "Not your best work.", "Hm.", "Please never do that near the pastries."]

var main: Node
var is_open := false
var sel := 0
var layer: CanvasLayer
var ui: Control
var label: Label
var _busy_t := 0.0
var _pending := ""
var _react_t := -1.0
var _mouse := Vector2.ZERO
var gesture_log: Array[String] = []          # "gesture>who:liked" (the smoke test reads it)

func setup(m: Node) -> GestureWheel:
	main = m
	name = "GestureWheel"
	m.add_child(self)
	layer = CanvasLayer.new()
	layer.layer = 20
	layer.visible = false
	add_child(layer)
	ui = Control.new()
	ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.draw.connect(_draw_wheel)
	layer.add_child(ui)
	label = Label.new()
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_outline_color", Color(0.1, 0.05, 0.2))
	label.add_theme_constant_override("outline_size", 8)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.set_anchors_preset(Control.PRESET_CENTER)
	layer.add_child(label)
	return self

func can_open() -> bool:
	var pl = main.player
	return not is_open and _busy_t <= 0.0 and not pl.frozen and not pl.seated and pl.board_state != "ride" \
		and not main.beats.busy() and not (main.photo and main.photo.active) and not main.terminal.visible

func open() -> void:
	if not can_open():
		return
	is_open = true
	main.player.frozen = true
	layer.visible = true
	_mouse = Vector2.ZERO
	main.amb.play("res://audio/sfx/gestures/wheel_open.ogg", -6.0)
	_refresh()

func close(silent := false) -> void:
	if not is_open:
		return
	is_open = false
	layer.visible = false
	main.player.frozen = false
	if not silent:
		main.amb.play("res://audio/sfx/gestures/wheel_close.ogg", -8.0)

func _move_sel(to: int) -> void:
	to = wrapi(to, 0, GESTURES.size())
	if to != sel:
		sel = to
		main.amb.play("res://audio/sfx/gestures/wheel_tick.ogg", -10.0)
	_refresh()

func _refresh() -> void:
	label.text = GESTURES[sel]
	label.position = ui.get_viewport_rect().size * 0.5 - Vector2(label.size.x * 0.5, 14)
	ui.queue_redraw()

func _unhandled_input(event: InputEvent) -> void:
	var open_key: bool = (event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R) \
		or (event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_DPAD_RIGHT)
	if not is_open:
		if open_key and can_open():
			open()
			get_viewport().set_input_as_handled()
		return
	if open_key or event.is_action_pressed("interact") or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		do_gesture(GESTURES[sel])
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE: close()
			KEY_A, KEY_LEFT: _move_sel(sel - 1)
			KEY_D, KEY_RIGHT: _move_sel(sel + 1)
			_:
				var k: int = event.keycode - KEY_1
				if k >= 0 and k < GESTURES.size():
					sel = k
					do_gesture(GESTURES[sel])
	elif event is InputEventMouseMotion:
		_mouse += event.relative
		if _mouse.length() > 40.0:
			var a := fposmod(atan2(_mouse.x, -_mouse.y), TAU)
			_move_sel(int(round(a / TAU * GESTURES.size())) % GESTURES.size())
			_mouse = _mouse.limit_length(80.0)
	get_viewport().set_input_as_handled()

## Do a gesture now (also used by tests and the --shots mode).
func do_gesture(g: String) -> void:
	close(true)
	main.amb.play("res://audio/sfx/gestures/wheel_select.ogg", -8.0)
	main.player.model.play_gesture(g)
	main.player.frozen = true
	_busy_t = PersonModel.GESTURE_TIME
	_pending = g
	_react_t = 0.7
	main.amb.play("res://audio/sfx/gestures/gesture_%s.ogg" % SOUNDS[g], -3.0)

func _process(delta: float) -> void:
	if _busy_t > 0.0:
		_busy_t -= delta
		if _busy_t <= 0.0 and not is_open:
			main.player.frozen = false
	if _react_t >= 0.0:
		_react_t -= delta
		if _react_t < 0.0:
			react(_pending)

## The nearest person who can see Jules reacts.
func react(g: String) -> String:
	var who: TownNPC = null
	var best := 7.0
	var here: Vector3 = main.player.global_position
	for group in [main.npcs, main.town_npcs]:
		for n in group:
			if not n.visible or n.model == null:
				continue
			var d: float = n.global_position.distance_to(here)
			if d < best:
				best = d
				who = n
	if who == null:
		gesture_log.append("%s>nobody" % g)
		if g == "Fart":
			main.toast("Nobody saw that. Probably for the best.")
		return ""
	var nm: String = who.npc_name
	var taste: Dictionary = TASTE.get(nm, TASTE[""])
	var liked: bool = g in taste["likes"]
	var disliked: bool = g in taste["dislikes"]
	var m: PersonModel = who.model
	if m is HeroModel and (m as HeroModel).face:
		(m as HeroModel).face.look_at_point(main.player.global_position + Vector3(0, 1.6, 0))
	if main.state.withdrawn(nm, main.beats.abs_min()):
		main.say(nm.to_upper(), "(pretends not to see)")
		gesture_log.append("%s>%s:ignored" % [g, nm])
		return "ignored"
	var line: String
	if nm == "Mara":
		line = MARA_SCORES[g]
	elif liked:
		line = LIKED[randi() % LIKED.size()]
	elif disliked:
		line = MEH[randi() % MEH.size()]
	else:
		line = "Ha. Okay."
	main.say(nm.to_upper(), line)
	if liked:
		m.mood = 1.0
		m.play_gesture("Thumbs Up" if g != "Heroic Salute" else "Heroic Salute")
		main.amb.play("res://audio/sfx/gestures/reaction_delighted.ogg", -4.0)
		if main.state.qualify(nm, "gesture", main.beats.shift_key(nm)):
			main.toast("%s liked that  (+1 rapport, once per shift)" % nm.replace("*", ""))
	elif disliked:
		m.mood = -0.8
		m.play_gesture("Shrug")
		main.amb.play("res://audio/sfx/gestures/reaction_meh.ogg", -4.0)
	get_tree().create_timer(2.5).timeout.connect(func(): if is_instance_valid(m): m.mood = 0.0)
	var res := "liked" if liked else ("disliked" if disliked else "neutral")
	gesture_log.append("%s>%s:%s" % [g, nm, res])
	return res

func _draw_wheel() -> void:
	var vs := ui.get_viewport_rect().size
	var c := vs * 0.5
	var r := minf(vs.x, vs.y) * 0.26
	ui.draw_circle(c, r * 1.25, Color(0.06, 0.03, 0.16, 0.55))
	ui.draw_arc(c, r * 1.25, 0, TAU, 64, Color(1.0, 0.8, 0.25, 0.9), 3.0)
	var font := ThemeDB.fallback_font
	for i in GESTURES.size():
		var a := float(i) / GESTURES.size() * TAU
		var p := c + Vector2(sin(a), -cos(a)) * r
		var on := i == sel
		ui.draw_circle(p, 46.0 if on else 38.0, Color(1.0, 0.24, 0.42, 0.95) if on else Color(0.16, 0.1, 0.3, 0.9))
		ui.draw_arc(p, 46.0 if on else 38.0, 0, TAU, 32, Color(1.0, 0.8, 0.25), 2.0)
		var txt: String = "%d" % (i + 1)
		ui.draw_string(font, p + Vector2(-5, -12), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 0.85, 0.4))
		var nm: String = GESTURES[i]
		var w := font.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		ui.draw_string(font, p + Vector2(-w * 0.5, 8), nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1))
	ui.draw_string(font, c + Vector2(-150, r * 1.25 + 30), "mouse / A D / 1-7 pick · R or click: do it · Esc", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(1, 1, 1, 0.85))
