extends Node3D
var pairs := []
var t := 0
func mk(x: float, kind: String, torque: float):
	var a := RigidBody3D.new(); a.mass = 7.5; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.075; s.height = 0.46; c.shape = s; a.add_child(c); a.position = Vector3(x, 0.66, 0); a.collision_layer = 0; a.collision_mask = 0; add_child(a)
	var b := RigidBody3D.new(); b.mass = 3.5; var c2 := CollisionShape3D.new(); var s2 := CapsuleShape3D.new(); s2.radius = 0.055; s2.height = 0.4; c2.shape = s2; b.add_child(c2); b.position = Vector3(x, 0.27, 0); b.collision_layer = 0; b.collision_mask = 0; add_child(b)
	var j: Joint3D
	if kind == "hinge":
		var h := HingeJoint3D.new(); h.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(x, 0.45, 0))
		h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true)
		h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, -2.4); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, 0.0)
		j = h
	else:
		var g := Generic6DOFJoint3D.new(); g.position = Vector3(x, 0.45, 0)
		g.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, -2.4); g.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.0)
		for f in ["y","z"]:
			g.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, 0.0); g.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.0)
		if kind == "g6_stiff":
			for f in ["x","y","z"]:
				g.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_LIMIT_SOFTNESS, 1.0); g.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_ERP, 0.8)
		j = g
	add_child(j); j.node_a = j.get_path_to(a); j.node_b = j.get_path_to(b)
	pairs.append([a, b, torque, "%s tq=%d" % [kind, torque], 0.0, 0.0, 0.0])
func _ready():
	PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY, 0.0)
	var x := 0.0
	for k in ["g6", "g6_stiff", "hinge"]:
		for tq in [-300.0, -30.0, 30.0, 300.0]:
			mk(x, k, tq); x += 2.0
func _physics_process(_d):
	t += 1
	for p in pairs:
		var axis: Vector3 = p[0].global_basis.x
		var tq: float = p[2] if t < 60 else -p[2]
		p[1].apply_torque(axis * tq); p[0].apply_torque(-axis * tq)
		var e: Vector3 = (p[0].global_basis.transposed() * p[1].global_basis).get_euler(EULER_ORDER_XZY)
		p[4] = minf(p[4], e.x); p[5] = maxf(p[5], e.x); p[6] = maxf(p[6], absf(e.y) + absf(e.z))
	if t == 120:
		for p in pairs: print(p[3], " range ", snappedf(p[4],0.01), " .. ", snappedf(p[5],0.01), " offaxis ", snappedf(p[6], 0.01))
		get_tree().quit()
