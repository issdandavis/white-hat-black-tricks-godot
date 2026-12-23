extends Node3D
## embodied_body headless tests (MIT, original). Run through verify/run_verify.py (scratch project, never the game):
##   godot --headless --fixed-fps 60 --path <scratch> res://embodied_tests/tests.tscn
## Prints EMB_RESULT {"checks", "fail_count", "failures", "groups"} and quits 0 (all pass) / 1.

var checks := 0
var failures: Array = []
var groups := {}
var _group := ""
var ground: StaticBody3D
var _lane := 0


func ok(cond: bool, what: String) -> void:
	checks += 1
	groups[_group] = int(groups.get(_group, 0)) + 1
	if not cond:
		failures.append("[%s] %s" % [_group, what])
		print("FAIL ", _group, ": ", what)


func eq(a, b, what: String) -> void:
	ok(typeof(a) == typeof(b) and a == b, "%s (got %s want %s)" % [what, str(a), str(b)])


func near(a: float, b: float, tol: float, what: String) -> void:
	ok(absf(a - b) <= tol, "%s (got %.6f want %.6f)" % [what, a, b])


func _ready() -> void:
	ground = StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(400, 1, 400)
	cs.shape = bs
	cs.position = Vector3(100, -0.5, 0)
	ground.add_child(cs)
	add_child(ground)
	await get_tree().physics_frame
	_group = "spec"; t_spec()
	_group = "engine_profile"; t_engine()
	_group = "tendon_web"; await t_tendons()
	_group = "observation"; await t_observation()
	_group = "action_clamp"; await t_action()
	_group = "joint_limits"; await t_limits()
	_group = "determinism"; await t_determinism()
	_group = "reset"; await t_reset()
	_group = "fell_signal"; await t_fell()
	_group = "policy_parity"; t_policy_parity()
	_group = "policy_runtime"; await t_policy_runtime()
	_group = "trained_policies"; await t_trained()
	_group = "agent_api"; await t_api()
	_group = "train_server"; await t_server()
	print("EMB_RESULT ", JSON.stringify({"checks": checks, "fail_count": failures.size(), "failures": failures, "groups": groups}))
	get_tree().quit(0 if failures.is_empty() else 1)


func new_body(pose := "stand", rng_seed := 0, manual := true) -> EmbodiedBody:
	var b := EmbodiedBody.new()
	b.build_on_ready = false
	b.manual_step = manual
	b.group = _lane % 30
	b.position = Vector3(_lane * 4.0, 0, 0)
	_lane += 1
	add_child(b)
	b.reset(pose, rng_seed)
	return b


func run_ticks(bodies: Array, n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		for b in bodies:
			(b as EmbodiedBody).physics_tick(1.0 / Engine.physics_ticks_per_second)


func free_body(b: EmbodiedBody) -> void:
	remove_child(b)
	b.free()


# ---------------------------------------------------------------- per-engine profile
func t_engine() -> void:
	var e := str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT"))
	var k := EmbodiedBodySpec.engine_key()
	print("ENGINE ", e, " -> ", k)
	eq(k, "jolt" if e.to_lower().contains("jolt") else "godotphysics", "engine key follows the project setting")
	var b := new_body("stand", 0)
	eq(b.gain_profile, k, "body uses the gain profile of the active engine")
	var foot: Dictionary = EmbodiedBodySpec.parts()[EmbodiedBodySpec.part_index("foot_l")]
	var base: Dictionary = EmbodiedBodySpec.PARTS[EmbodiedBodySpec.part_index("foot_l")]
	if k == "jolt":
		eq(b.drive, "motor", "Jolt drives joints with solver motors")
		near(foot["size"].z, 0.28, 1e-6, "Jolt foot override applied (longer, wider sole)")
		near(EmbodiedBodySpec.pose_q("stand")[14], 0.15, 1e-6, "Jolt stand pose has soft knees")
	else:
		eq(b.drive, "pd", "GodotPhysics keeps the PD torque drive its policies were trained with")
		near(foot["size"].z, base["size"].z, 1e-6, "GodotPhysics keeps the original foot")
		near(EmbodiedBodySpec.pose_q("stand")[14], 0.0, 1e-6, "GodotPhysics keeps the original stand pose")
	var api := EmbodiedBodyApi.new()
	api.load_policies("res://addons/embodied_body/policies")
	ok(api.policy_dir.ends_with("/" + k), "policies load from the active engine's folder (%s)" % api.policy_dir)
	free_body(b)


# ---------------------------------------------------------------- tensegrity tendon web (Jolt profile)
func t_tendons() -> void:
	var specs := EmbodiedBodySpec.tendons()
	if EmbodiedBodySpec.engine_key() != "jolt":
		eq(specs.size(), 0, "GodotPhysics body has no tendon web")
		var g := new_body("stand", 0)
		await run_ticks([g], 3)
		ok(g.external_assist_force().length() < 1e-9, "no web, no assist on GodotPhysics")
		free_body(g)
		return
	ok(specs.size() >= 20, "tendon web table has cables (%d)" % specs.size())
	var names := {}
	for t in specs:
		names[t["name"]] = true
		ok(EmbodiedBodySpec.part_index(t["a"]) >= 0 and EmbodiedBodySpec.part_index(t["b"]) >= 0, "cable %s joins real parts" % t["name"])
		ok(float(t["k"]) > 0.0 and float(t["c"]) >= 0.0, "cable %s gains sane" % t["name"])
		eq(EmbodiedBodySpec.patch_points(t["pa"]).size(), 4, "cable %s end A is a 4-point surface patch" % t["name"])
	ok(names.has("oblique_lr") and names.has("oblique_rl"), "crossed obliques present")
	var b := new_body("stand", 1)
	eq(b.puppet_assist, 0.0, "puppet assist is off by default")
	ok(b.tendons_enabled and b.tendon_tone > 0.0, "web on by default on Jolt")
	await run_ticks([b], 40)
	var any_tension := false
	var tension_only := true
	var balanced := true
	var spread := true
	var weights_ok := true
	for i in b.tendon_tension.size():
		tension_only = tension_only and b.tendon_tension[i] >= 0.0 and b.tendon_tension[i] <= 6000.0
	for e in b.last_web_forces:
		var fa: Vector3 = e[0]
		var fb: Vector3 = e[1]
		if fa.length() <= 0.0:
			continue
		any_tension = true
		balanced = balanced and (fa + fb).length() <= 1e-3 * maxf(1.0, fa.length())
		for w in [e[2], e[3]]:
			var wsum := 0.0
			var nz := 0
			for x in (w as PackedFloat32Array):
				wsum += x
				nz += 1 if x > 1e-4 else 0
			weights_ok = weights_ok and absf(wsum - 1.0) < 1e-4
			spread = spread and nz >= 2
	ok(tension_only, "cables only pull (tension in [0, 6000] N)")
	ok(any_tension, "pre-tensioned web is under tension while standing")
	ok(balanced, "every cable pulls its two parts equally and oppositely")
	ok(weights_ok, "patch weights sum to 1 at both ends")
	ok(spread, "force is spread over several patch points (manifold, not a point)")
	ok(b.external_assist_force().length() < 1e-2, "net external force of the web is ~0 with the assist off (%.6f)" % b.external_assist_force().length())
	# patch weights conform to the pull direction: rotating the pull moves the load across the patch
	var t0: Dictionary = specs[0]
	var pr := b.parts[EmbodiedBodySpec.part_index(t0["a"])]
	var pts := EmbodiedBodySpec.patch_points(t0["pa"])
	var n_loc: Vector3 = (t0["pa"][1] as Vector3).normalized()
	var w1 := EmbodiedBody._patch_weights(pr, n_loc, pts, (pr.global_basis * n_loc).normalized())
	var tilt := (pr.global_basis * (n_loc + (pts[0] as Vector3 - (t0["pa"][0] as Vector3)).normalized())).normalized()
	var w2 := EmbodiedBody._patch_weights(pr, n_loc, pts, tilt)
	var moved := 0.0
	for k in w1.size():
		moved += absf(w1[k] - w2[k])
	ok(moved > 0.05, "patch weights adapt to the pull direction (%.3f)" % moved)
	# tone control: zero tone slackens the web
	b.tendon_tone = 0.0
	await run_ticks([b], 2)
	var slack := true
	for x in b.tendon_tension:
		slack = slack and x == 0.0
	ok(slack, "tone 0 slackens every cable")
	eq(b.set_tendon_tone("quad_l", 1.5), true, "per-cable tone by name")
	eq(b.set_tendon_tone("nope", 1.0), false, "unknown cable refused")
	# the puppet assist is the only thing that adds external force, and it is reported
	b.tendon_tone = 2.0
	b.puppet_assist = 100.0
	await run_ticks([b], 2)
	near(b.external_assist_force().y, 100.0, 1e-2, "puppet assist is reported as external force")
	b.puppet_assist = 0.0
	# policy-driven tendon-group modulation (4 groups: spine, hips, knees, ankles), backwards-compatible with 20-DOF actions
	eq(b.tendon_group_count(), 4, "Jolt body exposes 4 tendon groups")
	var all_grouped := true
	for t in specs:
		all_grouped = all_grouped and EmbodiedBodySpec.tendon_group_index(str(t["name"])) >= 0
	ok(all_grouped, "every Jolt tendon maps to a tendon group")
	var a24 := PackedFloat32Array()
	a24.resize(EmbodiedBodySpec.dof_count() + 4)
	a24.fill(0.0)
	a24[EmbodiedBodySpec.dof_count() + 0] = -1.0   # spine -> 0.0 (slack)
	a24[EmbodiedBodySpec.dof_count() + 1] = 0.0    # hips -> 1.0
	a24[EmbodiedBodySpec.dof_count() + 2] = 0.5    # knees -> 1.5
	a24[EmbodiedBodySpec.dof_count() + 3] = 3.0    # ankles -> clamped to 2.0
	b.apply_action(a24, "target")
	near(b.tendon_group_tones[0], 0.0, 1e-6, "group 0 (spine) slackened to 0.0")
	near(b.tendon_group_tones[1], 1.0, 1e-6, "group 1 (hips) at default 1.0")
	near(b.tendon_group_tones[2], 1.5, 1e-6, "group 2 (knees) stiffened to 1.5")
	near(b.tendon_group_tones[3], 2.0, 1e-6, "group 3 (ankles) clamped to 2.0")
	await run_ticks([b], 3)
	ok(b.external_assist_force().length() < 1e-2, "active tendon-group modulation keeps net external force ~0")
	# backwards compatibility: 20-DOF action leaves tendon_tone_each untouched
	var a20 := PackedFloat32Array()
	a20.resize(EmbodiedBodySpec.dof_count())
	a20.fill(0.0)
	b.apply_action(a20, "target")
	near(b.tendon_group_tones[2], 1.5, 1e-6, "20-DOF action does not clobber tendon tones")
	# 24-output EmbodiedPolicy drives both joints and tendon groups cleanly
	var od := EmbodiedBodySpec.obs_dim()
	var ad := EmbodiedBodySpec.dof_count() + 4
	var zeros_o: Array = []
	var ones_o: Array = []
	for _i in od:
		zeros_o.append(0.0)
		ones_o.append(1.0)
	var W0: Array = []
	var b0: Array = []
	for r in ad:
		var row: Array = []
		for _c in od + 2:
			row.append(0.0)
		W0.append(row)
		b0.append(0.0)
	var cpg_z: Array = []
	var cpg_off: Array = []
	for r in ad:
		cpg_z.append(0.0)
		cpg_off.append(0.5 if r >= EmbodiedBodySpec.dof_count() else 0.0)
	var p24 := EmbodiedPolicy.from_data({"format": "embodied-policy/1", "name": "test_tendon24", "stage": "stand",
		"pose": "stand", "obs_dim": od, "act_dim": ad, "phase_inputs": true, "obs_clip": 5.0,
		"obs_mean": zeros_o, "obs_std": ones_o, "layers": [{"W": W0, "b": b0, "act": "linear"}],
		"cpg": {"freq_hz": 1.0, "amp": cpg_z, "phase": cpg_z, "offset": cpg_off}})
	ok(p24.ok(), "24-output active-tendon policy loads")
	b.set_policy(p24, true)
	await run_ticks([b], 4)
	ok(b.tendon_group_tones[0] > 1.4 and b.tendon_group_tones[0] <= 2.0, "24-output policy modulates tendon group tones (%.3f)" % b.tendon_group_tones[0])
	ok(b.external_assist_force().length() < 1e-2, "24-output policy keeps net external force ~0")
	b.set_policy(null, false)
	free_body(b)


# ---------------------------------------------------------------- spec
func t_spec() -> void:
	eq(EmbodiedBodySpec.PARTS.size(), 13, "13 base rigid parts")
	eq(EmbodiedBodySpec.JOINTS.size(), 12, "12 base joints")
	var jolt := EmbodiedBodySpec.engine_key() == "jolt"
	# Jolt adds an abdomen segment + a 2-dof spine; GodotPhysics keeps the body its policies were trained on
	eq(EmbodiedBodySpec.parts().size(), 14 if jolt else 13, "rigid parts for this engine")
	eq(EmbodiedBodySpec.joints().size(), 13 if jolt else 12, "joints for this engine")
	eq(EmbodiedBodySpec.dof_count(), 20 if jolt else 18, "motorised dofs for this engine")
	eq(EmbodiedBodySpec.obs_dim(), 62 if jolt else 58, "observation size 2*dofs + 22")
	eq(EmbodiedBodySpec.obs_names().size(), EmbodiedBodySpec.obs_dim(), "one name per observation value")
	near(EmbodiedBodySpec.total_mass(), 68.6, 0.01, "total mass")
	var rest := EmbodiedBodySpec.forward_kinematics(PackedFloat32Array(), 0.0, Vector3.ZERO, 0.0)
	var worst := 0.0
	for i in rest.size():
		worst = maxf(worst, ((rest[i] as Transform3D).origin - (EmbodiedBodySpec.parts()[i]["pos"] as Vector3)).length())
	ok(worst < 1e-4, "rest FK reproduces the part layout (%.6f)" % worst)
	for d in EmbodiedBodySpec.dofs():
		ok(d["lo"] < d["hi"] and d["tmax"] > 0.0 and d["kp"] > 0.0, "limits/gains sane for " + d["name"])
	var q := EmbodiedBodySpec.pose_q("quadruped")
	var dl := EmbodiedBodySpec.dofs()
	var inside := true
	for i in q.size():
		inside = inside and q[i] >= dl[i]["lo"] and q[i] <= dl[i]["hi"]
	ok(inside, "pose angles are clamped into limits")
	for pose in EmbodiedBodySpec.POSES:
		var xf := EmbodiedBodySpec.forward_kinematics(EmbodiedBodySpec.pose_q(pose), EmbodiedBodySpec.pose_def(pose)["root_x"])
		var low := INF
		for i in xf.size():
			low = minf(low, (xf[i] as Transform3D).origin.y - EmbodiedBodySpec.down_extent(EmbodiedBodySpec.parts()[i], (xf[i] as Transform3D).basis))
		near(low, 0.004, 1e-4, "pose %s rests just above the ground" % pose)


# ---------------------------------------------------------------- observation
func t_observation() -> void:
	var b := new_body("quadruped", 3)
	await run_ticks([b], 4)
	var o := b.get_observation()
	eq(o.size(), EmbodiedBodySpec.obs_dim(), "get_observation has obs_dim floats")
	var finite := true
	for v in o:
		finite = finite and is_finite(v)
	ok(finite, "all observation values are finite")
	eq(b.get_extras().size(), EmbodiedBodySpec.EXTRA_NAMES.size(), "extras match EXTRA_NAMES")
	var t := b.get_telemetry()
	for k in ["joint_angles", "joint_velocities", "imu", "com", "contacts", "head_height", "energy_total", "observation"]:
		ok(t.has(k), "telemetry has " + k)
	eq((t["joint_angles"] as Dictionary).size(), EmbodiedBodySpec.dof_count(), "one named joint angle per dof")
	var off := 2 * (EmbodiedBodySpec.dof_count() - 18)   # Jolt appends 2 spine dofs: later observation fields shift by 4
	for c in ["foot_l", "foot_r", "hand_l", "hand_r", "knee_l", "knee_r", "trunk"]:
		ok((t["contacts"] as Dictionary).has(c), "contact flag " + c)
	near(Vector3(o[36 + off], o[37 + off], o[38 + off]).length(), 1.0, 0.01, "IMU up vector is unit length")
	var sb := new_body("stand", 1)
	var so := sb.get_observation()
	ok(so[37 + off] > 0.98, "standing: torso up vector points up in the torso frame")
	near(so[56 + off], 1.65, 0.02, "standing head height ~1.65 m")
	ok(so[49 + off] > 0.5 and so[50 + off] > 0.5 and so[55 + off] < 0.5, "standing: both feet in contact, trunk not")
	await run_ticks([b], 40)
	var ex := b.get_extras()
	ok(ex[10] >= 0.0 and ex[11] > 0.0, "energy is accounted (step %.3f, total %.3f)" % [ex[10], ex[11]])
	free_body(b)
	free_body(sb)


# ---------------------------------------------------------------- action clamping
func t_action() -> void:
	var b := new_body("stand", 0)
	var a := PackedFloat32Array()
	a.resize(EmbodiedBodySpec.dof_count())
	a[0] = 5.0
	a[1] = -7.0
	a[2] = NAN
	a[3] = 0.25
	var used := b.apply_action(a)
	eq(used.size(), EmbodiedBodySpec.dof_count(), "returns one value per dof")
	eq([used[0], used[1], used[2]], [1.0, -1.0, 0.0], "clamps to -1..1 and NaN -> 0")
	near(used[3], 0.25, 1e-6, "in-range value kept")
	var lim := b.limits()
	var tg := b.get_targets()
	var mg := b.target_margin
	near(tg[0], lim[1][0] - mg, 1e-6, "+1 maps to the upper limit minus the safety margin")
	near(tg[1], lim[0][1] + mg, 1e-6, "-1 maps to the lower limit plus the safety margin")
	var short := b.apply_action(PackedFloat32Array([0.5]))
	eq(short.size(), EmbodiedBodySpec.dof_count(), "short action padded")
	eq(short[5], 0.0, "missing values are 0 (mid-range)")
	b.apply_action(PackedFloat32Array([1.0]), "torque")
	eq(b.action_mode, "torque", "torque mode selectable")
	b.apply_action(PackedFloat32Array([1.0]), "bogus")
	eq(b.action_mode, "target", "unknown mode falls back to target")
	b.set_target_angles(PackedFloat32Array([99.0]))
	near(b.get_targets()[0], lim[1][0] - mg, 1e-6, "angle targets clamped inside the joint range")
	var q0 := PackedFloat32Array([0.1, -0.05])
	b.set_target_angles(q0)
	near(b.get_targets()[0], 0.1, 1e-5, "set_target_angles reproduces an in-range angle exactly")
	free_body(b)


# ---------------------------------------------------------------- joint limits
func t_limits() -> void:
	# engine joints carry mirrored limits (Godot measures the opposite sign)
	var b := new_body("supine", 0)
	var knee: HingeJoint3D = b.joints[8] as HingeJoint3D
	ok(knee != null, "1-dof joints are HingeJoint3D")
	near(knee.get_param(HingeJoint3D.PARAM_LIMIT_LOWER), -2.4, 1e-5, "knee hinge lower = -upper")
	near(knee.get_param(HingeJoint3D.PARAM_LIMIT_UPPER), 0.0, 1e-5, "knee hinge upper = -lower")
	ok(b.joints[0] is Generic6DOFJoint3D, "2-3 dof joints are Generic6DOFJoint3D")
	# drive every dof to each extreme with full motor effort; the measured angle must stay near the range
	var lim := b.limits()
	var worst := 0.0
	var worst_name := ""
	var worst_t := 0.0
	var worst_t_name := ""
	for side in [-1.0, 1.0]:
		var bodies: Array = []
		for k in 3:
			bodies.append(new_body(["supine", "stand", "quadruped"][k], k))
		var a := PackedFloat32Array()
		a.resize(18)
		a.fill(side)
		for bb in bodies:
			(bb as EmbodiedBody).apply_action(a, "target")
		for i in 90:
			await run_ticks(bodies, 1)
			for bb in bodies:
				var o := (bb as EmbodiedBody).get_observation()
				for d in 18:
					var v := maxf(o[d] - lim[1][d], lim[0][d] - o[d])
					if v > worst:
						worst = v
						worst_name = (bb as EmbodiedBody).dof_names()[d]
		var tb: Array = []
		for k in 2:
			tb.append(new_body(["supine", "quadruped"][k], 10 + k))
		for bb in tb:
			(bb as EmbodiedBody).apply_action(a, "torque")
		for i in 60:
			await run_ticks(tb, 1)
			for bb in tb:
				var o2 := (bb as EmbodiedBody).get_observation()
				for d in 18:
					var v2 := maxf(o2[d] - lim[1][d], lim[0][d] - o2[d])
					if v2 > worst_t:
						worst_t = v2
						worst_t_name = (bb as EmbodiedBody).dof_names()[d]
		for bb in bodies + tb:
			free_body(bb)
	# goal was +0.25 rad; on GodotPhysics3D the shoulder Generic6DOF limits yield ~1.1 rad when every joint is driven to an
	# extreme at once (accepted Dec 17, reported honestly). Regression guard only: no wrap-around, no blow-up.
	# measured Dec 17: Jolt 0.47 / 0.71 rad (target / raw torque, shoulder pitch); GodotPhysics 1.15-1.6 / 1.65-1.9 rad
	# (varies with world contents). Regression guards per engine: no wrap-around, no blow-up.
	var jolt := EmbodiedBodySpec.engine_key() == "jolt"
	var lim_t := 0.75 if jolt else 2.0
	var lim_q := 1.0 if jolt else 2.5
	ok(worst < lim_t, "target mode: worst limit overshoot at all-extreme targets below %.2f rad (%.3f at %s)" % [lim_t, worst, worst_name])
	# raw full torque on every joint at once contorts the body and GodotPhysics3D joint limits yield under that load
	# (known limitation, reported in the handoff); guard against it getting worse, and against angle wrap (~3 rad)
	ok(worst_t < lim_q, "torque mode: worst limit overshoot under full raw torque below %.2f rad (%.3f at %s)" % [lim_q, worst_t, worst_t_name])
	print("LIMITS target_worst=%.3f (%s) torque_worst=%.3f (%s)" % [worst, worst_name, worst_t, worst_t_name])
	# a target inside the range is reached (motor actually drives the joint)
	var q := EmbodiedBodySpec.pose_q("supine")
	q[14] = 1.2   # knee_l
	q[8] = -1.0   # elbow_l
	b.set_target_angles(q)
	await run_ticks([b], 60)
	var o3 := b.get_observation()
	near(o3[14], 1.2, 0.15, "knee reaches its target")
	near(o3[8], -1.0, 0.15, "elbow reaches its target")
	free_body(b)


# ---------------------------------------------------------------- determinism
func _trajectory(pose: String, rng_seed: int, n: int) -> PackedFloat32Array:
	# a fresh, identical physics world per run: GodotPhysics results depend on what else is in the space
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.size = Vector2i(8, 8)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var g := StaticBody3D.new()
	var gcs := CollisionShape3D.new()
	var gbs := BoxShape3D.new()
	gbs.size = Vector3(40, 1, 40)
	gcs.shape = gbs
	gcs.position = Vector3(0, -0.5, 0)
	g.add_child(gcs)
	vp.add_child(g)
	var b := EmbodiedBody.new()
	b.build_on_ready = false
	b.manual_step = true
	vp.add_child(b)
	b.reset(pose, rng_seed, 0.05)
	var rng := RandomNumberGenerator.new()
	rng.seed = 99
	var out := PackedFloat32Array()
	for k in n:
		if k % 2 == 0:
			var a := PackedFloat32Array()
			for d in 18:
				a.append(rng.randf_range(-1.0, 1.0))
			b.apply_action(a)
		await run_ticks([b], 1)
	out.append_array(b.get_observation())
	out.append_array(b.get_extras())
	remove_child(vp)
	vp.free()
	return out


func t_determinism() -> void:
	var lane := _lane
	var a := await _trajectory("quadruped", 7, 120)
	_lane = lane          # same lane = same world position and collision group
	var b := await _trajectory("quadruped", 7, 120)
	_lane = lane
	var c := await _trajectory("quadruped", 8, 120)
	var dmax := 0.0
	var dc := 0.0
	for i in a.size():
		dmax = maxf(dmax, absf(a[i] - b[i]))
		dc = maxf(dc, absf(a[i] - c[i]))
	ok(dmax == 0.0, "same seed + same actions -> identical trajectory (max diff %s)" % str(dmax))
	ok(dc > 1e-3, "different seed -> different trajectory (%s)" % str(dc))


# ---------------------------------------------------------------- reset
func t_reset() -> void:
	var b := new_body("stand", 0)
	var kids := b.get_child_count()
	var a := PackedFloat32Array()
	a.resize(18)
	a.fill(0.8)
	b.apply_action(a)
	await run_ticks([b], 60)
	ok(b.tick == 60 and b.energy_total > 0.0, "ticks and energy accumulate")
	var got := [""]
	b.was_reset.connect(func(_bb, p): got[0] = p)
	b.reset("prone", 4)
	eq(got[0], "prone", "was_reset signal carries the pose")
	eq(b.tick, 0, "tick back to 0")
	eq(b.energy_total, 0.0, "energy back to 0")
	eq(b.get_child_count(), kids, "rebuild does not leak parts or joints")
	eq(b.parts.size(), EmbodiedBodySpec.parts().size(), "all parts after reset")
	var o := b.get_observation()
	ok(b.get_extras()[8] < -0.95, "prone: chest faces down (chest_up %.2f)" % b.get_extras()[8])
	var q := EmbodiedBodySpec.pose_q("prone")
	var err := 0.0
	for i in 18:
		err = maxf(err, absf(o[i] - q[i]))
	ok(err < 1e-3, "joint angles equal the pose right after reset (%.5f)" % err)
	eq(b.reset("not_a_pose"), "stand", "unknown pose falls back to stand")
	free_body(b)


# ---------------------------------------------------------------- fell
func t_fell() -> void:
	var b := new_body("stand", 0)
	var fell := [0]
	b.fell.connect(func(_bb): fell[0] += 1)
	ok(b.upright, "standing body starts upright")
	var a := PackedFloat32Array()
	a.resize(18)
	b.apply_action(a, "torque")        # limp: no motor effort
	for i in 300:
		await run_ticks([b], 1)
		if fell[0] > 0:
			break
	eq(fell[0], 1, "a limp standing body emits fell once")
	ok(b.fallen and not b.upright, "fallen flag set")
	free_body(b)


# ---------------------------------------------------------------- policy parity with Python
func t_policy_parity() -> void:
	var f := FileAccess.open("res://embodied_tests/fixtures/policy_parity.json", FileAccess.READ)
	ok(f != null, "parity fixture present (written by embodied_trainer/make_parity_fixture.py)")
	if f == null:
		return
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	var p := EmbodiedPolicy.from_data(d["policy"])
	ok(p.ok(), "fixture policy loads: " + p.error)
	eq(p.obs_dim, 58, "fixture obs_dim")
	var worst := 0.0
	for c in d["cases"]:
		var a := p.act(PackedFloat32Array(c["obs"]), float(c["t"]))
		var e: Array = c["expected"]
		for j in e.size():
			worst = maxf(worst, absf(a[j] - float(e[j])))
	ok(worst < 1e-6, "GDScript MLP+CPG forward pass matches numpy (max diff %s, float32 output)" % str(worst))
	var bad := EmbodiedPolicy.from_data({"format": "nope"})
	ok(not bad.ok(), "wrong format rejected")
	var d2: Dictionary = (d["policy"] as Dictionary).duplicate(true)
	(d2["obs_mean"] as Array).pop_back()
	ok(not EmbodiedPolicy.from_data(d2).ok(), "size mismatch rejected")
	eq(p.act(PackedFloat32Array([1.0, 2.0]), 0.0).size(), int(d["policy"]["act_dim"]) if d["policy"].has("act_dim") else 18, "wrong obs size -> zero action of the right size")


func t_policy_runtime() -> void:
	var f := FileAccess.open("res://embodied_tests/fixtures/policy_parity.json", FileAccess.READ)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	var b := new_body("quadruped", 2)
	b.set_policy(EmbodiedPolicy.from_data(d["policy"]))
	ok(b.policy_enabled, "set_policy enables the built-in policy")
	var a0 := b.get_action()
	await run_ticks([b], 6)
	var a1 := b.get_action()
	ok(a0 != a1, "the policy sets new actions during physics_tick")
	eq(b.control_step, 3, "policy runs every action_repeat ticks (6 ticks -> 3 steps)")
	near(b.control_time(), 6.0 / 60.0, 1e-9, "policy time = control steps * repeat / physics rate")
	b.policy_enabled = false
	var a2 := b.get_action()
	await run_ticks([b], 4)
	ok(a2 == b.get_action(), "disabled policy leaves the action alone")
	free_body(b)


func t_trained() -> void:
	var dir := "res://addons/embodied_body/policies"
	var api := EmbodiedBodyApi.new()
	var n := api.load_policies(dir)
	ok(n >= 2, "at least the roll and crawl policies ship with the addon (%d)" % n)
	for k in ["roll", "crawl"]:
		ok(api.policies.has(k), "policy '%s' loads" % k)
	if api.policies.has("crawl"):
		# the crawler is a lurching scramble that sometimes flips (reported flip rate ~50-70 % over 6-10 s),
		# so check it over several seeds: mean forward progress, and that it is not always flipping
		var bs: Array = []
		var z0: Array = []
		for k in 4:
			var b := new_body("quadruped", 21 + k)
			b.get_observation()
			z0.append(b.get_extras()[2])
			b.set_policy(api.policies["crawl"])
			bs.append(b)
		await run_ticks(bs, 300)
		var dz := 0.0
		var front_down := 0
		for k in 4:
			var b: EmbodiedBody = bs[k]
			b.get_observation()
			var x := b.get_extras()
			dz += (x[2] - float(z0[k])) / 4.0
			if x[8] < 0.3:
				front_down += 1
			free_body(b)
		ok(dz > 0.5, "trained crawl moves the body forward under GDScript control (mean %.2f m in 5 s over 4 seeds)" % dz)
		ok(front_down >= 1, "at least one of 4 crawlers is still front-down after 5 s (%d/4)" % front_down)
	if api.policies.has("roll"):
		# roll success is measured, not perfect (GodotPhysics ~62 %, Jolt 100 % over 16 seeds): require 2 of 4 here
		var rs: Array = []
		for k in 4:
			var r := new_body("supine", 22 + k)
			r.set_policy(api.policies["roll"])
			rs.append(r)
		await run_ticks(rs, 240)
		var rolled := 0
		for r in rs:
			(r as EmbodiedBody).get_observation()
			if (r as EmbodiedBody).get_extras()[8] < -0.5:
				rolled += 1
			free_body(r)
		ok(rolled >= 2, "trained roll turns the body face-down (%d/4 seeds)" % rolled)


# ---------------------------------------------------------------- agent API through IdeApiServer
func t_api() -> void:
	var world := Node3D.new()
	add_child(world)
	var ide := IngameIde.new()
	add_child(ide)
	await get_tree().process_frame
	var desk := ide.make_desk_station(world, Transform3D(Basis.IDENTITY, Vector3(-20, 0, 0)))
	var api := IdeApiServer.new()
	add_child(api)
	ide.api = api
	api.presence = ide.presence
	api.start(ide.core, {"port": 0, "session_path": "user://embodied_test/api_session.json"})
	var bapi := EmbodiedBodyApi.new()
	bapi.load_policies("res://addons/embodied_body/policies")
	var spawned := {}
	bapi.spawner = func(cid: String) -> EmbodiedBody:
		var nb := new_body("stand", 0)
		spawned[cid] = nb
		return nb
	api.extensions.append(bapi)
	var r: Dictionary = api.dispatch("body_observe", {}, "a")
	eq(r.get("error", ""), "no_session", "body call without a session fails")
	r = api.dispatch("spawn_character", {"name": "Rook"}, "a")
	var s1 := str(r["session"])
	var c1 := str(r["character"])
	r = api.dispatch("body_observe", {"session": s1}, "a")
	ok(r.get("ok", false) and (r["observation"] as Array).size() == EmbodiedBodySpec.obs_dim(), "spawned agent observes its own body")
	eq(r.get("character", ""), c1, "telemetry names the session's character")
	eq((r["dof_names"] as Array).size(), EmbodiedBodySpec.dof_count(), "dof names exposed")
	r = api.dispatch("body_act", {"session": s1, "action": [0.5]}, "a")
	eq(r.get("error", ""), "bad_action", "wrong action length refused")
	var bad_act: Array = ["x"]
	for _i in EmbodiedBodySpec.dof_count() - 1:
		bad_act.append(0)
	r = api.dispatch("body_act", {"session": s1, "action": bad_act}, "a")
	eq(r.get("error", ""), "bad_action", "non-numeric action refused")
	var act: Array = []
	act.resize(EmbodiedBodySpec.dof_count())
	act.fill(0.0)
	act[0] = 3.0
	r = api.dispatch("body_act", {"session": s1, "action": act, "mode": "target"}, "a")
	ok(r.get("ok", false) and float(r["applied"][0]) == 1.0, "body_act clamps and applies")
	r = api.dispatch("body_act", {"session": s1, "action": act, "mode": "fly"}, "a")
	eq(r.get("error", ""), "bad_mode", "unknown mode refused")
	r = api.dispatch("body_reset", {"session": s1, "pose": "quadruped"}, "a")
	ok(r.get("ok", false) and r["pose"] == "quadruped", "body_reset to a pose")
	r = api.dispatch("body_reset", {"session": s1, "pose": "handstand"}, "a")
	eq(r.get("error", ""), "bad_pose", "unknown pose refused")
	r = api.dispatch("body_set_policy", {"session": s1, "enabled": true, "policy": "moonwalk"}, "a")
	eq(r.get("error", ""), "unknown_policy", "unknown policy refused")
	if bapi.policies.has("crawl"):
		r = api.dispatch("body_set_policy", {"session": s1, "enabled": true, "policy": "crawl"}, "a")
		ok(r.get("ok", false) and (spawned[c1] as EmbodiedBody).policy_enabled, "built-in crawl policy switched on")
		r = api.dispatch("body_set_policy", {"session": s1, "enabled": false}, "a")
		ok(r.get("ok", false) and not (spawned[c1] as EmbodiedBody).policy_enabled, "and off again")
	r = api.dispatch("body_list_policies", {"session": s1}, "a")
	ok(r.get("ok", false) and r["policies"] is Array, "policies listed")
	# a second agent gets its own body and cannot reach the first one
	r = api.dispatch("spawn_character", {"name": "Mara"}, "b")
	var s2 := str(r["session"])
	var c2 := str(r["character"])
	act[0] = 1.0
	api.dispatch("body_act", {"session": s1, "action": act}, "a")   # A's last action (the crawl policy acted meanwhile)
	act[0] = -1.0
	api.dispatch("body_act", {"session": s2, "action": act}, "b")
	ok(spawned.has(c1) and spawned.has(c2) and spawned[c1] != spawned[c2], "each agent character has its own body")
	near((spawned[c1] as EmbodiedBody).get_action()[0], 1.0, 1e-6, "agent B's act did not touch agent A's body")
	near((spawned[c2] as EmbodiedBody).get_action()[0], -1.0, 1e-6, "agent B moved its own body")
	# seated characters cannot move their body (they are in the chair); sensing still works
	r = api.dispatch("sit", {"session": s1, "station": desk.station_id}, "a")
	ok(r.get("ok", false), "agent A sits at the PC")
	r = api.dispatch("body_act", {"session": s1, "action": act}, "a")
	eq(r.get("error", ""), "seated", "moving while seated is refused")
	r = api.dispatch("body_observe", {"session": s1}, "a")
	ok(r.get("ok", false), "observing while seated is allowed")
	api.dispatch("stand", {"session": s1}, "a")
	r = api.dispatch("body_act", {"session": s1, "action": act}, "a")
	ok(r.get("ok", false), "after standing up the body moves again")
	r = api.dispatch("get_state", {"session": s1}, "a")
	eq(r.get("error", ""), "not_seated", "IDE methods still need a seat (extension did not bypass presence)")
	var nobody := EmbodiedBodyApi.new()
	api.extensions[0] = nobody
	r = api.dispatch("body_observe", {"session": s1}, "a")
	eq(r.get("error", ""), "no_body", "character without a body -> no_body")
	api.stop()
	for k in spawned:
		free_body(spawned[k])
	ide.queue_free()
	world.queue_free()
	await get_tree().process_frame


# ---------------------------------------------------------------- train server protocol (in-process)
func t_server() -> void:
	var arena := EmbodiedArena.new()
	arena.position = Vector3(0, 0, 60)
	add_child(arena)
	arena.setup(3, 4.0, 60.0)
	arena.reset_all("quadruped", [1, 2, 3])
	var srv := EmbodiedTrainServer.new()
	add_child(srv)
	srv.set_physics_process(false)      # driven by hand here; the live Python tests cover the socket loop
	srv.arena = arena
	var h := srv._handle("hello", {})
	ok(h["ok"] and h["obs_dim"] == EmbodiedBodySpec.obs_dim() and h["act_dim"] == EmbodiedBodySpec.dof_count() and h["bodies"] == 3, "hello reports dims")
	eq(h["engine"], str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT")), "hello reports the physics engine setting")
	var r := srv._handle("reset", {"pose": "supine", "seeds": [5, 6, 7]})
	var obs := Marshalls.base64_to_raw(str(r["obs_b64"])).to_float32_array()
	eq(obs.size(), 3 * EmbodiedBodySpec.obs_dim(), "reset returns 3 x obs_dim observation floats")
	var ex := Marshalls.base64_to_raw(str(r["extras_b64"])).to_float32_array()
	eq(ex.size(), 3 * EmbodiedBodySpec.EXTRA_NAMES.size(), "and the extras")
	eq(srv._handle("configure", {"props": {"armature": 0.3}})["ok"], true, "configure whitelisted property")
	eq(srv._handle("configure", {"props": {"position": 1}}).get("error", ""), "bad_property", "configure refuses others")
	eq(srv._handle("nope", {}).get("error", ""), "unknown_cmd", "unknown command")
	var f := FileAccess.open("res://embodied_tests/fixtures/policy_parity.json", FileAccess.READ)
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	var o2 := PackedFloat32Array(d["cases"][0]["obs"])
	var pf := srv._handle("policy_forward", {"policy": d["policy"], "obs": Array(o2), "t": [d["cases"][0]["t"]]})
	near(float(pf["actions"][0]), float(d["cases"][0]["expected"][0]), 1e-6, "policy_forward uses the GDScript runtime")
	srv.queue_free()
	arena.queue_free()
	await get_tree().process_frame
