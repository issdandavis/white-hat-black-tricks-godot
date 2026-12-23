class_name CameraColliders
extends RefCounted
## Dec 9 controls (Peyton's spec §5): camera-only colliders. Every wall-like mesh (>= 1.2 m tall, <= 0.45 m
## thin, >= 0.8 m long) under `root` that has no collider of its own gets a StaticBody3D box on physics
## layer 5 only. The player's SpringArm3D checks layer 5; bodies (Jules, NPCs, the board) never do, so
## nothing about walking changes.
const LAYER := 1 << 4

static func add(root: Node) -> int:
	var n := 0
	for mi in _meshes(root, []):
		var m := mi as MeshInstance3D
		if m.get_parent() is CollisionObject3D:
			continue
		var bb: AABB = m.get_aabb()
		var sz := bb.size.abs()
		var gs: Vector3 = (m.global_transform.basis * sz).abs()
		if gs.y < 1.2 or minf(gs.x, gs.z) > 0.45 or maxf(gs.x, gs.z) < 0.8:
			continue
		var sb := StaticBody3D.new()
		sb.name = "CamOnly"
		sb.collision_layer = LAYER
		sb.collision_mask = 0
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = sz
		cs.shape = sh
		cs.position = bb.get_center()
		sb.add_child(cs)
		m.add_child(sb)
		n += 1
	return n

static func _meshes(n: Node, out: Array) -> Array:
	for c in n.get_children():
		if c is MeshInstance3D:
			out.append(c)
		_meshes(c, out)
	return out
