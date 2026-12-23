class_name V9Demo
extends RefCounted
## v9 automation: the Skyforge Drone Range (shooting feel) and the Cedar Ridge outskirts.
##   -- --shots_v9_dive [--shots_base=205]

const DIR := "/workspace/college-hacker-game/screenshots-town"

static func _save(main: Node, cnt: Array, name: String, frames := 2) -> void:
	await main._shot(DIR.path_join("%03d_v9_%s.png" % [cnt[0], name]), frames)
	cnt[0] += 1

static func shots_dive(main: Node) -> void:
	V8Demo.prep(main)
	var ac = main.academy
	var dv = main.dive
	var cnt := [int(V8Demo._arg("--shots_base=", "205"))]
	main.hud_clock.get_parent().visible = true
	main.player.visible = true
	main.player.set_physics_process(true)
	main._set_time(15 * 60)
	ac.state.flags["credits"] = 3
	ac.refresh_dive_board()
	ac.enter("dive")
	var info: Dictionary = ac.rooms["dive"]
	main.player.stand_up(info["origin"] + info["rigs"][2] + Vector3(0, 0.1, 0.5))
	ac.interact("academy:rig")
	await _save(main, cnt, "rig_menu_skyforge_cadet", 14)
	main.beats.menu.pick(3)
	dv.auto = true
	dv.auto_secs = 75.0
	await V8Demo._wait(main, 2.0)
	dv.set_ads(false)
	dv.auto = false
	await V8Demo._wait(main, 0.4)
	await _save(main, cnt, "range_wave1_hipfire")
	dv.auto = true
	await V8Demo._wait(main, 2.5)
	# freeze auto for a clean ADS frame right after a tag
	var t := 0.0
	while t < 8.0 and dv._marker_t <= 0.05:
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	await _save(main, cnt, "range_ads_hit_marker", 1)
	while dv.wave < 1 and dv.active != "":
		await main.get_tree().process_frame
	await V8Demo._wait(main, 3.0)
	await _save(main, cnt, "range_wave2_shield_knights")
	while dv.wave < 2 and dv.active != "":
		await main.get_tree().process_frame
	await V8Demo._wait(main, 4.0)
	await _save(main, cnt, "range_wave3_drones")
	dv.log_out("demo")
	await V8Demo._wait(main, 0.6)
	await _save(main, cnt, "range_result_toast", 4)
	main.get_tree().quit()
