extends SceneTree
## Dec 17: capture high-fidelity stills of the upgraded dorm chemistry/maker workbench,
## glassware closeup, upgraded Book Scanner, upgraded PC desk, and Chemistry Set mid-brew.
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-driver vulkan --path . -s res://tools/gadgets_stills.gd
const OUT := "res://renders/gadgets/"
var main: Node
var cam: Camera3D

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func shot(tag: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var p := ProjectSettings.globalize_path(OUT + tag + ".png")
	img.save_png(p)
	print("SHOT ", p)

func look(pos: Vector3, at: Vector3, fov := 50.0) -> void:
	cam.fov = fov
	cam.position = pos
	cam.look_at(at, Vector3.UP)
	cam.current = true
	await process_frame

func clear_overlays() -> void:
	main.hud_talk.text = ""
	main.hud_hint.text = ""
	main.hud_hint.visible = false
	if main.hud_hint.get_parent() is Control:
		(main.hud_hint.get_parent() as Control).visible = false
	main.hud_toast.text = ""
	main.hud_toast.visible = false
	if main.hud_toast.get_parent() is Control:
		(main.hud_toast.get_parent() as Control).visible = false
	if "_toast_q" in main:
		main._toast_q.clear()

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.save_path = "user://gadgets_stills_save.json"
	GameState.delete_save()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await _frames(3)
	if main.cutscenes and main.cutscenes.playing:
		main.cutscenes.cancel(1)
	main.hud_clock.get_parent().visible = true
	if main.state.flags.get("couch_choice", "") == "":
		if main.beats.menu.is_open:
			main.beats._couch_decided(1)
		else:
			main.state.flags["couch_choice"] = "sit"
	await _frames(2)

	var g = main.gadgets
	cam = Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	var B: Vector3 = g.BENCH
	var y: float = g.Y0

	# Unlock & build both gadgets so the full bench is alive
	main.state.money = 100
	for i in 6:
		g.take_part("book_scanner")
	g.build("book_scanner")
	for i in 4:
		g.take_part("chem_set")
	g.build("chem_set")
	await process_frame

	main.player.model.visible = false
	clear_overlays()

	# 1. Bench wide (wood bench, drawers, pegboard, arm lamp, glassware, built scanner)
	await look(B + Vector3(1.85, 1.48, 0.35), B + Vector3(-0.08, 1.04, -0.02), 50.0)
	await shot("01_bench_wide")

	# 2. Glassware closeup (ring stands, Bunsen burner flame, round-bottom flask, condenser, burette, test tube rack, mortar, bottles, goggles)
	await look(B + Vector3(0.92, 1.24, 0.68), B + Vector3(-0.04, 1.04, 0.28), 44.0)
	await shot("02_glassware_closeup")

	# 3. Upgraded Book Scanner closeup (aluminum frame, fan blades, silicone wheel, servo horns, camera, glowing LEDs, cables, open book)
	await look(B + Vector3(0.98, 1.38, -0.18), B + Vector3(0.02, 1.10, -0.28), 42.0)
	await shot("03_scanner_closeup")

	# 4. Upgraded PC desk (curved ultrawide CampusOS monitor, light bar, RGB keyboard, glowing mouse, controller, teal LED strip)
	var desk_c := Vector3(-4.6, y + 0.84, -13.2)
	await look(desk_c + Vector3(0.05, 0.56, 1.08), desk_c + Vector3(0.0, 0.26, -0.18), 54.0)
	await shot("04_pc_desk")

	# 5. Chemistry minigame mid-brew (glowing flask + blue Bunsen flame + timing UI)
	g.start_brew(9090)
	for f in 18:
		g.step(1.0 / 60.0)
	clear_overlays()
	await look(B + Vector3(1.12, 1.32, 0.52), B + Vector3(-0.04, 1.06, 0.26), 46.0)
	await shot("05_chem_mid_brew")
	g.close()

	GameState.delete_save()
	quit()
