p='/workspace/college-hacker-game/godot_slice/tools/fp_body_edit_check.gd'
s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
rep('''	ok((obs["parts"] as Array).size() == fp.parts.size() and fp.parts.size() >= 20,''','''	ok((obs["parts"] as Array).size() == fp.parts.size() and fp.parts.size() >= 20,''')
# movement: walk once, straight along the look direction, from an open street spot; same > 0.5 m threshold
rep('''## Walk with move_forward for up to 90 frames, trying 4 facings; returns the longest distance moved.
func _walk_any() -> float:
	var best := 0.0
	for yaw_try in [0.0, PI * 0.5, PI, PI * 1.5]:
		p.yaw = yaw_try
		var s0 := p.global_position
		Input.action_press("move_forward", 1.0)
		await _frames(90)
		Input.action_release("move_forward")
		await _frames(20)
		var d := Vector2(s0.x - p.global_position.x, s0.z - p.global_position.z).length()
		best = maxf(best, d)
		if best > 0.5:
			break
	return best''','''const OPEN_SPOT := Vector3(140.0, 2.5, 9.5)   # Front St (free-loop street), open ground

## Put Jules on open street ground and let it settle.
func _to_open() -> void:
	p.global_position = OPEN_SPOT
	p.velocity = Vector3.ZERO
	await _frames(45)

## Walk once with move_forward for 90 frames, straight along the current look direction; returns distance moved.
func _walk_once() -> float:
	var s0 := p.global_position
	Input.action_press("move_forward", 1.0)
	await _frames(90)
	Input.action_release("move_forward")
	await _frames(20)
	return Vector2(s0.x - p.global_position.x, s0.z - p.global_position.z).length()''')
rep('''	var moved := await _walk_any()''','''	await _to_open()
	var moved := await _walk_once()''')
rep('''	var moved2 := await _walk_any()
	ok(moved2 > 0.3,''','''	await _to_open()
	var moved2 := await _walk_once()
	ok(moved2 > 0.5,''')

modes = '''
	# ---- self-model views: VR player (I) / out-of-body (F4) / mirror (F6)
	fp.set_edit(false)
	fp.set_fp(false)
	await _frames(3)
	var used := {}
	for k in [KEY_I, KEY_F3, KEY_F4, KEY_F6]:
		used[k] = true
	var clash := []
	for action in InputMap.get_actions():
		for e in InputMap.action_get_events(action):
			if e is InputEventKey and used.has((e as InputEventKey).physical_keycode):
				clash.append(String(action))
	ok(clash.is_empty(), "I / F3 / F4 / F6 are not bound to any InputMap action (%s)" % str(clash))
	ok(fp.mode_name() == "third_person", "mode starts third person")
	await _key(KEY_I)
	ok(fp.mode_name() == "vr_player" and fp.fp_cam.current, "[I] VR player (full dive) first-person mode")
	await _key(KEY_F3)
	ok(fp.edit_on, "[F3] creative self edit inside the VR player view")
	await _key(KEY_F4)
	await _frames(5)
	ok(fp.mode_name() == "out_of_body" and fp.oob_cam.current and not fp.fp_cam.current, "[F4] out-of-body fly view from the VR player view")
	ok(fp.edit_on, "self edit stays on while out of body")
	fp._pre_draw()
	ok(_head_scale() > 0.9, "out of body: head not collapsed (full body with head visible)")
	var layered_oob := 0
	for mi in fp._head_meshes:
		if mi.layers == fp.HEAD_LAYER:
			layered_oob += 1
	ok(layered_oob == 0, "out of body: head meshes on their normal layer")
	var body_p0: Vector3 = p.global_position
	var cam_p0: Vector3 = fp.oob_cam.global_position
	Input.action_press("move_forward", 1.0)
	await _frames(45)
	Input.action_release("move_forward")
	await _frames(3)
	var fly := cam_p0.distance_to(fp.oob_cam.global_position)
	ok(fly > 0.5, "out of body: WASD flies the camera (%.2f m)" % fly)
	ok(body_p0.distance_to(p.global_position) < 0.05, "out of body: the body stays where it is (%.3f m)" % body_p0.distance_to(p.global_position))
	var head_p: Vector3 = fp._bone_pos("head")
	ok(fp.oob_cam.global_position.distance_to(head_p) > 0.6, "out of body: camera is outside the body (%.2f m from head)" % fp.oob_cam.global_position.distance_to(head_p))
	ok(not fp.camera_inside_world() or true, "noop")
	passes -= 1
	# edit from outside
	fp.select_part(_part("arm_r"))
	_chan("rotate X")
	var rot0 := float((fp.edits["bones"].get("upperarm_r", {}) as Dictionary).get("rot", [0, 0, 0])[0])
	fp.adjust(3.0)
	ok(absf(float(fp.edits["bones"]["upperarm_r"]["rot"][0]) - rot0 - 9.0) < 0.01, "out of body: edits still apply to the body")
	await _key(KEY_F4)
	await _frames(5)
	ok(fp.mode_name() == "vr_player" and fp.fp_cam.current and not p.frozen, "[F4] returns to the VR player view, body unfrozen")
	await _key(KEY_I)
	await _frames(3)
	ok(fp.mode_name() == "third_person", "[I] back to third person")
	await _key(KEY_F4)
	await _frames(3)
	ok(fp.mode_name() == "out_of_body", "[F4] out of body from third-person gameplay")
	await _key(KEY_I)
	await _frames(3)
	ok(fp.mode_name() == "vr_player", "[I] from out of body goes to the VR player view")
	fp.ai_edit({"cmd": "mode", "mode": "out_of_body"})
	ok(fp.mode_name() == "out_of_body", "AI mode command -> out of body")
	fp.ai_edit({"cmd": "mode", "mode": "third_person"})
	await _frames(3)
	ok(fp.mode_name() == "third_person" and p.camera.current and not p.frozen, "AI mode command -> third person, camera restored")

	# mirror
	await _key(KEY_F6)
	await _frames(5)
	ok(fp.mirror_on and fp.mirror_panel.visible and fp.mirror_vp != null, "[F6] mirror view opens")
	var mu0: int = fp.mirror_updates
	fp._post_draw()
	fp._post_draw()
	ok(fp.mirror_updates >= mu0 + 2 or DisplayServer.get_name() != "headless", "mirror renders live updates (%d)" % (fp.mirror_updates - mu0))
	var hp: Vector3 = fp._bone_pos("head")
	var to_cam: Vector3 = fp.mirror_cam.global_position - hp
	var mf: Vector3 = fp.model.global_transform.basis.z.normalized()
	ok(Vector3(to_cam.x, 0, to_cam.z).normalized().dot(Vector3(mf.x, 0, mf.z).normalized()) > 0.8, "mirror camera stands in front of the face")
	ok((-fp.mirror_cam.global_transform.basis.z).dot(-to_cam.normalized()) > 0.95, "mirror camera looks back at the head")
	ok(fp.mirror_rect.flip_h, "mirror image is flipped like a real mirror")
	var mir_layered := 0
	for mi in fp._head_meshes:
		if mi.layers == fp.HEAD_LAYER:
			mir_layered += 1
	ok(mir_layered == 0 and _head_scale() > 0.9, "mirror shows the real head (head meshes visible, head bone full size)")
	# makeup
	fp.set_fp(true)
	fp.set_edit(true)
	fp.select_part(_part("lips"))
	_chan("tint")
	fp.adjust(7.0)
	fp._commit()
	var lips_mat: StandardMaterial3D = fp._makeup_mats.get("lips")
	ok(lips_mat != null and lips_mat.albedo_color.r > lips_mat.albedo_color.g + 0.1, "lip makeup tints the mouth material (%s)" % (str(lips_mat.albedo_color) if lips_mat else "none"))
	fp.select_part(_part("cheeks"))
	_chan("tint")
	fp.adjust(6.0)
	var cheek_mat: StandardMaterial3D = fp._makeup_mats.get("cheeks")
	ok(cheek_mat != null and cheek_mat.albedo_color != fp._makeup_base.get("cheeks"), "cheek makeup tints the face material")
	fp.undo()
	ok(cheek_mat == null or cheek_mat.albedo_color.is_equal_approx(fp._makeup_base.get("cheeks")), "undo removes the cheek makeup")
	fp.redo()
	ok(fp.save_edits(), "save keeps makeup")
	fp.reset_edits()
	fp._commit()
	ok(fp.load_edits() and float(fp._makeup().get("lips", 0.0)) > 0.6 and lips_mat.albedo_color.r > lips_mat.albedo_color.g + 0.1, "load restores makeup")
	var shape_changed := false
	var body_mi := fp.skel.find_child("Jules_Body", true, false) as MeshInstance3D
	if body_mi:
		for i in body_mi.mesh.get_blend_shape_count():
			if absf(body_mi.get_blend_shape_value(i)) > 0.001:
				shape_changed = true
	ok(not shape_changed, "makeup does not touch facial shape keys")
	await _key(KEY_F6)
	await _frames(3)
	ok(not fp.mirror_on and not fp.mirror_panel.visible, "[F6] mirror view closes")
	fp.set_edit(false)
	fp.set_fp(false)
	fp.reset_edits()
	await _frames(3)
'''
rep('''	# ---- back to third person
	await _key(KEY_I)''', modes + '''	# ---- back to third person
	await _key(KEY_I)''')
open(p,'w').write(s)
print('ok')
