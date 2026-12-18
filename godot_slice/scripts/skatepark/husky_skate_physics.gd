class_name HuskySkatePhysics
extends RefCounted

## Clean-room HUSKY-inspired skateboard physics, truck presets, bump balance
## recovery, and smooth Bézier/slerp pose transitions (push -> ride -> mount/dismount).
##
## Formulas (original GDScript implementation):
##   - Lean-to-turn yaw rate: psi_dot = (v_eff / L) * tan(lambda) * sin(deck_lean)
##   - Truck yaw coupling:    tan(sigma) = tan(lambda) * sin(deck_lean)
##   - Deck tilt oscillator:  I * gamma_ddot + Kd * gamma_dot + Kp * gamma = tau_steer
##   - Tilt clamp:            gamma in [-11.5 deg, +11.5 deg]

const WHEELBASE := 0.56                     # m (front +0.28, rear -0.28)
const TRUCK_RAKE_DEG := 30.0                # kingpin rake angle lambda (tan 30 deg ~= 0.57735)
const TRUCK_RAKE_RAD := deg_to_rad(30.0)
const TAN_LAMBDA := 0.57735026919           # tan(30 deg)
const MAX_DECK_LEAN_DEG := 11.5
const MAX_DECK_LEAN_RAD := deg_to_rad(11.5) # ~= 0.20071286 rad
const LOW_SPEED_FLOOR := 2.2                # m/s floor so low-speed carving stays responsive
const DECK_INERTIA := 0.01                  # kg*m^2 effective deck roll inertia
const STEER_TORQUE_MAX := 4.8               # N*m rider lean torque at full steer input
const WHEEL_RADIUS := 0.035                 # m
const SUBSTEPS := 4

const BUMP_RECOVER_MIN := 1.2               # below this: subtle wobble only
const BUMP_BAIL_THRESHOLD := 6.0            # severe impact escalates to full bail

# Truck zones in board space (front = +Z, left = +X, up = +Y)
const FRONT_TRUCK_ZONE := Vector3(0.0, 0.135, 0.26)
const REAR_TRUCK_ZONE := Vector3(0.0, 0.135, -0.26)

const TRUCK_PRESETS := {
	"stiff": {
		"kp": 34.835,
		"kd": 0.540,
		"bump_gain": 0.85,
		"label": "STIFF",
	},
	"soft": {
		"kp": 14.677,
		"kd": 0.402,
		"bump_gain": 1.35,
		"label": "SOFT",
	},
}

var preset_name: String = "stiff"
var deck_lean: float = 0.0                  # gamma (rad), + = lean left (+X)
var deck_lean_vel: float = 0.0              # gamma_dot (rad/s)
var truck_yaw: float = 0.0                  # sigma (rad), front +sigma / rear -sigma
var yaw_rate: float = 0.0                   # psi_dot (rad/s), + = turn left (+Y)
var wheel_spin: float = 0.0                 # cumulative wheel spin angle (rad)
var carve_pose_lean: float = 0.0            # scaled rider body lean for CarveLeanPose (rad)

# Smooth pose phase state machine (mount / push / ride / dismount / recover)
var pose_phase: String = "ride"
var prev_phase: String = "ride"
var phase_t: float = 1.0
var phase_duration: float = 0.26
var push_cycle: float = 0.0

# Bump / landing balance recovery state
var recovery_t: float = 0.0
var recovery_duration: float = 0.55
var recovery_side: float = 0.0
var instability: float = 0.0
var last_bump_impulse: float = 0.0
var recovery_count: int = 0

var current_pose: Dictionary = {}

# Reference pose library for each phase
const PHASE_REFS := {
	"mount": {
		"crouch": 0.38,
		"hip_drop": 0.10,
		"torso_pitch": 0.14,
		"torso_yaw": -0.25,
		"torso_roll": 0.05,
		"arm_spread": 0.65,
		"front_foot": Vector3(0.0, 0.135, 0.26),
		"rear_foot": Vector3(0.24, 0.04, -0.18),
		"rear_lift": 0.11,
		"pelvis_euler": Vector3(0.08, -0.20, 0.04),
		"torso_euler": Vector3(0.14, -0.25, 0.05),
	},
	"push": {
		"crouch": 0.32,
		"hip_drop": 0.08,
		"torso_pitch": 0.20,
		"torso_yaw": -0.12,
		"torso_roll": -0.06,
		"arm_spread": 0.55,
		"front_foot": Vector3(0.0, 0.135, 0.27),
		"rear_foot": Vector3(0.26, 0.02, -0.28),
		"rear_lift": 0.09,
		"pelvis_euler": Vector3(0.12, -0.10, -0.05),
		"torso_euler": Vector3(0.20, -0.12, -0.06),
	},
	"ride": {
		"crouch": 0.24,
		"hip_drop": 0.06,
		"torso_pitch": 0.08,
		"torso_yaw": -0.45,
		"torso_roll": 0.0,
		"arm_spread": 0.85,
		"front_foot": Vector3(0.0, 0.135, 0.26),
		"rear_foot": Vector3(0.0, 0.135, -0.26),
		"rear_lift": 0.0,
		"pelvis_euler": Vector3(0.04, -0.40, 0.0),
		"torso_euler": Vector3(0.08, -0.45, 0.0),
	},
	"dismount": {
		"crouch": 0.20,
		"hip_drop": 0.04,
		"torso_pitch": 0.06,
		"torso_yaw": -0.08,
		"torso_roll": 0.08,
		"arm_spread": 0.45,
		"front_foot": Vector3(0.18, 0.02, 0.20),
		"rear_foot": Vector3(0.32, 0.0, -0.22),
		"rear_lift": 0.10,
		"pelvis_euler": Vector3(0.04, -0.08, 0.06),
		"torso_euler": Vector3(0.06, -0.08, 0.08),
	},
	"recover": {
		"crouch": 0.48,
		"hip_drop": 0.15,
		"torso_pitch": 0.18,
		"torso_yaw": -0.38,
		"torso_roll": 0.0,
		"arm_spread": 1.25,
		"front_foot": Vector3(0.0, 0.135, 0.26),
		"rear_foot": Vector3(0.0, 0.135, -0.26),
		"rear_lift": 0.0,
		"pelvis_euler": Vector3(0.10, -0.35, 0.0),
		"torso_euler": Vector3(0.18, -0.38, 0.0),
	},
}

func _init() -> void:
	current_pose = _sample_phase_pose("ride", 0.0)

func reset() -> void:
	deck_lean = 0.0
	deck_lean_vel = 0.0
	truck_yaw = 0.0
	yaw_rate = 0.0
	carve_pose_lean = 0.0
	pose_phase = "ride"
	prev_phase = "ride"
	phase_t = 1.0
	push_cycle = 0.0
	recovery_t = 0.0
	recovery_side = 0.0
	instability = 0.0
	last_bump_impulse = 0.0
	current_pose = _sample_phase_pose("ride", 0.0)

func set_truck_preset(name: String) -> String:
	var key := name.strip_edges().to_lower()
	if not TRUCK_PRESETS.has(key):
		key = "stiff"
	preset_name = key
	return preset_name

func toggle_truck_preset() -> String:
	return set_truck_preset("soft" if preset_name == "stiff" else "stiff")

func get_preset_params() -> Dictionary:
	return (TRUCK_PRESETS.get(preset_name, TRUCK_PRESETS["stiff"]) as Dictionary).duplicate()

static func compute_truck_yaw(lean_rad: float) -> float:
	var clamped := clampf(lean_rad, -MAX_DECK_LEAN_RAD, MAX_DECK_LEAN_RAD)
	return atan(TAN_LAMBDA * sin(clamped))

static func compute_yaw_rate(speed: float, lean_rad: float, use_low_speed_floor: bool = true) -> float:
	var clamped := clampf(lean_rad, -MAX_DECK_LEAN_RAD, MAX_DECK_LEAN_RAD)
	if absf(clamped) < 1e-6:
		return 0.0
	var v_eff := maxf(absf(speed), LOW_SPEED_FLOOR) if use_low_speed_floor else absf(speed)
	return (v_eff / WHEELBASE) * TAN_LAMBDA * sin(clamped)

static func cubic_bezier(t: float, p0: float, p1: float, p2: float, p3: float) -> float:
	var u := clampf(t, 0.0, 1.0)
	var inv := 1.0 - u
	return inv * inv * inv * p0 + 3.0 * inv * inv * u * p1 + 3.0 * inv * u * u * p2 + u * u * u * p3

static func bezier_ease(t: float) -> float:
	return cubic_bezier(t, 0.0, 0.12, 0.92, 1.0)

func set_phase(next_phase: String, duration: float = 0.26) -> void:
	if not PHASE_REFS.has(next_phase):
		return
	if next_phase == pose_phase and phase_t >= 1.0:
		return
	if next_phase != pose_phase:
		prev_phase = pose_phase
		pose_phase = next_phase
		phase_t = 0.0
		phase_duration = maxf(duration, 0.06)

## Inject a bump or landing impulse. Small/moderate bumps trigger a visible damped
## settle wobble + balance recovery pose; severe impacts report should_bail = true.
func apply_bump_impulse(impact_strength: float, side: float = 1.0) -> Dictionary:
	var sgn := 1.0 if side >= 0.0 else -1.0
	var p: Dictionary = TRUCK_PRESETS.get(preset_name, TRUCK_PRESETS["stiff"])
	var gain: float = float(p["bump_gain"])
	var mag := maxf(impact_strength, 0.0)
	var should_bail := mag >= BUMP_BAIL_THRESHOLD
	var ang_vel_impulse := clampf(mag * 1.15 * gain, 0.0, 7.5)
	deck_lean_vel += sgn * ang_vel_impulse
	last_bump_impulse = sgn * ang_vel_impulse
	instability = clampf(instability + (mag / BUMP_BAIL_THRESHOLD) * 0.85, 0.0, 1.5)
	if instability >= 1.05:
		should_bail = true
	var recovered := false
	if not should_bail and mag >= BUMP_RECOVER_MIN:
		recovered = true
		recovery_t = recovery_duration
		recovery_side = sgn
		recovery_count += 1
		set_phase("recover", 0.14)
	return {
		"recovered": recovered,
		"should_bail": should_bail,
		"impulse": last_bump_impulse,
		"instability": instability,
	}

## Advance spring-damper deck tilt, lean-to-turn yaw rate, truck coupling, wheel spin,
## and smooth Bézier/slerp pose interpolation.
## steer_input: -1 = steer left (+deck_lean / +yaw_rate), +1 = steer right (-deck_lean / -yaw_rate),
## matching Input.get_vector("move_left", "move_right", ...).x.
func step(delta: float, steer_input: float, speed: float, grounded: bool, pushing: bool, push_phase: float = 0.0, crouch_extra: float = 0.0) -> Dictionary:
	var dt_total := clampf(delta, 0.0, 0.05)
	var p: Dictionary = TRUCK_PRESETS.get(preset_name, TRUCK_PRESETS["stiff"])
	var kp: float = float(p["kp"])
	var kd: float = float(p["kd"])

	# Steer left (steer_input < 0) applies +torque -> +deck_lean (left) -> +yaw_rate (left)
	var steer_torque := -clampf(steer_input, -1.0, 1.0) * STEER_TORQUE_MAX if grounded else 0.0

	# Fixed sub-stepping for crisp spring-damper accuracy across both stiff & soft presets
	var sub_dt := dt_total / float(SUBSTEPS)
	for _i in range(SUBSTEPS):
		var accel := (steer_torque - kp * deck_lean - kd * deck_lean_vel) / DECK_INERTIA
		deck_lean_vel += accel * sub_dt
		deck_lean += deck_lean_vel * sub_dt
		if deck_lean > MAX_DECK_LEAN_RAD:
			deck_lean = MAX_DECK_LEAN_RAD
			if deck_lean_vel > 0.0:
				deck_lean_vel = 0.0
		elif deck_lean < -MAX_DECK_LEAN_RAD:
			deck_lean = -MAX_DECK_LEAN_RAD
			if deck_lean_vel < 0.0:
				deck_lean_vel = 0.0

	truck_yaw = compute_truck_yaw(deck_lean)
	var active_steer := absf(steer_input) > 0.01 or absf(deck_lean) > 0.002
	yaw_rate = compute_yaw_rate(speed, deck_lean, active_steer) if grounded else 0.0

	# Wheel spin (positive around local +X rolls forward along +Z)
	var spin_speed := speed if grounded else speed * 0.35
	wheel_spin = wrapf(wheel_spin + (spin_speed / WHEEL_RADIUS) * dt_total, -TAU, TAU)

	# Decay recovery & instability
	if recovery_t > 0.0:
		recovery_t = maxf(0.0, recovery_t - dt_total)
		if recovery_t <= 0.0 and pose_phase == "recover":
			set_phase("ride", 0.24)
	instability = maxf(0.0, instability - dt_total * 0.9)

	# Automatic push <-> ride phase transitions (preserve mount/dismount/recover while active)
	push_cycle = clampf(push_phase, 0.0, 1.0)
	if pose_phase != "dismount" and recovery_t <= 0.0:
		if pushing or push_cycle > 0.001:
			if pose_phase != "push":
				set_phase("push", 0.16)
		elif pose_phase == "push":
			set_phase("ride", 0.24)
		elif pose_phase == "mount" and phase_t >= 1.0:
			set_phase("ride", 0.22)

	# Advance transition blend
	if phase_t < 1.0:
		phase_t = minf(1.0, phase_t + dt_total / maxf(phase_duration, 0.06))

	# Rider carve lean matched to CarveLeanPose (~14-22 deg target)
	var recovery_counter := -deck_lean * 1.35 * (recovery_t / maxf(recovery_duration, 0.01)) if recovery_t > 0.0 else 0.0
	carve_pose_lean = clampf(deck_lean * 1.65 + recovery_counter, -deg_to_rad(23.5), deg_to_rad(23.5))

	current_pose = _blend_phase_poses(crouch_extra)
	return {
		"deck_lean": deck_lean,
		"deck_lean_vel": deck_lean_vel,
		"truck_yaw": truck_yaw,
		"yaw_rate": yaw_rate,
		"wheel_spin": wheel_spin,
		"carve_pose_lean": carve_pose_lean,
		"pose_phase": pose_phase,
		"phase_t": phase_t,
		"recovering": recovery_t > 0.0,
		"preset": preset_name,
		"pose": current_pose,
	}

func _sample_phase_pose(phase: String, cycle: float) -> Dictionary:
	var ref: Dictionary = PHASE_REFS.get(phase, PHASE_REFS["ride"])
	var front: Vector3 = ref["front_foot"]
	var rear: Vector3 = ref["rear_foot"]
	if phase == "push":
		# Back foot sweeps off-deck in a smooth sinusoidal kick arc while front foot stays locked over FrontTruckPivot
		var swing := sin(cycle * TAU)
		var lift := maxf(0.0, -cos(cycle * TAU)) * float(ref["rear_lift"])
		rear = Vector3(0.24, 0.02 + lift, -0.26 + swing * 0.24)
	return {
		"crouch": float(ref["crouch"]),
		"hip_drop": float(ref["hip_drop"]),
		"torso_pitch": float(ref["torso_pitch"]),
		"torso_yaw": float(ref["torso_yaw"]),
		"torso_roll": float(ref["torso_roll"]),
		"arm_spread": float(ref["arm_spread"]),
		"front_foot": front,
		"rear_foot": rear,
		"rear_lift": float(ref["rear_lift"]),
		"pelvis_quat": Quaternion.from_euler(ref["pelvis_euler"] as Vector3),
		"torso_quat": Quaternion.from_euler(ref["torso_euler"] as Vector3),
	}

func _blend_phase_poses(crouch_extra: float) -> Dictionary:
	var a := _sample_phase_pose(prev_phase, push_cycle)
	var b := _sample_phase_pose(pose_phase, push_cycle)
	var u := bezier_ease(phase_t)
	# Parabolic lift arc when transitioning feet onto/off the deck
	var arc := 4.0 * u * (1.0 - u) * maxf(float(a["rear_lift"]), float(b["rear_lift"]))
	var front: Vector3 = (a["front_foot"] as Vector3).lerp(b["front_foot"] as Vector3, u)
	var rear: Vector3 = (a["rear_foot"] as Vector3).lerp(b["rear_foot"] as Vector3, u)
	rear.y += arc

	# Keep feet aligned over the tilted deck surface over the front/rear truck zones
	var tilt_y_shift := sin(deck_lean) * 0.04
	if pose_phase == "ride" or pose_phase == "recover":
		front.x = clampf(front.x, -0.05, 0.05)
		rear.x = clampf(rear.x, -0.05, 0.05)
		front.z = FRONT_TRUCK_ZONE.z
		rear.z = REAR_TRUCK_ZONE.z
		front.y = FRONT_TRUCK_ZONE.y + tilt_y_shift
		rear.y = REAR_TRUCK_ZONE.y + tilt_y_shift

	var rec_frac := (recovery_t / maxf(recovery_duration, 0.01)) if recovery_t > 0.0 else 0.0
	var pelvis_q: Quaternion = (a["pelvis_quat"] as Quaternion).slerp(b["pelvis_quat"] as Quaternion, u)
	var torso_q: Quaternion = (a["torso_quat"] as Quaternion).slerp(b["torso_quat"] as Quaternion, u)
	var lean_q := Quaternion(Vector3.FORWARD, -carve_pose_lean * 0.35)
	torso_q = (torso_q * lean_q).normalized()

	return {
		"phase": pose_phase,
		"prev_phase": prev_phase,
		"phase_t": phase_t,
		"bezier_u": u,
		"crouch": clampf(lerpf(float(a["crouch"]), float(b["crouch"]), u) + crouch_extra * 0.5, 0.0, 1.0),
		"hip_drop": lerpf(float(a["hip_drop"]), float(b["hip_drop"]), u),
		"torso_pitch": lerpf(float(a["torso_pitch"]), float(b["torso_pitch"]), u),
		"torso_yaw": lerpf(float(a["torso_yaw"]), float(b["torso_yaw"]), u),
		"torso_roll": lerpf(float(a["torso_roll"]), float(b["torso_roll"]), u) + carve_pose_lean * 0.55,
		"arm_spread": lerpf(float(a["arm_spread"]), float(b["arm_spread"]), u) + rec_frac * 0.35,
		"front_foot": front,
		"rear_foot": rear,
		"pelvis_quat": pelvis_q,
		"torso_quat": torso_q,
		"recovering": recovery_t > 0.0,
		"recovery_frac": rec_frac,
		"deck_lean": deck_lean,
		"carve_pose_lean": carve_pose_lean,
	}

func get_foot_targets_board() -> Dictionary:
	return {
		"front": current_pose.get("front_foot", FRONT_TRUCK_ZONE),
		"rear": current_pose.get("rear_foot", REAR_TRUCK_ZONE),
	}

## Returns [front_foot_world, rear_foot_world, deck_normal_world, deck_normal_world]
## ready for CarveLeanPose.apply_carve_pose(..., stance).
func get_stance_world(board_xform: Transform3D) -> Array:
	var ft := get_foot_targets_board()
	var deck_rot := Basis(Vector3(0, 0, 1), -deck_lean)
	var deck_normal := (board_xform.basis * deck_rot.y).normalized()
	var front_w: Vector3 = board_xform * (ft["front"] as Vector3)
	var rear_w: Vector3 = board_xform * (ft["rear"] as Vector3)
	return [front_w, rear_w, deck_normal, deck_normal]


# ============================================================================
# Dec 18: Jolt-backed 4-wheel raycast bushing compression, dynamic powerslide
# grip, and airborne landing-slope auto-leveling. Original implementation.
# All of this is additive telemetry + visual articulation; the core
# lean-to-turn / deck-tilt integration in step() is untouched.
# ============================================================================

# Wheel order used by every per-wheel array below: FL, FR, RL (bl), RR (br)
const WHEEL_ORDER := ["fl", "fr", "rl", "rr"]
const WHEEL_LOCAL := [Vector3(0.09, 0.0, 0.28), Vector3(-0.09, 0.0, 0.28), Vector3(0.09, 0.0, -0.28), Vector3(-0.09, 0.0, -0.28)]
const RAY_UP := 0.35                  # m above the wheel contact patch the ray starts
const RAY_DOWN := 0.55                # m below the contact patch the ray ends
const CONTACT_GAP := 0.06             # m: wheel is "touching" when the patch is within this of the hit
const BUSHING_TRAVEL := 0.018         # m of bushing deflection from free to fully compressed
const BUSHING_PRELOAD := 0.22         # static rider-weight compression on flat ground (0..1)
const BUSHING_OMEGA := 38.0           # rad/s natural frequency of the bushing spring
const BUSHING_ZETA := 0.72            # damping ratio (slightly under-damped: settles with a tiny rebound)
const CURB_IMPACT_GAIN := 0.9         # extra compression target from upward wheel velocity over a curb/lip

var wheel_compression: Array[float] = [0.0, 0.0, 0.0, 0.0]
var wheel_comp_vel: Array[float] = [0.0, 0.0, 0.0, 0.0]
var wheel_contact: Array[bool] = [false, false, false, false]
var wheel_gap: Array[float] = [INF, INF, INF, INF]
var wheel_spin_each: Array[float] = [0.0, 0.0, 0.0, 0.0]
var wheel_normals: Array[Vector3] = [Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]
var grounded_wheels: int = 0
var ground_normal_blend: Vector3 = Vector3.UP
var ground_pitch: float = 0.0          # rad, + = nose up along the contact plane
var ground_roll: float = 0.0           # rad, from left/right wheel height difference
var raycast_samples: int = 0
var _prev_wheel_h: Array[float] = [NAN, NAN, NAN, NAN]

# --- powerslide ---
const LATERAL_GRIP := 14.0            # 1/s: how fast sideways velocity is killed by tire grip
const POWERSLIDE_GRIP := 1.6          # 1/s: lateral grip while sliding (wheels scrub sideways)
const POWERSLIDE_MIN_SPEED := 3.0     # m/s: below this a powerslide will not start
const POWERSLIDE_MAX_ANGLE := deg_to_rad(68.0)
const POWERSLIDE_YAW_RATE := 5.2       # 1/s approach of the board angle toward the slide target
const POWERSLIDE_TARGET := deg_to_rad(52.0)
const POWERSLIDE_SCRUB := 0.55        # friction coefficient-ish speed scrub while sliding sideways
const POWERSLIDE_CARVE_MIN := 0.35     # |steer| needed with brake to start a slide
const SHARP_CARVE_SPEED := 11.5       # m/s: automatic drift only above this (checks cruise well below)

var powerslide_active: bool = false
var powerslide_forced: int = -1        # -1 = input driven, 0 = forced off, 1 = forced on (API / tests)
var powerslide_angle: float = 0.0      # rad, board heading minus travel heading (+ = nose left of travel)
var lateral_grip: float = LATERAL_GRIP
var travel_heading: float = 0.0
var travel_speed: float = 0.0
var slide_side: float = 0.0
var powerslide_count: int = 0
var powerslide_time: float = 0.0

# --- airborne slope auto-level ---
const AIR_LEVEL_RATE := 7.0           # 1/s exponential approach toward the landing slope
const AIR_PROBE_AHEAD := 0.45         # m ahead of the rider the landing probe looks
var air_slope_pitch: float = 0.0
var air_slope_roll: float = 0.0
var air_slope_normal: Vector3 = Vector3.UP
var air_slope_found: bool = false
var air_slope_target_pitch: float = 0.0
var air_slope_target_roll: float = 0.0

func reset_contact() -> void:
	wheel_compression = [0.0, 0.0, 0.0, 0.0]
	wheel_comp_vel = [0.0, 0.0, 0.0, 0.0]
	wheel_contact = [false, false, false, false]
	grounded_wheels = 0
	_prev_wheel_h = [NAN, NAN, NAN, NAN]
	powerslide_active = false
	powerslide_angle = 0.0
	lateral_grip = LATERAL_GRIP
	air_slope_pitch = 0.0
	air_slope_roll = 0.0
	air_slope_found = false

## Board transform whose +Z is the nose and origin sits on the ground plane under the rider.
## Casts 4 downward rays (one per wheel) and advances each bushing's spring-damper.
## Returns the blended contact normal (Vector3.UP when nothing is touched).
func probe_wheels(space: PhysicsDirectSpaceState3D, board_xf: Transform3D, exclude: Array[RID], delta: float, airborne: bool) -> Vector3:
	var dt := clampf(delta, 0.0, 0.05)
	var up := board_xf.basis.y.normalized()
	var contacts := 0
	var nsum := Vector3.ZERO
	var h := [NAN, NAN, NAN, NAN]
	for i in range(4):
		var local: Vector3 = WHEEL_LOCAL[i]
		var patch: Vector3 = board_xf * local
		var q := PhysicsRayQueryParameters3D.create(patch + up * RAY_UP, patch - up * (RAY_DOWN + RAY_UP), 1)
		q.exclude = exclude
		var hit := space.intersect_ray(q)
		raycast_samples += 1
		var contact := false
		var target := 0.0
		var gap := INF
		if not hit.is_empty():
			var n: Vector3 = hit["normal"]
			if n.y < 0.0:
				n = -n
			var hp: Vector3 = hit["position"]
			gap = (patch - hp).dot(n)
			wheel_normals[i] = n
			h[i] = hp.y
			if gap <= CONTACT_GAP and gap > -0.25 and not airborne:
				contact = true
				# static preload + extra squeeze the further the patch sinks below the surface
				target = clampf(BUSHING_PRELOAD + maxf(-gap, 0.0) / BUSHING_TRAVEL * 0.6 + maxf(CONTACT_GAP - gap, 0.0) / CONTACT_GAP * 0.08, 0.0, 1.0)
				var prev: float = _prev_wheel_h[i]
				if not is_nan(prev) and dt > 0.0:
					var rise := (hp.y - prev) / dt       # ground rising into the wheel (curb / ramp lip)
					if rise > 0.0:
						target = clampf(target + rise * CURB_IMPACT_GAIN * 0.25, 0.0, 1.0)
		wheel_gap[i] = gap
		wheel_contact[i] = contact
		if contact:
			contacts += 1
			nsum += wheel_normals[i]
		_prev_wheel_h[i] = h[i]
		# spring-damper bushing: x'' = w^2 (target - x) - 2 zeta w x'
		var sub := dt / 2.0
		for _s in range(2):
			var acc := BUSHING_OMEGA * BUSHING_OMEGA * (target - wheel_compression[i]) - 2.0 * BUSHING_ZETA * BUSHING_OMEGA * wheel_comp_vel[i]
			wheel_comp_vel[i] += acc * sub
			wheel_compression[i] = clampf(wheel_compression[i] + wheel_comp_vel[i] * sub, 0.0, 1.0)
			if wheel_compression[i] <= 0.0 and wheel_comp_vel[i] < 0.0:
				wheel_comp_vel[i] = 0.0
			elif wheel_compression[i] >= 1.0 and wheel_comp_vel[i] > 0.0:
				wheel_comp_vel[i] = 0.0
	grounded_wheels = contacts
	if contacts > 0 and nsum.length() > 0.001:
		ground_normal_blend = nsum.normalized()
	elif airborne:
		ground_normal_blend = air_slope_normal
	# board pitch / roll implied by the wheel contact heights
	if contacts >= 3 and not is_nan(h[0]) and not is_nan(h[1]) and not is_nan(h[2]) and not is_nan(h[3]):
		var front_h: float = (h[0] + h[1]) * 0.5
		var rear_h: float = (h[2] + h[3]) * 0.5
		var left_h: float = (h[0] + h[2]) * 0.5
		var right_h: float = (h[1] + h[3]) * 0.5
		ground_pitch = atan2(front_h - rear_h, WHEELBASE)
		ground_roll = atan2(left_h - right_h, 0.18)
	else:
		var n := ground_normal_blend
		var fwd := board_xf.basis.z
		ground_pitch = asin(clampf((fwd - n * fwd.dot(n)).normalized().y if (fwd - n * fwd.dot(n)).length() > 0.001 else 0.0, -1.0, 1.0))
		ground_roll = 0.0
	return ground_normal_blend

## Per-wheel ground-synced spin: a wheel only rolls while it touches the ground.
func advance_wheel_spins(delta: float, speed: float, airborne: bool) -> void:
	var dt := clampf(delta, 0.0, 0.05)
	for i in range(4):
		var rate := 0.0
		if wheel_contact[i] and not airborne:
			rate = speed / WHEEL_RADIUS
		elif airborne:
			rate = speed * 0.35 / WHEEL_RADIUS
		wheel_spin_each[i] = wrapf(wheel_spin_each[i] + rate * dt, -TAU, TAU)

## Decide whether a powerslide should be active this tick.
func wants_powerslide(brake: bool, steer: float, speed: float, grounded: bool, manual_on: bool) -> bool:
	if not grounded or manual_on:
		return false
	if powerslide_forced == 0:
		return false
	if powerslide_forced == 1:
		return speed > 0.8
	if speed < POWERSLIDE_MIN_SPEED:
		return false
	if brake and absf(steer) >= POWERSLIDE_CARVE_MIN:
		return true
	if speed >= SHARP_CARVE_SPEED and absf(steer) > 0.95 and absf(deck_lean) > MAX_DECK_LEAN_RAD * 0.9:
		return true
	return false

func set_powerslide(active: bool) -> void:
	powerslide_forced = 1 if active else 0

func clear_powerslide_override() -> void:
	powerslide_forced = -1

## Advance slide angle, lateral grip and speed scrub. travel_heading / travel_speed describe the
## velocity vector along the ground. Returns the updated travel heading.
func step_powerslide(delta: float, active: bool, board_heading: float, speed: float, steer: float) -> Dictionary:
	var dt := clampf(delta, 0.0, 0.05)
	var started := false
	var ended := false
	if active and not powerslide_active:
		started = true
		powerslide_count += 1
		slide_side = -signf(steer) if absf(steer) > 0.05 else (1.0 if deck_lean >= 0.0 else -1.0)
		if travel_speed < 0.01:
			travel_heading = board_heading
			travel_speed = speed
	elif not active and powerslide_active:
		ended = true
	powerslide_active = active
	lateral_grip = POWERSLIDE_GRIP if active else LATERAL_GRIP
	var new_speed := speed
	if active:
		powerslide_time += dt
		# board yaws toward sideways: the nose swings toward the carve side
		var target := slide_side * POWERSLIDE_TARGET
		var cur := wrapf(board_heading - travel_heading, -PI, PI)
		var nxt := cur + (target - cur) * (1.0 - exp(-POWERSLIDE_YAW_RATE * dt))
		nxt = clampf(nxt, -POWERSLIDE_MAX_ANGLE, POWERSLIDE_MAX_ANGLE)
		powerslide_angle = nxt
		# travel direction follows the board only weakly (low lateral grip)
		travel_heading = wrapf(travel_heading + wrapf((board_heading - nxt) - travel_heading, -PI, PI) * (1.0 - exp(-POWERSLIDE_GRIP * dt * 0.35)), -PI, PI)
		# scrub: sliding wheels rub sideways, proportional to sin(angle)
		new_speed = maxf(speed - POWERSLIDE_SCRUB * 9.81 * absf(sin(powerslide_angle)) * 0.32 * dt - 0.6 * dt, 0.0)
		travel_speed = new_speed
	else:
		# grip returns: travel heading re-aligns with the board, slide angle decays
		var k := 1.0 - exp(-LATERAL_GRIP * dt)
		travel_heading = wrapf(travel_heading + wrapf(board_heading - travel_heading, -PI, PI) * k, -PI, PI)
		powerslide_angle = wrapf(board_heading - travel_heading, -PI, PI)
		if absf(powerslide_angle) < 0.002:
			powerslide_angle = 0.0
			travel_heading = board_heading
		travel_speed = speed
	return {"started": started, "ended": ended, "travel_heading": travel_heading, "speed": new_speed,
		"angle": powerslide_angle, "active": powerslide_active, "lateral_grip": lateral_grip}

## Downward landing probe ahead of and under an airborne rider. Smoothly levels board
## pitch & roll toward the slope it is about to land on.
func probe_air_slope(space: PhysicsDirectSpaceState3D, pos: Vector3, board_heading: float, vel: Vector3, exclude: Array[RID], delta: float, airborne: bool) -> void:
	var dt := clampf(delta, 0.0, 0.05)
	if not airborne:
		air_slope_found = false
		air_slope_pitch = move_toward(air_slope_pitch, 0.0, 6.0 * dt)
		air_slope_roll = move_toward(air_slope_roll, 0.0, 6.0 * dt)
		return
	var hv := Vector3(vel.x, 0.0, vel.z)
	var ahead := hv.normalized() * clampf(hv.length() * 0.12, 0.15, AIR_PROBE_AHEAD + 0.6) if hv.length() > 0.2 else Vector3.ZERO
	var from := pos + ahead + Vector3.UP * 0.4
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 9.0, 1)
	q.exclude = exclude
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		from = pos + Vector3.UP * 0.4
		q = PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 9.0, 1)
		q.exclude = exclude
		hit = space.intersect_ray(q)
	if hit.is_empty():
		air_slope_found = false
		return
	var n: Vector3 = hit["normal"]
	if n.y < 0.0:
		n = -n
	air_slope_found = true
	air_slope_normal = n
	var fwd := Vector3(sin(board_heading), 0.0, cos(board_heading))
	var f := fwd - n * fwd.dot(n)
	if f.length() < 0.001:
		return
	f = f.normalized()
	var left := n.cross(f).normalized()
	air_slope_target_pitch = asin(clampf(f.y, -1.0, 1.0))
	air_slope_target_roll = asin(clampf(left.y, -1.0, 1.0))
	var k := 1.0 - exp(-AIR_LEVEL_RATE * dt)
	air_slope_pitch += (air_slope_target_pitch - air_slope_pitch) * k
	air_slope_roll += (air_slope_target_roll - air_slope_roll) * k

func contact_snapshot() -> Dictionary:
	return {
		"wheel_compression": [snappedf(wheel_compression[0], 0.0001), snappedf(wheel_compression[1], 0.0001), snappedf(wheel_compression[2], 0.0001), snappedf(wheel_compression[3], 0.0001)],
		"wheel_contact": wheel_contact.duplicate(),
		"grounded_wheels": grounded_wheels,
		"ground_normal_blend": [snappedf(ground_normal_blend.x, 0.0001), snappedf(ground_normal_blend.y, 0.0001), snappedf(ground_normal_blend.z, 0.0001)],
		"ground_pitch": snappedf(ground_pitch, 0.0001),
		"ground_roll": snappedf(ground_roll, 0.0001),
		"wheel_spin_each": [snappedf(wheel_spin_each[0], 0.0001), snappedf(wheel_spin_each[1], 0.0001), snappedf(wheel_spin_each[2], 0.0001), snappedf(wheel_spin_each[3], 0.0001)],
		"powerslide": powerslide_active,
		"powerslide_angle": snappedf(powerslide_angle, 0.0001),
		"lateral_grip": snappedf(lateral_grip, 0.0001),
		"powerslide_grip": POWERSLIDE_GRIP,
		"travel_heading": snappedf(travel_heading, 0.0001),
		"air_slope_pitch": snappedf(air_slope_pitch, 0.0001),
		"air_slope_roll": snappedf(air_slope_roll, 0.0001),
		"air_slope_found": air_slope_found,
	}
