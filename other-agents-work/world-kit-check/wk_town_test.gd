## Scratch (not shipped): Dec 10 town kit checks - toggles, window mood glow, colliders, catalog rules.
extends SceneTree
func _initialize() -> void:
	create_timer(600.0).timeout.connect(func(): print("WATCHDOG"); quit(2))
	_run.call_deferred()
func _count(w: Node, cls: String) -> int: return w.find_children("*", cls, true, false).size()
func _case(label: String, props: Dictionary) -> Node3D:
	var w: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	for k in props: w.set(k, props[k])
	root.add_child(w)
	for i in 6: await process_frame
	var tb := w.get_node_or_null("TownBuilder")
	var town := w.get_node_or_null("PlaceholderTown")
	var grey := town.get_child_count() if town else 0
	print("TOWN %s builder=%s stats=%s greybox_children=%d foliage_keepout=%d" % [label, tb != null, str(tb.stats) if tb else "-", grey, (w.get_node("Foliage").get("extra_keep_out") as Array).size()])
	return w
func _run() -> void:
	var cat = JSON.parse_string(FileAccess.get_file_as_string("res://world_kit/prop_catalog.json"))
	var bad := []
	for p in cat.props:
		if not (p.license in ["original", "CC0"]): bad.append(p.id)
		if not ResourceLoader.exists("res://world_kit/" + p.glb_path): bad.append("missing:" + p.id)
	print("CATALOG props=%d bad=%s" % [cat.props.size(), bad])
	var w := await _case("default", {})
	var tb = w.get_node("TownBuilder"); var lit = w.get_node("WorldLighting")
	for m in [0, 1, 2]:
		lit.mood = m; lit.apply(); await process_frame
		var on := 0
		for l in get_nodes_in_group("wk_sodium_light"): if (l as Light3D).visible: on += 1
		var e := -1.0
		for k in tb._win: e = tb._win[k].emission_energy_multiplier
		print("MOOD %d window_energy=%.2f lights_on=%d" % [m, e, on])
	var bodies := 0
	for n in tb.find_children("*", "StaticBody3D", true, false): bodies += 1
	print("COLLIDERS town static bodies=%d" % bodies)
	# a ray down onto the stair, the alley and the sidewalk must hit a town collider
	var space := (w as Node3D).get_world_3d().direct_space_state
	for pt in [Vector3(625.0, 60, 127.5), Vector3(58.0, 30, 140.0), Vector3(-66.9, 30, -50.0), Vector3(30.0, 30, 102.0)]:
		var q := PhysicsRayQueryParameters3D.create(pt, pt - Vector3(0, 80, 0))
		var hit := space.intersect_ray(q)
		print("RAY %s -> %s y=%.2f" % [pt, (hit.collider as Node).name if hit else "none", hit.position.y if hit else NAN])
	w.queue_free(); await process_frame
	w = await _case("use_town_kit=false", {"use_town_kit": false}); w.queue_free(); await process_frame
	w = await _case("placeholder_town=false", {"placeholder_town": false}); w.queue_free(); await process_frame
	w = await _case("use_districts=false", {"use_districts": false}); w.queue_free(); await process_frame
	quit()
