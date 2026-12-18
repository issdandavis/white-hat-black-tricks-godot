class_name MotionPackBank
extends RefCounted

## Runtime loader for Codet's 9-pack / 146-clip mocap bank (res://data/motion_packs/).
## Loads manifest.json eagerly and pack JSONs lazily on demand.

const DEFAULT_DIR := "res://data/motion_packs"

var base_dir: String = DEFAULT_DIR
var manifest: Dictionary = {}
var loaded: bool = false
var _packs_cache: Dictionary = {}

func load_manifest(dir_path: String = DEFAULT_DIR) -> bool:
	base_dir = dir_path
	var mpath := base_dir.path_join("manifest.json")
	if not FileAccess.file_exists(mpath):
		push_error("MotionPackBank: manifest not found at " + mpath)
		return false
	var txt := FileAccess.get_file_as_string(mpath)
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("MotionPackBank: invalid manifest JSON at " + mpath)
		return false
	manifest = parsed
	_packs_cache.clear()
	loaded = true
	return true

func dof_names() -> Array:
	return manifest.get("dof_names", [])

func list_packs() -> Array:
	var packs: Dictionary = manifest.get("packs", {})
	var names := packs.keys()
	names.sort()
	return names

func pack_count() -> int:
	return (manifest.get("packs", {}) as Dictionary).size()

func total_clip_count() -> int:
	var total := 0
	var packs: Dictionary = manifest.get("packs", {})
	for k in packs:
		total += int((packs[k] as Dictionary).get("num_clips", 0))
	return total

func get_pack(pack_name: String) -> Dictionary:
	if _packs_cache.has(pack_name):
		return _packs_cache[pack_name]
	var packs: Dictionary = manifest.get("packs", {})
	if not packs.has(pack_name):
		return {}
	var fname: String = str((packs[pack_name] as Dictionary).get("file", pack_name + ".json"))
	var ppath := base_dir.path_join(fname)
	if not FileAccess.file_exists(ppath):
		push_error("MotionPackBank: pack file missing: " + ppath)
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(ppath))
	if typeof(parsed) != TYPE_DICTIONARY:
		return {}
	_packs_cache[pack_name] = parsed
	return parsed

func get_clip(pack_name: String, clip_id: String) -> Dictionary:
	var pack := get_pack(pack_name)
	for c in pack.get("clips", []):
		if str((c as Dictionary).get("clip_id", "")) == clip_id:
			return c
	return {}

func find_clip(clip_id: String) -> Dictionary:
	var packs: Dictionary = manifest.get("packs", {})
	for pname in packs:
		var ids: Array = (packs[pname] as Dictionary).get("clip_ids", [])
		if ids.has(clip_id):
			return get_clip(pname, clip_id)
	return {}

## Linearly interpolates the 20-DOF pose vector q at time t_sec (loops if loop=true).
func sample_q(pack_name: String, clip_id: String, t_sec: float, loop := false) -> PackedFloat32Array:
	var clip := get_clip(pack_name, clip_id)
	var out := PackedFloat32Array()
	if clip.is_empty():
		return out
	var frames: Array = clip.get("q", [])
	var n := frames.size()
	if n == 0:
		return out
	var fps: float = maxf(float(clip.get("fps", 30.0)), 1.0)
	var f: float = t_sec * fps
	if loop:
		f = fposmod(f, float(n))
	else:
		f = clampf(f, 0.0, float(n - 1))
	var i0: int = clampi(int(floor(f)), 0, n - 1)
	var i1: int = (i0 + 1) % n if loop else mini(i0 + 1, n - 1)
	var frac: float = f - floor(f)
	var a: Array = frames[i0]
	var b: Array = frames[i1]
	var nd := a.size()
	out.resize(nd)
	for j in nd:
		out[j] = lerpf(float(a[j]), float(b[j]), frac)
	return out
