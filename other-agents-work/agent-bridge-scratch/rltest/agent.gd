extends AIController3D
var x := 0.0
func get_obs() -> Dictionary:
	return {"obs": [x]}
func get_reward() -> float:
	return reward
func get_action_space() -> Dictionary:
	return {"move": {"size": 1, "action_type": "continuous"}}
func set_action(action) -> void:
	x += float(action["move"][0])
	reward = -absf(x)
