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


func load_table(path: String = "res://data/skatepark/skatepark_mocap_blends.json") -> bool:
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
