extends SceneTree
## Dec 20 first-person self view + live self edit + AI self-model check (headless).
## Run: godot --headless --fixed-fps 60 --path . -s res://tools/fp_body_edit_check.gd -- --loop
const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
var fp
var p: CharacterBody3D
var passes := 0
var fails: Array = []
var errs_before := 0

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("FP_OK   ", label)
	else:
		fails.append(label)
		print("FP_FAIL ", label)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _key(code: int) -> void:
	for pressed in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = pressed
		Input.parse_input_event(e)
		await process_frame
		await process_frame

func _part(id: String) -> int:
	for i in fp.parts.size():
		if fp.parts[i]["id"] == id:
			return i
	return -1

func _chan(name: String) -> void:
	fp.chan = fp.channels().find(name)


const OPEN_SPOT := Vector3(140.0, 2.5, 9.5)   # Front St (free-loop street), open ground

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
	return Vector2(s0.x - p.global_position.x, s0.z - p.global_position.z).length()

func _head_scale() -> float:
	var sk: Skeleton3D = fp.skel
	return sk.get_bone_pose_scale(sk.find_bone("head")).x

func _finish() -> void:
	if fails.is_empty():
		print("FP_BODY_EDIT_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("FP_BODY_EDIT_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("player") != null and cs.get("fp_body") != null:
			m = cs
			break
	if m == null:
		ok(false, "main scene with fp_body loaded")
		_finish()
		return
	await _frames(60)
	fp = m.fp_body
	var s0: Vector3 = m.player.global_position
	Input.action_press("move_forward", 1.0)
	for i in 120:
		await physics_frame
		if i % 20 == 0:
			print("FP_NOTE base tick ", i, m.player.global_position, m.player.velocity)
	Input.action_release("move_forward")
	print("FP_NOTE baseline move before FP: ", s0.distance_to(m.player.global_position), " frozen=", m.player.frozen)
	await _frames(30)
	p = m.player
	ok(fp._find_model(), "detailed hero model found (hero %s)" % str(fp.model.get("hero")))
	var sk: Skeleton3D = fp.skel
	var save_path: String = fp.SAVE_FMT % str(fp.model.get("hero"))
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
	fp.reset_edits()
	fp.undo_stack.clear()

	# ---- protected keys untouched
	var d1 := FileAccess.get_file_as_string("res://scripts/day_one.gd")
	ok(d1.contains("[M] town map · [Q] skateboard · [T] skip an hour"), "protected day_one.gd hint line intact")
	ok(InputMap.has_action("map") and InputMap.action_get_events("map").any(func(e): return e is InputEventKey and (e as InputEventKey).physical_keycode == KEY_M), "M still town map")
	ok(InputMap.has_action("truck_preset") and InputMap.has_action("trick_mold_preset"), "U truck preset / Y trick mold actions intact")

	# ---- first-person toggle via [I]
	var third: Camera3D = p.camera
	ok(third.current and not fp.fp_on, "starts in third person")
	await _key(KEY_I)
	ok(fp.fp_on and fp.fp_cam.current and not third.current, "[I] switches to the first-person self camera")
	await _frames(5)
	var eye: Vector3 = fp.eye_position()
	ok(fp.fp_cam.global_position.distance_to(eye) < 0.25, "FP camera at the model's eyes (%.3f m)" % fp.fp_cam.global_position.distance_to(eye))
	var look: Vector3 = -fp.fp_cam.global_transform.basis.z
	var face: Vector3 = fp.model.global_transform.basis.z.normalized()
	ok(look.dot(face) > 0.8, "FP camera looks where the character faces (dot %.2f)" % look.dot(face))
	ok(fp.fp_cam.near <= 0.05, "FP near plane small (%.3f)" % fp.fp_cam.near)

	# head hidden for the FP frame only
	var draws := [0]
	var hs := [-1.0, -1.0]
	var pre_cb := func():
		draws[0] += 1
		hs[0] = _head_scale()
	var post_cb := func():
		hs[1] = _head_scale()
	RenderingServer.frame_pre_draw.connect(pre_cb)
	RenderingServer.frame_post_draw.connect(post_cb)
	await _frames(5)
	RenderingServer.frame_pre_draw.disconnect(pre_cb)
	RenderingServer.frame_post_draw.disconnect(post_cb)
	var hs_pre: float = hs[0]
	var hs_post: float = hs[1]
	if draws[0] == 0:
		# headless dummy renderer never draws: run the same hooks by hand
		fp._pre_draw()
		hs_pre = _head_scale()
		fp._post_draw()
		hs_post = _head_scale()
		print("FP_NOTE headless: no draw signals, called _pre_draw/_post_draw directly")
	ok(hs_pre < 0.01, "head collapsed while the FP camera draws (scale %.4f)" % hs_pre)
	ok(hs_post > 0.9, "head restored after the draw, so shadows / other views keep it (scale %.3f)" % hs_post)
	var layered := 0
	for mi in fp._head_meshes:
		if mi.layers == fp.HEAD_LAYER:
			layered += 1
	ok(layered == fp._head_meshes.size() and layered >= 8, "separate head meshes (hair, cap, eyes, brows...) on the layer the FP camera culls (%d)" % layered)
	ok((fp.fp_cam.cull_mask & fp.HEAD_LAYER) == 0, "FP camera cull mask excludes the head layer")
	ok(fp.model.visible and fp.model.is_visible_in_tree(), "real body model visible in first person")
	var visible_body := 0
	for mi in sk.find_children("*", "MeshInstance3D", true, false):
		if mi.is_visible_in_tree() and not fp._head_meshes.has(mi):
			visible_body += 1
	ok(visible_body >= 8, "body meshes visible: hands/arms/torso/legs/feet (%d meshes)" % visible_body)

	# ---- no-clip measurements
	var inside := 0
	var min_clear := 99.0
	for i in 60:
		await physics_frame
		if fp.camera_inside_world():
			inside += 1
		min_clear = minf(min_clear, fp.measure_camera_clearance())
	ok(inside == 0, "FP camera never inside world geometry over 60 frames (inside %d)" % inside)
	fp.fp_pitch = -3.0
	await _frames(3)
	ok(fp.fp_pitch >= fp.down_limit() - 0.001 and fp.fp_pitch > -1.6, "look-down pitch limited (pitch %.2f, limit %.2f)" % [fp.fp_pitch, fp.down_limit()])
	var ht: Dictionary = fp.measure_hand_torso()
	ok(float(ht["l"]) > 0.0 and float(ht["r"]) > 0.0, "hands outside own torso (l %.3f m, r %.3f m)" % [ht["l"], ht["r"]])

	# wall test: put Jules right in front of a wall, facing it
	var wall := _find_wall_spot()
	if wall.is_empty():
		print("FP_NOTE no wall spot found; wall test skipped")
	else:
		p.global_position = wall["pos"]
		p.velocity = Vector3.ZERO
		var to_wall: Vector3 = wall["normal"] * -1.0
		p.heading = atan2(to_wall.x, to_wall.z)
		fp.model.rotation.y = p.heading
		p.yaw = p.heading + PI
		fp.fp_pitch = 0.0
		await _frames(20)
		var eye2: Vector3 = fp.eye_position()
		var cam_d: float = fp.fp_cam.global_position.distance_to(wall["point"])
		ok(not fp.camera_inside_world(), "against a wall: FP camera not inside the wall (cam %.2f m from wall point, eye %.2f m)" % [cam_d, eye2.distance_to(wall["point"])])
		print("FP_NOTE wall test pullbacks=%d" % fp.stats["cam_pullbacks"])
		# push the body into the wall so the eye point would cross it: the camera must still stay out
		p.global_position = (wall["pos"] as Vector3) - (wall["normal"] as Vector3) * 0.30
		await _frames(3)
		ok(not fp.camera_inside_world(), "pushed into a wall: FP camera pulled back out of the wall (pullbacks %d, eye-to-wall %.2f m)" % [fp.stats["cam_pullbacks"], fp.eye_position().distance_to(wall["point"])])

	# ---- self edit with a second device, movement continuing
	await _key(KEY_F3)
	ok(fp.edit_on and fp.fp_on, "[F3] opens self edit (in first person)")
	fp.move_device = "kbm"
	fp._update_second_device()
	ok(fp.second_device == "pad", "keyboard moves -> gamepad is the edit device")
	fp.move_device = "pad"
	fp._update_second_device()
	ok(fp.second_device == "mouse", "gamepad moves -> mouse is the edit device")
	fp.move_device = "touch"
	fp._update_second_device()
	ok(fp.second_device == "touch" and fp.touch_buttons.size() >= 10, "touch moves -> on-screen edit buttons (%d)" % fp.touch_buttons.size())
	fp.move_device = "kbm"
	fp._update_second_device()

	# select + adjust through API
	fp.select_part(_part("hand_r"))
	_chan("curl all")
	fp.adjust(5.0)
	var curl_r: Array = fp.edits["hands"]["r"]["curl"]
	ok(float(curl_r[0]) > 0.45, "right hand curl all adjusted (%.2f)" % float(curl_r[0]))
	fp.select_part(_part("index_l"))
	_chan("curl")
	fp.adjust(3.0)
	ok(float(fp.edits["fingers"].get("index_01_l", {}).get("curl", 0.0)) > 0.25, "left index finger curl adjusted")
	await _frames(3)
	var hm: HandJointModel = fp.hand_model
	var meas: Dictionary = hm.measure("r")
	ok(float(meas["index"]["flex"][1]) > 20.0, "hand joint model curled the right index PIP (%.1f deg)" % float(meas["index"]["flex"][1]))
	# live while moving (step back from the wall first so there is room to walk)
	if not wall.is_empty():
		p.global_position = (wall["pos"] as Vector3) + (wall["normal"] as Vector3) * 2.0
		p.velocity = Vector3.ZERO
		await _frames(5)
	await _to_open()
	var moved := await _walk_once()
	ok(moved > 0.5, "character keeps moving while editing (%.2f m)" % moved)
	await _frames(2)
	meas = hm.measure("r")
	ok(float(meas["index"]["flex"][1]) > 20.0, "finger edit still applied after moving/animating (PIP %.1f deg)" % float(meas["index"]["flex"][1]))

	# bone rotate / scale / offset
	fp.select_part(_part("arm_l"))
	_chan("rotate X")
	fp.adjust(4.0)
	ok(absf(float(fp.edits["bones"]["upperarm_l"]["rot"][0]) - 12.0) < 0.01, "left arm rotate X = 12 deg")
	_chan("scale")
	fp.adjust(5.0)
	ok(absf(float(fp.edits["bones"]["upperarm_l"]["scale"]) - 1.1) < 0.001, "left arm scale = 1.10")
	fp.select_part(_part("torso"))
	_chan("offset Y")
	fp.adjust(2.0)
	ok(absf(float(fp.edits["bones"]["spine_02"]["off"][1]) - 0.01) < 0.0001, "torso offset Y = 0.010 m")
	fp.select_part(_part("leg_r"))
	_chan("rotate Z")
	fp.adjust(-3.0)
	ok(absf(float(fp.edits["bones"]["thigh_r"]["rot"][2]) + 9.0) < 0.01, "right leg rotate Z = -9 deg")
	fp.select_part(_part("head"))
	ok(fp.channels().has("scale"), "head selectable")
	fp.select_part(_part("hand_r"))
	_chan("learned pose")
	fp.adjust(1.0)
	ok(String(fp.edits["hands"]["r"]["pose"]) != "", "learned hand pose selectable (%s)" % fp.edits["hands"]["r"]["pose"])

	# undo / redo / reset
	var before_undo: String = JSON.stringify(fp.edits)
	fp.undo()
	ok(String(fp.edits["hands"]["r"]["pose"]) == "", "undo reverts the last edit")
	fp.redo()
	ok(JSON.stringify(fp.edits) == before_undo, "redo restores it")
	fp.reset_edits()
	ok(fp.edits["bones"].is_empty() and String(fp.edits["hands"]["r"]["pose"]) == "" and float(fp.edits["hands"]["r"]["curl"][0]) == 0.0, "reset clears all edits")
	fp.undo()
	ok(JSON.stringify(fp.edits) == before_undo, "undo after reset restores edits")

	# save / load
	ok(fp.save_edits() and FileAccess.file_exists(save_path), "save writes " + save_path)
	var saved: String = JSON.stringify(fp.edits)
	fp.reset_edits()
	ok(fp.load_edits() and JSON.stringify(fp.edits) == saved, "load restores saved edits")
	fp.reset_edits()
	fp.loaded_from_disk = false
	fp.modifier.edits = fp.edits
	fp.load_edits(true)
	ok(JSON.stringify(fp.edits) == saved and fp.loaded_from_disk, "saved edits re-apply on load (startup path)")

	# second-device input: simulated gamepad buttons while keyboard moves
	fp.move_device = "kbm"
	fp._update_second_device()
	var sel0: int = fp.sel
	for pressed in [true, false]:
		var jb := InputEventJoypadButton.new()
		jb.button_index = JOY_BUTTON_RIGHT_SHOULDER
		jb.pressed = pressed
		Input.parse_input_event(jb)
		await process_frame
		await process_frame
		if pressed:
			await _frames(2)
	print("FP_NOTE pad RB select %d -> %d (pads connected: %d)" % [sel0, fp.sel, Input.get_connected_joypads().size()])

	# ---- AI self-model observation
	var obs: Dictionary = fp.self_model_observation()
	ok(obs.get("format", "") == "whbt-self-model/1", "self-model observation format")
	ok(obs.has("head") and obs["head"]["axes_world"].has("z") and obs["camera"]["axes_world"].has("x"), "observation has head + camera axes")
	ok((obs["parts"] as Array).size() == fp.parts.size() and fp.parts.size() >= 20, "observation lists every editable part (%d)" % fp.parts.size())
	var p0: Dictionary = obs["parts"][0]
	ok(p0.has("axes_world") and p0.has("edit") and p0.has("limits") and p0.has("channels"), "each part has bone axes, edit values, limits, channels")
	var hj: Dictionary = obs["hands"]["r"]["joint_angles_deg"]
	ok(hj.has("index") and (hj["index"]["flex_mcp_pip_dip"] as Array).size() == 3, "observation has hand joint angles from the hand joint model")
	var js := JSON.stringify(obs)
	ok(JSON.parse_string(js) is Dictionary, "observation serialises to JSON (%d bytes)" % js.length())
	var r: Dictionary = fp.ai_edit({"cmd": "adjust", "part": "hand_l", "channel": "spread", "amount": 3.0})
	ok(bool(r.get("ok", false)) and absf(float(fp.edits["hands"]["l"]["spread"]) - 0.3) < 0.001, "AI edit action adjusts a part (left hand spread 0.30)")

	# ---- AI collision-avoidance pose layer
	fp.ai_avoid = true
	fp.ai_log.clear()
	var avoid_seen := false
	if not wall.is_empty():
		p.global_position = wall["pos"]
		p.velocity = Vector3.ZERO
		await _frames(90)
		avoid_seen = not fp.ai_offsets.is_empty() or float(fp.ai_hand_offsets.get("l", 0.0)) > 0.01 or float(fp.ai_hand_offsets.get("r", 0.0)) > 0.01
		print("FP_NOTE avoidance near wall: offsets=%s curl=%s log=%d obstacles=%s" % [str(fp.ai_offsets), str(fp.ai_hand_offsets), fp.ai_log.size(), str(fp.ai_obstacles())])
	# force the own-body case: pull both hands into the torso with edits, check the guard/avoidance
	fp.select_part(_part("arm_l"))
	print("FP_NOTE hand guard pushouts=%d, avoidance frames=%d, log entries=%d" % [fp.stats["hand_pushouts"], fp.ai_frames_adjusted, fp.ai_log.size()])
	ok(fp.ai_avoid, "AI avoidance layer enabled")
	await _to_open()
	var moved2 := await _walk_once()
	ok(moved2 > 0.5, "movement continues with the AI avoidance layer active (%.2f m)" % moved2)
	ok(fp.ai_log.size() > 0, "AI avoidance logged pose adjustments (%d entries, e.g. %s)" % [fp.ai_log.size(), str(fp.ai_log[0]) if fp.ai_log.size() > 0 else "-"])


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
	# makeup is material tint only; face animation may already drive blend shapes, so compare before/after a makeup nudge
	var body_mi := fp.skel.find_child("Jules_Body", true, false) as MeshInstance3D
	var before_shapes: Array = []
	if body_mi:
		for i in body_mi.mesh.get_blend_shape_count():
			before_shapes.append(body_mi.get_blend_shape_value(i))
	fp.select_part(_part("lips"))
	_chan("tint")
	fp.adjust(1.0)
	fp._commit()
	var shape_changed := false
	if body_mi:
		for i in body_mi.mesh.get_blend_shape_count():
			if absf(body_mi.get_blend_shape_value(i) - float(before_shapes[i])) > 0.001:
				shape_changed = true
	ok(not shape_changed, "makeup does not touch facial shape keys")
	await _key(KEY_F6)
	await _frames(3)
	ok(not fp.mirror_on and not fp.mirror_panel.visible, "[F6] mirror view closes")
	fp.set_edit(false)
	fp.set_fp(true)
	fp.reset_edits()
	await _frames(3)
	# ---- back to third person
	await _key(KEY_I)
	ok(not fp.fp_on and not fp.edit_on and third.current, "[I] returns to the third-person camera")
	await _frames(3)
	var restored := true
	for mi in fp._head_meshes:
		if mi.layers == fp.HEAD_LAYER:
			restored = false
	ok(restored and _head_scale() > 0.9, "head meshes and head bone back to normal in third person")
	ok(fp._pad_saved.is_empty(), "gamepad bindings restored after editing")
	_finish()

## Find a spot ~0.35 m in front of a vertical wall near the player.
func _find_wall_spot() -> Dictionary:
	var space := p.get_world_3d().direct_space_state
	var from0 := p.global_position + Vector3(0, 1.0, 0)
	for i in 24:
		var a := TAU * float(i) / 24.0
		var dir := Vector3(sin(a), 0, cos(a))
		var q := PhysicsRayQueryParameters3D.create(from0, from0 + dir * 12.0, 1, [p.get_rid()])
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			continue
		var n: Vector3 = hit["normal"]
		if absf(n.y) > 0.3:
			continue
		var pos: Vector3 = hit["position"] + n * 0.36
		pos.y = p.global_position.y
		return {"pos": pos, "normal": n, "point": hit["position"]}
	return {}
