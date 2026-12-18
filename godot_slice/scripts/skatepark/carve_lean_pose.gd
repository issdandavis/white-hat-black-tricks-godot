class_name CarveLeanPose
extends RefCounted

## Graphy 2's refreshed banked-wall carve-lean + counter-push posture helper (Dec 17 2026).
## Applies inside carve lean (target ~14-22 deg on walls; 23.6 deg mid-wall / 18.5 deg exit),
## counter-push torso twist, outstretched balance arms, pelvis drop, and two-bone leg IK lock
## on a 23-bone skater Skeleton3D. Uses AnimationPlayer manual callback mode so clips cannot
## overwrite the procedural pose between frames.

var skeleton: Skeleton3D
var anim_player: AnimationPlayer
var foot_ik: TerrainFootIK

var idx_pelvis: int = -1
var idx_spine1: int = -1
var idx_spine2: int = -1
var idx_spine3: int = -1
var idx_uarm_l: int = -1
var idx_uarm_r: int = -1
var idx_ball_l: int = -1
var idx_ball_r: int = -1

var visual_lean_deg: float = 0.0

func bind(skel: Skeleton3D, ap: AnimationPlayer = null) -> bool:
	skeleton = skel
	anim_player = ap
	if skeleton == null:
		return false
	if anim_player != null:
		anim_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	foot_ik = TerrainFootIK.new()
	foot_ik.bind(skeleton)
	idx_pelvis = skeleton.find_bone("pelvis")
	idx_spine1 = skeleton.find_bone("spine_01")
	idx_spine2 = skeleton.find_bone("spine_02")
	idx_spine3 = skeleton.find_bone("spine_03")
	idx_uarm_l = skeleton.find_bone("upperarm_l")
	idx_uarm_r = skeleton.find_bone("upperarm_r")
	idx_ball_l = skeleton.find_bone("ball_l")
	idx_ball_r = skeleton.find_bone("ball_r")
	return idx_pelvis >= 0

func apply_carve_pose(root_basis: Basis, carve_lean: float, drive: float, ramp_crouch: float, stance: Array = []) -> float:
	if skeleton == null or idx_pelvis < 0:
		return 0.0
	var mag: float = absf(carve_lean)
	var inside: float = signf(carve_lean)
	var drop: float = 0.16 * (mag / deg_to_rad(22.0)) + 0.06 * ramp_crouch
	var sb: Basis = skeleton.global_transform.basis.inverse()
	var fwd: Vector3 = (sb * (-root_basis.z)).normalized()
	var right: Vector3 = (sb * root_basis.x).normalized()
	var up: Vector3 = (sb * Vector3.UP).normalized()

	_rotate_bone_global(idx_pelvis, Quaternion(fwd, carve_lean * 0.36))
	var pp: Vector3 = skeleton.get_bone_pose_position(idx_pelvis)
	pp.y -= drop
	skeleton.set_bone_pose_position(idx_pelvis, pp)

	var spine_share := [0.24, 0.21, 0.13]
	var twist := [0.15, 0.40, 0.55]
	var ids := [idx_spine1, idx_spine2, idx_spine3]
	for i in range(3):
		if ids[i] >= 0:
			_rotate_bone_global(ids[i], Quaternion(fwd, carve_lean * spine_share[i]))
			_rotate_bone_global(ids[i], Quaternion(up, inside * mag * twist[i]))
	if ramp_crouch > 0.01 and idx_spine1 >= 0:
		_rotate_bone_global(idx_spine1, Quaternion(right, 0.25 * ramp_crouch))
		_rotate_bone_global(idx_pelvis, Quaternion(right, 0.10 * ramp_crouch))

	var arm_amt: float = 0.80 * (mag / deg_to_rad(22.0)) + 0.30 * ramp_crouch
	for side in [-1.0, 1.0]:
		var idx_arm: int = idx_uarm_l if side < 0.0 else idx_uarm_r
		if idx_arm < 0:
			continue
		var extra: float = 0.20 * drive if signf(side) == inside else 0.0
		_rotate_bone_global(idx_arm, Quaternion(fwd, -side * (arm_amt + extra)))

	if stance.size() == 4 and foot_ik != null:
		_solve_leg_to_target(root_basis, foot_ik.idx_thigh_l, foot_ik.idx_calf_l, foot_ik.idx_foot_l, idx_ball_l, stance[0], stance[2])
		_solve_leg_to_target(root_basis, foot_ik.idx_thigh_r, foot_ik.idx_calf_r, foot_ik.idx_foot_r, idx_ball_r, stance[1], stance[3])

	visual_lean_deg = measure_visual_lean(root_basis)
	return visual_lean_deg

func measure_visual_lean(root_basis: Basis) -> float:
	if skeleton == null or idx_pelvis < 0 or idx_spine3 < 0:
		return 0.0
	var sx: Transform3D = skeleton.global_transform
	var a: Vector3 = sx * skeleton.get_bone_global_pose(idx_pelvis).origin
	var b: Vector3 = sx * skeleton.get_bone_global_pose(idx_spine3).origin
	var v: Vector3 = (b - a).normalized()
	var right: Vector3 = root_basis.x
	right.y = 0.0
	right = right.normalized()
	return rad_to_deg(atan2(v.dot(right), v.dot(Vector3.UP)))

func _bone_global_rot(idx: int) -> Quaternion:
	return skeleton.get_bone_global_pose(idx).basis.orthonormalized().get_rotation_quaternion()

func _rotate_bone_global(idx: int, dq: Quaternion) -> void:
	var gq: Quaternion = _bone_global_rot(idx)
	var new_g: Quaternion = (dq * gq).normalized()
	var par: int = skeleton.get_bone_parent(idx)
	var pq := Quaternion.IDENTITY
	if par >= 0:
		pq = _bone_global_rot(par)
	skeleton.set_bone_pose_rotation(idx, (pq.inverse() * new_g).normalized())

func _aim_bone_child(idx: int, child: int, target: Vector3) -> void:
	var o: Vector3 = skeleton.get_bone_global_pose(idx).origin
	var c: Vector3 = skeleton.get_bone_global_pose(child).origin
	var cur: Vector3 = c - o
	var des: Vector3 = target - o
	if cur.length_squared() < 1e-10 or des.length_squared() < 1e-10:
		return
	_rotate_bone_global(idx, Quaternion(cur.normalized(), des.normalized()))

func _solve_leg_to_target(root_basis: Basis, thigh: int, calf: int, foot: int, ball: int, foot_t: Transform3D, ball_t: Transform3D) -> void:
	if thigh < 0 or calf < 0 or foot < 0:
		return
	var hip: Vector3 = skeleton.get_bone_global_pose(thigh).origin
	var knee: Vector3 = skeleton.get_bone_global_pose(calf).origin
	var ank: Vector3 = skeleton.get_bone_global_pose(foot).origin
	var tgt: Vector3 = foot_t.origin
	var l1: float = hip.distance_to(knee)
	var l2: float = knee.distance_to(ank)
	var to_t: Vector3 = tgt - hip
	var d: float = clampf(to_t.length(), absf(l1 - l2) + 0.002, l1 + l2 - 0.002)
	var dir: Vector3 = to_t.normalized()
	var fwd_s: Vector3 = skeleton.global_transform.basis.inverse() * (-root_basis.z)
	var pole: Vector3 = fwd_s - dir * fwd_s.dot(dir)
	if pole.length_squared() < 1e-6:
		pole = (knee - hip) - dir * (knee - hip).dot(dir)
	pole = pole.normalized()
	var a: float = (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)
	var h: float = sqrt(maxf(0.0, l1 * l1 - a * a))
	var knee_p: Vector3 = hip + dir * a + pole * h
	_aim_bone_child(thigh, calf, knee_p)
	_aim_bone_child(calf, foot, tgt)
	var par: int = skeleton.get_bone_parent(foot)
	var pq := Quaternion.IDENTITY
	if par >= 0:
		pq = _bone_global_rot(par)
	var want: Quaternion = foot_t.basis.orthonormalized().get_rotation_quaternion()
	skeleton.set_bone_pose_rotation(foot, (pq.inverse() * want).normalized())
	if ball >= 0:
		_aim_bone_child(foot, ball, ball_t.origin)
