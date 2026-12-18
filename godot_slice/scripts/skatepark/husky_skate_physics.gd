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
