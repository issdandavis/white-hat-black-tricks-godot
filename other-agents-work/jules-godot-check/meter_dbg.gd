extends SceneTree
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize():
	var rt := Node3D.new(); get_root().add_child(rt)
	var j = (load("res://jules.glb") as PackedScene).instantiate(); rt.add_child(j)
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; var sk: Skeleton3D = _all(j, "Skeleton3D")[0]
	print("AP root ", ap.root_node, " sk path ", j.get_path_to(sk), " ap path ", j.get_path_to(ap))
	var a := ap.get_animation("jules_meter_kind")
	for i in a.get_track_count(): if i < 6 or String(a.track_get_path(i)).contains("head"): print("T ", i, " ", a.track_get_path(i), " type ", a.track_get_type(i))
	ap.play("jules_idle"); ap.advance(0.1)
	var hi := sk.find_bone("head"); print("idle head ", sk.get_bone_global_pose(hi).origin, " pelvis ", sk.get_bone_global_pose(sk.find_bone("pelvis")).origin)
	ap.stop()
	var bt := AnimationNodeBlendTree.new()
	var base := AnimationNodeAnimation.new(); base.animation = "jules_idle"; bt.add_node("base", base)
	var a1 := AnimationNodeAnimation.new(); a1.animation = "jules_meter_kind"; bt.add_node("kc", a1)
	var add1 := AnimationNodeAdd2.new(); bt.add_node("add", add1)
	bt.connect_node("add", 0, "base"); bt.connect_node("add", 1, "kc"); bt.connect_node("output", 0, "add")
	var at := AnimationTree.new(); j.add_child(at); at.tree_root = bt
	at.anim_player = at.get_path_to(ap); at.root_node = ap.root_node
	print("AT root_node ", at.root_node, " player ", at.anim_player)
	at.active = true; at.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for amt in [0.0, 1.0]:
		at.set("parameters/add/add_amount", amt); at.advance(0.1)
		print("amt ", amt, " head ", sk.get_bone_global_pose(hi).origin, " pelvis ", sk.get_bone_global_pose(sk.find_bone("pelvis")).origin, " clav_l ", sk.get_bone_global_pose(sk.find_bone("clavicle_l")).basis.get_euler()*57.3)
	quit()
