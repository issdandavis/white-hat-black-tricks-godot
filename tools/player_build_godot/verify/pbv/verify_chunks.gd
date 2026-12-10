## Round-trip check, Godot side: a live build saved by Build Mode -> `wb import-live` -> `wb export` chunks.
## run_verify.py links the export at res://world_build. Args after `--`: --live=<live build JSON>.
## Instantiates every chunk, matches each lb_<build>_<piece> node to the saved piece (position + yaw),
## counts StaticBody3D collision on structures and raycasts the decks. Prints `PBV_CHUNKS {json}`, quits 0/1.
## MIT License - original code for White Hat, Black Tricks.
extends Node3D

var checks := 0
var failures: Array[String] = []
var live_path := ""

func check(cond: bool, what: String) -> void:
	checks += 1
	if cond:
		print("PBV ok   ", what)
	else:
		failures.append(what)
		print("PBV FAIL ", what)

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--live="):
			live_path = a.substr(7)
	_run.call_deferred()

func _find_entities(n: Node, out: Dictionary) -> void:
	for c in n.get_children():
		if c.has_meta("wb_id") and String(c.get_meta("wb_id")).begins_with("lb.") and c is Node3D and not c is StaticBody3D:
			out[String(c.get_meta("wb_id"))] = c
		_find_entities(c, out)

## Same slug as world_build.live_import.tag_safe(): lowercase, runs of other chars -> "-", max 24.
func _tag_safe(s: String) -> String:
	var re := RegEx.create_from_string("[^a-z0-9_\\-]+")
	var t := re.sub(s.to_lower(), "-", true)
	while t.begins_with("-") or t.begins_with("_"):
		t = t.substr(1)
	while t.ends_with("-") or t.ends_with("_"):
		t = t.left(-1)
	t = t.left(24)
	while t.ends_with("-") or t.ends_with("_"):
		t = t.left(-1)
	return t if t != "" else "x"

func _ray_down(x: float, z: float) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 30, z), Vector3(x, -5, z))
	return get_world_3d().direct_space_state.intersect_ray(q)

func _run() -> void:
	var live = JSON.parse_string(FileAccess.get_file_as_string(live_path))
	check(typeof(live) == TYPE_DICTIONARY and live.get("schema") == "player_build/live/1", "live build JSON readable (%s)" % live_path)
	if typeof(live) != TYPE_DICTIONARY:
		_finish({})
		return
	var tag := _tag_safe(String(live["build_id"]))
	var dir := DirAccess.open("res://world_build/chunks")
	check(dir != null, "export chunks mounted at res://world_build/chunks")
	var n_chunks := 0
	if dir:
		for f in dir.get_files():
			if f.ends_with(".tscn"):
				var ps := load("res://world_build/chunks/" + f) as PackedScene
				check(ps != null, "chunk %s loads" % f)
				if ps:
					add_child(ps.instantiate())
					n_chunks += 1
	await get_tree().physics_frame
	await get_tree().physics_frame
	var ents := {}
	_find_entities(self, ents)
	var matched := 0
	var bodies := 0
	var structures := 0
	var worst := 0.0
	for p in live["pieces"]:
		var wid := "lb.%s.%s" % [tag, p["id"]]
		var node: Node3D = ents.get(wid)
		if node == null:
			check(false, "piece %s (%s) exported" % [p["id"], p["piece"]])
			continue
		var want := Vector3(p["pos"][0], p["pos"][1], p["pos"][2])
		var d := node.global_position.distance_to(want)
		var yaw := fposmod(rad_to_deg(node.global_basis.get_euler().y), 360.0)
		var dyaw := absf(fposmod(yaw - float(p["rot_y"]) + 180.0, 360.0) - 180.0)
		worst = maxf(worst, d)
		if d < 0.01 and dyaw < 0.1:
			matched += 1
		else:
			check(false, "piece %s pose %s yaw %.1f matches saved %s yaw %.1f" % [p["id"], node.global_position, yaw, want, p["rot_y"]])
		if p["category"] == "structures":
			structures += 1
			var body := node.get_node_or_null("Body") as StaticBody3D
			if body and body.get_child_count() > 0 and body.get_child(0) is CollisionShape3D and (body.get_child(0) as CollisionShape3D).shape:
				bodies += 1
			check(bool(node.get_meta("wb_structure", false)), "structure %s carries wb_structure metadata" % p["id"])
	check(n_chunks > 0, "%d chunks instantiated" % n_chunks)
	check(matched == live["pieces"].size(), "all %d saved pieces exported at the same pose (%d matched, worst %.4f m)" % [live["pieces"].size(), matched, worst])
	check(structures > 0 and bodies == structures, "every structure has StaticBody3D collision (%d/%d)" % [bodies, structures])
	var hit_floor := _ray_down(2.0, -10.0)   # roof first: it sits over the upper floor
	check(not hit_floor.is_empty() and hit_floor["position"].y > 7.5, "roof collision over the upper room (hit y=%s)" % (hit_floor["position"].y if not hit_floor.is_empty() else "none"))
	var hit_deck := _ray_down(9.0, -10.0)
	check(not hit_deck.is_empty() and absf(hit_deck["position"].y - 4.0) < 0.06, "platform deck collision at y=4 (hit y=%s)" % (hit_deck["position"].y if not hit_deck.is_empty() else "none"))
	var hit_ramp := _ray_down(2.0, -6.0)
	check(not hit_ramp.is_empty() and absf(hit_ramp["position"].y - 2.0) < 0.3, "ramp collision mid-slope y~2 (hit y=%s)" % (hit_ramp["position"].y if not hit_ramp.is_empty() else "none"))
	_finish({"chunks": n_chunks, "pieces": live["pieces"].size(), "matched": matched, "structure_bodies": bodies, "worst_pos_err": worst})

func _finish(info: Dictionary) -> void:
	print("PBV_CHUNKS ", JSON.stringify({"checks": checks, "fail_count": failures.size(), "failures": failures, "info": info}))
	get_tree().quit(0 if failures.is_empty() else 1)
