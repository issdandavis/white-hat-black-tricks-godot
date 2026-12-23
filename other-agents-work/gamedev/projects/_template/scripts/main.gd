extends Node2D
## Starter script. Replace with your game logic.

const VERSION := "0.1.0"

func _ready() -> void:
	print("Template v%s running on Godot %s" % [VERSION, Engine.get_version_info().string])

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_tree().quit()
