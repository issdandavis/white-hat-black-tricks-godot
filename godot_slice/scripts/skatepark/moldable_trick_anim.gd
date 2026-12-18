class_name MoldableTrickAnim
extends RefCounted
## Data-driven, runtime-moldable trick animation system for the 23-bone harbor_skater_hero.glb skeleton.
##
## Tricks are defined in res://data/skatepark/trick_molds.json as phase keyframes
## (windup -> pop -> apex -> tweak -> catch -> land) plus tweak deltas and pop-scale channels.
## At runtime, every trick can be continuously molded by:
##   - tweak (-1.0..+1.0): compact/tucked (-1) <-> boned-out/tweaked (+1)
##   - pop_scale (0.5..1.6): crouch depth, knee tuck height, and arm flare
##   - tempo (0.6..1.6) + dynamic airtime stretch (apex_hold / live air_t / vel_y)
##   - style_lean (-1.0..+1.0) + mid-air steer (body English) + physics/ML additive composition
##   - bone_masks {legs, torso, arms, head}: independent group weights so e.g. an Indy Grab
##     upper-body overlay molds cleanly over an Ollie/Kickflip lower-body tuck!

const DEFAULT_PATH := "res://data/skatepark/trick_molds.json"
const BONE_AXIS_LIMIT_RAD := 1.55

var loaded: bool = false
var source_path: String = DEFAULT_PATH
var schema: String = ""
var preset_order: Array[String] = ["clean", "steezy", "boned", "tech"]
var presets: Dictionary = {}
var bone_groups: Dictionary = {}
var bone_to_group: Dictionary = {}
var pop_scale_bones: Dictionary = {}
var tricks: Dictionary = {}

# Live molding parameters
var preset_name: String = "clean"
var tweak: float = 0.0
var pop_scale: float = 1.0
var tempo: float = 1.0
var style_lean: float = 0.0
var apex_hold: float = 0.0
var bone_masks: Dictionary = {"legs": 1.0, "torso": 1.0, "arms": 1.0, "head": 1.0}

# Active primary trick + optional upper-body/layered overlay trick
var active_trick: String = ""
var active_time: float = 0.0
var active_weight: float = 0.0
var _active_duration: float = 0.72
var _fade_out_t: float = 0.0

var overlay_trick: String = ""
var overlay_time: float = 0.0
var overlay_weight: float = 0.0
var overlay_masks: Dictionary = {"legs": 0.0, "torso": 0.85, "arms": 1.0, "head": 0.8}

var last_eval: Dictionary = {}


func load_from_json(path: String = DEFAULT_PATH) -> bool:
	source_path = path
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_warning("MoldableTrickAnim: could not open %s" % path)
		return false
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	f.close()
	if not (parsed is Dictionary):
		push_warning("MoldableTrickAnim: invalid JSON root in %s" % path)
		return false
	var d: Dictionary = parsed
	schema = str(d.get("schema", ""))
	presets = d.get("presets", {})
	var po: Array = d.get("preset_order", ["clean", "steezy", "boned", "tech"])
	preset_order.clear()
	for p in po:
		preset_order.append(str(p))
	bone_groups = d.get("bone_groups", {})
	bone_to_group.clear()
	for grp in bone_groups.keys():
		var arr: Array = bone_groups[grp]
		for b in arr:
			bone_to_group[str(b)] = str(grp)
	pop_scale_bones.clear()
	for b in d.get("pop_scale_bones", []):
		pop_scale_bones[str(b)] = true
	tricks = d.get("tricks", {})
	loaded = not tricks.is_empty()
	if loaded:
		set_preset(preset_name if presets.has(preset_name) else preset_order[0])
	return loaded


func reload_from_json(path: String = "") -> bool:
	return load_from_json(path if path != "" else source_path)


func has_trick(trick_name: String) -> bool:
	return tricks.has(trick_name)


func trick_names() -> Array[String]:
	var out: Array[String] = []
	for k in tricks.keys():
		out.append(str(k))
	out.sort()
	return out


func set_preset(name: String) -> String:
	var key := name.to_lower().strip_edges()
	if not presets.has(key):
		key = preset_order[0] if not preset_order.is_empty() else "clean"
	preset_name = key
	if presets.has(key):
		var p: Dictionary = presets[key]
		tweak = clampf(float(p.get("tweak", 0.0)), -1.0, 1.0)
		pop_scale = clampf(float(p.get("pop_scale", 1.0)), 0.5, 1.6)
		tempo = clampf(float(p.get("tempo", 1.0)), 0.6, 1.6)
		style_lean = clampf(float(p.get("style_lean", 0.0)), -1.0, 1.0)
		apex_hold = clampf(float(p.get("apex_hold", 0.0)), 0.0, 1.0)
		var m: Dictionary = p.get("masks", {})
		for grp in ["legs", "torso", "arms", "head"]:
			bone_masks[grp] = clampf(float(m.get(grp, 1.0)), 0.0, 1.5)
	return preset_name


func cycle_preset() -> String:
	if preset_order.is_empty():
		return preset_name
	var idx := preset_order.find(preset_name)
	var nxt := preset_order[(idx + 1) % preset_order.size()]
	return set_preset(nxt)


func get_preset() -> String:
	return preset_name


func get_preset_label() -> String:
	if presets.has(preset_name):
		return str((presets[preset_name] as Dictionary).get("label", preset_name.to_upper()))
	return preset_name.to_upper()


func set_param(key: String, val: float) -> void:
	match key:
		"tweak":
			tweak = clampf(val, -1.0, 1.0)
		"pop_scale":
			pop_scale = clampf(val, 0.5, 1.6)
		"tempo":
			tempo = clampf(val, 0.6, 1.6)
		"style_lean":
			style_lean = clampf(val, -1.0, 1.0)
		"apex_hold":
			apex_hold = clampf(val, 0.0, 1.0)
		"legs", "torso", "arms", "head":
			bone_masks[key] = clampf(val, 0.0, 1.5)


func set_bone_mask(group: String, weight: float) -> void:
	if bone_masks.has(group):
		bone_masks[group] = clampf(weight, 0.0, 1.5)


func start_trick(trick_name: String, duration_override: float = -1.0) -> bool:
	if not tricks.has(trick_name):
		return false
	active_trick = trick_name
	active_time = 0.0
	active_weight = 1.0
	_fade_out_t = 0.0
	var td: Dictionary = tricks[trick_name]
	_active_duration = duration_override if duration_override > 0.05 else float(td.get("default_duration_s", 0.7))
	return true


func stop_trick(fade_s: float = 0.14) -> void:
	if active_trick == "":
		return
	if fade_s <= 0.001:
		active_trick = ""
		active_weight = 0.0
		_fade_out_t = 0.0
	else:
		_fade_out_t = fade_s


func set_overlay(trick_name: String, masks: Dictionary = {}) -> bool:
	if trick_name == "":
		overlay_trick = ""
		overlay_weight = 0.0
		return true
	if not tricks.has(trick_name):
		return false
	if overlay_trick != trick_name:
		overlay_trick = trick_name
		overlay_time = 0.0
	overlay_weight = 1.0
	if not masks.is_empty():
		for grp in ["legs", "torso", "arms", "head"]:
			if masks.has(grp):
				overlay_masks[grp] = clampf(float(masks[grp]), 0.0, 1.5)
	return true


func clear_overlay() -> void:
	overlay_trick = ""
	overlay_weight = 0.0
	overlay_time = 0.0


func reset() -> void:
	active_trick = ""
	active_time = 0.0
	active_weight = 0.0
	_fade_out_t = 0.0
	clear_overlay()
	last_eval = {}


## Advance active and overlay tricks with tempo and optional airtime stretch context.
func step(delta: float, context: Dictionary = {}) -> void:
	var dt := maxf(delta, 0.0)
	if active_trick != "" and tricks.has(active_trick):
		var td: Dictionary = tricks[active_trick]
		var rate := tempo
		if bool(td.get("airtime_stretch", false)) and bool(context.get("airborne", false)):
			# Stretch/compress pop->apex->tweak->catch dynamically to match live airtime & vertical velocity
			var vy := float(context.get("vel_y", 0.0))
			var air_t := float(context.get("air_t", 0.0))
			var hold_scale := 1.0 / (1.0 + apex_hold * 0.85)
			if air_t > 0.14 and absf(vy) < 2.2:
				rate *= clampf(0.45 * hold_scale, 0.22, 1.15)
			elif vy < -2.5:
				rate *= 1.18
			else:
				rate *= hold_scale
		active_time += dt * rate
		if bool(td.get("loop", false)):
			active_time = fposmod(active_time, maxf(_active_duration, 0.1))
		elif _fade_out_t > 0.0:
			active_weight = maxf(active_weight - dt / maxf(_fade_out_t, 0.02), 0.0)
			if active_weight <= 0.001:
				active_trick = ""
				_fade_out_t = 0.0
		elif active_time > _active_duration + 0.18 and not bool(context.get("airborne", false)):
			active_trick = ""
			active_weight = 0.0

	if overlay_trick != "" and tricks.has(overlay_trick):
		var od: Dictionary = tricks[overlay_trick]
		var o_dur := maxf(float(od.get("default_duration_s", 0.8)), 0.1)
		var grab_t := float(context.get("grab_t", 0.0))
		if overlay_trick == "indy_grab" and grab_t > 0.0:
			# Hold right in the apex/tweak sweet spot while the player holds Grab!
			var target_u := clampf(0.18 + grab_t * 0.65, 0.18, 0.72)
			overlay_time = lerpf(overlay_time, target_u * o_dur, minf(dt * 12.0, 1.0))
		else:
			overlay_time = minf(overlay_time + dt * tempo, o_dur)


static func _smoothstep(u: float) -> float:
	var c := clampf(u, 0.0, 1.0)
	return c * c * (3.0 - 2.0 * c)


static func _arr_to_vec3(v: Variant) -> Vector3:
	if v is Array and (v as Array).size() >= 3:
		var a: Array = v
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return Vector3.ZERO


static func _clamp_axis(v: float) -> float:
	if is_nan(v) or is_inf(v):
		return 0.0
	return clampf(v, -BONE_AXIS_LIMIT_RAD, BONE_AXIS_LIMIT_RAD)


## Pure sample of a single trick at normalized phase u in [0, 1], with tweak + pop_scale applied.
func sample_trick(trick_name: String, u: float, custom_tweak: float = 999.0, custom_pop: float = -1.0) -> Dictionary:
	if not tricks.has(trick_name):
		return {"bones": {}, "pelvis_drop_m": 0.0, "board_offset_rad": Vector3.ZERO, "phase_name": "none", "phase_u": 0.0}
	var td: Dictionary = tricks[trick_name]
	var phases: Array = td.get("phases", [])
	if phases.is_empty():
		return {"bones": {}, "pelvis_drop_m": 0.0, "board_offset_rad": Vector3.ZERO, "phase_name": "none", "phase_u": 0.0}
	var uu := clampf(u, 0.0, 1.0)
	var p0: Dictionary = phases[0]
	var p1: Dictionary = phases[phases.size() - 1]
	for i in range(phases.size() - 1):
		var a: Dictionary = phases[i]
		var b: Dictionary = phases[i + 1]
		if uu >= float(a.get("t", 0.0)) and uu <= float(b.get("t", 1.0)):
			p0 = a
			p1 = b
			break
	var t0 := float(p0.get("t", 0.0))
	var t1 := float(p1.get("t", 1.0))
	var alpha := _smoothstep((uu - t0) / maxf(t1 - t0, 1e-4)) if t1 > t0 else 0.0

	var tw := tweak if custom_tweak > 900.0 else clampf(custom_tweak, -1.0, 1.0)
	var ps := pop_scale if custom_pop < 0.0 else clampf(custom_pop, 0.5, 1.6)
	# Tweak envelope peaks through pop -> apex -> tweak -> catch, fades cleanly at windup/land
	var tw_env := sin(uu * PI)
	if bool(td.get("loop", false)):
		tw_env = 1.0

	var drop := lerpf(float(p0.get("pelvis_drop_m", 0.0)), float(p1.get("pelvis_drop_m", 0.0)), alpha)
	var bo0 := _arr_to_vec3(p0.get("board_offset_deg", [0.0, 0.0, 0.0]))
	var bo1 := _arr_to_vec3(p1.get("board_offset_deg", [0.0, 0.0, 0.0]))
	var board_deg := bo0.lerp(bo1, alpha)

	var bones: Dictionary = {}
	var b0: Dictionary = p0.get("bones", {})
	var b1: Dictionary = p1.get("bones", {})
	var all_keys: Dictionary = {}
	for k in b0.keys():
		all_keys[k] = true
	for k in b1.keys():
		all_keys[k] = true
	for k in all_keys.keys():
		var v0 := _arr_to_vec3(b0.get(k, [0.0, 0.0, 0.0]))
		var v1 := _arr_to_vec3(b1.get(k, [0.0, 0.0, 0.0]))
		var v := v0.lerp(v1, alpha)
		if pop_scale_bones.has(str(k)):
			v *= ps
		bones[str(k)] = v

	# Apply tweak_deltas
	var td_delta: Dictionary = td.get("tweak_deltas", {})
	if not td_delta.is_empty() and absf(tw) > 1e-4:
		var tw_w := tw * tw_env
		drop += float(td_delta.get("pelvis_drop_m", 0.0)) * tw_w
		board_deg += _arr_to_vec3(td_delta.get("board_offset_deg", [0.0, 0.0, 0.0])) * tw_w
		var tb: Dictionary = td_delta.get("bones", {})
		for k in tb.keys():
			var bname := str(k)
			var cur: Vector3 = bones.get(bname, Vector3.ZERO)
			bones[bname] = cur + _arr_to_vec3(tb[k]) * tw_w

	drop *= lerpf(1.0, ps, 0.55)
	for k in bones.keys():
		var v: Vector3 = bones[k]
		bones[k] = Vector3(_clamp_axis(v.x), _clamp_axis(v.y), _clamp_axis(v.z))

	return {
		"bones": bones,
		"pelvis_drop_m": clampf(drop, -0.22, 0.34),
		"board_offset_rad": Vector3(deg_to_rad(board_deg.x), deg_to_rad(board_deg.y), deg_to_rad(board_deg.z)),
		"phase_name": str(p0.get("name", "apex") if alpha < 0.5 else p1.get("name", "apex")),
		"phase_u": uu,
	}


func _group_weight(bone_name: String, masks: Dictionary) -> float:
	var grp := str(bone_to_group.get(bone_name, "torso"))
	return clampf(float(masks.get(grp, 1.0)), 0.0, 1.5)


## Evaluate the full molded trick layer (primary trick + overlay trick + style_lean + air_steer + landing_shock).
func evaluate(context: Dictionary = {}) -> Dictionary:
	var bones: Dictionary = {}
	var pelvis_drop := 0.0
	var board_off := Vector3.ZERO
	var phase_name := "idle"
	var phase_u := 0.0

	if active_trick != "" and active_weight > 0.001 and tricks.has(active_trick):
		var u := clampf(active_time / maxf(_active_duration, 0.08), 0.0, 1.0)
		if context.has("phase_u_override"):
			u = clampf(float(context["phase_u_override"]), 0.0, 1.0)
		var samp := sample_trick(active_trick, u)
		phase_name = str(samp["phase_name"])
		phase_u = float(samp["phase_u"])
		var sb: Dictionary = samp["bones"]
		for k in sb.keys():
			var bname := str(k)
			var w := active_weight * _group_weight(bname, bone_masks)
			bones[bname] = (sb[k] as Vector3) * w
		pelvis_drop += float(samp["pelvis_drop_m"]) * active_weight * float(bone_masks.get("torso", 1.0))
		board_off += (samp["board_offset_rad"] as Vector3) * active_weight

	# Layer overlay trick (e.g., indy_grab upper body over ollie/kickflip lower body)
	if overlay_trick != "" and overlay_weight > 0.001 and tricks.has(overlay_trick):
		var od: Dictionary = tricks[overlay_trick]
		var o_dur := maxf(float(od.get("default_duration_s", 0.8)), 0.1)
		var ou := clampf(overlay_time / o_dur, 0.0, 1.0)
		if context.has("overlay_u_override"):
			ou = clampf(float(context["overlay_u_override"]), 0.0, 1.0)
		var osamp := sample_trick(overlay_trick, ou)
		var ob: Dictionary = osamp["bones"]
		for k in ob.keys():
			var bname := str(k)
			var ow := clampf(overlay_weight * _group_weight(bname, overlay_masks) * _group_weight(bname, bone_masks), 0.0, 1.5)
			if ow <= 0.001:
				continue
			var base_v: Vector3 = bones.get(bname, Vector3.ZERO)
			var ov_v: Vector3 = ob[k]
			bones[bname] = base_v.lerp(ov_v, minf(ow, 1.0)) if ow <= 1.0 else ov_v * ow
		board_off += (osamp["board_offset_rad"] as Vector3) * overlay_weight * 0.65

	# Style lean + mid-air steer (body English) + crouch charge + landing shock
	var air_steer := clampf(float(context.get("air_steer", 0.0)), -1.0, 1.0)
	var charge := clampf(float(context.get("charge", 0.0)), 0.0, 1.0)
	var land_shock := clampf(float(context.get("land_shock", 0.0)), 0.0, 1.0)
	var wobble_lean := clampf(float(context.get("deck_wobble", 0.0)), -0.35, 0.35)

	var combined_lean := style_lean * 0.22 + air_steer * 0.28 + wobble_lean * 0.8
	if absf(combined_lean) > 1e-4:
		var tw_w := float(bone_masks.get("torso", 1.0))
		var arm_w := float(bone_masks.get("arms", 1.0))
		bones["spine_01"] = (bones.get("spine_01", Vector3.ZERO) as Vector3) + Vector3(0.0, combined_lean * 0.25, combined_lean * 0.45) * tw_w
		bones["spine_02"] = (bones.get("spine_02", Vector3.ZERO) as Vector3) + Vector3(0.0, combined_lean * 0.35, combined_lean * 0.35) * tw_w
		bones["upperarm_l"] = (bones.get("upperarm_l", Vector3.ZERO) as Vector3) + Vector3(0.0, 0.0, -combined_lean * 0.35) * arm_w
		bones["upperarm_r"] = (bones.get("upperarm_r", Vector3.ZERO) as Vector3) + Vector3(0.0, 0.0, -combined_lean * 0.35) * arm_w

	# Pre-ollie charge crouch & landing shock absorption
	var absorb := clampf(charge * 0.85 + land_shock * 0.9, 0.0, 1.2) * pop_scale
	if absorb > 1e-4:
		var leg_w := float(bone_masks.get("legs", 1.0))
		var tw_w2 := float(bone_masks.get("torso", 1.0))
		pelvis_drop += 0.14 * absorb * tw_w2
		bones["pelvis"] = (bones.get("pelvis", Vector3.ZERO) as Vector3) + Vector3(0.14 * absorb, 0.0, 0.0) * tw_w2
		bones["spine_01"] = (bones.get("spine_01", Vector3.ZERO) as Vector3) + Vector3(0.16 * absorb, 0.0, 0.0) * tw_w2
		bones["thigh_l"] = (bones.get("thigh_l", Vector3.ZERO) as Vector3) + Vector3(-0.42 * absorb, 0.0, 0.0) * leg_w
		bones["thigh_r"] = (bones.get("thigh_r", Vector3.ZERO) as Vector3) + Vector3(-0.42 * absorb, 0.0, 0.0) * leg_w
		bones["calf_l"] = (bones.get("calf_l", Vector3.ZERO) as Vector3) + Vector3(0.66 * absorb, 0.0, 0.0) * leg_w
		bones["calf_r"] = (bones.get("calf_r", Vector3.ZERO) as Vector3) + Vector3(0.66 * absorb, 0.0, 0.0) * leg_w

	for k in bones.keys():
		var v: Vector3 = bones[k]
		bones[k] = Vector3(_clamp_axis(v.x), _clamp_axis(v.y), _clamp_axis(v.z))

	last_eval = {
		"bones": bones,
		"pelvis_drop_m": clampf(pelvis_drop, -0.22, 0.34),
		"board_offset_rad": board_off,
		"active_trick": active_trick,
		"overlay_trick": overlay_trick,
		"phase_name": phase_name,
		"phase_u": phase_u,
		"weight": active_weight,
		"preset": preset_name,
	}
	return last_eval


## Idempotently compose Codet's SkateparkBlendBridge.apply_to_skeleton_with_additive_lean()
## with this MoldableTrickAnim layer on a 23-bone Skeleton3D.
## Always recomputed from bone rest pose so rotations never drift or accumulate.
func compose_and_apply_to_skeleton(
	skeleton: Skeleton3D,
	bridge: SkateparkBlendBridge,
	base_pose: Dictionary,
	ml_residual: Dictionary = {},
	carve_lean_deg: float = 0.0,
	counter_push: float = 0.0,
	ramp_crouch: float = 0.0,
	context: Dictionary = {}
) -> Dictionary:
	var comp: Dictionary = {}
	if bridge != null:
		comp = bridge.apply_to_skeleton_with_additive_lean(
			skeleton, base_pose, ml_residual, carve_lean_deg, counter_push, ramp_crouch
		)
	var mold := evaluate(context)
	var base_bones: Dictionary = comp.get("bones", {})
	var mold_bones: Dictionary = mold.get("bones", {})
	var final_bones: Dictionary = {}

	var all_names: Dictionary = {}
	for k in base_bones.keys():
		all_names[str(k)] = true
	for k in mold_bones.keys():
		all_names[str(k)] = true

	# Compute additive-only layer (ML residual + carve lean) separately so active molded tricks
	# replace the mocap base pose cleanly without double-stacking knee bends into the axis clamp.
	var additive_comp: Dictionary = bridge.compose_bone_rotations({}, ml_residual, carve_lean_deg, counter_push, ramp_crouch) if bridge != null else {}
	var add_bones: Dictionary = additive_comp.get("bones", {})
	var trick_w := clampf(maxf(active_weight if active_trick != "" else 0.0, overlay_weight if overlay_trick != "" else 0.0), 0.0, 1.0)
	var final_drop := clampf(lerpf(float(comp.get("pelvis_drop_m", 0.0)), float(mold.get("pelvis_drop_m", 0.0)) + float(additive_comp.get("pelvis_drop_m", 0.0)), trick_w), -0.22, 0.38)
	for bname in all_names.keys():
		var bv: Vector3 = base_bones.get(bname, Vector3.ZERO)
		var mv: Vector3 = mold_bones.get(bname, Vector3.ZERO)
		var av: Vector3 = add_bones.get(bname, Vector3.ZERO)
		var v: Vector3
		if trick_w > 0.001 and mold_bones.has(bname):
			var bw := clampf(trick_w * _group_weight(bname, bone_masks), 0.0, 1.0)
			var blended := bv.lerp(mv + av, bw)
			v = Vector3(_clamp_axis(blended.x), _clamp_axis(blended.y), _clamp_axis(blended.z))
		else:
			v = Vector3(_clamp_axis(bv.x + mv.x), _clamp_axis(bv.y + mv.y), _clamp_axis(bv.z + mv.z))
		final_bones[bname] = v
		if skeleton != null:
			var idx := skeleton.find_bone(bname)
			if idx >= 0:
				var rest := skeleton.get_bone_rest(idx)
				var dq := Quaternion.from_euler(v)
				skeleton.set_bone_pose_rotation(idx, (rest.basis.get_rotation_quaternion() * dq).normalized())
				if bname == "pelvis":
					var p := rest.origin
					p.y -= final_drop
					skeleton.set_bone_pose_position(idx, p)

	return {
		"bones": final_bones,
		"pelvis_drop_m": final_drop,
		"board_offset_rad": mold.get("board_offset_rad", Vector3.ZERO),
		"mold": mold,
		"bridge_comp": comp,
	}
