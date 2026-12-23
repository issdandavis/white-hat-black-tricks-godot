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
	for _f in range(3):
		await process_frame
	var img: Image = get_root().get_texture().get_image()
	var err := img.save_png(path)
	print("SAVED %s (%dx%d) err=%d" % [path, img.get_width(), img.get_height(), err])

func _run() -> void:
	var root := Node3D.new()
	get_root().add_child(root)

	# Real CC0 Golden Hour HDRI + AgX Tonemapping
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var smat := PanoramaSkyMaterial.new()
	smat.panorama = load("res://assets/cc0/hdris/golden_belfast_sunset_puresky_2k.hdr") as Texture2D
	sky.sky_material = smat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.05
	env.ssao_enabled = true
	we.environment = env
	root.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.86, 0.68)
	sun.light_energy = 2.4
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-28.0, 32.0, 0.0)
	root.add_child(sun)

	# Rain-damp coastal asphalt ground pad
	var gmi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(80.0, 80.0)
	gmi.mesh = pm
	var gmat := StandardMaterial3D.new()
	gmat.albedo_texture = load("res://assets/cc0/textures/asphalt/asphalt_albedo.jpg") as Texture2D
	gmat.normal_enabled = true
	gmat.normal_texture = load("res://assets/cc0/textures/asphalt/asphalt_normal_gl.png") as Texture2D
	gmat.roughness = 0.62
	gmat.uv1_scale = Vector3(14.0, 14.0, 14.0)
	gmi.material_override = gmat
	root.add_child(gmi)

	var cam := Camera3D.new()
	cam.fov = 42.0
	root.add_child(cam)
	cam.current = true

	var holder := Node3D.new()
	root.add_child(holder)

	# Panel 1: 3 Realistic Branching PNW Trees
	var trees := [
		["res://assets/foliage/douglas_fir.glb",   Vector3(-5.8, 0.0, 0.0), 0.3],
		["res://assets/foliage/blossom_alder.glb", Vector3( 0.0, 0.0, 0.8), 0.9],
		["res://assets/foliage/coastal_maple.glb", Vector3( 5.8, 0.0, 0.0), 1.8],
	]
	for td in trees:
		var inst := (load(td[0]) as PackedScene).instantiate()
		_tune_foliage_tree(inst)
		(inst as Node3D).position = td[1]
		(inst as Node3D).rotation.y = td[2]
		holder.add_child(inst)
	cam.position = Vector3(0.0, 5.0, 17.5)
	cam.look_at(Vector3(0.0, 4.6, 0.0), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel1_trees.png")
	for c in holder.get_children(): c.queue_free()
	await process_frame

	# Panel 2: 4 Upgraded Detailed NPCs (front 3/4 view facing camera in natural Idle_Hangout pose!)
	var npcs := [
		["res://assets/npcs/npc_skater_flannel.glb",       Vector3(-1.18, 0.0, 0.0),  PI + 0.18],
		["res://assets/npcs/npc_skater_hoodie.glb",        Vector3(-0.40, 0.0, 0.15), PI - 0.12],
		["res://assets/npcs/npc_spectator_rainjacket.glb", Vector3( 0.40, 0.0, 0.15), PI + 0.12],
		["res://assets/npcs/npc_spectator_beanie.glb",     Vector3( 1.18, 0.0, 0.0),  PI - 0.18],
	]
	for nd in npcs:
		var inst := (load(nd[0]) as PackedScene).instantiate()
		(inst as Node3D).position = nd[1]
		(inst as Node3D).rotation.y = nd[2]
		holder.add_child(inst)
		var ap := inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap != null and ap.get_animation_list().size() > 0:
			ap.play(ap.get_animation_list()[0])
			ap.advance(0.4)
	var fill := OmniLight3D.new()
	fill.position = Vector3(0.4, 2.0, 3.2)
	fill.light_color = Color(1.0, 0.94, 0.86)
	fill.light_energy = 2.2
	fill.omni_range = 10.0
	holder.add_child(fill)
	cam.position = Vector3(0.0, 1.30, 3.85)
	cam.look_at(Vector3(0.0, 1.12, 0.08), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel2_people.png")
	for c in holder.get_children(): c.queue_free()
	await process_frame

	# Panel 3: 3 Realistic Coastal Vehicles
	var cars := [
		["res://assets/vehicles/car_compact_sedan_black.glb",  Vector3(-4.1, 0.0,  0.2), PI - 0.55],
		["res://assets/vehicles/truck_coastal_pickup_tan.glb", Vector3( 0.0, 0.0, -0.3), PI - 0.45],
		["res://assets/vehicles/car_sport_coupe_silver.glb",   Vector3( 4.3, 0.0,  0.3), PI - 0.35],
	]
	for cd in cars:
		var inst := (load(cd[0]) as PackedScene).instantiate()
		(inst as Node3D).position = cd[1]
		(inst as Node3D).rotation.y = cd[2]
		holder.add_child(inst)
	cam.position = Vector3(0.4, 2.25, 9.6)
	cam.look_at(Vector3(0.1, 0.78, 0.0), Vector3.UP)
	await _snap("/workspace/real-trees-people-cars/renders/panel3_cars.png")

	print("PASS_B_OK")
	quit(0)