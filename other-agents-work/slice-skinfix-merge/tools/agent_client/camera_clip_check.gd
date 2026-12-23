extends SceneTree
## Dec 9 controls check: indoor chase-camera clipping. Stands Jules on a grid inside the apartment (and the
## landing), turns the camera to 8 yaws, lets the spring arm settle, and counts views whose pivot->camera
## segment passes through a wall-like mesh (thin, >= 1.2 m tall) - i.e. the camera is behind / inside a wall.
##   godot --headless --path . -s res://tools/agent_client/camera_clip_check.gd
var main: Node

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _walls(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).visible:
			var bb: AABB = ((c as MeshInstance3D).global_transform * (c as MeshInstance3D).get_aabb()).abs()
			var thin := minf(bb.size.x, bb.size.z)
			if bb.size.y >= 1.2 and thin <= 0.45 and maxf(bb.size.x, bb.size.z) >= 0.8:
				out.append([bb.abs(), str(c.get_path()), c.get_parent() is StaticBody3D])
		_walls(c, out)

func _initialize() -> void:
	main = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	await _frames(30)
	var pl = main.player
	var apt: Node = main.find_child("JulesApartment", true, false)
	var walls: Array = []
	_walls(apt.get_parent(), walls)
	var nocol := walls.filter(func(w): return not w[2]).size()
	print("CAMCLIP walls=%d without_collider=%d" % [walls.size(), nocol])
	var y0: float = apt.get_child(0).global_position.y - 1.4
	var pts: Array = []
	for x in [-4.5, -2.5, -0.5, 1.5, 3.5, 5.0]:
		for z in [-12.8, -10.5, -8.0, -5.5]:
			pts.append(Vector3(x, 0, z))
	var bad := 0
	var total := 0
	var shortest := 99.0
	var close := 0
	var hidden := 0
	var ex: Array = []
	# free roam: no cutscene owns the camera
	pl.frozen = false
	pl.seated = false
	for p in pts:
		pl.stand_up(Vector3(p.x, y0 + 0.05, p.z))
		pl.frozen = false
		pl.velocity = Vector3.ZERO
		await _frames(4)
		for k in 8:
			pl.yaw = k * TAU / 8.0
			pl.pitch = -0.35
			await _frames(40)
			var a: Vector3 = pl.cam_pivot.global_position
			var b: Vector3 = pl.camera.global_position
			total += 1
			if total <= 3 or total % 50 == 0:
				print("CAMDBG %s yaw%d dist=%.2f len=%.2f hit=%.2f frozen=%s mask=%d pos=%s" % [p, k, a.distance_to(b), pl.spring.spring_length, pl.spring.get_hit_length(), pl.frozen, pl.spring.collision_mask, pl.global_position])
			shortest = minf(shortest, a.distance_to(b))
			if a.distance_to(b) < 1.0:
				close += 1
				if not pl.model.visible:
					hidden += 1
			for w in walls:
				if (w[0] as AABB).intersects_segment(a, b) or (w[0] as AABB).grow(0.12).has_point(b):
					bad += 1
					if ex.size() < 6:
						ex.append("%s yaw%d -> %s" % [p, k, w[1].get_file()])
					break
	print("CAMCLIP views=%d clipped=%d shortest_arm=%.2f arm_under_1m=%d jules_hidden_then=%d" % [total, bad, shortest, close, hidden])
	for e in ex:
		print("CAMCLIP_EX ", e)
	quit(0)
