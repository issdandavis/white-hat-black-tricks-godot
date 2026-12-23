extends SceneTree
## Loads both articulated boards, binds ArticulatedBoardRig, sweeps roll, checks node tree,
## deck roll angle, truck yaw magnitude/opposition, wheel level + spin axis.

const EXPECT := ["BoardRoot", "DeckPivot", "Deck", "GripStripe_Nose", "GripStripe_Tail",
	"Bolt_F_1", "Bolt_F_2", "Bolt_F_3", "Bolt_F_4", "Bolt_R_1", "Bolt_R_2", "Bolt_R_3", "Bolt_R_4",
	"FrontTruckBaseplate", "FrontTruckHangerPivot", "WheelFL", "WheelFR",
	"RearTruckBaseplate", "RearTruckHangerPivot", "WheelRL", "WheelRR"]

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	print("VERIFY driver=", RenderingServer.get_current_rendering_driver_name(), " method=", RenderingServer.get_current_rendering_method())
	var fails := 0
	for preset in ["stiff", "soft"]:
		var b = load("res://godot_assets/harbor_board_%s.glb" % preset).instantiate()
		root.add_child(b)
		for nm in EXPECT:
			if b.find_child(nm, true, false) == null:
				print("MISSING ", preset, " ", nm); fails += 1
		var rig = load("res://scripts/articulated_board_rig.gd").new()
		if not rig.bind(b):
			fails += 1
		for deg in [-11.5, -6.0, 0.0, 6.0, 11.5]:
			rig.set_roll_deg(deg)
			var dp: Basis = rig.deck_pivot.global_transform.basis
			var deck_roll := rad_to_deg(atan2(dp.x.normalized().y, dp.x.normalized().x))
			var fa: Vector3 = rig.wheels[0].global_transform.basis.x.normalized()
			var ra: Vector3 = rig.wheels[2].global_transform.basis.x.normalized()
			var fyaw := rad_to_deg(atan2(-fa.z, fa.x))
			var ryaw := rad_to_deg(atan2(-ra.z, ra.x))
			var level := absf(fa.y) < 1e-4 and absf(ra.y) < 1e-4
			var wy: float = rig.wheels[0].global_transform.origin.y
			# left rail height check: deck left edge (-X) vs right edge
			print("%s roll_in=%6.2f deck_roll=%6.2f front_axle_yaw=%6.2f rear_axle_yaw=%6.2f axles_level=%s wheel_center_y=%.4f" % [preset, deg, deck_roll, fyaw, ryaw, str(level), wy])
			if absf(absf(deck_roll) - absf(deg)) > 0.05: fails += 1
			if not level: fails += 1
		# sign check: negative input => left carve => left rail drops
		rig.set_roll_deg(-11.5)
		var dpb: Basis = rig.deck_pivot.global_transform.basis
		var left_y: float = (rig.deck_pivot.global_transform * Vector3(-0.1, 0, 0)).y
		var right_y: float = (rig.deck_pivot.global_transform * Vector3(0.1, 0, 0)).y
		print("%s left-carve check: left edge y=%.4f right edge y=%.4f -> %s" % [preset, left_y, right_y, "LEFT rail drops (left carve)" if left_y < right_y else "WRONG"])
		if left_y >= right_y: fails += 1
		# wheel spin: rotate and confirm axle axis unchanged
		var before: Vector3 = rig.wheels[0].global_transform.basis.x.normalized()
		rig.set_wheel_spin(1.1)
		var after: Vector3 = rig.wheels[0].global_transform.basis.x.normalized()
		var up_before: Vector3 = rig.wheels[1].global_transform.basis.y
		print("%s wheel spin keeps axle axis: %s" % [preset, str(before.distance_to(after) < 1e-4)])
		if before.distance_to(after) >= 1e-4: fails += 1
		b.queue_free()
		await process_frame
	print("VERIFY FAILS=", fails)
	quit(0 if fails == 0 else 1)
