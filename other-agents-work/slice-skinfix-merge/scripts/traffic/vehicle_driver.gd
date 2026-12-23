class_name VehicleDriver
extends RefCounted
## Who is driving a Vehicle. The traffic system calls tick() once per physics tick for every car; a driver
## decides speed and path and hands back a pose through vehicle.apply_pose(). Two kinds are planned:
##   TrafficAIDriver  (scripts/traffic/ai_driver.gd)   lane-following ambient traffic (now)
##   PlayerDriver     (scripts/traffic/player_driver.gd) Jules at the wheel, after the licence unlock (later)
## Swapping is just `vehicle.driver = PlayerDriver.new()` (and the traffic system then treats that car as an
## obstacle for everyone else, like any other car).

var vehicle: Vehicle

func attach(v: Vehicle) -> void:
	vehicle = v

## ctx: the traffic system (obstacles, the lane graph, node reservations, sim clock).
func tick(_ctx, _dt: float) -> void:
	pass

func kind() -> String:
	return "none"
