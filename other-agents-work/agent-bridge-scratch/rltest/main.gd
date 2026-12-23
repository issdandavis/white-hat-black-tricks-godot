extends Node3D
func _ready():
	var sync = load("res://addons/godot_rl_agents/sync.gd").new()
	sync.name = "Sync"
	var body := Node3D.new()
	body.name = "Body"
	add_child(body)
	var ag = load("res://agent.gd").new()
	ag.name = "Agent"
	ag.add_to_group("AGENT")
	body.add_child(ag)
	add_child(sync)
	print("RL_SCRATCH ready")
