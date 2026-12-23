class_name MeterPose
extends SkeletonModifier3D
## v11 Step B: Graphy 2's jules_meter_* clips as an additive posture layer, applied after the
## AnimationPlayer (v10 has no AnimationTree). The clips are baked to per-bone deltas by
## tools/day2/extract_meter_poses.py -> data/jules_meter_poses.json (delta = neutral^-1 * clip).
## Weight per axis = |step| / 3; both axes add; each bone's total is clamped (chest fold ~10°).

const POSES := "res://data/jules_meter_poses.json"
const CLAMP_DEG := {"spine_01": 10.0, "spine_02": 10.0, "spine_03": 10.0}
const CLAMP_OTHER := 14.0
static var _clips := {}

var kind_cold := 0
var rule_rebel := 0
var _ids := {}

static func clips() -> Dictionary:
	if _clips.is_empty() and FileAccess.file_exists(POSES):
		var d = JSON.parse_string(FileAccess.get_file_as_string(POSES))
		if typeof(d) == TYPE_DICTIONARY:
			for k in d.get("clips", {}):
				var m := {}
				for bone in d["clips"][k]:
					var q: Array = d["clips"][k][bone]
					m[bone] = Quaternion(q[0], q[1], q[2], q[3]).normalized()
				_clips[k] = m
	return _clips

## The combined local delta for each bone at these meter steps (also used by tests).
static func deltas(kc: int, rr: int) -> Dictionary:
	var c := clips()
	var layers := []
	if kc != 0:
		layers.append([c.get("kind" if kc > 0 else "cold", {}), absf(kc) / 3.0])
	if rr != 0:
		layers.append([c.get("rebel" if rr > 0 else "rule", {}), absf(rr) / 3.0])
	var out := {}
	for L in layers:
		var w: float = L[1]
		for bone in L[0]:
			var q: Quaternion = Quaternion.IDENTITY.slerp(L[0][bone], clampf(w, 0.0, 1.0))
			out[bone] = (out.get(bone, Quaternion.IDENTITY) as Quaternion) * q
	for bone in out:
		var q: Quaternion = out[bone]
		var lim := deg_to_rad(float(CLAMP_DEG.get(bone, CLAMP_OTHER)))
		var ang := q.get_angle()
		if ang > lim:
			out[bone] = Quaternion.IDENTITY.slerp(q, lim / ang)
	return out

func _process_modification() -> void:
	if kind_cold == 0 and rule_rebel == 0:
		return
	var sk := get_skeleton()
	if sk == null:
		return
	var d := deltas(kind_cold, rule_rebel)
	for bone in d:
		var id: int = _ids.get(bone, -2)
		if id == -2:
			id = sk.find_bone(bone)
			_ids[bone] = id
		if id < 0:
			continue
		sk.set_bone_pose_rotation(id, sk.get_bone_pose_rotation(id) * (d[bone] as Quaternion))
