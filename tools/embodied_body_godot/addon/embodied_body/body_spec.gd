class_name EmbodiedBodySpec
extends RefCounted
## Data for the v1 physics humanoid (MIT, original). 13 rigid parts, 12 joints, 18 motorised degrees of freedom.
## Rest pose = standing, arms down. Units: metres, kilograms, newton-metres, radians.
## Frame: the body faces +Z, up is +Y, the character's LEFT is +X. Forward progress is measured along +Z.
## Joint angles are Euler angles (order XZY: R = Rx * Rz * Ry) of child relative to parent, both rest-aligned. Only the
## waist has a twist (Y, yaw) dof; elsewhere Y is locked:
##   pitch (X): hip/shoulder flexion is NEGATIVE (limb swings toward +Z), knee flexion POSITIVE, elbow flexion NEGATIVE,
##              waist/neck forward bend POSITIVE, ankle plantar-flexion (toes down) POSITIVE.
##   roll  (Z): left-side abduction POSITIVE, right-side abduction NEGATIVE.

const EULER_ORDER := EULER_ORDER_XZY

## Parts: name, shape (box | capsule, capsules are vertical in rest pose), size or radius+height (Godot total height),
## mass, rest centre (world, standing on y = 0), contact kind for friction.
const PARTS := [
	{"name": "pelvis", "shape": "box", "size": Vector3(0.32, 0.18, 0.20), "mass": 10.0, "pos": Vector3(0.0, 0.98, 0.0)},
	{"name": "torso", "shape": "box", "size": Vector3(0.36, 0.42, 0.22), "mass": 22.0, "pos": Vector3(0.0, 1.30, 0.0)},
	{"name": "head", "shape": "capsule", "radius": 0.11, "height": 0.26, "mass": 5.0, "pos": Vector3(0.0, 1.65, 0.0)},
	{"name": "upper_arm_l", "shape": "capsule", "radius": 0.05, "height": 0.32, "mass": 2.0, "pos": Vector3(0.24, 1.33, 0.0)},
	{"name": "upper_arm_r", "shape": "capsule", "radius": 0.05, "height": 0.32, "mass": 2.0, "pos": Vector3(-0.24, 1.33, 0.0)},
	{"name": "lower_arm_l", "shape": "capsule", "radius": 0.045, "height": 0.40, "mass": 1.6, "pos": Vector3(0.24, 0.97, 0.0)},
	{"name": "lower_arm_r", "shape": "capsule", "radius": 0.045, "height": 0.40, "mass": 1.6, "pos": Vector3(-0.24, 0.97, 0.0)},
	{"name": "thigh_l", "shape": "capsule", "radius": 0.075, "height": 0.46, "mass": 7.5, "pos": Vector3(0.10, 0.66, 0.0)},
	{"name": "thigh_r", "shape": "capsule", "radius": 0.075, "height": 0.46, "mass": 7.5, "pos": Vector3(-0.10, 0.66, 0.0)},
	{"name": "shin_l", "shape": "capsule", "radius": 0.055, "height": 0.40, "mass": 3.5, "pos": Vector3(0.10, 0.27, 0.0)},
	{"name": "shin_r", "shape": "capsule", "radius": 0.055, "height": 0.40, "mass": 3.5, "pos": Vector3(-0.10, 0.27, 0.0)},
	{"name": "foot_l", "shape": "box", "size": Vector3(0.10, 0.06, 0.24), "mass": 1.2, "pos": Vector3(0.10, 0.03, 0.05)},
	{"name": "foot_r", "shape": "box", "size": Vector3(0.10, 0.06, 0.24), "mass": 1.2, "pos": Vector3(-0.10, 0.03, 0.05)},
]

## Joints: parent, child, anchor (world, rest pose), dofs = [name, axis, lower, upper, kp, kd, max torque].
const JOINTS := [
	{"name": "waist", "parent": "pelvis", "child": "torso", "anchor": Vector3(0.0, 1.08, 0.0), "dofs": [
		["waist_pitch", "x", -0.5, 1.3, 600.0, 10.0, 300.0], ["waist_roll", "z", -0.4, 0.4, 500.0, 10.0, 250.0],
		["waist_yaw", "y", -0.6, 0.6, 400.0, 8.0, 200.0]]},
	{"name": "neck", "parent": "torso", "child": "head", "anchor": Vector3(0.0, 1.52, 0.0), "dofs": [
		["neck_pitch", "x", -0.7, 0.8, 120.0, 3.0, 40.0]]},
	{"name": "shoulder_l", "parent": "torso", "child": "upper_arm_l", "anchor": Vector3(0.24, 1.47, 0.0), "dofs": [
		["shoulder_l_pitch", "x", -2.8, 0.8, 400.0, 6.0, 150.0], ["shoulder_l_roll", "z", -1.0, 1.5, 400.0, 6.0, 150.0]]},
	{"name": "shoulder_r", "parent": "torso", "child": "upper_arm_r", "anchor": Vector3(-0.24, 1.47, 0.0), "dofs": [
		["shoulder_r_pitch", "x", -2.8, 0.8, 400.0, 6.0, 150.0], ["shoulder_r_roll", "z", -1.5, 1.0, 400.0, 6.0, 150.0]]},
	{"name": "elbow_l", "parent": "upper_arm_l", "child": "lower_arm_l", "anchor": Vector3(0.24, 1.17, 0.0), "dofs": [
		["elbow_l", "x", -2.5, 0.0, 250.0, 4.0, 70.0]]},
	{"name": "elbow_r", "parent": "upper_arm_r", "child": "lower_arm_r", "anchor": Vector3(-0.24, 1.17, 0.0), "dofs": [
		["elbow_r", "x", -2.5, 0.0, 250.0, 4.0, 70.0]]},
	{"name": "hip_l", "parent": "pelvis", "child": "thigh_l", "anchor": Vector3(0.10, 0.90, 0.0), "dofs": [
		["hip_l_pitch", "x", -2.1, 0.5, 800.0, 10.0, 350.0], ["hip_l_roll", "z", -0.5, 0.8, 600.0, 10.0, 300.0]]},
	{"name": "hip_r", "parent": "pelvis", "child": "thigh_r", "anchor": Vector3(-0.10, 0.90, 0.0), "dofs": [
		["hip_r_pitch", "x", -2.1, 0.5, 800.0, 10.0, 350.0], ["hip_r_roll", "z", -0.8, 0.5, 600.0, 10.0, 300.0]]},
	{"name": "knee_l", "parent": "thigh_l", "child": "shin_l", "anchor": Vector3(0.10, 0.45, 0.0), "dofs": [
		["knee_l", "x", 0.0, 2.4, 700.0, 10.0, 300.0]]},
	{"name": "knee_r", "parent": "thigh_r", "child": "shin_r", "anchor": Vector3(-0.10, 0.45, 0.0), "dofs": [
		["knee_r", "x", 0.0, 2.4, 700.0, 10.0, 300.0]]},
	{"name": "ankle_l", "parent": "shin_l", "child": "foot_l", "anchor": Vector3(0.10, 0.075, 0.0), "dofs": [
		["ankle_l", "x", -0.6, 0.9, 300.0, 5.0, 100.0]]},
	{"name": "ankle_r", "parent": "shin_r", "child": "foot_r", "anchor": Vector3(-0.10, 0.075, 0.0), "dofs": [
		["ankle_r", "x", -0.6, 0.9, 300.0, 5.0, 100.0]]},
]

## Contact probes: name, part, local point (rest frame, relative to part centre), probe radius.
const CONTACTS := [
	["foot_l", "foot_l", Vector3(0, 0, 0), -1.0], ["foot_r", "foot_r", Vector3(0, 0, 0), -1.0],
	["hand_l", "lower_arm_l", Vector3(0, -0.155, 0), 0.045], ["hand_r", "lower_arm_r", Vector3(0, -0.155, 0), 0.045],
	["knee_l", "shin_l", Vector3(0, 0.18, 0), 0.06], ["knee_r", "shin_r", Vector3(0, 0.18, 0), 0.06],
	["trunk", "", Vector3.ZERO, -1.0],   # pelvis, torso or head touching the ground (uses the part shapes)
]
const TRUNK_PARTS := ["pelvis", "torso", "head"]

## Start poses: dof angles (missing = 0) + root rotation about X (radians). Bodies are lifted so they rest on y = 0.
const POSES := {
	"stand": {"root_x": 0.0, "q": {}},
	"supine": {"root_x": -PI / 2.0, "q": {"shoulder_l_roll": 0.25, "shoulder_r_roll": -0.25}},
	"prone": {"root_x": PI / 2.0, "q": {"shoulder_l_roll": 0.25, "shoulder_r_roll": -0.25}},
	"quadruped": {"root_x": PI / 2.0, "q": {"hip_l_pitch": -1.45, "hip_r_pitch": -1.45, "knee_l": 1.6, "knee_r": 1.6,
		"ankle_l": 0.9, "ankle_r": 0.9, "shoulder_l_pitch": -1.1, "shoulder_r_pitch": -1.1, "elbow_l": -0.7,
		"elbow_r": -0.7, "neck_pitch": -0.5, "waist_pitch": 0.15}},
}

const OBS_NAMES_TAIL := ["up_x", "up_y", "up_z", "fwd_x", "fwd_y", "fwd_z", "gyro_x", "gyro_y", "gyro_z", "com_height",
	"com_vx", "com_vy", "com_vz", "c_foot_l", "c_foot_r", "c_hand_l", "c_hand_r", "c_knee_l", "c_knee_r", "c_trunk",
	"head_height", "pelvis_height"]
## Per-engine gain overrides {dof name: [kp, kd, max torque]}. The GodotPhysics3D table above is the baseline (its
## policies were trained with it). On Jolt the body is retuned: two ankles at kp 300 (600 N*m/rad together) are softer
## than the ~670 N*m/rad gravity "spring" of a 68 kg body with its COM ~1 m up, so a still body toppled in ~2 s.
const GAIN_PROFILES := {
	"jolt": {
		"ankle_l": [1000.0, 25.0, 260.0], "ankle_r": [1000.0, 25.0, 260.0],
		"knee_l": [900.0, 15.0, 350.0], "knee_r": [900.0, 15.0, 350.0],
		"hip_l_pitch": [900.0, 15.0, 380.0], "hip_r_pitch": [900.0, 15.0, 380.0],
		"hip_l_roll": [800.0, 15.0, 330.0], "hip_r_roll": [800.0, 15.0, 330.0],
	},
}


## Per-engine pose overrides (GodotPhysics3D keeps POSES exactly as its policies were trained).
## Jolt stand: soft knees (a knee target cannot be exactly 0, it stays target_margin inside the range) with
## hip + knee + ankle = 0 so the feet stay flat and a still body does not lean back onto its heels.
const POSE_OVERRIDES := {
	"jolt": {
		"stand": {"root_x": 0.0, "q": {"hip_l_pitch": -0.08, "hip_r_pitch": -0.08, "knee_l": 0.15, "knee_r": 0.15,
			"ankle_l": -0.07, "ankle_r": -0.07}},
	},
}


## Per-engine part overrides {part name: {key: value}}. Jolt: the heel reaches 9 cm behind the ankle (was 6 cm); with
## the short heel a still body rocked back onto its heel edge and toppled.
const PART_OVERRIDES := {
	"jolt": {
		"foot_l": {"size": Vector3(0.12, 0.05, 0.28), "pos": Vector3(0.10, 0.025, 0.04), "mass": 0.8},
		"foot_r": {"size": Vector3(0.12, 0.05, 0.28), "pos": Vector3(-0.10, 0.025, 0.04), "mass": 0.8},
		"shin_l": {"mass": 3.4}, "shin_r": {"mass": 3.4},
		"thigh_l": {"mass": 8.0}, "thigh_r": {"mass": 8.0},
		# segmented spine: the old 22 kg torso box becomes a thoracic box (this) + a lumbar "abdomen" (PART_ADD)
		"torso": {"size": Vector3(0.36, 0.25, 0.22), "pos": Vector3(0.0, 1.385, 0.0), "mass": 13.0},
	},
}
## Parts that only exist on an engine profile (appended after PARTS, so existing part indices never move).
const PART_ADD := {
	"jolt": [
		{"name": "abdomen", "shape": "box", "size": Vector3(0.30, 0.18, 0.20), "mass": 9.0, "pos": Vector3(0.0, 1.17, 0.0)},
	],
}
## Joint changes per engine: "child" re-parenting and appended joints (dof indices of existing joints never move).
const JOINT_OVERRIDES := {
	"jolt": {"waist": {"child": "abdomen"}},
}
const JOINT_ADD := {
	"jolt": [
		{"name": "spine", "parent": "abdomen", "child": "torso", "anchor": Vector3(0.0, 1.26, 0.0), "dofs": [
			["spine_pitch", "x", -0.35, 0.5, 500.0, 12.0, 250.0], ["spine_roll", "z", -0.25, 0.25, 400.0, 10.0, 200.0]]},
	],
}

## Tendon web (Jolt profile): tension-only spring-damper cables between surface patches ("manifolds") of two parts.
## Each end is a patch: [centre (part-local, rest frame), outward normal, spread (m)] -> 4 points on that surface.
## Rest length = cable length in the stand pose * (1 - pre) (pre = pretension), so the web holds the stand like a
## tensegrity and cross-connected pairs stiffen joints from both sides. k: N/m, c: N*s/m. Forces only ever pull.
const TENDONS := {
	"jolt": [
		# spine: erectors (back), abdominals (front), obliques (crossed diagonals)
		{"name": "erector_l", "a": "pelvis", "pa": [Vector3(0.08, 0.05, -0.10), Vector3(0, 0, -1), 0.04], "b": "torso", "pb": [Vector3(0.08, -0.02, -0.11), Vector3(0, 0, -1), 0.04], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "erector_r", "a": "pelvis", "pa": [Vector3(-0.08, 0.05, -0.10), Vector3(0, 0, -1), 0.04], "b": "torso", "pb": [Vector3(-0.08, -0.02, -0.11), Vector3(0, 0, -1), 0.04], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "abdominal_l", "a": "pelvis", "pa": [Vector3(0.06, 0.05, 0.10), Vector3(0, 0, 1), 0.04], "b": "torso", "pb": [Vector3(0.06, -0.06, 0.11), Vector3(0, 0, 1), 0.04], "k": 12000.0, "c": 200.0, "pre": 0.03},
		{"name": "abdominal_r", "a": "pelvis", "pa": [Vector3(-0.06, 0.05, 0.10), Vector3(0, 0, 1), 0.04], "b": "torso", "pb": [Vector3(-0.06, -0.06, 0.11), Vector3(0, 0, 1), 0.04], "k": 12000.0, "c": 200.0, "pre": 0.03},
		{"name": "oblique_lr", "a": "pelvis", "pa": [Vector3(0.15, 0.04, 0.0), Vector3(1, 0, 0), 0.04], "b": "torso", "pb": [Vector3(-0.17, -0.05, 0.05), Vector3(-1, 0, 0), 0.04], "k": 8000.0, "c": 150.0, "pre": 0.02},
		{"name": "oblique_rl", "a": "pelvis", "pa": [Vector3(-0.15, 0.04, 0.0), Vector3(-1, 0, 0), 0.04], "b": "torso", "pb": [Vector3(0.17, -0.05, 0.05), Vector3(1, 0, 0), 0.04], "k": 8000.0, "c": 150.0, "pre": 0.02},
		# hips: flexor (front), glute (back), abductor (side), adductor (inner)
		{"name": "hip_flexor_l", "a": "pelvis", "pa": [Vector3(0.10, 0.0, 0.10), Vector3(0, 0, 1), 0.03], "b": "thigh_l", "pb": [Vector3(0.0, 0.05, 0.075), Vector3(0, 0, 1), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "hip_flexor_r", "a": "pelvis", "pa": [Vector3(-0.10, 0.0, 0.10), Vector3(0, 0, 1), 0.03], "b": "thigh_r", "pb": [Vector3(0.0, 0.05, 0.075), Vector3(0, 0, 1), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "glute_l", "a": "pelvis", "pa": [Vector3(0.10, 0.0, -0.10), Vector3(0, 0, -1), 0.03], "b": "thigh_l", "pb": [Vector3(0.0, 0.05, -0.075), Vector3(0, 0, -1), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "glute_r", "a": "pelvis", "pa": [Vector3(-0.10, 0.0, -0.10), Vector3(0, 0, -1), 0.03], "b": "thigh_r", "pb": [Vector3(0.0, 0.05, -0.075), Vector3(0, 0, -1), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "abductor_l", "a": "pelvis", "pa": [Vector3(0.16, 0.02, 0.0), Vector3(1, 0, 0), 0.03], "b": "thigh_l", "pb": [Vector3(0.075, 0.0, 0.0), Vector3(1, 0, 0), 0.03], "k": 12000.0, "c": 200.0, "pre": 0.03},
		{"name": "abductor_r", "a": "pelvis", "pa": [Vector3(-0.16, 0.02, 0.0), Vector3(-1, 0, 0), 0.03], "b": "thigh_r", "pb": [Vector3(-0.075, 0.0, 0.0), Vector3(-1, 0, 0), 0.03], "k": 12000.0, "c": 200.0, "pre": 0.03},
		# knees: quadriceps (front), hamstrings (back)
		{"name": "quad_l", "a": "thigh_l", "pa": [Vector3(0.0, -0.05, 0.075), Vector3(0, 0, 1), 0.03], "b": "shin_l", "pb": [Vector3(0.0, 0.12, 0.055), Vector3(0, 0, 1), 0.02], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "quad_r", "a": "thigh_r", "pa": [Vector3(0.0, -0.05, 0.075), Vector3(0, 0, 1), 0.03], "b": "shin_r", "pb": [Vector3(0.0, 0.12, 0.055), Vector3(0, 0, 1), 0.02], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "hamstring_l", "a": "thigh_l", "pa": [Vector3(0.0, -0.05, -0.075), Vector3(0, 0, -1), 0.03], "b": "shin_l", "pb": [Vector3(0.0, 0.12, -0.055), Vector3(0, 0, -1), 0.02], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "hamstring_r", "a": "thigh_r", "pa": [Vector3(0.0, -0.05, -0.075), Vector3(0, 0, -1), 0.03], "b": "shin_r", "pb": [Vector3(0.0, 0.12, -0.055), Vector3(0, 0, -1), 0.02], "k": 15000.0, "c": 250.0, "pre": 0.03},
		# ankles: calf/Achilles (back to heel), tibialis (front to forefoot), peroneus / tibialis posterior (sides)
		{"name": "calf_l", "a": "shin_l", "pa": [Vector3(0.0, 0.05, -0.055), Vector3(0, 0, -1), 0.03], "b": "foot_l", "pb": [Vector3(0.0, 0.0, -0.13), Vector3(0, 0, -1), 0.03], "k": 20000.0, "c": 300.0, "pre": 0.03},
		{"name": "calf_r", "a": "shin_r", "pa": [Vector3(0.0, 0.05, -0.055), Vector3(0, 0, -1), 0.03], "b": "foot_r", "pb": [Vector3(0.0, 0.0, -0.13), Vector3(0, 0, -1), 0.03], "k": 20000.0, "c": 300.0, "pre": 0.03},
		{"name": "tibialis_l", "a": "shin_l", "pa": [Vector3(0.0, 0.05, 0.055), Vector3(0, 0, 1), 0.03], "b": "foot_l", "pb": [Vector3(0.0, 0.025, 0.08), Vector3(0, 1, 0), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "tibialis_r", "a": "shin_r", "pa": [Vector3(0.0, 0.05, 0.055), Vector3(0, 0, 1), 0.03], "b": "foot_r", "pb": [Vector3(0.0, 0.025, 0.08), Vector3(0, 1, 0), 0.03], "k": 15000.0, "c": 250.0, "pre": 0.03},
		{"name": "peroneus_l", "a": "shin_l", "pa": [Vector3(0.055, 0.0, 0.0), Vector3(1, 0, 0), 0.02], "b": "foot_l", "pb": [Vector3(0.06, 0.0, 0.0), Vector3(1, 0, 0), 0.03], "k": 8000.0, "c": 150.0, "pre": 0.02},
		{"name": "peroneus_r", "a": "shin_r", "pa": [Vector3(-0.055, 0.0, 0.0), Vector3(-1, 0, 0), 0.02], "b": "foot_r", "pb": [Vector3(-0.06, 0.0, 0.0), Vector3(-1, 0, 0), 0.03], "k": 8000.0, "c": 150.0, "pre": 0.02},
	],
}
static var _parts_cache := {}
static var _joints_cache := {}


## Joint table for the active engine (JOINTS with that engine's re-parenting, plus appended joints).
static func joints() -> Array:
	var k := engine_key()
	if _joints_cache.has(k):
		return _joints_cache[k]
	var o: Dictionary = JOINT_OVERRIDES.get(k, {})
	var out: Array = []
	for j in JOINTS:
		var d: Dictionary = (j as Dictionary).duplicate()
		if o.has(d["name"]):
			d.merge(o[d["name"]], true)
		out.append(d)
	for j in JOINT_ADD.get(k, []):
		out.append(j)
	_joints_cache[k] = out
	return out


## Tendon table for the active engine (empty on GodotPhysics).
static func tendons() -> Array:
	return TENDONS.get(engine_key(), [])


const TENDON_GROUPS := ["spine", "hips", "knees", "ankles"]


## Map a Jolt tendon name to its group index (0=spine, 1=hips, 2=knees, 3=ankles), or -1 if unknown.
static func tendon_group_index(tendon_name: String) -> int:
	if tendon_name.begins_with("erector") or tendon_name.begins_with("abdominal") or tendon_name.begins_with("oblique"):
		return 0
	if tendon_name.begins_with("hip_") or tendon_name.begins_with("glute") or tendon_name.begins_with("abductor"):
		return 1
	if tendon_name.begins_with("quad") or tendon_name.begins_with("hamstring"):
		return 2
	if tendon_name.begins_with("calf") or tendon_name.begins_with("tibialis") or tendon_name.begins_with("peroneus"):
		return 3
	return -1


## Trunk parts that exist on the active engine.
static func trunk_parts() -> Array:
	var out: Array = []
	for n in ["pelvis", "abdomen", "torso", "head"]:
		if part_index(n) >= 0:
			out.append(n)
	return out


## 4 surface points of a tendon patch [centre, normal, spread] (part-local, rest frame).
static func patch_points(patch: Array) -> Array:
	var c: Vector3 = patch[0]
	var n: Vector3 = (patch[1] as Vector3).normalized()
	var s := float(patch[2])
	var t1 := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	var t2 := n.cross(t1).normalized()
	return [c + (t1 + t2) * s * 0.7071, c + (t1 - t2) * s * 0.7071, c + (-t1 + t2) * s * 0.7071, c + (-t1 - t2) * s * 0.7071]


## Part table for the active engine (PARTS plus that engine's overrides).
static func parts() -> Array:
	var k := engine_key()
	if _parts_cache.has(k):
		return _parts_cache[k]
	var o: Dictionary = PART_OVERRIDES.get(k, {})
	var out: Array = []
	for p in PARTS:
		var d: Dictionary = (p as Dictionary).duplicate()
		if o.has(d["name"]):
			d.merge(o[d["name"]], true)
		out.append(d)
	for p in PART_ADD.get(k, []):
		out.append(p)
	_parts_cache[k] = out
	return out


## Pose definition for the active engine.
static func pose_def(pose: String) -> Dictionary:
	var o: Dictionary = POSE_OVERRIDES.get(engine_key(), {})
	if o.has(pose):
		return o[pose]
	return POSES.get(pose, POSES["stand"])


static func engine_key() -> String:
	var e := str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT"))
	return "jolt" if e.to_lower().contains("jolt") else "godotphysics"


const EXTRA_NAMES := ["com_x", "com_y", "com_z", "com_vx", "com_vy", "com_vz", "head_y", "pelvis_y", "chest_up", "spine_up",
	"energy_step", "energy_total", "fallen", "trunk_contact", "n_support", "max_limit_violation"]


static func part_index(name: String) -> int:
	for i in parts().size():
		if parts()[i]["name"] == name:
			return i
	return -1


## Flattened dof table: [{"name", "joint", "axis", "lo", "hi", "kp", "kd", "tmax"}] in a fixed order.
static func dofs() -> Array:
	var out: Array = []
	var jl := joints()
	for ji in jl.size():
		for d in jl[ji]["dofs"]:
			out.append({"name": d[0], "joint": ji, "axis": d[1], "lo": d[2], "hi": d[3], "kp": d[4], "kd": d[5], "tmax": d[6]})
	return out


static func dof_count() -> int:
	return dofs().size()


static func obs_names() -> PackedStringArray:
	var out := PackedStringArray()
	for d in dofs():
		out.append("q_" + d["name"])
	for d in dofs():
		out.append("qd_" + d["name"])
	for n in OBS_NAMES_TAIL:
		out.append(n)
	return out


static func obs_dim() -> int:
	return dof_count() * 2 + OBS_NAMES_TAIL.size()


static func total_mass() -> float:
	var m := 0.0
	for p in parts():
		m += float(p["mass"])
	return m


## Pose dof vector (clamped to limits) for a named pose.
static func pose_q(pose: String) -> PackedFloat32Array:
	var p: Dictionary = pose_def(pose)
	var out := PackedFloat32Array()
	for d in dofs():
		out.append(clampf(float(p["q"].get(d["name"], 0.0)), d["lo"], d["hi"]))
	return out


## Lowest extent of a part shape below its centre along world up, for a part basis.
static func down_extent(part: Dictionary, b: Basis) -> float:
	var up := Vector3.UP
	if part["shape"] == "box":
		var h: Vector3 = part["size"] * 0.5
		return absf(b.x.dot(up)) * h.x + absf(b.y.dot(up)) * h.y + absf(b.z.dot(up)) * h.z
	var r := float(part["radius"])
	var half_seg := float(part["height"]) * 0.5 - r
	return r + absf(b.y.dot(up)) * half_seg


## Forward kinematics: part transforms (array, parts() order) for dof angles q and root rotation, lifted to rest on y=0
## and placed at (origin.x, *, origin.z).
static func forward_kinematics(q: PackedFloat32Array, root_x: float, origin := Vector3.ZERO, clearance := 0.004) -> Array:
	var dl := dofs()
	var xf: Array = []
	xf.resize(parts().size())
	var root_basis := Basis(Vector3.RIGHT, root_x)
	xf[0] = Transform3D(root_basis, root_basis * parts()[0]["pos"])
	var angles := {}
	for i in dl.size():
		angles[dl[i]["name"]] = q[i] if i < q.size() else 0.0
	var done := {0: true}
	var order: Array = []
	var pending: Array = joints().duplicate()
	while not pending.is_empty():          # parents before children (appended joints may come later in the table)
		var left: Array = []
		for j in pending:
			if done.has(part_index(j["parent"])):
				order.append(j)
				done[part_index(j["child"])] = true
			else:
				left.append(j)
		if left.size() == pending.size():
			break
		pending = left
	for j in order:
		var pi_ := part_index(j["parent"])
		var ci := part_index(j["child"])
		var e := Vector3.ZERO
		for d in j["dofs"]:
			if d[1] == "x":
				e.x = angles[d[0]]
			elif d[1] == "y":
				e.y = angles[d[0]]
			else:
				e.z = angles[d[0]]
		var a: Vector3 = j["anchor"]
		var t: Transform3D = xf[pi_] * Transform3D(Basis(), a - parts()[pi_]["pos"]) * Transform3D(Basis.from_euler(e, EULER_ORDER), Vector3.ZERO) \
			* Transform3D(Basis(), parts()[ci]["pos"] - a)
		xf[ci] = t
	var low := INF
	for i in parts().size():
		var t: Transform3D = xf[i]
		low = minf(low, t.origin.y - down_extent(parts()[i], t.basis))
	var shift := Vector3(origin.x, clearance - low + origin.y, origin.z)
	for i in parts().size():
		xf[i] = Transform3D(xf[i].basis, xf[i].origin + shift)
	return xf


## Approximate inertia about each dof's joint (whole distal subtree as point masses + rod terms), for implicit PD.
static func dof_inertia() -> PackedFloat32Array:
	var children := {}
	for j in joints():
		if not children.has(j["parent"]):
			children[j["parent"]] = []
		children[j["parent"]].append(j["child"])
	var out := PackedFloat32Array()
	for d in dofs():
		var j: Dictionary = joints()[d["joint"]]
		var a: Vector3 = j["anchor"]
		var stack: Array = [j["child"]]
		var inertia := 0.0
		while not stack.is_empty():
			var n: String = stack.pop_back()
			var p: Dictionary = parts()[part_index(n)]
			var r: Vector3 = p["pos"] - a
			var dist2 := (r.y * r.y + r.z * r.z) if d["axis"] == "x" else ((r.x * r.x + r.z * r.z) if d["axis"] == "y" else (r.x * r.x + r.y * r.y))
			var l := float(p["height"]) if p["shape"] == "capsule" else float(p["size"].y)
			inertia += float(p["mass"]) * (dist2 + l * l / 12.0)
			for c in children.get(n, []):
				stack.append(c)
		out.append(maxf(inertia, 0.01))
	return out
