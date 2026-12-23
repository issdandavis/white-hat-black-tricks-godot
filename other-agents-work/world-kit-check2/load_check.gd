extends SceneTree
func _initialize():
	var w = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	root.add_child(w)
	await process_frame
	print("LOADED children=", w.get_child_count(), " lamps=", get_nodes_in_group("wk_sodium_light").size())
	quit()
