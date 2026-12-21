class_name FpBodyEdit
extends Node
## Dec 20, 2026 (Issac: "first person self viewing of hands and body parts of the real 3d model, no clipping,
## and ... editing software tools to adjust things using a second input device while the controlling agent
## moves in real time").
##
## First-person self view: a camera at the real character model's eyes (average of eye.L / eye.R), looking
## where the player looks. The head bone is collapsed only while this camera draws (RenderingServer
## frame_pre_draw / frame_post_draw), so the third-person view, mirrors and the head's shadow stay normal.
## The body, hands, arms, legs and feet are the real skinned model.
##
## No clipping:
##  - camera vs world: a sphere cast from the chest to the eye position, then rays from the eye along the
##    view direction; the camera is pulled back / kept inside the head-neck column instead of entering a wall.
##  - camera vs own body: the eye point is kept inside the head; look-down pitch is limited by how far the
##    chest/belly is in front of the eyes, and the near plane is small (0.03 m).
##  - hands vs torso: optional guard that pushes a hand bone out of the torso capsule when an edit would
##    put it inside.
##
## Self edit: while the character keeps moving under its normal controls (keyboard, gamepad, touch, or the
## AgentBridge, which presses the same actions), a SECOND input device edits body parts:
##  - keyboard/mouse moves  -> the gamepad edits
##  - a gamepad moves       -> the mouse edits
##  - touch moves (phone)   -> on-screen edit buttons
## Edits live in a BodyEditModifier on the skeleton, so they apply live while the character animates.
## Undo / redo / reset, save + load to user://body_edits_<hero>.json (re-applied on load).

const SAVE_FMT := "user://body_edits_%s.json"
const FP_KEY := KEY_I
const EDIT_KEY := KEY_F3
const FP_NEAR := 0.03
const HEAD_LAYER := 1 << 19          # visual layer 20: separate head meshes hidden from the FP camera
const CAM_RADIUS := 0.045
const EYE_FORWARD := 0.08     # metres in front of the eye bones when looking ahead (just past the nose / face plane)
const EYE_FORWARD_DOWN := 0.22 # when looking straight down: further in front so the neck ring is behind the near plane
const EYE_UP := 0.015
const EYE_UP_DOWN := 0.06      # a little higher when looking down so the near plane clears the neck stump
const PITCH_UP := 1.15
const PITCH_DOWN_MAX := 1.52   # nearly straight down so looking down shows chest, stomach, legs and feet
const FP_NEAR_DOWN := 0.55     # near clip when looking straight down: chin/jaw stump is ~0.2–0.3 m below the eyes; chest is ~0.55–0.7 m
const HEAD_MESHES := ["Brow", "Eye", "Hair", "Cap", "Lashes", "Mouth"]
# neck stump / collar pieces that stay after head collapse (skin weighted to neck_01, not head)
const NECK_STUMP_MESHES := ["TeeCollar", "HoodRoll", "Drawstring"]
const UNDO_MAX := 64

var main: Node
var player: CharacterBody3D
var model: Node3D
var skel: Skeleton3D
var modifier: BodyEditModifier
var hand_model: HandJointModel
var fp_cam: Camera3D
var hud: CanvasLayer
var hud_label: Label
var hud_panel: Control
var touch_layer: CanvasLayer
var touch_buttons: Array = []

var fp_on := false
var edit_on := false
var fp_pitch := 0.0
var edits := {}
var undo_stack: Array = []
var redo_stack: Array = []
var parts: Array = []            # [{id, label, kind, bone/side/finger}]
var sel := 0
var chan := 0
var second_device := "pad"       # "pad" | "mouse" | "touch"
var move_device := "kbm"
var _saved_masks := {}
var _head_meshes: Array = []
var _head_hidden_now := false
var _third_cam: Camera3D
var _mouse_accum := Vector2.ZERO
var _wheel := 0
var _adjust_held := 0.0
var _msg := ""
var _msg_t := 0.0
var stats := {"cam_world_hits": 0, "cam_pullbacks": 0, "min_wall_dist": 99.0, "hand_pushouts": 0, "frames": 0}
var hand_guard := true
var loaded_from_disk := false
var _last_cam_pos := Vector3.ZERO
var _repeat_t := 0.0
var _prev_btn := {}
var _pad_saved := {}          # pad events lifted from gameplay actions while the gamepad is the edit device
var _pad_look := false        # gamepad moved the view last: FP look comes from the right stick, not the mouse
# XR (headset) state
var xr_active := false
var xr_tried := false
var xr_origin: XROrigin3D
var xr_cam: XRCamera3D
var xr_hands: Array = []      # XRController3D left/right
var xr_status := "not tried"
var _xr_dwell := 0.0
var _xr_gaze_part := -1
var _xr_adjust_t := 0.0
var _xr_btn := {}
# AI self-model
var ai_avoid := true
var ai_log: Array = []        # [{t, part, channel, delta, reason}]
var ai_offsets := {}          # bone -> {"rot": [x,y,z] deg, "off": [x,y,z] m} avoidance layer (not saved, decays)
var ai_hand_offsets := {}     # "l"/"r" -> extra curl for avoidance
var _ai_t := 0.0
var ai_frames_adjusted := 0

func setup(m: Node) -> FpBodyEdit:
	main = m
	name = "FpBodyEdit"
	process_priority = 100
	process_physics_priority = 100
	return self

func _ready() -> void:
	RenderingServer.frame_pre_draw.connect(_pre_draw)
	RenderingServer.frame_post_draw.connect(_post_draw)

func _exit_tree() -> void:
	_pad_capture(false)
	if RenderingServer.frame_pre_draw.is_connected(_pre_draw):
		RenderingServer.frame_pre_draw.disconnect(_pre_draw)
	if RenderingServer.frame_post_draw.is_connected(_post_draw):
		RenderingServer.frame_post_draw.disconnect(_post_draw)

func _find_model() -> bool:
	if skel != null and is_instance_valid(skel):
		return true
	if main == null or main.get("player") == null:
		return false
	player = main.player
	model = player.get("model")
	if model == null or not (model is HeroModel):
		return false
	var sk := model.find_children("*", "Skeleton3D", true, false)
	if sk.is_empty():
		return false
	skel = sk[0]
	var hero := String(model.get("hero"))
	modifier = BodyEditModifier.new()
	modifier.name = "BodyEditModifier"
	modifier.setup(hero)
	hand_model = HandJointModel.new()
	skel.add_child(modifier)
	hand_model.setup(skel)
	modifier.hand_model = hand_model
	_build_parts()
	for mi in skel.find_children("*", "MeshInstance3D", true, false):
		var nm := String(mi.name)
		var take := false
		for h in HEAD_MESHES:
			if nm.contains(h) and not nm.contains("Hood"):
				take = true
				break
		if not take:
			for h in NECK_STUMP_MESHES:
				if nm.contains(h):
					take = true
					break
		if take:
			_head_meshes.append(mi)
	fp_cam = Camera3D.new()
	fp_cam.name = "FirstPersonSelfCamera"
	fp_cam.near = FP_NEAR
	fp_cam.fov = 75.0
	fp_cam.top_level = true
	fp_cam.cull_mask = fp_cam.cull_mask & ~HEAD_LAYER
	add_child(fp_cam)
	_build_hud()
	edits = BodyEditModifier.empty_edits()
	load_edits(true)
	modifier.edits = edits
	return true

func _build_parts() -> void:
	parts = [
		{"id": "hand_l", "label": "Left hand", "kind": "hand", "side": "l", "bone": "hand_l"},
		{"id": "hand_r", "label": "Right hand", "kind": "hand", "side": "r", "bone": "hand_r"},
	]
	for side in ["l", "r"]:
		for f in ["thumb", "index", "middle", "ring", "pinky"]:
			parts.append({"id": "%s_%s" % [f, side], "label": "%s %s" % ["Left" if side == "l" else "Right", f], "kind": "finger", "side": side, "finger": f, "bone": "%s_01_%s" % [f, side]})
	parts.append_array([
		{"id": "arm_l", "label": "Left arm", "kind": "bone", "bone": "upperarm_l"},
		{"id": "forearm_l", "label": "Left forearm", "kind": "bone", "bone": "lowerarm_l"},
		{"id": "arm_r", "label": "Right arm", "kind": "bone", "bone": "upperarm_r"},
		{"id": "forearm_r", "label": "Right forearm", "kind": "bone", "bone": "lowerarm_r"},
		{"id": "torso", "label": "Torso", "kind": "bone", "bone": "spine_02"},
		{"id": "chest", "label": "Chest", "kind": "bone", "bone": "spine_03"},
		{"id": "pelvis", "label": "Hips", "kind": "bone", "bone": "pelvis"},
		{"id": "leg_l", "label": "Left leg", "kind": "bone", "bone": "thigh_l"},
		{"id": "leg_r", "label": "Right leg", "kind": "bone", "bone": "thigh_r"},
		{"id": "shin_l", "label": "Left shin", "kind": "bone", "bone": "calf_l"},
		{"id": "shin_r", "label": "Right shin", "kind": "bone", "bone": "calf_r"},
		{"id": "foot_l", "label": "Left foot", "kind": "bone", "bone": "foot_l"},
		{"id": "foot_r", "label": "Right foot", "kind": "bone", "bone": "foot_r"},
		{"id": "head", "label": "Head", "kind": "bone", "bone": "head"},
		{"id": "lips", "label": "Lips (makeup)", "kind": "makeup", "bone": "head"},
		{"id": "cheeks", "label": "Cheeks (makeup)", "kind": "makeup", "bone": "head"},
	])

func channels() -> Array:
	var p: Dictionary = parts[sel]
	match String(p["kind"]):
		"makeup":
			return ["tint", "colour"]
		"hand":
			return ["curl all", "spread", "thumb curl", "learned pose", "rotate X", "rotate Y", "rotate Z", "scale"]
		"finger":
			if String(p["finger"]) == "thumb":
				return ["thumb curl", "rotate X", "rotate Y", "rotate Z", "scale"]
			return ["curl", "spread", "rotate X", "rotate Y", "rotate Z", "scale"]
	return ["rotate X", "rotate Y", "rotate Z", "scale", "offset X", "offset Y", "offset Z"]

# ------------------------------------------------------------------ modes
func owned_elsewhere() -> bool:
	if main == null:
		return false
	var ph = main.get("photo")
	if ph != null and bool(ph.get("active")):
		return true
	var wh = main.get("wheel")
	if wh != null and bool(wh.get("is_open")):
		return true
	var tm = main.get("terminal")
	if tm != null and bool(tm.get("is_open")):
		return true
	var cs = main.get("cutscenes")
	if cs != null and bool(cs.get("playing")):
		return true
	return get_tree().paused

func set_fp(on: bool) -> void:
	if not _find_model():
		return
	if on == fp_on:
		return
	fp_on = on
	if on:
		try_xr()
		_third_cam = player.camera
		fp_pitch = clampf(player.pitch, -PITCH_DOWN_MAX, PITCH_UP)
		fp_cam.current = true
		if xr_active and xr_cam:
			fp_cam.current = false
			xr_cam.current = true
		_set_head_layer(true)
	else:
		if edit_on and not oob_on:
			set_edit(false)
		fp_cam.current = false
		if _third_cam:
			_third_cam.current = true
		_set_head_layer(false)
		_post_draw()
	_refresh_hud()

func set_edit(on: bool) -> void:
	if not _find_model():
		return
	if on and not fp_on and not oob_on:
		set_fp(true)
	edit_on = on
	chan = 0
	if touch_layer:
		touch_layer.visible = on
	_refresh_hud()

func _set_head_layer(fp: bool) -> void:
	for mi in _head_meshes:
		if not is_instance_valid(mi):
			continue
		if fp:
			if not _saved_masks.has(mi.get_instance_id()):
				_saved_masks[mi.get_instance_id()] = mi.layers
			mi.layers = HEAD_LAYER
		elif _saved_masks.has(mi.get_instance_id()):
			mi.layers = _saved_masks[mi.get_instance_id()]

## Hide the head only for the first-person camera's frame.
func _pre_draw() -> void:
	if fp_on and modifier and is_instance_valid(modifier) and fp_cam and (fp_cam.current or (xr_active and xr_cam and xr_cam.current)):
		modifier.hide_head = true
		# modifiers only re-run on a skeleton update; make sure the collapse is applied before this frame draws
		if skel and _head_scale() > 0.5:
			var h := skel.find_bone("head")
			if h >= 0:
				skel.set_bone_pose_scale(h, skel.get_bone_pose_scale(h) * BodyEditModifier.HEAD_HIDE_SCALE)
			skel.force_update_all_bone_transforms()
		_head_hidden_now = true
		stats["head_hidden_draws"] = int(stats.get("head_hidden_draws", 0)) + 1

func _head_scale() -> float:
	if skel == null:
		return 1.0
	var h := skel.find_bone("head")
	return skel.get_bone_pose_scale(h).x if h >= 0 else 1.0

func _post_draw() -> void:
	if _head_hidden_now and modifier and is_instance_valid(modifier):
		modifier.hide_head = false
		if skel and is_instance_valid(skel) and _head_scale() < 0.5:
			var h := skel.find_bone("head")
			if h >= 0:
				skel.set_bone_pose_scale(h, skel.get_bone_pose_scale(h) / BodyEditModifier.HEAD_HIDE_SCALE)
			skel.force_update_all_bone_transforms()
		_head_hidden_now = false
	if mirror_on and mirror_vp:
		_aim_mirror()
		mirror_head_scale_at_update = _head_scale()
		mirror_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		mirror_updates += 1

# ------------------------------------------------------------------ camera
func _bone_pos(b: String) -> Vector3:
	var id := skel.find_bone(b)
	if id < 0:
		return model.global_position
	return skel.global_transform * skel.get_bone_global_pose(id).origin

func eye_position() -> Vector3:
	var l := _bone_pos("eye.L")
	var r := _bone_pos("eye.R")
	return (l + r) * 0.5

func _world_mask() -> int:
	return 1

func _sphere_cast(from: Vector3, to: Vector3, radius: float) -> Dictionary:
	var space := player.get_world_3d().direct_space_state
	var shape := SphereShape3D.new()
	shape.radius = radius
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform = Transform3D(Basis.IDENTITY, from)
	q.motion = to - from
	q.collision_mask = _world_mask()
	q.exclude = [player.get_rid()]
	var res := space.cast_motion(q)
	if res.size() < 2:
		return {"safe": 1.0}
	return {"safe": float(res[0]), "unsafe": float(res[1])}

func _ray(from: Vector3, to: Vector3) -> Dictionary:
	var space := player.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(from, to, _world_mask(), [player.get_rid()])
	return space.intersect_ray(q)

## Place the FP camera: eyes, pulled back if the head is close to a wall, never inside world geometry.
## First person: the body faces where the view looks (as in Fallout 4), so the camera moved forward past the
## face really is in front of the face and not behind the head. Only while standing still / walking normally;
## boarding keeps its own heading.
func _face_body_along_view() -> void:
	if player == null or model == null:
		return
	if String(player.get("board_state")) == "ride":
		return
	var f := _look_forward()
	var h := atan2(f.x, f.z)
	player.heading = h
	model.rotation.y = h

func _place_camera() -> void:
	_face_body_along_view()
	var eye := eye_position()
	var head := _bone_pos("head")
	# forward = where the player looks (player.yaw); the model's own facing can lag or be opposite
	var fwd := -Basis.from_euler(Vector3(0.0, player.yaw, 0.0)).z
	fwd.y = 0.0
	fwd = fwd.normalized()
	# Fallout-style look-down: when pitching down, sit at / slightly behind the eyes so the chest, stomach,
	# legs and feet fill the frame from above. Looking ahead stays just past the face plane.
	var down_t := clampf((-fp_pitch) / PITCH_DOWN_MAX, 0.0, 1.0)
	var down_w := down_t * down_t
	var eye_fwd := lerpf(EYE_FORWARD, EYE_FORWARD_DOWN, down_w)
	var eye_up := lerpf(EYE_UP, EYE_UP_DOWN, down_w)
	var want := eye + fwd * eye_fwd + Vector3.UP * eye_up
	# pitch-based near plane: looking down, clip the neck-weighted chin/jaw stump that sits just below the eyes
	# ramp near once pitched past ~0.5 rad so edit look-down (-1.25) also clears the chin stump
	var near_t := clampf((down_t - 0.35) / 0.65, 0.0, 1.0)
	fp_cam.near = lerpf(FP_NEAR, FP_NEAR_DOWN, near_t)
	var pos := want
	var hit := _sphere_cast(eye, want, CAM_RADIUS)
	if float(hit["safe"]) < 1.0:
		pos = eye.lerp(want, float(hit["safe"]))
		stats["cam_pullbacks"] += 1
	# world geometry the head is inside of (e.g. pushed into a wall): fall back toward the neck/chest column
	var chest := _bone_pos("spine_03")
	var neck := _bone_pos("neck_01")
	var anchor := neck.lerp(chest, 0.35)
	var hit2 := _sphere_cast(anchor, pos, CAM_RADIUS)
	if float(hit2["safe"]) < 1.0:
		pos = anchor.lerp(pos, float(hit2["safe"]))
		stats["cam_pullbacks"] += 1
	# player.yaw is the third-person camera yaw: that camera looks along -Z of Basis(UP, yaw), and move_forward
	# walks that way, so the body turns to face it. Using yaw + PI looked backwards once the body had walked.
	var basis := Basis.from_euler(Vector3(fp_pitch, player.yaw, 0.0))
	var look_dir := -basis.z
	# near-plane guard: if geometry is closer than the near plane in front, pull back along -look_dir
	var np := fp_cam.near + 0.02
	var rh := _ray(pos, pos + look_dir * np)
	if not rh.is_empty():
		var d := pos.distance_to(rh["position"])
		pos -= look_dir * (np - d)
		stats["cam_pullbacks"] += 1
	fp_cam.global_transform = Transform3D(basis, pos)
	_last_cam_pos = pos

## Look-down limit: don't let the view pitch so far down that the near plane goes into the chest when the
## chest is in front of the eyes. Returns the lowest allowed pitch (negative).
func down_limit() -> float:
	# the camera sits in front of the face, so looking straight down shows chest, stomach, legs and feet
	# from above and outside; only stop short of straight down so the view never flips
	return -PITCH_DOWN_MAX

# ------------------------------------------------------------------ measurement (checks)
## Camera clearance: distance from the camera to the nearest world collider surface (negative = inside).
func measure_camera_clearance() -> float:
	var space := player.get_world_3d().direct_space_state
	var shape := SphereShape3D.new()
	shape.radius = 0.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform = Transform3D(Basis.IDENTITY, fp_cam.global_position)
	q.collision_mask = _world_mask()
	q.exclude = [player.get_rid()]
	var cols := space.collide_shape(q, 8)
	if cols.is_empty():
		return 0.5
	var best := 0.5
	for c in cols:
		best = minf(best, fp_cam.global_position.distance_to(c) - 0.0)
	# also: is the point inside a wall? cast up and see? use ray to nearest: approximate by shape rest info
	var rest := space.get_rest_info(q)
	if not rest.is_empty() and rest.has("point"):
		best = minf(best, fp_cam.global_position.distance_to(rest["point"]))
	return best

func camera_inside_world() -> bool:
	var space := player.get_world_3d().direct_space_state
	var q := PhysicsPointQueryParameters3D.new()
	q.position = fp_cam.global_position
	q.collision_mask = _world_mask()
	q.exclude = [player.get_rid()]
	return not space.intersect_point(q, 4).is_empty()

## Hands vs torso: distance from each hand bone to the torso axis, minus torso radius (negative = inside).
func measure_hand_torso() -> Dictionary:
	var a := _bone_pos("pelvis")
	var b := _bone_pos("neck_01")
	var radius := 0.13 * model.global_transform.basis.get_scale().x
	var out := {}
	for side in ["l", "r"]:
		var h := _bone_pos("hand_" + side)
		var ab := b - a
		var t := clampf((h - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
		out[side] = h.distance_to(a + ab * t) - radius
	return out

func _guard_hands() -> void:
	if not hand_guard or skel == null:
		return
	var a := _bone_pos("pelvis")
	var b := _bone_pos("neck_01")
	var s := model.global_transform.basis.get_scale().x
	var radius := 0.13 * s
	for side in ["l", "r"]:
		for bone in ["hand_" + side, "lowerarm_" + side]:
			var id := skel.find_bone(bone)
			var h := _bone_pos(bone)
			var ab := b - a
			var t := clampf((h - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
			var c := a + ab * t
			var d := h.distance_to(c)
			var need := radius * (1.0 if bone.begins_with("hand") else 0.85)
			if d < need and d > 1e-4:
				var push := (h - c).normalized() * (need - d)
				var parent := skel.get_bone_parent(id)
				var pb := (skel.global_transform.basis * skel.get_bone_global_pose(parent).basis) if parent >= 0 else skel.global_transform.basis
				skel.set_bone_pose_position(id, skel.get_bone_pose_position(id) + pb.inverse() * push)
				skel.force_update_all_bone_transforms()
				stats["hand_pushouts"] += 1

# ------------------------------------------------------------------ edits
func _snapshot() -> Dictionary:
	return edits.duplicate(true)

func _push_undo() -> void:
	undo_stack.append(_snapshot())
	if undo_stack.size() > UNDO_MAX:
		undo_stack.pop_front()
	redo_stack.clear()

func _commit() -> void:
	modifier.edits = edits
	_apply_makeup()
	_refresh_hud()

func _bone_edit(bone: String) -> Dictionary:
	var bones: Dictionary = edits["bones"]
	if not bones.has(bone):
		bones[bone] = {"rot": [0.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	return bones[bone]

const POSES := ["", "ml_relaxed", "ml_open_palm", "ml_wave", "ml_typing", "ml_phone", "ml_fist"]

## Adjust the selected channel by an amount in steps (fractional allowed). record = push undo first.
func adjust(amount: float, record := true) -> void:
	if not _find_model() or parts.is_empty():
		return
	if record:
		_push_undo()
	var p: Dictionary = parts[sel]
	var ch: String = channels()[chan]
	var kind := String(p["kind"])
	if kind == "makeup":
		var mk := _makeup()
		var pid := String(p["id"])
		if ch == "tint":
			mk[pid] = clampf(float(mk.get(pid, 0.0)) + amount * 0.1, 0.0, 1.0)
		else:
			var n := LIP_COLORS.size() if pid == "lips" else CHEEK_COLORS.size()
			mk[pid + "_color"] = posmod(int(mk.get(pid + "_color", 0)) + (1 if amount > 0.0 else -1), n)
			if float(mk.get(pid, 0.0)) <= 0.0:
				mk[pid] = 0.6
		_commit()
		return
	match ch:
		"curl all":
			var h: Dictionary = edits["hands"][p["side"]]
			var c: Array = h["curl"]
			for i in c.size():
				c[i] = clampf(float(c[i]) + amount * 0.1, -1.0, 1.0)
		"curl":
			var t := _finger_trim(p["bone"])
			t["curl"] = clampf(float(t.get("curl", 0.0)) + amount * 0.1, -1.0, 1.0)
		"spread":
			if kind == "hand":
				var h2: Dictionary = edits["hands"][p["side"]]
				h2["spread"] = clampf(float(h2["spread"]) + amount * 0.1, -1.0, 1.0)
			else:
				var t2 := _finger_trim(p["bone"])
				t2["spread"] = clampf(float(t2.get("spread", 0.0)) + amount * 0.1, -1.0, 1.0)
		"thumb curl":
			if kind == "hand":
				var h3: Dictionary = edits["hands"][p["side"]]
				h3["thumb"] = clampf(float(h3["thumb"]) + amount * 0.1, -1.0, 1.0)
			else:
				var t3 := _finger_trim(p["bone"])
				t3["curl"] = clampf(float(t3.get("curl", 0.0)) + amount * 0.1, -1.0, 1.0)
		"learned pose":
			var h4: Dictionary = edits["hands"][p["side"]]
			var i := POSES.find(String(h4.get("pose", "")))
			i = posmod(i + (1 if amount > 0.0 else -1), POSES.size())
			h4["pose"] = POSES[i]
		"scale":
			var be := _bone_edit(p["bone"])
			be["scale"] = clampf(float(be["scale"]) + amount * 0.02, 0.6, 1.5)
		_:
			if ch.begins_with("rotate"):
				var ax := ["X", "Y", "Z"].find(ch.right(1))
				var be2 := _bone_edit(p["bone"])
				var r: Array = be2["rot"]
				r[ax] = clampf(float(r[ax]) + amount * 3.0, -75.0, 75.0)
			elif ch.begins_with("offset"):
				var ax2 := ["X", "Y", "Z"].find(ch.right(1))
				var be3 := _bone_edit(p["bone"])
				var o: Array = be3["off"]
				o[ax2] = clampf(float(o[ax2]) + amount * 0.005, -0.06, 0.06)
	_commit()

func _finger_trim(bone: String) -> Dictionary:
	var f: Dictionary = edits["fingers"]
	if not f.has(bone):
		f[bone] = {"curl": 0.0, "spread": 0.0}
	return f[bone]

func select_part(i: int) -> void:
	if parts.is_empty():
		return
	sel = posmod(i, parts.size())
	chan = 0
	_refresh_hud()

func cycle_part(d: int) -> void:
	select_part(sel + d)

func cycle_channel(d: int) -> void:
	chan = posmod(chan + d, channels().size())
	_refresh_hud()

## Point at a body part: picks the part whose bone is closest to the screen centre ray.
func pick_pointed() -> void:
	if not fp_on or skel == null:
		return
	var o := fp_cam.global_position
	var dir := -fp_cam.global_transform.basis.z
	var best := -1
	var best_d := 0.12
	for i in parts.size():
		var bp := _bone_pos(parts[i]["bone"])
		var v := bp - o
		var t := v.dot(dir)
		if t < 0.05:
			continue
		var d := (v - dir * t).length() / maxf(t, 0.3)   # angular-ish distance
		if d < best_d:
			best_d = d
			best = i
	if best >= 0:
		select_part(best)
		_say("Selected " + String(parts[best]["label"]))

func undo() -> void:
	if undo_stack.is_empty():
		_say("Nothing to undo")
		return
	redo_stack.append(_snapshot())
	edits = undo_stack.pop_back()
	_commit()
	_say("Undo")

func redo() -> void:
	if redo_stack.is_empty():
		_say("Nothing to redo")
		return
	undo_stack.append(_snapshot())
	edits = redo_stack.pop_back()
	_commit()
	_say("Redo")

func reset_edits() -> void:
	_push_undo()
	edits = BodyEditModifier.empty_edits()
	_commit()
	_say("Edits reset")

func save_edits() -> bool:
	var hero := String(model.get("hero")) if model else "jules"
	var f := FileAccess.open(SAVE_FMT % hero, FileAccess.WRITE)
	if f == null:
		_say("Save failed")
		return false
	f.store_string(JSON.stringify({"version": 1, "hero": hero, "edits": edits}, "  "))
	f.close()
	_say("Saved " + SAVE_FMT % hero)
	return true

func load_edits(silent := false) -> bool:
	var hero := String(model.get("hero")) if model else "jules"
	var path := SAVE_FMT % hero
	if not FileAccess.file_exists(path):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (d is Dictionary) or not (d.get("edits") is Dictionary):
		return false
	if not silent:
		_push_undo()
	edits = _sanitize(d["edits"])
	loaded_from_disk = true
	if modifier:
		modifier.edits = edits
	_apply_makeup()
	if not silent:
		_say("Loaded " + path)
	_refresh_hud()
	return true

func _sanitize(e: Dictionary) -> Dictionary:
	var out := BodyEditModifier.empty_edits()
	if e.get("bones") is Dictionary:
		for b in e["bones"]:
			var src: Dictionary = e["bones"][b]
			out["bones"][b] = {"rot": _arr(src.get("rot"), [0.0, 0.0, 0.0]), "scale": float(src.get("scale", 1.0)), "off": _arr(src.get("off"), [0.0, 0.0, 0.0])}
	if e.get("hands") is Dictionary:
		for s in ["l", "r"]:
			if e["hands"].get(s) is Dictionary:
				var h: Dictionary = e["hands"][s]
				out["hands"][s] = {"curl": _arr(h.get("curl"), [0.0, 0.0, 0.0, 0.0]), "spread": float(h.get("spread", 0.0)),
					"thumb": float(h.get("thumb", 0.0)), "pose": String(h.get("pose", "")), "pose_w": float(h.get("pose_w", 1.0))}
	if e.get("fingers") is Dictionary:
		for b in e["fingers"]:
			var t: Dictionary = e["fingers"][b]
			out["fingers"][b] = {"curl": float(t.get("curl", 0.0)), "spread": float(t.get("spread", 0.0))}
	if e.get("makeup") is Dictionary:
		var mk: Dictionary = e["makeup"]
		out["makeup"] = {"lips": clampf(float(mk.get("lips", 0.0)), 0.0, 1.0), "lips_color": int(mk.get("lips_color", 0)),
			"cheeks": clampf(float(mk.get("cheeks", 0.0)), 0.0, 1.0), "cheeks_color": int(mk.get("cheeks_color", 0))}
	return out

static func _arr(v, def: Array) -> Array:
	if not (v is Array) or (v as Array).size() != def.size():
		return def.duplicate()
	var out := []
	for x in v:
		out.append(float(x))
	return out

func _say(s: String) -> void:
	_msg = s
	_msg_t = 2.5
	_refresh_hud()

# ------------------------------------------------------------------ input
func _input(event: InputEvent) -> void:
	# remember which device drives movement
	if event is InputEventKey and event.pressed and (event as InputEventKey).physical_keycode in [KEY_W, KEY_A, KEY_S, KEY_D]:
		move_device = "kbm"
	elif event is InputEventJoypadMotion and absf((event as InputEventJoypadMotion).axis_value) > 0.5 \
			and (event as InputEventJoypadMotion).axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		move_device = "pad"
	elif event is InputEventJoypadButton and event.pressed:
		move_device = "pad"
	elif event is InputEventScreenTouch:
		move_device = "touch"
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).physical_keycode
		if k == KEY_NONE:
			k = (event as InputEventKey).keycode
		if k == FP_KEY and not owned_elsewhere():
			if oob_on:
				set_mode("vr_player")
			else:
				set_fp(not fp_on)
			get_viewport().set_input_as_handled()
		elif k == OOB_KEY and not owned_elsewhere():
			set_oob(not oob_on)
			get_viewport().set_input_as_handled()
		elif k == MIRROR_KEY and not owned_elsewhere():
			set_mirror(not mirror_on)
			get_viewport().set_input_as_handled()
		elif k == EDIT_KEY and not owned_elsewhere():
			set_edit(not edit_on)
			get_viewport().set_input_as_handled()
		elif edit_on and (fp_on or oob_on) and second_device == "pad" and Input.get_connected_joypads().is_empty() and k in [KEY_COMMA, KEY_PERIOD, KEY_SLASH, KEY_SEMICOLON, KEY_APOSTROPHE, KEY_BACKSPACE]:
			# keyboard fallback for editing when no gamepad is connected (never movement keys)
			match k:
				KEY_COMMA: cycle_part(-1)
				KEY_PERIOD: cycle_part(1)
				KEY_SEMICOLON: adjust(-1.0)
				KEY_APOSTROPHE: adjust(1.0)
				KEY_SLASH: cycle_channel(1)
				KEY_BACKSPACE: undo()
			get_viewport().set_input_as_handled()
	if oob_on and event is InputEventMouseMotion:
		var mo := event as InputEventMouseMotion
		if not (edit_on and second_device == "mouse"):
			if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
				oob_yaw -= mo.relative.x * 0.005
				oob_pitch = clampf(oob_pitch - mo.relative.y * 0.004, -1.5, 1.5)
		return
	if not fp_on:
		return
	if event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if edit_on and second_device == "mouse":
			_mouse_accum += mm.relative
			get_viewport().set_input_as_handled()
		elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
			player.yaw -= mm.relative.x * 0.005
			fp_pitch = clampf(fp_pitch - mm.relative.y * 0.004, down_limit(), PITCH_UP)
	elif event is InputEventMouseButton and edit_on and second_device == "mouse" and event.pressed:
		var mb := event as InputEventMouseButton
		match mb.button_index:
			MOUSE_BUTTON_WHEEL_UP: cycle_part(-1)
			MOUSE_BUTTON_WHEEL_DOWN: cycle_part(1)
			MOUSE_BUTTON_LEFT: adjust(1.0)
			MOUSE_BUTTON_RIGHT: adjust(-1.0)
			MOUSE_BUTTON_MIDDLE: cycle_channel(1)
			MOUSE_BUTTON_XBUTTON1: undo()
			MOUSE_BUTTON_XBUTTON2: redo()
		get_viewport().set_input_as_handled()

func _update_second_device() -> void:
	var touch = main.get("touch") if main else null
	if move_device == "touch" or (touch != null and bool(touch.get("active"))):
		second_device = "touch"
	elif move_device == "pad":
		second_device = "mouse"
	else:
		second_device = "pad"

func _btn_once(dev: int, b: int) -> bool:
	var now := Input.is_joy_button_pressed(dev, b)
	var key := "%d:%d" % [dev, b]
	var was: bool = _prev_btn.get(key, false)
	_prev_btn[key] = now
	return now and not was

func _pad_edit(delta: float) -> void:
	var pads := Input.get_connected_joypads()
	if pads.is_empty():
		return
	var dev: int = pads[0]
	if _btn_once(dev, JOY_BUTTON_RIGHT_SHOULDER):
		cycle_part(1)
	if _btn_once(dev, JOY_BUTTON_LEFT_SHOULDER):
		cycle_part(-1)
	if _btn_once(dev, JOY_BUTTON_RIGHT_STICK):
		cycle_channel(1)
	if _btn_once(dev, JOY_BUTTON_LEFT_STICK):
		pick_pointed()
	if _btn_once(dev, JOY_BUTTON_X):
		undo()
	if _btn_once(dev, JOY_BUTTON_Y):
		redo()
	if _btn_once(dev, JOY_BUTTON_B):
		reset_edits()
	if _btn_once(dev, JOY_BUTTON_BACK):
		save_edits()
	if _btn_once(dev, JOY_BUTTON_DPAD_UP):
		load_edits()
	var ax := Input.get_joy_axis(dev, JOY_AXIS_RIGHT_X)
	var ay := Input.get_joy_axis(dev, JOY_AXIS_RIGHT_Y)
	var v := ax if absf(ax) > absf(ay) else -ay
	if absf(v) > 0.3:
		_repeat_t -= delta
		if _repeat_t <= 0.0:
			adjust(signf(v) * clampf(absf(v), 0.3, 1.0) * 1.0)
			_repeat_t = 0.12
	else:
		_repeat_t = 0.0
	var dx := Input.get_joy_axis(dev, JOY_AXIS_LEFT_X)
	var dy := Input.get_joy_axis(dev, JOY_AXIS_LEFT_Y)
	if absf(dx) > 0.6 or absf(dy) > 0.6:
		_adjust_held -= delta
		if _adjust_held <= 0.0:
			if absf(dx) > absf(dy):
				cycle_part(1 if dx > 0 else -1)
			else:
				cycle_channel(1 if dy > 0 else -1)
			_adjust_held = 0.25
	else:
		_adjust_held = 0.0

func _mouse_edit(delta: float) -> void:
	if _mouse_accum.length() > 0.0:
		var v := _mouse_accum.x - _mouse_accum.y
		if absf(v) > 12.0:
			adjust(v / 40.0, true)
			_mouse_accum = Vector2.ZERO

func _pad_fp_consumed() -> bool:
	return edit_on and second_device == "pad" and not Input.get_connected_joypads().is_empty()

# ------------------------------------------------------------------ frame
func _physics_process(delta: float) -> void:
	if not _find_model():
		return
	_ai_avoid_tick(delta)
	if fp_on:
		_guard_hands()
		stats["frames"] += 1

func _process(delta: float) -> void:
	if not _find_model():
		return
	_update_second_device()
	if fp_on and owned_elsewhere():
		set_fp(false)
	_pad_capture(edit_on and second_device == "pad" and not Input.get_connected_joypads().is_empty())
	_oob_freeze_body(oob_on)
	_oob_tick(delta)
	if edit_on and oob_on:
		if second_device == "pad":
			_pad_edit(delta)
		elif second_device == "mouse":
			_mouse_edit(delta)
	if mirror_on:
		_aim_mirror()
	if fp_on and xr_active:
		_xr_align()
		_xr_edit(delta)
	if fp_on:
		# gamepad look in first person when the gamepad moves and the mouse edits
		var pads := Input.get_connected_joypads()
		if not pads.is_empty() and not (edit_on and second_device == "pad"):
			var rx := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_X)
			var ry := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_Y)
			if absf(rx) > 0.2:
				player.yaw -= rx * 2.2 * delta
			if absf(ry) > 0.2:
				fp_pitch = clampf(fp_pitch - ry * 1.5 * delta, down_limit(), PITCH_UP)
		# keep the real model visible even when the third-person arm would hide it
		if not model.visible and not bool(player.get("_model_hidden_by_other")):
			model.visible = true
		var py := Input.get_axis("cam_down", "cam_up")
		var look_blocked := edit_on and second_device == "mouse"
		if not look_blocked:
			fp_pitch = clampf(fp_pitch + py * 1.5 * delta, down_limit(), PITCH_UP)
		fp_pitch = clampf(fp_pitch, down_limit(), PITCH_UP)
		player.pitch = clampf(fp_pitch, -1.2, 0.25)
		if not xr_active:
			_place_camera()
		if camera_inside_world():
			stats["cam_world_hits"] += 1
		if edit_on:
			if second_device == "pad":
				_pad_edit(delta)
			elif second_device == "mouse":
				_mouse_edit(delta)
	_msg_t -= delta
	if hud:
		hud.visible = fp_on or oob_on or mirror_on
		if hud.visible:
			_refresh_hud()
	if touch_layer:
		touch_layer.visible = edit_on and (fp_on or oob_on)

# ------------------------------------------------------------------ HUD + touch
func _build_hud() -> void:
	hud = CanvasLayer.new()
	hud.layer = 20
	hud.visible = false
	add_child(hud)
	var panel := PanelContainer.new()
	panel.position = Vector2(16, 150)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.04, 0.1, 0.72)
	sb.set_corner_radius_all(8)
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	panel.add_theme_stylebox_override("panel", sb)
	hud.add_child(panel)
	hud_panel = panel
	hud_label = Label.new()
	hud_label.add_theme_font_size_override("font_size", 15)
	hud_label.add_theme_color_override("font_color", Color(0.92, 0.96, 1.0))
	hud_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(hud_label)
	_build_touch()

func _build_touch() -> void:
	touch_layer = CanvasLayer.new()
	touch_layer.layer = 21
	touch_layer.visible = false
	add_child(touch_layer)
	var defs := [
		["prev", "< Part", func(): cycle_part(-1)], ["next", "Part >", func(): cycle_part(1)],
		["chan", "Channel", func(): cycle_channel(1)], ["pick", "Pick", func(): pick_pointed()],
		["minus", "-", func(): adjust(-1.0)], ["plus", "+", func(): adjust(1.0)],
		["undo", "Undo", func(): undo()], ["redo", "Redo", func(): redo()],
		["reset", "Reset", func(): reset_edits()], ["save", "Save", func(): save_edits()],
		["load", "Load", func(): load_edits()],
	]
	var x := 16.0
	for d in defs:
		var b := Button.new()
		b.text = d[1]
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(74, 48)
		b.clip_text = true
		b.add_theme_font_size_override("font_size", 11)
		for st in ["normal", "hover", "pressed", "focus", "disabled"]:
			var base := b.get_theme_stylebox(st)
			if base:
				var sbx := base.duplicate() as StyleBox
				sbx.content_margin_left = 2
				sbx.content_margin_right = 2
				b.add_theme_stylebox_override(st, sbx)
		b.pressed.connect(d[2])
		touch_layer.add_child(b)
		touch_buttons.append(b)
	_layout_touch()
	get_viewport().size_changed.connect(_layout_touch)

var _layout_pending := false

## Lay the touch grid out again once the HUD panel has taken its new size (text changes resize it a frame later).
func _layout_touch_soon() -> void:
	if _layout_pending:
		return
	_layout_pending = true
	_layout_touch_deferred.call_deferred()

func _layout_touch_deferred() -> void:
	_layout_pending = false
	_layout_touch()

func _layout_touch() -> void:
	if touch_buttons.is_empty():
		return
	var vs := get_viewport().get_visible_rect().size
	var n := touch_buttons.size()
	var cols := 2
	# narrow columns (small font) so the right column stays left of the raised left forearm, which reaches
	# x ~116 near the bottom of the frame in the mirror / VR creative views
	var w := 48.0
	var gap := 5.0
	# bottom-left 2-column grid, fully BELOW the HUD text panel (the panel grows with its lines, and a status
	# message adds more), clear of the body (centre of frame) and the bottom-centre sleep / interact prompt
	var rows := int(ceil(float(n) / float(cols)))
	var x0 := 8.0
	var top := 150.0
	if hud_panel and is_instance_valid(hud_panel):
		top = hud_panel.position.y + maxf(hud_panel.size.y, hud_panel.get_combined_minimum_size().y)
	var y0 := top + 10.0
	var bottom := vs.y - 12.0
	var h := 40.0
	if y0 + rows * h + (rows - 1) * gap > bottom:
		gap = 3.0
		h = clampf((bottom - y0 - (rows - 1) * gap) / float(rows), 24.0, 40.0)
	for i in n:
		var b: Button = touch_buttons[i]
		var col := i % cols
		var row := int(i / cols)
		b.custom_minimum_size = Vector2(w, h)
		b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		b.position = Vector2(x0 + col * (w + gap), y0 + row * (h + gap))
		b.size = Vector2(w, h)

func value_text() -> String:
	if parts.is_empty():
		return ""
	var p: Dictionary = parts[sel]
	if String(p["kind"]) == "makeup":
		var mk := _makeup()
		var pid := String(p["id"])
		return "tint %.2f · colour %d" % [float(mk.get(pid, 0.0)), int(mk.get(pid + "_color", 0)) + 1]
	var ch: String = channels()[chan]
	var kind := String(p["kind"])
	match ch:
		"curl all":
			return str((edits["hands"][p["side"]]["curl"] as Array).map(func(v): return snappedf(float(v), 0.01)))
		"curl", "spread":
			if ch == "spread" and kind == "hand":
				return "%.2f" % float(edits["hands"][p["side"]]["spread"])
			var t: Dictionary = edits["fingers"].get(p["bone"], {})
			if kind == "hand":
				return "%.2f" % float(edits["hands"][p["side"]]["curl"][0])
			return "%.2f" % float(t.get(ch, 0.0))
		"thumb curl":
			if kind == "hand":
				return "%.2f" % float(edits["hands"][p["side"]]["thumb"])
			return "%.2f" % float((edits["fingers"].get(p["bone"], {}) as Dictionary).get("curl", 0.0))
		"learned pose":
			var pn := String(edits["hands"][p["side"]].get("pose", ""))
			return pn if pn != "" else "(animation)"
		"scale":
			return "%.2f" % float((edits["bones"].get(p["bone"], {}) as Dictionary).get("scale", 1.0))
	var be: Dictionary = edits["bones"].get(p["bone"], {})
	if ch.begins_with("rotate"):
		return "%.1f deg" % float((be.get("rot", [0, 0, 0]) as Array)[["X", "Y", "Z"].find(ch.right(1))])
	if ch.begins_with("offset"):
		return "%.3f m" % float((be.get("off", [0, 0, 0]) as Array)[["X", "Y", "Z"].find(ch.right(1))])
	return ""

func _refresh_hud() -> void:
	if hud_label == null or parts.is_empty():
		return
	var lines := []
	if oob_on:
		lines.append("OUT OF BODY  ·  fly around  [F4] return · [I] VR player" + ("   ·   SELF EDIT" if edit_on else "   ·   [F3] self edit"))
		lines.append("WASD fly · PgUp/PgDn up/down · mouse look (hold right mouse)")
	elif fp_on:
		lines.append("VR PLAYER (full dive)  [I] exit" + ("   ·   SELF EDIT / CREATIVE" if edit_on else "   ·   [F3] self edit"))
	else:
		lines.append("MIRROR" + ("   ·   SELF EDIT" if edit_on else ""))
	lines.append("[F4] out of body · [F6] mirror " + ("on" if mirror_on else "off"))
	if edit_on:
		var dev: String = {"pad": "gamepad", "mouse": "mouse", "touch": "touch"}[second_device]
		lines.append("Editing with: %s   (moving with: %s)" % [dev, {"kbm": "keyboard", "pad": "gamepad", "touch": "touch"}[move_device]])
		lines.append("Part %d/%d: %s" % [sel + 1, parts.size(), parts[sel]["label"]])
		var chs := channels()
		var cs := []
		for i in chs.size():
			cs.append(("[%s]" % chs[i]) if i == chan else String(chs[i]))
		lines.append("Channel: " + "  ".join(cs))
		lines.append("Value: " + value_text())
		match second_device:
			"pad":
				lines.append("Pad: LB/RB part · left stick part/channel · R3 channel · L3 pick · right stick adjust")
				lines.append("X undo · Y redo · B reset · Back save · D-pad up load")
			"mouse":
				lines.append("Mouse: wheel part · middle channel · move adjust · left + / right - · side buttons undo/redo")
			"touch":
				lines.append("Touch: buttons below")
		if second_device == "pad" and Input.get_connected_joypads().is_empty():
			lines.append("No gamepad: , . part · / channel · ; ' adjust · Backspace undo")
		lines.append("Undo %d · Redo %d" % [undo_stack.size(), redo_stack.size()])
	if _msg_t > 0.0:
		lines.append(_msg)
	hud_label.text = "\n".join(lines)
	_layout_touch_soon()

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
		"mode": set_mode(String(req.get("mode", "third_person")))
		"out_of_body": set_oob(bool(req.get("on", true)))
		"mirror": set_mirror(bool(req.get("on", true)))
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
		var away := (bp - pt)
		if away.length() < 1e-4 and rest.has("normal"):
			away = rest["normal"]
		if away.normalized().y > 0.7:
			continue   # the floor / ground under the feet is not an obstacle
		out[bone] = {"dist": snappedf(bp.distance_to(pt), 0.001), "point": _v3(pt), "away": _v3(away.normalized())}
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
		var parent_bone: String = bone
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
				var arm: String = "upperarm_" + side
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

# ================================================================== self-model views (Dec 20, [t150u]/[t151u])
# Out-of-body (F4): a headless free-flying viewpoint for gameplay and editing; the body keeps its behaviour.
# Mirror (F6): a real-time mirror view framed on the face and upper body (makeup / living moments).
# VR player / full dive (I): first-person embodied play with the creative self-edit tools (F3).
const OOB_KEY := KEY_F4
const MIRROR_KEY := KEY_F6
var oob_on := false
var oob_cam: Camera3D
var oob_pos := Vector3.ZERO
var oob_yaw := 0.0
var oob_pitch := 0.0
var _oob_return_fp := false
var _oob_before_cam: Camera3D
var mirror_on := false
var mirror_vp: SubViewport
var mirror_cam: Camera3D
var mirror_panel: Control
var mirror_rect: TextureRect
var mirror_frame_rect: ColorRect
var mirror_updates := 0
var mirror_head_scale_at_update := 1.0
var _mirror_pending := false
var _makeup_mats := {}      # "lips"/"cheeks" -> duplicated StandardMaterial3D
var _makeup_base := {}      # original albedo colours

func mode_name() -> String:
	if oob_on:
		return "out_of_body"
	if fp_on:
		return "vr_player"
	return "third_person"

## Switch the self-model view: "third_person", "vr_player", "out_of_body". Mirror is an overlay toggle.
func set_mode(mode: String) -> void:
	if not _find_model():
		return
	match mode:
		"out_of_body":
			set_oob(true)
		"vr_player":
			if oob_on:
				set_oob(false)
				if not fp_on:
					set_fp(true)
			else:
				set_fp(true)
		"third_person":
			if oob_on:
				_oob_return_fp = false
				set_oob(false)
			set_fp(false)
		"mirror":
			set_mirror(true)

func set_oob(on: bool) -> void:
	if not _find_model() or on == oob_on:
		return
	if oob_cam == null:
		oob_cam = Camera3D.new()
		oob_cam.name = "OutOfBodyCamera"
		oob_cam.near = 0.05
		oob_cam.fov = 70.0
		oob_cam.top_level = true
		add_child(oob_cam)
	oob_on = on
	if on:
		_oob_return_fp = fp_on
		if fp_on:
			if edit_on:
				pass   # keep editing while floating outside
			fp_on = false
			fp_cam.current = false
			if xr_cam:
				xr_cam.current = false
			_set_head_layer(false)
			_post_draw()
			_oob_before_cam = _third_cam
		else:
			_oob_before_cam = get_viewport().get_camera_3d()
		# start behind and above the body, looking at it
		var fwd := _look_forward()
		var chest := _bone_pos("spine_03")
		oob_pos = chest - fwd * 2.6 + Vector3.UP * 0.9
		var d := (chest - oob_pos).normalized()
		oob_yaw = atan2(-d.x, -d.z)
		oob_pitch = asin(clampf(d.y, -1.0, 1.0))
		_place_oob()
		oob_cam.current = true
		if not model.visible:
			model.visible = true
		_say("Out of body: WASD fly · PgUp/PgDn up/down · mouse look · [F4] return")
	else:
		oob_cam.current = false
		if _oob_return_fp:
			_oob_return_fp = false
			fp_on = true
			_set_head_layer(true)
			fp_cam.current = true
			if xr_active and xr_cam:
				fp_cam.current = false
				xr_cam.current = true
		elif _oob_before_cam and is_instance_valid(_oob_before_cam):
			_oob_before_cam.current = true
		elif player.camera:
			player.camera.current = true
	if hud:
		hud.visible = fp_on or oob_on or mirror_on
	_refresh_hud()

func _look_forward() -> Vector3:
	# horizontal direction the player looks (third-person camera look / movement direction)
	var b := Basis.from_euler(Vector3(0.0, player.yaw, 0.0))
	return -b.z

func _place_oob() -> void:
	var basis := Basis.from_euler(Vector3(oob_pitch, oob_yaw, 0.0))
	oob_cam.global_transform = Transform3D(basis, oob_pos)

func _oob_tick(delta: float) -> void:
	if not oob_on:
		return
	if owned_elsewhere():
		set_oob(false)
		return
	if not model.visible and not bool(player.get("_model_hidden_by_other")):
		model.visible = true
	var basis := Basis.from_euler(Vector3(oob_pitch, oob_yaw, 0.0))
	var mv := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var v := basis.x * mv.x - basis.z * -mv.y
	if Input.is_physical_key_pressed(KEY_PAGEUP):
		v += Vector3.UP
	if Input.is_physical_key_pressed(KEY_PAGEDOWN):
		v -= Vector3.UP
	var pads := Input.get_connected_joypads()
	if not pads.is_empty():
		var rx := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_X)
		var ry := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_Y)
		if absf(rx) > 0.2:
			oob_yaw -= rx * 2.0 * delta
		if absf(ry) > 0.2:
			oob_pitch = clampf(oob_pitch - ry * 1.6 * delta, -1.5, 1.5)
	var speed := 4.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 2.2
	var want := oob_pos + v.limit_length(1.0) * speed * delta
	if want != oob_pos:
		var hit := _sphere_cast(oob_pos, want, 0.2)
		oob_pos = oob_pos.lerp(want, float(hit["safe"]))
	_place_oob()

## While out of body the movement keys fly the camera, so the body is frozen in place (it keeps animating).
func _oob_freeze_body(on: bool) -> void:
	if player == null:
		return
	if on:
		if not _oob_froze:
			_oob_prev_frozen = player.frozen
			_oob_froze = true
		player.frozen = true
	elif _oob_froze:
		player.frozen = _oob_prev_frozen
		_oob_froze = false
var _oob_froze := false
var _oob_prev_frozen := false

# ------------------------------------------------------------------ mirror
func set_mirror(on: bool) -> void:
	if not _find_model() or on == mirror_on:
		return
	mirror_on = on
	if on and mirror_vp == null:
		_build_mirror()
	if mirror_panel:
		mirror_panel.visible = on
	if hud:
		hud.visible = fp_on or oob_on or mirror_on
	_refresh_hud()

func _build_mirror() -> void:
	mirror_vp = SubViewport.new()
	mirror_vp.name = "MirrorViewport"
	mirror_vp.size = Vector2i(480, 600)
	mirror_vp.own_world_3d = false
	mirror_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	mirror_vp.msaa_3d = Viewport.MSAA_DISABLED
	add_child(mirror_vp)
	mirror_vp.world_3d = get_viewport().world_3d
	mirror_cam = Camera3D.new()
	mirror_cam.name = "MirrorCamera"
	mirror_cam.near = 0.03
	mirror_cam.fov = 32.0
	mirror_vp.add_child(mirror_cam)
	mirror_cam.current = true
	var layer := CanvasLayer.new()
	layer.layer = 19
	add_child(layer)
	mirror_panel = Control.new()
	mirror_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.visible = false
	layer.add_child(mirror_panel)
	mirror_frame_rect = ColorRect.new()
	mirror_frame_rect.color = Color(0.55, 0.42, 0.25)
	mirror_frame_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(mirror_frame_rect)
	mirror_rect = TextureRect.new()
	mirror_rect.texture = mirror_vp.get_texture()
	mirror_rect.flip_h = true          # a mirror image is flipped left-right
	mirror_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mirror_rect.stretch_mode = TextureRect.STRETCH_SCALE
	mirror_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(mirror_rect)
	var lab := Label.new()
	lab.name = "MirrorLabel"
	lab.text = "MIRROR  ·  live  ·  [F6] close"
	lab.add_theme_font_size_override("font_size", 14)
	lab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(lab)
	_layout_mirror()
	get_viewport().size_changed.connect(_layout_mirror)

func _layout_mirror() -> void:
	if mirror_panel == null:
		return
	var vs := get_viewport().get_visible_rect().size
	var top := 96.0 if edit_on else 24.0          # below the FREE TIME panel while editing
	var h := minf(vs.y * 0.78, vs.y - 80.0 - top)    # leave the bottom sleep prompt; touch edit is on the left now
	var w := h * 0.8
	var x := vs.x - w - 24.0
	var y := top
	mirror_frame_rect.position = Vector2(x - 8, y - 8)
	mirror_frame_rect.size = Vector2(w + 16, h + 16)
	mirror_rect.position = Vector2(x, y)
	mirror_rect.size = Vector2(w, h)
	var lab := mirror_panel.get_node_or_null("MirrorLabel") as Label
	if lab:
		lab.position = Vector2(x + 8, y + h - 26)

## Put the mirror camera in front of the face, looking back at the head and upper body.
func _aim_mirror() -> void:
	if mirror_cam == null or skel == null:
		return
	var head := _bone_pos("head")
	var fwd := model.global_transform.basis.z.normalized()
	fwd.y = 0.0
	fwd = fwd.normalized()
	var target := head + Vector3.UP * -0.12
	var pos := target + fwd * 1.35 + Vector3.UP * 0.02
	# if a wall is between the mirror and the face, come closer
	var hit := _ray(target, pos)
	if not hit.is_empty():
		pos = target + (hit["position"] as Vector3 - target) * 0.85
	mirror_cam.global_transform = Transform3D(Basis.looking_at(target - pos, Vector3.UP), pos)

# ------------------------------------------------------------------ makeup (material tints only, no shape keys)
const LIP_COLORS := [Color(0.72, 0.16, 0.22), Color(0.55, 0.08, 0.12), Color(0.85, 0.38, 0.42), Color(0.42, 0.12, 0.28), Color(0.9, 0.45, 0.25)]
const CHEEK_COLORS := [Color(0.9, 0.45, 0.45), Color(0.95, 0.6, 0.5), Color(0.8, 0.4, 0.5), Color(0.7, 0.35, 0.3)]

func _makeup() -> Dictionary:
	if not (edits.get("makeup") is Dictionary):
		edits["makeup"] = {"lips": 0.0, "lips_color": 0, "cheeks": 0.0, "cheeks_color": 0}
	return edits["makeup"]

func _find_makeup_mats() -> void:
	if not _makeup_mats.is_empty() or skel == null:
		return
	var body := skel.find_child("Jules_Body", true, false) as MeshInstance3D
	if body == null:
		body = skel.find_child("*Body", true, false) as MeshInstance3D
	if body:
		for si in body.mesh.get_surface_count():
			var mat := body.get_active_material(si)
			if mat is StandardMaterial3D and String(mat.resource_name).contains("Face"):
				var dup: StandardMaterial3D = (mat as StandardMaterial3D).duplicate()
				body.set_surface_override_material(si, dup)
				_makeup_mats["cheeks"] = dup
				_makeup_base["cheeks"] = dup.albedo_color
	var mouth := skel.find_child("*Mouth", true, false) as MeshInstance3D
	if mouth and mouth.mesh:
		var mm := mouth.get_active_material(0)
		if mm is StandardMaterial3D:
			var d2: StandardMaterial3D = (mm as StandardMaterial3D).duplicate()
			mouth.set_surface_override_material(0, d2)
			_makeup_mats["lips"] = d2
			_makeup_base["lips"] = d2.albedo_color

func _apply_makeup() -> void:
	_find_makeup_mats()
	var mk := _makeup()
	if _makeup_mats.has("lips"):
		var a := clampf(float(mk.get("lips", 0.0)), 0.0, 1.0)
		var c: Color = LIP_COLORS[posmod(int(mk.get("lips_color", 0)), LIP_COLORS.size())]
		var base: Color = _makeup_base["lips"]
		(_makeup_mats["lips"] as StandardMaterial3D).albedo_color = base.lerp(Color(c.r, c.g, c.b, base.a), a * 0.85)
	if _makeup_mats.has("cheeks"):
		# the face material covers the whole face; a light tint reads as blush / foundation tone
		var a2 := clampf(float(mk.get("cheeks", 0.0)), 0.0, 1.0)
		var c2: Color = CHEEK_COLORS[posmod(int(mk.get("cheeks_color", 0)), CHEEK_COLORS.size())]
		var base2: Color = _makeup_base["cheeks"]
		(_makeup_mats["cheeks"] as StandardMaterial3D).albedo_color = base2.lerp(Color(c2.r, c2.g, c2.b, base2.a), a2 * 0.35)
