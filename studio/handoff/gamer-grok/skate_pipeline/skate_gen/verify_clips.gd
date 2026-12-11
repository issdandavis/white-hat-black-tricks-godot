extends SceneTree
## Headless verifier: godot --headless --path <project> -s res://skate_gen/verify_clips.gd
## Loads skate_rig_test.tscn, plays + seeks every clip of both libraries, compares the Board (node library) and the
## prop_board bone (bone library) against the manifest oracle, and checks method-track events fire.
## Prints one line: SKATE_VERIFY {json}

const TOL_POS := 0.002
const TOL_DOT := 0.999


var _done := false


func _initialize() -> void:
	pass


func _process(_delta: float) -> bool:
	# run on the first idle frame: the rig is ready and the mixer has cached its tracks (method keys fire)
	if not _done:
		_done = true
		_verify()
	return false


func _verify() -> void:
	var report := {"ok": false, "clips": 0, "bone_clips": 0, "failures": [], "events_fired": 0, "events_expected": 0}
	var f := FileAccess.open("res://skate_gen/skate_clips.json", FileAccess.READ)
	if f == null:
		report.failures.append("manifest missing")
		_finish(report)
		return
	var manifest: Dictionary = JSON.parse_string(f.get_as_text())
	var scene: PackedScene = load("res://skate_gen/skate_rig_test.tscn")
	var rig: Node3D = scene.instantiate()
	root.add_child(rig)
	var ap: AnimationPlayer = rig.get_node("AnimationPlayer")
	ap.callback_mode_method = AnimationMixer.ANIMATION_CALLBACK_MODE_METHOD_IMMEDIATE
	var board: Node3D = rig.get_node("RootMotion/Board")
	var skel: Skeleton3D = rig.get_node("RootMotion/Skeleton3D")
	var bone := skel.find_bone("prop_board")
	for c in manifest.clips:
		var name: String = c.name
		for lib in ["skate_gen", "skate_gen_bone"]:
			var key := "%s/%s" % [lib, name]
			if not ap.has_animation(key):
				report.failures.append("missing " + key)
				continue
			var anim: Animation = ap.get_animation(key)
			if absf(anim.length - float(c.length)) > 0.0005:
				report.failures.append("%s length %f != %f" % [key, anim.length, float(c.length)])
			ap.play(key)
			for s in c.expected:
				ap.seek(float(s.t), true)
				var p: Vector3
				var q: Quaternion
				if lib == "skate_gen":
					p = board.position
					q = board.quaternion
				else:
					p = skel.get_bone_pose_position(bone)
					q = skel.get_bone_pose_rotation(bone)
				var ep := Vector3(s.board_pos[0], s.board_pos[1], s.board_pos[2])
				var eq := Quaternion(s.board_quat[0], s.board_quat[1], s.board_quat[2], s.board_quat[3]).normalized()
				if p.distance_to(ep) > TOL_POS or absf(q.dot(eq)) < TOL_DOT:
					report.failures.append("%s t=%.4f pos %s vs %s quat %s vs %s" % [key, float(s.t), p, ep, q, eq])
			ap.stop()
			if lib == "skate_gen":
				report.clips += 1
			else:
				report.bone_clips += 1
		# events: real-time play of the node clip through its whole length must fire every method key
		var nev: int = c.events.size()
		if nev > 0:
			rig.events_seen = PackedStringArray()
			ap.play("skate_gen/" + name)
			ap.seek(0.0, true)
			var t := 0.0
			var dt := 1.0 / 60.0
			while t < float(c.length) + dt:
				ap.advance(dt)
				t += dt
			ap.stop()
			report.events_expected += nev
			var pool := Array(rig.events_seen)
			var hit := 0
			for e in c.events:
				var i := pool.find(String(e[1]))
				if i >= 0:
					pool.remove_at(i)
					hit += 1
			report.events_fired += hit
			if hit < nev:
				report.failures.append("%s events %d/%d %s" % [name, hit, nev, rig.events_seen])
	report.ok = report.failures.is_empty() and report.clips == manifest.clips.size() and report.bone_clips == manifest.clips.size()
	_finish(report)


func _finish(report: Dictionary) -> void:
	if report.failures.size() > 20:
		report.failures = report.failures.slice(0, 20)
	print("SKATE_VERIFY " + JSON.stringify(report))
	quit(0 if report.ok else 1)
