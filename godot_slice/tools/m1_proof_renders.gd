extends SceneTree
## Milestone 1 visual proof stills (fast frame budget for llvmpipe under shared box load):
##   1. m1_01_park_exit_arch.png        — Harbor End Skatepark exit arch + wayfinding signpost + curb apron
##   2. m1_02_cafe_row_street_skate.png — 23-bone HeroSkaterPivot riding/carving at Cafe Row waxed ledge
##   3. m1_03_dusk_cafe_row.png         — Dusk string-lights corridor with 2650K arch lanterns + NPCs/traffic

const MAIN_SCENE := "res://scenes/main.tscn"
const OUT_DIR := "res://renders/skatepark/"

func _initialize() -> void:
	_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _snap(cam: Camera3D, pos: Vector3, look: Vector3, fname: String) -> void:
	cam.global_position = pos
	cam.look_at(look, Vector3.UP)
	cam.current = true
	await _frames(2)
	var img := root.get_viewport().get_texture().get_image()
	if img != null:
		var abs_path := ProjectSettings.globalize_path(OUT_DIR + fname)
		var err := img.save_png(abs_path)
		print("M1_RENDER %s err=%d size=%dx%d" % [fname, err, img.get_width(), img.get_height()])
	else:
		print("M1_RENDER_FAIL ", fname)

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	var m: Node = null
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("free_loop") != null and cs.free_loop.active():
			m = cs
			break
	if m == null:
		print("M1_RENDER_FAIL main scene did not load")
		quit(1)
		return

	await _frames(2)
	var pl = m.player
	if m.get("hud") != null:
		m.hud.visible = true
	m.traffic.set_density("medium")

	var cam := Camera3D.new()
	cam.fov = 52.0
	cam.near = 0.1
	cam.far = 400.0
	m.add_child(cam)

	# Mount hero skater on Front St
	pl.stand_up(Vector3(38.6, 0.1, -1.4))
	pl.heading = -PI * 0.55
	pl.speed = 5.0
	if pl.board_state != "ride":
		pl.board_action()

	# 1. Park Exit Arch + Wayfinding Signpost + Curb Apron (Morning 08:30)
	m._set_time(8.5 * 60.0)
	m.place_npcs()
	await _frames(2)
	await _snap(cam, Vector3(34.2, 2.35, 3.6), Vector3(39.2, 1.55, -2.5), "m1_01_park_exit_arch.png")

	# 2. Cafe Row Street Skate — 23-bone hero rig riding/carving beside waxed planter ledge & signpost (Afternoon 16:00)
	m._set_time(16.0 * 60.0)
	m.place_npcs()
	pl.stand_up(Vector3(23.2, 0.1, -1.45))
	pl.heading = -PI * 0.5
	pl.speed = 6.2
	pl.husky_skate.deck_lean = -0.18
	await _frames(2)
	await _snap(cam, Vector3(18.6, 1.55, 1.85), Vector3(23.4, 0.72, -2.1), "m1_02_cafe_row_street_skate.png")

	# 3. Dusk String-Lights Cafe Row / Skatepark Corridor with 2650K lanterns & active traffic/NPCs (19:30)
	m._set_time(19.5 * 60.0)
	m.place_npcs()
	pl.stand_up(Vector3(31.5, 0.1, -1.5))
	pl.heading = -PI * 0.5
	pl.speed = 4.5
	await _frames(2)
	await _snap(cam, Vector3(25.5, 2.6, 5.8), Vector3(36.5, 1.6, -2.2), "m1_03_dusk_cafe_row.png")

	quit(0)
