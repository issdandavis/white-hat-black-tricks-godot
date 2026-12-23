extends SceneTree
var j; var at: AnimationTree; var sk: Skeleton3D; var f := 0
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize():
	var rt := Node3D.new(); get_root().add_child(rt)
	j = (load("res://jules.glb") as PackedScene).instantiate(); rt.add_child(j)
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; sk = _all(j, "Skeleton3D")[0]
	var bt := AnimationNodeBlendTree.new()
	var base := AnimationNodeAnimation.new(); base.animation = "jules_walk"; bt.add_node("base", base)
	var a1 := AnimationNodeAnimation.new(); a1.animation = "jules_meter_kind"; bt.add_node("kc", a1)
	var add1 := AnimationNodeAdd2.new(); bt.add_node("add", add1)
	bt.connect_node("add", 0, "base"); bt.connect_node("add", 1, "kc"); bt.connect_node("output", 0, "add")
	at = AnimationTree.new(); at.tree_root = bt; j.add_child(at)
	at.anim_player = at.get_path_to(ap); at.active = true
func _process(_d):
	f += 1
	if f == 5: at.set("parameters/add/add_amount", 1.0)
	var c := sk.get_bone_pose_rotation(sk.find_bone("clavicle_l")); var r := sk.get_bone_rest(sk.find_bone("clavicle_l")).basis.get_rotation_quaternion()
	print("f ", f, " amt ", at.get("parameters/add/add_amount"), " clav_l vs rest ", rad_to_deg((r.inverse()*c).get_angle()), " pelvis ", sk.get_bone_pose_position(sk.find_bone("pelvis")))
	return f > 9
