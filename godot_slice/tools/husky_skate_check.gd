extends SceneTree

## Fast, deterministic headless verification for clean-room HUSKY-inspired
## skateboard physics, truck presets, pose transitions, bump recovery, and articulated rig.

var passed := 0
var failed := 0

func ok(cond: bool, msg: String) -> void:
	if cond:
		passed += 1
		print("  PASS: ", msg)
	else:
		failed += 1
		print("  FAIL: ", msg)

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	print("=== HUSKY SKATE CHECK ===")

	# 1. Lean-to-turn formula & low-speed floor
	var v_hi := 8.0
	var lean_test := deg_to_rad(8.0)
	var expected_hi := (v_hi / HuskySkatePhysics.WHEELBASE) * tan(HuskySkatePhysics.TRUCK_RAKE_RAD) * sin(lean_test)
	var got_hi := HuskySkatePhysics.compute_yaw_rate(v_hi, lean_test, true)
	ok(absf(got_hi - expected_hi) < 1e-4, "lean-to-turn formula at 8 m/s (%.5f vs %.5f)" % [got_hi, expected_hi])

	var expected_floor := (HuskySkatePhysics.LOW_SPEED_FLOOR / HuskySkatePhysics.WHEELBASE) * tan(HuskySkatePhysics.TRUCK_RAKE_RAD) * sin(lean_test)
	var got_low := HuskySkatePhysics.compute_yaw_rate(0.3, lean_test, true)
	ok(absf(got_low - expected_floor) < 1e-4 and got_low > 0.1, "low-speed floor keeps carving responsive (%.5f rad/s)" % got_low)

	# 2. Truck yaw coupling: tan(sigma) = tan(lambda) * sin(gamma)
	var sigma := HuskySkatePhysics.compute_truck_yaw(lean_test)
	var lhs := tan(sigma)
	var rhs := tan(HuskySkatePhysics.TRUCK_RAKE_RAD) * sin(lean_test)
	ok(absf(lhs - rhs) < 1e-5, "truck yaw coupling tan(sigma)=tan(lambda)*sin(gamma) (%.5f vs %.5f)" % [lhs, rhs])

	# 3. Spring-damper deck tilt clamp (+-11.5 deg) and stiff vs soft presets
	var h_stiff := HuskySkatePhysics.new()
	h_stiff.set_truck_preset("stiff")
	var ps := h_stiff.get_preset_params()
	ok(absf(float(ps["kp"]) - 34.835) < 0.1 and absf(float(ps["kd"]) - 0.540) < 0.02, "stiff preset params Kp=%.3f Kd=%.3f" % [float(ps["kp"]), float(ps["kd"])])

	var h_soft := HuskySkatePhysics.new()
	h_soft.set_truck_preset("soft")
	var pf := h_soft.get_preset_params()
	ok(absf(float(pf["kp"]) - 14.677) < 0.1 and absf(float(pf["kd"]) - 0.402) < 0.02, "soft preset params Kp=%.3f Kd=%.3f" % [float(pf["kp"]), float(pf["kd"])])

	var dt := 1.0 / 60.0
	var max_seen_soft := 0.0
	for _i in range(90):
		h_stiff.step(dt, -1.0, 6.0, true, false)
		h_soft.step(dt, -1.0, 6.0, true, false)
		max_seen_soft = maxf(max_seen_soft, absf(h_soft.deck_lean))

	ok(max_seen_soft <= HuskySkatePhysics.MAX_DECK_LEAN_RAD + 1e-5, "deck tilt clamped to +-11.5 deg (max %.2f deg)" % rad_to_deg(max_seen_soft))
	ok(h_soft.deck_lean > h_stiff.deck_lean + deg_to_rad(2.0), "soft trucks lean deeper than stiff (soft %.2f deg > stiff %.2f deg)" % [rad_to_deg(h_soft.deck_lean), rad_to_deg(h_stiff.deck_lean)])
	ok(h_soft.yaw_rate > h_stiff.yaw_rate * 1.25, "soft trucks carve tighter turn rate than stiff (%.3f > %.3f rad/s)" % [h_soft.yaw_rate, h_stiff.yaw_rate])

	# Release steer and verify stiff snaps back faster
	for _i in range(6):
		h_stiff.step(dt, 0.0, 6.0, true, false)
		h_soft.step(dt, 0.0, 6.0, true, false)
	ok(absf(h_stiff.deck_lean) < absf(h_soft.deck_lean), "stiff trucks snap back faster on release (%.3f < %.3f rad)" % [absf(h_stiff.deck_lean), absf(h_soft.deck_lean)])

	# 4. Post-bump damped settle wobble & recovery vs full bail threshold
	var h_bump := HuskySkatePhysics.new()
	h_bump.set_truck_preset("soft")
	var b_small := h_bump.apply_bump_impulse(2.4, 1.0)
	ok(bool(b_small["recovered"]) and not bool(b_small["should_bail"]), "moderate bump triggers recovery without full bail")
	ok(h_bump.pose_phase == "recover", "bump enters recover pose phase")
	var peak_pos := 0.0
	var peak_neg := 0.0
	var end_abs := 0.0
	for _i in range(90):
		h_bump.step(dt, 0.0, 5.0, true, false)
		peak_pos = maxf(peak_pos, h_bump.deck_lean)
		peak_neg = minf(peak_neg, h_bump.deck_lean)
		end_abs = absf(h_bump.deck_lean)
	ok(peak_pos > 0.04 and peak_neg < -0.005 and end_abs < peak_pos * 0.15, "post-bump damped settle wobble oscillates and settles (pos=%.3f neg=%.3f end=%.4f)" % [peak_pos, peak_neg, end_abs])
	ok(h_bump.pose_phase == "ride", "recovery returns smoothly to ride phase")

	var h_severe := HuskySkatePhysics.new()
	var b_big := h_severe.apply_bump_impulse(7.2, -1.0)
	ok(bool(b_big["should_bail"]), "severe impact (>= 6.0) escalates to full bail")

	# 5. Smooth mount -> push -> ride -> dismount Bézier/slerp transitions & foot truck-zone alignment
	var h_pose := HuskySkatePhysics.new()
	h_pose.set_phase("mount", 0.24)
	var mid_mount_u := 0.0
	for i in range(20):
		h_pose.step(dt, 0.0, 3.0, true, false)
		if i == 7:
			mid_mount_u = float(h_pose.current_pose["bezier_u"])
	ok(mid_mount_u > 0.1 and mid_mount_u < 0.95, "mount pose blends smoothly via cubic Bezier (mid u=%.3f)" % mid_mount_u)
	ok(h_pose.pose_phase == "ride", "mount transitions automatically into ride")

	for j in range(10):
		h_pose.step(dt, 0.0, 3.5, true, true, 0.1 + float(j) * 0.04)
	ok(h_pose.pose_phase == "push", "push input enters push phase")
	var push_rear: Vector3 = h_pose.get_foot_targets_board()["rear"]
	ok(push_rear.x > 0.15, "push phase sweeps rear foot off-deck (x=%.3f)" % push_rear.x)

	for _i in range(30):
		h_pose.step(dt, -0.8, 5.5, true, false, 0.0)
	ok(h_pose.pose_phase == "ride", "ending push blends back to ride phase")
	var ft := h_pose.get_foot_targets_board()
	var f_pos: Vector3 = ft["front"]
	var r_pos: Vector3 = ft["rear"]
	ok(absf(f_pos.z - HuskySkateRig.FRONT_TRUCK_POS.z) < 0.04 and absf(r_pos.z - HuskySkateRig.REAR_TRUCK_POS.z) < 0.04,
		"feet aligned over front/rear truck zones while steering (front z=%.2f rear z=%.2f)" % [f_pos.z, r_pos.z])

	h_pose.set_phase("dismount", 0.20)
	for _i in range(15):
		h_pose.step(dt, 0.0, 1.0, true, false, 0.0)
	ok(h_pose.pose_phase == "dismount" and h_pose.phase_t >= 0.99, "dismount phase completes cleanly")

	# 6. Articulated rig pivot hierarchy, counter-steered trucks, wheel spin & live scene check
	var board := HuskySkateRig.build_board()
	var dp := board.get_node_or_null("DeckPivot") as Node3D
	var ftp := board.get_node_or_null("FrontTruckPivot") as Node3D
	var rtp := board.get_node_or_null("RearTruckPivot") as Node3D
	var wfl := board.get_node_or_null("FrontTruckPivot/WheelFL") as Node3D
	var wfr := board.get_node_or_null("FrontTruckPivot/WheelFR") as Node3D
	var wrl := board.get_node_or_null("RearTruckPivot/WheelRL") as Node3D
	var wrr := board.get_node_or_null("RearTruckPivot/WheelRR") as Node3D
	ok(dp != null and ftp != null and rtp != null and wfl != null and wfr != null and wrl != null and wrr != null,
		"articulated pivot hierarchy present (DeckPivot, FrontTruckPivot, RearTruckPivot, WheelFL/FR/RL/RR)")

	var h_rig := HuskySkatePhysics.new()
	h_rig.set_truck_preset("soft")
	var spin_start := h_rig.wheel_spin
	for _i in range(30):
		h_rig.step(dt, -1.0, 7.0, true, false)
	HuskySkateRig.apply_articulation(board, h_rig.deck_lean, h_rig.truck_yaw, h_rig.wheel_spin, h_rig.preset_name)
	ok(absf(dp.rotation.z - (-h_rig.deck_lean)) < 1e-4 and absf(dp.rotation.z) > 0.15, "DeckPivot rolls by -deck_lean (%.3f rad)" % dp.rotation.z)
	ok(absf(ftp.rotation.y - h_rig.truck_yaw) < 1e-4 and absf(rtp.rotation.y - (-h_rig.truck_yaw)) < 1e-4 and ftp.rotation.y * rtp.rotation.y < 0.0,
		"FrontTruckPivot (+%.4f) & RearTruckPivot (-%.4f) counter-steer symmetrically" % [ftp.rotation.y, absf(rtp.rotation.y)])
	ok(absf(wfl.rotation.x - h_rig.wheel_spin) < 1e-4 and absf(wrr.rotation.x - h_rig.wheel_spin) < 1e-4 and absf(h_rig.wheel_spin - spin_start) > 0.5,
		"all 4 wheels spin at v/R (spin=%.3f rad)" % h_rig.wheel_spin)
	board.free()

	# 7. Live skatepark integration: Player toggle_truck_preset + runtime carving articulation
	load("res://scripts/main.gd").setup_input()
	var world := Node3D.new()
	root.add_child(world)
	var route := RouteNet.new()
	world.add_child(route)
	var pl = load("res://scripts/player.gd").new()
	pl.position = Vector3(0, 0.1, 15.5)
	world.add_child(pl)
	pl.route = route
	var park := SkatePark.new()
	world.add_child(park)
	park.build(route, pl)
	for _f in range(5):
		await physics_frame
	ok(pl != null and pl.has_method("toggle_truck_preset") and pl.has_method("set_truck_preset"), "live Player exposes truck preset API")
	ok(pl.get_truck_preset() == "stiff", "Player starts on stiff preset")
	var toggled: String = pl.toggle_truck_preset()
	ok(toggled == "soft" and pl.get_truck_preset() == "soft", "toggle_truck_preset switches stiff -> soft")
	var live_dp := pl.board.get_node_or_null("DeckPivot") as Node3D
	var live_ftp := pl.board.get_node_or_null("FrontTruckPivot") as Node3D
	var live_rtp := pl.board.get_node_or_null("RearTruckPivot") as Node3D
	ok(live_dp != null and live_ftp != null and live_rtp != null, "live Player.board uses articulated HuskySkateRig pivots")
	# Ride and carve left live on the flat plaza
	pl.global_position = Vector3(0.0, 0.15, 14.0)
	pl.heading = 0.0
	pl.speed = 6.0
	pl.velocity = Vector3(0.0, 0.0, 6.0)
	if pl.board_state != "ride":
		pl.board_action()
	Input.action_press("move_left")
	for _f in range(25):
		await physics_frame
	Input.action_release("move_left")
	ok(pl.heading > 0.15 and absf(live_dp.rotation.z) > 0.10 and live_ftp.rotation.y > 0.05 and live_rtp.rotation.y < -0.05,
		"live carving steers heading (%.2f) and articulates DeckPivot (%.3f) & counter-steered trucks (+%.3f/-%.3f)" % [
			pl.heading, live_dp.rotation.z, live_ftp.rotation.y, absf(live_rtp.rotation.y)])
	var snap: Dictionary = pl.skate_snapshot()
	ok(snap.has("deck_lean") and snap.has("truck_yaw") and snap.has("truck_preset") and snap.has("pose_phase"),
		"skate_snapshot includes husky telemetry fields")

	print("=== RESULT: %d PASS, %d FAIL ===" % [passed, failed])
	quit(0 if failed == 0 else 1)
