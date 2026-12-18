extends SceneTree
## Lean Vulkan Forward+ visual upgrade proof stills (1280x720, 3 shots).
## Real GPUs run full Volumetric Fog + SSR + SSIL + SSAO + AgX; software llvmpipe uses fast Forward+ AgX + bloom + sun-scatter + wet puddles.

const MAIN_SCENE := "res://scenes/main.tscn"
const OUT_DIR := "res://renders/visual_upgrade"

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _snap(cam: Camera3D, pos: Vector3, look: Vector3, fname: String, fov := 54.0) -> void:
	cam.fov = fov
	cam.global_position = pos
	cam.look_at(look, Vector3.UP)
	cam.current = true
	await _frames(2)
	var img := root.get_viewport().get_texture().get_image()
	if img != null:
		var abs_path := ProjectSettings.globalize_path(OUT_DIR + "/" + fname)
		var err := img.save_png(abs_path)
		print("VU_RENDER %s err=%d size=%dx%d" % [fname, err, img.get_width(), img.get_height()])
	else:
		print("VU_RENDER_FAIL ", fname)

func _initialize() -> void:
	call_deferred("_run")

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
		print("VU_RENDER_FAIL main scene did not load")
		quit(1)
		return
	print("VU_STAGE main_loaded")

	# Keep AgX, bloom, golden-hour fog sun-scatter & wet puddles active; respect DayNight.software_gpu() caps on llvmpipe
	if m.get("clock") != null and m.clock.env != null:
		var env: Environment = m.clock.env
		env.tonemap_mode = Environment.TONE_MAPPER_AGX
		env.glow_enabled = true

	m.traffic.set_density("medium")
	await _frames(2)
	var pl = m.player
	if m.get("hud_clock") != null:
		m.hud_clock.get_parent().visible = true

	var cam := Camera3D.new()
	cam.near = 0.1
	cam.far = 420.0
	m.add_child(cam)

	# 1. Golden-hour wet reflective Front St / Cafe Row: branching PNW trees, coastal cars, NPCs,
	#    23-bone hero skater mid-carve, and glowing cyan skate HUD with KICKFLIP callout.
	m.clock.paused = true
	m.clock.wetness_override = 0.72
	m._set_time(18.45 * 60.0)
	m.place_npcs()
	pl.stand_up(Vector3(24.8, 0.1, -1.4))
	pl.heading = -PI * 0.52
	pl.speed = 8.4
	if pl.board_state != "ride":
		pl.board_action()
	pl.husky_skate.deck_lean = -0.22
	pl.combo_names = ["OLLIE", "KICKFLIP"]
	pl.combo_pts = 450
	if m.get("skate_hud") != null:
		m.skate_hud.show_callout("KICKFLIP", "+250 PTS  ·  x2 COMBO", 4.0)
		m.skate_hud.tick(0.016)
	await _snap(cam, Vector3(19.2, 1.55, 2.35), Vector3(25.8, 1.05, -2.6), "vu_01_golden_hour_front_st.png", 56.0)

	# 2. Harbor End Skatepark exit arch + wayfinding signpost looking toward coastal sunset,
	#    atmospheric coastal haze, branching PNW trees, and Olympic Mountains.
	m.clock.wetness_override = 0.68
	m._set_time(18.9 * 60.0)
	m.place_npcs()
	pl.stand_up(Vector3(38.8, 0.1, -1.6))
	pl.heading = -PI * 0.45
	pl.speed = 6.5
	pl.husky_skate.deck_lean = 0.14
	if m.get("skate_hud") != null:
		m.skate_hud.show_callout("50-50 GRIND", "RAIL LOCKED  ·  HOLD BALANCE", 4.0)
		m.skate_hud.tick(0.016)
	await _snap(cam, Vector3(33.2, 2.15, 3.85), Vector3(40.2, 1.65, -3.2), "vu_02_park_exit_vista.png", 54.0)

	# 3. Dusk string-lights & 2650K lantern reflections on wet Cafe Row asphalt with active street skaters/NPCs & cars.
	m.clock.wetness_override = 0.80
	m._set_time(19.85 * 60.0)
	m.place_npcs()
	if m.get("street_spots") != null:
		m.street_spots.set_dusk_lanterns(true)
	pl.stand_up(Vector3(30.4, 0.1, -1.45))
	pl.heading = -PI * 0.5
	pl.speed = 7.2
	pl.husky_skate.deck_lean = -0.16
	pl.combo_names = ["OLLIE", "50-50 GRIND", "KICKFLIP"]
	pl.combo_pts = 820
	if m.get("skate_hud") != null:
		m.skate_hud.show_callout("COMBO COMPLETE", "x3 FLOW  ·  +820 PTS", 4.0)
		m.skate_hud.tick(0.016)
	await _snap(cam, Vector3(24.0, 2.10, 4.9), Vector3(35.0, 1.35, -2.1), "vu_03_dusk_cafe_row_reflections.png", 55.0)

	quit(0)
