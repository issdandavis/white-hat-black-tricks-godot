extends SceneTree
## Skate shop preview: builds skate_shop.tscn content in code, saves it, renders stills.
## usage: godot --path . --rendering-driver vulkan --script preview.gd -- --shot=golden|window|night|interior|all [--save]

const SHOP := "res://shop/"
var night := false

func _init() -> void:
	call_deferred("_run")

func _args() -> Dictionary:
	var d := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=")
			d[kv[0]] = kv[1] if kv.size() > 1 else "1"
	return d

func _run() -> void:
	var a := _args()
	var root := build_shop()
	_ground()
	if a.has("save"):
		var ps := PackedScene.new()
		_own(root, root)
		ps.pack(root)
		var err := ResourceSaver.save(ps, SHOP + "skate_shop.tscn")
		print("SAVE tscn err=", err)
	var shot: String = a.get("shot", "all")
	var shots := ["golden", "window", "night", "interior"] if shot == "all" else [shot]
	for s in shots:
		await render_shot(s, root, a.get("out", "/workspace/college-hacker-game/art-work/buildings/skate_shop/previews"))
	quit()

func _own(n: Node, owner: Node) -> void:
	for c in n.get_children():
		if c != owner: c.owner = owner
		_own(c, owner)

func _ground() -> void:
	if get_root().get_node_or_null("PreviewGround"): return
	var g := MeshInstance3D.new(); g.name = "PreviewGround"
	var pm := PlaneMesh.new(); pm.size = Vector2(160, 160); g.mesh = pm
	var m := StandardMaterial3D.new(); m.albedo_color = Color("#6E7560"); m.roughness = 0.95; g.material_override = m
	g.position = Vector3(0, -0.26, 0); get_root().add_child(g)

func inst(name: String) -> Node3D:
	var ps: PackedScene = load(SHOP + "props/" + name + ".glb")
	var n: Node3D = ps.instantiate()
	n.name = name
	return n

func build_shop() -> Node3D:
	var root := Node3D.new(); root.name = "SkateShop"
	root.set_script(load(SHOP + "skate_shop.gd"))
	var b := inst("skate_shop_building"); root.add_child(b)
	# interior props (Godot coords; building front +Z, interior back wall inner face z = -3.88)
	var rack := inst("prop_deck_rack"); rack.position = Vector3(-2.2, 0.16, -3.86); root.add_child(rack)
	var wb := inst("prop_freya_workbench"); wb.position = Vector3(-4.42, 0.16, -0.4); wb.rotation.y = PI / 2; root.add_child(wb)
	var co := inst("prop_checkout_counter"); co.position = Vector3(2.9, 0.16, 1.6); root.add_child(co)
	var sb := inst("prop_skateboard"); sb.position = Vector3(2.5, 1.181, 1.55); sb.rotation.y = 0.15; root.add_child(sb)
	var sd := inst("prop_spare_deck"); sd.position = Vector3(-4.55, 0.16, 2.3); sd.rotation.y = PI / 2; root.add_child(sd)
	# warm interior pendants
	var lights := Node3D.new(); lights.name = "InteriorLights"; root.add_child(lights)
	for p in [Vector3(-2.2, 3.3, -2.4), Vector3(1.5, 3.3, -2.0), Vector3(-2.6, 3.3, 1.2), Vector3(2.6, 3.3, 0.4)]:
		var l := OmniLight3D.new(); l.position = p; l.light_color = Color("#FFC48A"); l.light_energy = 1.6
		l.omni_range = 6.5; l.shadow_enabled = false; l.light_bake_mode = Light3D.BAKE_STATIC
		l.name = "Pendant_%d" % lights.get_child_count(); lights.add_child(l)
		var sh := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = 0.05; cm.bottom_radius = 0.24; cm.height = 0.18
		var smat := StandardMaterial3D.new(); smat.albedo_color = Color("#14585A"); smat.roughness = 0.5; cm.material = smat; sh.mesh = cm
		sh.position = p + Vector3(0, 0.12, 0); sh.name = l.name + "_Shade"; lights.add_child(sh)
		var cord := MeshInstance3D.new(); var cc := CylinderMesh.new(); cc.top_radius = 0.008; cc.bottom_radius = 0.008; cc.height = 4.3 - (p.y + 0.21)
		var cmat := StandardMaterial3D.new(); cmat.albedo_color = Color("#1E2022"); cc.material = cmat; cord.mesh = cc
		cord.position = Vector3(p.x, (4.3 + p.y + 0.21) / 2, p.z); cord.name = l.name + "_Cord"; lights.add_child(cord)
		var bulb := MeshInstance3D.new(); var bs := SphereMesh.new(); bs.radius = 0.06; bs.height = 0.12
		var bm := StandardMaterial3D.new(); bm.albedo_color = Color("#FFE2B8"); bm.emission_enabled = true; bm.emission = Color("#FFC48A"); bm.emission_energy_multiplier = 3.0
		bs.material = bm; bulb.mesh = bs; bulb.position = p + Vector3(0, 0.02, 0); bulb.name = l.name + "_Bulb"; lights.add_child(bulb)
	# porch / sign glow (warm) - anchors from the glb
	var porch := Node3D.new(); porch.name = "PorchLights"; root.add_child(porch)
	for p in [Vector3(-2.2, 5.25, 4.87), Vector3(2.2, 5.25, 4.87)]:
		var l := SpotLight3D.new(); l.position = p; l.rotation.x = -PI / 2 + 0.35; l.light_color = Color("#FFD2A0")
		l.light_energy = 3.0; l.spot_range = 4.0; l.spot_angle = 55.0; l.name = "SignLamp_%d" % porch.get_child_count(); porch.add_child(l)
	var awn := OmniLight3D.new(); awn.position = Vector3(-0.5, 3.0, 4.7); awn.light_color = Color("#FFC890"); awn.light_energy = 1.4
	awn.omni_range = 4.5; awn.name = "AwningGlow"; porch.add_child(awn)
	var door := OmniLight3D.new(); door.position = Vector3(2.9, 2.75, 4.35); door.light_color = Color("#FFBE80"); door.light_energy = 1.2
	door.omni_range = 3.0; door.name = "DoorGlow"; porch.add_child(door)
	# street lamp: sodium
	var st := SpotLight3D.new(); st.position = Vector3(-5.9, 4.4, 5.2); st.rotation.x = -PI / 2; st.light_color = Color("#FF9A3C")
	st.light_energy = 4.0; st.spot_range = 12.0; st.spot_angle = 70.0; st.shadow_enabled = true; st.name = "StreetLamp_Sodium"; root.add_child(st)
	var nl := Node3D.new(); nl.name = "NightLights"; root.add_child(nl)
	porch.reparent(nl)
	st.reparent(nl)
	nl.visible = night
	return root

func env_setup(mode: String) -> void:
	var we := WorldEnvironment.new(); var e := Environment.new()
	var sky := Sky.new(); var sm := ProceduralSkyMaterial.new()
	if mode == "night":
		sm.sky_top_color = Color("#0B1020"); sm.sky_horizon_color = Color("#23283A"); sm.ground_bottom_color = Color("#05060A"); sm.ground_horizon_color = Color("#1A1C26")
		sm.sun_angle_max = 1.0
	elif mode == "golden":
		sm.sky_top_color = Color("#4F7DB8"); sm.sky_horizon_color = Color("#F2C69A"); sm.ground_bottom_color = Color("#3A3530"); sm.ground_horizon_color = Color("#E8BE96")
	else:
		sm.sky_top_color = Color("#6E8FB8"); sm.sky_horizon_color = Color("#D8D2C6"); sm.ground_bottom_color = Color("#3A3530"); sm.ground_horizon_color = Color("#CFC8BC")
	sky.sky_material = sm; e.background_mode = Environment.BG_SKY; e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true; e.ssao_intensity = 2.0
	e.glow_enabled = true; e.glow_intensity = 0.35; e.glow_bloom = 0.05
	e.ssr_enabled = false
	if mode == "night":
		e.ambient_light_energy = 0.35
	we.environment = e; we.name = "WorldEnvironment"
	get_root().add_child(we)
	var sun := DirectionalLight3D.new(); sun.name = "Sun"
	sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60.0
	if mode == "night":
		sun.light_color = Color("#FFF1D0"); sun.light_energy = 0.22   # yellow-white moon
		sun.rotation_degrees = Vector3(-42, 150, 0)
	elif mode == "golden":
		sun.light_color = Color("#FFC48A"); sun.light_energy = 1.7
		sun.rotation_degrees = Vector3(-18, -28, 0)
	else:
		sun.light_color = Color("#FFF4E6"); sun.light_energy = 1.3
		sun.rotation_degrees = Vector3(-48, -20, 0)
	get_root().add_child(sun)
	if mode == "night":
		var moon := MeshInstance3D.new(); var q := SphereMesh.new(); q.radius = 3.0; q.height = 6.0
		var mm := StandardMaterial3D.new(); mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mm.albedo_color = Color("#FFF3D6"); mm.emission_enabled = true
		mm.emission = Color("#FFF3D6"); mm.emission_energy_multiplier = 3.0
		moon.mesh = q; moon.material_override = mm; moon.name = "Moon"
		moon.position = Vector3(-14, 17, -26); get_root().add_child(moon)

func set_night(root: Node3D, on: bool) -> void:
	var nl := root.get_node_or_null("NightLights")
	if nl: nl.visible = on
	for nm in ["StreetLamp_Sodium"]:
		var l := root.get_node_or_null(nm); if l: l.visible = on

func render_shot(s: String, root: Node3D, out: String) -> void:
	for n in ["WorldEnvironment", "Sun", "Moon", "Cam"]:
		var o := get_root().get_node_or_null(n); if o: o.free()
	if root.get_parent() == null: get_root().add_child(root)
	var mode := "night" if s == "night" else ("golden" if s == "golden" else "day")
	env_setup(mode)
	set_night(root, s == "night")
	# daytime interior fill so the inside reads through the window
	var fill := root.get_node_or_null("DayFill")
	if fill == null:
		fill = OmniLight3D.new(); fill.name = "DayFill"; fill.position = Vector3(-0.3, 2.6, 2.6); fill.light_energy = 2.2; fill.omni_range = 8.0
		fill.light_color = Color("#FFF1DC"); root.add_child(fill)
	fill.visible = s != "night"
	var cam := Camera3D.new(); cam.name = "Cam"; cam.fov = 50
	get_root().add_child(cam)
	match s:
		"golden":
			cam.position = Vector3(-10.5, 3.6, 14.5); cam.look_at(Vector3(-0.3, 2.4, 2.0)); cam.fov = 52
		"night":
			cam.position = Vector3(9.5, 3.2, 14.0); cam.look_at(Vector3(0.2, 2.3, 2.0)); cam.fov = 52
		"window":
			cam.position = Vector3(-1.0, 1.8, 6.0); cam.look_at(Vector3(-2.3, 1.75, -3.6)); cam.fov = 50
		"interior":
			cam.position = Vector3(3.3, 1.75, 2.9); cam.look_at(Vector3(-3.2, 1.25, -2.2)); cam.fov = 75
		"props":
			cam.position = Vector3(2.2, 1.85, -0.4); cam.look_at(Vector3(3.0, 1.05, 1.6)); cam.fov = 55
		"bench":
			cam.position = Vector3(-2.6, 1.8, 1.6); cam.look_at(Vector3(-4.4, 1.0, -0.4)); cam.fov = 55
		"door":
			cam.position = Vector3(2.9, 1.8, 7.2); cam.look_at(Vector3(2.9, 1.5, 4.0)); cam.fov = 50
	cam.current = true
	for i in 24: await process_frame
	await RenderingServer.frame_post_draw
	var img := get_root().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(out)
	var path := out.path_join("skateshop_%s.png" % s)
	img.save_png(path)
	print("SHOT ", s, " -> ", path, " draws=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		" prims=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		" vram_mb=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0)
