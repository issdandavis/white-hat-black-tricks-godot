extends SceneTree
## Dec 22: can a player walk from town into the Cedar Ridge countryside and back, and is every other edge shut?
## Physics queries on the real main scene, no walking (checks/east_wall.py does the walking by the stick).
##   godot --headless --fixed-fps 60 --path . -s res://tools/east_road_check.gd
var passes := 0
var fails: Array = []
var space: PhysicsDirectSpaceState3D

func ok(c: bool, label: String) -> void:
	if c:
		passes += 1
		print("EAST_OK   ", label)
	else:
		fails.append(label)
		print("EAST_FAIL ", label)

func _initialize() -> void:
	_run.call_deferred()

## Distance to the first solid thing, or -1. The player and the townsfolk do not count as an edge.
func _ray(a: Vector3, b: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(a, b)
	var skip: Array[RID] = []
	for i in 12:
		q.exclude = skip
		var h := space.intersect_ray(q)
		if h.is_empty():
			return -1.0
		if h.collider is StaticBody3D:
			return a.distance_to(h.position)
		skip.append(h.rid)
	return -1.0

func _floor(x: float, z: float) -> float:
	var top := 12.0
	var d := _ray(Vector3(x, top, z), Vector3(x, -6.0, z))
	return top - d if d >= 0.0 else -99.0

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
	space = m.get_world_3d().direct_space_state
	# 1. both roads: no wall across them, over their whole width, both ways
	for road in [["gate road", 4.5, 2.5], ["hill trail", -250.0, 2.0]]:
		var blocked := 0
		var worst := 0.0
		var last := -99.0
		for k in 9:
			var z: float = road[1] + lerpf(-road[2], road[2], k / 8.0)
			for h in [0.5, 1.0, 1.7]:
				# follow the ground in short steps, so a sloping trail is not mistaken for a wall
				for i in 20:
					var x := 180.0 + i
					var a := Vector3(x, _floor(x, z) + h, z)
					var b := Vector3(x + 1.0, _floor(x + 1.0, z) + h, z)
					if a.y < -20.0 or b.y < -20.0 or _ray(a, b) >= 0.0 or _ray(b, a) >= 0.0:
						blocked += 1
		for i in 81:
			var y := _floor(180.0 + i * 0.25, road[1])
			if last > -90.0:
				worst = maxf(worst, absf(y - last))
			last = y
		ok(blocked == 0, "%s: nothing in the way from x 180 to 200 (%d blocked)" % [road[0], blocked])
		ok(last > -90.0 and worst < 0.2, "%s: ground all the way, biggest step %.2f m" % [road[0], worst])
	# 2. every other edge is shut: from inside outwards, every 2 m, at knee and chest height
	var edges := [
		["town, east side", "z", -300.0, 69.0, 183.0, 187.0],
		["countryside, east side", "z", -339.0, 69.0, 466.0, 474.0],
		["countryside, south side", "x", 186.0, 469.0, 66.0, 74.0],
		["countryside, north side", "x", 191.0, 469.0, -336.0, -344.0],
		["strip by the town, north end", "x", 186.0, 190.0, -297.0, -303.0],
		["countryside, north-west corner", "z", -339.0, -302.0, 193.0, 187.0],
	]
	for e in edges:
		var holes: Array = []
		var t: float = e[2]
		while t <= e[3]:
			var road_here: bool = e[0] == "town, east side" and (absf(t - 4.5) <= 8.5 or absf(t + 250.0) <= 5.0)
			if not road_here:
				for h in [0.5, 1.4]:
					var a := Vector3(e[4], h, t) if e[1] == "z" else Vector3(t, h, e[4])
					var b := Vector3(e[5], h, t) if e[1] == "z" else Vector3(t, h, e[5])
					if _ray(a, b) < 0.0:
						holes.append(snappedf(t, 0.1))
			t += 2.0
		ok(holes.is_empty(), "%s is shut%s" % [e[0], "" if holes.is_empty() else ", open at %s" % str(holes.slice(0, 8))])
	if fails.is_empty():
		print("EAST_ROAD_CHECK PASS %d/%d" % [passes, passes])
	else:
		print("EAST_ROAD_CHECK FAIL %d of %d: %s" % [fails.size(), fails.size() + passes, "; ".join(fails)])
	quit(0 if fails.is_empty() else 1)
