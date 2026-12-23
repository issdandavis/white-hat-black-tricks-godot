extends SceneTree
# Ramp the body speed 0 -> 5.2 m/s and back, drive the clip with LocoPick (proposal), measure planted-foot slide per clip.
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
var _done := false
func _process(_d: float) -> bool:
	if _done: return true
	_done = true
	for C in ["jules", "mara", "theo"]: run(C)
	return true
func run(C: String) -> void:
	var rt := Node3D.new(); get_root().add_child(rt)
	var j: Node3D = (load("res://%s.glb" % C) as PackedScene).instantiate(); rt.add_child(j)
	var sk: Skeleton3D = _all(j, "Skeleton3D")[0]; var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for n in ap.get_animation_list(): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	var lp = load("res://locomotion_sample.gd").new(C, "res://art/characters/clip_speeds.json")
	var dt := 1.0 / 60.0; var fl := sk.find_bone("foot_l"); var fr := sk.find_bone("foot_r")
	var stats := {}; var prev := {}; var playing := ""; var since := 0.0
	var T := 24.0; var t := 0.0
	while t < T:
		var spd := 5.2 * sin(PI * t / T)   # 0 -> 5.2 -> 0
		var r: Array = lp.pick(spd)
		var clip: String = "%s_%s" % [C, r[0]]
		if clip != playing: ap.play(clip, 0.2); playing = clip; since = 0.0
		since += dt
		ap.speed_scale = r[1]
		ap.advance(dt); j.position.z += spd * dt
		for b in [fl, fr]:
			var p := (sk.global_transform * sk.get_bone_global_pose(b)).origin
			if prev.has(b) and p.y < 0.088 and prev[b].y < 0.088 and r[0] != "idle_relaxed" and since > 0.3:
				stats.get_or_add(r[0], []).append(absf(p.z - prev[b].z) / dt)
			prev[b] = p
		t += dt
	for k in stats:
		var a: Array = stats[k]; a.sort()
		print("LOCO %s %-11s samples %4d planted-foot slide median %.3f m/s  p75 %.3f" % [C, k, a.size(), a[a.size() / 2], a[a.size() * 3 / 4]])
	rt.queue_free()
