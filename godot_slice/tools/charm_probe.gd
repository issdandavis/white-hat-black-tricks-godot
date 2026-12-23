extends SceneTree
## temp probe for charm debugging (not committed)
const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
func _initialize() -> void:
	_run.call_deferred()
func _frames(n: int) -> void:
	for i in n:
		await process_frame
func all(n: Node, out: Array) -> void:
	out.append(n)
	for c in n.get_children():
		all(c, out)
func hray(space: PhysicsDirectSpaceState3D, x: float, z: float, from_y: float) -> String:
	var h: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, from_y, z), Vector3(x, -5, z)))
	return "%.2f" % float(h["position"].y) if h else "-"
func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("player") != null and cs.get("gulls") != null:
			m = cs
			break
	await _frames(120)
	var space: PhysicsDirectSpaceState3D = m.get_viewport().world_3d.direct_space_state
	var nodes: Array = []
	all(m, nodes)
	for c in m.critters.critters:
		if c["kind"] != "crow":
			continue
		var p: Vector3 = (c["node"] as Node3D).global_position
		print("CROW ", p)
		for n in nodes:
			if n is MeshInstance3D and (n as MeshInstance3D).mesh and not str(n.name).begins_with("Critter"):
				var ab: AABB = (n as MeshInstance3D).global_transform * (n as MeshInstance3D).get_aabb()
				if ab.grow(0.5).has_point(p) or (ab.position.x < p.x + 1 and ab.end.x > p.x - 1 and ab.position.z < p.z + 1 and ab.end.z > p.z - 1 and ab.end.y > p.y - 1 and ab.position.y < p.y + 6):
					print("   MESH ", n.name, " parent=", n.get_parent().name, " aabb=", ab, " surf=", (n as MeshInstance3D).mesh.get_surface_count())
		for n in nodes:
			if n is MeshInstance3D and (n as MeshInstance3D).mesh and not str(n.name).begins_with("Critter"):
				var ab: AABB = (n as MeshInstance3D).global_transform * (n as MeshInstance3D).get_aabb()
				if ab.size.x > 100.0 or not (ab.position.x - 0.5 < p.x and ab.end.x + 0.5 > p.x and ab.position.z - 0.5 < p.z and ab.end.z + 0.5 > p.z):
					continue
				if ab.end.y < p.y + 0.5:
					continue
				var mesh: Mesh = (n as MeshInstance3D).mesh
				var verts := {}
				for si in mesh.get_surface_count():
					var arr: Array = mesh.surface_get_arrays(si)
					for v in arr[Mesh.ARRAY_VERTEX]:
						var w: Vector3 = (n as MeshInstance3D).global_transform * v
						if w.y > p.y - 0.6:
							verts["%.2f,%.2f,%.2f" % [w.x, w.y, w.z]] = true
				var ks := verts.keys()
				ks.sort()
				print("   VERTS ", n.name, " n=", ks.size(), " ", " ".join(ks.slice(0, 80)))
		# slice along x at crow z
		var s := "   XSLICE z=%.1f:" % p.z
		var x := p.x - 8.0
		while x <= p.x + 8.0:
			s += " %.1f:%s" % [x, hray(space, x, p.z, 60.0)]
			x += 0.5
		print(s)
		s = "   ZSLICE x=%.1f:" % p.x
		var z := p.z - 8.0
		while z <= p.z + 8.0:
			s += " %.1f:%s" % [z, hray(space, p.x, z, 60.0)]
			z += 0.5
		print(s)
		# horizontal rays from the street side toward the crow at several heights
		for hy in [p.y + 0.2, p.y + 0.6, p.y + 1.0, p.y + 1.5, p.y + 2.0]:
			var from := Vector3(-150.0 if p.x > -150.0 else -150.0, hy, p.z)
			var dirx := 1.0 if p.x < -150.0 else -1.0
			var h: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3(dirx * 30.0, 0, 0)))
			print("   HRAY y=%.2f hit=" % hy, h["position"] if h else "none")
	quit(0)
