class_name EmbodiedPolicy
extends RefCounted
## Pure-GDScript runtime for policies trained by shared-tools/embodied_trainer (MIT, original). No Python needed in game.
## Format "embodied-policy/1" (JSON):
##   obs_mean, obs_std, obs_clip       observation normaliser: x = clip((obs - mean) / std, -clip, clip)
##   phase_inputs (bool)               append sin(2 pi f t), cos(2 pi f t) to x
##   layers: [{"W": [[out x in]], "b": [out], "act": "tanh"|"linear"}, ...]   MLP, last layer act_dim outputs
##   cpg: {"freq_hz", "amp": [act], "phase": [act], "offset": [act]}           central pattern generator
##   action = tanh(offset + amp * sin(2 pi f t + phase) + mlp(x))      (normalised -1..1 joint targets)
## Matches embodied_trainer/policy.py to ~1e-9 (both use 64-bit floats).

const FORMAT := "embodied-policy/1"

var name := ""
var stage := ""
var pose := "stand"
var obs_dim := 0
var act_dim := 0
var obs_clip := 5.0
var phase_inputs := true
var freq_hz := 1.0
var meta := {}
var _mean := PackedFloat64Array()
var _inv_std := PackedFloat64Array()
var _layers: Array = []      # {"W": PackedFloat64Array row-major, "b", "rows", "cols", "tanh": bool}
var _amp := PackedFloat64Array()
var _phase := PackedFloat64Array()
var _offset := PackedFloat64Array()
var error := ""


static func load_json(path: String) -> EmbodiedPolicy:
	var p := EmbodiedPolicy.new()
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		p.error = "cannot open " + path
		return p
	var d = JSON.parse_string(f.get_as_text())
	if not d is Dictionary:
		p.error = "bad json in " + path
		return p
	p.from_dict(d)
	return p


static func from_data(d: Dictionary) -> EmbodiedPolicy:
	var p := EmbodiedPolicy.new()
	p.from_dict(d)
	return p


func ok() -> bool:
	return error == ""


func from_dict(d: Dictionary) -> bool:
	error = ""
	if str(d.get("format", "")) != FORMAT:
		error = "unsupported policy format " + str(d.get("format", ""))
		return false
	name = str(d.get("name", ""))
	stage = str(d.get("stage", ""))
	pose = str(d.get("pose", "stand"))
	obs_dim = int(d.get("obs_dim", 0))
	act_dim = int(d.get("act_dim", 0))
	obs_clip = float(d.get("obs_clip", 5.0))
	phase_inputs = bool(d.get("phase_inputs", true))
	meta = d.get("meta", {}) if d.get("meta", {}) is Dictionary else {}
	_mean = PackedFloat64Array(d.get("obs_mean", []))
	var sd := PackedFloat64Array(d.get("obs_std", []))
	if _mean.size() != obs_dim or sd.size() != obs_dim:
		error = "normaliser size mismatch"
		return false
	_inv_std.resize(obs_dim)
	for i in obs_dim:
		_inv_std[i] = 1.0 / maxf(sd[i], 1e-6)
	_layers.clear()
	var cols := obs_dim + (2 if phase_inputs else 0)
	for L in d.get("layers", []):
		var rows: int = L["b"].size()
		var w := PackedFloat64Array()
		for r in L["W"]:
			if r.size() != cols:
				error = "layer width mismatch"
				return false
			w.append_array(PackedFloat64Array(r))
		if w.size() != rows * cols:
			error = "layer shape mismatch"
			return false
		_layers.append({"W": w, "b": PackedFloat64Array(L["b"]), "rows": rows, "cols": cols, "tanh": str(L.get("act", "tanh")) == "tanh"})
		cols = rows
	if _layers.is_empty() or int(_layers[-1]["rows"]) != act_dim:
		error = "last layer must have act_dim outputs"
		return false
	var cpg: Dictionary = d.get("cpg", {})
	freq_hz = float(cpg.get("freq_hz", 1.0))
	_amp = PackedFloat64Array(cpg.get("amp", []))
	_phase = PackedFloat64Array(cpg.get("phase", []))
	_offset = PackedFloat64Array(cpg.get("offset", []))
	for arr in [_amp, _phase, _offset]:
		if arr.size() != act_dim:
			error = "cpg size mismatch"
			return false
	return true


## Normalised action (-1..1) for an observation at policy time t (seconds since reset).
func act(obs: PackedFloat32Array, t: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	if not ok() or obs.size() != obs_dim:
		out.resize(act_dim)
		return out
	var w := TAU * freq_hz * t
	var x := PackedFloat64Array()
	x.resize(obs_dim + (2 if phase_inputs else 0))
	for i in obs_dim:
		x[i] = clampf((obs[i] - _mean[i]) * _inv_std[i], -obs_clip, obs_clip)
	if phase_inputs:
		x[obs_dim] = sin(w)
		x[obs_dim + 1] = cos(w)
	for L in _layers:
		var rows: int = L["rows"]
		var cols: int = L["cols"]
		var W: PackedFloat64Array = L["W"]
		var b: PackedFloat64Array = L["b"]
		var y := PackedFloat64Array()
		y.resize(rows)
		for r in rows:
			var s := b[r]
			var base := r * cols
			for c in cols:
				s += W[base + c] * x[c]
			y[r] = tanh(s) if L["tanh"] else s
		x = y
	out.resize(act_dim)
	for j in act_dim:
		out[j] = tanh(_offset[j] + _amp[j] * sin(w + _phase[j]) + x[j])
	return out
