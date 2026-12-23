class_name TuningExport
extends RefCounted
## Turns a cabinet tuning into a "tuning pack" for godot_slice/data/tuning/<mechanic>.json (spec 3.7 P5).
## Pack format (read by godot_slice/scripts/tuning_db.gd; a bare number per key also works):
##   {"format": "tuning-pack/1", "mechanic": "dive_melee", "cabinet_id", "run_id", "seed_set", "bot", "confidence",
##    "values": {key: {"value", "default", "source_key"}}}
## Porting is Gamer Grok's job: copy the pack into godot_slice/data/tuning/ only after the promotion gate.

## game key -> [cabinet tunable, game default]
const DIVE_MELEE := {
	"parry_window_low": ["parry_window_low_s", 0.18],
	"parry_window_mid": ["parry_window_s", 0.22],
	"parry_window_high": ["parry_window_high_s", 0.25],
	"dodge_cooldown_low": ["dodge_cooldown_low_extra_s", 0.10],
	"input_buffer": ["input_buffer_s", 0.15],
	"heavy_hold": ["hold_heavy_s", 0.40],
}
const MAPS := {"dive_melee": DIVE_MELEE}

static func pack(mechanic: String, tuning: Dictionary, prov := {}) -> Dictionary:
	var m: Dictionary = MAPS.get(mechanic, {})
	var vals := {}
	var ks: Array = m.keys()
	ks.sort()
	for k in ks:
		var src: String = m[k][0]
		var dflt: float = m[k][1]
		vals[k] = {"value": snappedf(float(tuning.get(src, dflt)), 0.0001), "default": dflt, "source_key": src}
	var out := {"format": "tuning-pack/1", "mechanic": mechanic, "values": vals}
	for k in ["cabinet_id", "run_id", "seed_set", "bot", "confidence", "summary"]:
		if prov.has(k):
			out[k] = prov[k]
	return out

static func write(path: String, p: Dictionary) -> bool:
	var dir := path.get_base_dir()
	if dir != "":
		DirAccess.make_dir_recursive_absolute(dir)
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(p, "  ", true) + "\n")
	return true
