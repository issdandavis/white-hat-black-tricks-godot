extends Node3D
## MOVING DAY — intro cutscene for the one-block slice.
## Design doc beat 10 ("Moving day, the laundromat building"), the slice's
## opening scene: Jules leaves the dorm, the free ugly green couch stamped
## PROPERTY OF HARBOR COMMUNITY COLLEGE, it jams on the landing (physics only
## for the wobble), Mara sits on one end, the upstairs neighbor brings two
## sodas, and the player chooses: keep wrestling the couch, or sit and meet him.
##
## Everything is a pure function of time t, so Movie Maker renders it
## frame-perfect:  godot --path . --write-movie out.avi --fixed-fps 30 res://scenes/intro.tscn
## In the normal game, play it and then it switches to the slice (main.tscn).

const LENGTH := 69.0
const ANG := 23.63   # stair pitch in degrees (3.5 m rise over 8 m)

var t := 0.0
var world: WorldBuilder
var clock: DayNight
var cam: Camera3D
var jules: PersonModel
var mara: PersonModel
var neighbor: PersonModel
var couch: Node3D
var dorm_box: Node3D
var cans: Array[Node3D] = []
var bus: Node3D
var caption_name: Label
var caption_text: Label
var caption_panel: PanelContainer
var title: Label
var subtitle: Label
var fade: ColorRect
var choice: PanelContainer
var choice_a: Label
var choice_b: Label
var _prev := {}
var movie := false

# ---------- dialogue (start, end, speaker, line) ----------
const LINES := [
	[8.2, 10.8, "BUS DRIVER", "Cafe Row! Community coll— sorry. \"Harbor State UNIVERSITY.\""],
	[11.6, 14.8, "JULES", "Bye, dorm. Hello, apartment above a laundromat."],
	[16.0, 19.3, "JULES", "It's hideous.  ...It's perfect."],
	[20.6, 23.2, "MARA", "You're the new kid above the laundromat? That couch is NOT making it up those stairs."],
	[23.3, 25.0, "JULES", "Bet you a latte."],
	[27.0, 29.6, "MARA", "Pivot. PIVOT!"],
	[30.0, 33.6, "JULES", "Why is it heavier going UP?"],
	[36.2, 38.2, "JULES", "...It's stuck."],
	[38.4, 41.0, "MARA", "It's not stuck. It lives here now."],
	[41.6, 43.6, "MARA", "Honestly? Great couch."],
	[44.2, 46.6, "UPSTAIRS NEIGHBOR", "Couch jammed on the landing. Classic move-in."],
	[46.8, 49.4, "UPSTAIRS NEIGHBOR", "I'm right upstairs. Soda?"],
	[49.6, 52.0, "MARA", "Take the soda, new kid. You owe me a latte."],
	[57.3, 59.8, "JULES", "...Okay. Five minutes."],
	[60.6, 63.0, "MARA", "\"Five minutes,\" he says."],
]

# ---------- camera shots (start, end, cam_from, cam_to, look_from, look_to, fov) ----------
var SHOTS := [
	[0.0, 7.0, Vector3(-4, 24, 36), Vector3(2, 7, 15), Vector3(3, 1, -6), Vector3(4, 2.5, -6), 55.0],
	[7.0, 15.0, Vector3(-5.2, 1.9, -3.3), Vector3(-4.0, 1.9, -3.4), Vector3(-13, 1.6, 0.5), Vector3(-7.5, 1.3, -1.4), 58.0],
	[15.0, 19.5, Vector3(11.0, 1.05, 0.9), Vector3(10.7, 1.1, 0.5), Vector3(10.2, 0.75, -1.5), Vector3(10.1, 0.8, -1.5), 52.0],
	[19.5, 25.0, Vector3(13.0, 2.4, 5.0), Vector3(12.0, 2.2, 4.4), Vector3(10.8, 1.1, -1.4), Vector3(10.4, 1.2, -1.4), 58.0],
	[25.0, 35.0, Vector3(9.4, 1.9, 3.8), Vector3(9.4, 5.6, -3.2), Vector3(8.5, 1.2, -2.0), Vector3(7.2, 3.6, -8.0), 62.0],
	[35.0, 43.5, Vector3(11.0, 5.4, -7.2), Vector3(10.6, 5.2, -7.6), Vector3(7.2, 4.2, -9.8), Vector3(7.2, 4.1, -10.2), 55.0],
	[43.5, 52.0, Vector3(11.8, 5.8, -13.0), Vector3(11.4, 5.6, -12.4), Vector3(7.2, 4.4, -11.4), Vector3(7.2, 4.3, -11.0), 55.0],
	[52.0, 60.0, Vector3(13.0, 6.2, -6.5), Vector3(12.4, 6.0, -7.0), Vector3(7.2, 4.0, -10.6), Vector3(7.2, 4.0, -10.6), 58.0],
	[60.0, 70.0, Vector3(12.4, 6.0, -7.0), Vector3(3, 17, 27), Vector3(7.2, 4.0, -10.6), Vector3(4, 2, -6), 58.0],
]

func _ready() -> void:
	movie = OS.has_feature("movie") or "--write-movie" in OS.get_cmdline_args()
	if not movie and GameState.has_save() and not "--intro" in OS.get_cmdline_user_args():
		get_tree().change_scene_to_file.call_deferred("res://scenes/main.tscn")   # continue your save
		return
	world = WorldBuilder.new(self)
	world.build()
	world.refs["couch"].visible = false      # it hasn't made it upstairs yet
	bus = world.refs["bus"]
	clock = DayNight.new()
	clock.neon = world.neon_mats
	clock.lamps = world.lamps
	clock.paused = true
	add_child(clock)
	clock.setup(self)
	cam = Camera3D.new()
	add_child(cam)
	cam.current = true
	jules = _person({"hero": "jules", "body_color": Color(0.2, 0.21, 0.24), "accent": Color(1.0, 0.42, 0.36), "shirt": Color(0.6, 0.6, 0.62), "shoes": Color(0.16, 0.16, 0.18), "skin": Color(0.62, 0.42, 0.3), "hair": Color(0.08, 0.06, 0.1), "hat": true, "outfit": "hoodie", "backpack": true, "hair_style": "swept", "pants": Color(0.13, 0.15, 0.22), "eye_color": Color(0.32, 0.2, 0.12), "brow": "arched"})
	mara = _person({"hero": "mara", "body_color": Color(1.0, 0.55, 0.25), "accent": Color(1.0, 0.3, 0.8), "skin": Color(0.9, 0.7, 0.55), "hair": Color(0.85, 0.2, 0.35), "outfit": "apron", "hair_style": "bun", "eye_color": Color(0.25, 0.45, 0.3), "brow": "arched", "shoes": Color(0.3, 0.25, 0.3)})
	neighbor = _person({"body_color": Color(0.35, 0.8, 0.5), "accent": Color(1.0, 0.8, 0.25), "skin": Color(0.75, 0.55, 0.4), "hair": Color(0.1, 0.1, 0.1), "outfit": "tee", "hair_style": "long", "height": 1.05, "bottom": "shorts", "pants": Color(0.4, 0.38, 0.3), "shoes": Color(0.9, 0.35, 0.3)})
	couch = world.make_couch(self, Vector3(10.2, 0, -1.4), 0.0)
	var free_sign := Node3D.new()
	add_child(free_sign)
	world.cyl(free_sign, 0.04, 1.2, Vector3(12.0, 0.6, -1.0), Color(0.5, 0.35, 0.2))
	world.box(free_sign, Vector3(1.3, 0.75, 0.04), Vector3(12.0, 1.35, -1.0), Color(1, 1, 0.92), false)
	world.make_sign(free_sign, "FREE!\nHarbor State surplus\n(if you can get it upstairs)", Vector3(12.0, 1.35, -0.97), Color(0.9, 0.1, 0.5), 20, 0.0, Color(1, 1, 1))
	dorm_box = world.box(self, Vector3(0.55, 0.4, 0.4), Vector3.ZERO, Color(0.85, 0.65, 0.4), false)
	world.make_sign(dorm_box, "DORM STUFF", Vector3(0, 0, 0.21), Color(0.2, 0.1, 0.1), 14, 0.0, Color(1, 0.9, 0.7))
	for i in 2:
		var c := world.cyl(self, 0.06, 0.17, Vector3.ZERO, [Color(1.0, 0.3, 0.6), Color(0.3, 0.9, 1.0)][i], false, 0.6)
		cans.append(c)
	_build_ui()
	_apply(0.0, 0.0)

func _person(look: Dictionary) -> PersonModel:
	var p := PersonModel.create(look)
	p.build()
	add_child(p)
	return p

func _build_ui() -> void:
	var ui := CanvasLayer.new()
	add_child(ui)
	caption_panel = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.03, 0.16, 0.82)
	sb.border_color = Color(1.0, 0.3, 0.8)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(12)
	sb.set_content_margin_all(14)
	caption_panel.add_theme_stylebox_override("panel", sb)
	caption_panel.anchor_left = 0.14
	caption_panel.anchor_right = 0.86
	caption_panel.anchor_top = 0.80
	caption_panel.anchor_bottom = 0.95
	ui.add_child(caption_panel)
	var v := VBoxContainer.new()
	caption_panel.add_child(v)
	caption_name = Label.new()
	caption_name.add_theme_font_size_override("font_size", 20)
	caption_name.add_theme_color_override("font_color", Color(0.2, 0.95, 1.0))
	v.add_child(caption_name)
	caption_text = Label.new()
	caption_text.add_theme_font_size_override("font_size", 26)
	caption_text.add_theme_color_override("font_color", Color(1, 1, 1))
	caption_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(caption_text)
	title = _big_label(ui, 64, Color(1.0, 0.85, 0.3), 0.36)
	subtitle = _big_label(ui, 28, Color(0.2, 0.95, 1.0), 0.50)
	choice = PanelContainer.new()
	var sb2 := sb.duplicate()
	sb2.border_color = Color(0.2, 0.95, 1.0)
	choice.add_theme_stylebox_override("panel", sb2)
	choice.anchor_left = 0.60
	choice.anchor_right = 0.95
	choice.anchor_top = 0.30
	choice.anchor_bottom = 0.52
	ui.add_child(choice)
	var cv := VBoxContainer.new()
	choice.add_child(cv)
	var ch := Label.new()
	ch.text = "WHAT DOES JULES DO?"
	ch.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3))
	ch.add_theme_font_size_override("font_size", 20)
	cv.add_child(ch)
	choice_a = Label.new()
	choice_a.add_theme_font_size_override("font_size", 26)
	cv.add_child(choice_a)
	choice_b = Label.new()
	choice_b.add_theme_font_size_override("font_size", 26)
	cv.add_child(choice_b)
	fade = ColorRect.new()
	fade.color = Color(0.03, 0.01, 0.08, 1)
	fade.anchor_right = 1.0
	fade.anchor_bottom = 1.0
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(fade)

func _big_label(ui: CanvasLayer, size: int, col: Color, y: float) -> Label:
	var l := Label.new()
	l.anchor_left = 0.0
	l.anchor_right = 1.0
	l.anchor_top = y
	l.anchor_bottom = y + 0.12
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.15, 0.03, 0.3))
	l.add_theme_constant_override("outline_size", 16)
	ui.add_child(l)
	return l

# ---------- keyframe helpers ----------
static func ss(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)

static func kf(time: float, keys: Array):
	if time <= keys[0][0]:
		return keys[0][1]
	for i in range(keys.size() - 1):
		var a: Array = keys[i]
		var b: Array = keys[i + 1]
		if time <= b[0]:
			var u := ss((time - a[0]) / maxf(b[0] - a[0], 0.0001))
			return lerp(a[1], b[1], u)
	return keys[keys.size() - 1][1]

func ramp_point(s: float) -> Vector3:
	return Vector3(7.2, 3.5 * clampf(s, 0.0, 1.0), -2.0 - 8.0 * s)

# ---------- the scene as a function of time ----------
func _process(delta: float) -> void:
	t += delta
	_apply(t, delta)
	if t >= LENGTH:
		if movie:
			get_tree().quit()
		else:
			_to_game()

func _to_game() -> void:
	GameState.pending = {"post_intro": true}
	get_tree().change_scene_to_file("res://scenes/main.tscn")

func _unhandled_input(event: InputEvent) -> void:
	if not movie and event is InputEventKey and event.pressed and event.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_SPACE]:
		_to_game()
	elif not movie and event is InputEventScreenTouch and event.pressed and t > 1.0:   # Dec 10 mobile: tap skips
		_to_game()

func _apply(time: float, delta: float) -> void:
	# clock: golden summer afternoon -> neon night
	clock.minute = kf(time, [[0.0, 17.0 * 60.0], [50.0, 18.6 * 60.0], [60.0, 21.2 * 60.0], [68.0, 21.9 * 60.0]])
	clock.apply()
	_camera(time)
	_bus(time)
	_actors(time, delta)
	_ui(time)

func _camera(time: float) -> void:
	for s in SHOTS:
		if time >= s[0] and time < s[1]:
			var u := ss((time - s[0]) / (s[1] - s[0]))
			if s[0] >= 60.0:
				u = ss(u)   # slower ease for the final crane
			var pos: Vector3 = s[2].lerp(s[3], u)
			var look: Vector3 = s[4].lerp(s[5], u)
			if s[0] == 7.0:   # follow Jules once he's off the bus
				look = look.lerp(jules.position + Vector3(0, 1.2, 0), clampf((time - 11.0) / 1.5, 0.0, 1.0))
			if s[0] == 25.0 or s[0] == 35.0:
				look = look.lerp(couch.position + Vector3(0, 0.3, 0), 0.6)
			cam.position = pos
			cam.fov = s[6]
			if not pos.is_equal_approx(look):
				cam.look_at(look, Vector3.UP)
			return

func _bus(time: float) -> void:
	var x: float = kf(time, [[7.0, -70.0], [10.0, -13.0], [12.8, -13.0], [16.0, 60.0]])
	bus.position = Vector3(x, 0, 2.6)

func _place(p: PersonModel, pos: Vector3, delta: float, face = null) -> void:
	var last: Vector3 = _prev.get(p, pos)
	var vel := (pos - last) / maxf(delta, 0.0001)
	_prev[p] = pos
	p.position = pos
	var flat := Vector2(vel.x, vel.z)
	if face != null:
		p.rotation.y = face
	elif flat.length() > 0.3:
		p.rotation.y = lerp_angle(p.rotation.y, atan2(vel.x, vel.z), 0.25)
	p.animate(delta, flat.length() if delta > 0.0 else 0.0)

func _actors(time: float, delta: float) -> void:
	var UP_RAMP := PI           # facing -z (up the stairs)
	var DOWN_RAMP := 0.0
	# --- Jules ---
	var jp: Vector3
	var jface = null
	jules.visible = time >= 10.8
	jules.sitting = false
	if time < 25.0:
		jp = kf(time, [[10.8, Vector3(-12.0, 0, 1.0)], [12.0, Vector3(-11.6, 0, -1.4)], [15.0, Vector3(5.0, 0, -1.4)], [17.5, Vector3(8.9, 0, 0.1)], [26.0, Vector3(8.9, 0, 0.1)]])
		if time > 17.5:
			jface = atan2(10.2 - 8.9, -1.4 - 0.1) if time < 21.0 else atan2(12.3 - 8.9, -0.8 - 0.1)
	elif time < 35.0:
		var s: float = _couch_s(time)
		jp = ramp_point(s + 0.15) if time >= 27.0 else Vector3(kf(time, [[25.0, 8.9], [27.0, 7.2]]), 0, kf(time, [[25.0, 0.1], [27.0, -3.2]]))
		jface = UP_RAMP
	elif time < 57.0:
		jp = kf(time, [[35.0, ramp_point(0.96)], [36.0, Vector3(7.2, 3.5, -11.0)], [43.0, Vector3(7.2, 3.5, -11.0)], [44.5, Vector3(7.0, 3.5, -11.3)]])
		jface = DOWN_RAMP if time < 43.5 else PI * 0.9
	else:
		jp = kf(time, [[57.0, Vector3(7.0, 3.5, -11.3)], [58.5, Vector3(7.35, 3.95, -10.05)]])
		jface = 0.0
		jules.sitting = time > 58.5
	jules.carry = time >= 25.0 and time < 35.5
	_place(jules, jp, delta, jface)
	dorm_box.visible = time >= 10.8 and time < 17.5
	dorm_box.position = jules.position + Vector3(0, 1.05, 0) + Vector3(sin(jules.rotation.y), 0, cos(jules.rotation.y)) * 0.35
	dorm_box.rotation.y = jules.rotation.y
	# --- couch ---
	if time < 25.0:
		couch.position = Vector3(10.2, 0, -1.4)
		couch.rotation_degrees = Vector3.ZERO
	elif time < 27.0:
		couch.position = kf(time, [[25.0, Vector3(10.2, 0, -1.4)], [25.6, Vector3(10.2, 0.8, -1.4)], [27.0, ramp_point(0.0) + Vector3(0, 0.8, 0)]])
		couch.rotation_degrees = Vector3(0, kf(time, [[25.6, 0.0], [27.0, 90.0]]), 0)
	else:
		var s2: float = _couch_s(time)
		var wob := 0.0
		if time > 35.6 and time < 41.0:
			wob = sin((time - 35.6) * 14.0) * 7.0 * exp(-(time - 35.6) * 0.7)   # the jam: physics-y wobble
		var jam_tilt: float = kf(time, [[34.5, ANG], [35.8, ANG + 14.0]])
		couch.position = ramp_point(s2) + Vector3(0, kf(time, [[27.0, 0.8], [35.0, 0.8], [35.8, 0.55]]), 0)
		couch.rotation_degrees = Vector3(wob * 0.4, 90.0 + kf(time, [[34.5, 0.0], [35.8, 18.0]]), jam_tilt + wob)
	# --- Mara ---
	var mp: Vector3
	var mface = null
	mara.sitting = false
	mara.visible = time >= 19.5
	if time < 25.0:
		mp = kf(time, [[19.5, Vector3(15.0, 0, -5.5)], [21.8, Vector3(12.3, 0, -0.8)]])
		if time > 21.8:
			mface = atan2(8.9 - 12.3, 0.1 + 0.8)
	elif time < 41.0:
		var s3: float = _couch_s(time)
		mp = ramp_point(s3 - 0.15) if time >= 27.0 else Vector3(kf(time, [[25.0, 12.3], [27.0, 7.2]]), 0, kf(time, [[25.0, -0.8], [27.0, -0.4]]))
		if time > 35.0:
			mp = ramp_point(0.79)
		mface = UP_RAMP
	else:
		mp = kf(time, [[41.0, ramp_point(0.79)], [42.0, ramp_point(0.86) + Vector3(0.15, 0.55, 0)]])
		mface = 0.0
		mara.sitting = time > 41.8
	mara.carry = time >= 25.0 and time < 35.5
	_place(mara, mp, delta, mface)
	# --- upstairs neighbor + two sodas ---
	neighbor.visible = time >= 43.6
	var np: Vector3 = kf(time, [[43.6, Vector3(7.4, 3.5, -13.7)], [45.6, Vector3(7.5, 3.5, -12.0)]])
	_place(neighbor, np, delta, 0.0 if time > 45.6 else null)
	neighbor.gesture(kf(time, [[46.6, 0.0], [47.4, 0.55], [49.5, 0.55], [50.5, 0.0]]))
	for i in 2:
		var hand := neighbor.position + Vector3(0.25 - 0.5 * i, 1.0, 0.35)
		if i == 0:
			hand = neighbor.position + Vector3(0.4, kf(time, [[46.6, 1.0], [47.4, 1.9]]), 0.45)
		if time > 55.5:   # one soda goes to Jules
			var give := jules.position + Vector3(0.3, 1.0 if not jules.sitting else 0.7, 0.3)
			hand = give if i == 0 else hand
		cans[i].position = hand
		cans[i].visible = neighbor.visible

func _couch_s(time: float) -> float:
	return kf(time, [[27.0, 0.0], [29.5, 0.32], [31.0, 0.42], [34.5, 0.84], [35.8, 0.93]])

func _ui(time: float) -> void:
	# fade in / out
	fade.color.a = kf(time, [[0.0, 1.0], [1.2, 0.0], [66.8, 0.0], [68.6, 1.0]])
	# title cards
	var tv: float = 0.0
	if time < 7.5:
		title.text = "MOVING DAY"
		subtitle.text = "Harbor State  ·  Summer, Year One"
		tv = kf(time, [[0.8, 0.0], [1.8, 1.0], [5.8, 1.0], [6.8, 0.0]])
	else:
		title.text = "WHITE HAT, BLACK TRICKS"
		subtitle.text = "one-block slice  ·  Godot prototype  ·  everything sandboxed & fictional"
		tv = kf(time, [[63.2, 0.0], [64.4, 1.0], [68.6, 1.0]])
	title.modulate.a = tv
	subtitle.modulate.a = tv
	# captions
	var shown := false
	for l in LINES:
		if time >= l[0] and time <= l[1]:
			caption_name.text = l[2]
			caption_text.text = l[3]
			shown = true
	caption_panel.visible = shown
	# the choice
	choice.visible = time >= 52.2 and time < 57.2
	var pick_b := time > 55.0
	choice_a.text = ("    " if pick_b else "▶  ") + "Keep wrestling the couch"
	choice_b.text = ("▶  " if pick_b else "    ") + "Sit and meet him"
	choice_a.add_theme_color_override("font_color", Color(0.7, 0.7, 0.8) if pick_b else Color(1, 1, 1))
	choice_b.add_theme_color_override("font_color", Color(1.0, 0.3, 0.8) if pick_b else Color(0.7, 0.7, 0.8))
