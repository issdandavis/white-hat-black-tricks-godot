extends SceneTree
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize():
	var j = (load("res://jules.glb") as PackedScene).instantiate()
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; var sk: Skeleton3D = _all(j, "Skeleton3D")[0]
	for cn in ["jules_meter_neutral", "jules_meter_kind", "jules_meter_rebel"]:
		var a := ap.get_animation(cn)
		for bn in ["spine_01", "head", "clavicle_l"]:
			var ti := a.find_track(NodePath("Jules_Rig/Skeleton3D:" + bn), Animation.TYPE_ROTATION_3D)
			var q: Quaternion = a.track_get_key_value(ti, 0); var rq := sk.get_bone_rest(sk.find_bone(bn)).basis.get_rotation_quaternion()
			print(cn, " ", bn, " keys ", a.track_get_key_count(ti), " delta_deg ", rad_to_deg((rq.inverse() * q).get_angle()))
	quit()
