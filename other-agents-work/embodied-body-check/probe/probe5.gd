extends Node3D
var bodies := []
var t := 0
var errs := []
var configs := [[0.0, 1.0], [0.1, 1.0], [0.1, 3.0], [0.3, 1.0], [0.3, 3.0], [0.3, 6.0], [0.6, 3.0], [1.0, 3.0]]
func _ready():
	var g := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(200,1,80); c.shape = s; c.position = Vector3(40, -0.5, 0); g.add_child(c); add_child(g)
	for i in configs.size() * 2:
		var cf: Array = configs[i % configs.size()]
		var b := EmbodiedBody.new(); b.build_on_ready = false; b.manual_step = true; b.group = i; b.position = Vector3(i * 3, 0, 0)
		b.armature = cf[0]; b.pd_coupling = cf[1]
		add_child(b)
		b.reset("stand" if i < configs.size() else "quadruped")
		if i >= configs.size():
			var q := EmbodiedBodySpec.pose_q("quadruped")
			q[13] = 1.2; q[14] = 1.2; q[3] = -1.0; q[5] = -1.0
			b.set_target_angles(q)
		bodies.append(b)
		errs.append(0.0)
func _physics_process(d):
	for b in bodies: b.physics_tick(d)
	t += 1
	for i in bodies.size():
		var b: EmbodiedBody = bodies[i]
		var o := b.get_observation(); var tg := b.get_targets()
		var e := 0.0
		for k in 17: e += absf(o[k] - tg[k])
		errs[i] += e / 17.0
	if t == 180:
		for i in bodies.size():
			var o: PackedFloat32Array = bodies[i].get_observation()
			print("cfg ", configs[i % configs.size()], " ", "stand" if i < configs.size() else "quad", " head ", snappedf(o[54], 0.01), " mean|err| ", snappedf(errs[i] / t, 0.001), " knee ", snappedf(o[13], 0.02), " vmax ", snappedf(Array(o.slice(17, 34)).map(func(x): return absf(x)).max(), 0.1), " viol ", snappedf(bodies[i].get_extras()[15], 0.01))
		get_tree().quit()
