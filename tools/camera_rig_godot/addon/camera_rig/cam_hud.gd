class_name CamRigHud
extends Control
## Minimal camera HUD (MIT, original): aim reticle that shows sway, a breath ring while aiming (theHunter-style
## steadiness feedback), and a BotW-style stamina ring beside the reticle while climbing (only when the host gives
## a stamina value). Hidden pieces draw nothing. Colours: soft white + Jules coral accent; low = warm red.
##   var hud := CamRigHud.new(); hud.rig = rig; canvas_layer.add_child(hud)

var rig: CameraRig
var show_mode_label := false            ## debug / verify screenshots
var reticle_color := Color(1, 1, 1, 0.9)
var accent := Color(1.0, 0.42, 0.36)
var low := Color(0.95, 0.25, 0.2)
var ring_back := Color(0, 0, 0, 0.35)

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)   # also sets the size (a CanvasLayer has no rect)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _process(_d: float) -> void:
	queue_redraw()

func _draw() -> void:
	if rig == null or rig.camera == null:
		return
	var c := size / 2.0
	var st := rig.get_state()
	if rig.aiming:
		# the shot goes where the camera centre points; sway moves the whole view, so the reticle stays centred and
		# a faint ghost dot shows the drift direction for readability
		var half_h := size.y / 2.0
		var px_per_rad := half_h / tan(deg_to_rad(rig.camera.fov) / 2.0)
		var drift := Vector2(-rig.get_sway().x, -rig.get_sway().y) * px_per_rad
		draw_circle(c + drift * 3.0, 2.0, Color(1, 1, 1, 0.25))
		var gap := 6.0 + 10.0 * clampf(rig.heart, 0.0, 1.0)
		for d in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
			draw_line(c + d * gap, c + d * (gap + 9.0), reticle_color, 2.0, true)
		draw_circle(c, 2.0, accent)
		var air := float(st["breath_air"])
		var col := accent if bool(st["breath_holding"]) else (low if air < 0.3 else Color(1, 1, 1, 0.75))
		_ring(c + Vector2(34, 26), 11.0, air, col)
	elif rig.mode == CamRigModes.FIRST_PERSON:
		draw_circle(c, 2.0, Color(1, 1, 1, 0.55))
	if rig.mode == CamRigModes.CLIMB and rig.hud_stamina >= 0.0:
		var s := clampf(rig.hud_stamina, 0.0, 1.0)
		_ring(c + Vector2(size.x * 0.08, -size.y * 0.04), 18.0, s, Color(0.45, 0.95, 0.55) if s > 0.3 else low)
	if show_mode_label:
		var f := get_theme_default_font()
		var label := "%s%s  |  shoulder %s  |  fov %.0f" % [str(st["mode"]).to_upper().replace("_", " "),
			"  +AIM" if rig.aiming else "", "R" if int(st["shoulder"]) > 0 else "L", float(st["fov"])]
		if str(st["framed"]) != "":
			label += "  |  " + str(st["framed"])
		if rig.settings.reduced_motion:
			label += "  |  reduced motion"
		draw_rect(Rect2(Vector2(12, 12), Vector2(f.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 20, 32)), Color(0, 0, 0, 0.45))
		draw_string(f, Vector2(22, 34), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 1, 1))

func _ring(at: Vector2, r: float, frac: float, col: Color) -> void:
	draw_arc(at, r, 0, TAU, 40, ring_back, 5.0, true)
	if frac > 0.001:
		draw_arc(at, r, -PI / 2, -PI / 2 + TAU * frac, 40, col, 5.0, true)
