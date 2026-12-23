extends Node3D
## Headless training entry (MIT, original):  godot --headless --fixed-fps 60 --path <proj> res://embodied_runner/train_runner.tscn
##   -- --port=0 --bodies=32 --spacing=4
## Physics is stepped only on trainer commands (EmbodiedTrainServer), never by wall-clock time.

func _ready() -> void:
	var args := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--") and a.contains("="):
			var kv := a.substr(2).split("=", true, 1)
			args[kv[0]] = kv[1]
	Engine.physics_jitter_fix = 0.0
	Engine.max_physics_steps_per_frame = 1
	var arena := EmbodiedArena.new()
	add_child(arena)
	arena.setup(clampi(int(args.get("bodies", "16")), 1, 128), float(args.get("spacing", "4.0")))
	arena.reset_all("stand", [])
	var srv := EmbodiedTrainServer.new()
	add_child(srv)
	if srv.start(arena, int(args.get("port", "0"))) < 0:
		get_tree().quit(2)
