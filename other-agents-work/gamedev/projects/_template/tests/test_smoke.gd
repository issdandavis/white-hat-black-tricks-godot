extends SceneTree
## Headless smoke test:  godot --headless --path . -s res://tests/test_smoke.gd

func _init() -> void:
	var packed: PackedScene = load("res://scenes/main.tscn")
	assert(packed != null, "main scene failed to load")
	var inst := packed.instantiate()
	assert(inst.has_node("Label"), "Label missing")
	print("SMOKE TEST PASSED")
	inst.free()
	quit(0)
