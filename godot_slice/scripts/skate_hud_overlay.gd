class_name SkateHudOverlay
extends Control
## Sleek glowing-cyan holographic skate HUD overlay when riding (Front St, Cafe Row & Skatepark).
## Keeps all existing protected HUD strings untouched and hides cleanly on foot or in interiors.

const CYAN := Color(0.0, 0.94, 1.0, 1.0)
const CYAN_SOFT := Color(0.45, 0.97, 1.0, 0.92)
const CYAN_DIM := Color(0.0, 0.62, 0.78, 0.45)
const MINT := Color(0.28, 1.0, 0.78, 1.0)
const GLASS := Color(0.02, 0.06, 0.11, 0.72)

var main: Node
var _card_top: PanelContainer
var _lbl_slot: Label
var _lbl_loc: Label

var _callout_box: PanelContainer
var _lbl_trick: Label
var _lbl_combo_sub: Label
var _callout_t: float = 0.0
var _callout_text: String = ""
var _callout_sub: String = ""

var _card_speed: PanelContainer
var _lbl_mph: Label
var _lbl_combo: Label
var _speed_bars: Array[ColorRect] = []
var _energy_fill: ColorRect

func setup(m: Node) -> SkateHudOverlay:
	main = m
	name = "SkateHudOverlay"
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_ui()
	visible = false
	return self

func _glass_box(accent_left := false, radius := 8) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = GLASS
	sb.border_color = Color(0.0, 0.88, 1.0, 0.62)
	sb.border_width_left = 4 if accent_left else 1
	sb.border_width_right = 1
	sb.border_width_top = 1
	sb.border_width_bottom = 1
	sb.corner_radius_top_left = radius
	sb.corner_radius_top_right = radius
	sb.corner_radius_bottom_left = radius
	sb.corner_radius_bottom_right = radius
	sb.shadow_color = Color(0.0, 0.85, 1.0, 0.18)
	sb.shadow_size = 8
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb

func _neon_label(size: int, col: Color, outline_col := Color(0.0, 0.25, 0.35, 0.95), outline_sz := 4) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", outline_col)
	l.add_theme_constant_override("outline_size", outline_sz)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _build_ui() -> void:
	# 1. Top-left Mission / Schedule Card
	_card_top = PanelContainer.new()
	_card_top.anchor_left = 0.0
	_card_top.anchor_top = 0.0
	_card_top.offset_left = 20
	_card_top.offset_top = 18
	_card_top.add_theme_stylebox_override("panel", _glass_box(true, 6))
	_card_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_card_top)

	var top_vb := VBoxContainer.new()
	top_vb.add_theme_constant_override("separation", 2)
	top_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card_top.add_child(top_vb)

	_lbl_slot = _neon_label(14, CYAN, Color(0.0, 0.15, 0.22, 0.9), 3)
	_lbl_slot.text = "GOLDEN HOUR  ·  CAFE ROW HANGOUT"
	top_vb.add_child(_lbl_slot)

	_lbl_loc = _neon_label(12, Color(0.86, 0.96, 1.0, 0.92), Color(0.01, 0.05, 0.1, 0.85), 2)
	_lbl_loc.text = "FRONT ST  ·  STIFF TRUCKS [U]  ·  TECH MOLD [Y]"
	top_vb.add_child(_lbl_loc)

	# 2. Upper-center Bold Mid-Air Trick & Combo Callout
	_callout_box = PanelContainer.new()
	_callout_box.anchor_left = 0.5
	_callout_box.anchor_right = 0.5
	_callout_box.anchor_top = 0.12
	_callout_box.offset_left = -190
	_callout_box.offset_right = 190
	var csb := _glass_box(false, 10)
	csb.bg_color = Color(0.01, 0.08, 0.14, 0.64)
	csb.border_color = Color(0.0, 0.96, 1.0, 0.85)
	csb.border_width_top = 2
	csb.border_width_bottom = 2
	csb.shadow_size = 12
	_callout_box.add_theme_stylebox_override("panel", csb)
	_callout_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_callout_box.visible = false
	add_child(_callout_box)

	var cvb := VBoxContainer.new()
	cvb.alignment = BoxContainer.ALIGNMENT_CENTER
	cvb.add_theme_constant_override("separation", 2)
	cvb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_callout_box.add_child(cvb)

	_lbl_trick = _neon_label(28, Color(0.92, 1.0, 1.0, 1.0), Color(0.0, 0.62, 0.82, 0.95), 6)
	_lbl_trick.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cvb.add_child(_lbl_trick)

	_lbl_combo_sub = _neon_label(14, CYAN_SOFT, Color(0.0, 0.2, 0.3, 0.9), 3)
	_lbl_combo_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cvb.add_child(_lbl_combo_sub)

	# 3. Bottom-right Digital Speedometer + Energy & Combo Meter
	_card_speed = PanelContainer.new()
	_card_speed.anchor_left = 1.0
	_card_speed.anchor_right = 1.0
	_card_speed.anchor_top = 1.0
	_card_speed.anchor_bottom = 1.0
	_card_speed.offset_left = -246
	_card_speed.offset_right = -20
	_card_speed.offset_top = -126
	_card_speed.offset_bottom = -20
	_card_speed.add_theme_stylebox_override("panel", _glass_box(false, 10))
	_card_speed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_card_speed)

	var svb := VBoxContainer.new()
	svb.add_theme_constant_override("separation", 6)
	svb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card_speed.add_child(svb)

	var top_row := HBoxContainer.new()
	top_row.add_theme_constant_override("separation", 8)
	top_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	svb.add_child(top_row)

	_lbl_mph = _neon_label(26, CYAN, Color(0.0, 0.22, 0.32, 0.95), 5)
	_lbl_mph.text = "0.0 MPH"
	_lbl_mph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_row.add_child(_lbl_mph)

	_lbl_combo = _neon_label(15, MINT, Color(0.0, 0.22, 0.18, 0.95), 3)
	_lbl_combo.text = "FLOW READY"
	_lbl_combo.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	top_row.add_child(_lbl_combo)

	# Segmented glowing cyan speed bar (12 segments)
	var seg_row := HBoxContainer.new()
	seg_row.add_theme_constant_override("separation", 4)
	seg_row.custom_minimum_size = Vector2(0, 10)
	seg_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	svb.add_child(seg_row)
	_speed_bars.clear()
	for i in 12:
		var seg := ColorRect.new()
		seg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		seg.custom_minimum_size = Vector2(10, 10)
		seg.color = CYAN_DIM
		seg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		seg_row.add_child(seg)
		_speed_bars.append(seg)

	# Energy / Flow meter
	var e_row := HBoxContainer.new()
	e_row.add_theme_constant_override("separation", 8)
	e_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	svb.add_child(e_row)

	var e_lbl := _neon_label(11, CYAN_SOFT, Color(0.0, 0.12, 0.18, 0.9), 2)
	e_lbl.text = "FLOW"
	e_row.add_child(e_lbl)

	var e_bg := ColorRect.new()
	e_bg.color = Color(0.02, 0.14, 0.20, 0.85)
	e_bg.custom_minimum_size = Vector2(146, 7)
	e_bg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	e_bg.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	e_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	e_row.add_child(e_bg)

	_energy_fill = ColorRect.new()
	_energy_fill.color = MINT
	_energy_fill.anchor_left = 0.0
	_energy_fill.anchor_top = 0.0
	_energy_fill.anchor_bottom = 1.0
	_energy_fill.anchor_right = 0.85
	_energy_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	e_bg.add_child(_energy_fill)

func show_callout(title: String, sub: String = "", duration: float = 2.0) -> void:
	_callout_text = title.to_upper()
	_callout_sub = sub.to_upper()
	_callout_t = duration
	_lbl_trick.text = _callout_text
	_lbl_combo_sub.text = _callout_sub
	_lbl_combo_sub.visible = _callout_sub != ""
	_callout_box.visible = true

func on_skate_event(kind: String, info: Dictionary) -> void:
	if main == null or main.player == null:
		return
	var pl = main.player
	match kind:
		"trick":
			var tn: String = str(info.get("name", info.get("trick", "TRICK")))
			var pts: int = int(info.get("pts", 150))
			show_callout(tn, "+%d PTS  ·  x%d COMBO" % [pts, maxi(1, pl.combo_names.size())], 1.8)
		"grind_start":
			var gn: String = str(info.get("name", "50-50 GRIND"))
			show_callout(gn, "RAIL LOCKED  ·  HOLD BALANCE", 1.6)
		"land":
			if pl.combo_names.size() >= 1 and pl.combo_pts > 0:
				var last_t: String = str(pl.combo_names.back()) if not pl.combo_names.is_empty() else "CLEAN LANDING"
				show_callout(last_t, "COMBO x%d  ·  +%d PTS" % [pl.combo_names.size(), pl.combo_pts], 2.0)
		"pop":
			if _callout_t <= 0.2:
				show_callout("OLLIE", "AIR TIME", 0.9)
		"bail":
			show_callout("BAIL", "RECOVER & PUSH", 1.1)
		"powerslide":
			show_callout("POWERSLIDE", "BREAKING TRACTION  ·  SCRUBBING SPEED", 0.9)

func tick(delta: float) -> void:
	if main == null or main.player == null:
		visible = false
		return
	var pl = main.player
	var riding: bool = pl.board_state == "ride" and not pl.seated
	var parent_vis: bool = get_parent().visible if get_parent() is CanvasItem else true
	visible = riding and parent_vis
	if not visible:
		return

	# Speedometer (m/s -> MPH)
	var spd_ms: float = maxf(float(pl.speed), Vector2(pl.velocity.x, pl.velocity.z).length())
	var mph: float = spd_ms * 2.23694
	_lbl_mph.text = "%4.1f MPH" % mph
	var norm_spd: float = clampf(spd_ms / 11.0, 0.0, 1.0)
	var lit: int = int(round(norm_spd * float(_speed_bars.size())))
	for i in _speed_bars.size():
		if i < lit:
			_speed_bars[i].color = MINT if i >= 9 else CYAN
		else:
			_speed_bars[i].color = CYAN_DIM

	# Combo & Energy / Flow meter
	var c_count: int = pl.combo_names.size()
	var c_pts: int = int(pl.combo_pts)
	if c_count > 0 and c_pts > 0:
		_lbl_combo.text = "x%d  ·  %d PTS" % [c_count, c_pts]
		_lbl_combo.add_theme_color_override("font_color", MINT)
	elif not pl.grinding.is_empty():
		_lbl_combo.text = "GRINDING"
		_lbl_combo.add_theme_color_override("font_color", CYAN)
	else:
		_lbl_combo.text = "CARVE FLOW"
		_lbl_combo.add_theme_color_override("font_color", CYAN_SOFT)

	var flow_frac: float = clampf(0.35 + norm_spd * 0.45 + minf(float(c_count) * 0.10, 0.20), 0.12, 1.0)
	_energy_fill.anchor_right = flow_frac

	# Top-left Mission / Schedule Card
	var clock_s: String = main.clock.clock_text() if main.get("clock") != null else "18:00"
	var slot_label: String = "HARBOR END SESSION"
	if main.get("living_routine") != null:
		var sl: Dictionary = main.living_routine.current_slot()
		slot_label = str(sl.get("label", slot_label)).to_upper()
	_lbl_slot.text = "%s  ·  %s" % [clock_s, slot_label]
	var dist_name: String = str(main.district_at(pl.global_position)).to_upper() if main.has_method("district_at") else "FRONT ST"
	var truck_s: String = str(pl.get_truck_preset()).to_upper() if pl.has_method("get_truck_preset") else "STIFF"
	var mold_s: String = str(pl.get_trick_mold_preset()).to_upper() if pl.has_method("get_trick_mold_preset") else "TECH"
	_lbl_loc.text = "%s  ·  TRUCKS: %s [U]  ·  MOLD: %s [Y]" % [dist_name, truck_s, mold_s]

	# Mid-air / Trick callout decay
	if _callout_t > 0.0:
		_callout_t = maxf(_callout_t - delta, 0.0)
		_callout_box.visible = _callout_t > 0.0
		_callout_box.modulate.a = clampf(_callout_t / 0.35, 0.0, 1.0)
	elif pl.trick_timer > 0.0 and pl.trick_text != "":
		show_callout(pl.trick_text, "COMBO x%d  ·  %d PTS" % [maxi(1, c_count), c_pts], minf(pl.trick_timer, 1.5))
	else:
		_callout_box.visible = false
