extends Node3D
# Locked-statue test: every joint limit pinned at the stand pose. If this falls, it's geometry/contact, not control.
func _ready() -> void:
	var g := StaticBody3D.new()
	var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(40, 1, 40); cs.shape = bs; cs.position.y = -0.5
	g.add_child(cs); add_child(g)
	var res := []
	for mode in ["locked", "motor"]:
		var b := EmbodiedBody.new(); b.build_on_ready = false; b.manual_step = true
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--armature="): b.armature = float(a.split("=")[1])
		b.position = Vector3(0 if mode == "locked" else 3, 0, 0)
		b.group = 0 if mode == "locked" else 1
		add_child(b); b.reset("stand", 1, 0.0)
		b.set_target_angles(EmbodiedBodySpec.pose_q("stand"))
		if mode == "locked":
			b.set_physics_process(false)
			for jn in b.joints:
				if jn is HingeJoint3D:
					jn.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, 0.0); jn.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, 0.0)
				else:
					for ax in ["x", "y", "z"]:
						jn.call("set_param_" + ax, Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, 0.0)
						jn.call("set_param_" + ax, Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, 0.0)
		res.append(b)
	var fell := [-1.0, -1.0]
	for i in 1800:
		await get_tree().physics_frame
		res[1].physics_tick(1.0 / 60.0)
		for k in 2:
			if fell[k] < 0 and res[k].parts[2].global_position.y < 1.0:
				fell[k] = i / 60.0
	print("RESULT locked_fell=%.1f motor_fell=%.1f (-1 = stood 30 s)" % fell)
	get_tree().quit()
