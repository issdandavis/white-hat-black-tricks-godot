extends SceneTree
## Lean Milestone 1 visual proof still (fast software-renderer friendly):
## Instantiates the live Player + 23-bone harbor_skater_hero.glb + articulated HUSKY board
## + live StreetSkateSpots (Front St Planter Ledge, Cafe Row Bench, South Stairs + Handrail, Arcade Flatbar)
## on the real Front St / Cafe Row coordinates with storefront cues, a street car, and a pedestrian.
## Run: xvfb-run -a -s "-screen 0 960x540x24" godot --path . --rendering-driver opengl3 --fixed-fps 60 --resolution 960x540 -s res://tools/m1_street_skate_proof.gd

const OUT_PATH := "res://renders/skatepark/milestone1_street_skate.png"

func _mat(c: Color, rough := 0.82, metal := 0.05) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	return m

func _box(parent: Node3D, pos: Vector3, sz: Vector3, col: Color, solid := true) -> Node3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = sz
	mi.mesh = bm
	mi.material_override = _mat(col)
	if solid:
		var sb := StaticBody3D.new()
		sb.position = pos
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = sz
		cs.shape = sh
		sb.add_child(cs)
		sb.add_child(mi)
		parent.add_child(sb)
		return sb
	mi.position = pos
	parent.add_child(mi)
	return mi

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	preload("res://scripts/main.gd").setup_input()
	var world := Node3D.new()
	world.name = "M1StreetProof"
	get_root().add_child(world)

	# Warm golden-afternoon PNW sky + sun
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.58, 0.74, 0.88)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.72, 0.68)
	env.ambient_light_energy = 0.75
	we.environment = env
	world.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.88, 0.72)
	sun.light_energy = 1.65
	sun.rotation_degrees = Vector3(-34, -42, 0)
	world.add_child(sun)

	# Real Front St / Cafe Row ground plane (sidewalks + road + lane dashes)
	_box(world, Vector3(12, -0.5, 4.5), Vector3(90, 1.0, 36), Color(0.32, 0.34, 0.36), true) # road base
	_box(world, Vector3(12, 0.01, -1.8), Vector3(84, 0.02, 4.6), Color(0.72, 0.70, 0.66), false) # north sidewalk
	_box(world, Vector3(12, 0.01, 11.2), Vector3(84, 0.02, 4.4), Color(0.72, 0.70, 0.66), false) # south sidewalk
	for i in range(-6, 12):
		_box(world, Vector3(i * 4.0, 0.02, 4.5), Vector3(1.8, 0.02, 0.16), Color(0.95, 0.78, 0.22), false)

	# Cafe Row Coffee (x=15) & Harbor Pawn (x=30) & Harbor Skatepark facade (x=40) along z=-5.5
	_box(world, Vector3(15.0, 2.2, -5.8), Vector3(9.5, 4.4, 3.2), Color(0.56, 0.36, 0.28), false)
	_box(world, Vector3(15.0, 1.4, -4.15), Vector3(3.6, 2.6, 0.12), Color(0.96, 0.82, 0.52), false) # warm cafe window
	var lbl1 := Label3D.new()
	lbl1.text = "CAFE ROW COFFEE"
	lbl1.position = Vector3(15.0, 3.4, -4.1)
	lbl1.font_size = 56
	lbl1.pixel_size = 0.008
	lbl1.modulate = Color(1.0, 0.85, 0.42)
	world.add_child(lbl1)

	_box(world, Vector3(30.0, 2.1, -5.8), Vector3(8.5, 4.2, 3.2), Color(0.36, 0.40, 0.46), false)
	var lbl2 := Label3D.new()
	lbl2.text = "HARBOR PAWN  ·  SKATEPARK ->"
	lbl2.position = Vector3(30.0, 3.3, -4.1)
	lbl2.font_size = 46
	lbl2.pixel_size = 0.008
	lbl2.modulate = Color(0.65, 0.95, 1.0)
	world.add_child(lbl2)

	# Real StreetSkateSpots on RouteNet
	var route := RouteNet.new()
	world.add_child(route)
	var spots := StreetSkateSpots.new().setup(route)
	world.add_child(spots)

	# Passing street car on Front St (z=3.0) + pedestrian on sidewalk (z=-2.5)
	var car := Node3D.new()
	car.position = Vector3(18.5, 0.0, 3.2)
	_box(car, Vector3(0, 0.55, 0), Vector3(4.2, 0.72, 1.85), Color(0.18, 0.42, 0.58), false)
	_box(car, Vector3(-0.2, 1.12, 0), Vector3(2.2, 0.55, 1.65), Color(0.24, 0.48, 0.64), false)
	world.add_child(car)

	if ResourceLoader.exists("res://assets/skatepark/npcs/npc_spectator_rainjacket.glb"):
		var nps := load("res://assets/skatepark/npcs/npc_spectator_rainjacket.glb") as PackedScene
		if nps != null:
			var npc := nps.instantiate() as Node3D
			npc.position = Vector3(16.2, 0.02, -2.5)
			npc.rotation.y = 0.4
			world.add_child(npc)

	# Live Player with 23-bone HeroSkaterPivot + HUSKY Soft articulated board carving past Front St Planter Ledge
	var pl = preload("res://scripts/player.gd").new()
	pl.allow_street_hero_rig = true
	pl.route = route
	world.add_child(pl)
	pl.global_position = Vector3(24.2, 0.1, -1.15)
	pl.heading = -PI * 0.52
	pl.board_action()
	pl.set_truck_preset("soft")
	pl.set_trick_mold_preset("steezy")
	pl.speed = 6.2

	Input.action_press("move_left")
	for _i in 18:
		await physics_frame
	Input.action_release("move_left")

	var cam := Camera3D.new()
	cam.fov = 46.0
	world.add_child(cam)
	var p: Vector3 = pl.global_position
	cam.global_position = p + Vector3(-4.0, 1.65, 3.8)
	cam.look_at(p + Vector3(0.8, 0.85, -0.5), Vector3.UP)
	cam.current = true

	for _i in 4:
		await process_frame

	var img := get_root().get_texture().get_image()
	var out_abs := ProjectSettings.globalize_path(OUT_PATH)
	DirAccess.make_dir_recursive_absolute(out_abs.get_base_dir())
	var err := img.save_png(out_abs)
	print("M1_PROOF_SAVED ", out_abs, " err=", err, " size=", img.get_width(), "x", img.get_height(), " lean=", snappedf(pl.husky_skate.deck_lean, 0.001), " truck=", snappedf(pl.husky_skate.truck_yaw, 0.001))
	quit(0 if err == OK else 1)
