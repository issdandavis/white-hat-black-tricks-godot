class_name Poser
extends RefCounted
## Procedural posing for the project's UE-style rigs (no sit animation ships with them).
## Works in skeleton space: each call rotates a bone so it (or one of its axes) points a chosen way.

var sk: Skeleton3D

func _init(s: Skeleton3D) -> void:
	sk = s

func idx(n: String) -> int:
	return sk.find_bone(n)

func gpose(i: int) -> Transform3D:
	return sk.get_bone_global_pose(i)

func set_global(i: int, g: Transform3D) -> void:
	sk.set_bone_global_pose(i, g)
	sk.force_update_all_bone_transforms()

## Rotate bone i (about its own origin) so the direction it currently points
## (toward its child bone c) ends up pointing along 'want' (skeleton space).
func aim_child(i: int, c: int, want: Vector3) -> void:
	var gi := gpose(i)
	var cur := (gpose(c).origin - gi.origin).normalized()
	var q := Quaternion(cur, want.normalized())
	var ng := Transform3D(Basis(q) * gi.basis, gi.origin)
	set_global(i, ng)

## Rotate bone i so its local axis 'axis' (skeleton-space direction of that axis now) points along 'want'.
func aim_axis(i: int, axis: Vector3, want: Vector3) -> void:
	var gi := gpose(i)
	var cur := (gi.basis * axis).normalized()
	var q := Quaternion(cur, want.normalized())
	set_global(i, Transform3D(Basis(q) * gi.basis, gi.origin))

func rotate_global(i: int, axis: Vector3, angle: float) -> void:
	var gi := gpose(i)
	var q := Quaternion(axis.normalized(), angle)
	set_global(i, Transform3D(Basis(q) * gi.basis, gi.origin))

func move(i: int, offset: Vector3) -> void:
	var gi := gpose(i)
	set_global(i, Transform3D(gi.basis, gi.origin + offset))

func pos(n: String) -> Vector3:
	return gpose(idx(n)).origin

func reset() -> void:
	sk.reset_bone_poses()
	sk.force_update_all_bone_transforms()

## Two-bone IK: move the end bone (e.g. hand) to target, keeping the limb plane close to 'pole'.
func two_bone(a: String, b: String, c: String, target: Vector3, pole: Vector3) -> void:
	var ia := idx(a); var ib := idx(b); var ic := idx(c)
	var pa := pos(a); var pb := pos(b); var pc := pos(c)
	var lab := pa.distance_to(pb); var lbc := pb.distance_to(pc)
	var d := clampf(pa.distance_to(target), 0.05, lab + lbc - 0.005)
	var dir := (target - pa).normalized()
	var cosA := clampf((lab * lab + d * d - lbc * lbc) / (2.0 * lab * d), -1.0, 1.0)
	var angA := acos(cosA)
	var n := (pole - pa)
	n = (n - dir * n.dot(dir))
	if n.length() < 0.001:
		n = Vector3.UP - dir * Vector3.UP.dot(dir)
	n = n.normalized()
	var newB := pa + (dir * cos(angA) + n * sin(angA)) * lab
	aim_child(ia, ib, newB - pa)
	var pb2 := pos(b)
	aim_child(ib, ic, target - pb2)
