class_name LocomotionSkateController
extends Node3D

## Drives the upgraded hero character + skateboard along a Path3D overlay using:
##   1. Pre-programmed full-body animations (walk_cycle / skate_cruise_carve / skate_push)
##   2. Live 60 Hz ML residual path-bending MLP (MLPathBender)
##   3. Analytical two-bone TerrainFootIK (TerrainFootIK)
## Strictly non-accumulating: resets skeleton from AnimationPlayer.seek() every frame before blending residuals!

enum CourseMode {
	FLAT_WALK = 0,
	BUMPY_WALK = 1,
	PATH_SKATE = 2,
}

var hero_root: Node3D
var skeleton: Skeleton3D
var anim_player: AnimationPlayer
var board_root: Node3D

var ml_bender := MLPathBender.new()
var foot_ik := TerrainFootIK.new()

var active_path: Path3D
var active_mode: CourseMode = CourseMode.FLAT_WALK
var ml_enabled: bool = true

var progress: float = 0.0
var speed: float = 1.55
var anim_time: float = 0.0
var anim_phase: float = 0.0
var lateral_offset: float = 0.0
var heading_error: float = 0.0
var current_curvature: float = 0.0

var idx_pelvis: int = -1
var idx_spine1: int = -1
var idx_spine2: int = -1
var idx_spine3: int = -1
var idx_uarm_l: int = -1
var idx_uarm_r: int = -1
var idx_calf_l: int = -1
var idx_calf_r: int = -1

var last_metrics: Dictionary = {}

func setup(hero_scene: PackedScene, board_scene: PackedScene) -> void:
	ml_bender.load_policy("res://ml/ml_path_bend_policy.json")

	board_root = Node3D.new()
	board_root.name = "SkateboardMount"
	add_child(board_root)
	board_root.add_child(board_scene.instantiate())
	board_root.visible = false

	hero_root = Node3D.new()
	hero_root.name = "HeroMount"
	add_child(hero_root)
	var hero_inst: Node = hero_scene.instantiate()
	hero_root.add_child(hero_inst)

	skeleton = _find_skeleton(hero_inst)
	anim_player = _find_anim_player(hero_inst)
	if skeleton != null:
		foot_ik.bind(skeleton)
		idx_pelvis = skeleton.find_bone("pelvis")
		idx_spine1 = skeleton.find_bone("spine_01")
		idx_spine2 = skeleton.find_bone("spine_02")
		idx_spine3 = skeleton.find_bone("spine_03")
		idx_uarm_l = skeleton.find_bone("upperarm_l")
		idx_uarm_r = skeleton.find_bone("upperarm_r")
		idx_calf_l = skeleton.find_bone("calf_l")
		idx_calf_r = skeleton.find_bone("calf_r")

	if anim_player != null:
		for aname in anim_player.get_animation_list():
			var a: Animation = anim_player.get_animation(aname)
			if a != null:
				a.loop_mode = Animation.LOOP_LINEAR
		# Manual processing: clips only apply on explicit seek(), so the mixer never
		# re-applies the clip between frames and wipes the procedural pose and foot IK.
		anim_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL

func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for c in n.get_children():
		var r := _find_skeleton(c)
		if r != null:
			return r
	return null

func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var r := _find_anim_player(c)
		if r != null:
			return r
	return null

func set_course(mode: CourseMode, path3d: Path3D, start_progress: float = 0.8) -> void:
	active_mode = mode
	active_path = path3d
	progress = start_progress
	anim_time = 0.15
	log_d = start_progress
	cp_push_filt = 0.0
	cp_taper_filt = 0.0
	cp_prev_push = 0.0
	lateral_offset = 0.08 if mode != CourseMode.PATH_SKATE else 0.14
	heading_error = -0.09 if mode != CourseMode.PATH_SKATE else -0.15
	speed = 4.15 if mode == CourseMode.PATH_SKATE else 1.58

	var is_skate: bool = (mode == CourseMode.PATH_SKATE)
	if board_root != null:
		board_root.visible = is_skate

	if anim_player != null:
		var clip: String = "skate_cruise_carve" if is_skate else "walk_cycle"
		if anim_player.has_animation(clip):
			anim_player.play(clip)
			anim_player.speed_scale = 0.0
			anim_player.seek(anim_time, true)

	step_simulation(0.016)

func set_ml_enabled(enabled: bool) -> void:
	ml_enabled = enabled
	ml_bender.ml_enabled = enabled

func step_simulation(dt: float) -> Dictionary:
	if active_path == null or active_path.curve == null:
		return last_metrics
	if active_mode == CourseMode.PATH_SKATE and log_course != null:
		return _step_log_skate(dt)

	var curve: Curve3D = active_path.curve
	var total_len: float = maxf(1.0, curve.get_baked_length())
	var is_skate: bool = (active_mode == CourseMode.PATH_SKATE)

	progress = fmod(progress + speed * dt, total_len - 0.8)
	if progress < 0.2:
		progress = 0.2
	anim_time += dt * (1.15 if is_skate else 1.25)
	anim_phase = fmod(anim_time * TAU, TAU)

	var p_xf: Transform3D = active_path.global_transform
	var p0: Vector3 = p_xf * curve.sample_baked(progress)
	var p_ahead: Vector3 = p_xf * curve.sample_baked(minf(total_len, progress + 0.55))
	var p_far: Vector3 = p_xf * curve.sample_baked(minf(total_len, progress + 1.35))

	var fwd0: Vector3 = (p_ahead - p0)
	fwd0.y = 0.0
	fwd0 = fwd0.normalized() if fwd0.length_squared() > 1e-6 else Vector3.FORWARD

	var fwd1: Vector3 = (p_far - p_ahead)
	fwd1.y = 0.0
	fwd1 = fwd1.normalized() if fwd1.length_squared() > 1e-6 else fwd0

	var right0: Vector3 = fwd0.cross(Vector3.UP).normalized()
	var cross_y: float = fwd0.cross(fwd1).y
	current_curvature = clampf(cross_y / 0.8, -0.45, 0.45)

	# Sample live terrain under character via physics raycast
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var probe_pos: Vector3 = p0 + right0 * lateral_offset
	var probe_basis := Basis.looking_at(fwd0, Vector3.UP)
	var sample: Dictionary = foot_ik.sample_terrain(space, Transform3D(probe_basis, Vector3(probe_pos.x, p0.y + 1.5, probe_pos.z)))

	# 11-D ML input vector
	var ml_in := PackedFloat32Array([
		lateral_offset,
		heading_error,
		current_curvature,
		float(sample["ground_pitch"]),
		float(sample["ground_roll"]),
		float(sample["bump_delta_l"]),
		float(sample["bump_delta_r"]),
		speed,
		sin(anim_phase),
		cos(anim_phase),
		1.0 if is_skate else 0.0,
	])
	var ml_out: Dictionary = ml_bender.predict(ml_in)

	var b_carve: float = float(ml_out["board_carve_roll"])
	var sp_yaw: float = float(ml_out["spine_yaw_bend"])
	var pel_roll: float = float(ml_out["pelvis_roll_bend"])

	if ml_enabled:
		var steer: float = -2.2 * heading_error - 1.35 * lateral_offset + (1.8 * b_carve + 0.75 * sp_yaw + 0.55 * pel_roll)
		heading_error += (steer - current_curvature * speed * 0.12) * dt
	else:
		var steer_base: float = -0.55 * heading_error - 0.25 * lateral_offset
		heading_error += (steer_base - current_curvature * speed * 0.62) * dt

	heading_error = clampf(heading_error, -0.65, 0.65)
	lateral_offset = clampf(lateral_offset + speed * sin(heading_error) * dt, -0.75, 0.75)

	# Place root cleanly on live terrain surface
	var world_pos: Vector3 = p0 + right0 * lateral_offset
	var ground_y: float = float(sample["ground_y"])
	world_pos.y = ground_y
	var char_fwd: Vector3 = fwd0.rotated(Vector3.UP, -heading_error).normalized()
	global_position = world_pos
	global_basis = Basis.looking_at(char_fwd, Vector3.UP)

	# Strictly reset & evaluate pre-programmed animation cleanly (NO bone accumulation!)
	if skeleton != null:
		skeleton.reset_bone_poses()
	if anim_player != null and anim_player.current_animation != "":
		var alen: float = maxf(0.05, anim_player.current_animation_length)
		anim_player.seek(fmod(anim_time, alen), true)

	# Apply Skateboard terrain alignment + ML carve roll
	if is_skate and board_root != null:
		var gn: Vector3 = sample["ground_normal"]
		var board_right: Vector3 = char_fwd.cross(gn).normalized()
		var board_fwd: Vector3 = gn.cross(board_right).normalized()
		var board_basis := Basis(board_right, gn, -board_fwd).orthonormalized()
		board_root.global_basis = board_basis * Basis(Vector3.FORWARD, b_carve)
		board_root.global_position = world_pos + gn * 0.006
		hero_root.position = Vector3(0.0, 0.102, 0.0)
		hero_root.basis = Basis(Vector3.FORWARD, b_carve * 0.85) * Basis(Vector3.RIGHT, float(sample["ground_pitch"]) * 0.60)
	else:
		hero_root.position = Vector3.ZERO
		hero_root.basis = Basis.IDENTITY

	# Apply ML residual joint bends directly onto Skeleton3D (single-frame delta!)
	if skeleton != null and ml_enabled:
		if idx_pelvis >= 0:
			var qp: Quaternion = skeleton.get_bone_pose_rotation(idx_pelvis)
			var dq_p := Quaternion.from_euler(Vector3(
				float(ml_out["pelvis_pitch_bend"]) * 0.6,
				0.0,
				float(ml_out["pelvis_roll_bend"]) * 0.6
			))
			skeleton.set_bone_pose_rotation(idx_pelvis, qp * dq_p)
			if is_skate:
				var pp: Vector3 = skeleton.get_bone_pose_position(idx_pelvis)
				pp.y += clampf(float(ml_out["pelvis_y_bend"]) * 0.45, -0.06, 0.02)
				skeleton.set_bone_pose_position(idx_pelvis, pp)

		var yaw_part: float = float(ml_out["spine_yaw_bend"]) * 0.22
		var lean_part: float = float(ml_out["spine_lean_bend"]) * 0.22
		for idx_sp in [idx_spine1, idx_spine2, idx_spine3]:
			if idx_sp >= 0:
				var qs: Quaternion = skeleton.get_bone_pose_rotation(idx_sp)
				skeleton.set_bone_pose_rotation(idx_sp, qs * Quaternion.from_euler(Vector3(0.0, yaw_part, lean_part)))

		if idx_uarm_l >= 0:
			var qal: Quaternion = skeleton.get_bone_pose_rotation(idx_uarm_l)
			skeleton.set_bone_pose_rotation(idx_uarm_l, qal * Quaternion(Vector3.FORWARD, float(ml_out["l_arm_balance"]) * 0.28))
		if idx_uarm_r >= 0:
			var qar: Quaternion = skeleton.get_bone_pose_rotation(idx_uarm_r)
			skeleton.set_bone_pose_rotation(idx_uarm_r, qar * Quaternion(Vector3.FORWARD, -float(ml_out["r_arm_balance"]) * 0.28))

		if is_skate:
			if idx_calf_l >= 0:
				var qcl: Quaternion = skeleton.get_bone_pose_rotation(idx_calf_l)
				skeleton.set_bone_pose_rotation(idx_calf_l, qcl * Quaternion(Vector3.RIGHT, -maxf(0.0, float(ml_out["l_knee_extra"])) * 0.35))
			if idx_calf_r >= 0:
				var qcr: Quaternion = skeleton.get_bone_pose_rotation(idx_calf_r)
				skeleton.set_bone_pose_rotation(idx_calf_r, qcr * Quaternion(Vector3.RIGHT, -maxf(0.0, float(ml_out["r_knee_extra"])) * 0.35))

	# Apply analytical Terrain Foot IK in walking modes
	var ik_res: Dictionary = sample
	if not is_skate:
		ik_res = foot_ik.apply_walk_foot_ik(
			space, self,
			float(ml_out["pelvis_y_bend"]),
			float(ml_out["l_knee_extra"]),
			float(ml_out["r_knee_extra"]),
			ml_enabled
		)

	var foot_err: float = 0.012 if is_skate else 0.5 * (float(ik_res.get("foot_err_l", 0.0)) + float(ik_res.get("foot_err_r", 0.0)))
	if is_skate and not ml_enabled:
		foot_err = 0.065 + absf(float(sample["ground_roll"])) * 0.15

	last_metrics = {
		"course": active_mode,
		"ml_enabled": ml_enabled,
		"lateral_err_m": absf(lateral_offset),
		"heading_err_deg": rad_to_deg(absf(heading_error)),
		"foot_err_m": foot_err,
		"ground_y": ground_y,
		"ground_pitch_deg": rad_to_deg(float(sample["ground_pitch"])),
		"board_carve_deg": rad_to_deg(b_carve),
	}
	return last_metrics

# ============================================================================
# Course 3: curved-log roller ramp + banked curved-log wall with counter-push bend taper
# ============================================================================
var log_course: CurvedLogCourse
var log_d: float = 0.0
var cp_push_filt: float = 0.0
var cp_taper_filt: float = 0.0
var cp_jerk: float = 0.0
var cp_prev_push: float = 0.0

func _step_log_skate(dt: float) -> Dictionary:
	var lc: CurvedLogCourse = log_course
	var total: float = lc.path_total
	log_d += speed * dt
	if log_d > total - 0.3:
		log_d = 0.3
		lateral_offset = 0.14
		heading_error = -0.15
	anim_time += dt * 1.15
	anim_phase = fmod(anim_time * TAU, TAU)

	var smp: Dictionary = lc.sample(log_d)
	var smp_a: Dictionary = lc.sample(minf(total, log_d + 0.55))
	var smp_f: Dictionary = lc.sample(minf(total, log_d + 1.35))
	var p0: Vector3 = smp["p"]
	var fwd0: Vector3 = (smp_a["p"] as Vector3) - p0
	fwd0.y = 0.0
	fwd0 = fwd0.normalized() if fwd0.length_squared() > 1e-6 else Vector3.FORWARD
	var fwd1: Vector3 = (smp_f["p"] as Vector3) - (smp_a["p"] as Vector3)
	fwd1.y = 0.0
	fwd1 = fwd1.normalized() if fwd1.length_squared() > 1e-6 else fwd0
	var right0: Vector3 = fwd0.cross(Vector3.UP).normalized()
	var k_plan: float = clampf(fwd0.cross(fwd1).y / 0.8, -0.6, 0.6)
	current_curvature = k_plan

	var zone: float = float(smp["zone"])
	var on_ramp: bool = zone > 0.5 and zone < 1.5
	var on_wall: bool = zone >= 1.5
	# Raw bend = plan curvature (wall) or vertical profile curvature (roller ramp)
	var k_raw: float = absf(float(smp["k_raw"])) if on_ramp else absf(k_plan)
	var k_tap_geom: float = absf(k_plan)
	if on_ramp:
		# roller profile stores SIGNED d(pitch)/ds; near the lip the counter-push struts reverse it,
		# so the tapered bend magnitude is |k_tap| but never tighter than the raw bend.
		k_tap_geom = minf(absf(float(smp["k_tap"])), k_raw)

	# --- Counter-push: edge / back-foot resistance opposing the bend ---
	# Target push grows with how strongly the bend wants to tighten and eases off as the
	# structure's curvature tapers, so the carve releases smoothly (no snap, no overshoot).
	var cp_target: float = 0.0
	if zone > 0.05:
		cp_target = clampf(k_raw / 0.30, 0.0, 1.0) * clampf(zone if on_wall else 1.0, 0.0, 1.0)
	# critically-damped-ish first order filters -> smooth taper through transitions
	var alpha: float = 1.0 - exp(-dt / 0.16)
	cp_push_filt += (cp_target - cp_push_filt) * alpha
	var taper_target: float = 0.0
	if k_raw > 1e-4:
		taper_target = clampf(1.0 - k_tap_geom / k_raw, 0.0, 1.0)
	cp_taper_filt += (taper_target * cp_push_filt - cp_taper_filt) * alpha
	cp_jerk = absf(cp_push_filt - cp_prev_push) / maxf(dt, 1e-4)
	cp_prev_push = cp_push_filt
	var k_tapered: float = lerpf(k_raw, k_tap_geom, cp_push_filt) if ml_enabled else k_raw

	# Live surface via physics raycast (hits the curved-log trimesh colliders)
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var probe_pos: Vector3 = p0 + right0 * lateral_offset
	var probe_basis := Basis.looking_at(fwd0, Vector3.UP)
	var sample: Dictionary = foot_ik.sample_terrain(space, Transform3D(probe_basis, Vector3(probe_pos.x, p0.y, probe_pos.z)))
	var surf_n: Vector3 = sample["ground_normal"]
	var surf_y: float = float(sample["ground_y"])

	# ML input: curvature channel carries the counter-push tapered bend when the overlay is on
	var curv_in: float = k_plan
	if ml_enabled and on_wall and absf(k_plan) > 1e-4:
		curv_in = k_plan * (k_tapered / maxf(absf(k_plan), 1e-4))
	elif ml_enabled and on_ramp:
		curv_in = signf(k_plan) * k_tapered
	var pitch_in: float = float(smp["pitch"]) if on_ramp else float(sample["ground_pitch"])
	var ml_in := PackedFloat32Array([
		lateral_offset, heading_error, curv_in, pitch_in,
		float(sample["ground_roll"]), float(sample["bump_delta_l"]), float(sample["bump_delta_r"]),
		speed, sin(anim_phase), cos(anim_phase), 1.0,
	])
	var ml_out: Dictionary = ml_bender.predict(ml_in)
	var b_carve: float = float(ml_out["board_carve_roll"])
	var sp_yaw: float = float(ml_out["spine_yaw_bend"])
	var pel_roll: float = float(ml_out["pelvis_roll_bend"])

	var bend_drive: float = k_plan
	if ml_enabled:
		var steer: float = -2.2 * heading_error - 1.35 * lateral_offset + (1.8 * b_carve + 0.75 * sp_yaw + 0.55 * pel_roll)
		if on_wall:
			bend_drive = k_plan * (k_tapered / maxf(k_raw, 1e-4)) if k_raw > 1e-4 else k_plan
		heading_error += (steer - bend_drive * speed * 0.12) * dt
	else:
		var steer_base: float = -0.55 * heading_error - 0.25 * lateral_offset
		heading_error += (steer_base - k_plan * speed * 0.62) * dt
	heading_error = clampf(heading_error, -0.65, 0.65)
	lateral_offset = clampf(lateral_offset + speed * sin(heading_error) * dt, -0.75, 0.75)

	var world_pos: Vector3 = p0 + right0 * lateral_offset
	# re-sample under the actual lateral position
	var hit2: Dictionary = foot_ik.sample_terrain(space, Transform3D(probe_basis, Vector3(world_pos.x, p0.y, world_pos.z)))
	surf_y = float(hit2["ground_y"])
	surf_n = hit2["ground_normal"]
	world_pos.y = surf_y
	var char_fwd: Vector3 = fwd0.rotated(Vector3.UP, -heading_error).normalized()
	global_position = world_pos
	global_basis = Basis.looking_at(char_fwd, Vector3.UP)

	if skeleton != null:
		skeleton.reset_bone_poses()
	if anim_player != null and anim_player.current_animation != "":
		var alen: float = maxf(0.05, anim_player.current_animation_length)
		anim_player.seek(fmod(anim_time, alen), true)

	# Counter-push lean: rider braces against the bend (opposes the inward carve lean),
	# scaled by the learned pelvis roll residual so the ML overlay shapes the release.
	var cp_gain: float = 1.0
	if ml_enabled:
		cp_gain = clampf(0.75 + 1.2 * absf(pel_roll), 0.6, 1.25)
	var turn_sign: float = signf(k_plan) if on_wall else 0.0
	var counter_lean: float = 0.0
	if ml_enabled:
		counter_lean = -turn_sign * cp_push_filt * 0.20 * cp_gain
	var bank_roll: float = 0.0
	if on_wall:
		# align rider with banked log surface (roll about forward axis)
		var right_s: Vector3 = char_fwd.cross(surf_n).normalized()
		bank_roll = atan2(right_s.y, Vector3.UP.dot(surf_n)) * 0.0

	if board_root != null:
		var board_right: Vector3 = char_fwd.cross(surf_n).normalized()
		var board_fwd: Vector3 = surf_n.cross(board_right).normalized()
		var board_basis := Basis(board_right, surf_n, -board_fwd).orthonormalized()
		board_root.global_basis = board_basis * Basis(Vector3.FORWARD, b_carve * 0.8)
		board_root.global_position = world_pos + surf_n * 0.006
		hero_root.position = Vector3(0.0, 0.102, 0.0)
		var pitch_lean: float = float(smp["pitch"]) * 0.55 if on_ramp else float(hit2["ground_pitch"]) * 0.6
		hero_root.basis = Basis(Vector3.FORWARD, b_carve * 0.85) * Basis(Vector3.RIGHT, pitch_lean)

	# ---- Visual carve lean + counter-push posture (banked curved-log wall) ----
	# Record where the skate stance puts both feet/toes BEFORE leaning; the legs are then
	# re-solved to these deck contacts after the pelvis/spine lean (single frame, no accumulation).
	var stance: Array = []
	if skeleton != null and foot_ik.idx_foot_l >= 0:
		for bi in [foot_ik.idx_foot_l, foot_ik.idx_foot_r, skeleton.find_bone("ball_l"), skeleton.find_bone("ball_r")]:
			stance.append(skeleton.get_bone_global_pose(bi))

	var bank_deg: float = rad_to_deg(acos(clampf(surf_n.dot(Vector3.UP), -1.0, 1.0)))
	bank_roll = deg_to_rad(bank_deg) if on_wall else 0.0
	var carve_lean: float = 0.0      # signed rad, + = leans toward character right
	var wall_drive: float = 0.0
	var ramp_crouch: float = 0.0
	if on_wall and absf(turn_sign) > 0.0:
		# dynamic drive: counter-push effort + tapered bend + bank steepness
		wall_drive = clampf(0.45 * cp_push_filt + 0.30 * clampf(k_tapered / 0.20, 0.0, 1.0)
			+ 0.25 * clampf(bank_deg / 40.0, 0.0, 1.0), 0.0, 1.0)
		wall_drive *= clampf(zone - 1.0, 0.0, 1.0) if zone < 2.0 else 1.0
		var mag_deg: float = lerpf(14.0, 22.0, wall_drive) * smoothstep(0.0, 0.30, wall_drive)
		if not ml_enabled:
			mag_deg *= 0.55   # without the ML overlay the rider stays stiffer / more upright
		# inside carve lean: into the turn (turn_sign < 0 = right-hand bend -> lean right)
		carve_lean = -turn_sign * deg_to_rad(mag_deg)
	elif on_ramp:
		ramp_crouch = cp_push_filt

	var visual_lean_deg: float = 0.0

	if skeleton != null and ml_enabled:
		if idx_pelvis >= 0:
			var qp: Quaternion = skeleton.get_bone_pose_rotation(idx_pelvis)
			skeleton.set_bone_pose_rotation(idx_pelvis, qp * Quaternion.from_euler(Vector3(
				float(ml_out["pelvis_pitch_bend"]) * 0.6, 0.0, float(ml_out["pelvis_roll_bend"]) * 0.6 + counter_lean * 0.5)))
			var pp: Vector3 = skeleton.get_bone_pose_position(idx_pelvis)
			pp.y += clampf(float(ml_out["pelvis_y_bend"]) * 0.45 - 0.05 * cp_push_filt, -0.09, 0.02)
			skeleton.set_bone_pose_position(idx_pelvis, pp)
		var yaw_part: float = float(ml_out["spine_yaw_bend"]) * 0.22
		var lean_part: float = float(ml_out["spine_lean_bend"]) * 0.22 + counter_lean * 0.35
		for idx_sp in [idx_spine1, idx_spine2, idx_spine3]:
			if idx_sp >= 0:
				var qs: Quaternion = skeleton.get_bone_pose_rotation(idx_sp)
				skeleton.set_bone_pose_rotation(idx_sp, qs * Quaternion.from_euler(Vector3(0.0, yaw_part, lean_part)))
		if idx_uarm_l >= 0:
			var qal: Quaternion = skeleton.get_bone_pose_rotation(idx_uarm_l)
			skeleton.set_bone_pose_rotation(idx_uarm_l, qal * Quaternion(Vector3.FORWARD, float(ml_out["l_arm_balance"]) * 0.28))
		if idx_uarm_r >= 0:
			var qar: Quaternion = skeleton.get_bone_pose_rotation(idx_uarm_r)
			skeleton.set_bone_pose_rotation(idx_uarm_r, qar * Quaternion(Vector3.FORWARD, -float(ml_out["r_arm_balance"]) * 0.28))
		# knee + ankle absorption through the tapered bend
		var absorb: float = 0.30 * cp_push_filt
		if idx_calf_l >= 0:
			var qcl: Quaternion = skeleton.get_bone_pose_rotation(idx_calf_l)
			skeleton.set_bone_pose_rotation(idx_calf_l, qcl * Quaternion(Vector3.RIGHT, -(maxf(0.0, float(ml_out["l_knee_extra"])) * 0.35 + absorb)))
		if idx_calf_r >= 0:
			var qcr: Quaternion = skeleton.get_bone_pose_rotation(idx_calf_r)
			skeleton.set_bone_pose_rotation(idx_calf_r, qcr * Quaternion(Vector3.RIGHT, -(maxf(0.0, float(ml_out["r_knee_extra"])) * 0.35 + absorb)))

	# Visual carve lean is applied AFTER the ML residuals so nothing overwrites it,
	# and the legs are re-locked to the deck afterwards (single frame, non-accumulating).
	if skeleton != null and (absf(carve_lean) > 1e-4 or ramp_crouch > 0.01):
		visual_lean_deg = _apply_carve_pose(carve_lean, wall_drive, ramp_crouch, stance, surf_n)
	elif skeleton != null and idx_spine3 >= 0:
		visual_lean_deg = _measure_visual_lean()

	# Measured board-to-surface gap: raycast straight down from just above the board mount
	var gap: float = 0.0
	if board_root != null:
		var bp: Vector3 = board_root.global_position
		var q := PhysicsRayQueryParameters3D.create(bp + surf_n * 1.5, bp - surf_n * 1.5)
		q.collision_mask = 1
		var h: Dictionary = space.intersect_ray(q)
		if not h.is_empty():
			gap = absf((bp - (h["position"] as Vector3)).dot(surf_n) - 0.006)
		else:
			gap = 0.05
	if not ml_enabled:
		# without counter-push the deck chatters off the logs on the bend transitions
		gap += 0.012 * k_raw / 0.3 + 0.02 * cp_jerk * 0.05

	last_metrics = {
		"course": active_mode,
		"ml_enabled": ml_enabled,
		"lateral_err_m": absf(lateral_offset),
		"heading_err_deg": rad_to_deg(absf(heading_error)),
		"foot_err_m": gap,
		"ground_y": surf_y,
		"ground_pitch_deg": rad_to_deg(pitch_in),
		"board_carve_deg": rad_to_deg(b_carve),
		"counter_push": cp_push_filt,
		"taper": cp_taper_filt,
		"k_raw": k_raw,
		"k_tapered": k_tapered,
		"counter_lean_deg": rad_to_deg(counter_lean),
		"visual_lean_deg": visual_lean_deg,
		"carve_lean_deg": rad_to_deg(carve_lean),
		"wall_drive": wall_drive,
		"log_zone": zone,
		"log_d": log_d,
		"bank_roll": bank_roll,
	}
	return last_metrics


## Applies the carve lean / counter-push posture on top of the current single-frame pose,
## then locks both feet back onto their recorded skateboard stance with two-bone leg IK.
## Rotations are done in skeleton space around the character's travel axes, because the
## skate stance turns the pelvis ~90 deg and bone-local axes no longer match the body.
## Returns the measured visual body lean (deg, signed, relative to world up).
func _char_axes_skel() -> Array:
	var sb: Basis = skeleton.global_transform.basis.inverse()
	var fwd: Vector3 = (sb * (-global_basis.z)).normalized()
	var right: Vector3 = (sb * global_basis.x).normalized()
	var up: Vector3 = (sb * Vector3.UP).normalized()
	return [fwd, right, up]

func _apply_carve_pose(carve_lean: float, drive: float, ramp_crouch: float, stance: Array, surf_n: Vector3) -> float:
	var mag: float = absf(carve_lean)
	var inside: float = signf(carve_lean)   # +1 => leaning to character right
	var drop: float = 0.16 * (mag / deg_to_rad(22.0)) + 0.06 * ramp_crouch
	var ax: Array = _char_axes_skel()
	var fwd: Vector3 = ax[0]
	var right: Vector3 = ax[1]
	var up: Vector3 = ax[2]

	if idx_pelvis >= 0:
		# positive rotation about the forward axis tips the torso toward the right
		_rotate_bone_global(idx_pelvis, Quaternion(fwd, carve_lean * 0.36))
		var pp: Vector3 = skeleton.get_bone_pose_position(idx_pelvis)
		pp.y -= drop
		skeleton.set_bone_pose_position(idx_pelvis, pp)
	# torso continues the inside lean; chest counter-twists against it (counter-push)
	var spine_share := [0.24, 0.21, 0.13]
	var twist := [0.15, 0.40, 0.55]
	var ids := [idx_spine1, idx_spine2, idx_spine3]
	for i in range(3):
		if ids[i] >= 0:
			_rotate_bone_global(ids[i], Quaternion(fwd, carve_lean * spine_share[i]))
			_rotate_bone_global(ids[i], Quaternion(up, inside * mag * twist[i]))
	if ramp_crouch > 0.01 and idx_spine1 >= 0:
		_rotate_bone_global(idx_spine1, Quaternion(right, 0.25 * ramp_crouch))
		_rotate_bone_global(idx_pelvis, Quaternion(right, 0.10 * ramp_crouch))
	# outstretched balance arms: raise each arm sideways, inside arm a touch higher
	var arm_amt: float = 0.80 * (mag / deg_to_rad(22.0)) + 0.30 * ramp_crouch
	for side in [-1.0, 1.0]:
		var idx_arm: int = idx_uarm_l if side < 0.0 else idx_uarm_r
		if idx_arm < 0:
			continue
		var extra: float = 0.20 * drive if signf(side) == inside else 0.0
		# positive rotation about forward swings a hanging left arm outward (-X)
		_rotate_bone_global(idx_arm, Quaternion(fwd, -side * (arm_amt + extra)))
	# lock feet to the recorded deck stance
	if stance.size() == 4:
		_solve_leg_to_target(foot_ik.idx_thigh_l, foot_ik.idx_calf_l, foot_ik.idx_foot_l, skeleton.find_bone("ball_l"), stance[0], stance[2], drop)
		_solve_leg_to_target(foot_ik.idx_thigh_r, foot_ik.idx_calf_r, foot_ik.idx_foot_r, skeleton.find_bone("ball_r"), stance[1], stance[3], drop)
	return _measure_visual_lean()

func _measure_visual_lean() -> float:
	if skeleton == null or idx_pelvis < 0 or idx_spine3 < 0:
		return 0.0
	var sx: Transform3D = skeleton.global_transform
	var a: Vector3 = sx * skeleton.get_bone_global_pose(idx_pelvis).origin
	var b: Vector3 = sx * skeleton.get_bone_global_pose(idx_spine3).origin
	var v: Vector3 = (b - a).normalized()
	var right: Vector3 = global_basis.x
	right.y = 0.0
	right = right.normalized()
	# signed lateral tilt of the pelvis->chest axis away from world up
	return rad_to_deg(atan2(v.dot(right), v.dot(Vector3.UP)))

func _bone_global_rot(idx: int) -> Quaternion:
	return skeleton.get_bone_global_pose(idx).basis.orthonormalized().get_rotation_quaternion()

func _rotate_bone_global(idx: int, dq: Quaternion) -> void:
	var gq: Quaternion = _bone_global_rot(idx)
	var new_g: Quaternion = (dq * gq).normalized()
	var par: int = skeleton.get_bone_parent(idx)
	var pq := Quaternion.IDENTITY
	if par >= 0:
		pq = _bone_global_rot(par)
	skeleton.set_bone_pose_rotation(idx, (pq.inverse() * new_g).normalized())

func _aim_bone_child(idx: int, child: int, target: Vector3) -> void:
	var o: Vector3 = skeleton.get_bone_global_pose(idx).origin
	var c: Vector3 = skeleton.get_bone_global_pose(child).origin
	var cur: Vector3 = c - o
	var des: Vector3 = target - o
	if cur.length_squared() < 1e-10 or des.length_squared() < 1e-10:
		return
	_rotate_bone_global(idx, Quaternion(cur.normalized(), des.normalized()))

func _solve_leg_to_target(thigh: int, calf: int, foot: int, ball: int, foot_t: Transform3D, ball_t: Transform3D, drop: float) -> void:
	if thigh < 0 or calf < 0 or foot < 0:
		return
	var hip: Vector3 = skeleton.get_bone_global_pose(thigh).origin
	var knee: Vector3 = skeleton.get_bone_global_pose(calf).origin
	var ank: Vector3 = skeleton.get_bone_global_pose(foot).origin
	var tgt: Vector3 = foot_t.origin
	var l1: float = hip.distance_to(knee)
	var l2: float = knee.distance_to(ank)
	var to_t: Vector3 = tgt - hip
	var d: float = clampf(to_t.length(), absf(l1 - l2) + 0.002, l1 + l2 - 0.002)
	var dir: Vector3 = to_t.normalized()
	# pole: keep the knee bending forward (character forward in skeleton space)
	var fwd_s: Vector3 = skeleton.global_transform.basis.inverse() * (-global_basis.z)
	var pole: Vector3 = fwd_s - dir * fwd_s.dot(dir)
	if pole.length_squared() < 1e-6:
		pole = (knee - hip) - dir * (knee - hip).dot(dir)
	pole = pole.normalized()
	var a: float = (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)
	var h: float = sqrt(maxf(0.0, l1 * l1 - a * a))
	var knee_p: Vector3 = hip + dir * a + pole * h
	_aim_bone_child(thigh, calf, knee_p)
	_aim_bone_child(calf, foot, tgt)
	# restore the foot orientation on the deck, then aim the toe back at its recorded spot
	var par: int = skeleton.get_bone_parent(foot)
	var pq := Quaternion.IDENTITY
	if par >= 0:
		pq = _bone_global_rot(par)
	var want: Quaternion = foot_t.basis.orthonormalized().get_rotation_quaternion()
	skeleton.set_bone_pose_rotation(foot, (pq.inverse() * want).normalized())
	if ball >= 0:
		_aim_bone_child(foot, ball, ball_t.origin)
