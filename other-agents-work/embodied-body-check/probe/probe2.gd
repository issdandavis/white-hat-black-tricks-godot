extends Node3D
var body: EmbodiedBody
var t := 0
var idx := 13
func _ready():
	var g := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(50,1,50); c.shape = s; c.position.y = -0.5; g.add_child(c); add_child(g)
	body = EmbodiedBody.new(); body.build_on_ready = false; body.manual_step = true; add_child(body); body.reset("stand")
	body.set_target_angles(PackedFloat32Array())
	var jn := body.joints[8]
	print("knee joint ", jn.name, " xlim ", jn.get_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT), " ", jn.get_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT), " a=", jn.node_a, " b=", jn.node_b, " flag ", jn.get_flag_x(Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_LIMIT))
func _physics_process(d):
	body.physics_tick(d)
	t += 1
	if t % 6 == 0:
		var o := body.get_observation()
		print("t ", t, " q ", Array(o.slice(0,17)).map(func(x): return snappedf(x,0.01)), " head ", snappedf(o[54], 0.01), " up ", snappedf(o[35],0.01))
	if t > 90: get_tree().quit()
