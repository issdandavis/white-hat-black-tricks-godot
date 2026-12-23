extends SceneTree
## Dec 12: the skatepark door on the real main scene: focus prompt at the street gate, enter keeping the board
## (park_mode on, rails registered), ride a bit, exit prompt, exit back to Front St (park_mode off, rails gone).
##   godot --headless --fixed-fps 60 --path . -s res://tools/skatepark_door_check.gd
var passes := 0
var fails: Array = []

func ok(c: bool, label: String) -> void:
	if c:
		passes += 1
		print("DOOR_OK   ", label)
	else:
		fails.append(label)
		print("DOOR_FAIL ", label)

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	var m: Node
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == "res://scenes/main.tscn" and cs.get("free_loop") != null:
			m = cs
			break
	for i in 30:
		await physics_frame
	var it: Interiors = m.interiors
	var pl = m.player
	var edges0: int = m.route.edges.size()
	pl.global_position = Vector3(40.0, 0.1, -2.3)
	await physics_frame
	if pl.board_state != "ride":
		pl.board_action()
	var f: Array = it.focus(pl.global_position)
	ok(f.size() == 2 and str(f[0]) == "interior:enter:skatepark", "street gate prompt (%s)" % str(f))
	it.interact(str(f[0]))
	for i in 20:
		await physics_frame
	ok(it.current == "skatepark" and it.node != null and pl.board_state == "ride", "entered, still on the board")
	ok(pl.park_mode and m.route.edges.size() == edges0 + 9, "park_mode on, 2 rails + 7 lips registered")
	var y0: float = pl.global_position.y
	pl.speed = 5.0
	await get_root().get_tree().create_timer(0.0).timeout
	for i in 90:
		await physics_frame
	ok(absf(pl.global_position.y - y0) < 0.6 and pl.global_position.z < Interiors.BASE.z + 15.4 - 0.5, "rode forward on the park floor (z %.1f)" % (pl.global_position.z - Interiors.BASE.z))
	pl.global_position = Interiors.BASE + Vector3(0, 0.1, 17.0)
	pl.speed = 0.0
	await physics_frame
	var f2: Array = it.focus(pl.global_position)
	ok(f2.size() == 2 and str(f2[0]) == "interior:exit", "exit prompt (%s)" % str(f2))
	it.interact("interior:exit")
	for i in 10:
		await physics_frame
	ok(it.current == "" and pl.global_position.distance_to(Vector3(40.0, 0.1, -2.3)) < 1.0, "back on Front St (%s)" % str(pl.global_position))
	ok(not pl.park_mode and m.route.edges.size() == edges0, "park_mode off, rails removed")
	if fails.is_empty():
		print("SKATEPARK_DOOR_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("SKATEPARK_DOOR_CHECK FAIL: ", "; ".join(fails))
		quit(1)
