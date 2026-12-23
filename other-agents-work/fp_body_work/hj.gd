extends SceneTree
func _initialize():
	_run.call_deferred()
func _run():
	var s: Node = load("res://assets/characters/jules/jules.glb").instantiate()
	root.add_child(s)
	await process_frame
	var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
	var hm := HandJointModel.new()
	hm.setup(sk)
	for pose in ["ml_relaxed", "ml_fist", "ml_open_palm", "ml_typing", "ml_phone", "ml_wave"]:
		var lib = HandJointModel.library("jules")
		var ang := HandJointModel.decode(lib[pose]["controls"])
		var rp := hm.rig_pose(ang)
		hm._reset_fingers()
		for b in rp:
			sk.set_bone_pose_rotation(sk.find_bone(b), rp[b])
		sk.force_update_all_bone_transforms()
		var m = hm.measure("l")
		var tgt: Dictionary = lib[pose]["anatomical_angles_deg"]
		var worst := 0.0
		for f in ["index", "middle", "ring", "pinky"]:
			for j in 2:
				worst = maxf(worst, absf(float(m[f]["flex"][j]) - float(tgt["%s_%s_flex" % [f, ["mcp", "pip"][j]]])))
			worst = maxf(worst, absf(float(m[f]["spread"]) - float(tgt[f + "_spread"])))
		var derr := 0.0
		for k in ang:
			if tgt.has(k):
				derr = maxf(derr, absf(float(ang[k]) - float(tgt[k])))
		for sd in ["l", "r"]:
			var mm = hm.measure(sd)
			print("   ", sd, [ [f, (mm[f]["flex"] as Array), snappedf(mm[f]["spread"], 0.1)] for f in ["index","middle","ring","pinky"]])
		print("   target spread", [snappedf(tgt[f + "_spread"], 0.1) for f in ["index","middle","ring","pinky"]])
		print(pose, " decode max diff vs python %.3f deg; rig MCP/PIP/spread worst err %.3f deg" % [derr, worst])
	quit()
