extends Node3D
## ingame_ide demo (MIT, original geometry only): a dorm desk with a curved monitor running the IDE, plus the VR
## panel layout. Controls: E = sit at / leave the PC, F11 = fullscreen, Esc = back, Tab = toggle VR layout view.
## Args (after --):  --shots=DIR   take desk / fullscreen / VR screenshots and quit
##                   --ide-api [--ide-port=N] [--quit-after-s=S]   start the local API (for MCP / agents)

var ide: IngameIde
var cam: Camera3D
var vr_cam: Camera3D
var args := {}
var _sat := false
var _walk_xf: Transform3D


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=", true, 1)
			args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_build_room()
	ide = IngameIde.new()
	ide.persist = not args.has("shots")
	ide.save_path = "user://ingame_ide/demo_vfs.json"
	add_child(ide)
	ide.register_host_function("bus_riders", func(stop): return {"Pier": 8, "Library": 0, "Dorms": 3}.get(str(stop), 0))
	var desk := ide.make_desk_station(self, Transform3D(Basis.IDENTITY, Vector3(0, 1.02, -0.55)))
	desk.closed.connect(_on_closed)
	var vr_root := Node3D.new()
	vr_root.position = Vector3(6, 0, 0)
	add_child(vr_root)
	ide.make_vr_rig(vr_root)
	ide.vr.start_xr()
	cam = Camera3D.new()
	cam.fov = 60
	add_child(cam)
	cam.global_transform = Transform3D(Basis.looking_at(Vector3(0, -0.35, -1), Vector3.UP), Vector3(0.35, 1.55, 1.1))
	cam.current = true
	_walk_xf = cam.global_transform
	vr_cam = Camera3D.new()
	vr_cam.fov = 85
	vr_root.add_child(vr_cam)
	vr_cam.position = Vector3(0, IdeVrRig.COMFORT["eye_height"] + 0.05, 0.45)
	vr_cam.rotation.x = deg_to_rad(-6)
	var hand := Node3D.new()
	vr_root.add_child(hand)
	hand.position = Vector3(0.22, 1.3, -0.15)
	var ptr := ide.vr.add_pointer(hand)
	hand.look_at(ide.vr.panels["Main"].uv_to_global(Vector2(0.42, 0.38)))
	var lap := Node3D.new()                       # kneeboard anchor (off-hand / lap); shown via toggle for the screenshot
	vr_root.add_child(lap)
	lap.position = Vector3(-0.32, 1.12, -0.32)
	lap.rotation.y = deg_to_rad(20)
	ide.vr.add_kneeboard(lap, vr_cam, {"layout": "output"}).toggle()
	if args.has("ide-api"):
		var r := ide.start_api({"port": int(args.get("ide-port", "0"))})
		if not r["ok"]:
			printerr("IDE_API_FAILED ", r)
		if args.has("quit-after-s"):
			get_tree().create_timer(float(args["quit-after-s"])).timeout.connect(func(): get_tree().quit(0))
	if args.has("shots"):
		_shots.call_deferred(str(args["shots"]))
	if args.has("transition-shots"):
		_transition_shots.call_deferred(str(args["transition-shots"]))


func _mat(c: Color, rough := 0.8, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m


func _box(size: Vector3, pos: Vector3, m: Material, parent: Node = self) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = m
	mi.position = pos
	parent.add_child(mi)
	return mi


func _build_room() -> void:
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.03, 0.035, 0.05)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.25, 0.3, 0.38)
	e.ambient_light_energy = 0.6
	e.glow_enabled = true
	e.glow_intensity = 0.6
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	add_child(env)
	var wood := _mat(Color(0.42, 0.27, 0.16), 0.6)
	_box(Vector3(14, 0.1, 8), Vector3(3, -0.05, -1), _mat(Color(0.12, 0.12, 0.14)))
	_box(Vector3(14, 3, 0.1), Vector3(3, 1.5, -1.6), _mat(Color(0.1, 0.13, 0.16)))
	_box(Vector3(1.8, 0.05, 0.8), Vector3(0, 0.76, -0.45), wood)                        # desk top
	for x in [-0.85, 0.85]:
		_box(Vector3(0.05, 0.76, 0.75), Vector3(x, 0.38, -0.45), wood)
	_box(Vector3(0.08, 0.22, 0.08), Vector3(0, 0.88, -0.62), _mat(Color(0.08, 0.08, 0.09), 0.3))   # monitor arm
	_box(Vector3(0.3, 0.02, 0.18), Vector3(0, 0.79, -0.62), _mat(Color(0.08, 0.08, 0.09), 0.3))
	_box(Vector3(0.46, 0.025, 0.15), Vector3(0, 0.79, -0.2), _mat(Color(0.12, 0.13, 0.15), 0.4))   # keyboard
	_box(Vector3(0.44, 0.004, 0.13), Vector3(0, 0.805, -0.2), _mat(Color(0.25, 0.82, 0.79), 0.4, 0.8))
	var pad := Node3D.new()                                                                  # gamepad (simple shapes)
	pad.position = Vector3(0.5, 0.8, -0.25)
	pad.rotation.y = -0.4
	add_child(pad)
	var dark := _mat(Color(0.07, 0.07, 0.08), 0.35)
	_box(Vector3(0.16, 0.035, 0.07), Vector3.ZERO, dark, pad)
	for sx in [-0.07, 0.07]:
		var grip := _box(Vector3(0.06, 0.035, 0.08), Vector3(sx, -0.005, 0.035), dark, pad)
		grip.rotation.y = sx * 4
	_box(Vector3(0.012, 0.01, 0.012), Vector3(0.045, 0.022, -0.005), _mat(IdeTheme.GOLD, 0.4, 1.5), pad)
	_box(Vector3(0.6, 0.02, 0.35), Vector3(0.55, 0.785, -0.25), _mat(Color(0.05, 0.05, 0.06), 0.9))  # desk mat
	var key := OmniLight3D.new()
	key.position = Vector3(-0.8, 2.0, 0.6)
	key.light_color = Color(1.0, 0.82, 0.6)
	key.light_energy = 1.4
	key.omni_range = 5
	add_child(key)
	var rim := OmniLight3D.new()
	rim.position = Vector3(0.9, 1.4, -1.2)
	rim.light_color = IdeTheme.TEAL
	rim.light_energy = 1.2
	rim.omni_range = 3
	add_child(rim)
	var vr_light := OmniLight3D.new()
	vr_light.position = Vector3(6, 2.5, 0.5)
	vr_light.light_energy = 0.8
	add_child(vr_light)


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	if event.keycode == KEY_E and not ide.desk.is_open:
		_sit()
	elif event.keycode == KEY_TAB and not ide.desk.is_open:
		if vr_cam.current:
			cam.current = true
		else:
			vr_cam.current = true


func _sit() -> void:
	cam.global_transform = ide.desk.view_transform(0.62)
	ide.desk.open(cam)


func _on_closed() -> void:
	cam.global_transform = _walk_xf


func _shots(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var core := ide.core
	core.execute("open_file", {"path": "/home/jules/last_bus.harbor"})
	core.execute("run", {}, "kbm")
	core.run_to_end()
	core.execute("set_cursor", {"line": 4, "col": 4}, "kbm")
	core.execute("insert_text", {"text": "# agent: count every stop once\n    "}, "api", "gamer-grok")
	var out := {}
	await _wait(8)
	out["desk"] = await _snap(dir, "ide_desk_monitor")
	_sit()
	await _wait(4)
	out["desk_seated"] = await _snap(dir, "ide_desk_seated")
	# lab mode: the story lab opens inside the IDE, brief + terminal pane on the right
	ide.core.execute("terminal", {"command": "lab"}, "kbm")
	ide.core.execute("terminal", {"command": "mail"}, "kbm")
	ide.core.execute("terminal", {"command": "hint"}, "kbm")
	ide.core.execute("lab_language", {"language": "harbor"}, "kbm")
	ide.core.execute("lab_submit", {}, "kbm")
	await _wait(6)
	ide.desk.set_fullscreen(true)
	await _wait(4)
	out["lab_mode"] = await _snap(dir, "ide_lab_mode")
	ide.core.execute("lab_close", {}, "kbm")
	ide.desk.set_fullscreen(true)
	await _wait(4)
	out["fullscreen"] = await _snap(dir, "ide_fullscreen")
	ide.desk.set_fullscreen(false)
	ide.desk.close()
	vr_cam.current = true
	core.execute("insert_text", {"text": "x"}, "vr")
	await _wait(8)
	out["vr"] = await _snap(dir, "ide_vr_panels")
	print("IDE_SHOTS ", JSON.stringify(out))
	get_tree().quit(0)


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw


func _snap(dir: String, n: String) -> Dictionary:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var p := dir.path_join(n + ".png")
	img.save_png(p)
	return {"path": p, "size": [img.get_width(), img.get_height()]}


# ---------------- transition contact sheet frames (--transition-shots=DIR) ----------------
func _person(parent: Node3D, col: Color) -> Node3D:
	var n := Node3D.new()
	parent.add_child(n)
	var body := _box(Vector3(0.42, 0.62, 0.26), Vector3(0, 1.02, 0), _mat(col), n)
	body.name = "Body"
	var legs := _box(Vector3(0.4, 0.8, 0.24), Vector3(0, 0.4, 0), _mat(col.darkened(0.35)), n)
	legs.name = "Legs"
	var head := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 0.12
	sph.height = 0.24
	head.mesh = sph
	head.material_override = _mat(Color(0.85, 0.68, 0.55))
	head.position = Vector3(0, 1.46, 0)
	n.add_child(head)
	return n


func _pose(n: Node3D, sit: bool) -> void:
	var body: Node3D = n.get_node("Body")
	var legs: Node3D = n.get_node("Legs")
	var head: Node3D = n.get_child(2)
	if sit:
		body.position.y = 0.78
		legs.scale = Vector3(1, 0.55, 1)
		legs.position = Vector3(0, 0.22, -0.1)
		head.position.y = 1.2
	else:
		body.position.y = 1.02
		legs.scale = Vector3.ONE
		legs.position = Vector3(0, 0.4, 0)
		head.position.y = 1.46


func _hud() -> Label:
	var layer := CanvasLayer.new()
	layer.layer = 95
	add_child(layer)
	var l := Label.new()
	l.position = Vector2(16, 12)
	l.add_theme_font_size_override("font_size", 22)
	l.add_theme_color_override("font_color", IdeTheme.GOLD)
	layer.add_child(l)
	return l


func _transition_shots(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var desk := ide.desk
	var tr := desk.enable_transition()
	var hud := _hud()
	var player := _person(self, Color(0.2, 0.45, 0.7))
	player.position = Vector3(0.0, 0, 0.62)
	player.visible = false
	var agent := _person(self, Color(0.75, 0.35, 0.2))
	agent.visible = false
	tr.sit_pose_requested.connect(func(a, _s): _pose(agent if a != "player" else player, true))
	tr.stand_pose_requested.connect(func(a, _s): _pose(agent if a != "player" else player, false))
	var walk := cam.global_transform
	var side := Transform3D(Basis.looking_at(Vector3(-0.9, -0.45, -1.3), Vector3.UP), Vector3(2.1, 1.75, 1.9))
	var out := {}
	var order: Array = []
	var snap_as := func(key: String, label: String) -> void:
		hud.text = label + "   [" + tr.state + (" / " + tr.phase if tr.phase not in ["", "focused"] else "") + "]"
		await get_tree().process_frame
		out[key] = await _snap(dir, "ide_transition_" + key)
		out[key]["label"] = hud.text
		order.append(key)
	desk.update_proximity(Vector3(0.3, 0, 1.0))
	await _wait(3)
	await snap_as.call("1_approach", "1 APPROACH: walk up, prompt shows")
	desk.request_use(cam)
	await get_tree().create_timer(0.3).timeout
	await snap_as.call("2_sitting", "2 SITTING: sit pose + camera lerp to seated view")
	await get_tree().create_timer(0.45).timeout
	await snap_as.call("3_dolly", "3 SITTING: dolly in to the screen")
	await get_tree().create_timer(0.4).timeout
	await snap_as.call("4_focused", "4 FOCUSED: diegetic on the monitor")
	desk.interrupt("npc_approaching")
	await get_tree().create_timer(0.45).timeout
	tr.move_camera = false
	cam.global_transform = side
	player.visible = true
	_pose(player, true)
	await snap_as.call("5_glance", "5 SEATED_GLANCE: interrupt, camera pulls back")
	tr.move_camera = true
	player.visible = false
	desk.resume()
	await get_tree().create_timer(0.45).timeout
	await snap_as.call("6_resumed", "6 FOCUSED again after resume")
	desk.request_exit()
	await get_tree().create_timer(0.65).timeout
	tr.move_camera = false
	cam.global_transform = side
	player.visible = true
	await snap_as.call("7_standing", "7 STANDING: exit dolly, stand pose")
	tr.move_camera = true
	await get_tree().create_timer(0.8).timeout
	player.visible = false
	cam.global_transform = walk
	await snap_as.call("8_back", "8 back in the world")
	agent.visible = true
	agent.position = Vector3(0.0, 0, 0.55)
	cam.global_transform = side
	var sp: Dictionary = ide.presence.presence_call("spawn_character", {"name": "Rook"}, "demo-agent")
	var sid := str(sp["session"])
	ide.presence.presence_call("sit", {"session": sid, "station": desk.station_id}, "demo-agent")
	await get_tree().create_timer(0.4).timeout
	await snap_as.call("9_agent_sitting", "9 AGENT sits (API): SITTING seen by others")
	await get_tree().create_timer(0.9).timeout
	await snap_as.call("10_agent_focused", "10 AGENT FOCUSED at the PC")
	ide.presence.presence_call("stand", {"session": sid}, "demo-agent")
	await get_tree().create_timer(0.45).timeout
	await snap_as.call("11_agent_standing", "11 AGENT stands (API): STANDING")
	await get_tree().create_timer(0.9).timeout
	agent.position = Vector3(0.0, 0, 0.55)
	ide.presence.presence_call("sit", {"session": sid, "station": desk.station_id}, "demo-agent")
	await get_tree().create_timer(1.3).timeout
	desk.update_proximity(Vector3(0.3, 0, 1.0))
	var refused := desk.request_use(cam)
	await snap_as.call("12_refused", "12 seat taken by agent: player %s" % ("accepted" if refused else "refused"))
	out["_order"] = order
	print("IDE_TRANSITION_SHOTS ", JSON.stringify(out))
	get_tree().quit(0)
