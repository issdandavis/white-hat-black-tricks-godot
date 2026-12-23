class_name SkateparkBlendBridge
extends RefCounted

## Drop-in helper for skatepark_mocap_blends.json (schema skatepark_mocap_blends/v1).
## MIT License (original work for White Hat, Black Tricks).
##
## The table stores, per skate state, a 20-DOF pose clip (motion_packs joint order,
## radians) and, per legal transition, pre-blended frames. Poses are returned as
## dictionaries {dof_name: radians}; use DOF_TO_BONE to map them onto the
## Unreal/Mannequin-named hero rig (pelvis, spine_01, thigh_l, calf_l, ...).
##
## Usage:
##   var bridge := SkateparkBlendBridge.new()
##   bridge.load_table("res://ml/skatepark_mocap_blends.json")
##   bridge.request_state("cruise")
##   var pose: Dictionary = bridge.advance(delta)

const SCHEMA := "skatepark_mocap_blends/v1"

const DOF_TO_BONE := {
	"waist_pitch": "pelvis", "waist_roll": "pelvis", "waist_yaw": "pelvis",
	"spine_pitch": "spine_01", "spine_roll": "spine_01",
	"neck_pitch": "neck_01",
	"shoulder_l_pitch": "upperarm_l", "shoulder_l_roll": "upperarm_l",
	"shoulder_r_pitch": "upperarm_r", "shoulder_r_roll": "upperarm_r",
	"elbow_l": "lowerarm_l", "elbow_r": "lowerarm_r",
	"hip_l_pitch": "thigh_l", "hip_l_roll": "thigh_l",
	"hip_r_pitch": "thigh_r", "hip_r_roll": "thigh_r",
	"knee_l": "calf_l", "knee_r": "calf_r",
	"ankle_l": "foot_l", "ankle_r": "foot_r",
}

var loaded: bool = false
var dof_names: PackedStringArray = PackedStringArray()
var states: Dictionary = {}
var transitions: Dictionary = {}   # "from>to" -> transition dictionary
var fps: float = 30.0

var state: String = "idle"
var state_time: float = 0.0
var _blend: Dictionary = {}
var _blend_time: float = 0.0
var _queue: Array = []


func load_table(path: String = "res://ml/skatepark_mocap_blends.json") -> bool:
	if not FileAccess.file_exists(path):
		push_error("SkateparkBlendBridge: file not found: " + path)
		return false
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(data) != TYPE_DICTIONARY:
		push_error("SkateparkBlendBridge: invalid JSON in " + path)
		return false
	var d: Dictionary = data
	if String(d.get("schema", "")) != SCHEMA:
		push_error("SkateparkBlendBridge: unexpected schema in " + path)
		return false
	dof_names = PackedStringArray(d["dof_names"])
	states = d["states"]
	fps = float(d.get("fps", 30.0))
	transitions.clear()
	for t in d["transitions"]:
		transitions[String(t["from"]) + ">" + String(t["to"])] = t
	loaded = true
	state = "idle" if states.has("idle") else String(states.keys()[0])
	state_time = 0.0
	_blend = {}
	_queue = []
	return true


func is_legal(from_state: String, to_state: String) -> bool:
	return transitions.has(from_state + ">" + to_state)


func legal_targets(from_state: String = "") -> Array:
	var src: String = from_state if from_state != "" else state
	var out: Array = []
	for k in transitions.keys():
		var parts: PackedStringArray = String(k).split(">")
		if parts[0] == src:
			out.append(parts[1])
	out.sort()
	return out


## Ask to move to a new state. Returns false if no legal transition exists.
func request_state(to_state: String) -> bool:
	if not loaded or not states.has(to_state):
		return false
	var src: String = String(_blend["to"]) if not _blend.is_empty() else state
	if src == to_state:
		return true
	var key: String = src + ">" + to_state
	if not transitions.has(key):
		return false
	if _blend.is_empty():
		_start_blend(transitions[key])
	else:
		_queue.append(key)
	return true


func _start_blend(t: Dictionary) -> void:
	_blend = t
	_blend_time = 0.0


func _frames_pose(frames: Array, idx: int) -> Dictionary:
	var f: Array = frames[clampi(idx, 0, frames.size() - 1)]
	var out: Dictionary = {}
	for i in range(dof_names.size()):
		out[dof_names[i]] = float(f[i])
	return out


## Sample a state's own clip at time t (loops wrap, one-shots hold the last frame).
func sample_state(state_name: String, t: float) -> Dictionary:
	var s: Dictionary = states[state_name]
	var frames: Array = s["q"]
	var n: int = frames.size()
	var f: float = t * float(s.get("fps", fps))
	if bool(s.get("loop", false)):
		f = fposmod(f, float(n))
	var i0: int = int(floor(f))
	var i1: int = i0 + 1
	if bool(s.get("loop", false)):
		i1 = i1 % n
	var a: float = f - floor(f)
	var p0: Dictionary = _frames_pose(frames, mini(i0, n - 1))
	var p1: Dictionary = _frames_pose(frames, mini(i1, n - 1))
	var out: Dictionary = {}
	for k in p0.keys():
		out[k] = lerpf(float(p0[k]), float(p1[k]), a)
	return out


## Sample a pre-blended transition at u in [0, 1].
func sample_transition(from_state: String, to_state: String, u: float) -> Dictionary:
	var key: String = from_state + ">" + to_state
	if not transitions.has(key):
		return {}
	var frames: Array = transitions[key]["q"]
	var f: float = clampf(u, 0.0, 1.0) * float(frames.size() - 1)
	var i0: int = int(floor(f))
	var p0: Dictionary = _frames_pose(frames, i0)
	var p1: Dictionary = _frames_pose(frames, i0 + 1)
	var a: float = f - floor(f)
	var out: Dictionary = {}
	for k in p0.keys():
		out[k] = lerpf(float(p0[k]), float(p1[k]), a)
	return out


## Advance time and return the current 20-DOF pose.
func advance(delta: float) -> Dictionary:
	if not loaded:
		return {}
	if not _blend.is_empty():
		_blend_time += delta
		var dur: float = maxf(float(_blend["duration_s"]), 1e-4)
		if _blend_time < dur:
			return sample_transition(String(_blend["from"]), String(_blend["to"]), _blend_time / dur)
		var leftover: float = _blend_time - dur
		state = String(_blend["to"])
		state_time = leftover
		_blend = {}
		if not _queue.is_empty():
			var key: String = String(_queue.pop_front())
			if transitions.has(key) and String(transitions[key]["from"]) == state:
				_start_blend(transitions[key])
				return advance(0.0)
		return sample_state(state, state_time)
	state_time += delta
	var s: Dictionary = states[state]
	if not bool(s.get("loop", false)):
		var clip_len: float = float((s["q"] as Array).size() - 1) / float(s.get("fps", fps))
		if state_time >= clip_len:
			# one-shot finished: follow the natural successor if one is legal
			var nxt: String = _auto_next(state)
			if nxt != "":
				request_state(nxt)
				return advance(0.0)
	return sample_state(state, state_time)


func _auto_next(s: String) -> String:
	var chain := {
		"push": "cruise", "ollie_pop": "air_grab", "air_grab": "landing_absorb",
		"landing_absorb": "cruise", "bail_fall": "getup_recover", "getup_recover": "idle",
		"carve_left": "cruise", "carve_right": "cruise",
	}
	var nxt: String = String(chain.get(s, ""))
	if nxt != "" and is_legal(s, nxt):
		return nxt
	return ""


func is_blending() -> bool:
	return not _blend.is_empty()


# ---------------------------------------------------------------------------
# Additive 23-bone Unreal-rig composer (harbor_skater_hero.glb / CarveLeanPose)
# Stacks: Rest Pose -> 20-DOF Mocap Base -> MLPathBender Residual -> Carve Lean
# Always recomputed from bone rest pose so rotations never accumulate across frames.
# ---------------------------------------------------------------------------

const CARVE_ROLL_SHARES := {
	"pelvis": 0.36,
	"spine_01": 0.26,
	"spine_02": 0.22,
	"spine_03": 0.16,
}

const CARVE_TWIST_SHARES := {
	"spine_01": 0.15,
	"spine_02": 0.40,
	"spine_03": 0.55,
}

const BONE_AXIS_LIMIT_RAD := 1.55


static func _clamp_axis(v: float) -> float:
	return clampf(v, -BONE_AXIS_LIMIT_RAD, BONE_AXIS_LIMIT_RAD)


## Pure, idempotent composer returning:
##   {"bones": {bone_name: Vector3(pitch_x, yaw_y, roll_z)}, "pelvis_drop_m": float, "additive_lean_deg": float}
func compose_bone_rotations(
	base_pose: Dictionary,
	ml_residual: Dictionary = {},
	carve_lean_deg: float = 0.0,
	counter_push: float = 0.0,
	ramp_crouch: float = 0.0
) -> Dictionary:
	var lean_rad: float = deg_to_rad(carve_lean_deg)
	var lean_mag: float = absf(lean_rad)
	var inside: float = 1.0 if lean_rad > 1e-6 else (-1.0 if lean_rad < -1e-6 else 0.0)
	var cp: float = clampf(counter_push, 0.0, 1.0)
	var rc: float = clampf(ramp_crouch, 0.0, 1.0)
	var norm_lean: float = lean_mag / deg_to_rad(22.0)

	var pelvis_drop_m: float = clampf(
		0.16 * norm_lean + 0.06 * rc - float(ml_residual.get("pelvis_y_bend", 0.0)),
		-0.15, 0.32
	)

	var bones: Dictionary = {
		"pelvis": Vector3.ZERO, "spine_01": Vector3.ZERO, "spine_02": Vector3.ZERO,
		"spine_03": Vector3.ZERO, "neck_01": Vector3.ZERO,
		"upperarm_l": Vector3.ZERO, "upperarm_r": Vector3.ZERO,
		"lowerarm_l": Vector3.ZERO, "lowerarm_r": Vector3.ZERO,
		"thigh_l": Vector3.ZERO, "thigh_r": Vector3.ZERO,
		"calf_l": Vector3.ZERO, "calf_r": Vector3.ZERO,
		"foot_l": Vector3.ZERO, "foot_r": Vector3.ZERO,
	}

	# Layer 1: 20-DOF mocap base pose
	bones["pelvis"] += Vector3(
		float(base_pose.get("waist_pitch", 0.0)),
		float(base_pose.get("waist_yaw", 0.0)),
		float(base_pose.get("waist_roll", 0.0))
	)
	var sp_p: float = float(base_pose.get("spine_pitch", 0.0))
	var sp_r: float = float(base_pose.get("spine_roll", 0.0))
	bones["spine_01"] += Vector3(sp_p * 0.45, 0.0, sp_r * 0.45)
	bones["spine_02"] += Vector3(sp_p * 0.35, 0.0, sp_r * 0.35)
	bones["spine_03"] += Vector3(sp_p * 0.20, 0.0, sp_r * 0.20)
	bones["neck_01"].x += float(base_pose.get("neck_pitch", 0.0))
	bones["upperarm_l"] += Vector3(float(base_pose.get("shoulder_l_pitch", 0.0)), 0.0, float(base_pose.get("shoulder_l_roll", 0.0)))
	bones["upperarm_r"] += Vector3(float(base_pose.get("shoulder_r_pitch", 0.0)), 0.0, float(base_pose.get("shoulder_r_roll", 0.0)))
	bones["lowerarm_l"].x += float(base_pose.get("elbow_l", 0.0))
	bones["lowerarm_r"].x += float(base_pose.get("elbow_r", 0.0))
	bones["thigh_l"] += Vector3(float(base_pose.get("hip_l_pitch", 0.0)), 0.0, float(base_pose.get("hip_l_roll", 0.0)))
	bones["thigh_r"] += Vector3(float(base_pose.get("hip_r_pitch", 0.0)), 0.0, float(base_pose.get("hip_r_roll", 0.0)))
	bones["calf_l"].x += float(base_pose.get("knee_l", 0.0))
	bones["calf_r"].x += float(base_pose.get("knee_r", 0.0))
	bones["foot_l"].x += float(base_pose.get("ankle_l", 0.0))
	bones["foot_r"].x += float(base_pose.get("ankle_r", 0.0))

	# Layer 2: MLPathBender residuals
	bones["pelvis"].x += float(ml_residual.get("pelvis_pitch_bend", 0.0))
	bones["pelvis"].z += float(ml_residual.get("pelvis_roll_bend", 0.0))
	var ml_sy: float = float(ml_residual.get("spine_yaw_bend", 0.0))
	var ml_sl: float = float(ml_residual.get("spine_lean_bend", 0.0))
	bones["spine_01"] += Vector3(0.0, ml_sy * 0.40, ml_sl * 0.40)
	bones["spine_02"] += Vector3(0.0, ml_sy * 0.35, ml_sl * 0.35)
	bones["spine_03"] += Vector3(0.0, ml_sy * 0.25, ml_sl * 0.25)
	bones["upperarm_l"].z += float(ml_residual.get("l_arm_balance", 0.0))
	bones["upperarm_r"].z += float(ml_residual.get("r_arm_balance", 0.0))
	var lk_ex: float = float(ml_residual.get("l_knee_extra", 0.0))
	var rk_ex: float = float(ml_residual.get("r_knee_extra", 0.0))
	bones["thigh_l"].x -= 0.35 * lk_ex
	bones["thigh_r"].x -= 0.35 * rk_ex
	bones["calf_l"].x += lk_ex
	bones["calf_r"].x += rk_ex

	# Layer 3: Additive banked-wall carve lean + counter-push + ramp crouch
	bones["pelvis"].z += lean_rad * float(CARVE_ROLL_SHARES["pelvis"])
	bones["pelvis"].x += 0.10 * rc
	for b in ["spine_01", "spine_02", "spine_03"]:
		var v: Vector3 = bones[b]
		v.z += lean_rad * float(CARVE_ROLL_SHARES[b])
		v.y += inside * lean_mag * float(CARVE_TWIST_SHARES[b]) * (1.0 - 0.35 * cp)
		bones[b] = v
	bones["spine_01"].x += 0.25 * rc

	var arm_amt: float = 0.80 * norm_lean + 0.30 * rc
	for pair in [[-1.0, "upperarm_l"], [1.0, "upperarm_r"]]:
		var side: float = float(pair[0])
		var bname: String = String(pair[1])
		var extra: float = 0.20 * cp if (inside != 0.0 and side * inside > 0.0) else 0.0
		var v: Vector3 = bones[bname]
		v.z += -side * (arm_amt + extra)
		bones[bname] = v

	if rc > 1e-4:
		bones["thigh_l"].x -= 0.18 * rc
		bones["thigh_r"].x -= 0.18 * rc
		bones["calf_l"].x += 0.28 * rc
		bones["calf_r"].x += 0.28 * rc

	for b in bones.keys():
		var v: Vector3 = bones[b]
		bones[b] = Vector3(_clamp_axis(v.x), _clamp_axis(v.y), _clamp_axis(v.z))

	return {
		"bones": bones,
		"pelvis_drop_m": pelvis_drop_m,
		"additive_lean_deg": carve_lean_deg,
	}


## Idempotently applies base mocap + ML residual + additive carve lean to a 23-bone Skeleton3D.
## Resets each driven bone from its rest pose first so procedural lean never accumulates.
func apply_to_skeleton_with_additive_lean(
	skeleton: Skeleton3D,
	base_pose: Dictionary,
	ml_residual: Dictionary = {},
	carve_lean_deg: float = 0.0,
	counter_push: float = 0.0,
	ramp_crouch: float = 0.0
) -> Dictionary:
	var comp: Dictionary = compose_bone_rotations(base_pose, ml_residual, carve_lean_deg, counter_push, ramp_crouch)
	if skeleton == null:
		return comp
	var bones: Dictionary = comp["bones"]
	for bname in bones.keys():
		var idx: int = skeleton.find_bone(String(bname))
		if idx < 0:
			continue
		var rest: Transform3D = skeleton.get_bone_rest(idx)
		var eul: Vector3 = bones[bname]
		var dq: Quaternion = Quaternion.from_euler(eul)
		skeleton.set_bone_pose_rotation(idx, (rest.basis.get_rotation_quaternion() * dq).normalized())
		if String(bname) == "pelvis":
			var p: Vector3 = rest.origin
			p.y -= float(comp["pelvis_drop_m"])
			skeleton.set_bone_pose_position(idx, p)
	return comp
