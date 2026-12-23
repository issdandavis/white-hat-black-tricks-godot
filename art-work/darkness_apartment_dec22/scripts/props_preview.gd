extends Node3D
## Standalone preview of the photo-referenced props (scripts/props_refs.gd).
## Does not load apartment.gd. Run:
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 res://scenes/props_preview.tscn -- --shots
## With --shots it saves PNGs to res://shots/props_refs/ and quits.

const P := preload("res://scripts/props_refs.gd")

var cam: Camera3D
var out_dir := "res://shots/props_refs"

func _ready() -> void:
	_environment()
	_room()
	_props()
	cam = Camera3D.new()
	cam.fov = 50
	add_child(cam)
	cam.current = true
	if "--shots" in OS.get_cmdline_user_args():
		_run_shots()
	else:
		_view(Vector3(0.0, 2.4, -7.2), Vector3(0, 0.9, 0.5))

func _environment() -> void:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.05, 0.045, 0.05)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.55, 0.48, 0.42)
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.glow_enabled = true
	e.glow_intensity = 0.3
	e.ssao_enabled = true
	e.ssao_radius = 0.4
	e.ssao_intensity = 1.4
	we.environment = e
	add_child(we)
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-48, 150, 0)
	sun.light_color = Color(1.0, 0.90, 0.78)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	var fill := OmniLight3D.new()
	add_child(fill)
	fill.position = Vector3(-2.5, 2.4, -3.0)
	fill.light_color = Color(1.0, 0.82, 0.62)
	fill.light_energy = 1.4
	fill.omni_range = 9.0
	var fill2 := OmniLight3D.new()
	add_child(fill2)
	fill2.position = Vector3(3.5, 2.4, -3.0)
	fill2.light_color = Color(1.0, 0.86, 0.70)
	fill2.light_energy = 1.4
	fill2.omni_range = 9.0

func _room() -> void:
	# toned down: the old (0.9, 0.75, 0.6) tint gave a strong orange grain
	var floor_mat := P.wood(Color(0.50, 0.45, 0.40), 0.6)
	P.box(self, "Floor", Vector3(0, -0.05, 0), Vector3(20, 0.1, 12), floor_mat)
	P.box(self, "Wall", Vector3(0, 1.6, 2.2), Vector3(16, 3.2, 0.1), P.mat(Color(0.50, 0.44, 0.38), 0.8))

func _props() -> void:
	# back row against the wall (wall at z = 2.15)
	var shelf := P.bookshelf(self, Vector3(-5.6, 0, 1.95))
	shelf.rotation_degrees.y = 180
	var couch := P.couch(self, Vector3(-3.0, 0, 1.25))
	couch.rotation_degrees.y = 180
	P.table_lamp(self, Vector3(-4.75, 0.0, 1.55))
	P.floor_lamp(self, Vector3(-1.25, 0, 1.6))
	var tv := P.crt_tv(null, Vector3.ZERO)
	var stand := P.tv_stand(self, Vector3(0.6, 0, 1.8))
	stand.add_child(tv)
	tv.position = Vector3(0, 0.53, 0.0)
	var kitchen := P.kitchen_run(self, Vector3(4.2, 0, 1.82), 3.6)
	# front row
	var fr_open := P.fridge(self, Vector3(-6.9, 0, -0.6), 110.0)
	fr_open.rotation_degrees.y = 0
	var light := OmniLight3D.new()
	fr_open.add_child(light)
	light.position = Vector3(0, 1.6, -0.25)
	light.light_color = Color(0.85, 0.92, 1.0)
	light.light_energy = 1.6
	light.omni_range = 2.2
	var fr_closed := P.fridge(self, Vector3(5.6, 0, -0.9), 0.0)
	fr_closed.rotation_degrees.y = -20
	# table with food
	var table := Node3D.new()
	table.name = "FoodTable"
	add_child(table)
	table.position = Vector3(-3.3, 0, -0.9)
	P.box(table, "Top", Vector3(0, 0.74, 0), Vector3(2.6, 0.04, 1.0), P.wood(Color(0.8, 0.62, 0.45), 0.5))
	for x in [-1.2, 1.2]:
		for z in [-0.4, 0.4]:
			P.box(table, "Leg", Vector3(x, 0.36, z), Vector3(0.06, 0.72, 0.06), P.wood(Color(0.7, 0.52, 0.38)))
	var board := P.cutting_board(table, Vector3(-0.55, 0.76, 0.0))
	P.sandwich(table, Vector3(-0.55, 0.784, 0.0), 4)
	P.bread_loaf(table, Vector3(0.15, 0.76, 0.12))
	for i in 4:
		P.beer_bottle(table, Vector3(0.55 + i * 0.13, 0.76, -0.15 + (i % 2) * 0.22), i % 3)
	# sandwich build steps on a second board
	var b2 := P.cutting_board(self, Vector3(-0.4, 0.0, -1.0), 1.3, 0.42)
	for i in 4:
		P.sandwich(b2, Vector3(-0.48 + i * 0.32, 0.024, 0.0), i + 1)

func _view(from: Vector3, at: Vector3) -> void:
	cam.global_position = from
	cam.look_at(at, Vector3.UP)

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _snap(name: String) -> void:
	await _frames(12)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))
	img.save_png(out_dir.path_join(name + ".png"))
	print("saved ", name)

func _run_shots() -> void:
	await _frames(30)
	_view(Vector3(0.0, 2.6, -6.4), Vector3(-0.2, 0.9, 0.6))
	await _snap("00_overview")
	_view(Vector3(-7.25, 1.25, -2.35), Vector3(-7.0, 0.95, -0.6))
	await _snap("01_fridge_open")
	_view(Vector3(5.3, 1.25, -3.1), Vector3(5.6, 0.95, -0.9))
	await _snap("02_fridge_closed")
	_view(Vector3(-2.35, 1.0, -1.75), Vector3(-2.45, 0.86, -0.9))
	await _snap("03_beer_bottles")
	_view(Vector3(-3.85, 1.05, -1.75), Vector3(-3.75, 0.8, -0.9))
	await _snap("04_sandwich_board_loaf")
	_view(Vector3(-0.4, 0.42, -2.05), Vector3(-0.4, 0.04, -1.0))
	await _snap("05_sandwich_steps")
	_view(Vector3(-3.75, 0.93, -1.28), Vector3(-3.85, 0.81, -0.9))
	await _snap("04b_sandwich_close_side")
	_view(Vector3(4.2, 1.6, -1.9), Vector3(4.2, 1.2, 1.8))
	await _snap("06_kitchen_run")
	_view(Vector3(0.6, 1.35, -0.6), Vector3(0.6, 1.0, 1.8))
	await _snap("07_crt_tv")
	_view(Vector3(-3.0, 1.3, -1.6), Vector3(-3.0, 0.55, 1.25))
	await _snap("08_couch_lamps")
	_view(Vector3(-5.6, 1.3, -0.4), Vector3(-5.6, 1.0, 1.95))
	await _snap("09_bookshelf")
	print("PROPS PREVIEW DONE")
	get_tree().quit()
