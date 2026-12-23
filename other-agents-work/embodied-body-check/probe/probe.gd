extends Node3D
var a: RigidBody3D
var b: RigidBody3D
var j: Generic6DOFJoint3D
var t := 0
var dir := 1.0
var mn := 0.0
var mx := 0.0
func _ready():
	print("SERVER ", PhysicsServer3D.get_class(), " setting ", ProjectSettings.get_setting("physics/3d/physics_engine"))
	a = RigidBody3D.new(); a.freeze = true; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(0.2,0.2,0.2); c.shape = s; a.add_child(c); a.position = Vector3(0, 2, 0); a.collision_layer = 0; a.collision_mask = 0; add_child(a)
	b = RigidBody3D.new(); var c2 := CollisionShape3D.new(); var s2 := BoxShape3D.new(); s2.size = Vector3(0.1,0.4,0.1); c2.shape = s2; b.add_child(c2); b.position = Vector3(0, 1.8, 0); b.collision_layer = 0; b.collision_mask = 0; b.mass = 2; add_child(b)
	j = Generic6DOFJoint3D.new(); j.position = Vector3(0, 2, 0)
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, -0.5); j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.2)
	j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, 0); j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0)
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, 0); j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0)
	add_child(j); j.node_a = j.get_path_to(a); j.node_b = j.get_path_to(b)
	PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY, 0.0)
func _physics_process(_d):
	t += 1
	if t == 120: dir = -1.0
	if t == 240:
		print("RESULT min ", mn, " max ", mx); get_tree().quit()
	b.apply_torque(Vector3.RIGHT * 5.0 * dir)
	var e := (a.global_basis.transposed() * b.global_basis).get_euler(EULER_ORDER_XZY)
	mn = minf(mn, e.x); mx = maxf(mx, e.x)
