class_name HandJointModel
extends RefCounted
## Dec 20 first-person self edit: Graphy 2's hand joint ML model (studio/handoff/gamer-grok/hand_joint_ml,
## copies in res://data/hand_joint_ml/) run in GDScript.
##  - decode(): the quadratic Ridge decoder, 12 controls (4 finger curls, 4 spreads, 4 thumb angles)
##    -> 20 anatomical joint angles in degrees, with the learned joint limits and the CC0 UAL
##    fingertip (DIP) coupling, exactly as hand_pose_model.py does it.
##  - rig_pose(): turns those angles into Jules/Mara finger bone rotations (local, relative to rest),
##    the same way rig_apply.py does in Blender: flexion about each bone's local X, spread about local Z
##    on the first joint (sign calibrated on the rig), and the thumb base solved from a 2x2 calibration.
## Everything is measured on the character's own Skeleton3D, so no Blender is needed at runtime.

const DIR := "res://data/hand_joint_ml/"
const FG := ["index", "middle", "ring", "pinky"]
static var _model := {}
static var _libs := {}

var skel: Skeleton3D
var rig := {}            # side -> calibration
var ready_rig := false

static func model() -> Dictionary:
	if _model.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(DIR + "hand_pose_model.json"))
		if d is Dictionary:
			_model = d
	return _model

static func library(hero: String) -> Dictionary:
	var h := hero if hero in ["jules", "mara"] else "jules"
	if not _libs.has(h):
		var d = JSON.parse_string(FileAccess.get_file_as_string(DIR + "pose_library_%s.json" % h))
		_libs[h] = d.get("poses", {}) if d is Dictionary else {}
	return _libs[h]

static func named_controls(name: String) -> Dictionary:
	var m := model()
	var ex: Dictionary = m.get("exemplars", {}).get(name, {})
	return (ex.get("controls", {}) as Dictionary).duplicate()

## Quadratic polynomial features + Ridge, then limits and DIP coupling.
static func decode(ctrl: Dictionary, dip_coupled := true) -> Dictionary:
	var m := model()
	var names: Array = m.get("controls", [])
	var x: Array = []
	for n in names:
		x.append(float(ctrl.get(n, 0.0)))
	var powers: Array = m.get("poly_powers", [])
	var coef: Array = m.get("coef", [])
	var intercept: Array = m.get("intercept", [])
	var out_names: Array = m.get("OUT", [])
	var feats: Array = []
	for p in powers:
		var f := 1.0
		for k in x.size():
			var e := int(p[k])
			for _i in e:
				f *= float(x[k])
		feats.append(f)
	var pose := {}
	var limits: Dictionary = m.get("limits", {})
	for o in out_names.size():
		var row: Array = coef[o]
		var v := float(intercept[o])
		for k in feats.size():
			v += float(row[k]) * float(feats[k])
		var nm := String(out_names[o])
		if limits.has(nm):
			v = clampf(v, float(limits[nm][0]), float(limits[nm][1]))
		pose[nm] = v
	var dc: Dictionary = m.get("dip_coupling_ual", {})
	if dip_coupled:
		for f in FG:
			if not dc.has(f):
				continue
			var q: Array = dc[f]["quad"]
			var pip: float = pose[f + "_pip_flex"]
			var coupled := float(q[0]) * pip * pip + float(q[1]) * pip + float(q[2])
			pose[f + "_dip_flex"] = clampf(maxf(float(pose[f + "_dip_flex"]), coupled), -10.0, 85.0)
	return pose

# ------------------------------------------------------------------ rig calibration
func setup(s: Skeleton3D) -> bool:
	skel = s
	ready_rig = false
	if skel == null:
		return false
	for side in ["l", "r"]:
		if skel.find_bone("hand_" + side) < 0 or skel.find_bone("middle_01_" + side) < 0:
			return false
	_reset_fingers()
	for side in ["l", "r"]:
		var r := {"spread_sign": {}, "thumb_J": {}, "flex_sign": {}, "dip_sign": {}}
		for f in FG:
			var base := float(measure(side)[f]["spread"])
			_rot(f + "_01_" + side, 0.0, 0.0, 10.0)
			var nw := float(measure(side)[f]["spread"])
			_reset_fingers()
			r["spread_sign"][f] = 1.0 if nw - base > 0.0 else -1.0
			var fb: Array = measure(side)[f]["flex"]
			_rot(f + "_01_" + side, 10.0, 0.0, 0.0)
			var f1: Array = measure(side)[f]["flex"]
			_reset_fingers()
			r["flex_sign"][f] = 1.0 if float(f1[0]) - float(fb[0]) > 0.0 else -1.0
			var db := fp_dip(side, f)
			_rot(f + "_03_" + side, 10.0, 0.0, 0.0)
			r["dip_sign"][f] = 1.0 if fp_dip(side, f) - db > 0.0 else -1.0
			_reset_fingers()
		r["thumb_J"] = _calib_thumb(side)
		rig[side] = r
	ready_rig = true
	return true

func _finger_bones() -> Array:
	var out := []
	for side in ["l", "r"]:
		for f in FG + ["thumb"]:
			for j in [1, 2, 3]:
				var id := skel.find_bone("%s_0%d_%s" % [f, j, side])
				if id >= 0:
					out.append(id)
	return out

func _reset_fingers() -> void:
	for id in _finger_bones():
		skel.set_bone_pose_rotation(id, Quaternion.IDENTITY)
		skel.set_bone_pose_position(id, skel.get_bone_rest(id).origin)
	skel.force_update_all_bone_transforms()

func _rot(bone: String, rx: float, ry: float, rz: float) -> void:
	var id := skel.find_bone(bone)
	if id < 0:
		return
	skel.set_bone_pose_rotation(id, Quaternion.from_euler(Vector3(deg_to_rad(rx), deg_to_rad(ry), deg_to_rad(rz))))
	skel.force_update_all_bone_transforms()

func _p(bone: String) -> Vector3:
	return skel.get_bone_global_pose(skel.find_bone(bone)).origin

func _pts(names: Array) -> Array:
	var out := []
	for n in names:
		out.append(_p(n))
	var last := skel.find_bone(names[-1])
	var kids := skel.get_bone_children(last)
	var tail: Vector3
	if kids.is_empty():
		var plen := skel.get_bone_rest(last).origin.length()
		tail = skel.get_bone_global_pose(last) * Vector3(0, plen, 0)
	else:
		tail = skel.get_bone_global_pose(kids[0]).origin
	out.append(tail)
	return out

static func _flex(ref: Vector3, v: Vector3, zp: Vector3) -> float:
	var n := ref.cross(zp)
	if n.length() < 1e-6:
		return 0.0
	n = n.normalized()
	var v2 := (v - n * v.dot(n)).normalized()
	return rad_to_deg(atan2(v2.dot(zp), v2.dot(ref)))

## Anatomical angles of the current pose (rig_apply.RigMap.measure).
func measure(side: String) -> Dictionary:
	var wrist := _p("hand_" + side)
	var y := (_p("middle_01_" + side) - wrist).normalized()
	var x := _p("index_01_" + side) - _p("pinky_01_" + side)
	x = (x - y * x.dot(y)).normalized()
	var z := x.cross(y)
	var zp := z * (1.0 if (_p("thumb_01_" + side) - wrist).dot(z) > 0.0 else -1.0)
	var out := {}
	for f in FG:
		var names := ["%s_01_%s" % [f, side], "%s_02_%s" % [f, side], "%s_03_%s" % [f, side]]
		var pts := _pts(names)
		var meta: Vector3 = ((pts[0] as Vector3) - wrist).normalized()
		var segs := []
		for i in 3:
			segs.append(((pts[i + 1] as Vector3) - (pts[i] as Vector3)).normalized())
		var s0: Vector3 = segs[0]
		var pp := (s0 - zp * s0.dot(zp)).normalized()
		var spread := rad_to_deg(atan2(pp.dot(x), pp.dot(y)))
		out[f] = {"flex": [_flex(meta, segs[0], zp), _flex(segs[0], segs[1], zp), _flex(segs[1], segs[2], zp)], "spread": spread}
	var tn := ["thumb_01_" + side, "thumb_02_" + side, "thumb_03_" + side]
	var tp := _pts(tn)
	var ts := []
	for i in 3:
		ts.append(((tp[i + 1] as Vector3) - (tp[i] as Vector3)).normalized())
	var mt: Vector3 = ts[0]
	out["thumb"] = {"mcp": rad_to_deg((ts[0] as Vector3).angle_to(ts[1])), "ip": rad_to_deg((ts[1] as Vector3).angle_to(ts[2])),
		"palmar": rad_to_deg(asin(clampf(mt.dot(zp), -1.0, 1.0))), "across": rad_to_deg(atan2(mt.dot(x), mt.dot(y)))}
	return out

func fp_dip(side: String, f: String) -> float:
	var names := ["%s_01_%s" % [f, side], "%s_02_%s" % [f, side], "%s_03_%s" % [f, side]]
	var pts := _pts(names)
	var s1: Vector3 = ((pts[2] as Vector3) - (pts[1] as Vector3)).normalized()
	var s2: Vector3 = ((pts[3] as Vector3) - (pts[2] as Vector3)).normalized()
	var x3: Vector3 = skel.get_bone_global_pose(skel.find_bone(names[2])).basis.x.normalized()
	return rad_to_deg(atan2(s1.cross(s2).dot(x3), s1.dot(s2)))

func _calib_thumb(side: String) -> Dictionary:
	_reset_fingers()
	var base: Dictionary = measure(side)["thumb"]
	var J := {}
	for j in [1, 2, 3]:
		for ax in ["x", "z"]:
			_reset_fingers()
			_rot("thumb_0%d_%s" % [j, side], 10.0 if ax == "x" else 0.0, 0.0, 10.0 if ax == "z" else 0.0)
			var mm: Dictionary = measure(side)["thumb"]
			var d := {}
			for k in base:
				d[k] = (float(mm[k]) - float(base[k])) / 10.0
			J["%d%s" % [j, ax]] = d
	_reset_fingers()
	return J

# ------------------------------------------------------------------ solve
func _solve_finger(side: String, f: String, tf: Array, ts: float, has_spread: bool) -> Array:
	var rots := [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
	var r: Dictionary = rig[side]
	var fsign := float(r["flex_sign"].get(f, 1.0))
	for it in 6:
		for j in 3:
			_rot("%s_0%d_%s" % [f, j + 1, side], rots[j][0], rots[j][1], rots[j][2])
		var m: Dictionary = measure(side)[f]
		for j in 3:
			var err := float(tf[j]) - float(m["flex"][j])
			rots[j][0] += err * fsign
			_rot("%s_0%d_%s" % [f, j + 1, side], rots[j][0], rots[j][1], rots[j][2])
			m = measure(side)[f]
		if has_spread:
			var e2 := ts - float(m["spread"])
			rots[0][2] = clampf(rots[0][2] + float(r["spread_sign"][f]) * e2, -35.0, 35.0)
	for j in 3:
		_rot("%s_0%d_%s" % [f, j + 1, side], rots[j][0], rots[j][1], rots[j][2])
	var dsign := float(r["dip_sign"].get(f, 1.0))
	for it in 3:
		var err := float(tf[2]) - fp_dip(side, f)
		rots[2][0] = clampf(rots[2][0] + err * dsign, -15.0, 90.0)
		_rot("%s_03_%s" % [f, side], rots[2][0], rots[2][1], rots[2][2])
	return rots

func _reset_thumb(side: String) -> void:
	for j in [1, 2, 3]:
		var id := skel.find_bone("thumb_0%d_%s" % [j, side])
		if id >= 0:
			skel.set_bone_pose_rotation(id, Quaternion.IDENTITY)
	skel.force_update_all_bone_transforms()

func _solve_thumb(side: String, tgt: Dictionary) -> void:
	var J: Dictionary = rig[side]["thumb_J"]
	var a11 := float(J["1x"]["palmar"]); var a12 := float(J["1z"]["palmar"])
	var a21 := float(J["1x"]["across"]); var a22 := float(J["1z"]["across"])
	var det := a11 * a22 - a12 * a21
	var ax2 := "z" if absf(float(J["2z"]["mcp"])) > absf(float(J["2x"]["mcp"])) else "x"
	var ax3 := "x" if absf(float(J["3x"]["ip"])) > absf(float(J["3z"]["ip"])) else "z"
	var t1 := [0.0, 0.0]; var t2 := 0.0; var t3 := 0.0
	for it in 5:
		_reset_thumb(side)
		_rot("thumb_01_" + side, t1[0], 0.0, t1[1])
		_rot("thumb_02_" + side, t2 if ax2 == "x" else 0.0, 0.0, t2 if ax2 == "z" else 0.0)
		_rot("thumb_03_" + side, t3 if ax3 == "x" else 0.0, 0.0, t3 if ax3 == "z" else 0.0)
		var m: Dictionary = measure(side)["thumb"]
		var b1 := float(tgt["palmar"]) - float(m["palmar"])
		var b2 := float(tgt["across"]) - float(m["across"])
		if absf(det) > 1e-9:
			t1[0] += (b1 * a22 - a12 * b2) / det
			t1[1] += (a11 * b2 - b1 * a21) / det
		var j2 := float(J["2" + ax2]["mcp"])
		var j3 := float(J["3" + ax3]["ip"])
		if absf(j2) > 1e-6:
			t2 += (float(tgt["mcp"]) - float(m["mcp"])) / j2
		if absf(j3) > 1e-6:
			t3 += (float(tgt["ip"]) - float(m["ip"])) / j3
	_reset_thumb(side)
	_rot("thumb_01_" + side, t1[0], 0.0, t1[1])
	_rot("thumb_02_" + side, t2 if ax2 == "x" else 0.0, 0.0, t2 if ax2 == "z" else 0.0)
	_rot("thumb_03_" + side, t3 if ax3 == "x" else 0.0, 0.0, t3 if ax3 == "z" else 0.0)

## Bone rotations (local, relative to rest) for both hands at these anatomical angles.
## Returns {bone_name: Quaternion}. Leaves the skeleton's finger pose reset.
func rig_pose(angles: Dictionary) -> Dictionary:
	var out := {}
	if not ready_rig:
		return out
	_reset_fingers()
	for side in ["l", "r"]:
		for f in FG:
			var tf := [float(angles.get(f + "_mcp_flex", 0.0)), float(angles.get(f + "_pip_flex", 0.0)), float(angles.get(f + "_dip_flex", 0.0))]
			_solve_finger(side, f, tf, float(angles.get(f + "_spread", 0.0)), angles.has(f + "_spread"))
		_solve_thumb(side, {"mcp": float(angles.get("thumb_mcp_flex", 0.0)), "ip": float(angles.get("thumb_ip_flex", 0.0)),
			"palmar": float(angles.get("thumb_cmc_palmar", 0.0)), "across": float(angles.get("thumb_cmc_across", 0.0))})
		for f in FG + ["thumb"]:
			for j in [1, 2, 3]:
				var nm := "%s_0%d_%s" % [f, j, side]
				out[nm] = skel.get_bone_pose_rotation(skel.find_bone(nm))
	_reset_fingers()
	return out

## Library pose (Graphy's baked bone rotations) -> {bone_name: Quaternion}
static func library_pose(hero: String, pose_name: String) -> Dictionary:
	var lib := library(hero)
	var out := {}
	if not lib.has(pose_name):
		return out
	var bones: Dictionary = lib[pose_name].get("bones", {})
	for b in bones:
		var q: Array = bones[b]["quat_xyzw"]
		out[b] = Quaternion(q[0], q[1], q[2], q[3]).normalized()
	return out
