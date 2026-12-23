class_name LocoFeel
extends RefCounted
## Dec 11 movement pass (Graphy 2): stick shaping, speed curves and smooth facing for the on-foot player.
## Numbers follow Peyton's controls_spec.md §5/§8 (deadzone 0.15-0.20 with a response curve, walk/jog/sprint
## 1.5/3.3/5.2 m/s, reach walk 0.15-0.25 s, jog 0.30-0.40 s, jog->sprint 0.4-0.6 s, stop from jog 0.25-0.35 s
## with < 0.05 m slide, turn-in-place only for >= 90 deg flicks with a <= 0.30 s lock).

const STICK_INNER := 0.18       # radial deadzone (Peyton: 0.15-0.20)
const STICK_OUTER := 0.95       # full tilt reached a little before the rim
const LOOK_CURVE := 1.6         # right stick response: slow near centre, faster at the edge
const WALK_MIN := 0.55          # slowest analog walk (m/s); below this the clips shuffle
const HALF_TILT := 0.5          # under half tilt = slower walk; over = full walk (or jog with tilt_jog)
static var tilt_jog := false    # Peyton §2 "sprint-assist": full stick tilt jogs without holding Run

## Radial deadzone + rescale (no axial "snapping" to the cardinal directions).
static func shape_stick(v: Vector2, inner := STICK_INNER, outer := STICK_OUTER, curve := 1.0) -> Vector2:
	var m := v.length()
	if m < inner:
		return Vector2.ZERO
	var t := clampf((m - inner) / (outer - inner), 0.0, 1.0)
	return v / m * pow(t, curve)

## Raw move input (keyboard is already 0/1; pads get the radial deadzone). Returns shaped vector, length 0..1.
static func move_input(left: StringName, right: StringName, fwd: StringName, back: StringName) -> Vector2:
	var raw := Input.get_vector(left, right, fwd, back, 0.02)
	return shape_stick(raw)

static func look_input(left: StringName, right: StringName, down: StringName, up: StringName) -> Vector2:
	var raw := Vector2(Input.get_axis(left, right), Input.get_axis(down, up))
	return shape_stick(raw, STICK_INNER, STICK_OUTER, LOOK_CURVE)

## Target ground speed for a stick magnitude and gait.
static func target_speed(mag: float, gait: String, walk: float, jog: float, sprint: float) -> float:
	if mag < 0.01:
		return 0.0
	match gait:
		"sprint":
			return sprint
		"jog":
			return lerpf(walk, jog, clampf((mag - 0.3) / 0.6, 0.0, 1.0)) if mag < 0.9 else jog
	if mag < HALF_TILT:
		return lerpf(WALK_MIN, walk, mag / HALF_TILT)
	if tilt_jog and mag > 0.9:
		return jog
	return walk

## Front-loaded acceleration (you lean into a start, then settle onto the speed) and a planted stop.
## accel = the gait's nominal m/s^2 (same average as a linear ramp); decel for stopping / slowing.
static func approach_speed(v: float, target: float, accel: float, decel: float, delta: float) -> float:
	if target > v:
		var k := 1.25 - 0.45 * clampf(v / maxf(target, 0.01), 0.0, 1.0)   # 1.25x at rest -> 0.8x near the top (same average as linear)
		return minf(v + accel * k * delta, target)
	# slowing: firm at speed, soft in the last 0.4 m/s so the stop doesn't snap
	var d := decel * (0.55 + 0.45 * clampf(v / 1.5, 0.0, 1.0))
	return maxf(v - d * delta, target)

## Smooth facing: rotate toward the wanted yaw with an ease-out (no snap, no overshoot), capped by turn rate.
static func turn_toward(cur: float, want: float, max_deg_s: float, delta: float, stiffness := 14.0) -> float:
	var diff := wrapf(want - cur, -PI, PI)
	var step := diff * (1.0 - exp(-stiffness * delta))
	var cap := deg_to_rad(max_deg_s) * delta
	return cur + clampf(step, -cap, cap)
