class_name SimTime
extends RefCounted
## Agent bridge: a game-time millisecond clock. main.gd ticks it every frame and zeroes it when the
## scene loads. With the bridge on, gameplay that used to read the wall clock (gull circling, the
## Training autopilot's strafe) reads this instead, so the same seed + actions replay identically.

static var ms := 0.0
static var bridge_on := false

static func tick(delta: float) -> void:
	ms += delta * 1000.0

static func now_ms() -> int:
	return int(ms) if bridge_on else Time.get_ticks_msec()
