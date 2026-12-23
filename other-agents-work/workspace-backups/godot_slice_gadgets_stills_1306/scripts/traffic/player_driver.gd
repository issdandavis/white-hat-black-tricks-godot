class_name PlayerDriver
extends VehicleDriver
## Placeholder for later: Jules driving a car once he has a licence (story flag `drivers_license`).
## Not wired up yet on purpose (Issac: "he wont have a license to start so we can build that up later").
## The seam is ready: Traffic.take_control(car, driver) swaps any car's driver, the car keeps its body,
## collisions, lamps and wheels, and other AI cars already treat every car as an obstacle.
## When this gets built: read move_* / run / jump through InputMap (new drive_* actions), integrate a simple
## bicycle model here, then call vehicle.apply_pose(). Enter/exit lives in main.gd's interact.

static func licensed(state: GameState) -> bool:
	return bool(state.flags.get("drivers_license", false))

func kind() -> String:
	return "player"

func tick(_ctx, _dt: float) -> void:
	pass      # intentionally inert until the licence unlock
