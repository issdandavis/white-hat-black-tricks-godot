extends SceneTree

## Renders 2 crisp close-up proof stills of the clean-room HUSKY-inspired skateboard
## physics & articulated rig in the Harbor End skatepark:
##   1. renders/skatepark/husky_carve_proof.png      (soft trucks deep carve: rolled deck, counter-steered trucks, amber bushings, rider stance)
##   2. renders/skatepark/husky_trucks_closeup.png   (macro close-up on DeckPivot roll, counter-steered trucks, bushings & wheel spin marks)

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	var world := Node3D.new()
	world.name = "ProofWorld"
	root.add_child(world)
	var route := RouteNet.new()
	world.add_child(route)
	var pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0.0, 0.15, 14.0)
	world.add_child(pl)
	pl.route = route
	var park := SkatePark.new()
	world.add_child(park)
	park.build(route, pl)
	if park.has_method("set_day_phase"):
		park.set_day_phase("golden")
	for _i in range(6):
		await physics_frame

	pl.set_truck_preset("soft")
	if pl.board_state != "ride":
		pl.board_action()
	pl.global_position = Vector3(0.0, 0.15, 13.5)
	pl.heading = 0.15
	pl.speed = 6.8
	pl.velocity = Vector3(sin(pl.heading), 0.0, cos(pl.heading)) * pl.speed
	pl.bail_t = 0.0

	# Carve left hard for ~0.55s so deck_lean hits ~11.5 deg and trucks counter-steer visibly
	Input.action_press("move_left")
	for _i in range(34):
		await physics_frame

	var cam := Camera3D.new()
	cam.fov = 38.0
	world.add_child(cam)
	cam.current = true

	var bp: Vector3 = pl.board.global_position
	var fwd: Vector3 = pl.board.global_transform.basis.z.normalized()
	var right: Vector3 = -pl.board.global_transform.basis.x.normalized()

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://renders/skatepark"))

	# Shot 1: Hero 3/4 front-side carve close-up (rider + articulated board)
	cam.global_position = bp + fwd * 1.75 + right * 1.35 + Vector3(0.0, 0.78, 0.0)
	cam.look_at(bp + Vector3(0.0, 0.56, 0.0), Vector3.UP)
	await process_frame
	await process_frame
	var img1 := root.get_viewport().get_texture().get_image()
	var out1 := ProjectSettings.globalize_path("res://renders/skatepark/husky_carve_proof.png")
	img1.save_png(out1)
	print("SAVED_STILL_1:", out1, " deck_lean_deg=%.2f truck_yaw_deg=%.2f preset=%s" % [
		rad_to_deg(pl.husky_skate.deck_lean), rad_to_deg(pl.husky_skate.truck_yaw), pl.get_truck_preset()
	])

	# Shot 2: Low macro close-up on DeckPivot roll, counter-steered trucks, bushings & wheels
	cam.fov = 30.0
	cam.global_position = bp + fwd * 0.92 + right * 0.48 + Vector3(0.0, 0.17, 0.0)
	cam.look_at(bp + Vector3(0.0, 0.09, 0.02), Vector3.UP)
	await process_frame
	await process_frame
	var img2 := root.get_viewport().get_texture().get_image()
	var out2 := ProjectSettings.globalize_path("res://renders/skatepark/husky_trucks_closeup.png")
	img2.save_png(out2)
	print("SAVED_STILL_2:", out2)

	Input.action_release("move_left")
	quit(0)
