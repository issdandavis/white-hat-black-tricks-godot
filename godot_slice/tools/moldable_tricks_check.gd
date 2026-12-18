extends SceneTree
## Deterministic verification for MoldableTrickAnim, live 23-bone harbor_skater_hero.glb rig,
## Codet v2 ML policy + apply_to_skeleton_with_additive_lean(), and Codet v2 NPC tick_ambient().
##   godot --headless --fixed-fps 60 --path . -s res://tools/moldable_tricks_check.gd

var passes := 0
var fails: Array[String] = []
var hash_acc: Array[String] = []

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("MOLD_OK   ", label)
	else:
		fails.append(label)
		print("MOLD_FAIL ", label)

func _quat_diff_deg(a: Quaternion, b: Quaternion) -> float:
	return rad_to_deg(a.angle_to(b))

func _skel_valid(skel: Skeleton3D) -> bool:
	if skel == null:
		return false
	for i in range(skel.get_bone_count()):
		var q: Quaternion = skel.get_bone_pose_rotation(i)
		var p: Vector3 = skel.get_bone_pose_position(i)
		if is_nan(q.x) or is_nan(q.y) or is_nan(q.z) or is_nan(q.w):
			return false
		if is_nan(p.x) or is_nan(p.y) or is_nan(p.z):
			return false
		if absf(q.length() - 1.0) > 0.01:
			return false
	return true

func _initialize() -> void:
	for act in ["move_left", "move_right", "cam_left", "cam_right", "cam_up", "cam_down", "move_forward", "move_back", "jump", "run", "manual", "grab", "trick_flip", "board", "drop_board", "low_cam", "truck_preset", "trick_mold_preset", "interact", "punch"]:
		if not InputMap.has_action(act):
			InputMap.add_action(act)
	call_deferred("_run")

func _run() -> void:
	# 1. Load trick_molds.json directly
	var mold := MoldableTrickAnim.new()
	ok(mold.load_from_json(), "trick_molds.json loads cleanly")
	ok(mold.schema == "moldable_trick_anim/v1", "schema is moldable_trick_anim/v1")
	for tname in ["ollie", "kickflip", "heelflip", "indy_grab", "manual", "grind_5050", "lip_stall", "revert"]:
		ok(mold.has_trick(tname), "has core trick: " + tname)
	for pname in ["clean", "steezy", "boned", "tech"]:
		ok(mold.presets.has(pname), "has mold preset: " + pname)
	ok(mold.reload_from_json(), "reload_from_json() succeeds")

	# 2. Instantiate live Player + floor + skatepark mode -> 23-bone harbor_skater_hero.glb active
	var world := Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var fcs := CollisionShape3D.new()
	var fbox := BoxShape3D.new()
	fbox.size = Vector3(60, 1, 60)
	fcs.shape = fbox
	fcs.position = Vector3(0, -0.5, 0)
	floor_body.add_child(fcs)
	world.add_child(floor_body)

	var PlayerScript: GDScript = load("res://scripts/player.gd")
	var pl = PlayerScript.new()
	world.add_child(pl)
	pl.global_position = Vector3(0, 0.05, 0)
	for _i in 3:
		await physics_frame

	pl.board_action()
	pl.set_park_mode(true, 1212)
	for _i in 4:
		await physics_frame

	ok(pl.hero_skeleton != null, "live player has hero_skeleton in park_mode")
	ok(pl.hero_skeleton != null and pl.hero_skeleton.get_bone_count() == 23, "hero_skeleton has 23 Unreal-named bones")
	ok(pl.hero_pivot != null and pl.hero_pivot.visible, "hero_pivot visible on board in park_mode")
	ok(pl.model != null and not pl.model.visible, "procedural PersonModel hidden while hero rig active")
	ok(pl.hero_blend_bridge != null and pl.hero_blend_bridge.loaded, "Codet v2 SkateparkBlendBridge loaded on player")
	ok(pl.hero_ml_bender != null and pl.hero_ml_bender.loaded, "Codet v2 MLPathBender policy loaded on player")

	var skel: Skeleton3D = pl.hero_skeleton
	var bridge: SkateparkBlendBridge = pl.hero_blend_bridge
	var base_pose: Dictionary = bridge.sample_state("air_grab", 0.15)
	var ml_res: Dictionary = pl.hero_ml_bender.predict(PackedFloat32Array([0.0, 0.0, 0.18, 0.0, 0.12, 0.0, 0.0, 6.5, 0.0, 1.0, 1.0]))

	# 3. Compare CLEAN vs BONED ollie at tweak phase (u=0.60) on the 23-bone skeleton
	mold.set_preset("clean")
	mold.start_trick("ollie")
	var clean_comp := mold.compose_and_apply_to_skeleton(skel, bridge, base_pose, ml_res, 0.0, 0.0, 0.2, {"phase_u_override": 0.60})
	ok(_skel_valid(skel), "clean ollie skeleton poses valid (no NaN, unit quats)")
	var clean_thigh_l := skel.get_bone_pose_rotation(skel.find_bone("thigh_l"))
	var clean_calf_l := skel.get_bone_pose_rotation(skel.find_bone("calf_l"))
	var clean_spine2 := skel.get_bone_pose_rotation(skel.find_bone("spine_02"))

	mold.set_preset("boned")
	var boned_comp := mold.compose_and_apply_to_skeleton(skel, bridge, base_pose, ml_res, 0.0, 0.0, 0.2, {"phase_u_override": 0.60})
	ok(_skel_valid(skel), "boned ollie skeleton poses valid (no NaN, unit quats)")
	var boned_thigh_l := skel.get_bone_pose_rotation(skel.find_bone("thigh_l"))
	var boned_calf_l := skel.get_bone_pose_rotation(skel.find_bone("calf_l"))
	var boned_spine2 := skel.get_bone_pose_rotation(skel.find_bone("spine_02"))

	var d_thigh := _quat_diff_deg(clean_thigh_l, boned_thigh_l)
	var d_calf := _quat_diff_deg(clean_calf_l, boned_calf_l)
	var d_spine := _quat_diff_deg(clean_spine2, boned_spine2)
	ok(d_thigh > 12.0, "boned vs clean ollie thigh_l differs clearly (%.1f deg)" % d_thigh)
	ok(d_calf > 15.0, "boned vs clean ollie calf_l differs clearly (%.1f deg)" % d_calf)
	ok(d_spine > 6.0, "boned vs clean ollie spine_02 differs clearly (%.1f deg)" % d_spine)
	hash_acc.append("ollie_diff=%.2f,%.2f,%.2f" % [d_thigh, d_calf, d_spine])

	# 4. Compare TECH vs BONED kickflip + pop_scale check
	mold.set_preset("tech")
	mold.start_trick("kickflip")
	mold.compose_and_apply_to_skeleton(skel, bridge, base_pose, ml_res, 0.0, 0.0, 0.1, {"phase_u_override": 0.48})
	var tech_kf_calf := skel.get_bone_pose_rotation(skel.find_bone("calf_l"))

	mold.set_preset("boned")
	mold.compose_and_apply_to_skeleton(skel, bridge, base_pose, ml_res, 0.0, 0.0, 0.1, {"phase_u_override": 0.48})
	var boned_kf_calf := skel.get_bone_pose_rotation(skel.find_bone("calf_l"))
	var d_kf := _quat_diff_deg(tech_kf_calf, boned_kf_calf)
	ok(d_kf > 18.0, "boned vs tech kickflip calf_l differs clearly (%.1f deg)" % d_kf)
	hash_acc.append("kf_diff=%.2f" % d_kf)

	# 5. Upper-body Indy Grab overlay + lower-body Ollie tuck + additive carve lean (18 deg)
	mold.set_preset("steezy")
	mold.start_trick("ollie")
	mold.set_overlay("indy_grab", {"legs": 0.0, "torso": 0.9, "arms": 1.0, "head": 0.85})
	var combo_comp := mold.compose_and_apply_to_skeleton(
		skel, bridge, base_pose, ml_res, 18.0, 0.6, 0.3,
		{"phase_u_override": 0.50, "overlay_u_override": 0.55, "air_steer": 0.6}
	)
	ok(_skel_valid(skel), "indy_grab overlay + ollie legs + 18deg carve lean valid")
	var grab_arm_r: Vector3 = (combo_comp["bones"] as Dictionary).get("upperarm_r", Vector3.ZERO)
	ok(grab_arm_r.x > 0.6, "indy_grab upperarm_r reaches down toward board (%.2f rad)" % grab_arm_r.x)
	hash_acc.append("grab_arm=%.3f,%.3f,%.3f" % [grab_arm_r.x, grab_arm_r.y, grab_arm_r.z])
	mold.clear_overlay()

	# 6. Tempo & airtime stretch check
	mold.set_preset("steezy")
	mold.start_trick("ollie")
	for _i in 15:
		mold.step(1.0 / 60.0, {"airborne": true, "air_t": 0.25, "vel_y": 0.4})
	var t_stretched := mold.active_time
	mold.set_preset("tech")
	mold.start_trick("ollie")
	for _i in 15:
		mold.step(1.0 / 60.0, {"airborne": true, "air_t": 0.25, "vel_y": -3.2})
	var t_fast := mold.active_time
	ok(t_fast > t_stretched * 1.4, "tempo + airtime stretch warps progression (stretched=%.3f vs fast=%.3f)" % [t_stretched, t_fast])
	hash_acc.append("stretch=%.3f,%.3f" % [t_stretched, t_fast])

	# 7. Preset cycling API on player + event emission
	var evs: Array = []
	pl.skate_event.connect(func(kind: String, info: Dictionary):
		if kind == "trick_mold_preset":
			evs.append(str(info.get("preset", "")))
	)
	var seq: Array[String] = []
	for _i in 4:
		seq.append(pl.cycle_trick_mold_preset())
	ok(seq == ["steezy", "boned", "tech", "clean"], "cycle_trick_mold_preset() cycles steezy->boned->tech->clean")
	ok(evs.size() == 4, "trick_mold_preset events emitted cleanly")

	# 8. Leaving park_mode restores procedural model (zero town regressions)
	pl.set_park_mode(false)
	ok(not pl.hero_pivot.visible and pl.model.visible, "set_park_mode(false) restores procedural PersonModel")

	# 9. Codet v2 NPC tick_ambient() + session_reputation()
	var npc_cast := SkateparkNpcCast.new()
	world.add_child(npc_cast)
	ok(npc_cast.setup(7, "morning"), "SkateparkNpcCast setups with Codet v2 director")
	npc_cast.advance_clock(16.0)
	ok(not npc_cast.last_ambient_reactions.is_empty(), "Codet v2 tick_ambient() fires peer banter/callout")
	var rep := npc_cast.session_reputation()
	ok(rep.has("tier") and rep.has("tricks_landed"), "Codet v2 session_reputation() returns reputation dict")
	hash_acc.append("ambient=%d" % npc_cast.last_ambient_reactions.size())

	world.queue_free()
	await process_frame

	var hstr := "|".join(hash_acc)
	print("MOLDABLE_TRICKS_HASH=", hstr.md5_text())
	if fails.is_empty():
		print("MOLDABLE_TRICKS_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("MOLDABLE_TRICKS_CHECK FAIL %d/%d (%s)" % [passes, passes + fails.size(), ", ".join(fails)])
		quit(1)
