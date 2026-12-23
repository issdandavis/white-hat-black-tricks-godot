extends SceneTree
## Dec 9: load a room-kit test catalog through the game's own inventory loader (Unpacking._load_catalog)
## and print what the game would see. Usage:
##   godot --headless --path godot_slice -s res://tools/agent_client/kit_load_check.gd -- --kit=/abs/path/kit.json
func _init() -> void:
	var path := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--kit="):
			path = a.substr(6)
	var u = load("res://scripts/unpacking.gd").new()
	u.catalog_path = path
	u._load_catalog()
	var counts := {}
	var ids: Array = u.catalog.keys()
	ids.sort()
	for id in ids:
		var st: String = u.status_of(id)
		counts[st] = int(counts.get(st, 0)) + 1
		print("KIT_ITEM %s status=%s price=%s raw_price=%s order=%s" % [id, st, u.price_of(id), str(u.catalog[id].get("price_usd")), str(u.catalog[id].get("order_number"))])
	print("KIT_LOAD n=%d counts=%s" % [ids.size(), JSON.stringify(counts)])
	u.free()
	quit(0)
