class_name TuningDB
extends RefCounted
## Tuned numbers from the arcade lab (ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md 3.7 "Porting rule").
##   TuningDB.get_val("dive_melee.parry_window_mid", 0.22)
## reads res://data/tuning/<mechanic>.json once per run. A missing file, a missing key or a value of the wrong type
## returns the default you pass, which is always today's value, so with no file the game plays exactly as before.
## File format: a tuning pack {"format": "tuning-pack/1", "values": {key: {"value": x, ...}}} (arcade_lab exports this),
## or a flat {key: number}. Only Gamer Grok copies packs into data/tuning/, after the promotion gate.
## dive_melee keys today: parry_window_low / _mid / _high (0.18 / 0.22 / 0.25), dodge_cooldown_low (+0.10),
## input_buffer (0.15), heavy_hold (0.40).

const DIR := "res://data/tuning"
static var dir := DIR          # checks point this elsewhere with use_dir() (resets the cache)
static var _cache := {}

static func get_val(key: String, default: Variant) -> Variant:
	var i := key.find(".")
	if i <= 0:
		return default
	var vals := _load(key.left(i))
	var k := key.substr(i + 1)
	if not vals.has(k):
		return default
	var v = vals[k]
	if typeof(v) == TYPE_DICTIONARY:
		if not v.has("value"):
			return default
		v = v["value"]
	match typeof(default):
		TYPE_FLOAT:
			return float(v) if typeof(v) in [TYPE_FLOAT, TYPE_INT] else default
		TYPE_INT:
			return int(v) if typeof(v) in [TYPE_FLOAT, TYPE_INT] else default
		TYPE_BOOL:
			return bool(v) if typeof(v) == TYPE_BOOL else default
		TYPE_STRING:
			return str(v) if typeof(v) == TYPE_STRING else default
	return v

## {key: value} actually overridden for a mechanic ({} when there is no file). For the bridge / checks.
static func overrides(mechanic: String) -> Dictionary:
	var out := {}
	var vals := _load(mechanic)
	for k in vals:
		var v = vals[k]
		out[k] = v.get("value", null) if typeof(v) == TYPE_DICTIONARY else v
	return out

static func has_file(mechanic: String) -> bool:
	return FileAccess.file_exists("%s/%s.json" % [dir, mechanic])

static func reload() -> void:
	_cache = {}

static func use_dir(d: String) -> void:
	dir = d
	_cache = {}

static func _load(mechanic: String) -> Dictionary:
	if _cache.has(mechanic):
		return _cache[mechanic]
	var vals := {}
	var p := "%s/%s.json" % [dir, mechanic]
	if FileAccess.file_exists(p):
		var d = JSON.parse_string(FileAccess.get_file_as_string(p))
		if typeof(d) == TYPE_DICTIONARY:
			if typeof(d.get("values", null)) == TYPE_DICTIONARY:
				vals = d["values"]
			else:
				for k in d:
					if typeof(d[k]) in [TYPE_FLOAT, TYPE_INT, TYPE_BOOL, TYPE_STRING, TYPE_DICTIONARY] and not k in ["format", "mechanic", "cabinet_id", "run_id", "bot", "confidence", "note"]:
						vals[k] = d[k]
		else:
			push_warning("TuningDB: %s is not a JSON object; using defaults" % p)
	_cache[mechanic] = vals
	return vals
