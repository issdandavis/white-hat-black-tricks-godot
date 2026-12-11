extends SceneTree
# Foot-slide check: move the character root at SPEED m/s while the clip plays at SCALE; report planted-foot world speed.
# env: CHAR, CLIP, SPEED, SCALE
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
var _done := false
func _process(_d: float) -> bool:
	if _done: return true
	_done = true
	run()
	return true
func run() -> void:
	var C := OS.get_environment("CHAR"); var clip := OS.get_environment("CLIP")
	var spd := float(OS.get_environment("SPEED")); var sc := float(OS.get_environment("SCALE"))
	var rt := Node3D.new(); get_root().add_child(rt)
	var j: Node3D = (load("res://%s.glb" % C) as PackedScene).instantiate(); rt.add_child(j)
	var sk: Skeleton3D = _all(j, "Skeleton3D")[0]; var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	ap.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	ap.play(clip); ap.speed_scale = sc
	var dt := 1.0 / 60.0; var fwd := Vector3(0, 0, 1)
	var bl := sk.find_bone("ball_l"); var fl := sk.find_bone("foot_l")
	var ys := []; var xs := []
	for i in 600:
		ap.advance(dt); j.position += fwd * spd * dt
		sk.force_update_all_bone_transforms()
		var p := (sk.global_transform * sk.get_bone_global_pose(fl)).origin
		ys.append(p.y); xs.append(p.z)
	var ymin: float = ys.min(); var slide := []
	for i in range(1, ys.size()):
		var zt := float(OS.get_environment("ZT")) if OS.get_environment("ZT") != "" else 0.02
		if ys[i] < ymin + zt and ys[i - 1] < ymin + zt:
			slide.append(absf(xs[i] - xs[i - 1]) / dt)
	slide.sort()
	var med: float = slide[slide.size() / 2] if slide.size() > 0 else -1.0
	var len_s := ap.get_animation(clip).length / sc
	print("SLIDE %s %s body %.2f m/s scale %.2f -> planted-foot slide median %.2f m/s, cadence %.0f steps/min" % [C, clip, spd, sc, med, 120.0 / len_s])
