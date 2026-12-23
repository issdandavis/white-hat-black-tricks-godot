extends Node3D
var pairs := []
var t := 0
func mk(x: float, teleport: bool, torque: float, parent_frozen: bool):
	var a := RigidBody3D.new(); a.freeze = parent_frozen; a.mass = 7.5; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = 0.075; s.height = 0.46; c.shape = s; a.add_child(c); a.position = Vector3(x, 0.66, 0); a.collision_layer = 0; a.collision_mask = 0; add_child(a)
	var b := RigidBody3D.new(); b.mass = 3.5; var c2 := CollisionShape3D.new(); var s2 := CapsuleShape3D.new(); s2.radius = 0.055; s2.height = 0.4; c2.shape = s2; b.add_child(c2); b.position = Vector3(x, 0.27, 0); b.collision_layer = 0; b.collision_mask = 0; add_child(b)
	var j := Generic6DOFJoint3D.new(); j.position = Vector3(x, 0.45, 0)
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, -2.4); j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.0)
	for f in ["y","z"]:
		j.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, 0.0); j.call("set_param_" + f, Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.0)
	add_child(j); j.node_a = j.get_path_to(a); j.node_b = j.get_path_to(b)
	if teleport:
		a.global_position += Vector3(0, 1, 0); b.global_position += Vector3(0, 1, 0)
	pairs.append([a, b, torque, "x%d tele=%s tq=%d frozen=%s" % [x, teleport, torque, parent_frozen], 0.0, 0.0])
func _ready():
	PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY, 0.0)
	mk(0, false, -300, false); mk(2, true, -300, false); mk(4, false, -30, false); mk(6, false, -300, true); mk(8, false, 300, false); mk(10, false, 30, false)
func _physics_process(_d):
	t += 1
	for p in pairs:
		var axis: Vector3 = p[0].global_basis.x
		p[1].apply_torque(axis * p[2]); p[0].apply_torque(-axis * p[2])
		var e: Vector3 = (p[0].global_basis.transposed() * p[1].global_basis).get_euler(EULER_ORDER_XZY)
		p[4] = minf(p[4], e.x); p[5] = maxf(p[5], e.x)
	if t == 60:
		for p in pairs: print(p[3], " range ", snappedf(p[4],0.01), " .. ", snappedf(p[5],0.01), " sep ", snappedf((p[0].global_position - p[1].global_position).length(), 0.01))
		get_tree().quit()
