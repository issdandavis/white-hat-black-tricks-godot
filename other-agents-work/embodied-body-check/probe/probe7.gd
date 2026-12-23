extends Node3D
func _ready() -> void:
	Engine.max_physics_steps_per_frame = 1
	var g := StaticBody3D.new()
	var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(40, 1, 40); cs.shape = bs; cs.position.y = -0.5
	g.add_child(cs); add_child(g)
	var b := EmbodiedBody.new(); b.build_on_ready = false; b.manual_step = true; b.drive = "motor"
	add_child(b); b.reset("stand", 1, 0.0)
	var q := EmbodiedBodySpec.pose_q("stand")
	b.set_target_angles(q)
	print("engine ", ProjectSettings.get_setting("physics/3d/physics_engine"), " profile ", b.gain_profile)
	for p in b.parts:
		print("  ", p.name, " pos ", p.global_position.snappedf(0.001), " rot ", p.global_rotation.snappedf(0.001))
	for i in 600:
		await get_tree().physics_frame
		b.physics_tick(1.0 / 60.0)
		if i % 60 == 0:
			var com := Vector3.ZERO; var m := 0.0
			for p in b.parts:
				com += p.global_position * p.mass; m += p.mass
			com /= m
			var f: RigidBody3D = b.parts[11]
			var toe := f.global_transform * Vector3(0, -0.03, 0.13)
			var heel := f.global_transform * Vector3(0, -0.03, -0.13)
			print("t%02d com z %.3f  heel %s toe %s  pelvis w %s  foot w %s  torso z %.3f q %s" % [i, com.z, heel.snappedf(0.001), toe.snappedf(0.001), b.parts[0].angular_velocity.snappedf(0.01), f.angular_velocity.snappedf(0.01), b.parts[1].global_position.z, str(Array(b.get_observation().slice(0, 18)).map(func(x): return snappedf(x, 0.01)))])
	get_tree().quit()
