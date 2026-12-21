extends SceneTree
## Dec 21 charm pass proof stills -> renders/charm/<tag>_*.png
## Run: VK_ICD_FILENAMES=... timeout 1500 xvfb-run -a godot --path . --rendering-driver vulkan \
##     --resolution 1280x720 -s res://tools/charm_stills.gd -- --loop --tag=before
const MAIN_SCENE := "res://scenes/main.tscn"
const OUT := "res://renders/charm/"
var m: Node
var tag := "before"
# name, camera pos, look-at, player pos, time (hours)
const SHOTS := [
	["street_front", Vector3(-34.0, 2.2, 7.6), Vector3(-62.0, 1.2, 9.5), Vector3(-36.0, 0.2, 8.0), 11.0],
	["pier", Vector3(-150.0, 2.4, 96.0), Vector3(-148.5, 1.2, 118.0), Vector3(-150.0, 0.8, 98.0), 11.0],
	["campus_notice", Vector3(73.0, 8.0, -149.0), Vector3(74.0, 7.7, -156.0), Vector3(72.0, 6.2, -150.0), 11.0],
	["larkspur", Vector3(-146.0, 4.0, -40.0), Vector3(-160.0, 3.0, -80.0), Vector3(-146.0, 0.2, -42.0), 11.0],
	["mill_square", Vector3(66.0, 2.4, 1.0), Vector3(72.0, 1.0, -12.0), Vector3(66.0, 0.2, -1.0), 11.0],
	["shore_dr", Vector3(-110.0, 2.2, 53.0), Vector3(-140.0, 1.4, 62.0), Vector3(-112.0, 0.2, 53.5), 11.0],
	["bus_stop_cafe_row", Vector3(-15.6, 2.0, -3.6), Vector3(-15.86, 1.9, 0.04), Vector3(-13.5, 0.2, -2.6), 11.0],
	["campus_board_close", Vector3(75.6, 7.8, -150.5), Vector3(75.6, 7.8, -156.0), Vector3(73.5, 6.2, -151.0), 11.0],
	["seal_close", Vector3(-149.6, 1.9, 105.5), Vector3(-146.3, 0.9, 111.0), Vector3(-150.5, 0.8, 104.0), 11.0],
	["flamingo_close", Vector3(-160.2, 1.5, -42.6), Vector3(-163.6, 1.6, -45.6), Vector3(-158.5, 0.2, -42.0), 11.0],
	["kayaks", Vector3(-43.8, 3.2, 71.8), Vector3(-43.8, 0.5, 68.2), Vector3(-42.0, 0.6, 73.0), 11.0],
	["crows_larkspur", Vector3(-146.5, 1.7, -43.0), Vector3(-137.4, 8.7, -35.0), Vector3(-143.0, 0.2, -45.0), 11.0],
	["shop_sign", Vector3(-108.0, 1.6, 59.0), Vector3(-111.0, 0.6, 62.3), Vector3(-108.0, 0.2, 58.0), 11.0],
	["plaque_boardwalk", Vector3(-80.0, 1.5, 76.6), Vector3(-80.0, 1.15, 74.3), Vector3(-77.5, 0.6, 76.0), 11.0],
	["ferry_name", Vector3(-157.0, 2.0, 130.0), Vector3(-162.0, 0.4, 131.5), Vector3(-150.0, 0.8, 130.0), 11.0],
	["crow_top", Vector3(-147.0, 14.0, -43.0), Vector3(-137.4, 8.7, -35.0), Vector3(-143.5, 0.2, -43.0), 11.0],
	["crow_side", Vector3(-144.0, 7.0, -35.0), Vector3(-137.4, 9.0, -35.0), Vector3(-143.5, 0.2, -35.0), 11.0],
	["bus_stop_mill", Vector3(97.6, 2.0, -3.6), Vector3(97.4, 1.9, 0.3), Vector3(99.5, 0.2, -2.4), 11.0],
]

func _initialize() -> void:
	_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tag="):
			tag = a.substr(6)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("player") != null and cs.get("gulls") != null:
			m = cs
			break
	if m == null:
		print("CHARM_STILLS no main")
		quit(1)
		return
	await _frames(120)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.near = 0.1
	cam.far = 600.0
	m.add_child(cam)
	for c in m.get_children():
		if c is CanvasLayer:
			c.visible = false
	if "--say" in OS.get_cmdline_user_args():
		for c in m.critters.critters:
			m.critters._say(c)
			c["say_t"] = 1.0e6
	for s in SHOTS:
		m._set_time(float(s[4]) * 60.0)
		m.place_npcs()
		m.player.global_position = s[3]
		cam.global_position = s[1]
		cam.look_at(s[2], Vector3.UP)
		cam.current = true
		await _frames(40)
		await RenderingServer.frame_post_draw
		if "--say" in OS.get_cmdline_user_args():
			# critters near Jules re-say on their own and reset the timer, so refresh right before the shot
			for cc in m.critters.critters:
				m.critters._say(cc)
				cc["say_t"] = 1.0e6
			await _frames(2)
		var img := root.get_viewport().get_texture().get_image()
		var fn: String = "%s_%s.png" % [tag, s[0]]
		var err := img.save_png(ProjectSettings.globalize_path(OUT + fn))
		print("CHARM_STILL %s err=%d %dx%d" % [fn, err, img.get_width(), img.get_height()])
	if "--dump" in OS.get_cmdline_user_args():
		var stack: Array[Node] = [m]
		while not stack.is_empty():
			var n: Node = stack.pop_back()
			for c in n.get_children():
				stack.append(c)
			if n is Label3D and ((n as Label3D).text.begins_with("HARBOR TRANSIT") or (n as Label3D).text in Critters.LINES["crow"] or (n as Label3D).text.begins_with("GULL & GALLEY\n")):
				print("DUMPL ", (n as Label3D).text.replace("\n", "|"), " ", (n as Node3D).global_position)
			if n is Node3D and (String(n.name).begins_with("Critter_") or String(n.name) in ["CampusNoticeBoard", "CharmText", "CharmDress"] or n is Label3D and (n as Label3D).text.begins_with("NEXT BUS")):
				if n is MeshInstance3D:
					print("DUMPMESH ", n.name, " surfaces=", (n as MeshInstance3D).mesh.get_surface_count() if (n as MeshInstance3D).mesh else -1, " aabb=", (n as MeshInstance3D).get_aabb(), " scale=", (n as Node3D).scale, " layers=", (n as MeshInstance3D).layers, " parent=", n.get_parent().name, " pvis=", (n.get_parent() as Node3D).is_visible_in_tree())
				print("DUMP ", n.name, " ", (n as Node3D).global_position, " visible=", (n as Node3D).is_visible_in_tree(), " text=", (n as Label3D).text if n is Label3D else "")
		for kind in ["Charm_hedge", "Charm_flowerbed", "Charm_flowerbox", "Charm_bench"]:
			pass
		var mms := m.find_children("Charm_*", "MultiMeshInstance3D", true, false)
		for mm in mms:
			var a: Array = []
			for i in (mm as MultiMeshInstance3D).multimesh.instance_count:
				var o: Vector3 = ((mm as MultiMeshInstance3D).global_transform * (mm as MultiMeshInstance3D).multimesh.get_instance_transform(i)).origin
				if o.x > 40 and o.x < 100 and o.z > -60 and o.z < 0 or o.x > -160 and o.x < -140 and o.z > 80:
					a.append(o.snapped(Vector3(0.1, 0.1, 0.1)))
			print("DUMPMM ", mm.name, " parent=", mm.get_parent().name, " total=", (mm as MultiMeshInstance3D).multimesh.instance_count, " near=", a)
	for c in m.critters.critters:
		var n: Node3D = c["node"]
		for ch in n.get_children():
			if ch is Label3D:
				print("DUMPLBL ", c["kind"], " ", (ch as Label3D).text.replace("\n", "|"), " vis=", (ch as Label3D).is_visible_in_tree(), " ", (ch as Label3D).global_position)
		print("DUMPC ", c["kind"], " ", n.global_position, " in_tree=", n.is_inside_tree(), " vis=", n.is_visible_in_tree(), " parent=", n.get_parent().get_path() if n.get_parent() else "none")
	print("CHARM_STILLS_DONE")
	quit(0)
