extends SceneTree
## Dec 12: greybox stills of the skatepark -> renders/skatepark/*.png (rendered run, needs a display / xvfb).
##   xvfb-run -a godot --path . --fixed-fps 60 -s res://tools/skatepark_stills.gd
var world: Node3D
var pl
var cam: Camera3D

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func shot(name: String, from: Vector3, at: Vector3) -> void:
	cam.global_position = from
	cam.look_at(at, Vector3.UP)
	cam.make_current()
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var dir := ProjectSettings.globalize_path("res://renders/skatepark")
	DirAccess.make_dir_recursive_absolute(dir)
	img.save_png(dir + "/" + name + ".png")
	print("STILL ", name, " ", img.get_size())

func place(pos: Vector3, hd: float, spd: float) -> void:
	pl._end_grind("reset")
	pl.bail_t = 0.0
	if pl.board_state == "ground":
		pl.pick_up_board()
	pl.global_position = pos
	pl.velocity = Vector3.ZERO
	pl.model.rotation = Vector3(0, hd, 0)
	if pl.board_state != "ride":
		pl.board_action()
	pl.heading = hd
	pl.speed = spd
	pl.velocity = Vector3(sin(hd), 0, cos(hd)) * spd
	await _frames(2)
	pl.heading = hd
	pl.speed = spd


func shot_player(name: String) -> void:
	pl.camera.make_current()
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var dir := ProjectSettings.globalize_path("res://renders/skatepark")
	DirAccess.make_dir_recursive_absolute(dir)
	img.save_png(dir + "/" + name + ".png")
	print("STILL ", name, " ", img.get_size())

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	get_root().size = Vector2i(1280, 720)
	world = Node3D.new()
	root.add_child(world)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var psm := ProceduralSkyMaterial.new()
	psm.sky_top_color = Color(0.35, 0.55, 0.85)
	psm.sky_horizon_color = Color(0.75, 0.85, 0.95)
	sky.sky_material = psm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	world.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	world.add_child(sun)
	var route := RouteNet.new()
	world.add_child(route)
	pl = load("res://scripts/player.gd").new()
	pl.position = Vector3(0, 0.1, 15.5)
	world.add_child(pl)
	pl.route = route
	var park := SkatePark.new()
	world.add_child(park)
	park.build(route, pl)
	cam = Camera3D.new()
	cam.fov = 60
	world.add_child(cam)
	await _frames(15)

	await place(Vector3(0, 0.05, 14.0), PI, 0.0)
	await _frames(5)
	# lip stall on the quarter pipe (external camera)
	Input.action_press("grab")
	await place(Vector3(0.0, 0.05, 3.0), PI, 8.2)
	for i in 260:
		await physics_frame
		if not pl.lip.is_empty():
			break
	await _frames(25)
	await shot("skatepark_08_lip_stall", pl.global_position + Vector3(5.5, 0.6, 4.0), pl.global_position + Vector3(0, -0.4, 0))
	Input.action_release("grab")
	await _frames(120)
	# the skate camera itself: in the bowl pit near the east wall
	await place(Vector3(-10.0, -1.95, -8.0), PI / 2, 6.4)
	for i in 200:
		await physics_frame
		if pl.global_position.y > -0.9 and pl.is_on_floor():
			break
	await _frames(6)
	await shot_player("skatepark_09_cam_bowl")
	# the skate camera in the air off the quarter pipe
	await place(Vector3(0.0, 0.05, 3.0), PI, 8.6)
	for i in 200:
		await physics_frame
		if not pl.is_on_floor() and pl.global_position.y > 2.85:
			break
	await _frames(8)
	await shot_player("skatepark_10_cam_air")
	# manual (flat lot) on the balance meter
	await place(Vector3(-12.0, 0.05, 6.5), PI / 2, 5.0)
	Input.action_press("manual")
	await _frames(50)
	await shot("skatepark_11_manual", pl.global_position + Vector3(0.5, 1.2, 4.0), pl.global_position + Vector3(0, 0.6, 0))
	Input.action_release("manual")
	quit()
