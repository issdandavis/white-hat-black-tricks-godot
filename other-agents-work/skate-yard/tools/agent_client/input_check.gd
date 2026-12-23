extends SceneTree
func _init() -> void:
	load("res://scripts/main.gd").setup_input()
	var bad := 0
	for a in InputConfig.DEFAULTS:
		for spec in InputConfig.DEFAULTS[a]:
			if spec.has("key") and OS.find_keycode_from_string(str(spec["key"])) == 0:
				print("BAD_KEY ", a, " ", spec); bad += 1
		print("ACTION ", a, " ", InputMap.action_get_events(a).size(), " kbm=", InputConfig.glyph(a, "kbm"), " pad=", InputConfig.glyph(a, "pad"))
	InputConfig.last_device = "pad"
	print("PROMPT ", InputConfig.prompt("[E] talk to Mara"), " | ", InputConfig.prompt("[Q] drop the board and skate"))
	print("INPUT_CHECK bad=", bad)
	quit(0)
