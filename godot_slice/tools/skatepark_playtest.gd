extends SceneTree
## Dec 17: Automated + visual playtest harness for "A Day at the Skatepark".
## - Headless mode (default): runs full physics/controls/camera/ML A/B/NPC/audio suite in ~3s.
## - Visual mode (-- --shots): captures 3 action playtest screenshots under Vulkan with HUD + NPCs.

var world: Node3D
var park: SkatePark
var pl
var shot_dir: String = "/workspace/college-hacker-game/builds/day_at_the_skatepark_dec17/shots"

func _initialize() -> void:
	_run.call_deferred()

func _wait_phys(n: int) -> void:
	for i in n:
		await physics_frame

func _wait_proc(n: int) -> void:
	for i in n:
		await process_frame

func _release_all() -> void:
	for act in ["move_forward", "move_back", "move_left", "move_right", "jump", "trick_flip", "grab", "manual"]:
		if InputMap.has_action(act):
			Input.action_release(act)

func _place(pos: Vector3, hd: float, spd: float, seed_val: int = 1212) -> void:
	_release_all()
	pl.set_park_mode(true, seed_val)
	pl.global_position = pos
	pl.velocity = Vector3.ZERO
	pl.heading = hd
	pl.speed = spd
	pl.velocity = Vector3(sin(hd), 0, cos(hd)) * spd
	pl.bail_t = 0.0
	pl.grinding = {}
	pl.lip = {}
	pl.manual = false
	pl._airborne = false
	pl._flip_t = 0.0
	pl._charge = 0.0
	pl._charging = false
	pl.model.rotation = Vector3(0, hd, 0)
	await _wait_phys(2)

func _cam_inside() -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var sph := SphereShape3D.new()
	sph.radius = 0.12
	q.shape = sph
	q.transform = Transform3D(Basis(), pl.camera.global_position)
	q.collision_mask = 1
	q.exclude = [pl.get_rid()]
	return world.get_world_3d().direct_space_state.intersect_shape(q, 1).size() > 0

func _snap_current(fname: String) -> void:
	await _wait_proc(2)
	var img: Image = root.get_viewport().get_texture().get_image()
	if img == null:
		print("SHOT_ERR null image for ", fname)
		return
	var p := shot_dir + "/" + fname
	img.save_png(p)
	print("SHOT_SAVED ", p, " ", img.get_width(), "x", img.get_height())

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	root.size = Vector2i(1280, 720)
	DirAccess.make_dir_recursive_absolute(shot_dir)
	var shots_only := "--shots" in OS.get_cmdline_user_args()

	world = Node3D.new()
	world.name = "SkateparkPlaytest"
	root.add_child(world)

	var route := RouteNet.new()
	world.add_child(route)

	pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0.0, 0.1, 15.5)
	world.add_child(pl)

	park = load("res://scenes/skatepark/skatepark.tscn").instantiate()
	world.add_child(park)
	park.build(route, pl)

	if park.coastal_env != null and park.coastal_env.world_env != null and park.coastal_env.world_env.environment != null:
		var env_r: Environment = park.coastal_env.world_env.environment
		env_r.ssil_enabled = false
		env_r.ssr_enabled = false

	pl.board_action()
	pl.camera.current = true
	await _wait_phys(3)

	if shots_only:
		# Shot 1: Morning — flat rail grind with live balance meter + score HUD
		park.set_day_phase("morning")
		await _place(Vector3(8.0, 0.1, 15.5), PI, 7.2, 106)
		Input.action_press("jump")
		await _wait_phys(8)
		Input.action_release("jump")
		for i in 45:
			await physics_frame
			if not pl.grinding.is_empty():
				await _wait_phys(6)
				break
		await _snap_current("playtest_01_morning_rail_grind.png")
		_release_all()

		# Shot 2: Golden Hour — bowl carve with live HUD, cedar-log walls & NPC crew
		park.set_day_phase("golden")
		await _place(Vector3(-10.0, -1.6, -8.5), -PI * 0.55, 7.8, 109)
		pl.combo_names = ["Ollie", "Bowl Carve"]
		pl.combo_pts = 320
		pl.score_total = 640
		await _wait_phys(4)
		await _snap_current("playtest_02_golden_bowl_carve.png")

		# Shot 3: Dusk / Lights ON — combo + NPC reaction bark on HUD under floodlights
		park.set_day_phase("dusk")
		await _place(Vector3(-4.0, 0.1, 6.5), PI * 0.92, 6.8, 110)
		pl.combo_names = ["Ollie", "Kickflip", "50-50", "Manual"]
		pl.combo_pts = 480
		pl.score_total = 1920
		park._on_player_skate_event("combo_bank", {"names": ["Ollie", "Kickflip", "50-50", "Manual"], "points": 1920, "score": 1920})
		await _wait_phys(3)
		await _snap_current("playtest_03_dusk_combo_lights.png")
		quit(0)
		return

	# =========================================================================
	# 1. CONTROLS & FEEL
	# =========================================================================
	await _place(Vector3(0.0, 0.1, 15.0), PI, 0.0, 101)
	Input.action_press("move_forward", 1.0)
	var spd_05 := 0.0
	var spd_10 := 0.0
	var spd_peak := 0.0
	for i in 90:
		await physics_frame
		if i == 29:
			spd_05 = pl.speed
		elif i == 59:
			spd_10 = pl.speed
		if pl.speed > spd_peak:
			spd_peak = pl.speed
	Input.action_release("move_forward")

	await _place(Vector3(0.0, 0.1, 14.0), PI, 6.0, 102)
	var hd0: float = pl.heading
	Input.action_press("move_forward", 1.0)
	Input.action_press("move_right", 1.0)
	await _wait_phys(30)
	var hd1: float = pl.heading
	_release_all()
	var carve_deg_s := rad_to_deg(absf(wrapf(hd1 - hd0, -PI, PI))) / 0.5

	await _place(Vector3(0.0, 0.1, 15.0), PI, 5.5, 103)
	Input.action_press("jump")
	await _wait_phys(2)
	Input.action_release("jump")
	var min_y := 0.0
	var min_air := 0
	for i in 90:
		await physics_frame
		if pl.global_position.y > min_y:
			min_y = pl.global_position.y
		if pl._airborne:
			min_air += 1
		elif i > 10 and not pl._airborne:
			break

	await _place(Vector3(0.0, 0.1, 15.0), PI, 5.5, 104)
	Input.action_press("jump")
	await _wait_phys(28)
	Input.action_release("jump")
	var max_y := 0.0
	var max_air := 0
	for i in 120:
		await physics_frame
		if pl.global_position.y > max_y:
			max_y = pl.global_position.y
		if pl._airborne:
			max_air += 1
		elif i > 10 and not pl._airborne:
			break

	await _place(Vector3(0.0, 0.1, 4.0), PI, 8.5, 105)
	Input.action_press("move_forward", 1.0)
	var qp_max_y := 0.0
	var qp_air := 0
	for i in 150:
		await physics_frame
		if pl.global_position.y > qp_max_y:
			qp_max_y = pl.global_position.y
		if pl._airborne:
			qp_air += 1
	_release_all()

	park.set_day_phase("morning")
	await _place(Vector3(8.0, 0.05, 17.6), PI, 6.5, 77)
	Input.action_press("jump")
	await _wait_phys(2)
	Input.action_release("jump")
	var grind_snapped := false
	var grind_frames := 0
	var grind_audio_db := -99.0
	for i in 140:
		await physics_frame
		if not pl.grinding.is_empty():
			grind_snapped = true
			grind_frames += 1
			if park.audio_ctrl != null and park.audio_ctrl._grind_metal != null:
				grind_audio_db = maxf(grind_audio_db, park.audio_ctrl._grind_metal.volume_db)
			Input.action_release("move_left")
			Input.action_release("move_right")
			if pl.grind_bal > 0.08:
				Input.action_press("move_left", 0.85)
			elif pl.grind_bal < -0.08:
				Input.action_press("move_right", 0.85)
		elif grind_snapped:
			break
	_release_all()

	await _place(Vector3(-2.0, 0.1, 14.0), PI, 6.2, 107)
	Input.action_press("jump")
	await _wait_phys(20)
	Input.action_release("jump")
	await _wait_phys(6)
	Input.action_press("trick_flip")
	await _wait_phys(2)
	Input.action_release("trick_flip")
	await _wait_phys(34)
	Input.action_press("manual")
	var manual_chained := false
	var max_combo_len := 0
	for i in 90:
		await physics_frame
		if pl.manual:
			manual_chained = true
			Input.action_release("move_forward")
			Input.action_release("move_back")
			if pl.manual_bal > 0.1:
				Input.action_press("move_forward", 0.8)
			elif pl.manual_bal < -0.1:
				Input.action_press("move_back", 0.8)
		if pl.combo_names.size() > max_combo_len:
			max_combo_len = pl.combo_names.size()
		if manual_chained and i > 70:
			Input.action_release("manual")
	_release_all()
	await _wait_phys(20)
	var score_after_combo: int = pl.score_total

	await _place(Vector3(0.0, 0.05, 3.0), PI, 8.2, 41)
	Input.action_press("grab")
	var lip_caught := false
	var lip_hold_frames := 0
	for i in 200:
		await physics_frame
		if not pl.lip.is_empty():
			lip_caught = true
			lip_hold_frames += 1
			if lip_hold_frames > 35:
				break
		if pl.bail_t > 0.0:
			break
	var bailed := false
	var bail_peak_t := 0.0
	var bail_frames := 0
	for i in 260:
		await physics_frame
		if pl.bail_t > 0.0:
			bailed = true
			bail_peak_t = maxf(bail_peak_t, pl.bail_t)
			bail_frames += 1
			Input.action_release("grab")
		elif bailed:
			break
	_release_all()

	# =========================================================================
	# 2. BOWL & SKATE CAMERA
	# =========================================================================
	park.set_day_phase("golden")
	await _place(Vector3(-10.0, -1.8, -8.0), -PI * 0.5, 7.5, 109)
	Input.action_press("move_forward", 0.8)
	Input.action_press("move_left", 0.45)
	var cam_clip_frames := 0
	var pit_h_sum := 0.0
	var pit_h_n := 0
	var fov_min := 999.0
	var fov_max := 0.0
	var ft_ms: Array[float] = []
	var prev_us := Time.get_ticks_usec()
	for i in 120:
		await physics_frame
		var now_us := Time.get_ticks_usec()
		ft_ms.append(float(now_us - prev_us) / 1000.0)
		prev_us = now_us
		if i < 15:
			continue
		if _cam_inside():
			cam_clip_frames += 1
		if pl.global_position.y < -0.5:
			pit_h_sum += pl.camera.global_position.y - pl.global_position.y
			pit_h_n += 1
		fov_min = minf(fov_min, pl.camera.fov)
		fov_max = maxf(fov_max, pl.camera.fov)
	_release_all()
	ft_ms.sort()
	var ft_mean := 0.0
	for v in ft_ms:
		ft_mean += v
	ft_mean /= maxf(float(ft_ms.size()), 1.0)
	var ft_p95: float = ft_ms[int(ft_ms.size() * 0.95)] if not ft_ms.is_empty() else 0.0

	# =========================================================================
	# 3. ML POLICY A/B ("skatepark" vs "baseline")
	# =========================================================================
	var ab_report := {}
	for mode in ["skatepark", "baseline"]:
		park.set_ml_policy(mode)
		var lean_sum := 0.0
		var lean_max := 0.0
		var steer_sum := 0.0
		var spd_scale_sum := 0.0
		var shock_lean_max := 0.0
		var t0_us := Time.get_ticks_usec()
		var n_steps := 120
		for s in n_steps:
			var t_norm := float(s) / float(n_steps)
			var curv := 0.22 * sin(t_norm * TAU * 1.5)
			var spd_in := 7.0 + 1.5 * cos(t_norm * TAU)
			var bump := 0.35 if (s >= 40 and s <= 55) else 0.0
			var inp := PackedFloat32Array([
				curv, curv * 0.85, bump, -bump * 0.5, 0.0,
				spd_in, 0.0, bump * 2.0, 1.0 - bump * 0.3, 0.0, 0.0
			])
			var out: Dictionary = park.ml_bender.predict(inp)
			var lean := absf(float(out.get("spine_lean_bend", 0.0)))
			var steer := absf(float(out.get("board_carve_roll", 0.0)))
			var ss := absf(float(out.get("pelvis_y_bend", 0.0))) + absf(float(out.get("l_knee_extra", 0.0)))
			lean_sum += lean
			lean_max = maxf(lean_max, lean)
			steer_sum += steer
			spd_scale_sum += ss
			if bump > 0.0:
				shock_lean_max = maxf(shock_lean_max, lean)
		var elapsed_us := Time.get_ticks_usec() - t0_us
		ab_report[mode] = {
			"keys": park.ml_bender.last_outputs.keys(),
			"mean_lean_deg": snappedf(rad_to_deg(lean_sum / n_steps), 0.01),
			"max_lean_deg": snappedf(rad_to_deg(lean_max), 0.01),
			"shock_max_lean_deg": snappedf(rad_to_deg(shock_lean_max), 0.01),
			"mean_steer": snappedf(steer_sum / n_steps, 0.0001),
			"mean_speed_scale": snappedf(spd_scale_sum / n_steps, 0.001),
			"us_per_call": snappedf(float(elapsed_us) / n_steps, 0.1),
		}
	park.set_ml_policy("skatepark")

	# =========================================================================
	# 4. 8-SKATER NPC CAST & REACTIONS
	# =========================================================================
	var phase_zones := {}
	for ph in ["morning", "golden", "dusk"]:
		park.set_day_phase(ph)
		await _wait_phys(3)
		var zmap := {}
		for nid in park.npc_cast.director.npcs:
			zmap[nid] = str(park.npc_cast.director.npcs[nid].get("zone", "?"))
		phase_zones[ph] = zmap

	var rx_before: int = park.npc_cast.reaction_count
	var barks_seen: Array[String] = []
	await _place(Vector3(-4.0, 0.1, 6.0), PI, 6.5, 110)
	park._on_player_skate_event("land", {"from": "ollie", "fall": 1.4, "speed": 7.2})
	if park.npc_cast.last_bark != "":
		barks_seen.append(park.npc_cast.last_bark)
	park._on_player_skate_event("combo_bank", {"names": ["Ollie", "Kickflip", "50-50", "Manual"], "points": 840, "score": 1400})
	if park.npc_cast.last_bark != "" and not barks_seen.has(park.npc_cast.last_bark):
		barks_seen.append(park.npc_cast.last_bark)
	park._on_player_skate_event("bail", {"cause": "wall", "why": "wall", "speed": 7.5})
	if park.npc_cast.last_bark != "" and not barks_seen.has(park.npc_cast.last_bark):
		barks_seen.append(park.npc_cast.last_bark)
	var rx_after: int = park.npc_cast.reaction_count

	# =========================================================================
	# 5. AUDIO TRIGGERS
	# =========================================================================
	var ac: SkateparkAudio = park.audio_ctrl
	ac.update_motion(0.0, true, false)
	var roll_rest_db := ac._roll_concrete.volume_db
	ac.update_motion(8.0, true, false, false, false)
	var roll_fast_db := ac._roll_concrete.volume_db
	var roll_fast_pitch := ac._roll_concrete.pitch_scale
	ac.update_motion(8.0, true, false, true, false)
	var roll_wood_db := ac._roll_wood.volume_db
	ac.update_motion(7.0, false, true, false, true)
	var grind_stone_db := ac._grind_stone.volume_db

	# Exercise v2 audio fixes: wood land, combo_step >=2, combo_drop on bail, 2.5s crossfade
	var cstep_before := ac.combo_step_plays
	ac.on_park_event({"kind": "land"}, 1, true)
	var cstep_after_1 := ac.combo_step_plays
	ac.on_park_event({"kind": "land"}, 3, true)
	var cstep_after_3 := ac.combo_step_plays
	ac.on_park_event({"kind": "bail", "combo": 3}, 3, false)
	var amb_check := {}
	for ph in ["morning", "golden", "dusk"]:
		ac.set_day_phase(ph)
		for _f in range(30):
			ac._process(0.05)
		amb_check[ph] = {
			"m": snappedf(ac._amb_morning.volume_db, 0.1),
			"g": snappedf(ac._amb_golden.volume_db, 0.1),
			"d": snappedf(ac._amb_dusk.volume_db, 0.1),
		}
	var music_before := ac.music_muted
	ac.toggle_music()
	var music_after_mute := ac.music_muted
	ac.toggle_music()
	var music_after_unmute := ac.music_muted

	var out_dict := {
		"display_driver": DisplayServer.get_name(),
		"controls_feel": {
			"push_spd_05s": snappedf(spd_05, 0.02),
			"push_spd_10s": snappedf(spd_10, 0.02),
			"push_spd_peak": snappedf(spd_peak, 0.02),
			"carve_deg_per_s": snappedf(carve_deg_s, 0.1),
			"ollie_min_y": snappedf(min_y, 0.03),
			"ollie_min_air_frames": min_air,
			"ollie_max_y": snappedf(max_y, 0.03),
			"ollie_max_air_frames": max_air,
			"qp_max_y": snappedf(qp_max_y, 0.03),
			"qp_air_frames": qp_air,
			"grind_snapped": grind_snapped,
			"grind_frames": grind_frames,
			"grind_metal_db": snappedf(grind_audio_db, 0.1),
			"manual_chained": manual_chained,
			"max_combo_len": max_combo_len,
			"score_after_combo": score_after_combo,
			"lip_caught": lip_caught,
			"lip_hold_frames": lip_hold_frames,
			"bailed": bailed,
			"bail_peak_t": snappedf(bail_peak_t, 0.02),
			"bail_recovery_frames": bail_frames,
		},
		"camera_perf": {
			"cam_clip_frames": cam_clip_frames,
			"bowl_mean_cam_h": snappedf(pit_h_sum / maxf(float(pit_h_n), 1.0), 0.02),
			"pit_frames": pit_h_n,
			"fov_min": snappedf(fov_min, 0.1),
			"fov_max": snappedf(fov_max, 0.1),
			"frame_ms_mean": snappedf(ft_mean, 0.1),
			"frame_ms_p95": snappedf(ft_p95, 0.1),
		},
		"ml_ab": ab_report,
		"npcs": {
			"npc_count": park.npc_cast.npc_nodes.size(),
			"articulated_npc_count": park.npc_cast.articulated_npc_count,
			"capsule_fallback_count": park.npc_cast.capsule_fallback_count,
			"reactions_delta": rx_after - rx_before,
			"reactions_total": rx_after,
			"barks_seen": barks_seen,
			"phase_zones": phase_zones,
		},
		"audio": {
			"loaded_streams": ac.loaded_count,
			"buses": {"Music": AudioServer.get_bus_index("Music"), "Ambience": AudioServer.get_bus_index("Ambience"), "SFX": AudioServer.get_bus_index("SFX")},
			"push_plays": ac.push_plays,
			"wood_land_plays": ac.wood_land_plays,
			"wood_roll_frames": ac.wood_roll_frames,
			"combo_step_skipped_at_1": (cstep_after_1 == cstep_before),
			"combo_step_fired_at_3": (cstep_after_3 > cstep_after_1),
			"combo_drop_plays": ac.combo_drop_plays,
			"phase_crossfades": ac.phase_crossfades,
			"roll_rest_db": snappedf(roll_rest_db, 0.1),
			"roll_fast_db": snappedf(roll_fast_db, 0.1),
			"roll_fast_pitch": snappedf(roll_fast_pitch, 0.02),
			"roll_wood_db": snappedf(roll_wood_db, 0.1),
			"grind_stone_db": snappedf(grind_stone_db, 0.1),
			"amb_phases": amb_check,
			"mute_cycle": [music_before, music_after_mute, music_after_unmute],
		},
	}
	print("PLAYTEST_JSON " + JSON.stringify(out_dict))
	quit(0)
