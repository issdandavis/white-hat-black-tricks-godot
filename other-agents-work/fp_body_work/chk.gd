extends SceneTree
func _init():
	for p in ["res://scripts/body_edit_modifier.gd", "res://scripts/fp_body_edit.gd", "res://scripts/hand_joint_model.gd", "res://scripts/agent_actions.gd", "res://scripts/agent_bridge.gd", "res://scripts/main.gd"]:
		var s = load(p)
		print(p, " can_instantiate=", s.can_instantiate() if s else false)
	quit()
