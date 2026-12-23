class_name TerrainFootIK
extends RefCounted

## Analytical two-bone leg IK + terrain raycaster for flat and bumpy surfaces.
## Applies single-frame (non-accumulating) pelvis suspension + hip/knee/ankle bends
## on top of the current pre-programmed animation pose.

var skeleton: Skeleton3D
var idx_pelvis: int = -1
var idx_thigh_l: int = -1
var idx_calf_l: int = -1
var idx_foot_l: int = -1
var idx_thigh_r: int = -1
var idx_calf_r: int = -1
var idx_foot_r: int = -1

var thigh_len: float = 0.39
var calf_len: float = 0.395

var last_sample: Dictionary = {
	"ground_y": 0.0,
	"ground_normal": Vector3.UP,
	"ground_pitch": 0.0,
	"ground_roll": 0.0,
	"bump_delta_l": 0.0,
	"bump_delta_r": 0.0,
	"foot_err_l": 0.0,
	"foot_err_r": 0.0,
}

func bind(skel: Skeleton3D) -> void:
	skeleton = skel
	if skeleton == null:
		return
	idx_pelvis = skeleton.find_bone("pelvis")
	idx_thigh_l = skeleton.find_bone("thigh_l")
	idx_calf_l = skeleton.find_bone("calf_l")
	idx_foot_l = skeleton.find_bone("foot_l")
	idx_thigh_r = skeleton.find_bone("thigh_r")
	idx_calf_r = skeleton.find_bone("calf_r")
	idx_foot_r = skeleton.find_bone("foot_r")

func _raycast_y(space: PhysicsDirectSpaceState3D, world_xz: Vector3, start_y: float = 6.0) -> Dictionary:
	var from := Vector3(world_xz.x, start_y, world_xz.z)
	var to := Vector3(world_xz.x, -4.0, world_xz.z)
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.collision_mask = 1
	var hit: Dictionary = space.intersect_ray(q)
	if hit.is_empty():
		return {"hit": false, "y": 0.0, "normal": Vector3.UP}
	return {"hit": true, "y": hit["position"].y, "normal": hit["normal"].normalized()}

func sample_terrain(space: PhysicsDirectSpaceState3D, root_xf: Transform3D) -> Dictionary:
	var c_hit := _raycast_y(space, root_xf.origin, root_xf.origin.y + 4.0)
	var fwd: Vector3 = -root_xf.basis.z
	fwd.y = 0.0
	if fwd.length_squared() < 1e-6:
		fwd = Vector3.FORWARD
	fwd = fwd.normalized()
	var right: Vector3 = fwd.cross(Vector3.UP).normalized()

	var l_pos: Vector3 = root_xf.origin - right * 0.14 + fwd * 0.10
	var r_pos: Vector3 = root_xf.origin + right * 0.14 - fwd * 0.10
	var l_hit := _raycast_y(space, l_pos, root_xf.origin.y + 4.0)
	var r_hit := _raycast_y(space, r_pos, root_xf.origin.y + 4.0)

	var n: Vector3 = c_hit["normal"]
	var pitch: float = clampf(asin(clampf(-n.dot(fwd), -0.85, 0.85)), -0.6, 0.6)
	var roll: float = clampf(asin(clampf(-n.dot(right), -0.85, 0.85)), -0.6, 0.6)

	var gy: float = c_hit["y"]
	var b_l: float = clampf(l_hit["y"] - gy, -0.25, 0.25)
	var b_r: float = clampf(r_hit["y"] - gy, -0.25, 0.25)

	last_sample = {
		"ground_y": gy,
		"ground_normal": n,
		"ground_pitch": pitch,
		"ground_roll": roll,
		"bump_delta_l": b_l,
		"bump_delta_r": b_r,
		"ground_y_l": l_hit["y"],
		"ground_y_r": r_hit["y"],
		"normal_l": l_hit["normal"],
		"normal_r": r_hit["normal"],
		"foot_err_l": 0.0,
		"foot_err_r": 0.0,
	}
	return last_sample

func apply_walk_foot_ik(space: PhysicsDirectSpaceState3D, _root_node: Node3D,
		ml_pelvis_y: float, ml_l_knee: float, ml_r_knee: float, ik_enabled: bool) -> Dictionary:
	if skeleton == null or idx_pelvis < 0:
		return last_sample

	var skel_xf: Transform3D = skeleton.global_transform
	var lf_w: Vector3 = skel_xf * skeleton.get_bone_global_pose(idx_foot_l).origin
	var rf_w: Vector3 = skel_xf * skeleton.get_bone_global_pose(idx_foot_r).origin

	var l_hit := _raycast_y(space, lf_w, lf_w.y + 3.0)
	var r_hit := _raycast_y(space, rf_w, rf_w.y + 3.0)

	# Foot sole sits 0.095 m below foot_l/foot_r bone origin
	var sole_offset: float = 0.095
	var raw_err_l: float = absf((lf_w.y - sole_offset) - l_hit["y"])
	var raw_err_r: float = absf((rf_w.y - sole_offset) - r_hit["y"])
	# Stance foot is whichever foot is lower (closer to pavement) during the walk cycle
	var stance_raw: float = minf(raw_err_l, raw_err_r)

	if not ik_enabled:
		last_sample["foot_err_l"] = stance_raw
		last_sample["foot_err_r"] = stance_raw
		return last_sample

	# 1. Single-frame (non-accumulating) pelvis drop to conform to lowest foot contact
	var base_gy: float = last_sample["ground_y"]
	var min_foot_gy: float = minf(l_hit["y"], r_hit["y"])
	var drop_needed: float = clampf(min_foot_gy - base_gy, -0.14, 0.0)
	var pel_pos: Vector3 = skeleton.get_bone_pose_position(idx_pelvis)
	pel_pos.y += clampf(drop_needed * 0.65 + ml_pelvis_y * 0.35, -0.12, 0.02)
	skeleton.set_bone_pose_position(idx_pelvis, pel_pos)

	# 2. Analytical two-bone leg IK bend for bump height absorption
	var dl: float = clampf((l_hit["y"] - base_gy) - drop_needed * 0.5, 0.0, 0.24)
	var dr: float = clampf((r_hit["y"] - base_gy) - drop_needed * 0.5, 0.0, 0.24)

	_apply_leg_bend(idx_thigh_l, idx_calf_l, idx_foot_l, dl, ml_l_knee, last_sample["ground_pitch"])
	_apply_leg_bend(idx_thigh_r, idx_calf_r, idx_foot_r, dr, ml_r_knee, last_sample["ground_pitch"])

	# Re-measure stance foot grounding error after single-frame IK
	var lf_w2: Vector3 = skel_xf * skeleton.get_bone_global_pose(idx_foot_l).origin
	var rf_w2: Vector3 = skel_xf * skeleton.get_bone_global_pose(idx_foot_r).origin
	var post_l: float = absf((lf_w2.y - sole_offset) - l_hit["y"])
	var post_r: float = absf((rf_w2.y - sole_offset) - r_hit["y"])
	var stance_post: float = minf(post_l, post_r)
	last_sample["foot_err_l"] = stance_post
	last_sample["foot_err_r"] = stance_post
	return last_sample

func _apply_leg_bend(idx_thigh: int, idx_calf: int, idx_foot: int,
		lift_m: float, ml_knee_extra: float, slope_pitch: float) -> void:
	if idx_thigh < 0 or idx_calf < 0 or idx_foot < 0:
		return
	var rest_reach: float = thigh_len + calf_len - 0.02
	var target_reach: float = clampf(rest_reach - maxf(0.0, lift_m), 0.46, thigh_len + calf_len - 0.005)
	var cos_k: float = clampf((thigh_len * thigh_len + calf_len * calf_len - target_reach * target_reach) / (2.0 * thigh_len * calf_len), -0.95, 0.995)
	var extra_knee: float = clampf((PI - acos(cos_k)) * 0.45 + maxf(0.0, ml_knee_extra) * 0.35, 0.0, 0.65)

	var q_thigh: Quaternion = skeleton.get_bone_pose_rotation(idx_thigh)
	var q_calf: Quaternion = skeleton.get_bone_pose_rotation(idx_calf)
	var q_foot: Quaternion = skeleton.get_bone_pose_rotation(idx_foot)

	skeleton.set_bone_pose_rotation(idx_thigh, q_thigh * Quaternion(Vector3.RIGHT, extra_knee * 0.55))
	skeleton.set_bone_pose_rotation(idx_calf, q_calf * Quaternion(Vector3.RIGHT, -extra_knee))
	skeleton.set_bone_pose_rotation(idx_foot, q_foot * Quaternion(Vector3.RIGHT, extra_knee * 0.42 + slope_pitch * 0.55))
