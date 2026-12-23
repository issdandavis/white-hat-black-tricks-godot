## Scratch (not shipped): the kit with use_districts = false must behave like the pre-district kit.
extends SceneTree
func _initialize() -> void:
	create_timer(3000.0).timeout.connect(func(): print("WATCHDOG"); quit(2))
	_run.call_deferred()
func _run() -> void:
	var w: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	w.set("use_districts", false)
	root.add_child(w)
	for k in 10: await process_frame
	var tm: ShaderMaterial = w.get_node("Terrain").material
	print("BACKCOMPAT district nodes left: ", ["DistrictDressing", "DistrictZoneManager", "RouteGlint"].filter(func(n): return w.get_node_or_null(n) != null),
		" use_district_ground=", tm.get_shader_parameter("use_district_ground"), " foliage=", w.get_node("Foliage").stats)
	var lamps := {}
	for l in get_nodes_in_group("wk_sodium_light"): lamps[(l as Light3D).light_color.to_html(false)] = 1
	print("BACKCOMPAT lamp colours: ", lamps.keys())
	quit()
