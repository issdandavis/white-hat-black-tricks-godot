extends SceneTree

## Automated Godot 4.7.2 Forward+ verification + 4-shot visual render suite.
## Runs A/B live physics simulation (ML ON vs ML OFF) on all 3 courses,
## logs quantitative metrics, renders 4 crisp 1280x720 stills, and quits cleanly.

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	print("=== HARBOR END ML LOCOMOTION & SKATE VERIFICATION ===")
	var scn: PackedScene = load("res://scenes/ml_locomotion_skate_demo.tscn")
	if scn == null:
		push_error("Failed to load ml_locomotion_skate_demo.tscn")
		quit(1)
		return

	var demo: DemoSceneBuilder = scn.instantiate()
	root.add_child(demo)
	demo.auto_step = false
	await _wait_frames(6)

	# 1. Quantitative A/B live simulation verification (120 steps = 2.0 s per course)
	var course_names := ["flat_walk", "bumpy_walk", "skate"]
	var ab_results := {}
	for c_idx in range(3):
		ab_results[course_names[c_idx]] = {}
		for ml_on in [false, true]:
			demo.controller.set_ml_enabled(ml_on)
			demo.switch_course(c_idx, 3.0)
			var sum_lat: float = 0.0
			var sum_hdg: float = 0.0
			var sum_ft: float = 0.0
			var steps: int = 120
			for _k in range(steps):
				var m: Dictionary = demo.controller.step_simulation(1.0 / 60.0)
				sum_lat += float(m["lateral_err_m"])
				sum_hdg += float(m["heading_err_deg"])
				sum_ft += float(m["foot_err_m"])
			var tag := "ml_on" if ml_on else "ml_off"
			ab_results[course_names[c_idx]][tag] = {
				"lateral_err_m": snappedf(sum_lat / steps, 0.0001),
				"heading_err_deg": snappedf(sum_hdg / steps, 0.01),
				"foot_err_cm": snappedf((sum_ft / steps) * 100.0, 0.01),
			}
			print("LIVE_AB [%s | %s]: lat=%.4fm hdg=%.2fdeg foot=%.2fcm" % [
				course_names[c_idx], tag,
				sum_lat / steps, sum_hdg / steps, (sum_ft / steps) * 100.0
			])

	# 1b. Curved cedar-log skate course: full lap (approach -> roller ramp -> banked log wall -> runout)
	# Base (counter-push OFF) vs Base + Counter-Push Taper + ML + Foot IK.
	var lap_steps: int = 552   # ~38.2 m at 4.15 m/s
	for ml_on in [false, true]:
		demo.controller.set_ml_enabled(ml_on)
		demo.switch_course(2, 0.3)
		var sum_lat := 0.0
		var sum_hdg := 0.0
		var sum_gap := 0.0
		var sum_cp := 0.0
		var max_cp := 0.0
		var sum_lean := 0.0
		var sum_kraw := 0.0
		var sum_ktap := 0.0
		var max_dk := 0.0
		var prev_k := 0.0
		var n_log := 0
		var n_all := 0
		for k in range(lap_steps):
			var m: Dictionary = demo.controller.step_simulation(1.0 / 60.0)
			sum_lat += float(m["lateral_err_m"])
			sum_hdg += float(m["heading_err_deg"])
			sum_gap += float(m["foot_err_m"])
			n_all += 1
			if float(m.get("log_zone", 0.0)) > 0.5:
				n_log += 1
				sum_cp += float(m["counter_push"])
				max_cp = maxf(max_cp, float(m["counter_push"]))
				sum_lean += absf(float(m["counter_lean_deg"]))
				sum_kraw += float(m["k_raw"])
				sum_ktap += float(m["k_tapered"])
			var kk: float = float(m["k_tapered"]) if ml_on else float(m["k_raw"])
			if k > 0:
				max_dk = maxf(max_dk, absf(kk - prev_k))
			prev_k = kk
		var tag := "ml_on" if ml_on else "ml_off"
		ab_results["curved_log_skate"] = ab_results.get("curved_log_skate", {})
		ab_results["curved_log_skate"][tag] = {
			"lateral_err_m": snappedf(sum_lat / n_all, 0.0001),
			"heading_err_deg": snappedf(sum_hdg / n_all, 0.01),
			"board_surface_gap_cm": snappedf((sum_gap / n_all) * 100.0, 0.01),
			"mean_counter_push_pct": snappedf(100.0 * sum_cp / maxf(1, n_log), 0.1),
			"peak_counter_push_pct": snappedf(100.0 * max_cp, 0.1),
			"mean_counter_lean_deg": snappedf(sum_lean / maxf(1, n_log), 0.01),
			"mean_k_raw_on_logs": snappedf(sum_kraw / maxf(1, n_log), 0.0001),
			"mean_k_driven_on_logs": snappedf((sum_ktap if ml_on else sum_kraw) / maxf(1, n_log), 0.0001),
			"max_bend_step_per_frame": snappedf(max_dk, 0.00001),
		}
		print("LIVE_AB [curved_log_skate | %s]: %s" % [tag, JSON.stringify(ab_results["curved_log_skate"][tag])])

	var f := FileAccess.open("res://renders/live_godot_ab_metrics.json", FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(ab_results, "  "))
		f.close()

	# 2. Render 4 crisp 1280x720 Forward+ stills
	demo.controller.set_ml_enabled(true)

	# Shot 1: Hero & Skateboard close-up portrait
	demo.set_closeup_portrait_mode()
	await _wait_frames(12)
	_save_shot("res://renders/render_hero_closeup.png")

	# Shot 2: Course 1 — Flat Surface Walk along glowing cyan path
	demo.camera_mode = 0
	demo.switch_course(0, 7.2)
	for _i in range(48):
		demo.controller.step_simulation(1.0 / 60.0)
	demo._update_camera_and_hud()
	await _wait_frames(12)
	_save_shot("res://renders/render_walk_flat.png")

	# Shot 3: Course 2 — Bumpy Surface Walk with terrain foot IK & ML knee absorption
	demo.camera_mode = 0
	demo.switch_course(1, 8.6)
	for _i in range(54):
		demo.controller.step_simulation(1.0 / 60.0)
	demo._update_camera_and_hud()
	await _wait_frames(12)
	_save_shot("res://renders/render_walk_bumpy.png")

	# Shot 4: Course 3 — Path-Bent Skating over ramp/bumps along sweeping S-curve
	demo.camera_mode = 0
	demo.switch_course(2, 13.8)
	for _i in range(36):
		demo.controller.step_simulation(1.0 / 60.0)
	demo._update_camera_and_hud()
	await _wait_frames(12)
	_save_shot("res://renders/render_skate_path.png")

	print("=== VERIFICATION COMPLETE: 4 RENDERS SAVED ===")
	quit(0)

func _wait_frames(n: int) -> void:
	for _i in range(n):
		await process_frame

func _save_shot(res_path: String) -> void:
	var img: Image = root.get_viewport().get_texture().get_image()
	var err: int = img.save_png(ProjectSettings.globalize_path(res_path))
	if err == OK:
		print("SAVED: ", res_path, " (", img.get_width(), "x", img.get_height(), ")")
	else:
		push_error("Failed to save PNG: " + res_path)
