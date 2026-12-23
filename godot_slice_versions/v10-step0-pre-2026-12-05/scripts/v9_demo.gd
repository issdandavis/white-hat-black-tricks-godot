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

## Outskirts tour: -- --shots_v9_outskirts [--shots_base=211]
static func shots_outskirts(main: Node) -> void:
	V8Demo.prep(main)
	var ok: Outskirts = main.outskirts
	var cnt := [int(V8Demo._arg("--shots_base=", "211"))]
	main.player.global_position = Vector3(120, 0.2, 40)
	await V8Demo.settle(main, 11 * 60, 1.5)
	V8Demo.view(main, Vector3(226, 2.0, 13), Vector3(238, 2.2, -2))
	await _save(main, cnt, "outskirts_crossroads_signpost", 8)
	V8Demo.view(main, Vector3(374, 3.2, -106), Vector3(400, 8, -140))
	await _save(main, cnt, "outskirts_windmill_knoll", 8)
	var t0: Dictionary = ok.travellers[0]
	var tp: Vector3 = t0["m"].position
	V8Demo.view(main, tp + Vector3(5, 2.2, 5), tp + Vector3(0, 1.2, 0))
	await _save(main, cnt, "outskirts_traveller_on_road", 6)
	V8Demo.view(main, Vector3(160, 9.5, -244), Vector3(225, 0, -252))
	await _save(main, cnt, "outskirts_hill_trail_from_campus", 8)
	var d0: Node3D = ok.deer[0]["node"]
	var dp: Vector3 = d0.position
	main.player.global_position = dp + Vector3(9, 0.2, 0)
	await V8Demo._wait(main, 0.5)
	V8Demo.view(main, dp + Vector3(8, 2.4, 5), d0.position + Vector3(0, 0.8, 0))
	await _save(main, cnt, "outskirts_deer_bolting", 3)
	main.player.global_position = Vector3(120, 0.2, 40)
	V8Demo.view(main, Vector3(300, 70, 60), Vector3(320, 0, -130))
	await _save(main, cnt, "outskirts_aerial_noon", 10)
	await V8Demo.settle(main, 6 * 60 + 20, 0.5)
	V8Demo.view(main, Vector3(277, 5, -15), Vector3(330, 1, -120))
	await _save(main, cnt, "outskirts_morning_mist", 10)
	await V8Demo.settle(main, 20 * 60 + 50, 0.5)
	V8Demo.view(main, Vector3(345, 2.4, -220), Vector3(326, 0.5, -240))
	await _save(main, cnt, "outskirts_pond_dusk_fireflies", 12)
	await V8Demo.settle(main, 22 * 60 + 30, 0.3)
	V8Demo.view(main, Vector3(225, 2.2, 14), Vector3(237, 2, -2))
	await _save(main, cnt, "outskirts_crossroads_lantern_night", 10)
	main._set_time(13 * 60)
	for q in ["low", "high"]:
		main.clock.set_quality(q)
		V8Demo.view(main, Vector3(250, 22, 40), Vector3(320, 0, -120))
		await _save(main, cnt, "outskirts_quality_%s" % q, 12)
	main.get_tree().quit()

## Clip: -- --movie_v9 (Skyforge Drone Range, then a walk through the Cedar Ridge outskirts, dusk, night)
static func _fly(main: Node, a: Vector3, b: Vector3, la: Vector3, lb: Vector3, secs: float) -> void:
	var c := V8Demo.cam_of(main)
	c.current = true
	var t := 0.0
	while t < secs:
		var k := smoothstep(0.0, 1.0, t / secs)
		c.position = a.lerp(b, k)
		c.look_at(la.lerp(lb, k), Vector3.UP)
		await main.get_tree().process_frame
		t += main.get_process_delta_time()

static func movie_v9(main: Node) -> void:
	V8Demo.prep(main)
	var ac = main.academy
	var dv = main.dive
	var ok: Outskirts = main.outskirts
	main.hud_help.visible = false
	main.hud_clock.get_parent().visible = true
	main.player.visible = true
	main.player.set_physics_process(true)
	# 1. Skyforge Drone Range (CADET), auto-play with ADS bursts
	main._set_time(15 * 60)
	ac.state.flags["credits"] = 3
	ac.refresh_dive_board()
	ac.enter("dive")
	var info: Dictionary = ac.rooms["dive"]
	main.player.stand_up(info["origin"] + info["rigs"][2] + Vector3(0, 0.1, 0.5))
	ac.interact("academy:rig")
	await V8Demo._wait(main, 1.5)
	main.beats.menu.pick(3)
	dv.auto = true
	dv.auto_secs = 75.0
	var t := 0.0
	while t < 16.0 and dv.active != "":
		dv.set_ads(int(t / 2.5) % 2 == 1)
		await main.get_tree().process_frame
		t += main.get_process_delta_time()
	dv.log_out("demo")
	dv.auto = false
	await V8Demo._wait(main, 2.0)
	ac.exit_room()
	main.player.visible = false
	main.player.set_physics_process(false)
	main.player.global_position = Vector3(120, 0.2, 40)
	# 2. down the hill trail into the outskirts, late morning, time running
	main._set_time(10 * 60 + 30)
	main.clock.paused = false
	main.clock.min_per_sec = 2.0
	await _fly(main, Vector3(150, 10, -250), Vector3(205, 3, -246), Vector3(200, 2, -252), Vector3(240, 1.5, -240), 4.0)
	await _fly(main, Vector3(228, 2.4, 14), Vector3(300, 3.0, -18), Vector3(238, 2.2, -2), Vector3(330, 2.0, -40), 5.0)
	await _fly(main, Vector3(300, 3.0, -18), Vector3(376, 3.4, -106), Vector3(330, 2.0, -40), Vector3(400, 8, -140), 5.0)
	var d0: Node3D = ok.deer[0]["node"]
	var dp: Vector3 = d0.position
	V8Demo.view(main, dp + Vector3(9, 2.4, 6), dp + Vector3(0, 0.8, 0))
	main.player.global_position = dp + Vector3(9, 0.2, 0)
	await V8Demo._wait(main, 2.5)
	main.player.global_position = Vector3(120, 0.2, 40)
	# 3. dusk at the pond (time-lapse), then a lantern at the crossroads at night
	main._set_time(19 * 60 + 40)
	main.clock.min_per_sec = 30.0
	await _fly(main, Vector3(350, 2.6, -216), Vector3(342, 2.2, -222), Vector3(326, 0.5, -240), Vector3(326, 0.5, -242), 5.0)
	main._set_time(22 * 60 + 15)
	main.clock.min_per_sec = 2.0
	await _fly(main, Vector3(222, 2.4, 20), Vector3(227, 2.2, 12), Vector3(237, 2.0, -2), Vector3(237, 2.0, -2), 3.0)
	main.clock.paused = true
	main.get_tree().quit()

## Bench: frame ms + draws at outskirts views per quality tier, plus the range in play.
##   -- --bench_v9 [--no-outskirts] [--frames=120]
static func bench_v9(main: Node) -> void:
	V8Demo.prep(main)
	main.hud_help.visible = false
	var tag := "out_off" if V8Demo._has("--no-outskirts") else "out_on"
	var frames := int(V8Demo._arg("--frames=", "120"))
	var views := [["crossroads_1100", 11 * 60, Vector3(226, 2.0, 13), Vector3(238, 2.2, -2)],
		["aerial_1100", 11 * 60, Vector3(300, 70, 60), Vector3(320, 0, -130)],
		["pond_2100", 21 * 60, Vector3(345, 2.4, -220), Vector3(326, 0.5, -240)],
		["campus_quad_1100", 11 * 60, Vector3(64, 7.7, -160), Vector3(64, 7.0, -205)]]
	var lines: Array = []
	for q in V8Demo._arg("--tiers=", "low,medium,high").split(","):
		main.clock.set_quality(q)
		for v in views:
			await V8Demo.settle(main, v[1], 0.5)
			V8Demo.view(main, v[2], v[3], 62.0)
			lines.append(await V8Demo._measure(main, "%s %s %s" % [tag, q, v[0]], frames))
	main.clock.set_quality("medium")
	var ac = main.academy
	main._set_time(15 * 60)
	ac.state.flags["credits"] = 3
	ac.refresh_dive_board()
	ac.enter("dive")
	main.player.visible = true
	main.player.set_physics_process(true)
	var info: Dictionary = ac.rooms["dive"]
	main.player.stand_up(info["origin"] + info["rigs"][2] + Vector3(0, 0.1, 0.5))
	ac.interact("academy:rig")
	await V8Demo._wait(main, 0.5)
	main.beats.menu.pick(3)
	main.dive.auto = true
	main.dive.auto_secs = 75.0
	await V8Demo._wait(main, 1.0)
	lines.append(await V8Demo._measure(main, "%s medium range_play" % tag, frames))
	main.dive.log_out("bench")
	for l in lines:
		print("BENCH_V9 ", l)
	main.get_tree().quit()

## Dec 5 handoff checks: route materials, amber windows + Mill Square cards, golden-hour shade,
## the desk props and the inspect view.  -- --shots_v9_handoff [--shots_base=222]
static func shots_handoff(main: Node) -> void:
	V8Demo.prep(main)
	var cnt := [int(V8Demo._arg("--shots_base=", "222"))]
	var fy := WorldBuilder.FLOOR_Y
	if V8Demo._has("--inspect_only"):
		cnt[0] = 228
		main._set_time(15 * 60)
		for k in ["bird", "book", "book_open"]:
			main.inspect.open(k)
			await _save(main, cnt, "inspect_%s" % k, 6)
			if k == "bird":
				main.inspect.spin(1.6, 0.2)
				await _save(main, cnt, "inspect_bird_turned", 4)
		main.inspect.close()
		main.get_tree().quit()
		return
	main._set_time(12 * 60)
	V8Demo.view(main, Vector3(12.5, 2.6, 2.5), Vector3(7.2, 2.2, -6.5), 55.0)
	await _save(main, cnt, "route_laundromat_stair_noon", 10)
	main._set_time(19 * 60 + 40)
	V8Demo.view(main, Vector3(12.5, 2.6, 2.5), Vector3(7.2, 2.2, -6.5), 55.0)
	await _save(main, cnt, "route_laundromat_stair_golden_shade", 10)
	main._set_time(22 * 60 + 10)
	V8Demo.view(main, Vector3(112, 2.2, 2.0), Vector3(122, 2.6, -12), 60.0)
	await _save(main, cnt, "mill_square_lyric_vape_windows_night", 12)
	V8Demo.view(main, Vector3(114, 2.2, -60), Vector3(116, 2.6, -46), 62.0)
	await _save(main, cnt, "mill_square_diner_spins_windows_night", 12)
	V8Demo.view(main, Vector3(-30, 2.2, 1.5), Vector3(-30, 2.2, 1.5) + Vector3(0, 0, -10), 62.0)
	main._set_time(19 * 60 + 30)
	V8Demo.view(main, Vector3(60, 2.2, 8.6), Vector3(130, 2.5, 2), 62.0)
	await _save(main, cnt, "golden_hour_front_st_blue_violet_shade", 10)
	main._set_time(15 * 60)
	V8Demo.view(main, Vector3(-4.6, fy + 1.55, -11.9), Vector3(-4.6, fy + 0.84, -13.0), 55.0)
	await _save(main, cnt, "desk_carved_bird_and_name_log", 8)
	for k in ["bird", "book", "book_open"]:
		main.inspect.open(k)
		main.inspect.spin(0.0)
		await _save(main, cnt, "inspect_%s" % k, 6)
		if k == "bird":
			main.inspect.spin(1.6, 0.2)
			await _save(main, cnt, "inspect_bird_turned", 4)
	main.inspect.close()
	main.get_tree().quit()

## Batch 2: event outfits and gulls.  -- --shots_v9_batch2 [--shots_base=250]
static func shots_batch2(main: Node) -> void:
	V8Demo.prep(main)
	var cnt := [int(V8Demo._arg("--shots_base=", "250"))]
	main.player.visible = true
	main.player.set_physics_process(false)
	main._set_time(13 * 60)
	main.clock.paused = true
	main.costumes.pinned = true
	var spot := Vector3(-30, 0.1, 1.5)
	main.player.stand_up(spot)
	main.player.model.rotation.y = 0.0
	print("HERO_JULES ", main.player.model is HeroModel)
	for k in ["", "zeus", "knight", "scifi"]:
		main.costumes.set_costume(k)
		V8Demo.view(main, spot + Vector3(0.4, 1.3, 3.4), spot + Vector3(0, 1.0, 0), 45.0)
		await _save(main, cnt, "jules_outfit_%s" % (k if k != "" else "everyday"), 10)
	main.costumes.set_costume("knight")
	JulesCostume.set_visor_up(main.costumes._jules_root(), true)
	V8Demo.view(main, spot + Vector3(0.2, 1.75, 1.2), spot + Vector3(0, 1.65, 0), 35.0)
	await _save(main, cnt, "jules_knight_visor_up_closeup", 8)
	main.costumes.set_costume("")
	# gulls at Ferry Landing
	for gg in main.gulls.gulls:
		print("GULL ", (gg["node"] as Node3D).position)
	var g: Dictionary = main.gulls.gulls[0]
	var gn: Node3D = g["node"]
	var gp: Vector3 = gn.position
	main.player.stand_up(gp + Vector3(6.0, 0.3, -1.0))
	main.player.model.rotation.y = atan2(-6.0, 1.0)
	await V8Demo._wait(main, 1.5)
	V8Demo.view(main, gp + Vector3(-1.6, 0.9, 2.2), gp + Vector3(2.5, 0.6, -0.5), 50.0)
	await _save(main, cnt, "gull_stares_at_jules", 4)
	main.player.stand_up(gn.position + Vector3(3.4, 0.3, 0))
	await V8Demo._wait(main, 0.35)
	V8Demo.view(main, gp + Vector3(-1.0, 1.2, 4.0), gp + Vector3(0.5, 0.5, 0), 55.0)
	await _save(main, cnt, "gull_hops_away", 2)
	main.player.stand_up(gn.position + Vector3(1.2, 0.3, 0))
	await V8Demo._wait(main, 0.8)
	V8Demo.view(main, gp + Vector3(0, 2.0, 8.0), gn.position + Vector3(0, 0.5, 0), 60.0)
	await _save(main, cnt, "gull_flaps_off_squawk", 2)
	main.get_tree().quit()


## Short clip (~22 s): gulls, Zeus/knight outfits, then a golden-hour walk of the outskirts.
##   -- --movie_v9b --write-movie ../renders/work/v9b.avi --fixed-fps 30
static func movie_v9b(main: Node) -> void:
	V8Demo.prep(main)
	main.hud_help.visible = false
	main.hud_clock.get_parent().visible = true
	main.player.visible = true
	main.player.set_physics_process(true)
	main.clock.paused = false
	main.clock.min_per_sec = 2.0
	# 1. Ferry Landing: a gull stares, hops, then flaps off
	main._set_time(14 * 60)
	var gw := 0
	while main.gulls.gulls.is_empty() and gw < 20:
		await main.get_tree().process_frame
		gw += 1
	var gn: Node3D = main.gulls.gulls[0]["node"]
	var gp: Vector3 = gn.position
	main.player.stand_up(gp + Vector3(8.0, 0.3, 0))
	V8Demo.view(main, gp + Vector3(-2.0, 1.2, 3.8), gp + Vector3(3.0, 0.55, 0), 52.0)
	await V8Demo._wait(main, 1.4)
	main.player.stand_up(gp + Vector3(5.0, 0.3, 0))
	await V8Demo._wait(main, 1.8)
	main.player.stand_up(gp + Vector3(3.4, 0.3, 0))
	await V8Demo._wait(main, 1.6)
	main.player.stand_up(gn.position + Vector3(1.4, 0.3, 0))
	await V8Demo._wait(main, 1.6)
	# 2. Toga Day / Foam Joust Fair outfits (pinned so the clock doesn't change them)
	main.costumes.pinned = true
	var spot := Vector3(-24.0, 0.1, 2.0)
	main.player.stand_up(spot)
	main.player.model.rotation.y = 0.35
	main.costumes.set_costume("zeus")
	V8Demo.view(main, spot + Vector3(0.5, 1.45, 3.5), spot + Vector3(0, 1.05, 0), 48.0)
	await V8Demo._wait(main, 3.0)
	main.costumes.set_costume("knight")
	var root: Node3D = main.costumes._jules_root()
	if root:
		JulesCostume.set_visor_up(root, true)
	await V8Demo._wait(main, 3.0)
	main.costumes.set_costume("")
	main.costumes.pinned = false
	main.player.visible = false
	main.player.set_physics_process(false)
	main.player.global_position = Vector3(120, 0.2, 40)
	# 3. Cedar Ridge at golden hour (clock running so the light shifts)
	main._set_time(19 * 60 + 15)
	main.clock.min_per_sec = 6.0
	await _fly(main, Vector3(160, 10, -244), Vector3(228, 3.2, 8), Vector3(225, 0, -252), Vector3(250, 2, -10), 5.0)
	await _fly(main, Vector3(228, 3.2, 8), Vector3(370, 5, -108), Vector3(250, 2, -10), Vector3(400, 8, -140), 5.0)
	main.clock.paused = true
	main.get_tree().quit()
