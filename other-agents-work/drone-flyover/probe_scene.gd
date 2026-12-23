extends SceneTree
## Probe: dump scene geometry AABBs + test a skater waypoint-follow run (read-only on project).

var world: Node3D
var park: SkatePark
var pl
var log_lines: Array[String] = []

func _initialize() -> void:
	_run.call_deferred()

func _dump(n: Node, depth: int) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		var mi := n as MeshInstance3D
		var ab: AABB = mi.global_transform * mi.get_aabb()
		log_lines.append("MESH %s | pos=%s size=%s" % [str(mi.get_path()).replace("/root/ProbeWorld/", ""), str(ab.position.snapped(Vector3.ONE * 0.1)), str(ab.size.snapped(Vector3.ONE * 0.1))])
	elif n is MultiMeshInstance3D:
		var mmi := n as MultiMeshInstance3D
		var mm := mmi.multimesh
		var pts: Array[String] = []
		for i in mm.instance_count:
			var t := mm.get_instance_transform(i)
			pts.append(str((mmi.global_transform * t.origin).snapped(Vector3.ONE * 0.1)))
		var ab2: AABB = mmi.global_transform * mmi.get_aabb()
		log_lines.append("MM %s | count=%d meshsize=%s | %s" % [mmi.name, mm.instance_count, str(mm.mesh.get_aabb().size.snapped(Vector3.ONE * 0.1)) if mm.mesh else "?", ", ".join(pts)])
	for c in n.get_children():
		_dump(c, depth + 1)

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	root.size = Vector2i(1280, 720)
	world = Node3D.new()
	world.name = "ProbeWorld"
	root.add_child(world)
	var route := RouteNet.new()
	world.add_child(route)
	pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0.0, 0.1, 15.5)
	world.add_child(pl)
	park = load("res://scenes/skatepark/skatepark.tscn").instantiate()
	world.add_child(park)
	park.build(route, pl)
	for i in 4:
		await physics_frame
	_dump(world, 0)
	for n in park.npc_cast.npc_nodes:
		if n is Node3D:
			log_lines.append("NPC %s at %s" % [n.name, str((n as Node3D).global_position.snapped(Vector3.ONE * 0.1))])
	var f := FileAccess.open("/workspace/drone-flyover/probe_scene.txt", FileAccess.WRITE)
	f.store_string("\n".join(log_lines))
	f.close()
	print("PROBE_DUMP_DONE lines=", log_lines.size())
	quit(0)
