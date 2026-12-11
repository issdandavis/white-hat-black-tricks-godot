## GodfatherCutsceneRig: reusable PG conversation/cutscene camera + practical-light rig (Graphy 2 World Graphics Kit,
## ours; Dec 10). Staging borrowed from The Godfather (2006) game's walk-in backroom talks and Gordon Willis's film look:
## one warm practical TOP light over the table (eyes may fall into shadow), a weak COOL exterior fill from the window or
## door side, no flat front fill, eye-level lens, slow handheld breath.
##
## Presets (all computed from the two speakers' head positions, so they work at any table, booth, counter or doorway):
##   over_shoulder_a   behind A's shoulder, B framed on the opposite third (A's shoulder soft in the foreground)
##   over_shoulder_b   mirror of the above
##   table_two_shot    side-on two-shot across the table from `open_side`, both faces in profile / three-quarter
##   doorway_reveal    from `doorway_marker` (or exterior side), slow 4 s push-in toward the pair
## API:
##   play_shot(preset: StringName, speaker_a: Node3D, speaker_b: Node3D, blend := -1.0) -> bool
##   stop()                         hand the view back to the camera that was current before
##   presets() -> PackedStringArray
##   signal shot_started(preset)
## speaker_a / speaker_b: any Node3D at HEAD height (a Marker3D, a Skeleton head attachment, or a character root - then
## set `head_offset` to lift it). The rig never moves the speakers. Lights: if `practical_light` is set (e.g. the booth's
## BoothKeyTop) the rig scales it by `key_boost` while active; otherwise it parks its own warm top SpotLight3D over the
## midpoint. Its cool fill spot sits on `exterior_dir`. Both are hidden while no shot plays.
class_name WKGodfatherCutsceneRig
extends Node3D

signal shot_started(preset: StringName)

const PRESETS := {
	"over_shoulder_a": {"fov": 38.0, "back": 0.55, "side": 0.62, "up": 0.26, "look_bias": 0.12},
	"over_shoulder_b": {"fov": 38.0, "back": 0.55, "side": -0.62, "up": 0.26, "look_bias": 0.12},
	"table_two_shot": {"fov": 40.0, "dist_k": 1.25, "dist_min": 2.1, "up": 0.02},
	"doorway_reveal": {"fov": 50.0, "fov_end": 42.0, "push": 0.9, "push_time": 4.0, "up": 0.0},
}

@export var open_side := Vector3(0, 0, 1)          # world-space side of the table the two-shot looks from
@export var exterior_dir := Vector3(1, 0, 0)       # where cool exterior light comes from (window / door)
@export var doorway_marker: Node3D                 # camera spot for doorway_reveal (optional)
@export var practical_light: Light3D               # existing warm practical (optional)
@export var head_offset := 0.0                     # lift if speakers are feet-level nodes
@export var blend_time := 0.6                      # seconds of eased move between shots (0 = hard cut)
@export_range(0.0, 2.0) var sway_amount := 1.0     # handheld micro-sway multiplier (0 = locked off)
@export var key_boost := 1.25
@export var key_color := Color("#FFB25E")          # warm practical (amber)
@export var fill_color := Color("#8FB0FF")         # cool exterior
@export var fill_energy := 0.9

var camera: Camera3D
var key_light: SpotLight3D
var fill_light: SpotLight3D
var current_preset: StringName = &""
var _prev_camera: Camera3D
var _base := Transform3D()
var _from := Transform3D()
var _t := 0.0
var _blend := 0.0
var _push := Vector3.ZERO
var _push_time := 0.0
var _fov0 := 40.0
var _fov1 := 40.0
var _seed := 0.0
var _practical_base := -1.0

func _ready() -> void:
	camera = Camera3D.new(); camera.name = "CutsceneCamera"; camera.near = 0.05; camera.far = 600.0; add_child(camera)
	camera.top_level = true
	key_light = SpotLight3D.new(); key_light.name = "RigKeyTop"; key_light.top_level = true
	key_light.light_color = key_color; key_light.light_energy = 6.0; key_light.spot_range = 3.6; key_light.spot_angle = 50.0
	key_light.shadow_enabled = true; key_light.visible = false; add_child(key_light)
	fill_light = SpotLight3D.new(); fill_light.name = "RigCoolFill"; fill_light.top_level = true
	fill_light.light_color = fill_color; fill_light.light_energy = fill_energy; fill_light.spot_range = 8.0; fill_light.spot_angle = 35.0
	fill_light.shadow_enabled = false; fill_light.visible = false; add_child(fill_light)
	_seed = float(get_instance_id() % 1000)
	set_process(false)

func presets() -> PackedStringArray: return PackedStringArray(PRESETS.keys())

func _head(n: Node3D) -> Vector3: return n.global_position + Vector3(0, head_offset, 0)

## Frame a shot. Returns false (and changes nothing) for an unknown preset or a missing speaker.
func play_shot(preset: StringName, speaker_a: Node3D, speaker_b: Node3D, blend := -1.0) -> bool:
	if not PRESETS.has(String(preset)) or speaker_a == null or speaker_b == null: return false
	if camera == null: _ready()
	var P: Dictionary = PRESETS[String(preset)]
	var a := _head(speaker_a); var b := _head(speaker_b); var mid := (a + b) * 0.5
	var ab := b - a; ab.y = 0.0
	if ab.length() < 0.01: ab = Vector3(1, 0, 0)
	var dir := ab.normalized()
	var side := open_side - dir * open_side.dot(dir); side.y = 0.0
	if side.length() < 0.01: side = Vector3(-dir.z, 0, dir.x)
	side = side.normalized()
	var pos := Vector3.ZERO; var look := mid
	_push = Vector3.ZERO; _push_time = 0.0
	_fov0 = P.fov; _fov1 = P.fov
	match String(preset):
		"over_shoulder_a", "over_shoulder_b":
			var from := a if preset == &"over_shoulder_a" else b
			var to := b if preset == &"over_shoulder_a" else a
			var d := (to - from); d.y = 0.0; d = d.normalized()
			var right := d.cross(Vector3.UP).normalized()
			# keep the shoulder on the open side so the camera never ends up inside the booth back
			var s: float = P.side
			if signf(right.dot(side)) != signf(s): right = -right
			pos = from - d * P.back + right * absf(s) + Vector3(0, P.up, 0)
			look = to + Vector3(0, -0.04, 0) - right * float(P.look_bias)
		"table_two_shot":
			var dist := maxf(float(P.dist_min), ab.length() * float(P.dist_k))
			pos = mid + side * dist + Vector3(0, P.up, 0)
			look = mid + Vector3(0, -0.06, 0)
		"doorway_reveal":
			if doorway_marker: pos = doorway_marker.global_position
			else: pos = mid + exterior_dir.normalized() * 3.2 + Vector3(0, 0.45, 0)
			look = mid + Vector3(0, -0.1, 0)
			_push = (look - pos).normalized() * float(P.push); _push_time = float(P.push_time); _fov1 = P.fov_end
	var target := Transform3D(Basis(), pos).looking_at(look, Vector3.UP)
	var bt := blend_time if blend < 0.0 else blend
	_from = camera.global_transform if (current_preset != &"" and bt > 0.0) else target
	_base = target; _blend = bt if current_preset != &"" else 0.0; _t = 0.0
	if current_preset == &"":
		var vp := get_viewport()
		_prev_camera = vp.get_camera_3d() if vp else null
	camera.fov = _fov0; camera.global_transform = target; camera.current = true
	_place_lights(mid, side)
	current_preset = preset
	set_process(true)
	shot_started.emit(preset)
	return true

func _place_lights(mid: Vector3, side: Vector3) -> void:
	if practical_light:
		if _practical_base < 0.0: _practical_base = practical_light.light_energy
		practical_light.light_energy = _practical_base * key_boost
		key_light.visible = false
	else:
		key_light.global_transform = Transform3D(Basis(), mid + Vector3(0, 1.0, 0)).looking_at(mid - Vector3(0, 1.0, 0) + side * 0.001, Vector3.FORWARD)
		key_light.visible = true
	var ex := exterior_dir.normalized() if exterior_dir.length() > 0.01 else side
	fill_light.global_transform = Transform3D(Basis(), mid + ex * 3.0 + Vector3(0, 1.1, 0)).looking_at(mid, Vector3.UP)
	fill_light.visible = true

func stop() -> void:
	set_process(false); current_preset = &""
	key_light.visible = false; fill_light.visible = false
	if practical_light and _practical_base >= 0.0: practical_light.light_energy = _practical_base
	_practical_base = -1.0
	if _prev_camera and is_instance_valid(_prev_camera): _prev_camera.current = true
	camera.current = false

func _process(delta: float) -> void:
	_t += delta
	var base := _base
	if _push_time > 0.0:
		var k := clampf(_t / _push_time, 0.0, 1.0); k = k * k * (3.0 - 2.0 * k)
		base.origin += _push * k; camera.fov = lerpf(_fov0, _fov1, k)
	if _blend > 0.0 and _t < _blend:
		var e := _t / _blend; e = e * e * (3.0 - 2.0 * e)
		base = _from.interpolate_with(base, e)
	# handheld breath: two slow incommensurate sines per axis, ~0.25 deg / 4 mm at sway_amount 1
	var s := _seed + _t
	var yaw := (sin(s * 0.53) * 0.6 + sin(s * 1.31) * 0.4) * 0.0044 * sway_amount
	var pitch := (sin(s * 0.71 + 1.3) * 0.6 + sin(s * 1.7) * 0.4) * 0.0035 * sway_amount
	var roll := sin(s * 0.37 + 2.1) * 0.0022 * sway_amount
	var off := Vector3(sin(s * 0.45), sin(s * 0.62 + 0.7), 0.0) * 0.004 * sway_amount
	var b := base.basis * Basis.from_euler(Vector3(pitch, yaw, roll))
	camera.global_transform = Transform3D(b, base.origin + base.basis * off)
