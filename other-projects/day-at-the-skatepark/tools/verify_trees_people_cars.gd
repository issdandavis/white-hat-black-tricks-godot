extends SceneTree

func _init() -> void:
	call_deferred("_run")

func _tune_foliage_tree(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var mat := mi.mesh.surface_get_material(si)
				if mat is StandardMaterial3D:
					var sm := mat as StandardMaterial3D
					var rn := sm.resource_name.to_lower()
					if "needle" in rn or "leaves" in rn or "leaf" in rn or "blossom" in rn or "foliage" in rn:
						sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
						sm.alpha_scissor_threshold = 0.45
						sm.cull_mode = BaseMaterial3D.CULL_DISABLED
						sm.backlight_enabled = true
						sm.backlight = Color(0.42, 0.30, 0.34) if "blossom" in rn else Color(0.24, 0.34, 0.18)
	for c in node.get_children():
		_tune_foliage_tree(c)

func _snap(path: String) -> void:
	for _f in range(4):
		await process_frame
	var img: Image = get_root().get_texture().get_image()
	var err := img.save_png(path)
	print("SAVED %s (%dx%d) err=%d" % [path, img.get_width(), img.get_height(), err])

func _run() -> void:
	var scene := load("res://scenes/day_at_the_skatepark_env.tscn") as PackedScene
	var root_node := scene.instantiate()
	get_root().add_child(root_node)

	for _i in range(4):
		await process_frame
	root_node.set_hud_visible(false)

	var tc: SkateparkTimeController = root_node.time_ctrl
	var t0 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.MORNING)
	var t1 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	var t2 := Time.get_ticks_usec()
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.DUSK)
	var t3 := Time.get_ticks_usec()
	print("VERIFY_SWITCH_US morning=%d golden=%d dusk=%d" % [t1 - t0, t2 - t1, t3 - t2])

	# 1. Refresh standard skatepark renders
	var shots := [
		["res://renders/render_morning.png",       0, SkateparkTimeController.TimeOfDay.MORNING],
		["res://renders/render_golden_hour.png",   0, SkateparkTimeController.TimeOfDay.GOLDEN_HOUR],
		["res://renders/render_dusk.png",          0, SkateparkTimeController.TimeOfDay.DUSK],
		["res://renders/render_props_closeup.png", 1, SkateparkTimeController.TimeOfDay.GOLDEN_HOUR],
	]
	for sh in shots:
		root_node._select_camera(sh[1])
		tc.apply_time_of_day(sh[2])
		await _snap(ProjectSettings.globalize_path(sh[0]))

	# 2. Dedicated showcase camera for the 4-panel Trees / People / Cars / Street-Side Quad
	tc.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
	var cam := Camera3D.new()
	cam.name = "ShowcaseCam"
	cam.fov = 44.0
	cam.near = 0.1
	cam.far = 450.0
	root_node.add_child(cam)
	cam.current = true

	# Panel 4: Live integrated Harbor End Skatepark street-side view (trees + NPCs + parked cars!)
	cam.position = Vector3(-16.5, 4.2, 29.5)
	cam.look_at(Vector3(1.5, 2.0, 12.0), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel4_integrated_street.png")

	# Create a clean temporary golden-hour showcase pad at y=0, z=48 on the south asphalt for crisp close-ups
	var stage := Node3D.new()
	stage.name = "CloseUpStage"
	root_node.add_child(stage)

	# Panel 1: 3 Realistic PNW Trees lineup
	var tree_defs := [
		["res://assets/foliage/douglas_fir.glb",   Vector3(-6.2, -0.04, 48.0), 0.3],
		["res://assets/foliage/blossom_alder.glb", Vector3( 0.0, -0.04, 47.0), 0.9],
		["res://assets/foliage/coastal_maple.glb", Vector3( 6.4, -0.04, 48.0), 1.8],
	]
	var tree_nodes: Array[Node] = []
	for td in tree_defs:
		var ps := load(td[0]) as PackedScene
		var inst := ps.instantiate()
		_tune_foliage_tree(inst)
		(inst as Node3D).position = td[1]
		(inst as Node3D).rotation.y = td[2]
		stage.add_child(inst)
		tree_nodes.append(inst)
	cam.position = Vector3(0.0, 5.2, 65.0)
	cam.look_at(Vector3(0.0, 4.8, 48.0), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel1_trees.png")
	for n in tree_nodes: n.queue_free()

	# Panel 2: 4 Upgraded Detailed NPCs close-up (front 3/4 facing camera)
	var npc_defs := [
		["res://assets/npcs/npc_skater_flannel.glb",       Vector3(-1.35, -0.04, 48.0),  0.18],
		["res://assets/npcs/npc_skater_hoodie.glb",        Vector3(-0.45, -0.04, 48.2), -0.10],
		["res://assets/npcs/npc_spectator_rainjacket.glb", Vector3( 0.45, -0.04, 48.2),  0.12],
		["res://assets/npcs/npc_spectator_beanie.glb",     Vector3( 1.35, -0.04, 48.0), -0.18],
	]
	var npc_nodes: Array[Node] = []
	for nd in npc_defs:
		var ps := load(nd[0]) as PackedScene
		var inst := ps.instantiate()
		(inst as Node3D).position = nd[1]
		(inst as Node3D).rotation.y = nd[2]
		stage.add_child(inst)
		npc_nodes.append(inst)
	# Add a soft warm key fill light on the NPCs so faces read crisply even against golden-hour sun
	var fill := OmniLight3D.new()
	fill.position = Vector3(0.5, 2.2, 51.0)
	fill.light_color = Color(1.0, 0.94, 0.86)
	fill.light_energy = 2.4
	fill.omni_range = 12.0
	stage.add_child(fill)
	cam.position = Vector3(0.0, 1.32, 51.85)
	cam.look_at(Vector3(0.0, 1.15, 48.1), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel2_people.png")
	for n in npc_nodes: n.queue_free()
	fill.queue_free()

	# Panel 3: 3 Realistic Coastal Vehicles lineup (front 3/4 view)
	var car_defs := [
		["res://assets/vehicles/car_compact_sedan_black.glb",  Vector3(-4.2, -0.04, 48.0), 0.55],
		["res://assets/vehicles/truck_coastal_pickup_tan.glb", Vector3( 0.2, -0.04, 47.4), 0.45],
		["res://assets/vehicles/car_sport_coupe_silver.glb",   Vector3( 4.6, -0.04, 48.2), 0.35],
	]
	for cd in car_defs:
		var ps := load(cd[0]) as PackedScene
		var inst := ps.instantiate()
		(inst as Node3D).position = cd[1]
		(inst as Node3D).rotation.y = cd[2]
		stage.add_child(inst)
	cam.position = Vector3(0.5, 2.35, 57.6)
	cam.look_at(Vector3(0.2, 0.82, 47.8), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel3_cars.png")

	var draw_calls := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	var prims := Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	print("VERIFY_STATS draw_calls=%d primitives=%d" % [int(draw_calls), int(prims)])
	print("VERIFY_OK")
	quit(0)