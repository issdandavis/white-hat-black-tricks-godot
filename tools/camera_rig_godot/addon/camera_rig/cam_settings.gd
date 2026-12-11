class_name CamRigSettings
extends Resource
## Player-facing camera options (MIT, original). Save/load as JSON (default user://camera_settings.json), separate
## from save games and from InputConfig's controls_settings.json. Every field has a safe range; load() clamps.
## Accessibility: reduced_motion = no head-bob, no FOV kick, no camera roll, sway x0.35, no auto-recentre.

const PATH := "user://camera_settings.json"
const FOV_MIN := 55.0
const FOV_MAX := 95.0

@export var fov := 58.0                 ## vertical FOV in degrees for third person (slider FOV_MIN..FOV_MAX)
@export var fov_first_person := 72.0    ## vertical FOV in first person (wider = less sick for most people)
@export var mouse_sensitivity := 1.0    ## 1.0 = 0.022 deg per count (common FPS scale)
@export var pad_sensitivity := 1.0      ## multiplies pad_yaw_rate / pad_pitch_rate
@export var pad_yaw_rate := 200.0       ## degrees per second at full stick
@export var pad_pitch_rate := 130.0
@export var pad_deadzone := 0.18     ## matches LocoFeel.STICK_INNER
@export var pad_exponent := 1.6         ## 1 = linear, 2 = fine near centre (LocoFeel.LOOK_CURVE)
@export var pad_turn_boost := 1.5       ## extra yaw speed after holding the stick at the edge (1 = off)
@export var aim_sensitivity := 1.0      ## extra multiplier while aiming (on top of zoom scaling)
@export var zoom_scaled_aim := true     ## turn less per count when zoomed in, so the reticle feel stays the same
@export var invert_y := false
@export var invert_x := false
@export var head_bob := 0.5             ## 0 = off, 1 = full (first person only)
@export var fov_kick := 1.0             ## 0 = off; walk -> sprint widens the view by up to 7 degrees
@export var sway := 1.0                 ## aim sway scale (breath-hold still works at 0)
@export var reduced_motion := false
@export var auto_recenter := true       ## camera drifts behind you after you stop steering it (climb + board)
@export var recenter_delay := 1.2
@export var shoulder := 1               ## 1 = right shoulder, -1 = left
@export var fp_body := true             ## first person shows your own body/legs
@export var hold_to_aim := true         ## false = aim button toggles

func effective_head_bob() -> float:
	return 0.0 if reduced_motion else clampf(head_bob, 0.0, 1.0)

func effective_fov_kick() -> float:
	return 0.0 if reduced_motion else clampf(fov_kick, 0.0, 1.0)

func effective_sway() -> float:
	return clampf(sway, 0.0, 2.0) * (0.35 if reduced_motion else 1.0)

func effective_recenter() -> bool:
	return auto_recenter and not reduced_motion

func roll_allowed() -> bool:
	return not reduced_motion

func to_dict() -> Dictionary:
	var d := {}
	for p in get_property_list():
		if p["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			d[p["name"]] = get(p["name"])
	return d

func from_dict(d: Dictionary) -> void:
	var known := to_dict()
	for k in d:
		if known.has(k) and typeof(d[k]) in [TYPE_INT, TYPE_FLOAT, TYPE_BOOL]:
			var cur: Variant = known[k]
			if typeof(cur) == TYPE_BOOL:
				set(k, bool(d[k]))
			elif typeof(cur) == TYPE_INT:
				set(k, int(d[k]))
			else:
				set(k, float(d[k]))
	clamp_all()

func clamp_all() -> void:
	fov = clampf(fov, FOV_MIN, FOV_MAX)
	fov_first_person = clampf(fov_first_person, FOV_MIN, FOV_MAX)
	mouse_sensitivity = clampf(mouse_sensitivity, 0.05, 10.0)
	pad_sensitivity = clampf(pad_sensitivity, 0.1, 4.0)
	pad_yaw_rate = clampf(pad_yaw_rate, 30.0, 720.0)
	pad_pitch_rate = clampf(pad_pitch_rate, 30.0, 720.0)
	pad_deadzone = clampf(pad_deadzone, 0.0, 0.6)
	pad_exponent = clampf(pad_exponent, 1.0, 3.0)
	pad_turn_boost = clampf(pad_turn_boost, 1.0, 3.0)
	aim_sensitivity = clampf(aim_sensitivity, 0.1, 4.0)
	head_bob = clampf(head_bob, 0.0, 1.0)
	fov_kick = clampf(fov_kick, 0.0, 1.0)
	sway = clampf(sway, 0.0, 2.0)
	recenter_delay = clampf(recenter_delay, 0.2, 10.0)
	shoulder = -1 if shoulder < 0 else 1

func save(path := PATH) -> bool:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(to_dict(), "  "))
	return true

func load_file(path := PATH) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(d) != TYPE_DICTIONARY:
		return false
	from_dict(d)
	return true
