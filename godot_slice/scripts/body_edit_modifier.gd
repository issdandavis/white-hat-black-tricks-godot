class_name BodyEditModifier
extends SkeletonModifier3D
## Dec 20 first-person self edit: applies the player's body-part edits on top of whatever the
## AnimationPlayer and the code poses left on the skeleton, every frame, so edits stay live while the
## character moves and animates. Runs after MeterPose (added later in the skeleton's child order).
##
## edits (plain JSON-able dictionary):
##   "bones":   {bone: {"rot": [x, y, z] degrees in skeleton space, "scale": float, "off": [x, y, z] metres in skeleton space}}
##   "hands":   {"l"/"r": {"curl": [index, middle, ring, pinky] each -1..1 (0 = animation, +1 = learned fist),
##                         "spread": -1..1, "thumb": -1..1, "pose": "" or a learned pose name, "pose_w": 0..1}}
##   "fingers": {finger_bone: {"curl": -1..1, "spread": -1..1}}   (per-finger trims)

const FINGERS := ["index", "middle", "ring", "pinky"]
const HEAD_HIDE_SCALE := 0.001

var edits := {}
var hide_head := false
var hand_model: HandJointModel
var _cache := {}            # key -> {bone: Quaternion}
var _ids := {}
var hero := "jules"
var ai_offsets := {}          # avoidance layer from the self-model controller: bone -> {"rot": [x,y,z] deg, "off": [x,y,z] m}
var ai_curl := {}             # avoidance layer: "l"/"r" -> extra finger curl 0..1

static func empty_edits() -> Dictionary:
	return {"bones": {}, "hands": {"l": default_hand(), "r": default_hand()}, "fingers": {}}

static func default_hand() -> Dictionary:
	return {"curl": [0.0, 0.0, 0.0, 0.0], "spread": 0.0, "thumb": 0.0, "pose": "", "pose_w": 1.0}

func setup(s_hero: String) -> void:
	hero = s_hero
	if edits.is_empty():
		edits = empty_edits()

func _id(sk: Skeleton3D, bone: String) -> int:
	if not _ids.has(bone):
		_ids[bone] = sk.find_bone(bone)
	return _ids[bone]

func _controls(hand: Dictionary, finger_trim: Dictionary, side: String) -> Dictionary:
	var c := HandJointModel.named_controls("relaxed")
	var curl: Array = hand.get("curl", [0.0, 0.0, 0.0, 0.0])
	for i in 4:
		var f: String = FINGERS[i]
		var v := float(curl[i]) if i < curl.size() else 0.0
		var trim: Dictionary = finger_trim.get("%s_01_%s" % [f, side], {})
		v = clampf(v + float(trim.get("curl", 0.0)), -1.0, 1.0)
		var base := float(c.get(f + "_curl", 0.3))
		c[f + "_curl"] = lerpf(base, 1.0, v) if v >= 0.0 else lerpf(base, 0.0, -v)
		var sp := clampf(float(hand.get("spread", 0.0)) + float(trim.get("spread", 0.0)), -1.0, 1.0)
		c[f + "_spread"] = float(c.get(f + "_spread", 0.0)) + sp * 14.0
	var th := clampf(float(hand.get("thumb", 0.0)), -1.0, 1.0)
	var ttrim: Dictionary = finger_trim.get("thumb_01_" + side, {})
	th = clampf(th + float(ttrim.get("curl", 0.0)), -1.0, 1.0)
	for k in ["thumb_mcp_flex", "thumb_ip_flex"]:
		var b := float(c.get(k, 18.0))
		c[k] = lerpf(b, 55.0, th) if th >= 0.0 else lerpf(b, 2.0, -th)
	return c

static func hand_changed(hand: Dictionary, finger_trim: Dictionary, side: String) -> bool:
	if String(hand.get("pose", "")) != "":
		return true
	for v in hand.get("curl", []):
		if absf(float(v)) > 0.001:
			return true
	if absf(float(hand.get("spread", 0.0))) > 0.001 or absf(float(hand.get("thumb", 0.0))) > 0.001:
		return true
	for k in finger_trim:
		if String(k).ends_with("_" + side):
			var t: Dictionary = finger_trim[k]
			if absf(float(t.get("curl", 0.0))) > 0.001 or absf(float(t.get("spread", 0.0))) > 0.001:
				return true
	return false

func _target(side: String, hand: Dictionary, trim: Dictionary) -> Dictionary:
	var key := side + JSON.stringify(_controls(hand, trim, side))
	if not _cache.has(key):
		if hand_model == null or not hand_model.ready_rig:
			return {}
		_cache[key] = hand_model.rig_pose(HandJointModel.decode(_controls(hand, trim, side)))
	return _cache[key]

func _blend_to(sk: Skeleton3D, bone: String, q: Quaternion, w: float) -> void:
	var id := _id(sk, bone)
	if id < 0:
		return
	sk.set_bone_pose_rotation(id, sk.get_bone_pose_rotation(id).slerp(q, clampf(w, 0.0, 1.0)))

func _turn_skel(sk: Skeleton3D, id: int, axis: Vector3, angle: float) -> void:
	if absf(angle) < 0.00001:
		return
	var g := sk.get_bone_global_pose(id)
	var parent := sk.get_bone_parent(id)
	var pg := sk.get_bone_global_pose(parent) if parent >= 0 else Transform3D.IDENTITY
	var ng := Basis(axis, angle) * g.basis
	sk.set_bone_pose_rotation(id, (pg.basis.inverse() * ng).orthonormalized().get_rotation_quaternion())

func _process_modification() -> void:
	var sk := get_skeleton()
	if sk == null:
		return
	var hands: Dictionary = edits.get("hands", {})
	var trim: Dictionary = edits.get("fingers", {})
	for side in ["l", "r"]:
		var hand: Dictionary = hands.get(side, default_hand())
		if not hand_changed(hand, trim, side):
			continue
		var pose_name := String(hand.get("pose", ""))
		if pose_name != "":
			var lp := _named(pose_name)
			# learned presets are blended in by weight; curl/spread trims still add on top below
			for b in lp:
				if String(b).ends_with("_" + side):
					_blend_to(sk, b, lp[b], float(hand.get("pose_w", 1.0)))
		var neutral := true
		for v in hand.get("curl", []):
			neutral = neutral and absf(float(v)) <= 0.001
		neutral = neutral and absf(float(hand.get("spread", 0.0))) <= 0.001 and absf(float(hand.get("thumb", 0.0))) <= 0.001
		for k in trim:
			if String(k).ends_with("_" + side):
				var t: Dictionary = trim[k]
				neutral = neutral and absf(float(t.get("curl", 0.0))) <= 0.001 and absf(float(t.get("spread", 0.0))) <= 0.001
		if neutral:
			continue
		var tgt := _target(side, hand, trim)
		if tgt.is_empty():
			continue
		# weight: how far the strongest control is from neutral (so small edits blend gently from the animation)
		var w := 0.0
		for v in hand.get("curl", []):
			w = maxf(w, absf(float(v)))
		w = maxf(w, maxf(absf(float(hand.get("spread", 0.0))), absf(float(hand.get("thumb", 0.0)))))
		for k in trim:
			if String(k).ends_with("_" + side):
				w = maxf(w, maxf(absf(float((trim[k] as Dictionary).get("curl", 0.0))), absf(float((trim[k] as Dictionary).get("spread", 0.0)))))
		w = clampf(w * 1.6, 0.0, 1.0)
		for b in tgt:
			if String(b).ends_with("_" + side):
				_blend_to(sk, b, tgt[b], w)
	for side in ["l", "r"]:
		var ac := float(ai_curl.get(side, 0.0))
		if ac > 0.001 and hand_model != null and hand_model.ready_rig:
			var ah := default_hand()
			ah["curl"] = [ac, ac, ac, ac]
			var at := _target(side, ah, {})
			for b in at:
				if String(b).ends_with("_" + side):
					_blend_to(sk, b, at[b], clampf(ac * 1.6, 0.0, 1.0))
	var bones: Dictionary = (edits.get("bones", {}) as Dictionary).duplicate(true)
	for bone in ai_offsets:
		var ao: Dictionary = ai_offsets[bone]
		if not bones.has(bone):
			bones[bone] = {"rot": [0.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
		var be: Dictionary = bones[bone]
		for k in 3:
			be["rot"][k] = float(be["rot"][k]) + float(ao.get("rot", [0, 0, 0])[k])
			be["off"][k] = float(be["off"][k]) + float(ao.get("off", [0, 0, 0])[k])
	for bone in bones:
		var id := _id(sk, bone)
		if id < 0:
			continue
		var e: Dictionary = bones[bone]
		var rot: Array = e.get("rot", [0.0, 0.0, 0.0])
		var axes := [Vector3.RIGHT, Vector3.UP, Vector3.BACK]
		for a in 3:
			var ang := deg_to_rad(float(rot[a]))
			if absf(ang) > 0.00001:
				_turn_skel(sk, id, axes[a], ang)
		var sc := float(e.get("scale", 1.0))
		if absf(sc - 1.0) > 0.0001:
			sk.set_bone_pose_scale(id, sk.get_bone_pose_scale(id) * sc)
		var off: Array = e.get("off", [0.0, 0.0, 0.0])
		var ov := Vector3(float(off[0]), float(off[1]), float(off[2]))
		if ov.length() > 0.00001:
			var parent := sk.get_bone_parent(id)
			var pb := sk.get_bone_global_pose(parent).basis if parent >= 0 else Basis.IDENTITY
			sk.set_bone_pose_position(id, sk.get_bone_pose_position(id) + pb.inverse() * ov)
	if hide_head:
		# first-person: collapse the head (eyes, hair, cap) to a point. Neck is left alone so the
		# chest stays natural; chin/jaw stump is cleared by FP near-clip + stump mesh layers.
		var h := _id(sk, "head")
		if h >= 0:
			sk.set_bone_pose_scale(h, sk.get_bone_pose_scale(h) * HEAD_HIDE_SCALE)

## Named learned pose -> bone rotations solved on THIS rig from the pose's controls (the library's baked
## quaternions were solved on Graphy's mesh_upgrade rig, whose finger bone axes differ from this export).
func _named(pose_name: String) -> Dictionary:
	var key := "named:" + pose_name
	if not _cache.has(key):
		if hand_model == null or not hand_model.ready_rig:
			return HandJointModel.library_pose(hero, pose_name)
		var lib := HandJointModel.library(hero)
		if not lib.has(pose_name):
			return {}
		var ctrl: Dictionary = lib[pose_name].get("controls", {})
		if ctrl.is_empty():
			return HandJointModel.library_pose(hero, pose_name)
		_cache[key] = hand_model.rig_pose(HandJointModel.decode(ctrl))
	return _cache[key]
