class_name PlayerDriver
extends VehicleDriver
## The motor club runs a closed simulation. A practice pass is never a road licence.
var steer := 0.0
var impact := false
var road_test: Callable
var touch := Vector2.ZERO

static func licensed(state: GameState) -> bool:
	return bool(state.flags.get("drivers_license", false))

func kind() -> String:
	return "player"

func tick(ctx, dt: float) -> void:
	var pedal := clampf(Input.get_axis("move_back", "move_forward") + touch.y, -1, 1)
	var turn := clampf(Input.get_axis("move_left", "move_right") + touch.x, -1, 1)
	var handbrake := Input.is_action_pressed("jump")
	var v := vehicle.speed
	var brake := handbrake or pedal * v < 0.0
	var accel := 17.0 if handbrake else (13.0 if brake else (8.0 if pedal else 2.4))
	v = move_toward(v, 0.0 if handbrake else pedal * (21.0 if pedal > 0 else 6.0), accel * dt)
	steer = move_toward(steer, turn, (4.6 if turn else 6.0) * dt)
	# Bicycle steering with speed-sensitive lock. A tap of the handbrake tightens a bend.
	var wheelbase := absf(float(vehicle.spec.axles[0]) - float(vehicle.spec.axles[1]))
	var lock := lerpf(0.55, 0.18, clampf(absf(v) / 21.0, 0, 1))
	var yaw := v * tan(steer * lock) / wheelbase * dt * (1.5 if handbrake else 1.0)
	var heading := vehicle.fwd2.rotated(yaw).normalized()
	var next := vehicle.pos2 + heading * v * dt
	impact = road_test.is_valid() and not road_test.call(next, heading)
	if impact:
		next = vehicle.pos2
		heading = vehicle.fwd2
		v = 0.0
	vehicle.apply_pose(next, heading, v, brake or impact, dt, ctx.cam_pos)
