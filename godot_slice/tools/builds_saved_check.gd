extends SceneTree
## Dec 22: what the player built comes back with the save, and a new game starts without it.
##   godot --headless --fixed-fps 60 --path . -s res://tools/builds_saved_check.gd
## Uses its own save file (user://builds_check.json), never the player's.
var passes := 0
var fails: Array = []

func ok(c: bool, label: String) -> void:
	if c:
		passes += 1
		print("BUILDS_OK   ", label)
	else:
		fails.append(label)
		print("BUILDS_FAIL ", label)

func _initialize() -> void:
	_run.call_deferred()

func _start() -> Node:
	GameState.pending = {}
	change_scene_to_file("res://scenes/main.tscn")
	await process_frame
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == "res://scenes/main.tscn" and cs.get("free_loop") != null:
			for k in 30:
				await physics_frame
			return cs
	return null

func _place(m: Node, x: float) -> bool:
	var pb = m.player_build
	for def in pb.pieces.list("structures"):
		var r: Dictionary = pb.place_at(str(def["key"]), Vector3(x, pb.ground_y(x, -30.0, 0.5), -30.0), 0.0, {"by": "player"})
		if bool(r.get("ok", false)):
			return true
	return false

func _run() -> void:
	GameState.save_path = "user://builds_check.json"
	GameState.delete_save()
	for p in ["user://live_builds/playtest.json"]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(p))
	var m := await _start()
	ok(m != null and m.player_build.build_log.count() == 0, "a fresh game has no buildings")
	var placed := 0
	for x in [58.0, 64.0, 70.0]:
		placed += int(_place(m, x))
	ok(placed == 3, "placed 3 pieces on the plaza (%d)" % placed)
	m.save_game()
	var ids: Array = m.player_build.build_log.pieces.keys()
	ids.sort()
	_place(m, 76.0)
	ok(m.player_build.build_log.count() == 4, "a fourth piece after the save")
	m.load_game()
	await process_frame
	var back: Array = m.player_build.build_log.pieces.keys()
	back.sort()
	ok(back == ids, "F9 brings back exactly the 3 saved pieces")
	m = await _start()
	back = m.player_build.build_log.pieces.keys()
	back.sort()
	ok(back == ids and m.player_build.nodes.size() == 3, "after closing and starting again they stand there (%d)" % m.player_build.nodes.size())
	GameState.delete_save()
	m = await _start()
	ok(m.player_build.build_log.count() == 0, "a new game starts without them")
	m.save_game()
	m = await _start()
	ok(m.player_build.build_log.count() == 0, "and stays without them after its first save")
	GameState.delete_save()
	print("BUILDS_SAVED_CHECK %s %d/%d" % ["PASS" if fails.is_empty() else "FAIL", passes, passes + fails.size()])
	quit(0 if fails.is_empty() else 1)
