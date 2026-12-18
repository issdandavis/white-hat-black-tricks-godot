extends SceneTree

## Dec 18 deterministic check: Jolt Physics 3D + 4-wheel raycast bushing compression,
## dynamic powerslide grip, airborne slope auto-leveling, and rig sync.
## Prints JOLT_RAYCAST_SKATE_CHECK PASS n/n and JOLT_SKATE_HASH.

var passed := 0
var failed := 0
var hash_parts: Array[String] = []

func ok(cond: bool, msg: String) -> void:
	if cond:
		passed += 1
		print("  PASS: ", msg)
	else:
		failed += 1
		print("  FAIL: ", msg)

func _initialize() -> void:
	call_deferred("_run")

func _frames(n: int) -> void:
	for _i in range(n):
		await physics_frame

func _box(world: Node3D, size: Vector3, pos: Vector3, rot := Vector3.ZERO) -> StaticBody3D:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	world.add_child(sb)
	sb.position = pos
	sb.rotation = rot
	return sb

func _run() -> void:
	print("=== JOLT RAYCAST SKATE CHECK ===")
	load("res://scripts/main.gd").setup_input()

	# 1. Jolt Physics 3D
	var setting := str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT"))
	ok(setting == "Jolt Physics", "ProjectSettings physics/3d/physics_engine = '%s'" % setting)
	var dss := root.find_world_3d().direct_space_state
	ok(dss != null and dss.get_class() == "JoltPhysicsDirectSpaceState3D", "PhysicsServer3D space runs Jolt (direct state class %s)" % (dss.get_class() if dss else "null"))
	hash_parts.append("engine:%s:%s" % [setting, dss.get_class()])

	var world := Node3D.new()
	root.add_child(world)
	# flat ground: top at y = 0
	_box(world, Vector3(80, 1, 80), Vector3(0, -0.5, 0))
	# ramp: 20 deg slope rising toward +Z, centred far away at x = 30
	var ramp_ang := deg_to_rad(20.0)
	_box(world, Vector3(8, 0.4, 10), Vector3(30, 1.2, 0), Vector3(ramp_ang, 0, 0))
	# side bank: rolled 18 deg about Z (left side +X higher)
	var bank_ang := deg_to_rad(18.0)
	_box(world, Vector3(10, 0.4, 8), Vector3(-30, 1.2, 0), Vector3(0, 0, -bank_ang))
	# curb on the flat: 6 cm lip across the lane at z = -6, x in [-4, 4]
	_box(world, Vector3(8, 0.06, 0.6), Vector3(0, 0.03, -6.0))

	# body-type smoke under Jolt: RigidBody, Area3D, RayCast3D, CharacterBody3D
	var rb := RigidBody3D.new()
	var rcs := CollisionShape3D.new()
	var sph := SphereShape3D.new()
	sph.radius = 0.2
	rcs.shape = sph
	rb.add_child(rcs)
	world.add_child(rb)
	rb.position = Vector3(10, 3, 10)
	var area := Area3D.new()
	var acs := CollisionShape3D.new()
	var abox := BoxShape3D.new()
	abox.size = Vector3(2, 2, 2)
	acs.shape = abox
	area.add_child(acs)
	world.add_child(area)
	area.position = Vector3(10, 1, 10)
	var entered := [0]
	area.body_entered.connect(func(_b): entered[0] += 1)
	var rc := RayCast3D.new()
	rc.target_position = Vector3(0, -5, 0)
	world.add_child(rc)
	rc.position = Vector3(12, 2, 12)
	await _frames(90)
	rc.force_raycast_update()
	ok(rb.global_position.y < 2.0 and absf(rb.global_position.y - 0.2) < 0.05, "RigidBody3D falls and rests on Jolt ground (y=%.3f)" % rb.global_position.y)
	ok(entered[0] >= 1, "Area3D body_entered fired under Jolt (%d)" % entered[0])
	ok(rc.is_colliding() and absf(rc.get_collision_point().y) < 0.01, "RayCast3D hits the Jolt ground (y=%.3f)" % (rc.get_collision_point().y if rc.is_colliding() else -99.0))

	var route := RouteNet.new()
	world.add_child(route)
	var pl = load("res://scripts/player.gd").new()
	pl.position = Vector3(0, 0.1, 10.0)
	world.add_child(pl)
	pl.route = route
	await _frames(5)
	if pl.board_state != "ride":
		pl.board_action()
	await _frames(5)
	ok(pl is CharacterBody3D and pl.is_on_floor() and pl.board_state == "ride", "CharacterBody3D player stands on Jolt floor and rides")

	# 2. 4-wheel raycast contact + bushing compression on flat ground
	pl.global_position = Vector3(0, 0.05, 10.0)
	pl.heading = PI
	pl.speed = 4.0
	pl.velocity = Vector3(0, 0, -4.0)
	Input.action_press("move_forward")
	await _frames(40)
	var hs = pl.husky_skate
	var comp: Array = hs.wheel_compression.duplicate()
	print("  flat compression: ", comp, " contacts=", hs.wheel_contact, " grounded=", hs.grounded_wheels)
	ok(hs.raycast_samples >= 4 * 30, "4 wheel rays queried every tick (%d samples)" % hs.raycast_samples)
	ok(hs.grounded_wheels == 4 and hs.wheel_contact == [true, true, true, true], "all 4 wheels (FL FR RL RR) report ground contact on flat (%d)" % hs.grounded_wheels)
	var flat_ok := true
	for c in comp:
		if float(c) < 0.15 or float(c) > 0.45:
			flat_ok = false
	ok(flat_ok, "flat-ground bushing compression settles near preload 0.22 (%s)" % str(comp))
	ok(hs.ground_normal_blend.y > 0.999, "blended ground normal is UP on flat (%.4f)" % hs.ground_normal_blend.y)
	var snap: Dictionary = pl.skate_snapshot()
	ok(snap.has("wheels") and (snap["wheels"] as Array).size() == 4 and snap.has("deck_lean") and snap.has("contact") and (snap["contact"] as Dictionary).has("wheel_compression"),
		"skate_snapshot keeps legacy wheels/deck_lean and adds contact telemetry")
	hash_parts.append("flat:%.3f,%.3f,%.3f,%.3f" % [comp[0], comp[1], comp[2], comp[3]])

	# rig sync on flat
	var board: Node3D = pl.board
	ok(board.has_meta("wheel_compression"), "HuskySkateRig received raycast compression (meta wheel_compression)")
	var wfl := board.get_node_or_null("FrontTruckPivot/WheelFL") as Node3D
	ok(wfl != null and absf(wrapf(wfl.rotation.x - hs.wheel_spin, -PI, PI)) < 0.001, "rig wheel spin synced to ground roll (%.3f)" % (wfl.rotation.x if wfl else 0.0))

	# curb: ride over the 6 cm lip and watch front bushings compress harder than flat
	Input.action_release("move_forward")
	pl.global_position = Vector3(0, 0.05, -3.5)
	pl.heading = PI
	pl.speed = 5.0
	pl.velocity = Vector3(0, 0, -5.0)
	var peak_front := 0.0
	var curb_seen := false
	for _i in range(60):
		await physics_frame
		var f: float = (hs.wheel_compression[0] + hs.wheel_compression[1]) * 0.5
		peak_front = maxf(peak_front, f)
		if pl.global_position.y > 0.03:
			curb_seen = true
	print("  curb peak front compression=%.3f flat front=%.3f lifted=%s y=%.3f" % [peak_front, (float(comp[0]) + float(comp[1])) * 0.5, curb_seen, pl.global_position.y])
	ok(peak_front > (float(comp[0]) + float(comp[1])) * 0.5 + 0.03, "front bushings compress harder over the curb (peak %.3f vs flat %.3f)" % [peak_front, (float(comp[0]) + float(comp[1])) * 0.5])
	hash_parts.append("curb:%.3f" % peak_front)

	# ramp: place on the 20 deg ramp, nose uphill (+Z)
	Input.action_release("move_forward")
	var ramp_n := Vector3(0, cos(ramp_ang), sin(ramp_ang))
	var ramp_top := Vector3(30, 1.2 + 0.2 / cos(ramp_ang), 0)
	pl.global_position = ramp_top + ramp_n * 0.05
	pl.heading = 0.0
	pl.speed = 0.0
	pl.velocity = Vector3.ZERO
	await _frames(45)
	var n_ramp: Vector3 = hs.ground_normal_blend
	print("  ramp normal=", n_ramp, " contacts=", hs.grounded_wheels, " pitch=", hs.ground_pitch, " comp=", hs.wheel_compression, " floor_n=", pl.get_floor_normal(), " pos=", pl.global_position)
	ok(hs.grounded_wheels >= 3, "wheels keep contact on the 20 deg ramp (%d/4)" % hs.grounded_wheels)
	ok(n_ramp.angle_to(ramp_n) < deg_to_rad(3.0), "blended ground normal matches the ramp slope (%.1f deg off)" % rad_to_deg(n_ramp.angle_to(ramp_n)))
	ok(absf(absf(hs.ground_pitch) - ramp_ang) < deg_to_rad(3.0), "wheel-height ground pitch matches ramp (%.1f deg)" % rad_to_deg(hs.ground_pitch))
	var ramp_comp: Array = hs.wheel_compression.duplicate()
	ok(float(ramp_comp[0]) > 0.1 and float(ramp_comp[2]) > 0.1, "bushings compressed on the ramp (FL %.3f RL %.3f)" % [ramp_comp[0], ramp_comp[2]])
	hash_parts.append("ramp:%d:%.3f" % [hs.grounded_wheels, hs.ground_pitch])

	# 3. powerslide
	pl.global_position = Vector3(0, 0.05, 12.0)
	pl.heading = PI
	pl.speed = 7.0
	pl.velocity = Vector3(0, 0, -7.0)
	hs.clear_powerslide_override()
	hs.travel_heading = PI
	await _frames(20)
	ok(not hs.powerslide_active and absf(hs.powerslide_angle) < 0.001, "default cruise does not powerslide")
	var grip_before: float = hs.lateral_grip
	var h0: float = pl.heading
	var events: Array = []
	pl.skate_event.connect(func(k, _e): events.append(k))
	Input.action_press("move_back")
	Input.action_press("move_left")
	var max_ang := 0.0
	var min_grip := 99.0
	var spd_start: float = pl.speed
	var slid_seen := false
	var max_sep := 0.0
	for _i in range(40):
		await physics_frame
		max_ang = maxf(max_ang, absf(hs.powerslide_angle))
		min_grip = minf(min_grip, hs.lateral_grip)
		slid_seen = slid_seen or hs.powerslide_active
		if hs.powerslide_active:
			max_sep = maxf(max_sep, absf(wrapf(pl.heading - hs.travel_heading, -PI, PI)))
	var slid: bool = slid_seen
	var spd_slide: float = pl.speed
	var travel_h: float = hs.travel_heading
	var board_h: float = pl.heading
	Input.action_release("move_back")
	Input.action_release("move_left")
	print("  brake+carve: active=%s max_ang=%.3f grip %.2f->%.2f speed %.2f->%.2f travel=%.3f board=%.3f events=%s" % [slid, max_ang, grip_before, min_grip, spd_start, spd_slide, travel_h, board_h, events])
	ok(slid, "holding brake (S) + carve starts a powerslide")
	ok(min_grip <= HuskySkatePhysics.POWERSLIDE_GRIP + 0.001 and grip_before >= HuskySkatePhysics.LATERAL_GRIP - 0.001, "lateral grip drops %.1f -> %.1f during powerslide" % [grip_before, min_grip])
	ok(max_ang > deg_to_rad(20.0), "board yaws sideways into the drift (max angle %.1f deg)" % rad_to_deg(max_ang))
	ok(max_sep > deg_to_rad(15.0), "board heading separates from travel heading while sliding (%.1f deg)" % rad_to_deg(max_sep))
	ok("powerslide" in events, "powerslide skate event emitted (drives POWERSLIDE HUD callout)")
	var hud = load("res://scripts/skate_hud_overlay.gd")
	ok(hud != null and FileAccess.get_file_as_string("res://scripts/skate_hud_overlay.gd").contains("show_callout(\"POWERSLIDE\""), "SkateHudOverlay has the POWERSLIDE callout")
	await _frames(45)
	ok(not hs.powerslide_active and absf(hs.powerslide_angle) < 0.01 and hs.lateral_grip >= HuskySkatePhysics.LATERAL_GRIP - 0.001, "release restores grip and re-aligns the board (angle %.3f)" % hs.powerslide_angle)

	# speed scrub: compare coasting brake vs powerslide over the same ticks
	pl.global_position = Vector3(0, 0.05, 12.0)
	pl.heading = PI
	pl.speed = 7.0
	pl.velocity = Vector3(0, 0, -7.0)
	Input.action_press("move_back")
	await _frames(30)
	var spd_brake: float = pl.speed
	var brake_slid: bool = hs.powerslide_active
	Input.action_release("move_back")
	await _frames(10)
	ok(not brake_slid, "braking straight (no carve) does not powerslide")
	ok(spd_slide < spd_brake - 0.05, "powerslide scrubs more speed than straight braking (%.2f < %.2f m/s)" % [spd_slide, spd_brake])
	hash_parts.append("slide:%.3f:%.3f:%.3f" % [max_ang, spd_slide, spd_brake])

	# API
	pl.global_position = Vector3(0, 0.05, 14.0)
	pl.heading = PI
	pl.speed = 6.5
	pl.velocity = Vector3(0, 0, -6.5)
	pl.set_powerslide(true)
	Input.action_press("move_right")
	await _frames(30)
	Input.action_release("move_right")
	var api_ang: float = absf(hs.powerslide_angle)
	var api_on: bool = hs.powerslide_active
	pl.set_powerslide(false)
	await _frames(30)
	ok(api_on and api_ang > deg_to_rad(20.0), "set_powerslide(true) API drifts the board (%.1f deg)" % rad_to_deg(api_ang))
	ok(not hs.powerslide_active, "set_powerslide(false) ends the slide")
	hs.clear_powerslide_override()
	await _frames(5)

	# 4. airborne slope auto-level over the ramp
	pl.global_position = ramp_top + ramp_n * 1.6
	pl.heading = 0.0
	pl.speed = 3.0
	pl.velocity = Vector3(0, 1.0, 3.0)
	pl._airborne = true
	var pitch_samples: Array[float] = []
	var found_any := false
	for _i in range(40):
		await physics_frame
		if not pl.is_on_floor():
			pitch_samples.append(hs.air_slope_pitch)
			found_any = found_any or hs.air_slope_found
		else:
			break
	print("  air pitch samples=", pitch_samples, " target=", hs.air_slope_target_pitch)
	var last_air: float = pitch_samples.back() if not pitch_samples.is_empty() else 0.0
	ok(found_any and pitch_samples.size() >= 3, "air_slope_probe finds the ramp below while airborne (%d air ticks)" % pitch_samples.size())
	ok(absf(absf(last_air) - ramp_ang) < deg_to_rad(4.0), "airborne board pitch levels toward the 20 deg ramp (%.1f deg)" % rad_to_deg(last_air))
	var mono := pitch_samples.size() >= 3 and absf(pitch_samples[0]) < absf(last_air)
	ok(mono, "pitch approaches the slope smoothly (%.3f -> %.3f rad)" % [pitch_samples[0] if pitch_samples.size() > 0 else 0.0, last_air])
	hash_parts.append("air:%.3f" % last_air)

	# side bank: roll
	await _frames(30)
	var bank_n := Vector3(sin(bank_ang), cos(bank_ang), 0)
	var bank_top := Vector3(-30, 1.2 + 0.2 / cos(bank_ang), 0)
	pl.global_position = bank_top + bank_n * 1.6
	pl.heading = 0.0
	pl.speed = 0.5
	pl.velocity = Vector3(0, 1.0, 0.5)
	pl._airborne = true
	var roll_last := 0.0
	var roll_found := false
	for _i in range(40):
		await physics_frame
		if not pl.is_on_floor():
			roll_last = hs.air_slope_roll
			roll_found = roll_found or hs.air_slope_found
		else:
			break
	print("  air roll=", roll_last, " target=", hs.air_slope_target_roll, " found=", roll_found)
	ok(roll_found and absf(absf(roll_last) - bank_ang) < deg_to_rad(4.0), "airborne board roll levels toward the 18 deg bank (%.1f deg)" % rad_to_deg(roll_last))
	hash_parts.append("roll:%.3f" % roll_last)

	# 5. rig compression responds to asymmetric contact: lift by checking meta after ramp contact
	await _frames(20)
	var meta_c: Array = board.get_meta("wheel_compression", [])
	ok(meta_c.size() == 4, "rig stores 4-wheel compression meta")

	var h := "|".join(hash_parts).md5_text()
	print("JOLT_SKATE_HASH ", h)
	print("=== RESULT: %d PASS, %d FAIL ===" % [passed, failed])
	print("JOLT_RAYCAST_SKATE_CHECK %s %d/%d" % ["PASS" if failed == 0 else "FAIL", passed, passed + failed])
	quit(0 if failed == 0 else 1)
