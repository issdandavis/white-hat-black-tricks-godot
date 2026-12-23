class_name HandPoseLibrary
extends RefCounted
## Applies learned hand poses (from hand_joint_ml) to a Jules/Mara Skeleton3D.
## Pose library JSON: {"poses": {"ml_typing": {"bones": {"index_01_l": {"quat_xyzw": [x,y,z,w]}, ...}}}}
## Quaternions are local rotations relative to the bone rest, identical to Blender pose-bone
## rotation_quaternion (bone-local axes), so they can be set directly with set_bone_pose_rotation.

var poses: Dictionary = {}

func load_library(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("HandPoseLibrary: cannot open " + path)
		return false
	var data = JSON.parse_string(f.get_as_text())
	f.close()
	if typeof(data) != TYPE_DICTIONARY or not data.has("poses"):
		return false
	poses = data["poses"]
	return true

func pose_names() -> Array:
	return poses.keys()

## weight 1.0 = full pose, lower values blend from the current bone pose.
func apply_pose(skel: Skeleton3D, pose_name: String, weight: float = 1.0) -> int:
	if not poses.has(pose_name):
		push_error("HandPoseLibrary: unknown pose " + pose_name)
		return 0
	var bones: Dictionary = poses[pose_name]["bones"]
	var applied := 0
	for bname in bones.keys():
		var idx := skel.find_bone(bname)
		if idx < 0:
			continue
		var q: Array = bones[bname]["quat_xyzw"]
		var target := Quaternion(q[0], q[1], q[2], q[3]).normalized()
		if weight < 1.0:
			target = skel.get_bone_pose_rotation(idx).slerp(target, weight)
		skel.set_bone_pose_rotation(idx, target)
		applied += 1
	return applied

static func find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for c in n.get_children():
		var s := find_skeleton(c)
		if s:
			return s
	return null
