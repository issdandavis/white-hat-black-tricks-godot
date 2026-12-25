extends Control
## A paused-world motor club time trial. Only this practice car and camera advance.
## The live player, story clock, traffic and save position stay where they were.
signal returned
const START := Vector2(-42, 6.25)
const GATES := [Vector2(-12, 6.25), Vector2(29, 6.25), Vector2(43.5, 21), Vector2(43.5, 46)]
const MINT := Color("#74f3cf")
const GOLD := Color("#ffce66")
const INK := Color("#0c1729ef")
var main: Node
var cam: Camera3D
var previous: Camera3D
var car: Vehicle
var pilot := PlayerDriver.new()
var cam_pos := Vector3.ZERO
var track: Node3D
var suspended_views := []
var next := 0
var elapsed := 0.0
var running := false
var gate: Node3D
var message := ""
var timer := 0.0
var buttons := {}
var contacts := {}
var chase := Vector2.RIGHT

func start(m: Node) -> void:
	main = m
	name = "ClubRun"
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	previous = get_viewport().get_camera_3d()
	for layer in main.find_children("*", "CanvasLayer", true, false):
		if layer != main.touch and layer.visible:
			_hide(layer)
	for node in [main.player, main.world.refs.bus, main.day_one.beacon] + main.beats.ghost_buses + main.traffic.cars:
		if is_instance_valid(node) and node.visible:
			_hide(node)
	# The three static Cafe Row display cars extend into this closed course.
	for parked in get_tree().get_nodes_in_group("cafe_row_parked"):
		if parked.visible and main.is_ancestor_of(parked):
			_hide(parked)
	track = Node3D.new()
	main.add_child(track)
	cam = Camera3D.new()
	track.add_child(cam)
	cam.current = true
	car = Vehicle.new().setup("hatchback", 900, Color("#ff532c"))
	track.add_child(car)
	main.traffic.take_control(car, pilot)
	pilot.road_test = _inside
	_make_gate()
	_reset()
	_button("Leave", Vector2(1102, 34), 136, finish)
	_button("Retry", Vector2(950, 34), 136, _retry)
	if main.touch.active:
		for entry in [["Left", 34], ["Right", 180], ["Brake", 946], ["Gas", 1092]]:
			buttons[entry[0]] = Rect2(entry[1], 570, 138, 106)

func _hide(node: Node) -> void:
	suspended_views.append(node)
	node.visible = false

func _button(caption: String, pos: Vector2, width: int, cb: Callable) -> void:
	var b := Button.new()
	b.text = caption
	b.position = pos
	b.size = Vector2(width, 50)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 20)
	b.pressed.connect(cb)
	add_child(b)

func _make_gate() -> void:
	gate = Node3D.new()
	track.add_child(gate)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = MINT
	mat.emission_enabled = true
	mat.emission = MINT
	mat.emission_energy_multiplier = 1.3
	for side in [-1, 1, 0]:
		var pillar := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.16, 3.9, 0.16) if side else Vector3(0.16, 0.14, 6.3)
		pillar.mesh = box
		pillar.material_override = mat
		pillar.position = Vector3(0, 1.95 if side else 3.9, 3.06 * side)
		pillar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		gate.add_child(pillar)
	var sign := Label3D.new()
	sign.name = "Target"
	sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sign.position.y = 4.8
	sign.font_size = 64
	sign.pixel_size = 0.013
	sign.outline_size = 22
	gate.add_child(sign)

func _target() -> void:
	var p: Vector2 = GATES[next]
	gate.position = Vector3(p.x, 0, p.y)
	gate.rotation.y = 0 if next < 2 else PI / 2
	gate.get_node("Target").text = ["01", "02   TURN RIGHT", "03", "FINISH"][next]

func _reset() -> void:
	next = 0
	elapsed = 0
	running = false
	gate.visible = true
	_target()
	_spawn(START, Vector2.RIGHT)
	message = "Cross four gates. Turn right after gate 2."
	timer = 3.0

func _retry() -> void:
	_reset()
	queue_redraw()

func _spawn(pos: Vector2, dir: Vector2) -> void:
	pilot.steer = 0
	pilot.impact = false
	chase = dir
	car.apply_pose(pos, dir, 0, false, 0, Vector3.ZERO)
	_follow(0)

func _inside(p: Vector2, dir: Vector2) -> bool:
	# Keep all four corners on Front St or Dock Rd, with a small curb allowance.
	for i in [-1, 1]:
		for j in [-1, 1]:
			var q: Vector2 = p + dir * car.half_len * i + dir.orthogonal() * car.half_w * j
			if not (Rect2(-54, -0.2, 104, 9.5).has_point(q) or Rect2(41.3, 0, 7.4, 57).has_point(q)):
				return false
	return true

func _follow(dt: float) -> void:
	chase = chase.rotated(chase.angle_to(car.fwd2) * (1.0 - exp(-9 * dt)))
	var d := Vector3(chase.x, 0, chase.y)
	var speed := absf(car.speed)
	cam_pos = car.position - d * (7.9 + speed * 0.042) + Vector3.UP * 3.45
	cam.position = cam_pos
	cam.look_at(car.position + d * 4.1 + Vector3.UP * 0.6)
	cam.fov = 56 + speed * 0.55
	main.town.update_chunks(cam_pos)

func _physics_process(dt: float) -> void:
	if not is_instance_valid(car) or next == GATES.size():
		return
	pilot.tick(self, dt)
	running = running or absf(car.speed) > 0.01
	if running:
		elapsed += dt
		timer = maxf(0, timer - dt)
	if pilot.impact:
		elapsed += 2
		message = "Curb hit   +2 s    /    Back at the last gate"
		timer = 1.3
		_spawn(START if next == 0 else GATES[next - 1], Vector2.RIGHT if next < 3 else Vector2.DOWN)
	_follow(dt)
	var goal: Vector2 = GATES[next]
	if car.pos2.distance_to(goal) <= 3.1:
		next += 1
		main._notice_chime.play()
		if next == GATES.size():
			gate.visible = false
			var best := float(main.state.flags.get("club_best", 0))
			if best <= 0 or elapsed < best:
				main.state.flags.club_best = elapsed
				main.club_quad.refresh(main.state)
				main.toast("Motor Club   /   New best   %.2f s" % elapsed)
			message = "Finished in %.2f s    /    Best %.2f s" % [elapsed, main.state.flags.club_best]
			timer = 10
		else:
			_target()
	queue_redraw()

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("pause_game"):
		get_viewport().set_input_as_handled()
		finish()
	elif e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_R:
		_retry()
		get_viewport().set_input_as_handled()
	elif e is InputEventScreenTouch or e is InputEventScreenDrag:
		contacts.erase(e.index)
		if e is InputEventScreenDrag or e.pressed:
			for k in buttons:
				if buttons[k].has_point(e.position):
					contacts[e.index] = k
		var keys := contacts.values()
		pilot.touch = Vector2(int("Right" in keys) - int("Left" in keys), int("Gas" in keys) - int("Brake" in keys))

func _text(at: Vector2, value: String, px: int, color := Color.WHITE) -> void:
	draw_string(ThemeDB.fallback_font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

func _draw() -> void:
	if not is_instance_valid(car):
		return
	draw_rect(Rect2(36, 32, 380, 89), INK)
	draw_rect(Rect2(36, 32, 6, 89), MINT)
	_text(Vector2(58, 63), "MOTOR CLUB     /     PRACTICE    %d / 4" % next, 18, MINT)
	_text(Vector2(58, 102), "Dock Rd" if next >= 3 else "Front St", 27)
	_text(Vector2(268, 102), "%05.2f s" % elapsed, 24, GOLD)
	draw_rect(Rect2(421, 605, 438, 86), INK)
	_text(Vector2(444, 646), "%02d" % roundi(absf(car.speed) * 3.6), 34)
	_text(Vector2(499, 645), "km/h", 17, MINT)
	_text(Vector2(587, 644), "W / S   Gas & reverse   ·   A / D   Steer" if buttons.is_empty() else "Hold gas and steer", 15)
	draw_rect(Rect2(446, 664, 387, 6), Color("#39516b"))
	draw_rect(Rect2(446, 664, 387 * absf(car.speed) / 21, 6), GOLD)
	var note := "Brake for the right turn after gate 2" if next == 1 else message if timer > 0 else ("Brake and turn right onto Dock Rd" if next == 2 else "Space   Handbrake     /     R   Retry     /     Esc   Leave")
	if not buttons.is_empty() and timer <= 0 and next < 1:
		note = "Pass the next gate"
	draw_rect(Rect2(350, 132, 580, 42), INK)
	draw_string(ThemeDB.fallback_font, Vector2(350, 160), note, HORIZONTAL_ALIGNMENT_CENTER, 580, 19, GOLD)
	for key in buttons:
		var r: Rect2 = buttons[key]
		draw_rect(r, MINT if key in contacts.values() else INK)
		_text(r.position + Vector2(32, 60), key, 23, Color.BLACK if key in contacts.values() else Color.WHITE)

func finish() -> void:
	if not is_instance_valid(track):
		return
	set_physics_process(false)
	set_process_input(false)
	for node in suspended_views:
		if is_instance_valid(node):
			node.visible = true
	previous.current = true
	main.town.update_chunks(previous.global_position)
	track.queue_free()
	track = null
	hide()
	returned.emit()
	queue_free()
