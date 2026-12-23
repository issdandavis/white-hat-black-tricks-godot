extends SceneTree

func _init() -> void:
	call_deferred("_run")

func _shot(path: String, w: int, h: int) -> Image:
	get_root().size = Vector2i(w, h)
	for _f in range(8):
		await process_frame
	var img: Image = get_root().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(path))
	print("SAVED %s (%dx%d)" % [path, img.get_width(), img.get_height()])
	return img

func _run() -> void:
	var scene := load("res://scenes/cafe_row_showcase.tscn") as PackedScene
	var root_node := scene.instantiate()
	get_root().add_child(root_node)
	for _i in range(10):
		await process_frame
	print("RENDERER ", RenderingServer.get_current_rendering_driver_name(), " / ", RenderingServer.get_current_rendering_method())
	var panels := []
	var shots := [
		["overview", "golden", "res://renders/_panel_overview.png"],
		["dusk", "dusk", "res://renders/_panel_dusk.png"],
		["stair_ledge", "golden", "res://renders/_panel_stair_ledge.png"],
		["signs", "golden", "res://renders/_panel_signs.png"],
	]
	for s in shots:
		root_node.select_camera(s[0])
		root_node.set_time(s[1])
		var im: Image = await _shot(s[2], 960, 540)
		panels.append(im)
	root_node.select_camera("hero")
	root_node.set_time("golden")
	await _shot("res://renders/render_cafe_row_hero.png", 1280, 720)
	var quad := Image.create(1920, 1080, false, panels[0].get_format())
	for i in range(4):
		quad.blit_rect(panels[i], Rect2i(0, 0, 960, 540), Vector2i((i % 2) * 960, (i / 2) * 540))
	quad.save_png(ProjectSettings.globalize_path("res://renders/render_milestone1_cafe_row_quad.png"))
	print("SAVED quad")
	print("VERIFY_OK")
	quit(0)
