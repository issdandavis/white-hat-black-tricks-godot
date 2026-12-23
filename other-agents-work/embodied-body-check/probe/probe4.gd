extends Node3D
var bodies := []
var t := 0
var configs := [[12.0, 8.0, 0.5], [12.0, 8.0, 1.0], [60.0, 20.0, 1.0], [120.0, 20.0, 1.0], [30.0, 15.0, 1.0], [200.0, 30.0, 1.0]]
func _ready():
	var g := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(80,1,80); c.shape = s; c.position.y = -0.5; g.add_child(c); add_child(g)
	for i in configs.size() * 2:
		var cf: Array = configs[i % configs.size()]
		var b := EmbodiedBody.new(); b.build_on_ready = false; b.manual_step = true; b.group = i; b.position = Vector3(i * 3, 0, 0)
		b.servo_gain = cf[0]; b.servo_max_speed = cf[1]; b.limit_softness = cf[2]
		add_child(b)
		if i < configs.size():
			b.reset("stand")
		else:
			b.reset("stand")
			var q := PackedFloat32Array(); q.resize(17); q[7] = -1.0; q[8] = -1.0; q[13] = 0.6; q[14] = 0.6; q[9] = -0.6; q[11] = -0.6
			b.set_target_angles(q)
		bodies.append(b)
func _physics_process(d):
	for b in bodies: b.physics_tick(d)
	t += 1
	if t == 30 or t == 120 or t == 300:
		for i in bodies.size():
			var o: PackedFloat32Array = bodies[i].get_observation()
			print("t", t, " cfg ", configs[i % configs.size()], " ", "stand" if i < configs.size() else "crouch", " head ", snappedf(o[54], 0.01), " elbow ", snappedf(o[7], 0.02), " knee ", snappedf(o[13], 0.02), " hip ", snappedf(o[9], 0.02), " vmax ", snappedf(Array(o.slice(17, 34)).map(func(x): return absf(x)).max(), 0.1))
	if t == 300: get_tree().quit()
