class_name PhotoMode
extends Node
## v6 F2 (ART_PUNCH_LIST): photo mode / movie camera, so gameplay can be shot like
## Sims machinima. P toggles it. A free orbit around any character with slow
## camera moves, depth of field on the eyes, 2.39:1 letterbox, the HUD hidden,
## six grade presets (ART_DIRECTION §14), slow motion and a "hold expression"
## picker for the 3D faces. F12 saves a picture to user://photos/.
##
## Keys (only while photo mode is on, none of them are game actions):
##   arrows / mouse drag  orbit        Z / X or wheel  zoom      Q / E  raise / lower the look point
##   R  camera move (still, drift, dolly in, crane, handheld)   N / Tab  next person
##   1-6 grade (Warm Day, Golden, Blue Hour, Rain Night, Heavy Beat, Old Camcorder), 0 no grade
##   B letterbox   O depth of field   J slow motion   L hold expression   H help   F12 picture   P / Esc leave

const GRADES := ["None", "Warm Day", "Golden", "Blue Hour", "Rain Night", "Heavy Beat", "Old Camcorder"]
const MOVES := ["Still", "Slow drift", "Dolly in", "Crane", "Handheld"]
const EXPRESSIONS := ["(live)", "neutral", "smirk", "laugh", "shock", "deadpan", "worried"]

var main: Node
var active := false
var cam: Camera3D
var attrs: CameraAttributesPractical
var env_copy: Environment
var layer: CanvasLayer
var bars: Array[ColorRect] = []
var camcorder: ColorRect
var help: Label
var info: Label
var target: Node3D            # a PersonModel
var targets: Array[Node3D] = []
var t_index := 0
var yaw := 0.6
var pitch := -0.12
var dist := 3.2
var height := 1.5             # look point above the target's feet (eyes for close-ups)
var grade := 0
var move := 1
var letterbox := true
var dof := true
var slowmo := false
var expr := 0
var _move_t := 0.0
var _env_t := 0
var _hidden_layers: Array[CanvasLayer] = []
var _old_cam: Camera3D
var _old_heavy := 0.0
var _old_scale := 1.0
var drive_player := true      # false when a scripted shot (the movie) animates the cast itself

func setup(m: Node) -> PhotoMode:
	main = m
	name = "PhotoMode"
	process_mode = Node.PROCESS_MODE_ALWAYS
	m.add_child(self)
	cam = Camera3D.new()
	cam.name = "PhotoCam"
	cam.fov = 40.0
	cam.far = 2600.0
	attrs = CameraAttributesPractical.new()
	cam.attributes = attrs
	add_child(cam)
	_build_ui()
	set_process(false)
	return self

func _build_ui() -> void:
	layer = CanvasLayer.new()
	layer.layer = 50
	layer.visible = false
	add_child(layer)
	camcorder = ColorRect.new()
	camcorder.set_anchors_preset(Control.PRESET_FULL_RECT)
	camcorder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/camcorder.gdshader")
	camcorder.material = sm
	camcorder.visible = false
	layer.add_child(camcorder)
	for i in 2:
		var r := ColorRect.new()
		r.color = Color.BLACK
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		layer.add_child(r)
		bars.append(r)
	info = Label.new()
	info.add_theme_font_size_override("font_size", 15)
	info.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	info.add_theme_constant_override("outline_size", 5)
	info.position = Vector2(18, 14)
	layer.add_child(info)
	help = Label.new()
	help.add_theme_font_size_override("font_size", 14)
	help.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	help.add_theme_constant_override("outline_size", 5)
	help.text = "PHOTO MODE   arrows/drag orbit · Z/X zoom · Q/E up/down · R move · N next person\n1-6 grade · 0 none · B letterbox · O focus blur · J slow-mo · L expression · H hide help · F12 picture · P leave"
	layer.add_child(help)

func _layout() -> void:
	var vs := layer.get_viewport().get_visible_rect().size if layer.is_inside_tree() else Vector2(1280, 720)
	var bar_h := maxf(0.0, (vs.y - vs.x / 2.39) * 0.5) if letterbox else 0.0
	bars[0].position = Vector2.ZERO
	bars[0].size = Vector2(vs.x, bar_h)
	bars[1].position = Vector2(0, vs.y - bar_h)
	bars[1].size = Vector2(vs.x, bar_h)
	help.position = Vector2(18, vs.y - bar_h - 50)
	info.position = Vector2(18, bar_h + 10)

# ------------------------------------------------------------------ on / off
func toggle() -> void:
	if active:
		leave()
	else:
		enter()

func enter(focus: Node3D = null) -> void:
	if active:
		return
	active = true
	_gather_targets()
	target = focus if focus else (main.player.model as Node3D)
	t_index = maxi(0, targets.find(target))
	_old_cam = main.get_viewport().get_camera_3d()
	_old_heavy = main.clock.heavy
	_old_scale = Engine.time_scale
	main.player.set_physics_process(false)
	main.player.set_process_unhandled_input(false)
	_hidden_layers.clear()
	for c in main.find_children("*", "CanvasLayer", true, false):
		if c != layer and (c as CanvasLayer).visible and not is_ancestor_of(c):
			(c as CanvasLayer).visible = false
			_hidden_layers.append(c)
	yaw = (target.global_rotation.y if target else 0.0) + 0.55
	cam.current = true
	layer.visible = true
	set_process(true)
	_refresh_env(true)
	_place(0.0)

func leave() -> void:
	if not active:
		return
	active = false
	set_process(false)
	layer.visible = false
	Engine.time_scale = _old_scale
	main.clock.heavy = _old_heavy
	if main and main.clock: main.clock.wetness_override = -1.0; main.clock.apply()
	_set_expression_hold(false)
	for c in _hidden_layers:
		if is_instance_valid(c):
			c.visible = true
	main.player.set_physics_process(true)
	main.player.set_process_unhandled_input(true)
	if _old_cam and is_instance_valid(_old_cam):
		_old_cam.current = true

func _gather_targets() -> void:
	targets.clear()
	targets.append(main.player.model)
	var here: Vector3 = main.player.global_position
	for group in [main.npcs, main.town_npcs]:
		for n in group:
			if n.visible and n.model and n.global_position.distance_to(here) < 40.0:
				targets.append(n.model)

# ------------------------------------------------------------------ input
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = event.keycode
		if k == KEY_P:
			toggle()
			get_viewport().set_input_as_handled()
			return
		if not active:
			return
		match k:
			KEY_ESCAPE: leave()
			KEY_0, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6: set_grade(k - KEY_0)
			KEY_B: letterbox = not letterbox
			KEY_O: dof = not dof
			KEY_J:
				slowmo = not slowmo
				Engine.time_scale = 0.25 if slowmo else _old_scale
			KEY_R:
				move = (move + 1) % MOVES.size()
				_move_t = 0.0
			KEY_N, KEY_TAB: next_target()
			KEY_L:
				expr = (expr + 1) % EXPRESSIONS.size()
				_set_expression_hold(expr > 0)
			KEY_H: help.visible = not help.visible
			KEY_F12: save_picture()
			_: return
		get_viewport().set_input_as_handled()
	elif active and event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
		yaw -= event.relative.x * 0.005
		pitch = clampf(pitch - event.relative.y * 0.004, -1.2, 0.6)
	elif active and event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(0.6, dist * 0.92)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(30.0, dist * 1.08)

func next_target() -> void:
	_set_expression_hold(false)
	_gather_targets()
	t_index = (t_index + 1) % targets.size()
	target = targets[t_index]
	_set_expression_hold(expr > 0)

func set_grade(g: int) -> void:
	grade = clampi(g, 0, GRADES.size() - 1)
	main.clock.heavy = 1.0 if GRADES[grade] == "Heavy Beat" else _old_heavy
	camcorder.visible = GRADES[grade] == "Old Camcorder"
	if main and main.clock: main.clock.wetness_override = 0.88 if GRADES[grade] == "Rain Night" else -1.0; main.clock.apply()
	_refresh_env(true)

func _set_expression_hold(on: bool) -> void:
	if not (target is HeroModel):
		if target is PersonModel:
			(target as PersonModel).mood = [0.0, 0.0, 0.6, 1.0, 0.3, -0.2, -0.8][expr] if on else 0.0
		return
	var hm := target as HeroModel
	hm.hold_expression = EXPRESSIONS[expr] if on else ""

func save_picture() -> void:
	DirAccess.make_dir_recursive_absolute("user://photos")
	var path := "user://photos/photo_%s.png" % Time.get_datetime_string_from_system().replace(":", "-")
	get_viewport().get_texture().get_image().save_png(path)
	info.text = "saved " + ProjectSettings.globalize_path(path)

# ------------------------------------------------------------------ per frame
func _process(delta: float) -> void:
	if not is_instance_valid(target):
		target = main.player.model
	var real_dt := delta / maxf(Engine.time_scale, 0.01)
	var ox := Input.get_axis("cam_left", "cam_right")
	var oy := Input.get_axis("cam_down", "cam_up")
	yaw -= ox * 1.4 * real_dt
	pitch = clampf(pitch + oy * 0.9 * real_dt, -1.2, 0.6)
	if Input.is_key_pressed(KEY_Z):
		dist = maxf(0.6, dist * (1.0 - 1.2 * real_dt))
	if Input.is_key_pressed(KEY_X):
		dist = minf(30.0, dist * (1.0 + 1.2 * real_dt))
	if Input.is_key_pressed(KEY_Q):
		height = minf(2.6, height + 0.8 * real_dt)
	if Input.is_key_pressed(KEY_E):
		height = maxf(0.2, height - 0.8 * real_dt)
	# the player's own animation keeps going while the player's controls are off
	if drive_player and target == main.player.model and main.player.board_state != "ride":
		main.player.model.animate(delta, 0.0)
	_place(real_dt)
	_env_t += 1
	if _env_t % 8 == 0:
		_refresh_env(false)
	_layout()
	var who: String = target.display_name if target is PersonModel and target.display_name != "" else ("Jules" if target == main.player.model else "someone")
	info.text = "%s   grade: %s   move: %s   focus blur: %s   %s%s" % [who, GRADES[grade], MOVES[move], "on" if dof else "off",
		"slow-mo   " if slowmo else "", ("expression: " + EXPRESSIONS[expr]) if expr > 0 else ""]

func _place(dt: float) -> void:
	_move_t += dt
	var d := dist
	var y := yaw
	var p := pitch
	var off := Vector3.ZERO
	match MOVES[move]:
		"Slow drift":
			yaw += 0.06 * dt
		"Dolly in":
			d = dist * lerpf(1.0, 0.55, smoothstep(0.0, 8.0, fmod(_move_t, 10.0)))
		"Crane":
			p = pitch + lerpf(-0.35, 0.25, 0.5 + 0.5 * sin(_move_t * 0.25))
		"Handheld":
			off = Vector3(sin(_move_t * 1.7) * 0.6 + sin(_move_t * 4.3) * 0.25, sin(_move_t * 2.3) * 0.5 + sin(_move_t * 5.1) * 0.2, 0) * 0.025
	var focus := target.global_position + Vector3(0, height, 0)
	var dir := Vector3(sin(y) * cos(p), -sin(p), cos(y) * cos(p))
	cam.global_position = focus + dir * d + cam.global_basis * off
	cam.look_at(focus, Vector3.UP)
	# depth of field: sharp on the eyes, soft background 1.5-3 m behind (ART_DIRECTION §14)
	attrs.dof_blur_far_enabled = dof
	attrs.dof_blur_far_distance = d + 1.6
	attrs.dof_blur_far_transition = 2.5 + d * 0.3
	attrs.dof_blur_near_enabled = dof and d < 4.0
	attrs.dof_blur_near_distance = maxf(0.15, d - 1.4)
	attrs.dof_blur_near_transition = 0.4
	attrs.dof_blur_amount = 0.09 if d < 4.0 else 0.06

## Our own copy of the live environment with the grade on top (the world's
## day/night keeps running underneath; leaving photo mode drops the copy).
func _refresh_env(force: bool) -> void:
	if not active:
		return
	var src: Environment = main.clock.env
	if force or env_copy == null:
		env_copy = src.duplicate()
	else:
		for prop in ["background_energy_multiplier", "ambient_light_color", "ambient_light_energy", "fog_light_color", "fog_density",
				"fog_light_energy", "glow_intensity", "glow_enabled", "adjustment_brightness", "adjustment_contrast", "adjustment_saturation",
				"volumetric_fog_density", "volumetric_fog_albedo", "fog_sun_scatter"]:
			env_copy.set(prop, src.get(prop))
	var e := env_copy
	e.adjustment_enabled = true
	match GRADES[grade]:
		"Warm Day":
			e.adjustment_saturation *= 1.08
			e.adjustment_contrast *= 1.04
			e.ambient_light_color = e.ambient_light_color.lerp(Color(1.0, 0.86, 0.68), 0.25)
		"Golden":
			e.adjustment_saturation *= 1.18
			e.adjustment_contrast *= 1.08
			e.ambient_light_color = e.ambient_light_color.lerp(Color(1.0, 0.7, 0.4), 0.4)
			e.fog_light_color = e.fog_light_color.lerp(Color(1.0, 0.72, 0.45), 0.5)
			e.glow_enabled = true
			e.glow_intensity = maxf(e.glow_intensity, 0.5)
		"Blue Hour":
			e.adjustment_saturation *= 0.92
			e.adjustment_brightness *= 0.92
			e.ambient_light_color = e.ambient_light_color.lerp(Color(0.45, 0.55, 0.9), 0.45)
			e.fog_light_color = e.fog_light_color.lerp(Color(0.4, 0.5, 0.85), 0.5)
		"Rain Night":
			e.adjustment_saturation *= 0.72
			e.adjustment_contrast *= 1.12
			e.adjustment_brightness *= 1.05   # was 0.85: faces got lost at night
			e.ambient_light_energy *= 1.5
			e.fog_density *= 2.2
			e.fog_light_color = Color(0.42, 0.48, 0.58)
			e.ambient_light_color = e.ambient_light_color.lerp(Color(0.4, 0.46, 0.6), 0.5)
		"Heavy Beat":
			pass   # day_night.gd does it (clock.heavy = 1): lower sun, coral and gold dimmed, not black
		"Old Camcorder":
			e.adjustment_saturation *= 0.72
			e.adjustment_contrast *= 1.18
			e.adjustment_brightness *= 1.04
	cam.environment = e
