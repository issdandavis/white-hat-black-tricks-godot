class_name HudClean
extends RefCounted
## Looks pass: calmer HUD (Issac's list). One top-left line (day · time · money · credits) on a dark band,
## one objective card (title + at most 2 lines; 4 on the free-time card, Dec 10 pacing P1-3), bigger subtitles on a dark band, floating name labels
## only when you look at someone, and the debug/help text behind F1. Text CONTENT is unchanged where
## other code reads it (hud_talk for the agent bridge, DayOne.hud_lines() for the smoke test).

static var debug := false
static var _t := 0.0
static var pill: PromptPill            # Graphy 2 interact prompt (glyph + icon + verb); the plain hud_hint label is the fallback
static var _tip_glyph: TextureRect     # "F1 help" corner tip: device glyph + word
static var _tip_dev := ""

static func band(alpha := 0.55, pad := 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.03, 0.025, 0.06, alpha)
	sb.corner_radius_top_left = 5
	sb.corner_radius_top_right = 5
	sb.corner_radius_bottom_left = 5
	sb.corner_radius_bottom_right = 5
	sb.content_margin_left = pad
	sb.content_margin_right = pad
	sb.content_margin_top = pad * 0.5
	sb.content_margin_bottom = pad * 0.5
	return sb

static func _style(l: Label, size: int, col: Color, alpha := 0.55) -> void:
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05))
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_stylebox_override("normal", band(alpha))

static func apply(main: Node) -> void:
	_style(main.hud_clock, 22, Color("#F2EBDD"))
	main.hud_clock.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_style(main.hud_info, 16, Color(1.0, 0.86, 0.45))
	main.hud_info.position = Vector2(18, 50)
	_style(main.hud_help, 14, Color(0.95, 0.93, 1.0), 0.7)
	main.hud_help.position = Vector2(18, 84)
	main.hud_help.visible = false
	_style(main.hud_where, 16, Color(0.85, 0.95, 1.0))
	_style(main.hud_toast, 19, Color(0.75, 1.0, 0.8))
	_style(main.hud_hint, 21, Color(1, 0.88, 0.45))
	# subtitles: bigger, on a dark band, a little higher than the hint line
	_style(main.hud_talk, 27, Color(1, 1, 1), 0.62)
	main.hud_talk.offset_left = -620
	main.hud_talk.offset_right = 620
	main.hud_talk.offset_top = -150
	var tip := Label.new()
	tip.text = "F1 help"
	tip.add_theme_font_size_override("font_size", 13)
	tip.add_theme_color_override("font_color", Color(1, 1, 1, 0.55))
	tip.anchor_top = 1.0
	tip.anchor_bottom = 1.0
	tip.offset_top = -26
	tip.offset_left = 14
	main.hud_clock.get_parent().add_child(tip)
	# Dec 9 (ui_controls): the tip gets Graphy 2's keycap / Menu-button glyph; text stays if the glyph is missing
	_tip_glyph = TextureRect.new()
	_tip_glyph.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_tip_glyph.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_tip_glyph.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_tip_glyph.modulate = Color(1, 1, 1, 0.8)
	_tip_glyph.anchor_top = 1.0
	_tip_glyph.anchor_bottom = 1.0
	_tip_glyph.offset_top = -34
	_tip_glyph.offset_left = 14
	_tip_glyph.visible = false
	_tip_glyph.set_meta("label", tip)
	main.hud_clock.get_parent().add_child(_tip_glyph)
	_tip_dev = ""
	pill = PromptPill.new()
	main.hud_clock.get_parent().add_child(pill)

## Glyph tip + the interact pill follow the device in hand (Main notes it in InputConfig.last_device).
static func _glyphs(main: Node, delta: float) -> void:
	var dev: String = InputConfig.last_device
	if pill != null:
		var used := pill.update(main.hud_hint.text, dev, delta)
		if used:
			main.hud_hint.visible = false
	if _tip_glyph != null:
		var key := dev + GlyphDB.style()
		if key != _tip_dev:
			_tip_dev = key
			var tex := InputConfig.glyph_texture("help", dev)
			var lab: Label = _tip_glyph.get_meta("label")
			if tex != null:
				_tip_glyph.texture = tex
				var h := 22.0
				_tip_glyph.custom_minimum_size = Vector2(tex.get_width() * h / maxf(tex.get_height(), 1.0), h)
				_tip_glyph.size = _tip_glyph.custom_minimum_size
				lab.text = "help"
				lab.offset_left = 14 + _tip_glyph.size.x + 6
				lab.offset_top = -29
			else:
				lab.text = "F1 help" if dev != "pad" else "%s help" % InputConfig.glyph("help", dev)
				lab.offset_left = 14
				lab.offset_top = -26
			_tip_glyph.visible = tex != null

## Top-left line (replaces the long SUMMER · YEAR ONE line): day, time, money, credits.
static func clock_line(main: Node, extra: String) -> String:
	var cr: int = main.academy.credits() if main.academy else 0
	# the story day (FIRST DAY = 1, DAY TWO = 2); clock.day is an internal counter that runs one ahead (FIRST DAY starts it at 2)
	var sd: int = int(main.state.flags.get("story_day", 0))
	return "DAY %d · %s · $%d · %d credit%s%s" % [sd if sd > 0 else main.clock.day, main.clock.clock_text(), main.state.money, cr, "" if cr == 1 else "s", extra]


static func _debug_labels(main: Node) -> void:
	for n in main.get_tree().get_nodes_in_group("debug_label"):
		n.visible = debug and bool(n.get_meta("wanted", true))

static func toggle_debug(main: Node) -> void:
	debug = not debug
	main.hud_help.visible = debug
	_debug_labels(main)

## Runs every frame from main._process (cheap; the label scan is 4x a second).
static func tick(main: Node, delta: float) -> void:
	_debug_labels(main)
	var info: String = main.hud_info.text
	main.hud_info.visible = debug or info.contains("LAST BUS") or info.contains("withdrawn")
	var where: String = main.hud_where.text
	if not debug and where.contains("\n"):
		main.hud_where.text = where.split("\n")[0]
	main.hud_where.visible = main.hud_where.text != ""
	# band hugs the text (the label was 742 px wide, so the band was a long empty bar)
	main.hud_where.offset_left = main.hud_where.offset_right - main.hud_where.get_minimum_size().x
	main.hud_talk.visible = main.hud_talk.text != ""
	main.hud_toast.visible = main.hud_toast.text != ""
	main.hud_hint.visible = main.hud_hint.text != ""
	_glyphs(main, delta)       # may hide hud_hint again when the glyph pill shows the same prompt
	var d1 = main.get("day_one")
	if d1 and d1.panel:
		d1.l_goal.max_lines_visible = d1.goal_cap     # pacing P1-3: 2, or 4 on the free-time / home card (finds chips row)
		# pacing P1-1: the NEW: control line shows for the first TEACH_S seconds of each step (counted only while
		# the card is up, frame delta = sim time), then hides again; F1 still shows it all the time
		if d1.panel.visible and d1.teach_t > 0.0:
			d1.teach_t = maxf(d1.teach_t - delta, 0.0)
		d1.l_teach.visible = debug or (d1.teach_t > 0.0 and d1.l_teach.text != "")
		d1.l_way.visible = debug or d1.marker_on
	_t -= delta
	if _t > 0.0:
		return
	_t = 0.25
	var cam: Camera3D = main.get_viewport().get_camera_3d()
	if cam == null:
		return
	var fwd := -cam.global_transform.basis.z
	var cp := cam.global_position
	for l in main.get_tree().get_nodes_in_group("float_label"):
		var lab := l as Label3D
		if lab == null or not lab.is_inside_tree():
			continue
		if lab.get_meta("player", false):
			lab.visible = debug
			continue
		var to := lab.global_position - cp
		var dist := to.length()
		lab.visible = debug or (dist < 16.0 and (dist < 2.5 or fwd.dot(to / maxf(dist, 0.01)) > 0.975))
