extends Node
class W extends CharacterBody3D:
	var hint := {}
	func get_camera_hint() -> Dictionary:
		return hint
func _ready() -> void:
	var w := W.new(); add_child(w)
	var rig := CameraRig.new(); rig.use_builtin_input = false; add_child(rig); rig.attach(w, {"yaw": 1.0, "pitch": -0.12})
	w.hint = {"velocity": Vector3(0, 0, -5.2), "gait": "sprint", "move_input": Vector2(0.1, -1.0), "facing_yaw": 0.0}
	for i in 200:
		await get_tree().physics_frame
		if i % 20 == 0: print(i, " yaw=", rig.yaw, " off=", rig.recenter_offset(), " idle=", rig._look_idle, " mode=", rig.mode, " view=", rig.get_state()["view_yaw"])
	get_tree().quit()
