extends Node3D
## Staged "couch night" apartment inspired by the quiet couch scene in The Darkness (2007).
## Jules starts on the couch next to Mara with an original episode playing on the TV.
## He can stand up, walk to the kitchen, get a beer from the fridge, make a sandwich,
## and come back to the couch. Leaving is always the player's choice; nothing rushes him.
##
## Run normally to play. Add "-- --playthrough" to run the scripted verification loop,
## which saves frames to res://shots/.

const B := preload("res://scripts/builder.gd")
const PoserScript := preload("res://scripts/poser.gd")
const PlayerScript := preload("res://scripts/player.gd")

# ---- layout (meters). Living room x in [-4.5, 1.3]; kitchen x in [1.3, 6.2]; z in [-3.5, 3.5]
const SEAT_TOP := 0.47
const COUCH_Z := -2.15
const JULES_SEAT := Vector3(-0.45, 0, -2.05)
const MARA_SEAT := Vector3(-1.35, 0, -2.05)
const STAND_SPOT := Vector3(-0.45, 0, -1.05)
const FRIDGE_POS := Vector3(5.55, 0, -2.95)
const FRIDGE_STAND := Vector3(5.5, 0, -2.05)
const COUNTER_Z := 3.02          # counter front face
const BOARD_POS := Vector3(3.9, 0.93, 3.1)
const COUNTER_STAND := Vector3(3.9, 0, 2.35)

var player
var mara: Node3D
var mara_sk: Skeleton3D
var mara_poser
var mara_head_yaw := 0.0
var mara_head_target := 0.0
var mara_look_timer := 0.0

var fridge_pivot: Node3D
var fridge_open := 0.0
var fridge_is_open := false
var fridge_beer: Node3D
var fridge_light: OmniLight3D

var board_items := {}       # name -> Node3D on the cutting board
var sandwich_step := 0      # 0 nothing, 1 bread, 2 cheese, 3 lettuce, 4 top slice (done)
var sandwich_done_node: Node3D

var tv_viewport: SubViewport
var tv_light: OmniLight3D
var tv_time := 0.0

var hud_prompt: Label
var hud_objective: Label
var hud_subtitle: Label
var hud_state: Label
var fade: ColorRect
var subtitle_timer := 0.0

var sitting := true
var transitioning := false
var has_beer := false
var has_sandwich := false
var left_couch_once := false
var returned_with_food := false
var visit_count := 0
var log_lines: Array[String] = []
var shots_dir := "res://shots"
var seat_cam: Camera3D

# ---------------------------------------------------------------- setup

func _ready() -> void:
	_build_environment()
	_build_shell()
	_build_living_room()
	_build_kitchen()
	_build_tv()
	_build_mara()
	_build_player()
	_build_hud()
	seat_cam = Camera3D.new()
	seat_cam.fov = 58
	add_child(seat_cam)
	_sit_player_now()
	var args := OS.get_cmdline_user_args()
	if "--shot" in args or "--playthrough" in args:
		_run_playthrough()

func _build_environment() -> void:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.01, 0.012, 0.02)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.36, 0.3, 0.26)
	e.ambient_light_energy = 0.35
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.glow_enabled = true
	e.glow_intensity = 0.35
	e.glow_bloom = 0.05
	e.ssao_enabled = true
	e.ssao_radius = 0.6
	e.ssao_intensity = 1.6
	e.ssil_enabled = true
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.05
	we.environment = e
	add_child(we)

func _build_shell() -> void:
	var floor_mat := B.tex_mat("wood_floor_worn", Color(0.85, 0.7, 0.55), 0.5)
	var wall_mat := B.tex_mat("white_plaster_02", Color(0.62, 0.55, 0.47), 0.6)
	var ceil_mat := B.mat(Color(0.45, 0.42, 0.38), 0.95)
	B.box(self, "Floor", Vector3(0.85, -0.05, 0), Vector3(10.9, 0.1, 7.2), floor_mat)
	B.box(self, "Ceiling", Vector3(0.85, 2.85, 0), Vector3(10.9, 0.1, 7.2), ceil_mat, false)
	B.box(self, "WallBack", Vector3(0.85, 1.4, -3.6), Vector3(10.9, 2.8, 0.2), wall_mat)
	B.box(self, "WallFront", Vector3(0.85, 1.4, 3.6), Vector3(10.9, 2.8, 0.2), wall_mat)
	B.box(self, "WallLeft", Vector3(-4.6, 1.4, 0), Vector3(0.2, 2.8, 7.2), wall_mat)
	B.box(self, "WallRight", Vector3(6.3, 1.4, 0), Vector3(0.2, 2.8, 7.2), wall_mat)
	# baseboards
	var bb := B.mat(Color(0.25, 0.18, 0.12), 0.6)
	B.box(self, "BaseBack", Vector3(0.85, 0.06, -3.48), Vector3(10.9, 0.12, 0.03), bb, false)
	B.box(self, "BaseFront", Vector3(0.85, 0.06, 3.48), Vector3(10.9, 0.12, 0.03), bb, false)
	# partial divider between living room and kitchen: a half wall with a wide opening
	B.box(self, "DividerLow", Vector3(1.3, 0.5, -2.55), Vector3(0.25, 1.0, 1.9), wall_mat)
	B.box(self, "DividerTop", Vector3(1.3, 2.55, 0.2), Vector3(0.25, 0.5, 6.6), wall_mat, false)
	B.box(self, "DividerPost", Vector3(1.3, 1.15, -1.6), Vector3(0.25, 2.3, 0.18), B.mat(Color(0.3, 0.2, 0.13)), false)
	var counter_top := B.mat(Color(0.32, 0.22, 0.15), 0.5)
	B.box(self, "DividerCap", Vector3(1.3, 1.02, -2.55), Vector3(0.34, 0.04, 1.95), counter_top, false)
	# window on the left wall with night city glow and rain streaks
	var glass := B.mat(Color(0.08, 0.1, 0.18), 0.1)
	glass.emission_enabled = true
	glass.emission = Color(0.18, 0.24, 0.42)
	glass.emission_energy_multiplier = 0.8
	B.box(self, "Window", Vector3(-4.48, 1.65, 0.6), Vector3(0.04, 1.5, 2.2), glass, false)
	var frame := B.mat(Color(0.22, 0.16, 0.11), 0.6)
	B.box(self, "WinFrameT", Vector3(-4.46, 2.42, 0.6), Vector3(0.08, 0.07, 2.34), frame, false)
	B.box(self, "WinFrameB", Vector3(-4.46, 0.88, 0.6), Vector3(0.1, 0.07, 2.34), frame, false)
	B.box(self, "WinFrameL", Vector3(-4.46, 1.65, -0.55), Vector3(0.08, 1.6, 0.07), frame, false)
	B.box(self, "WinFrameR", Vector3(-4.46, 1.65, 1.75), Vector3(0.08, 1.6, 0.07), frame, false)
	B.box(self, "WinMull", Vector3(-4.45, 1.65, 0.6), Vector3(0.05, 1.5, 0.05), frame, false)
	# distant lit windows outside
	for i in 9:
		var wl := B.mat(Color(1.0, 0.8, 0.5))
		wl.emission_enabled = true
		wl.emission = Color(1.0, 0.75, 0.4)
		wl.emission_energy_multiplier = 1.4 if i % 3 != 0 else 0.5
		B.box(self, "OutsideLight%d" % i, Vector3(-4.47, 1.25 + fmod(i * 0.37, 0.9), -0.35 + i * 0.23), Vector3(0.01, 0.08, 0.07), wl, false)
	var moon := B.omni(self, Vector3(-3.9, 1.8, 0.6), Color(0.45, 0.55, 0.85), 0.5, 4.0, false)

func _lamp(pos: Vector3, shade_color: Color, energy := 2.2, floor_lamp := false) -> void:
	var metal := B.mat(Color(0.25, 0.2, 0.15), 0.4, 0.6)
	if floor_lamp:
		B.cyl(self, "LampBase", pos + Vector3(0, 0.02, 0), 0.18, 0.2, 0.04, metal)
		B.cyl(self, "LampPole", pos + Vector3(0, 0.75, 0), 0.018, 0.018, 1.5, metal)
		var shade := B.cyl(self, "LampShade", pos + Vector3(0, 1.55, 0), 0.2, 0.28, 0.32, _shade_mat(shade_color), false)
		B.omni(self, pos + Vector3(0, 1.5, 0), Color(1.0, 0.78, 0.5), energy, 6.5)
	else:
		B.cyl(self, "LampBase", pos + Vector3(0, 0.16, 0), 0.07, 0.1, 0.32, metal)
		B.cyl(self, "LampShade", pos + Vector3(0, 0.42, 0), 0.13, 0.19, 0.22, _shade_mat(shade_color), false)
		B.omni(self, pos + Vector3(0, 0.42, 0), Color(1.0, 0.76, 0.48), energy, 5.0)

func _shade_mat(c: Color) -> StandardMaterial3D:
	var m := B.mat(c, 0.9)
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 0.9
	return m

func _build_living_room() -> void:
	var fabric := B.mat(Color(0.36, 0.2, 0.14), 0.95)       # worn rust-brown couch
	var fabric_dark := B.mat(Color(0.28, 0.15, 0.11), 0.95)
	var wood := B.mat(Color(0.3, 0.19, 0.11), 0.55)
	# couch: seat base, cushions, back, arms
	B.box(self, "CouchBase", Vector3(-0.9, 0.2, COUCH_Z), Vector3(2.3, 0.4, 0.95), fabric_dark)
	B.box(self, "CouchCushionL", Vector3(-1.42, 0.43, COUCH_Z + 0.03), Vector3(1.0, 0.08, 0.86), fabric, false)
	B.box(self, "CouchCushionR", Vector3(-0.38, 0.43, COUCH_Z + 0.03), Vector3(1.0, 0.08, 0.86), fabric, false)
	var back := B.box(self, "CouchBack", Vector3(-0.9, 0.72, COUCH_Z - 0.4), Vector3(2.3, 0.75, 0.22), fabric_dark)
	back.rotation_degrees.x = -6
	B.box(self, "CouchArmL", Vector3(-2.12, 0.42, COUCH_Z), Vector3(0.2, 0.62, 0.98), fabric_dark)
	B.box(self, "CouchArmR", Vector3(0.32, 0.42, COUCH_Z), Vector3(0.2, 0.62, 0.98), fabric_dark)
	for x in [-1.95, 0.15]:
		for z in [COUCH_Z - 0.38, COUCH_Z + 0.38]:
			B.box(self, "CouchFoot", Vector3(x, 0.04, z), Vector3(0.07, 0.08, 0.07), wood, false)
	# throw pillow and blanket
	var pillow := B.box(self, "Pillow", Vector3(-1.9, 0.66, COUCH_Z - 0.18), Vector3(0.36, 0.36, 0.14), B.mat(Color(0.55, 0.45, 0.25), 0.9), false)
	pillow.rotation_degrees = Vector3(-12, 10, 8)
	B.box(self, "Blanket", Vector3(0.2, 0.49, COUCH_Z + 0.05), Vector3(0.32, 0.05, 0.8), B.mat(Color(0.3, 0.36, 0.32), 1.0), false)
	B.box(self, "BlanketHang", Vector3(0.38, 0.32, COUCH_Z + 0.05), Vector3(0.04, 0.34, 0.8), B.mat(Color(0.3, 0.36, 0.32), 1.0), false)
	# rug
	var rug := B.tex_mat("dirty_carpet", Color(0.75, 0.45, 0.38), 0.8)
	B.box(self, "Rug", Vector3(-1.1, 0.006, -0.35), Vector3(3.4, 0.012, 2.6), rug, false)
	# coffee table with clutter
	B.box(self, "CoffeeTable", Vector3(-0.9, 0.4, -0.55), Vector3(1.3, 0.05, 0.65), wood)
	for x in [-1.45, -0.35]:
		for z in [-0.8, -0.3]:
			B.box(self, "CTLeg", Vector3(x, 0.19, z), Vector3(0.05, 0.38, 0.05), wood, false)
	B.box(self, "Magazine", Vector3(-1.2, 0.432, -0.5), Vector3(0.28, 0.012, 0.36), B.mat(Color(0.7, 0.62, 0.5)), false).rotation_degrees.y = 14
	B.box(self, "Magazine2", Vector3(-1.15, 0.444, -0.52), Vector3(0.27, 0.012, 0.35), B.mat(Color(0.35, 0.45, 0.55)), false).rotation_degrees.y = -8
	B.cyl(self, "Mug", Vector3(-0.55, 0.475, -0.62), 0.045, 0.04, 0.1, B.mat(Color(0.75, 0.72, 0.66), 0.4))
	B.box(self, "Remote", Vector3(-0.7, 0.435, -0.38), Vector3(0.05, 0.018, 0.18), B.mat(Color(0.08, 0.08, 0.09), 0.4), false).rotation_degrees.y = 30
	B.cyl(self, "TakeoutBox", Vector3(-0.35, 0.47, -0.7), 0.07, 0.06, 0.09, B.mat(Color(0.9, 0.88, 0.82)), false)
	# side tables and lamps
	B.box(self, "SideTableL", Vector3(-2.6, 0.28, COUCH_Z - 0.05), Vector3(0.55, 0.56, 0.55), wood)
	_lamp(Vector3(-2.6, 0.56, COUCH_Z - 0.05), Color(0.95, 0.78, 0.5), 2.0)
	B.cyl(self, "Ashtrayish", Vector3(-2.48, 0.575, COUCH_Z + 0.12), 0.06, 0.06, 0.03, B.mat(Color(0.3, 0.35, 0.3), 0.3), false)
	_lamp(Vector3(-3.9, 0.0, -3.0), Color(0.9, 0.7, 0.45), 2.4, true)
	# bookshelf on back wall, left
	var shelf := B.mat(Color(0.27, 0.17, 0.1), 0.6)
	B.box(self, "Bookshelf", Vector3(-3.75, 1.0, -3.25), Vector3(1.0, 2.0, 0.35), shelf)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for row in 4:
		var y := 0.25 + row * 0.48
		B.box(self, "ShelfBoard", Vector3(-3.75, y - 0.02, -3.1), Vector3(0.94, 0.03, 0.32), shelf.duplicate(), false)
		var x := -4.18
		while x < -3.32:
			var w := rng.randf_range(0.03, 0.06)
			var h := rng.randf_range(0.22, 0.34)
			var col := Color.from_hsv(rng.randf(), rng.randf_range(0.25, 0.6), rng.randf_range(0.3, 0.7))
			var bk := B.box(self, "Book", Vector3(x + w * 0.5, y + h * 0.5, -3.12), Vector3(w, h, 0.22), B.mat(col, 0.8), false)
			if rng.randf() < 0.15:
				bk.rotation_degrees.z = 12
			x += w + 0.006
	# framed pictures on back wall
	for i in 3:
		var fr := B.box(self, "Frame", Vector3(-2.6 + i * 0.55, 1.9, -3.47), Vector3(0.42, 0.52, 0.03), B.mat(Color(0.15, 0.1, 0.07)), false)
		B.box(self, "Picture", Vector3(-2.6 + i * 0.55, 1.9, -3.45), Vector3(0.34, 0.44, 0.01), B.mat(Color(0.45 + 0.1 * i, 0.4, 0.35 - 0.05 * i)), false)
	# radiator under window
	var rad := B.mat(Color(0.7, 0.68, 0.62), 0.5, 0.3)
	B.box(self, "Radiator", Vector3(-4.3, 0.38, 0.6), Vector3(0.18, 0.6, 1.4), rad)
	# plant
	B.cyl(self, "PlantPot", Vector3(-4.05, 0.18, 2.9), 0.17, 0.13, 0.36, B.mat(Color(0.5, 0.3, 0.2)), true)
	for i in 7:
		var leaf := B.sphere(self, "Leaf", Vector3(-4.05 + sin(i * 1.7) * 0.18, 0.65 + (i % 3) * 0.18, 2.9 + cos(i * 1.7) * 0.18), 0.16, B.mat(Color(0.18, 0.34, 0.16), 0.8), Vector3(1.0, 0.35, 0.6))
		leaf.rotation_degrees = Vector3(rng.randf_range(-30, 30), i * 50.0, rng.randf_range(-25, 25))
	# front door on left part of front wall? keep simple: a door on the left wall near front
	B.box(self, "FrontDoor", Vector3(-4.47, 1.05, -2.6), Vector3(0.06, 2.1, 0.95), B.mat(Color(0.28, 0.2, 0.14), 0.6), false)

func _build_kitchen() -> void:
	var cabinet := B.mat(Color(0.62, 0.6, 0.5), 0.6)
	var cab_dark := B.mat(Color(0.5, 0.48, 0.4), 0.6)
	var top := B.mat(Color(0.72, 0.7, 0.64), 0.35)
	var tile := B.tex_mat("rectangular_parquet", Color(0.9, 0.9, 0.85), 1.2)
	# linoleum patch in kitchen
	B.box(self, "KitchenFloor", Vector3(3.75, 0.003, 0), Vector3(4.9, 0.006, 6.9), B.tex_mat("dirty_carpet", Color(0.8, 0.78, 0.65), 1.5), false)
	# back counter along +z wall (front side)
	B.box(self, "CounterFront", Vector3(3.75, 0.44, 3.18), Vector3(4.6, 0.88, 0.64), cabinet)
	B.box(self, "CounterFrontTop", Vector3(3.75, 0.905, 3.18), Vector3(4.7, 0.05, 0.7), top, false)
	for i in 5:
		B.box(self, "CabDoor", Vector3(1.9 + i * 0.9, 0.46, 2.85), Vector3(0.82, 0.7, 0.02), cab_dark, false)
		B.box(self, "CabHandle", Vector3(1.9 + i * 0.9, 0.72, 2.83), Vector3(0.14, 0.02, 0.02), B.mat(Color(0.6, 0.6, 0.6), 0.3, 0.8), false)
	# backsplash
	B.box(self, "Backsplash", Vector3(3.75, 1.2, 3.49), Vector3(4.6, 0.55, 0.01), tile, false)
	# upper cabinets
	B.box(self, "UpperCab", Vector3(2.6, 2.05, 3.3), Vector3(2.3, 0.75, 0.38), cabinet)
	B.box(self, "UpperCab2", Vector3(5.35, 2.05, 3.3), Vector3(1.3, 0.75, 0.38), cabinet)
	# sink
	var steel := B.mat(Color(0.65, 0.66, 0.68), 0.25, 0.9)
	B.box(self, "Sink", Vector3(2.3, 0.925, 3.2), Vector3(0.62, 0.02, 0.44), steel, false)
	B.cyl(self, "Faucet", Vector3(2.3, 1.08, 3.42), 0.015, 0.015, 0.3, steel)
	var spout := B.cyl(self, "Spout", Vector3(2.3, 1.22, 3.32), 0.012, 0.012, 0.2, steel)
	spout.rotation_degrees.x = 90
	# dishes drying
	for i in 3:
		var pl := B.cyl(self, "Plate", Vector3(1.7, 0.95 + i * 0.018, 3.15), 0.12, 0.11, 0.015, B.mat(Color(0.9, 0.9, 0.88), 0.3))
	B.cyl(self, "DishRack", Vector3(1.7, 0.935, 3.15), 0.16, 0.16, 0.01, steel)
	# stove on right wall
	B.box(self, "Stove", Vector3(5.85, 0.45, 1.3), Vector3(0.7, 0.9, 0.7), B.mat(Color(0.85, 0.84, 0.8), 0.4))
	for x in [5.72, 5.98]:
		for z in [1.15, 1.45]:
			B.cyl(self, "Burner", Vector3(x, 0.905, z), 0.09, 0.09, 0.01, B.mat(Color(0.08, 0.08, 0.08), 0.5), false)
	B.cyl(self, "Kettle", Vector3(5.72, 1.0, 1.15), 0.09, 0.1, 0.18, B.mat(Color(0.55, 0.12, 0.1), 0.35, 0.4))
	# fridge
	var fridge_mat := B.mat(Color(0.82, 0.83, 0.8), 0.35, 0.2)
	var fridge := Node3D.new()
	fridge.name = "Fridge"
	add_child(fridge)
	fridge.position = FRIDGE_POS
	fridge.rotation.y = PI   # door/front faces the room (+Z); was facing into the back wall
	# hollow body: the old single solid box filled the whole fridge, so an open door only showed its beige front face.
	# Front is local -Z. Walls, back, top and bottom leave the front open so the stocked interior is visible.
	var liner := B.mat(Color(0.9, 0.92, 0.95), 0.3)
	B.box(fridge, "FridgeBack", Vector3(0, 0.95, 0.335), Vector3(0.8, 1.9, 0.05), fridge_mat)
	B.box(fridge, "FridgeSideL", Vector3(-0.375, 0.95, 0.0), Vector3(0.05, 1.9, 0.72), fridge_mat)
	B.box(fridge, "FridgeSideR", Vector3(0.375, 0.95, 0.0), Vector3(0.05, 1.9, 0.72), fridge_mat)
	B.box(fridge, "FridgeTop", Vector3(0, 1.875, 0.0), Vector3(0.8, 0.05, 0.72), fridge_mat)
	B.box(fridge, "FridgeBottom", Vector3(0, 0.025, 0.0), Vector3(0.8, 0.05, 0.72), fridge_mat)
	# white liner on the inside faces
	B.box(fridge, "FridgeInside", Vector3(0, 0.95, 0.305), Vector3(0.7, 1.8, 0.01), liner, false)
	B.box(fridge, "FridgeLinerL", Vector3(-0.345, 0.95, -0.02), Vector3(0.01, 1.8, 0.64), liner, false)
	B.box(fridge, "FridgeLinerR", Vector3(0.345, 0.95, -0.02), Vector3(0.01, 1.8, 0.64), liner, false)
	B.box(fridge, "FridgeLinerTop", Vector3(0, 1.845, -0.02), Vector3(0.7, 0.01, 0.64), liner, false)
	B.box(fridge, "FridgeLinerBottom", Vector3(0, 0.055, -0.02), Vector3(0.7, 0.01, 0.64), liner, false)
	# dark rubber gasket around the front opening
	var gasket := B.mat(Color(0.18, 0.18, 0.18), 0.8)
	B.box(fridge, "GasketL", Vector3(-0.36, 0.95, -0.362), Vector3(0.035, 1.86, 0.006), gasket, false)
	B.box(fridge, "GasketR", Vector3(0.36, 0.95, -0.362), Vector3(0.035, 1.86, 0.006), gasket, false)
	B.box(fridge, "GasketT", Vector3(0, 1.865, -0.362), Vector3(0.76, 0.035, 0.006), gasket, false)
	B.box(fridge, "GasketB", Vector3(0, 0.035, -0.362), Vector3(0.76, 0.035, 0.006), gasket, false)
	for y in [0.55, 1.0, 1.45]:
		B.box(fridge, "FridgeShelf", Vector3(0, y, 0.0), Vector3(0.68, 0.02, 0.55), B.mat(Color(0.8, 0.85, 0.9, 0.8), 0.1), false)
	# food inside
	B.cyl(fridge, "Milk", Vector3(-0.22, 1.12, 0.05), 0.05, 0.055, 0.22, B.mat(Color(0.95, 0.95, 0.95)), false)
	B.box(fridge, "Leftovers", Vector3(0.2, 1.05, 0.1), Vector3(0.18, 0.08, 0.14), B.mat(Color(0.7, 0.3, 0.25)), false)
	B.sphere(fridge, "Orange", Vector3(0.05, 0.6, 0.12), 0.045, B.mat(Color(0.95, 0.55, 0.1)))
	# bottles on middle shelf
	for i in 3:
		_beer_bottle(fridge, Vector3(-0.2 + i * 0.15, 0.56 + 0.12, -0.08))
	fridge_beer = _beer_bottle(fridge, Vector3(0.25, 1.0 + 0.12, -0.1))
	# door hinged on the left (-x) front edge
	fridge_pivot = Node3D.new()
	fridge_pivot.name = "FridgeDoorPivot"
	fridge.add_child(fridge_pivot)
	fridge_pivot.position = Vector3(-0.4, 0, -0.36)
	B.box(fridge_pivot, "FridgeDoor", Vector3(0.4, 0.95, -0.04), Vector3(0.8, 1.9, 0.08), fridge_mat, false)
	B.box(fridge_pivot, "FridgeHandle", Vector3(0.7, 1.15, -0.11), Vector3(0.03, 0.5, 0.04), steel, false)
	B.box(fridge_pivot, "FreezerLine", Vector3(0.4, 1.55, -0.085), Vector3(0.78, 0.01, 0.005), B.mat(Color(0.4, 0.4, 0.4)), false)
	# magnets / note
	B.box(fridge_pivot, "Note", Vector3(0.35, 1.25, -0.083), Vector3(0.18, 0.22, 0.004), B.mat(Color(0.95, 0.92, 0.7)), false)
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.85, 1.9, 0.85)
	cs.shape = bs
	cs.position = Vector3(0, 0.95, -0.05)
	sb.add_child(cs)
	fridge.add_child(sb)
	fridge_light = B.omni(fridge, Vector3(0, 1.3, -0.25), Color(0.85, 0.92, 1.0), 0.0, 2.5, false)
	# cutting board and sandwich fixings on the counter
	B.box(self, "CuttingBoard", BOARD_POS + Vector3(0, 0.012, 0), Vector3(0.5, 0.024, 0.34), B.mat(Color(0.62, 0.45, 0.28), 0.7), false)
	var bread := B.mat(Color(0.85, 0.68, 0.42), 0.9)
	var bag := B.box(self, "BreadBag", Vector3(3.25, 0.99, 3.15), Vector3(0.34, 0.12, 0.2), B.mat(Color(0.8, 0.75, 0.6), 0.5), false)
	bag.rotation_degrees.y = 8
	var cheese := B.box(self, "CheesePack", Vector3(4.55, 0.95, 3.2), Vector3(0.2, 0.04, 0.16), B.mat(Color(0.95, 0.75, 0.2), 0.4), false)
	var lettuce := B.sphere(self, "LettuceHead", Vector3(4.9, 1.02, 3.2), 0.1, B.mat(Color(0.45, 0.65, 0.25), 0.8), Vector3(1, 0.8, 1))
	B.cyl(self, "Mustard", Vector3(4.55, 1.02, 2.95), 0.03, 0.035, 0.18, B.mat(Color(0.85, 0.65, 0.1), 0.3))
	var knife := B.box(self, "Knife", Vector3(4.15, 0.935, 2.92), Vector3(0.26, 0.006, 0.03), steel, false)
	knife.rotation_degrees.y = 20
	# kitchen table with two chairs
	B.box(self, "Table", Vector3(3.3, 0.74, 0.2), Vector3(1.1, 0.05, 0.8), B.mat(Color(0.55, 0.4, 0.25), 0.5))
	for x in [2.85, 3.75]:
		for z in [-0.1, 0.5]:
			B.box(self, "TableLeg", Vector3(x, 0.36, z), Vector3(0.05, 0.72, 0.05), B.mat(Color(0.45, 0.32, 0.2)), false)
	for z in [-0.55, 0.95]:
		B.box(self, "ChairSeat", Vector3(3.3, 0.45, z), Vector3(0.42, 0.04, 0.42), B.mat(Color(0.45, 0.32, 0.2)), true)
		var bz: float = z + (0.2 if z > 0.5 else -0.2)
		B.box(self, "ChairBack", Vector3(3.3, 0.72, bz), Vector3(0.42, 0.5, 0.04), B.mat(Color(0.45, 0.32, 0.2)), false)
		for x in [3.13, 3.47]:
			for zz in [z - 0.17, z + 0.17]:
				B.box(self, "ChairLeg", Vector3(x, 0.22, zz), Vector3(0.04, 0.44, 0.04), B.mat(Color(0.4, 0.28, 0.18)), false)
	B.cyl(self, "FruitBowl", Vector3(3.3, 0.79, 0.2), 0.14, 0.08, 0.07, B.mat(Color(0.3, 0.45, 0.5), 0.3))
	B.sphere(self, "Apple", Vector3(3.27, 0.85, 0.2), 0.045, B.mat(Color(0.7, 0.12, 0.1), 0.4))
	B.sphere(self, "Apple2", Vector3(3.36, 0.85, 0.25), 0.045, B.mat(Color(0.6, 0.65, 0.2), 0.4))
	B.box(self, "Newspaper", Vector3(3.05, 0.77, 0.05), Vector3(0.3, 0.01, 0.4), B.mat(Color(0.8, 0.78, 0.7)), false).rotation_degrees.y = -12
	# pendant light over kitchen
	# pendant hangs over the kitchen table, high enough that the third-person camera
	# behind Jules at the counter doesn't end up inside the shade
	B.cyl(self, "PendantCord", Vector3(3.3, 2.66, 0.2), 0.008, 0.008, 0.28, B.mat(Color(0.05, 0.05, 0.05)), false)
	var shade := B.cyl(self, "PendantShade", Vector3(3.3, 2.46, 0.2), 0.08, 0.24, 0.16, _shade_mat(Color(0.85, 0.8, 0.65)), false)
	B.omni(self, Vector3(3.3, 2.34, 0.2), Color(1.0, 0.85, 0.62), 2.2, 6.0)
	B.omni(self, Vector3(4.6, 2.0, 2.6), Color(1.0, 0.86, 0.66), 0.9, 4.0, false)
	# kitchen wall clock
	var clock := B.cyl(self, "Clock", Vector3(6.18, 2.1, -0.6), 0.16, 0.16, 0.03, B.mat(Color(0.9, 0.88, 0.8)), false)
	clock.rotation_degrees.z = 90

func _beer_bottle(parent: Node, pos: Vector3) -> Node3D:
	var n := Node3D.new()
	n.name = "BeerBottle"
	parent.add_child(n)
	n.position = pos
	var glass := B.mat(Color(0.35, 0.18, 0.05), 0.15, 0.1)
	B.cyl(n, "Body", Vector3(0, 0.0, 0), 0.032, 0.032, 0.17, glass)
	B.cyl(n, "Neck", Vector3(0, 0.115, 0), 0.013, 0.03, 0.07, glass)
	B.cyl(n, "Cap", Vector3(0, 0.155, 0), 0.014, 0.014, 0.012, B.mat(Color(0.75, 0.6, 0.2), 0.3, 0.8))
	B.cyl(n, "Label", Vector3(0, -0.01, 0), 0.033, 0.033, 0.08, B.mat(Color(0.85, 0.78, 0.55), 0.6))
	return n

func _bread_slice() -> Node3D:
	var n := Node3D.new()
	B.box(n, "Crust", Vector3(0, 0, 0), Vector3(0.13, 0.016, 0.13), B.mat(Color(0.62, 0.4, 0.2), 0.9), false)
	B.box(n, "Crumb", Vector3(0, 0.002, 0), Vector3(0.112, 0.017, 0.112), B.mat(Color(0.92, 0.84, 0.66), 0.95), false)
	return n

func _build_tv() -> void:
	# TV cabinet against the front wall (+z), screen faces the couch (-z)
	var wood := B.mat(Color(0.28, 0.18, 0.1), 0.55)
	B.box(self, "TVStand", Vector3(-0.9, 0.26, 3.15), Vector3(1.6, 0.52, 0.5), wood)
	B.box(self, "VHS", Vector3(-1.35, 0.3, 2.88), Vector3(0.2, 0.04, 0.12), B.mat(Color(0.08, 0.08, 0.08)), false)
	var plastic := B.mat(Color(0.07, 0.07, 0.075), 0.45)
	B.box(self, "TVBody", Vector3(-0.9, 0.88, 3.12), Vector3(1.05, 0.72, 0.5), plastic)
	B.box(self, "TVFoot", Vector3(-0.9, 0.53, 3.12), Vector3(0.5, 0.03, 0.3), plastic, false)
	tv_viewport = SubViewport.new()
	tv_viewport.size = Vector2i(512, 384)
	tv_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tv_viewport.disable_3d = true
	add_child(tv_viewport)
	var ep := Control.new()
	ep.set_script(load("res://scripts/tv_episode.gd"))
	tv_viewport.add_child(ep)
	var screen := MeshInstance3D.new()
	screen.name = "TVScreen"
	var qm := QuadMesh.new()
	qm.size = Vector2(0.88, 0.62)
	screen.mesh = qm
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_texture = tv_viewport.get_texture()
	sm.emission_enabled = true
	sm.emission_texture = tv_viewport.get_texture()
	sm.emission_energy_multiplier = 1.3
	screen.material_override = sm
	add_child(screen)
	screen.position = Vector3(-0.93, 0.89, 2.865)
	screen.rotation_degrees.y = 180
	# speaker grille and knobs
	B.box(self, "TVSpeaker", Vector3(-0.43, 0.89, 2.865), Vector3(0.08, 0.6, 0.005), B.mat(Color(0.15, 0.15, 0.15)), false)
	B.cyl(self, "TVKnob", Vector3(-0.43, 0.62, 2.86), 0.018, 0.018, 0.015, B.mat(Color(0.3, 0.3, 0.3)), false).rotation_degrees.x = 90
	tv_light = OmniLight3D.new()
	add_child(tv_light)
	tv_light.position = Vector3(-0.9, 0.95, 2.4)
	tv_light.light_color = Color(0.7, 0.8, 1.0)
	tv_light.light_energy = 1.2
	tv_light.omni_range = 5.0
	tv_light.shadow_enabled = false

# ---------------------------------------------------------------- characters

func _hide_extras(model: Node3D) -> void:
	for m in model.find_children("*", "MeshInstance3D", true, false):
		var n := String(m.name)
		if n.begins_with("Jules_Backpack") or n.begins_with("Jules_Strap") or n.begins_with("Mara_Apron"):
			m.visible = false

func _build_mara() -> void:
	mara = load("res://assets/characters/mara/mara.glb").instantiate()
	add_child(mara)
	_hide_extras(mara)
	mara_sk = mara.find_children("*", "Skeleton3D", true, false)[0]
	var ap: AnimationPlayer = mara.find_children("*", "AnimationPlayer", true, false)[0]
	ap.active = false
	mara_poser = PoserScript.new(mara_sk)
	mara.position = MARA_SEAT
	_apply_sit_pose(mara_poser, "relaxed")
	# collider so Jules doesn't walk through her
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.55, 1.2, 0.6)
	cs.shape = bs
	cs.position = MARA_SEAT + Vector3(0, 0.6, 0)
	sb.add_child(cs)
	add_child(sb)

func _build_player() -> void:
	player = PlayerScript.new()
	player.name = "Jules"
	add_child(player)
	player.setup()
	_hide_extras(player.model)
	player.interact_pressed.connect(_on_interact)

## Seated pose. style "relaxed" = hands on lap; "bottle" = right hand holds a bottle up a bit.
func _apply_sit_pose(p, style := "relaxed") -> void:
	p.reset()
	var pel: Vector3 = p.pos("pelvis")
	p.move(p.idx("pelvis"), Vector3(0, SEAT_TOP + 0.11 - pel.y, 0))
	for s in ["l", "r"]:
		p.aim_child(p.idx("thigh_" + s), p.idx("calf_" + s), Vector3(0.08 if s == "l" else -0.08, -0.05, 1.0))
		p.aim_child(p.idx("calf_" + s), p.idx("foot_" + s), Vector3(0, -1, 0.1))
		p.aim_child(p.idx("foot_" + s), p.idx("ball_" + s), Vector3(0, -0.1, 1))
	for s in ["l", "r"]:
		var sx := 1.0 if s == "l" else -1.0
		var hip: Vector3 = p.pos("thigh_" + s)
		var target := hip + Vector3(-sx * 0.04, 0.09, 0.26)
		if style == "bottle" and s == "r":
			target = hip + Vector3(0.02, 0.2, 0.2)
		if style == "sandwich" and s == "r":
			target = hip + Vector3(0.0, 0.3, 0.2)
		p.two_bone("upperarm_" + s, "lowerarm_" + s, "hand_" + s, target, hip + Vector3(sx * 0.6, -0.3, -0.2))

func _sit_player_now() -> void:
	sitting = true
	seat_cam.current = true
	seat_cam.global_position = Vector3(-0.9, 1.95, -3.35)
	player.seated = true
	player.position = JULES_SEAT
	player.velocity = Vector3.ZERO
	player.model.rotation.y = 0.0
	player.ap.active = false
	player.current_anim = ""
	_apply_sit_pose(player.poser, "bottle" if has_beer else ("sandwich" if has_sandwich else "relaxed"))
	player.sitting_pose_applied = true

# ---------------------------------------------------------------- HUD

func _build_hud() -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	hud_prompt = Label.new()
	hud_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	hud_prompt.position = Vector2(340, 620)
	hud_prompt.size = Vector2(600, 40)
	hud_prompt.add_theme_font_size_override("font_size", 24)
	hud_prompt.add_theme_color_override("font_color", Color(1, 0.95, 0.85))
	hud_prompt.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	hud_prompt.add_theme_constant_override("outline_size", 6)
	cl.add_child(hud_prompt)
	hud_objective = Label.new()
	hud_objective.position = Vector2(20, 16)
	hud_objective.add_theme_font_size_override("font_size", 18)
	hud_objective.add_theme_color_override("font_color", Color(1, 0.95, 0.85, 0.9))
	hud_objective.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	hud_objective.add_theme_constant_override("outline_size", 5)
	hud_objective.text = "Couch night. The episode is on.
Stand up whenever you like (E). Walk: WASD. Look: hold right mouse."
	cl.add_child(hud_objective)
	hud_subtitle = Label.new()
	hud_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_subtitle.position = Vector2(240, 560)
	hud_subtitle.size = Vector2(800, 40)
	hud_subtitle.add_theme_font_size_override("font_size", 24)
	hud_subtitle.add_theme_color_override("font_color", Color(1.0, 0.85, 0.7))
	hud_subtitle.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	hud_subtitle.add_theme_constant_override("outline_size", 6)
	cl.add_child(hud_subtitle)
	fade = ColorRect.new()
	fade.color = Color(0, 0, 0, 0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(fade)

func say(who: String, line: String, secs := 4.0) -> void:
	hud_subtitle.text = who + ": " + line if who != "" else line
	subtitle_timer = secs
	_log("LINE %s: %s" % [who, line])

func _log(s: String) -> void:
	var stamp := "%.1f" % (Time.get_ticks_msec() / 1000.0)
	log_lines.append("[%s] %s" % [stamp, s])
	print("APT ", s)

# ---------------------------------------------------------------- interaction

func _flat_dist(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

func _near_couch() -> bool:
	return _flat_dist(player.position, STAND_SPOT) < 1.1 or (player.position.z < -0.9 and player.position.x > -2.3 and player.position.x < 0.6)

func _current_prompt() -> String:
	if transitioning:
		return ""
	if sitting:
		return "[E] Stand up"
	var pp: Vector3 = player.position
	# choose nearest interactable
	var opts := []
	if _near_couch():
		opts.append([_flat_dist(pp, STAND_SPOT), "[E] Sit down next to Mara"])
	if _flat_dist(pp, FRIDGE_POS + Vector3(0, 0, 0.6)) < 1.4:
		if not fridge_is_open:
			opts.append([_flat_dist(pp, FRIDGE_STAND), "[E] Open the fridge"])
		elif fridge_beer.visible and not has_beer:
			opts.append([_flat_dist(pp, FRIDGE_STAND), "[E] Take a beer"])
		else:
			opts.append([_flat_dist(pp, FRIDGE_STAND), "[E] Close the fridge"])
	if _flat_dist(pp, COUNTER_STAND) < 1.2 and not has_sandwich:
		var labels := ["[E] Put a slice of bread on the board", "[E] Add cheese", "[E] Add lettuce", "[E] Put the top slice on", "[E] Pick up the sandwich"]
		opts.append([_flat_dist(pp, COUNTER_STAND), labels[sandwich_step]])
	if opts.is_empty():
		return ""
	opts.sort_custom(func(a, b): return a[0] < b[0])
	return opts[0][1]

func _on_interact() -> void:
	if transitioning:
		return
	var prompt := _current_prompt()
	if prompt == "":
		return
	if sitting:
		_stand_up()
	elif prompt.contains("Sit down"):
		_sit_down()
	elif prompt.contains("Open the fridge"):
		fridge_is_open = true
		_log("fridge opened")
	elif prompt.contains("Take a beer"):
		_take_beer()
	elif prompt.contains("Close the fridge"):
		fridge_is_open = false
		_log("fridge closed")
	elif prompt.contains("bread") or prompt.contains("cheese") or prompt.contains("lettuce") or prompt.contains("top slice") or prompt.contains("Pick up"):
		_sandwich_advance()

var table_beer: Node3D
var table_sandwich: Node3D

func _make_sandwich_prop() -> Node3D:
	var sw := Node3D.new()
	sw.name = "TableSandwich"
	# bottom bread with crust, cheese, lettuce sticking out, top bread, toothpick
	var b1 := _bread_slice()
	sw.add_child(b1)
	b1.position = Vector3(0, 0.008, 0)
	B.box(sw, "Cheese", Vector3(0, 0.02, 0), Vector3(0.14, 0.008, 0.14), B.mat(Color(0.98, 0.78, 0.22), 0.4), false).rotation_degrees.y = 25
	B.box(sw, "Lettuce", Vector3(0, 0.028, 0), Vector3(0.16, 0.007, 0.15), B.mat(Color(0.4, 0.66, 0.26), 0.8), false).rotation_degrees.y = -15
	var b2 := _bread_slice()
	sw.add_child(b2)
	b2.position = Vector3(0, 0.04, 0)
	return sw

func _place_food_on_table() -> void:
	if has_beer and table_beer == null:
		table_beer = _beer_bottle(self, Vector3(-0.62, 0.425 + 0.085, -0.42))
		table_beer.scale = Vector3.ONE * 1.25
		if player.held_right:
			player.held_right.visible = false
	if has_sandwich and table_sandwich == null:
		table_sandwich = _make_sandwich_prop()
		add_child(table_sandwich)
		table_sandwich.position = Vector3(-0.95, 0.426, -0.40)
		table_sandwich.rotation_degrees.y = 15
		if player.held_left:
			player.held_left.visible = false
	_log("food set on coffee table: beer=%s sandwich=%s" % [table_beer != null, table_sandwich != null])

func _stand_up() -> void:
	transitioning = true
	sitting = false
	left_couch_once = true
	_log("stand up")
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.35)
	await tw.finished
	player.seated = false
	player.cam.current = true
	player.position = STAND_SPOT
	player.model.rotation.y = PI   # facing into the room (-Z)? model faces +Z; PI turns to -Z
	player.poser.reset()
	player.play("jules_idle_relaxed")
	player.sitting_pose_applied = false
	player.yaw = 0.0
	player.pitch = -0.2
	player._apply_cam()
	mara_head_target = 0.0
	var tw2 := create_tween()
	tw2.tween_property(fade, "color:a", 0.0, 0.45)
	await tw2.finished
	transitioning = false
	if visit_count == 0 and not returned_with_food:
		mara_look_timer = 5.0
		say("Mara", "Kitchen's that way. Grab me nothing, I'm good.", 3.5)

func _sit_down() -> void:
	transitioning = true
	_log("sit down")
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.35)
	await tw.finished
	_sit_player_now()
	var tw2 := create_tween()
	tw2.tween_property(fade, "color:a", 0.0, 0.45)
	await tw2.finished
	transitioning = false
	if left_couch_once:
		visit_count += 1
		mara_look_timer = 6.0
		if has_beer and has_sandwich and not returned_with_food:
			returned_with_food = true
			say("Mara", "Beer and a sandwich. You came back. Okay, you can stay.", 5.0)
		elif has_sandwich or has_beer:
			say("Mara", "You brought snacks. Shh, the gull's about to make the trade.", 4.5)
		else:
			say("Mara", "Hey. You didn't miss much. Well, you missed the gull.", 4.5)
		_log("returned to couch; beer=%s sandwich=%s" % [has_beer, has_sandwich])
		if has_beer or has_sandwich:
			_place_food_on_table()

func _take_beer() -> void:
	has_beer = true
	fridge_beer.visible = false
	var b := _beer_bottle(self, Vector3.ZERO)
	player.hold_right(b, Vector3(0.0, 0.08, 0.03))
	_log("took a beer")
	fridge_is_open = false

func _sandwich_advance() -> void:
	sandwich_step += 1
	match sandwich_step:
		1:
			var s := _bread_slice()
			add_child(s)
			s.position = BOARD_POS + Vector3(0, 0.032, 0)
			board_items["bread"] = s
			_log("sandwich: bottom bread")
		2:
			var c := B.box(self, "CheeseSlice", BOARD_POS + Vector3(0, 0.048, 0), Vector3(0.12, 0.008, 0.12), B.mat(Color(0.98, 0.78, 0.22), 0.4), false)
			c.rotation_degrees.y = 20
			board_items["cheese"] = c
			_log("sandwich: cheese")
		3:
			var l := B.box(self, "LettuceLeaf", BOARD_POS + Vector3(0, 0.058, 0), Vector3(0.15, 0.008, 0.14), B.mat(Color(0.4, 0.66, 0.26), 0.8), false)
			l.rotation_degrees.y = -12
			board_items["lettuce"] = l
			_log("sandwich: lettuce")
		4:
			var s := _bread_slice()
			add_child(s)
			s.position = BOARD_POS + Vector3(0, 0.07, 0)
			board_items["top"] = s
			_log("sandwich: top bread")
		5:
			has_sandwich = true
			for k in board_items:
				board_items[k].visible = false
			var sw := Node3D.new()
			sw.name = "HeldSandwich"
			var y := 0.0
			for part in [["b", 0.016, Color(0.9, 0.8, 0.62)], ["c", 0.008, Color(0.98, 0.78, 0.22)], ["l", 0.008, Color(0.4, 0.66, 0.26)], ["t", 0.016, Color(0.9, 0.8, 0.62)]]:
				B.box(sw, "L", Vector3(0, y + part[1] * 0.5, 0), Vector3(0.12, part[1], 0.12), B.mat(part[2], 0.9), false)
				y += part[1]
			player.left_hand_attach.add_child(sw)
			sw.position = Vector3(0, 0.07, 0.02)
			player.held_left = sw
			_log("sandwich: picked up")

# ---------------------------------------------------------------- per-frame

func _process(delta: float) -> void:
	# fridge door animation
	var target := 1.0 if fridge_is_open else 0.0
	fridge_open = move_toward(fridge_open, target, delta * 2.5)
	# positive swing opens the door OUT into the room; the old negative swing pushed it into the fridge body
	fridge_pivot.rotation.y = fridge_open * deg_to_rad(110.0)
	fridge_light.light_energy = fridge_open * 1.2
	# TV flicker
	tv_time += delta
	tv_light.light_energy = 1.0 + 0.25 * sin(tv_time * 7.0) * sin(tv_time * 2.3) + 0.1 * sin(tv_time * 13.0)
	# HUD
	hud_prompt.text = _current_prompt()
	if subtitle_timer > 0.0:
		subtitle_timer -= delta
		if subtitle_timer <= 0.0:
			hud_subtitle.text = ""
	# Mara looks over at Jules when he comes back or leaves
	if mara_look_timer > 0.0:
		mara_look_timer -= delta
		mara_head_target = 1.0 if sitting else 0.6
	else:
		mara_head_target = 0.0
	if not sitting and _flat_dist(player.position, MARA_SEAT) < 2.2:
		mara_head_target = 0.8
	mara_head_yaw = lerp(mara_head_yaw, mara_head_target, 1.0 - exp(-3.0 * delta))
	_update_mara_head()
	# keep seated pose applied (nothing else animates it)
	if sitting and not transitioning:
		_seated_camera(delta)


func _seated_camera(delta: float) -> void:
	# third-person seated view: behind and to the side of the couch, showing Jules, Mara and the TV
	var cam: Camera3D = seat_cam
	var want_pos := Vector3(-0.75, 1.95, -3.35)
	var want_look := Vector3(-0.9, 0.62, 2.4)
	# allow the player to orbit a little with the mouse
	var orbit := Basis(Vector3.UP, clampf(player.yaw, -0.35, 0.35))
	want_pos.x += clampf(player.yaw, -0.35, 0.35) * 1.5
	cam.global_position = cam.global_position.lerp(want_pos, 1.0 - exp(-4.0 * delta))
	cam.look_at(want_look)

func _update_mara_head() -> void:
	if mara_poser == null:
		return
	var neck: int = mara_sk.find_bone("neck_01")
	var head: int = mara_sk.find_bone("head")
	# reset head to animation-free rest then rotate toward Jules (to her right, +x)
	mara_sk.reset_bone_pose(neck)
	mara_sk.reset_bone_pose(head)
	mara_sk.force_update_all_bone_transforms()
	if abs(mara_head_yaw) > 0.001:
		mara_poser.rotate_global(neck, Vector3.UP, -0.45 * mara_head_yaw)
		mara_poser.rotate_global(head, Vector3.UP, -0.5 * mara_head_yaw)

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _snap(name: String) -> void:
	await _frames(3)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(shots_dir + "/" + name + ".png")
	_log("SHOT %s  sitting=%s beer=%s sandwich=%s step=%d fridge_open=%s prompt='%s'" % [name, sitting, has_beer, has_sandwich, sandwich_step, fridge_is_open, _current_prompt()])

func _side_cam(from: Vector3, at: Vector3) -> Camera3D:
	if debug_cam == null:
		debug_cam = Camera3D.new()
		debug_cam.fov = 50
		add_child(debug_cam)
	debug_cam.global_position = from
	debug_cam.look_at(at)
	debug_cam.current = true
	return debug_cam

func _restore_cam() -> void:
	if sitting:
		seat_cam.current = true
	else:
		player.cam.current = true

var debug_cam: Camera3D

func _press_e() -> void:
	_log("PRESS E (prompt '%s')" % _current_prompt())
	_on_interact()
	# wait for fades/transitions
	await _frames(4)
	while transitioning:
		await get_tree().process_frame
	await _frames(6)

func _walk_to(target: Vector3, timeout := 14.0) -> bool:
	var t := 0.0
	while t < timeout:
		var pp: Vector3 = player.position
		var to := Vector3(target.x - pp.x, 0, target.z - pp.z)
		if to.length() < 0.18:
			break
		var dir := to.normalized()
		# face camera along walking direction so W moves toward target
		player.yaw = atan2(-dir.x, -dir.z)
		player._apply_cam()
		Input.action_press("apt_forward")
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	Input.action_release("apt_forward")
	await _frames(8)
	var d := _flat_dist(player.position, target)
	_log("WALK to %s -> at %s (dist %.2f)" % [target, player.position, d])
	return d < 0.5

func _face(yaw: float, pitch := -0.18) -> void:
	player.yaw = yaw
	player.pitch = pitch
	player._apply_cam()
	player.model.rotation.y = yaw + PI

func _run_playthrough() -> void:
	player.control_enabled = false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(shots_dir))
	_log("PLAYTHROUGH start")
	await _frames(150)
	await _snap("01_couch_watching_with_mara")
	_side_cam(Vector3(1.25, 1.2, -0.35), Vector3(-0.9, 0.8, -1.9))
	await _snap("02_couch_side_view")
	_restore_cam()
	# stand up
	await _press_e()
	_face(0.0, -0.15)
	await _snap("03_stood_up_from_couch")
	# walk to kitchen, to the fridge
	await _walk_to(Vector3(0.9, 0, -0.3))
	await _walk_to(Vector3(2.6, 0, -1.6))
	await _walk_to(FRIDGE_STAND)
	_face(0.0, -0.12)
	_side_cam(FRIDGE_POS + Vector3(-2.3, 1.75, 2.9), FRIDGE_POS + Vector3(0.1, 1.0, 0.3))
	await _snap("04_kitchen_at_fridge")
	_restore_cam()
	await _press_e()   # open fridge
	await _frames(30)
	# from the left-front, clear of the door which swings out on the right (+x) side
	# high and to the left, looking down past Jules's left shoulder into the open fridge
	# camera on the hinge-opposite (-x) front side at about eye/shoulder height, looking into the opening;
	# the door swings out on the +x side, and Jules stands just right of the sight line
	# Jules stands squarely in front of the opening, so for this staged shot he steps to the left side of the
	# fridge (same standing pose, facing the fridge) and the camera looks in from the front-left past him.
	var fridge_shot_pos: Vector3 = player.position
	var fridge_shot_rot: float = player.model.rotation.y
	player.position = Vector3(4.85, fridge_shot_pos.y, -2.1)
	player.model.rotation.y = atan2(FRIDGE_POS.x - 4.85, FRIDGE_POS.z + 2.1)
	await _frames(3)
	_side_cam(FRIDGE_POS + Vector3(-0.9, 1.6, 2.6), FRIDGE_POS + Vector3(0.0, 1.0, -0.15))
	await _snap("05_fridge_open")
	player.position = fridge_shot_pos
	player.model.rotation.y = fridge_shot_rot
	_restore_cam()
	await _press_e()   # take beer
	# turn Jules to face the room (+Z) so his right side (character's right = -X when facing +Z) is toward the camera side
	player.model.rotation.y = 0.0
	await _frames(10)
	var hp: Vector3 = player.right_hand_attach.global_position
	_side_cam(hp + Vector3(-1.5, 0.45, 1.5), hp + Vector3(0.2, 0.1, -0.1))
	await _snap("06_holding_beer_gameplay_cam")
	_side_cam(hp + Vector3(-0.75, 0.25, 0.7), hp + Vector3(0, 0.05, 0))
	await _snap("07_holding_beer_closeup")
	_restore_cam()
	# counter: make sandwich
	await _walk_to(Vector3(4.3, 0, -0.9))
	await _walk_to(COUNTER_STAND)
	_face(PI, -0.3)
	await _snap("08_at_counter_before_sandwich")
	for k in 4:
		await _press_e()
		await _frames(6)
		if k == 1:
			_side_cam(BOARD_POS + Vector3(-0.7, 0.8, -1.0), BOARD_POS)
			await _snap("09_sandwich_in_progress_cheese_lettuce")
			_restore_cam()
	_face(PI, -0.3)
	# side view over the counter so Jules's back doesn't hide the board
	_side_cam(BOARD_POS + Vector3(-1.1, 0.75, -0.9), BOARD_POS + Vector3(0, 0.03, 0))
	await _snap("10_sandwich_built_on_board")
	_restore_cam()
	await _press_e()   # pick up
	await _frames(10)
	# face the room so both hands are in view from the front-left
	player.model.rotation.y = 0.0
	await _frames(6)
	var lp: Vector3 = player.left_hand_attach.global_position
	# from the left side of the kitchen, inside the room (the counter wall is at +Z)
	_side_cam(player.position + Vector3(-1.9, 1.35, 0.9), Vector3(player.position.x, 0.95, player.position.z))
	await _snap("11_holding_sandwich_and_beer")
	_restore_cam()
	hp = player.left_hand_attach.global_position
	_side_cam(player.position + Vector3(1.9, 1.3, 0.7), Vector3(player.position.x, 0.95, player.position.z))
	await _snap("12_holding_sandwich_and_beer_front")
	_restore_cam()
	# walk back to the couch
	await _walk_to(Vector3(2.4, 0, 0.6))
	await _walk_to(Vector3(0.8, 0, -0.4))
	await _walk_to(STAND_SPOT)
	_face(0.0, -0.15)
	await _snap("13_back_at_couch_standing")
	await _press_e()   # sit down
	await _frames(90)
	_side_cam(Vector3(-0.85, 1.35, 0.75), Vector3(-0.85, 0.55, -1.9))
	await _snap("14_back_on_couch_with_mara")
	_restore_cam()
	_side_cam(Vector3(1.25, 1.2, -0.35), Vector3(-0.9, 0.8, -1.9))
	await _snap("15_back_on_couch_side_view_mara_reacts")
	_restore_cam()
	await _frames(60)
	_side_cam(Vector3(0.55, 1.25, 0.35), Vector3(-0.85, 0.6, -1.7))
	await _snap("16_watching_again")
	_restore_cam()
	var ok: bool = sitting and has_beer and has_sandwich and returned_with_food
	_log("PLAYTHROUGH %s" % ("PASS" if ok else "FAIL"))
	var f := FileAccess.open(shots_dir + "/playthrough_log.txt", FileAccess.WRITE)
	for l in log_lines:
		f.store_line(l)
	f.close()
	await _frames(5)
	get_tree().quit(0 if ok else 1)
