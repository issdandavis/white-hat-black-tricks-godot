extends SceneTree
var main: Node
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	for i in 10:
		await physics_frame
	var y := WorldBuilder.FLOOR_Y
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var x := -5.8
	var line := ""
	while x <= 5.8:
		line = "%5.1f " % x
		var z := -13.8
		while z <= -4.2:
			var q := PhysicsShapeQueryParameters3D.new()
			var sh := CapsuleShape3D.new()
			sh.radius = 0.35
			sh.height = 1.6
			q.shape = sh
			q.transform = Transform3D(Basis.IDENTITY, Vector3(x, y + 0.9, z))
			var hits := space.intersect_shape(q, 4)
			var fl := PhysicsRayQueryParameters3D.create(Vector3(x, y + 0.5, z), Vector3(x, y - 0.5, z))
			var fh := space.intersect_ray(fl)
			var c := "."
			if fh.is_empty():
				c = " "
			elif not hits.is_empty():
				c = "#"
			if Vector3(x, y, z).distance_to(Vector3(-2.7, y, -11.0)) < 2.3:
				c = "b" if c == "." else c
			line += c
			z += 0.25
		print(line)
		x += 0.25
	quit()
