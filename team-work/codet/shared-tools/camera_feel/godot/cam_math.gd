class_name CamMath
extends RefCounted
## camera_feel Godot port (MIT, original). Pure static camera-feel math; mirrors
## /workspace/shared-tools/camera_feel/camera_feel.py and is checked against its vectors.json.
## Canonical copy: shared-tools/camera_feel/godot/cam_math.gd (the camera_rig addon carries an identical copy).

const LN2 := 0.6931471805599453
const EPS := 1e-5

static func halflife_to_damping(halflife: float) -> float:
	return (4.0 * LN2) / (maxf(halflife, 0.0) + EPS)

## Exponential follow; after `halflife` s half the gap is closed. Exact for any dt.
static func damper(x: float, goal: float, halflife: float, dt: float) -> float:
	if halflife <= 0.0:
		return goal
	return goal + (x - goal) * pow(2.0, -dt / halflife)

static func damper_v3(x: Vector3, goal: Vector3, halflife: float, dt: float) -> Vector3:
	if halflife <= 0.0:
		return goal
	return goal + (x - goal) * pow(2.0, -dt / halflife)

## Critically damped spring (Holden "Spring-It-On" halflife convention). Returns Vector2(x, v).
static func spring(x: float, v: float, goal: float, halflife: float, dt: float) -> Vector2:
	if halflife <= 0.0:
		return Vector2(goal, 0.0)
	var y := halflife_to_damping(halflife) / 2.0
	var j0 := x - goal
	var j1 := v + j0 * y
	var e := exp(-y * dt)
	return Vector2(e * (j0 + j1 * dt) + goal, e * (v - j1 * y * dt))

## Same spring on Vector3; `vel` is updated in place through the returned array [x, v].
static func spring_v3(x: Vector3, v: Vector3, goal: Vector3, halflife: float, dt: float) -> Array:
	if halflife <= 0.0:
		return [goal, Vector3.ZERO]
	var y := halflife_to_damping(halflife) / 2.0
	var j0 := x - goal
	var j1 := v + j0 * y
	var e := exp(-y * dt)
	return [e * (j0 + j1 * dt) + goal, e * (v - j1 * y * dt)]

## Wrap to (-PI, PI].
static func wrap_angle(a: float) -> float:
	a = fmod(a + PI, TAU)
	if a <= 0.0:
		a += TAU
	return a - PI

static func spring_angle(x: float, v: float, goal: float, halflife: float, dt: float) -> Vector2:
	return spring(x, v, x + wrap_angle(goal - x), halflife, dt)

## Radial deadzone + response curve. Direction kept; output magnitude 0..1.
static func stick_curve(s: Vector2, deadzone := 0.15, exponent := 2.0, outer := 0.98) -> Vector2:
	var r := s.length()
	if r <= deadzone or r == 0.0:
		return Vector2.ZERO
	var n := minf(1.0, (r - deadzone) / maxf(outer - deadzone, EPS))
	return s / r * pow(n, exponent)

## Turn boost multiplier after the stick has been at the edge for `delay` s. `held` is caller-owned state.
static func accel_ramp(magnitude: float, held: float, dt: float, edge := 0.9, delay := 0.25, ramp := 0.4, boost := 1.6) -> Vector2:
	if magnitude < edge:
		return Vector2(1.0, 0.0)
	held += dt
	var k := clampf((held - delay) / maxf(ramp, EPS), 0.0, 1.0)
	return Vector2(1.0 + (boost - 1.0) * k, held)       # (multiplier, new held)

static func mouse_degrees(counts: float, sensitivity: float, deg_per_count := 0.022) -> float:
	return counts * sensitivity * deg_per_count

static func zoom_sensitivity_scale(base_vfov_deg: float, zoom_vfov_deg: float) -> float:
	return tan(deg_to_rad(zoom_vfov_deg) / 2.0) / tan(deg_to_rad(base_vfov_deg) / 2.0)

static func vfov_from_hfov(hfov_deg: float, aspect: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(hfov_deg) / 2.0) / aspect))

static func hfov_from_vfov(vfov_deg: float, aspect: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(vfov_deg) / 2.0) * aspect))

static func fov_for_magnification(base_vfov_deg: float, magnification: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(base_vfov_deg) / 2.0) / maxf(magnification, 1e-3)))

## Heart 0..1: rises with exertion, settles when calm.
static func heart_step(value: float, exertion: float, dt: float, rise := 0.35, fall := 0.12) -> float:
	if exertion > 0.0:
		return minf(1.0, value + rise * exertion * dt)
	return maxf(0.0, value - fall * dt)

## Breath-hold state machine. state = {air, holding, penalty}; returns the sway multiplier (0.12 / 1.0 / 1.6).
static func breath_step(state: Dictionary, want_hold: bool, heart: float, dt: float, hold_s := 4.0, recover_s := 3.0, penalty_s := 1.5) -> float:
	var air: float = state.get("air", 1.0)
	var penalty: float = maxf(0.0, float(state.get("penalty", 0.0)) - dt)
	var holding := want_hold and penalty <= 0.0 and air > 0.0
	if holding:
		air = maxf(0.0, air - dt / hold_s * (1.0 + heart))
		if air <= 0.0:
			holding = false
			penalty = penalty_s
	else:
		air = minf(1.0, air + dt / recover_s)
	state["air"] = air
	state["holding"] = holding
	state["penalty"] = penalty
	return breath_steady(state)

static func breath_steady(state: Dictionary) -> float:
	if state.get("holding", false):
		return 0.12
	if float(state.get("penalty", 0.0)) > 0.0:
		return 1.6
	return 1.0

## Figure-8 aim sway (yaw, pitch) in radians.
static func sway(t: float, heart := 0.0, steady := 1.0, amp := 0.006) -> Vector2:
	var a := amp * (1.0 + 2.0 * heart) * steady
	var w := TAU * (0.45 + 0.55 * heart) * t
	return Vector2(a * sin(w), a * 0.6 * sin(2.0 * w + 0.7))

## Step-synced bob (x, y) metres; phase in footfalls.
static func head_bob(phase: float, amp_v := 0.035, amp_h := 0.02) -> Vector2:
	return Vector2(amp_h * sin(PI * phase), -amp_v * absf(sin(PI * phase)))

static func look_ahead(flat_vel: Vector2, seconds := 0.25, max_m := 1.2) -> Vector2:
	return (flat_vel * seconds).limit_length(max_m)

## Largest sideways offset (same sign) when a side ray hit at `hit_distance` (< 0 = clear).
static func shoulder_clearance(offset: float, hit_distance: float, margin := 0.2) -> float:
	if hit_distance < 0.0:
		return offset
	return signf(offset) * minf(absf(offset), maxf(0.0, hit_distance - margin))
