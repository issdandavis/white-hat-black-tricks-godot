class_name LooksToday
extends RefCounted
const OUT := "/workspace/looks-pass-work/shots_today/"
static func s(main: Node, name: String, frames := 14) -> void:
	await main._shot(OUT + name + ".png", frames)
static func run(main: Node) -> void:
	V8Demo.prep(main)
	var y0 := WorldBuilder.FLOOR_Y
	# bedroom, from above the dollhouse, morning and golden hour
	main.player.global_position = Vector3(120, 0.2, 40)
	await V8Demo.settle(main, 7 * 60 + 40, 0.5)
	main.clock.paused = true
	V8Demo.view(main, Vector3(-3.75, y0 + 6.2, -7.6), Vector3(-3.75, y0 + 0.6, -12.2), 62.0)
	await s(main, "today_bedroom_top_0740")
	V8Demo.view(main, Vector3(-2.7, y0 + 1.7, -10.0), Vector3(-4.8, y0 + 0.9, -13.0), 75.0)
	await s(main, "today_bedroom_eye_0740")
	main._set_time(19 * 60 + 30)
	V8Demo.view(main, Vector3(-3.75, y0 + 6.2, -7.6), Vector3(-3.75, y0 + 0.6, -12.2), 62.0)
	await s(main, "today_bedroom_top_1930")
	# lab (classroom)
	var ac = main.academy
	main._set_time(8 * 60 + 35)
	ac.enter("lab")
	var o: Vector3 = ac.rooms["lab"]["origin"]
	V8Demo.view(main, o + Vector3(-3.6, 3.3, 5.9), o + Vector3(1.0, 1.1, -6.0), 70.0)
	for k in 20:
		ac.tick(0.05)
		await main.get_tree().process_frame
	await s(main, "today_lab_wide")
	V8Demo.view(main, o + Vector3(1.0, 1.7, 2.0), o + Vector3(-3.0, 0.8, -3.0), 65.0)
	await s(main, "today_lab_desks")
	ac.exit_room()
	# countryside
	main.player.global_position = Vector3(120, 0.2, 40)
	await V8Demo.settle(main, 11 * 60, 1.0)
	main.clock.paused = true
	V8Demo.view(main, Vector3(226, 2.0, 13), Vector3(238, 2.2, -2), 70.0)
	await s(main, "today_country_crossroads_1100", 8)
	V8Demo.view(main, Vector3(250, 1.7, 3.0), Vector3(285, 1.2, -25), 62.0)
	await s(main, "today_country_ground_1100", 8)
	V8Demo.view(main, Vector3(199, 1.7, -160), Vector3(230, 1.5, -190), 62.0)
	await s(main, "today_country_forest_1100", 8)
	main._set_time(19 * 60 + 30)
	V8Demo.view(main, Vector3(250, 1.7, 3.0), Vector3(285, 1.2, -25), 62.0)
	await s(main, "today_country_ground_1930", 8)
	main.get_tree().quit()
