extends SceneTree
## Real player and Godot 3D collisions on isolated ramps and straight rails.
## godot --headless --fixed-fps 60 --path godot_slice -s res://tools/skate_slopes_check.gd -- --no-hero --default-input

const Player := preload("res://scripts/player.gd")
const START := Vector3(0, 20, 0)
var checks := 0
var failures := 0

func _initialize() -> void:
	InputConfig.apply()
	_run.call_deferred()

func _check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		print("SKATE_SLOPE_FAIL ", label)

func _run() -> void:
	await _ramp("flat", Vector3.UP, 0.0)
	await _ramp("down", Vector3(0, 1, 0.5).normalized(), 0.0)
	await _ramp("up", Vector3(0, 1, 0.5).normalized(), PI)
	await _ramp("bank", Vector3(0.5, 1, 0).normalized(), 0.0)
	await _ramp("diagonal", Vector3(0, 1, 0.5).normalized(), PI / 4)
	for span: Vector3 in [Vector3(4, 0, 0), Vector3(4, 2, 0), Vector3(-2, -2, 5), Vector3(0, 1, -3)]:
		_rail(span)
	print("SKATE_SLOPES_CHECK ", "PASS " if not failures else "FAIL ", checks - failures, "/", checks)
	quit(0 if not failures else 1)

func _ramp(label: String, normal: Vector3, angle: float) -> void:
	var ramp := StaticBody3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(50, 1, 50)
	var collision := CollisionShape3D.new()
	collision.shape = shape
	ramp.add_child(collision)
	root.add_child(ramp)
	ramp.position = START - normal * 0.5
	ramp.quaternion = Quaternion(Vector3.UP, normal)
	var p := Player.new()
	p.position = START + Vector3.UP * 0.1
	root.add_child(p)
	for i in 20:
		await physics_frame
	p.model.rotation.y = angle
	p.board_action()
	p.speed = 6.0
	var start := p.position
	var expected := 6.0
	var distance := 0.0
	var contacts := 0
	var forward := Vector3(sin(angle), 0.0, cos(angle))
	var grade := -forward.dot(normal) / normal.y
	var rise_per_meter := grade / sqrt(1.0 + grade * grade)
	for i in 30:
		expected -= (p.gravity * rise_per_meter + 0.22 + 0.008 * expected * expected) / 60.0
		distance += expected / 60.0
		await physics_frame
		if p.is_on_floor() and p.wheels.size() == 4 and p.wheels.all(func(w): return w["grounded"]):
			contacts += 1
	var travelled := p.position.distance_to(start)
	var direction := (p.position - start).slide(Vector3.UP).normalized()
	print("SKATE_RAMP %s speed=%.3f travel=%.3f expected=%.3f wheels=%d" % [label, p.speed, travelled, distance, contacts])
	_check(contacts == 30, label + " grounded all four wheels")
	_check(p.board.basis.y.dot(normal) > 0.9999, label + " deck follows grade")
	_check(p.model.basis.y.dot(normal) > 0.9999, label + " rider follows deck")
	_check(absf(p.speed - expected) < 0.02, label + " rolling acceleration")
	_check(absf(travelled - distance) < 0.025, label + " surface travel")
	_check(direction.dot(forward) > 0.999, label + " heading maintained")
	if label == "down":
		Input.action_press("manual")
		await physics_frame
		Input.action_release("manual")
		_check(p.manual and not p.wheels[0].grounded and not p.wheels[1].grounded and p.wheels[2].grounded and p.wheels[3].grounded, "manual pivots on rear axle")
		p.speed = 11.0
		Input.action_press("jump")
		await physics_frame
		await physics_frame
		Input.action_release("jump")
		_check(not p.is_on_floor() and p.velocity.dot(normal) > 3.0, "downhill ollie leaves ramp")
		for i in 80:
			await physics_frame
			if p.is_on_floor():
				break
		await physics_frame
		var gentle := p.skate_events.any(func(e): return e.kind == "land" and e.fall > 4.5 and e.impact < 5.0)
		_check(p.is_on_floor() and p.board_state == "ride" and gentle, "fast downhill ollie lands softly despite height change")
	p.board_action()
	_check(p.board_state == "carry" and not p.floor_constant_speed and p.model.basis.y.dot(Vector3.UP) > 0.9999, label + " dismount restores walk pose and physics")
	p.free()
	ramp.free()

func _rail(span: Vector3) -> void:
	var p := Player.new()
	root.add_child(p)
	p.route = RouteNet.new()
	root.add_child(p.route)
	p.route.add(START, START + span, "rail", false)
	p.board_action()
	for sign_dir in [1.0, -1.0]:
		p.position = START + span * 0.5
		var tangent: Vector3 = span.normalized() * sign_dir
		p.velocity = tangent * 6.0
		p._try_grind()
		var label := "rail %s dir %s" % [span, sign_dir]
		_check(not p.grinding.is_empty() and absf(p.speed - 6.0) < 0.001, label + " entry speed")
		if not p.grinding.is_empty():
			p._grind_tick(1.0 / 60)
			_check(p.board.basis.z.dot(tangent) > 0.9999, label + " deck follows rail")
			_check(p.velocity.is_equal_approx(tangent * p.speed), label + " speed along rail")
			p._leave_grind(Vector3.UP * 1.2)
			_check(p.velocity.is_equal_approx(tangent * p.speed + Vector3.UP * 1.2), label + " exit momentum")
	p.position = START + span * 0.5
	p.velocity = span.cross(Vector3.UP).normalized() * 6.0
	p._try_grind()
	_check(p.grinding.is_empty(), "sideways rejected %s" % span)
	p.route.free()
	p.free()
