extends Node3D

## Root controller for "A Day at the Skatepark" PNW Harbor End environment showcase.
## Keys: 1 = Morning · 2 = Golden Hour · 3 = Dusk · C = Cycle Camera · Space = Smooth Day Cycle

var builder: SkateparkBuilder
var time_ctrl: SkateparkTimeController
var cameras: Array[Camera3D] = []
var camera_names: Array[String] = []
var cam_idx: int = 0
var auto_cycle: bool = false
var hud_label: Label

func _ready() -> void:
	time_ctrl = SkateparkTimeController.new()
	time_ctrl.name = "SkateparkTimeController"
	add_child(time_ctrl)

	builder = SkateparkBuilder.new()
	builder.name = "SkateparkBuilder"
	add_child(builder)
	builder.build_park(time_ctrl)

	_setup_cameras()
	_setup_hud()
	time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.MORNING)
	_select_camera(0)

func _setup_cameras() -> void:
	var specs := [
		["Hero_Overview",     Vector3(-14.2, 6.2, 23.8),  Vector3( -4.2, 1.4,  -5.2), 48.0],
		["Shack_And_Crowd",   Vector3( -9.8, 2.35, 19.2), Vector3(-18.4, 1.75, 10.4), 48.0],
		["Bowl_Waterfront",   Vector3(-17.8, 3.4,  2.8),  Vector3( -6.0, 0.8, -14.0), 48.0],
		["Curved_Logs_Line",  Vector3(  5.2, 3.2,  4.8),  Vector3( 13.5, 1.3, -11.5), 46.0],
		["Seawall_Promenade", Vector3( 19.5, 2.9,-17.8),  Vector3( -8.0, 1.4, -18.5), 48.0],
	]
	for sp in specs:
		var cam := Camera3D.new()
		cam.name = sp[0]
		cam.fov = sp[3]
		cam.near = 0.1
		cam.far = 1600.0
		add_child(cam)
		cam.look_at_from_position(sp[1], sp[2], Vector3.UP)
		cameras.append(cam)
		camera_names.append(sp[0])

func _setup_hud() -> void:
	var cl := CanvasLayer.new()
	cl.name = "HUD"
	add_child(cl)
	var panel := PanelContainer.new()
	panel.position = Vector2(16, 16)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.09, 0.12, 0.68)
	sb.corner_radius_top_left = 6
	sb.corner_radius_top_right = 6
	sb.corner_radius_bottom_left = 6
	sb.corner_radius_bottom_right = 6
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	panel.add_theme_stylebox_override("panel", sb)
	cl.add_child(panel)

	hud_label = Label.new()
	hud_label.add_theme_font_size_override("font_size", 14)
	hud_label.add_theme_color_override("font_color", Color(0.95, 0.94, 0.90))
	panel.add_child(hud_label)

func _select_camera(idx: int) -> void:
	cam_idx = posmod(idx, cameras.size())
	cameras[cam_idx].current = true
	_update_hud()

func _update_hud() -> void:
	if hud_label == null:
		return
	hud_label.text = "HARBOR END SKATEPARK · %s\nCam: %s  |  [1] Morning  [2] Golden Hour  [3] Dusk  [C] Camera  [Space] Cycle" % [
		time_ctrl.get_time_label(),
		camera_names[cam_idx],
	]

func set_hud_visible(v: bool) -> void:
	var cl := get_node_or_null("HUD")
	if cl != null:
		cl.visible = v

func _process(delta: float) -> void:
	if auto_cycle:
		var next_t := fmod(time_ctrl.current_t + delta * 0.08, 1.0)
		time_ctrl.set_time_t(next_t)
		_update_hud()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1:
				auto_cycle = false
				time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.MORNING)
				_update_hud()
			KEY_2:
				auto_cycle = false
				time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
				_update_hud()
			KEY_3:
				auto_cycle = false
				time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.DUSK)
				_update_hud()
			KEY_C:
				_select_camera(cam_idx + 1)
			KEY_SPACE:
				auto_cycle = not auto_cycle
