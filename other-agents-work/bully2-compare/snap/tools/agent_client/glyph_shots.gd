extends SceneTree
## Proof stills for the glyph prompt layer: the real HudClean + PromptPill on a stub "main" over a backdrop.
## Needs a window (xvfb + vulkan): xvfb-run -a godot --rendering-driver vulkan --path . -s res://tools/agent_client/glyph_shots.gd --resolution 1920x1080 -- out_dir
class Stub extends Node:
	var hud_clock: Label
	var hud_info: Label
	var hud_help: Label
	var hud_where: Label
	var hud_toast: Label
	var hud_hint: Label
	var hud_talk: Label

func _init() -> void:
	var out := "/tmp/gg_uic_shots"
	var ua := OS.get_cmdline_user_args()
	if ua.size() > 0: out = ua[0]
	var res := (ua[2] if ua.size() > 2 else "1280x720").split("x")
	DisplayServer.window_set_size(Vector2i(int(res[0]), int(res[1])))
	await process_frame
	await process_frame
	await process_frame
	DirAccess.make_dir_recursive_absolute(out)
	load("res://scripts/main.gd").setup_input()
	var cl := CanvasLayer.new()
	cl.layer = 0
	root.add_child(cl)
	var bg := TextureRect.new()
	bg.texture = load("res://assets/backdrops/" + (ua[1] if ua.size() > 1 else "backdrop_harbor.png")) if ResourceLoader.exists("res://assets/backdrops/" + (ua[1] if ua.size() > 1 else "backdrop_harbor.png")) else null
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	if bg.texture == null:
		var cr := ColorRect.new(); cr.color = Color(0.22, 0.3, 0.38); cr.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(cr)
	else:
		cl.add_child(bg)
	var hud := CanvasLayer.new()
	hud.layer = 1
	root.add_child(hud)
	var m := Stub.new()
	root.add_child(m)
	for f in ["hud_clock", "hud_info", "hud_help", "hud_where", "hud_toast", "hud_hint", "hud_talk"]:
		var l := Label.new()
		hud.add_child(l)
		m.set(f, l)
	m.hud_clock.text = "DAY 2 · 10:40 · $34 · 3 credits"
	m.hud_clock.position = Vector2(18, 12)
	m.hud_talk.anchor_left = 0.5; m.hud_talk.anchor_right = 0.5; m.hud_talk.anchor_top = 1.0; m.hud_talk.anchor_bottom = 1.0
	m.hud_talk.offset_top = -128
	m.hud_hint.anchor_left = 0.5; m.hud_hint.anchor_right = 0.5; m.hud_hint.anchor_top = 1.0; m.hud_hint.anchor_bottom = 1.0
	m.hud_hint.offset_top = -64; m.hud_hint.offset_left = -560; m.hud_hint.offset_right = 560
	m.hud_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	HudClean.apply(m)
	var sz := root.get_visible_rect().size
	print("WINDOW ", root.size, " canvas ", sz)
	var cases := [["kbm_talk", "kbm", "[E] talk to Mara*"], ["pad_talk", "pad", "[X] talk to Mara*"], ["kbm_dive", "kbm", "[E] lie back in Rig 2 (Dive license: Training)"],
		["pad_pick", "pad", "[X] pick up the student ID on the path"], ["kbm_none", "kbm", ""]]
	for c in cases:
		InputConfig.last_device = c[1]
		m.hud_hint.text = c[2]
		for i in 4:
			HudClean.tick(m, 0.05)
			await process_frame
		await process_frame
		await process_frame
		var img := root.get_texture().get_image()
		img.save_png("%s/glyph_%s_%dx%d.png" % [out, c[0], root.size.x, root.size.y])
		print("saved ", c[0], " pill=", HudClean.pill.visible, " hint_label=", m.hud_hint.visible)
	quit(0)
