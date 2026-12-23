
# ================================================================== pad capture while the gamepad edits
const PAD_CAPTURE_ACTIONS := ["move_forward", "move_back", "move_left", "move_right", "cam_left", "cam_right", "cam_up", "cam_down",
	"run", "jump", "interact", "punch", "board", "drop_board", "trick_flip", "grab", "manual", "low_cam", "route_view", "map", "skip_hour"]

func _pad_capture(on: bool) -> void:
	if on and _pad_saved.is_empty():
		for a in PAD_CAPTURE_ACTIONS:
			if not InputMap.has_action(a):
				continue
			var keep := []
			var lifted := []
			for ev in InputMap.action_get_events(a):
				if ev is InputEventJoypadButton or ev is InputEventJoypadMotion:
					lifted.append(ev)
				else:
					keep.append(ev)
			if lifted.is_empty():
				continue
			_pad_saved[a] = InputMap.action_get_events(a).duplicate()
			InputMap.action_erase_events(a)
			for ev in keep:
				InputMap.action_add_event(a, ev)
	elif not on and not _pad_saved.is_empty():
		for a in _pad_saved:
			if InputMap.has_action(a):
				InputMap.action_erase_events(a)
				for ev in _pad_saved[a]:
					InputMap.action_add_event(a, ev)
		_pad_saved.clear()

# ================================================================== XR (headset)
## Try OpenXR once. Returns true when a headset runtime initialised. Without a runtime (this box) it
## fails cleanly and desktop / phone first person keeps working.
func try_xr() -> bool:
	if xr_tried:
		return xr_active
	xr_tried = true
	if "--no-xr" in OS.get_cmdline_user_args() or DisplayServer.get_name() == "headless":
		xr_status = "skipped (headless or --no-xr)"
		return false
	var xr := XRServer.find_interface("OpenXR")
	if xr == null:
		xr_status = "OpenXR interface not available"
		return false
	if not xr.is_initialized() and not xr.initialize():
		xr_status = "OpenXR runtime not found / headset not connected"
		return false
	get_viewport().use_xr = true
	xr_origin = XROrigin3D.new()
	xr_origin.name = "XRSelfOrigin"
	player.add_child(xr_origin)
	xr_cam = XRCamera3D.new()
	xr_cam.name = "XRSelfCamera"
	xr_cam.near = FP_NEAR
	xr_cam.cull_mask = xr_cam.cull_mask & ~HEAD_LAYER
	xr_origin.add_child(xr_cam)
	for side in ["left_hand", "right_hand"]:
		var c := XRController3D.new()
		c.tracker = side
		c.name = "XR_" + side
		xr_origin.add_child(c)
		xr_hands.append(c)
	xr_active = true
	xr_status = "OpenXR initialised"
	return true

func xr_head_transform() -> Transform3D:
	return xr_cam.global_transform if xr_cam else Transform3D.IDENTITY

## Align the XR origin so the headset's view sits at the model's eyes, facing where the player faces.
func _xr_align() -> void:
	if xr_origin == null or xr_cam == null:
		return
	var eye := eye_position()
	var fwd := model.global_transform.basis.z.normalized()
	var want := Basis.looking_at(-fwd, Vector3.UP)   # camera looks down its -Z; model faces +Z
	var head_local := xr_origin.global_transform.affine_inverse() * xr_cam.global_transform
	var origin_basis := want * head_local.basis.inverse()
	var pos := eye - origin_basis * head_local.origin
	xr_origin.global_transform = Transform3D(origin_basis, pos)

## Hands-free-ish XR editing: gaze (head look) dwells on a body part to select it; the right controller's
## thumbstick / touchpad adjusts; controller buttons cycle channel, undo, redo. Tracked hand joints
## (XRHandTracker) are read into the observation when the runtime provides them.
func _xr_edit(delta: float) -> void:
	if not edit_on or xr_cam == null:
		return
	var o := xr_cam.global_position
	var dir := -xr_cam.global_transform.basis.z
	var best := -1
	var best_d := 0.25
	for i in parts.size():
		var v := _bone_pos(parts[i]["bone"]) - o
		var t := v.dot(dir)
		if t < 0.05:
			continue
		var d := (v - dir * t).length() / maxf(t, 0.3)
		if d < best_d:
			best_d = d
			best = i
	if best >= 0 and best == _xr_gaze_part:
		_xr_dwell += delta
		if _xr_dwell > 0.8 and best != sel:
			select_part(best)
			_say("Gaze selected " + String(parts[best]["label"]))
	else:
		_xr_gaze_part = best
		_xr_dwell = 0.0
	if xr_hands.size() == 2:
		var rc: XRController3D = xr_hands[1]
		var ax: Vector2 = rc.get_vector2("primary")
		if absf(ax.x) > 0.3:
			_xr_adjust_t -= delta
			if _xr_adjust_t <= 0.0:
				adjust(signf(ax.x))
				_xr_adjust_t = 0.15
		else:
			_xr_adjust_t = 0.0
		if rc.is_button_pressed("ax_button") and not _xr_btn.get("a", false):
			cycle_channel(1)
		_xr_btn["a"] = rc.is_button_pressed("ax_button")
		if rc.is_button_pressed("by_button") and not _xr_btn.get("b", false):
			undo()
		_xr_btn["b"] = rc.is_button_pressed("by_button")

func _hand_joints(side: String) -> Dictionary:
	var tr := XRServer.get_tracker("/user/hand_tracker/" + side)
	if tr == null or not (tr is XRHandTracker):
		return {"tracked": false}
	var ht := tr as XRHandTracker
	var out := {"tracked": ht.has_tracking_data, "joints": {}}
	for j in XRHandTracker.HAND_JOINT_MAX:
		out["joints"][str(j)] = _v3(ht.get_hand_joint_transform(j).origin)
	return out

# ================================================================== self-model observation (AI)
static func _v3(v: Vector3) -> Array:
	return [snappedf(v.x, 0.0001), snappedf(v.y, 0.0001), snappedf(v.z, 0.0001)]

static func _axes(b: Basis) -> Dictionary:
	return {"x": _v3(b.x.normalized()), "y": _v3(b.y.normalized()), "z": _v3(b.z.normalized())}

const LIMITS := {"rot_deg": [-75.0, 75.0], "scale": [0.6, 1.5], "offset_m": [-0.06, 0.06], "curl": [-1.0, 1.0], "spread": [-1.0, 1.0], "thumb": [-1.0, 1.0]}

## Machine-readable self model: head + camera axes, every editable part's bone axes, edit values, joint
## limits, hand joint angles from the hand joint model, clearances, XR state and the avoidance log.
func self_model_observation() -> Dictionary:
	if not _find_model():
		return {"ok": false, "error": "no detailed hero model (low quality / web fallback)"}
	var head_id := skel.find_bone("head")
	var head_b := (skel.global_transform.basis * skel.get_bone_global_pose(head_id).basis).orthonormalized()
	var cam: Camera3D = fp_cam
	if xr_active and xr_cam:
		cam = xr_cam
	elif not fp_on:
		cam = player.camera
	var plist := []
	for i in parts.size():
		var p: Dictionary = parts[i]
		var id := skel.find_bone(p["bone"])
		var gb := skel.get_bone_global_pose(id) if id >= 0 else Transform3D.IDENTITY
		var wb := (skel.global_transform.basis * gb.basis).orthonormalized()
		var entry := {"index": i, "id": p["id"], "label": p["label"], "kind": p["kind"], "bone": p["bone"],
			"pos": _v3(skel.global_transform * gb.origin), "axes_world": _axes(wb),
			"rest_axes_skeleton": _axes(skel.get_bone_global_rest(id).basis) if id >= 0 else {},
			"channels": [], "limits": LIMITS}
		var bone_edit: Dictionary = edits["bones"].get(p["bone"], {"rot": [0.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]})
		entry["edit"] = bone_edit.duplicate(true)
		entry["avoidance"] = (ai_offsets.get(p["bone"], {}) as Dictionary).duplicate(true)
		if p["kind"] == "hand":
			entry["hand"] = (edits["hands"][p["side"]] as Dictionary).duplicate(true)
		elif p["kind"] == "finger":
			entry["finger"] = (edits["fingers"].get(p["bone"], {"curl": 0.0, "spread": 0.0}) as Dictionary).duplicate(true)
		var save_sel := sel
		sel = i
		entry["channels"] = channels()
		sel = save_sel
		plist.append(entry)
	var hands := {}
	for side in ["l", "r"]:
		var m := hand_model.measure(side) if hand_model and hand_model.ready_rig else {}
		var hj := {}
		for f in ["index", "middle", "ring", "pinky"]:
			if m.has(f):
				hj[f] = {"flex_mcp_pip_dip": (m[f]["flex"] as Array).map(func(v): return snappedf(float(v), 0.01)), "spread": snappedf(float(m[f]["spread"]), 0.01)}
		if m.has("thumb"):
			hj["thumb"] = m["thumb"]
		hands[side] = {"joint_angles_deg": hj, "controls": (edits["hands"][side] as Dictionary).duplicate(true),
			"avoidance_curl": float(ai_curl_of(side)), "xr_joints": _hand_joints("left" if side == "l" else "right")}
	var vel: Vector3 = player.velocity
	return {
		"format": "whbt-self-model/1",
		"hero": String(model.get("hero")),
		"modes": {"first_person": fp_on, "self_edit": edit_on, "second_device": second_device, "move_device": move_device,
			"xr": xr_active, "xr_status": xr_status, "ai_avoid": ai_avoid},
		"head": {"pos": _v3(_bone_pos("head")), "eye_pos": _v3(eye_position()), "axes_world": _axes(head_b),
			"hidden_for_own_view": fp_on},
		"camera": {"pos": _v3(cam.global_position), "axes_world": _axes(cam.global_transform.basis.orthonormalized()),
			"forward": _v3(-cam.global_transform.basis.z.normalized()), "yaw": snappedf(player.yaw, 0.0001),
			"pitch": snappedf(fp_pitch if fp_on else player.pitch, 0.0001), "down_limit": snappedf(down_limit(), 0.0001), "near": cam.near},
		"body": {"pos": _v3(player.global_position), "velocity": _v3(vel), "speed": snappedf(Vector2(vel.x, vel.z).length(), 0.001),
			"facing": _v3(model.global_transform.basis.z.normalized()), "heading": snappedf(player.heading, 0.0001)},
		"selection": {"part": parts[sel]["id"] if not parts.is_empty() else "", "channel": channels()[chan] if not parts.is_empty() else ""},
		"parts": plist,
		"hands": hands,
		"clearance": {"camera_inside_world": camera_inside_world() if fp_on else false, "hand_torso_m": measure_hand_torso(),
			"obstacles": ai_obstacles()},
		"avoidance_log": ai_log.slice(maxi(0, ai_log.size() - 20)),
		"undo_depth": undo_stack.size(), "redo_depth": redo_stack.size(),
	}

func ai_curl_of(side: String) -> float:
	return float(ai_hand_offsets.get(side, 0.0))

## Apply an edit from the AI (same path as the second input device). req: {part, channel, amount} or
## {cmd: undo|redo|reset|save|load|select|first_person|self_edit|avoid}.
func ai_edit(req: Dictionary) -> Dictionary:
	if not _find_model():
		return {"ok": false, "error": "no detailed hero model"}
	var cmd := String(req.get("cmd", "adjust"))
	match cmd:
		"adjust":
			var pid := String(req.get("part", ""))
			var idx := -1
			for i in parts.size():
				if parts[i]["id"] == pid:
					idx = i
			if idx < 0:
				return {"ok": false, "error": "unknown part " + pid}
			var keep_sel := sel
			var keep_chan := chan
			sel = idx
			var chs := channels()
			var ci := chs.find(String(req.get("channel", chs[0])))
			if ci < 0:
				sel = keep_sel
				return {"ok": false, "error": "unknown channel"}
			chan = ci
			adjust(float(req.get("amount", 1.0)))
			var v := value_text()
			sel = keep_sel
			chan = keep_chan
			return {"ok": true, "part": pid, "value": v}
		"select":
			for i in parts.size():
				if parts[i]["id"] == String(req.get("part", "")):
					select_part(i)
					return {"ok": true}
			return {"ok": false, "error": "unknown part"}
		"undo": undo()
		"redo": redo()
		"reset": reset_edits()
		"save": return {"ok": save_edits()}
		"load": return {"ok": load_edits()}
		"first_person": set_fp(bool(req.get("on", true)))
		"self_edit": set_edit(bool(req.get("on", true)))
		"avoid": ai_avoid = bool(req.get("on", true))
		_:
			return {"ok": false, "error": "unknown cmd"}
	return {"ok": true, "cmd": cmd}

# ================================================================== AI collision-avoidance pose layer
const AVOID_BONES := {"hand_l": 0.09, "hand_r": 0.09, "lowerarm_l": 0.08, "lowerarm_r": 0.08, "foot_l": 0.1, "foot_r": 0.1}
var _avoid_prev := {}

## Nearest world obstacle around each watched body part (sphere query), as observation data.
func ai_obstacles() -> Dictionary:
	var out := {}
	if skel == null:
		return out
	var space := player.get_world_3d().direct_space_state
	for bone in AVOID_BONES:
		var bp := _bone_pos(bone)
		var shape := SphereShape3D.new()
		shape.radius = float(AVOID_BONES[bone]) + 0.25
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = shape
		q.transform = Transform3D(Basis.IDENTITY, bp)
		q.collision_mask = 1
		q.exclude = [player.get_rid()]
		var rest := space.get_rest_info(q)
		if rest.is_empty() or not rest.has("point"):
			continue
		var pt: Vector3 = rest["point"]
		out[bone] = {"dist": snappedf(bp.distance_to(pt), 0.001), "point": _v3(pt), "away": _v3((bp - pt).normalized())}
	return out

func _ai_log(part: String, channel: String, delta_v: float, reason: String) -> void:
	var key := part + "/" + channel
	var prev: float = _avoid_prev.get(key, 0.0)
	if absf(delta_v - prev) < 1.0 and not (absf(delta_v) < 0.05 and absf(prev) >= 0.05):
		return
	_avoid_prev[key] = delta_v
	ai_log.append({"t": snappedf(Time.get_ticks_msec() / 1000.0, 0.01), "part": part, "channel": channel, "value": snappedf(delta_v, 0.01), "reason": reason})
	if ai_log.size() > 200:
		ai_log.pop_front()

## Subtle pose changes that keep hands, arms and feet out of walls / props and hands out of the torso.
## Acts on the avoidance layer only (never overwrites the user's edits), and decays back when clear.
func _ai_avoid_tick(delta: float) -> void:
	if skel == null:
		return
	var k := 1.0 - exp(-6.0 * delta)
	var obs := ai_obstacles() if ai_avoid else {}
	var want := {}
	var want_curl := {"l": 0.0, "r": 0.0}
	for bone in obs:
		var o: Dictionary = obs[bone]
		var margin := float(AVOID_BONES[bone]) + 0.06
		var d := float(o["dist"])
		if d >= margin:
			continue
		var away: Vector3 = _v3_of(o["away"])
		var strength := clampf((margin - d) / margin, 0.0, 1.0)
		var parent_bone := bone
		if bone.begins_with("hand"):
			parent_bone = "lowerarm_" + bone.right(1)
			want_curl[bone.right(1)] = maxf(float(want_curl[bone.right(1)]), strength * 0.5)
		elif bone.begins_with("foot"):
			parent_bone = "calf_" + bone.right(1)
		var pid := skel.find_bone(parent_bone)
		var pp := _bone_pos(parent_bone)
		var limb := _bone_pos(bone) - pp
		var axis := limb.cross(away)
		if axis.length() < 1e-4:
			continue
		axis = axis.normalized()
		var ang := rad_to_deg(0.35 * strength)   # subtle: at most ~20 degrees
		# express the skeleton-space axis rotation as components for the modifier (which turns about X, Y, Z)
		var sb := skel.global_transform.basis.inverse() * axis
		want[parent_bone] = {"rot": [sb.x * ang, sb.y * ang, sb.z * ang], "off": [0.0, 0.0, 0.0]}
		_ai_log(parent_bone, "rotate", ang, "obstacle %.2f m from %s" % [d, bone])
	# hands vs own torso
	if ai_avoid:
		var ht := measure_hand_torso()
		for side in ["l", "r"]:
			if float(ht[side]) < 0.02:
				want_curl[side] = maxf(float(want_curl[side]), 0.3)
				var arm := "upperarm_" + side
				var sgn := 1.0 if side == "l" else -1.0
				var w: Dictionary = want.get(arm, {"rot": [0.0, 0.0, 0.0], "off": [0.0, 0.0, 0.0]})
				w["rot"][2] = float(w["rot"][2]) + sgn * 10.0 * clampf((0.02 - float(ht[side])) / 0.05, 0.2, 1.0)
				want[arm] = w
				_ai_log(arm, "rotate Z", float(w["rot"][2]), "hand %s near own torso (%.3f m)" % [side, float(ht[side])])
	# ease toward targets, decay when clear
	var keys := {}
	for b in want:
		keys[b] = true
	for b in ai_offsets:
		keys[b] = true
	for b in keys:
		var cur: Dictionary = ai_offsets.get(b, {"rot": [0.0, 0.0, 0.0], "off": [0.0, 0.0, 0.0]})
		var tgt: Dictionary = want.get(b, {"rot": [0.0, 0.0, 0.0], "off": [0.0, 0.0, 0.0]})
		for i in 3:
			cur["rot"][i] = lerpf(float(cur["rot"][i]), float(tgt["rot"][i]), k)
		ai_offsets[b] = cur
	for side in ["l", "r"]:
		ai_hand_offsets[side] = lerpf(float(ai_hand_offsets.get(side, 0.0)), float(want_curl[side]), k)
	if not want.is_empty():
		ai_frames_adjusted += 1
	if modifier:
		modifier.ai_offsets = ai_offsets
		modifier.ai_curl = ai_hand_offsets

static func _v3_of(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))
