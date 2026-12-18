class_name MLPathBender
extends RefCounted

## Pure GDScript 60 Hz inference for the trained 11 -> 32 -> 32 -> 10 tanh MLP
## loaded from res://data/ml_path_bend_policy.json.

var loaded: bool = false
var ml_enabled: bool = true

var input_mean: PackedFloat32Array = PackedFloat32Array()
var input_std: PackedFloat32Array = PackedFloat32Array()
var output_scale: PackedFloat32Array = PackedFloat32Array()

var w1: Array = []
var b1: PackedFloat32Array = PackedFloat32Array()
var w2: Array = []
var b2: PackedFloat32Array = PackedFloat32Array()
var w3: Array = []
var b3: PackedFloat32Array = PackedFloat32Array()

var last_outputs: Dictionary = {}

func load_policy(path: String = "res://data/ml_path_bend_policy.json") -> bool:
	if not FileAccess.file_exists(path):
		push_error("MLPathBender: policy file not found: " + path)
		return false
	var txt: String = FileAccess.get_file_as_string(path)
	var data: Variant = JSON.parse_string(txt)
	if typeof(data) != TYPE_DICTIONARY:
		push_error("MLPathBender: invalid JSON in " + path)
		return false
	var d: Dictionary = data
	input_mean = _to_f32(d["input_mean"])
	input_std = _to_f32(d["input_std"])
	output_scale = _to_f32(d["output_scale"])
	w1 = d["W1"]
	b1 = _to_f32(d["b1"])
	w2 = d["W2"]
	b2 = _to_f32(d["b2"])
	w3 = d["W3"]
	b3 = _to_f32(d["b3"])
	loaded = true
	return true

func _to_f32(arr: Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(arr.size())
	for i in range(arr.size()):
		out[i] = float(arr[i])
	return out

func predict(inputs: PackedFloat32Array) -> Dictionary:
	if not loaded or not ml_enabled or inputs.size() != 11:
		last_outputs = {
			"pelvis_y_bend": 0.0,
			"pelvis_pitch_bend": 0.0,
			"pelvis_roll_bend": 0.0,
			"spine_yaw_bend": 0.0,
			"spine_lean_bend": 0.0,
			"l_knee_extra": 0.0,
			"r_knee_extra": 0.0,
			"l_arm_balance": 0.0,
			"r_arm_balance": 0.0,
			"board_carve_roll": 0.0,
		}
		return last_outputs

	# Normalize inputs
	var x := PackedFloat32Array()
	x.resize(11)
	for i in range(11):
		x[i] = (inputs[i] - input_mean[i]) / input_std[i]

	# Layer 1: 11 -> 32, tanh
	var h1 := PackedFloat32Array()
	h1.resize(32)
	for j in range(32):
		var acc: float = b1[j]
		for i in range(11):
			acc += x[i] * float(w1[i][j])
		h1[j] = tanh(acc)

	# Layer 2: 32 -> 32, tanh
	var h2 := PackedFloat32Array()
	h2.resize(32)
	for j in range(32):
		var acc: float = b2[j]
		for i in range(32):
			acc += h1[i] * float(w2[i][j])
		h2[j] = tanh(acc)

	# Layer 3: 32 -> 10, tanh * output_scale
	var y := PackedFloat32Array()
	y.resize(10)
	for j in range(10):
		var acc: float = b3[j]
		for i in range(32):
			acc += h2[i] * float(w3[i][j])
		y[j] = tanh(acc) * output_scale[j]

	last_outputs = {
		"pelvis_y_bend": y[0],
		"pelvis_pitch_bend": y[1],
		"pelvis_roll_bend": y[2],
		"spine_yaw_bend": y[3],
		"spine_lean_bend": y[4],
		"l_knee_extra": y[5],
		"r_knee_extra": y[6],
		"l_arm_balance": y[7],
		"r_arm_balance": y[8],
		"board_carve_roll": y[9],
	}
	return last_outputs
