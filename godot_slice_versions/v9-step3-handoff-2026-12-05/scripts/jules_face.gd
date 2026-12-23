class_name JulesFace
extends Node
## Drives Jules's face on the 3D model (jules.glb).
## Proposed by Graphy 2 for Gamer Grok. Not applied to godot_slice.
##
## The glb has 39 blend shapes. The SAME names live on five meshes
## (Jules_Body, Jules_Brow_L, Jules_Brow_R, Jules_Lashes, Jules_Mouth),
## so brows, lashes, teeth and tongue follow the face. This node sets
## every shape on every one of those meshes at once.
##
## Use:
##   var face := JulesFace.new(); face.model_root = jules_glb_instance; add_child(face)
##   face.set_expression("smirk")      # neutral smirk laugh shock deadpan worried
##   face.say("No way. You hacked the vending machine?")   # rough lip flap from text
##   face.set_talk_level(0.6)          # or drive from an audio bus peak each frame
##   face.look_at_point(camera.global_position)

@export var model_root: Node3D
@export var blend_speed := 10.0          # how fast expressions ease in/out
@export var blink_every := Vector2(2.5, 6.0)
@export var max_eye_yaw_deg := 25.0
@export var max_eye_pitch_deg := 15.0

const EXPRESSIONS := ["neutral", "smirk", "laugh", "shock", "deadpan", "worried"]
## Letter -> viseme. Crude but reads fine at game camera distance.
const LETTER_VISEME := {
	"p": "PP", "b": "PP", "m": "PP", "f": "FF", "v": "FF",
	"t": "DD", "d": "DD", "k": "kk", "g": "kk", "c": "kk", "q": "kk", "x": "kk",
	"j": "CH", "s": "SS", "z": "SS", "n": "nn", "l": "nn", "r": "RR",
	"a": "aa", "e": "E", "i": "I", "y": "I", "o": "O", "u": "U", "w": "U", "h": "aa",
}

var expression := "neutral"
var _meshes: Array[MeshInstance3D] = []
var _target := {}        # shape name -> wanted weight
var _now := {}           # shape name -> current weight
var _blink_wait := 3.0
var _blink_t := -1.0
var _say_queue: Array = []   # [[viseme, seconds], ...]
var _say_t := 0.0
var _talk_level := 0.0
var _skel: Skeleton3D
var _eye_ids := [-1, -1]

func _ready() -> void:
	if model_root == null:
		model_root = get_parent() as Node3D
	_collect(model_root)
	_skel = _find_skeleton(model_root)
	if _skel:
		_eye_ids = [_skel.find_bone("eye.L"), _skel.find_bone("eye.R")]
	_blink_wait = randf_range(blink_every.x, blink_every.y)
	set_expression("neutral")

func _collect(n: Node) -> void:
	if n is MeshInstance3D and n.mesh and n.mesh.get_blend_shape_count() > 0:
		_meshes.append(n)
	for c in n.get_children():
		_collect(c)

func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for c in n.get_children():
		var s := _find_skeleton(c)
		if s:
			return s
	return null

## Names the glb actually has, e.g. for a debug menu.
func shape_names() -> PackedStringArray:
	var out := PackedStringArray()
	if _meshes.is_empty():
		return out
	var m := _meshes[0].mesh
	for i in m.get_blend_shape_count():
		out.append(String(m.get_blend_shape_name(i)))
	return out

func set_shape(shape: String, w: float) -> void:
	for mi in _meshes:
		var i := mi.find_blend_shape_by_name(shape)
		if i >= 0:
			mi.set_blend_shape_value(i, w)

func set_expression(name: String, amount := 1.0) -> void:
	expression = name
	for e in EXPRESSIONS:
		if e != "neutral":
			_target["exp_" + e] = amount if e == name else 0.0

## Rough lip sync from a dialogue line. Call when a text box starts.
func say(text: String, chars_per_sec := 14.0) -> void:
	_say_queue.clear()
	var step := 1.0 / chars_per_sec
	for ch in text.to_lower():
		if LETTER_VISEME.has(ch):
			_say_queue.append([LETTER_VISEME[ch], step])
		elif ch in " ,":
			_say_queue.append(["", step])
		elif ch in ".!?":
			_say_queue.append(["", step * 4.0])
	_say_t = 0.0

func stop_talking() -> void:
	_say_queue.clear()

## Amplitude lip flap, 0..1 (for voiced lines: feed an AudioEffectSpectrumAnalyzer peak).
func set_talk_level(level: float) -> void:
	_talk_level = clampf(level, 0.0, 1.0)

## Eyes follow a world point (camera, the NPC being talked to...).
## Works in skeleton space, so it doesn't care how the bones are oriented.
## The model faces +Z (glTF / Godot "model front").
var _look_target = null
func look_at_point(world_pos: Vector3) -> void:
	_look_target = world_pos

func stop_looking() -> void:
	_look_target = null

func _update_gaze() -> void:
	if not _skel:
		return
	var head_i := _skel.find_bone("head")
	for i in 2:
		var b: int = _eye_ids[i]
		if b < 0:
			continue
		var parent := _skel.get_bone_parent(b)
		var parent_g: Transform3D = _skel.get_bone_global_pose(parent)
		var rest_l: Transform3D = _skel.get_bone_rest(b)
		var eye_g := parent_g * rest_l                     # eye with no gaze, following the head
		if _look_target == null:
			_skel.set_bone_pose_rotation(b, rest_l.basis.get_rotation_quaternion())
			continue
		# where "straight ahead" points now: model front (+Z) carried by the head's motion
		var head_now: Basis = _skel.get_bone_global_pose(head_i).basis.orthonormalized()
		var head_rest: Basis = _skel.get_bone_global_rest(head_i).basis.orthonormalized()
		var fwd: Vector3 = (head_now * head_rest.inverse() * Vector3(0, 0, 1)).normalized()
		var target_s: Vector3 = _skel.global_transform.affine_inverse() * (_look_target as Vector3)
		var dir: Vector3 = (target_s - eye_g.origin).normalized()
		# clamp: split into yaw/pitch relative to fwd
		var right := Vector3.UP.cross(fwd).normalized()
		var up := fwd.cross(right).normalized()
		var yaw := clampf(atan2(dir.dot(right), dir.dot(fwd)), -deg_to_rad(max_eye_yaw_deg), deg_to_rad(max_eye_yaw_deg))
		var pitch := clampf(asin(clampf(dir.dot(up), -1.0, 1.0)), -deg_to_rad(max_eye_pitch_deg), deg_to_rad(max_eye_pitch_deg))
		var q := Quaternion(up, yaw) * Quaternion(right, -pitch)
		var new_g := Transform3D(Basis(q) * eye_g.basis, eye_g.origin)
		var new_l := parent_g.affine_inverse() * new_g
		_skel.set_bone_pose_rotation(b, new_l.basis.orthonormalized().get_rotation_quaternion())

func _process(delta: float) -> void:
	# blinks
	_blink_wait -= delta
	if _blink_wait <= 0.0 and _blink_t < 0.0:
		_blink_t = 0.0
	var blink := 0.0
	if _blink_t >= 0.0:
		_blink_t += delta
		blink = 1.0 - absf(_blink_t / 0.07 - 1.0)   # 0.07 s shut, 0.07 s open
		if _blink_t >= 0.14:
			_blink_t = -1.0
			blink = 0.0
			_blink_wait = randf_range(blink_every.x, blink_every.y)
	if expression == "laugh":
		blink = maxf(blink, 0.35)   # happy squint
	_target["blink_L"] = blink
	_target["blink_R"] = blink

	# visemes
	for v in LETTER_VISEME.values():
		_target["viseme_" + v] = 0.0
	if not _say_queue.is_empty():
		_say_t += delta
		while not _say_queue.is_empty() and _say_t >= _say_queue[0][1]:
			_say_t -= _say_queue[0][1]
			_say_queue.pop_front()
		if not _say_queue.is_empty() and _say_queue[0][0] != "":
			_target["viseme_" + _say_queue[0][0]] = 0.8
	_target["fx_jaw_open"] = _talk_level * 0.6

	# ease every shape toward its target
	var k := 1.0 - exp(-blend_speed * delta)
	for shape in _target:
		var speed_k := 1.0 if shape.begins_with("blink") else k
		var cur: float = _now.get(shape, 0.0)
		var nxt := lerpf(cur, _target[shape], speed_k if not shape.begins_with("viseme") else minf(1.0, k * 2.5))
		if absf(nxt - cur) > 0.0005 or not _now.has(shape):
			_now[shape] = nxt
			set_shape(shape, nxt)

	# gaze
	_update_gaze()
