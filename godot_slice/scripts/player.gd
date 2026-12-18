extends CharacterBody3D
## Jules. Direct third-person control (Sims 2 console style): the stick/WASD
## moves him relative to the camera and he turns to face where he walks.
## Plus (open-world pass): light parkour (vault, ledge-grab, climb onto
## highlighted edges) and a skateboard with Skate-3-spirited feel: push and
## coast, ollie, grind highlighted rails/ledges, manuals, bails, carry/drop.

# v6 art direction (docs/art_direction.md): real-world-feeling speeds + weight.
# v10 movement pass (Graphy 2, MOVEMENT_ANIMATION_PROPOSAL.md §4): three gaits tied to the clip speeds
const WALK := 1.5          # brisk walk (walk_brisk clip 1.48 m/s) = full tilt, no button
const JOG := 3.3           # hold Run (jog clip 3.33 m/s)
const SPRINT := 5.2        # double-tap Run and hold (sprint clip at ~1.26x)
const RUN := JOG           # old name (board dismount etc.)
const WALK_ACCEL := 6.0
const JOG_ACCEL := 9.0
const SPRINT_ACCEL := 3.5  # 3.3 -> 5.2 in about 0.55 s: momentum you can feel
const FOOT_DECEL_V10 := 10.0
const SKID_DECEL := 6.0
const DOUBLE_TAP := 0.32   # seconds between Run taps for a sprint
const TURN_RATE := {"walk": 720.0, "jog": 540.0, "sprint": 300.0}   # degrees per second
const JUMP := 4.6
const FOOT_ACCEL := 14.0   # was 30 (instant); you lean into a start ...
const FOOT_DECEL := 18.0   # ... and plant your feet to stop
const FALL_MUL := 1.3      # fall a bit faster than you rise = feels heavy, not floaty
const PUSH := 1.7          # speed added per push
const MAX_PUSH := 8.5      # pushing tops out here (hills can go faster)
const MAX_PUSH_RUN := 10.5
# Dec 9 skate hooks (ARCADE_AI_AND_SKATE_PIPELINE_DEC9 §4.3, Issac's "grounded" target): ollie pop is now
# OLLIE + OLLIE_SPEED * speed. Was 5.4 + 0.05 * speed (apex ~1.4 m standing / ~1.7 m at 8 m/s).
const OLLIE := 3.4          # standing pop, m/s  -> ~0.62 m apex at 60 Hz (measured by skate_hooks_check.gd)
const OLLIE_SPEED := 0.06   # extra pop per m/s of roll -> ~0.8 m apex at 8 m/s
# Wall bail (Dec 9 retune): bail only when the speed INTO the wall (normal component) is above this.
# Was "total speed > 6.5 m/s", which is exactly the terminal speed on the valley's 5.7 % median grade,
# so any wall brush while coasting downhill bailed. Seams lower than WALL_LIP above the feet never bail.
const WALL_BAIL_IMPACT := 7.0
const WALL_LIP := 0.06
# Rolling friction per collider `surface` meta (m/s^2, plus 0.008 v^2 drag). Untagged colliders read as
# "paved". Only town lawns / Heights blocks are tagged "grass" today; "dirt"/"gravel"/"mud" are [O]
# values ready for the valley kit to tag (nothing in the game uses them yet).
const SURFACE_FRICTION := {"paved": 0.22, "grass": 5.0, "dirt": 1.2, "gravel": 0.9, "mud": 6.0}
const BAIL_CAUSES := ["wall", "drop", "sideways", "off_rail", "stairs", "forced", "landing", "unfinished_trick", "balance", "lip_overhold"]
# Dec 12 skatepark (park_mode only; the town ride is untouched): Peyton's SKATEPARK_MECHANICS_BULLY_THPS_DEC12 values marked [S]
const PARK_MAX_FLOOR := 86.0      # floor_max_angle while riding in the park (transitions up to ~82 deg) [S ~80]
const PARK_WALL_BAIL := 6.0       # speed into a real wall (above floor_max_angle) that bails
const LAND_TOL_DEG := 38.0        # board vs landing surface tolerance (nose pitch)
const FLIP_TIME := 0.5            # a kickflip / heelflip takes this long; landing mid-flip bails
const COMBO_WINDOW := 1.6         # seconds of rolling before a combo banks
const GRIND_SNAP_H := 0.45        # rail snap: sideways reach [S]
const GRIND_SNAP_COS := 0.819     # approach within 35 deg of the rail [S]
const GRIND_MIN_SPEED := 2.5      # [S]
const MANUAL_MAX_PARK := 10.0     # park manuals can run this long (balance meter permitting)
const REVERT_WINDOW := 0.15       # tap Ctrl within 150 ms of landing on a transition = revert
const LIP_REACH := 0.5            # lip stall: horizontal reach to the coping (m)
const LIP_ANGLE_COS := 0.94       # approach within ~20 deg of straight on [S]
const LIP_MAX_UP := 3.2           # vertical speed at the lip must be under this (m/s) [S]
const LIP_HOLD_MAX := 1.5         # hold limit (s) [S]
const CHARGE_MAX := 0.4           # ollie charge: hold Space (crouch), the pop fires on release; 0.4 s = full pop
const CHARGE_MUL_MIN := 0.8       # pop height multiplier on a tap (apex ~0.45 m at 5 m/s) ...
const CHARGE_MUL_MAX := 1.1       # ... and at full charge (apex ~0.85 m at 5 m/s)
# board wheels in board space (make_board_visual): front = +z (heading), left = +x
const WHEELS := {"fl": Vector3(0.09, 0.04, 0.28), "fr": Vector3(-0.09, 0.04, 0.28), "bl": Vector3(0.09, 0.04, -0.28), "br": Vector3(-0.09, 0.04, -0.28)}
const WHEEL_R := 0.035
const BODY_RADIUS := 0.35
const MIN_GRIND_SPEED := 1.2
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity", 9.8)

var model: PersonModel
var cam_pivot: Node3D
var spring: SpringArm3D
var _arm_l1 := 5.5
var _arm_l2 := 5.5
var _model_hidden_by_other := false   # set by modes that hide Jules on purpose (so the camera fade leaves him hidden)
var camera: Camera3D
var yaw := 0.0
var pitch := -0.35
var frozen := false
var seated := false
var route: RouteNet            # set by main (HarborNet edges)
var low_cam := false

# --- skateboard ---
var board_state := "carry"     # carry | ride | ground | none
var board: Node3D              # the visual (carried or under feet)
var loose_board: RigidBody3D   # when dropped / after a bail
var heading := 0.0
var speed := 0.0
var _push_t := 0.0
var _push_cd := 0.0
var manual := false
var manual_t := 0.0
var manual_limit := 5.0       # Coordination can extend the balance window by up to 1.5 seconds.
var grinding := {}             # {} or {a, b, dir, s, kind, len}
var _grind_cd := 0.0
var _air_t := 0.0
var _air_spin := 0.0
var _takeoff_y := 0.0
var _landing_impact := 0.0   # closing speed normal to the landing, before slide response
var _air_from := ""            # "ground" (ollie) | "grind" (popped/fell off a rail) | "" (rolled off an edge)
var _airborne := false         # Dec 9: true from take-off until the landing tick (drives _land)
var _was_floor := true
var bail_t := 0.0
var trick_text := ""           # last trick (main shows it)
var trick_timer := 0.0
var sparks: CPUParticles3D
var surface := "paved"
var _cam_idle := 0.0
var _safe_pos := Vector3(2, 0.1, -1.5)
var _safe_t := 0.0

# --- Dec 12 skatepark state (park_mode = a SkatePark scene is loaded; set by SkatePark.build) ---
var park_mode := false
var rng := RandomNumberGenerator.new()   # seeded (set_park_mode): balance drift, bail tumble
var air_pitch := 0.0           # board nose pitch in the air (rad); eases to the surface below, rider can tilt it
var _pitch_off := 0.0
var _flip_t := 0.0
var _flip_dir := -1.0
var _flip_name := ""
var flip_roll := 0.0
var _grab_t := 0.0
var _air_tricks: Array = []    # [[name, pts]] finished this air
var _jump_buf := 0.0           # ollie pressed up to 120 ms before touching down fires on touchdown
var _buf_fire := false
var manual_bal := 0.0          # manual balance meter (forward/back), |b| >= 1 bails
var _manual_pre := 0.0         # Ctrl pressed this recently (s)
var _revert_window := 0.0      # open for REVERT_WINDOW s after landing on a transition
var _manual_lock := 0.0        # no new manual for a moment after a revert
var _cam_lift := 0.0           # park camera: extra height when a pit / wall squeezes the spring arm
var _cam_tilt := 0.0           # park camera: look-up tilt in the air (rad)
var _cam_ahead_s := 0.0        # park camera: smoothed look-ahead (m)
var lip := {}                  # {} or {edge, pos, down, t}: a lip stall in progress
var lip_bal := 0.0             # lip balance meter (forward/back), |b| >= 1 bails
var _lip_cd := 0.0
var _charge := 0.0            # seconds of crouch held (park ollie charge)
var _charging := false
var _charge_lock := false      # a buffered pop fired: ignore the held button until it is released
var _last_surf_pitch := 0.0
var grind_bal := 0.0           # -1 .. 1, |b| >= 1 bails
var _grind_t := 0.0
var combo_names: Array = []
var combo_pts := 0
var combo_t := 0.0
var score_total := 0
var _bail_flips := 0
var _bail_roll := 0.0
var _bail_heading := 0.0

# --- Dec 9 skate telemetry (skate_snapshot / skate_event); read-only, never changes feel ---
signal skate_event(kind: String, info: Dictionary)
var skate_events: Array = []   # last 64 events: {seq, t_ms, kind, pos, ...}
var _skate_seq := 0
var wheels: Array = []         # 4 x {id, grounded, pos, n}, refreshed every physics tick while riding
var skate_clips                # SkateClipPlayer (set in _ready when the model has an AnimationPlayer)
var log_skate := false         # tests: print every skate event
var husky_skate := HuskySkatePhysics.new()   # clean-room HUSKY-inspired lean-to-turn, spring-damper trucks & poses
# Dec 18 Jolt raycast skate state
var _slide_travel := false          # true while the ground velocity follows travel_heading (powerslide or grip recovery)
var trick_mold := MoldableTrickAnim.new()    # data-driven moldable trick animation layer on 23-bone hero rig
var hero_pivot: Node3D
var hero_rig: Node3D
var hero_skeleton: Skeleton3D
var allow_street_hero_rig: bool = false
var hero_blend_bridge: SkateparkBlendBridge
var hero_ml_bender: MLPathBender
var _land_shock := 0.0
var _air_steer := 0.0
var _last_hero_comp: Dictionary = {}

# --- v10 gait state ---
var gait := "walk"             # walk | jog | sprint (what the Run button asks for)
var sprint_mul := 1.0          # Phase 1: main sets it from Needs.sprint_mul (heavy legs when Energy < 20)
var _run_tap_t := 9.0          # time since the last Run release (double-tap window)
var _sprint_armed := false
var skid_t := 0.0              # > 0 while the run_stop skid plays
var turn_t := 0.0              # > 0 while a turn-in-place clip plays
var _turn_yaw_left := 0.0
var _turn_clip_yaw := 0.0
var _was_moving := false
var _air_shot := false
var log_moves: Array = []      # tests: ["sprint"], ["skid"], ["turn", deg], ...
var cam_damp := true           # camera follow with damping + look-ahead (spec §8)
var _cam_pos := Vector3.ZERO
var _cam_init := false

# --- parkour ---
var _move_tween: Tween
var climbing := false

func _ready() -> void:
	collision_mask = 1 | Vehicle.LAYER     # Dec 11: Jules bumps into traffic cars (cars sit on their own layer)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = BODY_RADIUS
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	floor_snap_length = 0.4
	floor_max_angle = deg_to_rad(50)
	trick_mold.load_from_json()
	model = PersonModel.create({"hero": "jules"})   # v6: detailed 3D Jules when allowed (HeroModel)
	# v6: grounded default look (ART_PUNCH_LIST #2, JULES_OUTFIT_SHEET): charcoal hoodie, grey tee,
	# dark jeans, plain dark shoes, plain cap, dark backpack, one coral accent. Matches 3D Jules.
	model.body_color = Color(0.2, 0.21, 0.24)
	model.accent = Color(1.0, 0.42, 0.36)
	model.shirt = Color(0.6, 0.6, 0.62)
	model.shoes = Color(0.16, 0.16, 0.18)
	model.skin = Color(0.62, 0.42, 0.3)
	model.hair = Color(0.08, 0.06, 0.1)
	model.hat = true
	model.hair_style = "swept"
	model.outfit = "hoodie"
	model.backpack = true          # v5: Jules carries a backpack
	model.pants = Color(0.13, 0.15, 0.22)
	model.eye_color = Color(0.32, 0.2, 0.12)
	model.brow = "arched"
	model.build()
	add_child(model)
	skate_clips = model.get("skate_clips")     # HeroModel owns one; PersonModel has none (procedural only)
	cam_pivot = Node3D.new()
	cam_pivot.top_level = true
	add_child(cam_pivot)
	spring = SpringArm3D.new()
	spring.spring_length = 5.5
	spring.margin = 0.3
	spring.add_excluded_object(get_rid())
	spring.collision_mask = 1 | CameraColliders.LAYER     # world + camera-only walls (Dec 9)
	var sph := SphereShape3D.new()
	sph.radius = 0.25
	spring.shape = sph
	cam_pivot.add_child(spring)
	camera = Camera3D.new()
	camera.fov = 62.0
	spring.add_child(camera)
	camera.current = true
	board = make_board_visual()
	_attach_board("carry")
	sparks = CPUParticles3D.new()
	sparks.emitting = false
	sparks.amount = 24
	sparks.lifetime = 0.35
	sparks.direction = Vector3(0, 1, 0)
	sparks.spread = 70.0
	sparks.initial_velocity_min = 1.5
	sparks.initial_velocity_max = 3.5
	sparks.gravity = Vector3(0, -9.8, 0)
	var qm := QuadMesh.new()
	qm.size = Vector2(0.05, 0.05)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(1.0, 0.75, 0.3)
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	qm.material = sm
	sparks.mesh = qm
	sparks.position = Vector3(0, 0.05, 0)
	add_child(sparks)

static func make_board_visual() -> Node3D:
	return HuskySkateRig.build_board()

func _attach_board(where: String) -> void:
	if board.get_parent():
		board.get_parent().remove_child(board)
	if board_state == "ride" and where != "ride":
		model.rotation = Vector3(0, heading, 0)
		model.position = Vector3.ZERO
	# Keep the distance along the incline equal to the integrated rolling speed.
	# Otherwise move_and_slide also changes that speed as a function of grade.
	floor_constant_speed = where == "ride"
	board_state = where
	wheels.clear()
	match where:
		"carry":
			model.add_child(board)
			board.position = Vector3(0.36, 0.55, 0.0)
			board.rotation = Vector3(PI / 2, 0, 0)
			board.visible = true
		"ride":
			add_child(board)
			board.position = Vector3.ZERO
			board.rotation = Vector3(0, heading, 0)
			board.visible = true
		_:
			board.visible = false
			add_child(board)

	_sync_hero_visibility()
func _unhandled_input(event: InputEvent) -> void:
	if frozen:
		return
	if event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
		yaw -= event.relative.x * 0.005
		pitch = clampf(pitch - event.relative.y * 0.004, -1.2, 0.25)
		_cam_idle = 0.0

func _physics_process(delta: float) -> void:
	var ax := Input.get_axis("cam_left", "cam_right")
	yaw -= ax * 2.2 * delta
	var py := Input.get_axis("cam_down", "cam_up")
	pitch = clampf(pitch + py * 1.5 * delta, -1.2, 0.25)
	_cam_idle = 0.0 if absf(ax) + absf(py) > 0.05 else _cam_idle + delta
	trick_timer -= delta
	if seated:
		velocity = Vector3.ZERO
		model.sitting = true
		model.animate(delta, 0.0)
		_update_cam(delta)
		return
	if climbing:
		model.animate(delta, 0.0)
		if model.shot != "vault":
			model.gesture(1.0)
		_update_cam(delta)
		return
	if not frozen and Input.is_action_just_pressed("low_cam"):
		low_cam = not low_cam
	if not frozen and Input.is_action_just_pressed("board"):
		board_action()
	if not frozen and Input.is_action_just_pressed("drop_board") and board_state in ["carry", "ride"]:
		if board_state == "ride":
			board_action()
		drop_board()
	if not frozen and InputMap.has_action("truck_preset") and Input.is_action_just_pressed("truck_preset"):
		toggle_truck_preset()
	if not frozen and InputMap.has_action("trick_mold_preset") and Input.is_action_just_pressed("trick_mold_preset"):
		cycle_trick_mold_preset()
	floor_max_angle = deg_to_rad(PARK_MAX_FLOOR) if (park_mode and board_state == "ride") else deg_to_rad(50.0)
	# slope-aware riding keeps the travelled distance equal to the integrated speed; the park integrates its own surface tangent
	floor_constant_speed = board_state == "ride" and not park_mode
	if bail_t > 0.0:
		_bail_tick(delta)
	elif board_state == "ride":
		_board_tick(delta)
	else:
		_foot_tick(delta)
	_water_check(delta)
	_update_cam(delta)

func _update_cam(delta: float) -> void:
	var h := 1.5
	var L := 5.5
	var fov := 62.0
	if board_state == "ride":
		L = 4.6
		h = 1.35
		if _cam_idle > 0.6 and speed > 1.0 and not frozen:
			yaw = lerp_angle(yaw, heading + PI, 2.2 * delta)
	var skate_cam := board_state == "ride" and not low_cam
	var park_cam := park_mode and skate_cam
	var tilt_t := 0.0
	var ahead_t := 0.0
	if skate_cam:
		# Cinematic Skate Camera (Park + Front St / Cafe Row): dynamic low-angle carve drop,
		# FOV lift on speed / air / grind, smooth velocity look-ahead, never clips or affects walk/interior cams.
		var sp := clampf(speed / 10.0, 0.0, 1.0)
		var carve := clampf(absf(husky_skate.deck_lean) / 0.35, 0.0, 1.0) if husky_skate != null else 0.0
		L = (4.5 if park_cam else 4.25) + 0.90 * sp + 0.25 * carve
		h = (1.35 if park_cam else 1.28) - 0.16 * carve * sp
		fov = 61.0 + 7.5 * sp + 2.5 * carve
		ahead_t = (1.5 if park_cam else 1.15) * sp
		if not is_on_floor() and grinding.is_empty() and lip.is_empty() and _air_t > 0.12:
			L += 0.85 + (0.65 if _air_t > 0.6 else 0.0)
			h += 0.18
			fov += 3.0
			tilt_t = 0.16
		if park_cam and global_position.y < -0.5:
			# Dec 17: slightly lower, clearer bowl framing so the coping lip stays legible while carving
			h += 0.36
			L += 0.25
			tilt_t = maxf(tilt_t, 0.07)
		if not grinding.is_empty():
			fov += 2.5
			h -= 0.10
		if _cam_idle > 0.25 and not frozen and (speed > 0.8 or not lip.is_empty()):
			yaw = lerp_angle(yaw, heading + PI, 2.5 * delta)
	_cam_tilt = lerpf(_cam_tilt, tilt_t, 1.0 - exp(-5.0 * delta))
	_cam_ahead_s = lerpf(_cam_ahead_s, ahead_t, 1.0 - exp(-delta / 0.3))
	if low_cam:
		h = 0.85
		L = 2.4
		fov = 74.0
	var ahead := _cam_ahead_s if skate_cam else 0.0
	if board_state != "ride" and not low_cam and not seated:
		# v10 camera spec §8 (on foot): length / height / fov / look-ahead by gait
		var hs := Vector2(velocity.x, velocity.z).length()
		if hs > JOG + 0.4:
			L = 5.4; h = 1.45; fov = 70.0; ahead = 1.0
		elif hs > WALK + 0.4:
			L = 4.8; h = 1.5; fov = 64.0; ahead = 0.6
		else:
			L = 4.2; h = 1.55; fov = 60.0; ahead = 0.3 if hs > 0.2 else 0.0
		if model.talking:
			L = 3.0; h = 1.6; fov = 50.0; ahead = 0.0
	if not frozen:
		# Dec 9 controls: the arm pulls in at once when it hits something (SpringArm3D), and the rest length
		# follows the hit, so when the wall is gone it eases back out (~0.35 s) instead of popping
		# (the hit was measured with the length of one or two frames ago, so compare with those)
		var hit := spring.get_hit_length()
		if hit < minf(_arm_l1, _arm_l2) - 0.05:
			spring.spring_length = maxf(hit, 0.4)
		spring.spring_length = lerpf(spring.spring_length, L, 6.0 * delta)
		_arm_l2 = _arm_l1
		_arm_l1 = spring.spring_length
		camera.fov = lerpf(camera.fov, fov, 6.0 * delta)
	# a wall or the pit rim squeezing the arm lifts the camera over it instead of pushing it into Jules's back
	var squeeze := clampf(L - spring.get_hit_length(), 0.0, 3.0) if park_cam else 0.0
	_cam_lift = lerpf(_cam_lift, squeeze * 0.3, 1.0 - exp(-6.0 * delta))
	var want := global_position + Vector3(0, (h if not seated else 1.2) + _cam_lift, 0)
	var hv := Vector3(velocity.x, 0, velocity.z)
	if hv.length() > 0.2:
		want += hv.normalized() * ahead
	if not cam_damp or not _cam_init or seated or board_state == "ride" or _cam_pos.distance_to(want) > 6.0:
		_cam_pos = want
		_cam_init = true
	else:
		var kh := 1.0 - exp(-10.0 * delta)
		var kv := 1.0 - exp(-6.0 * delta)
		_cam_pos = Vector3(lerpf(_cam_pos.x, want.x, kh), lerpf(_cam_pos.y, want.y, kv), lerpf(_cam_pos.z, want.z, kh))
	cam_pivot.global_position = _cam_pos
	cam_pivot.rotation = Vector3(pitch + _cam_tilt, yaw, 0)
	# hide Jules when the camera is squeezed inside 0.9 m of the pivot (shown again past 1.1 m)
	var arm := spring.get_hit_length()
	if model.visible and arm < 0.9:
		model.visible = false
	elif not model.visible and arm > 1.1 and not _model_hidden_by_other and not (hero_pivot != null and hero_pivot.visible):
		model.visible = true

# ---------------- on foot ----------------
## Run held = jog; tap Run, then press and hold it again within DOUBLE_TAP = sprint (Bully-style).
func _gait_input(delta: float) -> void:
	_run_tap_t += delta
	var held := Input.is_action_pressed("run") and not frozen
	if Input.is_action_just_pressed("run") and not frozen:
		_sprint_armed = _run_tap_t < DOUBLE_TAP
	if Input.is_action_just_released("run"):
		_run_tap_t = 0.0
	var g := "walk"
	if forced_gait != "":
		gait = forced_gait
		return
	match InputConfig.sprint_mode:
		"hold":
			_sprint_armed = held
		"toggle":
			if Input.is_action_just_pressed("run") and not frozen:
				_sprint_toggle = not _sprint_toggle
			if Vector2(velocity.x, velocity.z).length() < 0.3 and not Input.is_action_pressed("move_forward") \
					and not Input.is_action_pressed("move_back") and not Input.is_action_pressed("move_left") and not Input.is_action_pressed("move_right"):
				_sprint_toggle = false      # stopping ends a toggled sprint
			held = _sprint_toggle
			_sprint_armed = _sprint_toggle
	if touch_gait != "" and not frozen:
		held = true
		_sprint_armed = touch_gait == "sprint"
	if held:
		g = "sprint" if _sprint_armed else "jog"
	else:
		_sprint_armed = false
	if g == "sprint" and gait != "sprint":
		log_moves.append(["sprint"])
	gait = g

var _sprint_toggle := false
## Dec 10 mobile: touch_controls.gd sets "jog" (stick fully pushed) or "sprint" (Sprint toggle); "" = keyboard/pad rules.
var touch_gait := ""

## Dec 10 mobile: camera look from a touch drag (radians already scaled by the overlay).
func touch_look(d: Vector2) -> void:
	yaw -= d.x
	pitch = clampf(pitch - d.y, -1.2, 0.25)
	_cam_idle = 0.0

## Tests / clips: force a gait without the keyboard.
var forced_gait := ""
func set_gait(g: String) -> void:
	forced_gait = g
	gait = g if g != "" else "walk"
func _foot_tick(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta * (FALL_MUL if velocity.y < 0.0 else 1.0)
	var dir := Vector3.ZERO
	_gait_input(delta)
	var spd: float = {"walk": WALK, "jog": JOG, "sprint": SPRINT}[gait]
	if gait == "sprint":
		spd *= sprint_mul
	if not frozen:
		var inp := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		dir = (Basis(Vector3.UP, yaw) * Vector3(inp.x, 0, inp.y))
		if dir.length() > 1.0:
			dir = dir.normalized()
		if Input.is_action_just_pressed("jump"):
			if not try_parkour(Vector2(velocity.x, velocity.z).length()) and is_on_floor():
				velocity.y = JUMP
				_air_shot = model.one_shot("jump", 1.0, 0.30, 0.75, false, 0.0, 0.1)
		elif not is_on_floor() and velocity.y < 0.0 and dir.length() > 0.3:
			_try_ledge_grab()
	var hs0 := Vector2(velocity.x, velocity.z).length()
	# turn in place: stick flick at rest plays turn_l90 / turn_r90 / pivot_180 (finished in code)
	if turn_t > 0.0:
		turn_t -= delta
		model.rotation.y += model.root_yaw
		_turn_yaw_left -= model.root_yaw
		_turn_clip_yaw += model.root_yaw
		if turn_t <= 0.0 or model.shot == "":
			model.rotation.y += _turn_yaw_left      # land exactly on the wanted heading
			log_moves.append(["turn_done", rad_to_deg(_turn_clip_yaw), rad_to_deg(_turn_yaw_left)])
			_turn_yaw_left = 0.0
			_turn_clip_yaw = 0.0
			turn_t = 0.0
			model.stop_shot()
		else:
			dir = Vector3.ZERO
	elif dir.length() > 0.5 and hs0 < 0.2 and is_on_floor() and skid_t <= 0.0:
		var want := atan2(dir.x, dir.z)
		var diff := wrapf(want - model.rotation.y, -PI, PI)
		var deg := rad_to_deg(diff)
		if absf(deg) >= 45.0:
			var clip := "pivot_180" if absf(deg) > 135.0 else ("turn_l90" if deg > 0.0 else "turn_r90")
			var sc := 1.8 if clip == "pivot_180" else 1.5
			if model.one_shot(clip, sc * 1.4, 0.0, -1.0, true, deg, 0.1):
				turn_t = 0.55
				_turn_yaw_left = diff
				log_moves.append(["turn", int(deg)])
				dir = Vector3.ZERO
	var accel: float = {"walk": WALK_ACCEL, "jog": JOG_ACCEL, "sprint": SPRINT_ACCEL}[gait]
	if gait == "sprint" and hs0 < JOG:
		accel = JOG_ACCEL                      # get to jog quickly, then build into the sprint
	var rate := accel if dir.length() > 0.1 else FOOT_DECEL_V10
	# the comedy skid: let go of a sprint above 4.5 m/s and Jules flails to a stop
	if skid_t > 0.0:
		skid_t -= delta
		rate = SKID_DECEL
		dir = Vector3.ZERO
		if hs0 < 0.4:
			skid_t = 0.0
			model.stop_shot()
	elif hs0 > 4.5 and dir.length() < 0.1 and is_on_floor():
		model.one_shot("run_stop", 1.3, 0.0, 1.2, false, 0.0, 0.1)
		skid_t = 0.95
		rate = SKID_DECEL
		log_moves.append(["skid"])
	if not is_on_floor():
		rate *= 0.35     # little air control
	velocity.x = move_toward(velocity.x, dir.x * spd, rate * delta)
	velocity.z = move_toward(velocity.z, dir.z * spd, rate * delta)
	var was_air := not is_on_floor()
	move_and_slide()
	if was_air and is_on_floor() and _air_shot:
		_air_shot = false
		model.one_shot("jump", 1.2, 0.9, 1.3, false, 0.0, 0.05)    # land and settle
	elif _air_shot and model.shot == "" and not is_on_floor():
		model.one_shot("jump", 0.0001, 0.6, 0.75, false, 0.0, 0.0)  # hold the airborne pose
		model.hold_shot()
	var flat := Vector2(velocity.x, velocity.z)
	var moving := flat.length() > 0.2
	if moving and turn_t <= 0.0:
		var target := atan2(velocity.x, velocity.z)
		var rate_deg: float = TURN_RATE.get(gait if gait != "walk" or flat.length() < WALK + 0.4 else "jog", 720.0)
		var d := wrapf(target - model.rotation.y, -PI, PI)
		var step := deg_to_rad(rate_deg) * delta
		model.rotation.y += clampf(d, -step, step)
		if skid_t <= 0.0 and model.shot == "walk_stop":
			model.stop_shot()
	# starts and stops on foot (one-shots; physics still moves the body)
	if is_on_floor() and skid_t <= 0.0 and turn_t <= 0.0 and model.shot == "":
		if moving and not _was_moving and dir.length() > 0.5:
			model.one_shot("walk_start", 1.0, 0.9, 1.5, false, 0.0, 0.15)
		elif not moving and _was_moving and hs0 > 0.6 and hs0 < JOG:
			model.one_shot("walk_stop", 1.3, 0.0, 0.65, false, 0.0, 0.15)
	if model.shot == "walk_start" and (not moving or flat.length() > WALK + 0.4):
		model.stop_shot()
	_was_moving = moving
	model.rotation.x = 0.0
	model.position.y = 0.0
	model.sitting = seated
	model.gait_hint = gait
	model.animate(delta, flat.length())
	if board_state == "ground" and loose_board and not frozen and Input.is_action_just_pressed("interact") and global_position.distance_to(loose_board.global_position) < 2.2:
		pick_up_board()

## Vault low things while running, otherwise climb onto a highlighted edge in front.
func try_parkour(hspeed: float) -> bool:
	if route == null:
		return false
	var f := facing()
	var probe := global_position + f * 0.55
	var v := route.nearest(probe, ["rail", "ledge", "vault"], 0.75, 0.3, 1.35)
	if not v.is_empty() and hspeed > 4.5 and v["dy"] > 0.3 and v["dy"] < 1.35 and (v["point"] - global_position).dot(f) > 0.0:
		var land: Vector3 = v["point"] + f * 1.15
		land.y = global_position.y
		var ground := _ground_below(land + Vector3(0, 2.0, 0))
		if ground > -900.0 and absf(ground - global_position.y) < 2.0:
			land.y = ground + 0.05
			_tween_to([v["point"] + Vector3(0, 0.45, 0) + f * 0.2, land], 0.42)
			model.one_shot("vault", 1.55, 0.40, 1.05, false)   # v10: the clip, body moved by the tween
			_trick("Vault", 0)
			return true
	var m := route.nearest(probe, ["ledge", "climb"], 0.9, 0.35, 2.9)
	if not m.is_empty() and m["dy"] > 0.35 and m["dy"] < 2.9 and (m["point"] - global_position).dot(f) > -0.1:
		var top: Vector3 = m["point"] + f * 0.5 + Vector3(0, 0.05, 0)
		_tween_to([Vector3(global_position.x, m["point"].y - 0.6, global_position.z) + f * 0.15, top], 0.25 + m["dy"] * 0.12)
		_trick("Climb" if m["dy"] > 1.4 else "Mantle", 0)
		return true
	return false

func _try_ledge_grab() -> void:
	if route == null:
		return
	var f := facing()
	var m := route.nearest(global_position + f * 0.45, ["ledge", "climb"], 0.6, 0.9, 2.1)
	if not m.is_empty() and m["dy"] > 0.9 and m["dy"] < 2.1 and (m["point"] - global_position).dot(f) > 0.0:
		_tween_to([Vector3(global_position.x, m["point"].y - 1.2, global_position.z), m["point"] + f * 0.5 + Vector3(0, 0.05, 0)], 0.45)
		_trick("Ledge grab", 0)

func _tween_to(points: Array, total: float) -> void:
	climbing = true
	velocity = Vector3.ZERO
	if _move_tween:
		_move_tween.kill()
	_move_tween = create_tween()
	for p in points:
		_move_tween.tween_property(self, "global_position", p, total / points.size())
	_move_tween.tween_callback(func(): climbing = false)

func _ground_below(from: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3(0, -6.0, 0))
	q.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if not hit.is_empty() else -999.0

func _surface_below() -> String:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.4, 0), global_position + Vector3(0, -0.5, 0))
	q.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return "air"
	var c: Object = hit["collider"]
	return str(c.get_meta("surface", "paved")) if c else "paved"

# ---------------- board: carry / ride / drop ----------------
func set_truck_preset(preset: String) -> String:
	var p_name := husky_skate.set_truck_preset(preset)
	var params := husky_skate.get_preset_params()
	HuskySkateRig.apply_articulation(board, husky_skate.deck_lean, husky_skate.truck_yaw, husky_skate.wheel_spin, p_name)
	_trick("Trucks: %s (Kp %.1f)" % [str(params["label"]), float(params["kp"])], 0)
	_skate_ev("truck_preset", {"preset": p_name, "kp": float(params["kp"]), "kd": float(params["kd"])})
	return p_name

func toggle_truck_preset() -> String:
	return set_truck_preset("soft" if husky_skate.preset_name == "stiff" else "stiff")

func get_truck_preset() -> String:
	return husky_skate.preset_name

func set_trick_mold_preset(preset: String) -> String:
	var p_name := trick_mold.set_preset(preset)
	_trick("Style: %s (tweak %.2f)" % [trick_mold.get_preset_label(), trick_mold.tweak], 0)
	_skate_ev("trick_mold_preset", {"preset": p_name, "tweak": snappedf(trick_mold.tweak, 0.01), "pop_scale": snappedf(trick_mold.pop_scale, 0.01), "tempo": snappedf(trick_mold.tempo, 0.01)})
	return p_name

func cycle_trick_mold_preset() -> String:
	return set_trick_mold_preset(trick_mold.cycle_preset())

func get_trick_mold_preset() -> String:
	return trick_mold.get_preset()

func set_trick_mold_param(key: String, val: float) -> void:
	trick_mold.set_param(key, val)

func set_trick_mold_mask(group: String, weight: float) -> void:
	trick_mold.set_bone_mask(group, weight)

func reload_trick_molds(path: String = "") -> bool:
	return trick_mold.reload_from_json(path)

func _find_skeleton_recursive(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for c in n.get_children():
		var r := _find_skeleton_recursive(c)
		if r != null:
			return r
	return null

func _stop_anim_players_recursive(n: Node) -> void:
	if n is AnimationPlayer:
		(n as AnimationPlayer).stop()
	for c in n.get_children():
		_stop_anim_players_recursive(c)

func _ensure_hero_rig() -> void:
	if hero_pivot != null:
		return
	hero_pivot = Node3D.new()
	hero_pivot.name = "HeroSkaterPivot"
	hero_pivot.visible = false
	add_child(hero_pivot)
	if ResourceLoader.exists("res://assets/skatepark/harbor_skater_hero.glb"):
		var ps := load("res://assets/skatepark/harbor_skater_hero.glb") as PackedScene
		if ps != null:
			hero_rig = ps.instantiate() as Node3D
			hero_rig.name = "HarborSkaterHero"
			hero_pivot.add_child(hero_rig)
			_stop_anim_players_recursive(hero_rig)
			hero_skeleton = _find_skeleton_recursive(hero_rig)
	if hero_blend_bridge == null:
		hero_blend_bridge = SkateparkBlendBridge.new()
		hero_blend_bridge.load_table("res://data/skatepark/skatepark_mocap_blends.json")
	if hero_ml_bender == null:
		hero_ml_bender = MLPathBender.new()
		hero_ml_bender.load_policy("res://data/skatepark/ml_path_bend_policy_skatepark.json")

func _sync_hero_visibility() -> void:
	var use_hero := (park_mode or allow_street_hero_rig) and board_state == "ride" and not frozen and hero_pivot != null and hero_skeleton != null
	if hero_pivot != null:
		hero_pivot.visible = use_hero
	if model != null:
		model.visible = not use_hero

func _update_hero_rig(delta: float, on_floor: bool, inp: Vector2) -> void:
	if (not park_mode and not allow_street_hero_rig) or board_state != "ride" or frozen or hero_pivot == null or hero_skeleton == null:
		return
	_sync_hero_visibility()
	if not hero_pivot.visible:
		return
	hero_pivot.basis = model.basis
	hero_pivot.position = model.position
	_land_shock = maxf(_land_shock - delta * 4.5, 0.0)
	_air_steer = lerpf(_air_steer, 0.0 if on_floor else inp.x, minf(delta * 10.0, 1.0))

	# Sync Codet's SkateparkBlendBridge state
	var base_pose: Dictionary = {}
	if hero_blend_bridge != null and hero_blend_bridge.loaded:
		var want := "idle"
		if bail_t > 0.0:
			want = "bail_fall" if bail_t > 0.7 else "getup_recover"
		elif not on_floor:
			want = "air_grab" if _grab_t > 0.0 else "ollie_pop"
		elif _push_t > 0.0:
			want = "push"
		elif speed > 1.2:
			if husky_skate.deck_lean > 0.07:
				want = "carve_right"
			elif husky_skate.deck_lean < -0.07:
				want = "carve_left"
			else:
				want = "cruise"
		hero_blend_bridge.request_state(want)
		base_pose = hero_blend_bridge.advance(delta)

	# Query Codet's v2 MLPathBender residual policy
	var ml_res: Dictionary = {}
	if hero_ml_bender != null and hero_ml_bender.loaded:
		var curv := clampf(husky_skate.yaw_rate / maxf(speed, 1.0), -0.45, 0.45)
		var gpitch := _last_surf_pitch if on_floor else 0.0
		var groll := clampf(husky_skate.deck_lean, -0.35, 0.35)
		var ph := fposmod(_push_t * TAU, TAU)
		var ml_in := PackedFloat32Array([
			0.0, 0.0, curv, gpitch, groll,
			0.0, 0.0, speed, sin(ph), cos(ph), 1.0
		])
		ml_res = hero_ml_bender.predict(ml_in)

	var ctx := {
		"airborne": not on_floor,
		"air_t": _air_t,
		"vel_y": velocity.y,
		"grab_t": _grab_t,
		"air_steer": _air_steer,
		"charge": (_charge / CHARGE_MAX) if _charging else 0.0,
		"land_shock": _land_shock,
		"deck_wobble": husky_skate.deck_lean_vel * 0.08,
	}
	trick_mold.step(delta, ctx)
	var carve_deg := rad_to_deg(husky_skate.carve_pose_lean)
	var counter_push := clampf(absf(husky_skate.deck_lean) / 0.2, 0.0, 1.0)
	var ramp_crouch := clampf((_charge / CHARGE_MAX) * 0.6 + (0.35 if not on_floor else 0.0), 0.0, 1.0)
	_last_hero_comp = trick_mold.compose_and_apply_to_skeleton(
		hero_skeleton, hero_blend_bridge, base_pose, ml_res, carve_deg, counter_push, ramp_crouch, ctx
	)
	# Subtle molded board visual tilt in air (keeps physics air_pitch untouched)
	if not on_floor and board != null:
		var bo: Vector3 = _last_hero_comp.get("board_offset_rad", Vector3.ZERO)
		if bo.length_squared() > 1e-6:
			board.basis = board.basis * Basis.from_euler(bo * 0.35)

func apply_bump_impulse(impact_strength: float, side: float = 1.0) -> Dictionary:
	var res := husky_skate.apply_bump_impulse(impact_strength, side)
	if bool(res["should_bail"]):
		bail("Lost balance on bump", "balance")
	elif bool(res["recovered"]):
		_skate_ev("bump_recover", {"impact": snappedf(impact_strength, 0.001), "preset": husky_skate.preset_name})
	return res

func board_action() -> void:
	match board_state:
		"carry":
			_airborne = false
			heading = model.rotation.y
			speed = clampf(Vector2(velocity.x, velocity.z).length(), 0.0, 7.0)
			_ensure_hero_rig()
			husky_skate.reset()
			husky_skate.reset_contact()
			husky_skate.travel_heading = heading
			_slide_travel = false
			husky_skate.set_phase("mount", 0.28)
			_attach_board("ride")
			_trick("Drop in", 0)
			_skate_ev("mount", {"park": park_mode, "preset": husky_skate.preset_name})
		"ride":
			_end_grind("dismount")
			_set_manual(false, "dismount")
			husky_skate.set_phase("dismount", 0.24)
			_attach_board("carry")
			model.clear_skate_pose()
			model.rotation = Vector3(0, heading, 0)
			velocity = Vector3(sin(heading), 0, cos(heading)) * minf(speed, SPRINT)
			_skate_ev("dismount", {"park": park_mode})
		"ground":
			if loose_board and global_position.distance_to(loose_board.global_position) < 2.2:
				pick_up_board()

func drop_board() -> void:
	_spawn_loose(global_position + facing() * 0.8 + Vector3(0, 0.3, 0), facing() * 0.5, Vector3.ZERO)
	_skate_ev("drop_board", {"park": park_mode})

func _spawn_loose(pos: Vector3, vel: Vector3, spin: Vector3) -> void:
	_attach_board("ground")
	if loose_board:
		loose_board.queue_free()
	loose_board = RigidBody3D.new()
	loose_board.mass = 3.4     # v6: a real complete skateboard (~3-4 kg)
	var pm := PhysicsMaterial.new()
	pm.friction = 0.7
	pm.bounce = 0.12
	loose_board.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(0.24, 0.12, 0.84)
	cs.shape = sh
	cs.position.y = 0.08
	loose_board.add_child(cs)
	loose_board.add_child(make_board_visual())
	loose_board.collision_layer = 2
	loose_board.collision_mask = 1 | Vehicle.LAYER
	get_parent().add_child(loose_board)
	loose_board.global_position = pos
	loose_board.rotation.y = heading
	loose_board.linear_velocity = vel
	loose_board.angular_velocity = spin

func pick_up_board() -> void:
	if loose_board:
		loose_board.queue_free()
		loose_board = null
	_attach_board("carry")
	_trick("Got your board", 0)

func _trick(t: String, pts: int) -> void:
	trick_text = t if pts <= 0 else "%s  +%d" % [t, pts]
	trick_timer = 2.2

func heading_dir() -> Vector3:
	return Vector3(sin(heading), 0, cos(heading))

## Positive Z follows the board. Solve n dot tangent = 0 at the selected
## compass heading, including when carving across a bank.
static func _slope_tangent(forward: Vector3, normal: Vector3) -> Vector3:
	return (forward - Vector3.UP * (forward.dot(normal) / normal.y)).normalized()

func _pose_board(forward: Vector3, normal: Vector3, grounded: bool) -> void:
	var deck := Basis(normal.cross(forward).normalized(), normal, forward)
	# A capsule's toe sits above the plane on an incline. Drop the deck to the
	# contact plane without moving the physics body or the camera.
	var foot := Vector3.DOWN * BODY_RADIUS * (1.0 / normal.y - 1.0) if grounded else Vector3.ZERO
	if manual:
		# Pivot about the back wheels so the tail stays planted.
		var back := Vector3(0, 0.0, WHEELS.bl.z)
		var pitched := deck * Basis(Vector3.RIGHT, -0.28)
		foot += deck * back - pitched * back
		deck = pitched
	board.transform = Transform3D(deck, foot)
	model.quaternion = (deck * Basis(Vector3.UP, PI / 2.0)).get_rotation_quaternion()
	model.position = foot + deck.y * 0.12

func _board_tick(delta: float) -> void:
	_push_cd -= delta
	_grind_cd -= delta
	_lip_cd -= delta
	if not grinding.is_empty():
		_grind_tick(delta)
		return
	if park_mode:
		if not lip.is_empty():
			_lip_tick(delta)
			return
		if _lip_cd <= 0.0 and not frozen and Input.is_action_pressed("grab") and _try_lip():
			return
	var inp := Vector2.ZERO if frozen else Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var on_floor := is_on_floor()
	var tangent := Vector3.ZERO
	surface = _surface_below() if on_floor else "air"
	if on_floor:
		# Dec 9 fix: this used to test `not _was_floor`, but _was_floor is refreshed right after move_and_slide,
		# so it was already true by the next tick and _land() (drop / sideways bails, trick score) never ran.
		if _airborne:
			_airborne = false
			_land()
			if board_state != "ride":
				return
		husky_skate.step(delta, inp.x, speed, true, _push_t > 0.0, _push_t, 0.4 * (_charge / CHARGE_MAX))
		heading += husky_skate.yaw_rate * delta
		_powerslide_ground(delta, inp)
		# push (hold forward = keep pushing, Shift = push harder)
		var cap := MAX_PUSH_RUN if Input.is_action_pressed("run") else MAX_PUSH
		if inp.y < -0.3 and _push_cd <= 0.0 and not manual:
			if speed < cap:
				speed = minf(speed + PUSH * (0.6 if surface == "grass" else 1.0), cap)
			_push_cd = 0.55
			_push_t = 0.001
			_skate_ev("push", {"speed": snappedf(speed, 0.001), "surface": surface})
		var n := get_floor_normal()
		var fr: float = SURFACE_FRICTION.get(surface, 0.22)
		if manual:
			fr *= 0.5
		var tdir := Vector3.ZERO
		if park_mode:
			if inp.y > 0.3 and not manual:
				speed = maxf(speed - 7.0 * delta, 0.0)
			speed = maxf(speed - (fr + 0.008 * speed * speed) * delta, 0.0)
			# slope gravity along the real surface tangent; stalled facing up a transition = revert (turn round, roll back in)
			tdir = _surface_tangent(n)
			tangent = tdir
			speed += -gravity * tdir.y * delta
			if speed < 0.4 and tdir.y > 0.3:
				heading = wrapf(heading + PI, -PI, PI)
				speed = 1.0
				tdir = _surface_tangent(n)
				tangent = tdir
				_skate_ev("revert", {"why": "stall", "speed": 1.0})
				if not combo_names.is_empty():
					_combo_add("Revert", 25)
			_last_surf_pitch = asin(clampf(tdir.y, -1.0, 1.0))
			speed = maxf(speed, 0.0)
		else:
			# Integrate gravity along the actual travel direction, then apply drag
			# and the brake together. Rolling resistance can hold a shallow slope.
			tangent = _slope_tangent(heading_dir(), n)
			var brake := 7.0 if inp.y > 0.3 else 0.0
			speed = maxf(speed - (gravity * tangent.y + fr + brake + 0.008 * speed * speed) * delta, 0.0)
		# manual (hold Ctrl / L3)
		var want_manual := not frozen and Input.is_action_pressed("manual") and speed > 1.5 and _manual_lock <= 0.0
		if want_manual and not manual:
			_set_manual(true)
			trick_mold.start_trick("manual")
			if park_mode:
				manual_bal = rng.randf_range(-0.12, 0.12)
		elif not want_manual and manual:
			_set_manual(false, "released")
			if trick_mold.active_trick == "manual":
				trick_mold.stop_trick(0.14)
			if manual_t > 0.6:
				if park_mode:
					_combo_add("Manual", int(manual_t * 40))
				else:
					_trick("Manual %.1fs" % manual_t, int(manual_t * 40))
		if manual:
			manual_t += delta
			if park_mode:
				# manual balance: leans away from centre (0.6/s, 1.1/s after 2 s); counter with forward / back
				var mrate := 0.6 if manual_t < 2.0 else 1.1
				var ml := 1.0 if manual_bal >= 0.0 else -1.0
				manual_bal += (ml * mrate + rng.randf_range(-0.25, 0.25)) * delta + inp.y * 1.9 * delta
				if absf(manual_bal) >= 1.0:
					bail("Lost the manual", "balance")
					return
			if manual_t > (MANUAL_MAX_PARK if park_mode else manual_limit):
				_set_manual(false, "timeout")
				if park_mode:
					_combo_add("Manual", int(manual_t * 40))
				else:
					_trick("Manual %.1fs" % manual_t, int(manual_t * 40))
		var want_ollie := (not frozen and Input.is_action_just_pressed("jump")) or _buf_fire
		var pop_mul := 1.0
		var used_charge := 0.0
		if park_mode:
			# Dec 12: crouch (hold Space) charges up to 0.4 s, the pop fires on release; a buffered pop is a tap
			want_ollie = _buf_fire
			if _buf_fire:
				_charge_lock = true
				_charge = 0.0
				_charging = false
			elif _charge_lock:
				if not Input.is_action_pressed("jump"):
					_charge_lock = false
			elif not frozen and Input.is_action_pressed("jump"):
				_charging = true
				_charge = minf(_charge + delta, CHARGE_MAX)
			elif _charging:
				want_ollie = true
			pop_mul = lerpf(CHARGE_MUL_MIN, CHARGE_MUL_MAX, _charge / CHARGE_MAX)
			used_charge = _charge
		_buf_fire = false
		if want_ollie:
			_charging = false
			_charge = 0.0
			var pop := ollie_v(speed)
			if park_mode:
				velocity = tdir * speed + n * pop * pop_mul      # pop along the surface normal, scaled by the charge
			else:
				velocity = tangent * speed + n * pop
			_takeoff_y = global_position.y
			_air_t = 0.0
			_air_spin = 0.0
			_air_from = "ground"
			_airborne = true
			_set_manual(false, "ollie")
			var pop_info := {"from": "ground", "vy": snappedf(velocity.y, 0.001), "speed": snappedf(speed, 0.001)}
			if park_mode:
				pop_info["charge"] = snappedf(used_charge, 0.001)
			trick_mold.start_trick("ollie")
			_skate_ev("pop", pop_info)
			_clip_trick("ollie", {"speed": speed, "vy": velocity.y if park_mode else pop})
		elif park_mode:
			if _slide_travel:
				var sd := _surface_tangent(n) if absf(wrapf(husky_skate.travel_heading - heading, -PI, PI)) < 0.001 else _slope_tangent(travel_dir(), n)
				velocity = sd * speed - n * 0.5
			else:
				velocity = tdir * speed - n * 0.5
		else:
			if _slide_travel:
				velocity = travel_dir() * speed + Vector3.DOWN * 0.5
			else:
				velocity = heading_dir() * speed + Vector3.DOWN * 0.5
	else:
		_charging = false
		_charge = 0.0
		if not _airborne:
			# rolled off an edge (no pop): measure the drop from here, not from the last ollie
			_airborne = true
			_takeoff_y = global_position.y
			_air_t = 0.0
			_air_spin = 0.0
			_air_from = ""
		velocity.y -= gravity * delta
		_air_t += delta
		husky_skate.step(delta, 0.0, speed, false, false, 0.0, 0.35)
		if is_inside_tree():
			husky_skate.probe_air_slope(get_world_3d().direct_space_state, global_position, heading, velocity, [get_rid()], delta, true)
		var spin := inp.x * 4.2 * delta
		heading -= spin
		_air_spin += spin
		if park_mode:
			_park_air(delta, inp)
		else:
			_street_air_tricks(delta, inp)
		if _grind_cd <= 0.0 and route:
			_try_grind()
			if not grinding.is_empty():
				return
	# Air spins turn the deck, never the trajectory. On a steep descent the
	# pop may still point down in world space. Don't snap back onto the ramp.
	var d := heading_dir()
	var incoming := velocity
	var hv_before := Vector2(velocity.x, velocity.z)
	var v_before := velocity
	var snap := floor_snap_length
	if _airborne and not park_mode:
		floor_snap_length = 0.0
	move_and_slide()
	floor_snap_length = snap
	_was_floor = is_on_floor()
	if park_mode:
		if not on_floor and _was_floor:
			_landing_impact = maxf(0.0, -incoming.dot(get_floor_normal()))
	elif on_floor and not _was_floor and not _airborne:
		# Rolling off a ramp carries its vertical velocity into free flight.
		velocity = tangent * speed
	elif not on_floor and _was_floor:
		# Godot has already removed the incoming vertical component. Resolve
		# speed along the landing surface using the pre-contact velocity.
		var glide := Vector3(incoming.x, 0, incoming.z).normalized()
		_landing_impact = maxf(0.0, -incoming.dot(get_floor_normal()))
		speed = maxf(0.0, incoming.dot(_slope_tangent(glide, get_floor_normal())))
	# wall checks (Dec 9 retune: impact speed into the wall, not total speed; low seams never bail)
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var nn := c.get_normal()
		if park_mode:
			# transitions are floor up to floor_max_angle; only a real wall counts, by speed into it (3D)
			if nn.angle_to(Vector3.UP) <= floor_max_angle + 0.02:
				continue
			var imp3 := -v_before.dot(nn)
			var lip3 := c.get_position().y - global_position.y < WALL_LIP
			if imp3 > PARK_WALL_BAIL and not lip3:
				var stairs_hit: bool = c.get_collider() is Object and (c.get_collider() as Object).has_meta("surface") and str((c.get_collider() as Object).get_meta("surface")) == "stairs"
				bail("Hit the stairs" if stairs_hit else "Slammed into a wall", "stairs" if stairs_hit else "wall")
				return
			if imp3 > 1.0:
				speed *= 0.4
				var bside := 1.0 if nn.dot(board.global_transform.basis.x) >= 0.0 else -1.0
				var bres := husky_skate.apply_bump_impulse(imp3, bside)
				if bool(bres["recovered"]):
					_skate_ev("bump_recover", {"impact": snappedf(imp3, 0.001), "why": "wall_brush"})
			continue
		if absf(nn.y) < 0.4 and nn.dot(d) < -0.6:
			var impact := -hv_before.dot(Vector2(nn.x, nn.z).normalized())
			var lip := c.get_position().y - global_position.y < WALL_LIP
			if impact > WALL_BAIL_IMPACT and not lip:
				var hit_car := c.get_collider() is Object and (c.get_collider() as Object).has_meta("vehicle")
				bail("Slammed into a car" if hit_car else "Slammed into a wall", "wall")
				return
			speed *= 0.3
			var bside2 := 1.0 if nn.dot(board.global_transform.basis.x) >= 0.0 else -1.0
			var bres2 := husky_skate.apply_bump_impulse(impact, bside2)
			if bool(bres2["recovered"]):
				_skate_ev("bump_recover", {"impact": snappedf(impact, 0.001), "why": "wall_brush"})
	# visuals
	if park_mode:
		_park_visuals(on_floor)
	else:
		var up := get_floor_normal() if is_on_floor() else Vector3.UP
		if not is_on_floor() and husky_skate.air_slope_found:
			# airborne slope auto-level: ease the board's up vector toward the landing slope normal
			var prog := 1.0
			var tgt_mag := sqrt(husky_skate.air_slope_target_pitch * husky_skate.air_slope_target_pitch + husky_skate.air_slope_target_roll * husky_skate.air_slope_target_roll)
			var cur_mag := sqrt(husky_skate.air_slope_pitch * husky_skate.air_slope_pitch + husky_skate.air_slope_roll * husky_skate.air_slope_roll)
			if tgt_mag > 0.0001:
				prog = clampf(cur_mag / tgt_mag, 0.0, 1.0)
			up = Vector3.UP.slerp(husky_skate.air_slope_normal, prog).normalized()
		_pose_board(_slope_tangent(d, up), up, is_on_floor())
	if _push_t > 0.0:
		_push_t += delta * 2.0
		if _push_t >= 1.0:
			_push_t = 0.0
	var crouch := 0.25 + (0.4 if not on_floor else 0.0) + (0.2 if speed > 7.0 else 0.0) + (0.25 if _grab_t > 0.0 else 0.0) + 0.4 * (_charge / CHARGE_MAX)
	if park_mode:
		_park_tick(delta, on_floor)
	HuskySkateRig.apply_articulation(board, husky_skate.deck_lean, husky_skate.truck_yaw, husky_skate.wheel_spin, husky_skate.preset_name)
	_update_wheel_contact(delta, not on_floor)
	var visual_lean := clampf(husky_skate.carve_pose_lean / deg_to_rad(18.0), -1.25, 1.25)
	model.skate_pose(delta, crouch, visual_lean, _push_t, husky_skate.current_pose)
	_update_hero_rig(delta, on_floor, inp)
	_wheel_rays()

func _land() -> void:
	var fall := _takeoff_y - global_position.y
	var hv := Vector2(velocity.x, velocity.z)
	var mis := 0.0
	if hv.length() > 0.5:
		var vel_heading := atan2(hv.x, hv.y)
		mis = absf(wrapf(heading - vel_heading, -PI, PI))
	var on_stairs := _surface_below() == "stairs"     # reserved tag: no collider sets it yet
	# Lose more than 4.5 m AND hit as hard as that drop onto flat ground.
	# A fast ollie down a matching ramp can lose altitude but settle gently.
	if fall > 4.5 and _landing_impact >= sqrt(2.0 * gravity * 4.5):
		bail("Too big a drop", "stairs" if on_stairs else "drop")
		return
	if mis > deg_to_rad(65) and mis < deg_to_rad(125) and hv.length() > 3.0:
		bail("Landed sideways", "off_rail" if _air_from == "grind" else ("stairs" if on_stairs else "sideways"))
		return
	if park_mode:
		var bad := _park_land_check()
		if not bad.is_empty():
			bail(bad[1], bad[0])
			return
	if park_mode and get_floor_normal().angle_to(Vector3.UP) > 0.44:
		_revert_window = REVERT_WINDOW        # landed on a transition: a Ctrl tap now is a revert
	var switch := mis >= deg_to_rad(125)
	if switch:
		heading = wrapf(heading + PI, -PI, PI)     # landed switch: roll away backwards-turned-forwards
	speed = hv.length()
	if park_mode:
		# land onto the surface: keep the speed along its tangent (a fall onto a transition becomes roll speed)
		var vs := velocity.dot(_surface_tangent(get_floor_normal()))
		if vs < 0.0:
			heading = wrapf(heading + PI, -PI, PI)
			vs = -vs
		speed = maxf(vs, hv.length())
	if _landing_impact >= HuskySkatePhysics.BUMP_RECOVER_MIN:
		var lside := 1.0 if husky_skate.deck_lean >= 0.0 else -1.0
		var lres := husky_skate.apply_bump_impulse(minf(_landing_impact * 0.55, HuskySkatePhysics.BUMP_BAIL_THRESHOLD - 0.5), lside)
		if bool(lres["recovered"]):
			_skate_ev("bump_recover", {"impact": snappedf(_landing_impact, 0.001), "why": "landing"})
	_land_shock = clampf(fall * 0.35 + 0.35, 0.25, 1.0)
	trick_mold.clear_overlay()
	trick_mold.stop_trick(0.18)
	if park_mode:
		_park_land_score()
	_skate_ev("land", {"air_t": snappedf(_air_t, 0.001), "fall": snappedf(fall, 0.001), "from": _air_from, "impact": snappedf(_landing_impact, 0.001),
		"spin_deg": int(round(rad_to_deg(absf(_air_spin)))), "switch": switch, "speed": snappedf(speed, 0.001), "combo": combo_names.size()})
	_clip_trick("land", {"fall": fall, "air_t": _air_t})
	_air_from = ""
	if park_mode:
		return
	if _air_t > 0.35:
		var spins := int(round(absf(_air_spin) / PI)) * 180
		var name := "Ollie" if spins == 0 else "%d" % spins
		_trick(name + (" (%.1fs air)" % _air_t), int(_air_t * 100) + spins / 2)

func _try_grind() -> void:
	if park_mode and (_flip_t > 0.0 or Vector2(velocity.x, velocity.z).length() < GRIND_MIN_SPEED):
		return
	var near := route.nearest(global_position, ["rail", "ledge"], GRIND_SNAP_H if park_mode else 0.65, -0.35, 0.55)
	if near.is_empty():
		return
	var e: Dictionary = near["edge"]
	var dir: Vector3 = near["dir"]
	var hv := Vector3(velocity.x, 0, velocity.z)
	var flat_dir := Vector3(dir.x, 0, dir.z)
	if flat_dir.length() < 0.1 or hv.length() < 1.0:
		return
	var align := hv.normalized().dot(flat_dir.normalized())
	if absf(align) < (GRIND_SNAP_COS if park_mode else 0.5):
		return
	# Catch the rail relative to its own grade. A rider travelling uphill
	# at rail speed may be rising at more than 2 m/s in world space.
	var rail_vy := hv.dot(flat_dir) * dir.y / flat_dir.length_squared()
	if velocity.y - rail_vy > 2.0:
		return
	var sgn := 1.0 if align > 0.0 else -1.0
	var along := velocity.dot(dir * sgn)
	if along < MIN_GRIND_SPEED:
		return
	var len: float = e["a"].distance_to(e["b"])
	grinding = {"a": e["a"], "b": e["b"], "dir": dir * sgn, "s": near["t"] * len if sgn > 0 else (1.0 - near["t"]) * len,
		"len": len, "kind": e["kind"], "dist": 0.0, "sgn": sgn}
	speed = along
	heading = atan2(dir.x * sgn, dir.z * sgn)
	sparks.emitting = true
	if park_mode:
		_grind_t = 0.0
		grind_bal = rng.randf_range(-0.12, 0.12)
		combo_t = COMBO_WINDOW
	_skate_ev("grind_start", {"kind": e["kind"], "len": snappedf(len, 0.001), "speed": snappedf(speed, 0.001)})
	_clip_trick("grind_50" if e["kind"] == "rail" else "grind_5050_ledge", {"speed": speed})

func _grind_tick(delta: float) -> void:
	var g := grinding
	var dir: Vector3 = g["dir"]
	speed = maxf(0.0, speed - (gravity * dir.y + 0.35) * delta)
	var step := minf(speed * delta, float(g["len"]) - float(g["s"]))
	g["s"] += step
	g["dist"] += step
	var start: Vector3 = g["a"] if g["sgn"] > 0 else g["b"]
	global_position = start + dir * g["s"] + Vector3(0, 0.02, 0)
	velocity = dir * speed
	_pose_board(dir, Vector3.UP.slide(dir).normalized(), false)
	model.skate_pose(delta, 0.45, sin(float(g["dist"])) * 0.4, 0.0)
	var inp := Vector2.ZERO if frozen else Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if trick_mold.active_trick != "grind_5050":
		trick_mold.start_trick("grind_5050")
	HuskySkateRig.apply_articulation(board, husky_skate.deck_lean, husky_skate.truck_yaw, husky_skate.wheel_spin, husky_skate.preset_name)
	_update_hero_rig(delta, true, inp)
	_wheel_rays()
	if park_mode:
		# balance meter: the lean runs away from centre (faster after 1.5 s); counter with left / right
		_grind_t += delta
		var rate := 0.5 if _grind_t < 1.5 else 1.0
		var lean := 1.0 if grind_bal >= 0.0 else -1.0
		grind_bal += (lean * rate + rng.randf_range(-0.3, 0.3)) * delta + inp.x * 2.2 * delta
		board.rotation = Vector3(0, heading, grind_bal * 0.45)
		if absf(grind_bal) >= 1.0:
			bail("Lost your balance on the rail", "balance")
			return
	if not frozen and Input.is_action_just_pressed("jump"):
		_leave_grind(Vector3(0, ollie_v(speed), 0), "pop")      # was a flat 4.6 m/s (~1.1 m); now the same grounded pop as an ollie
	elif g["s"] >= g["len"] or speed < MIN_GRIND_SPEED:
		_leave_grind(Vector3(0, 1.2, 0), "end")
	elif absf(inp.x) > 0.85:
		_leave_grind(Vector3(-inp.x * 2.0 * cos(heading), 1.5, inp.x * 2.0 * sin(heading)), "steer_off")

func _leave_grind(pop: Vector3, why := "end") -> void:
	var g := grinding
	var name := "50-50 grind" if g["kind"] == "rail" else "5-0 ledge grind"
	_trick("%s %.1fm" % [name, g["dist"]], int(g["dist"] * 20))
	if park_mode:
		_air_tricks.clear()
		_combo_add(name, 50 + int(g["dist"] * 20))
		_last_surf_pitch = 0.0
	var dir: Vector3 = g["dir"]
	velocity = dir * speed + pop
	_takeoff_y = global_position.y
	_air_t = 0.0
	_air_spin = 0.0
	_air_from = "grind"
	_airborne = true
	_end_grind(why)
	if why == "pop":
		_skate_ev("pop", {"from": "grind", "vy": snappedf(pop.y, 0.001), "speed": snappedf(speed, 0.001)})
		_clip_trick("ollie", {"speed": speed, "vy": pop.y, "from": "grind"})
	_grind_cd = 0.35
	_was_floor = false

func _end_grind(why := "end") -> void:
	if not grinding.is_empty():
		_skate_ev("grind_end", {"kind": grinding["kind"], "dist": snappedf(float(grinding["dist"]), 0.001), "why": why})
	grinding = {}
	if sparks:
		sparks.emitting = false

# ---------------- bail ----------------
func bail(why: String, cause := "") -> void:
	if cause == "" or not cause in BAIL_CAUSES:
		var w := why.to_lower()
		cause = "wall" if (w.contains("wall") or w.contains("curb")) else ("drop" if w.contains("drop") else ("sideways" if w.contains("sideways") else "forced"))
	_end_grind("bail")
	_set_manual(false, "bail")
	_airborne = false
	lip = {}
	_lip_cd = 0.6
	_bail_flips = 1 if speed > 6.0 else 0
	_bail_roll = rng.randf_range(-1.0, 1.0)
	_bail_heading = heading
	_flip_t = 0.0
	flip_roll = 0.0
	_grab_t = 0.0
	_air_tricks.clear()
	var lost_combo: int = combo_names.size()
	if park_mode and not combo_names.is_empty():
		combo_names.clear()
		combo_pts = 0
	_skate_ev("bail", {"cause": cause, "why": why, "speed": snappedf(speed, 0.001), "combo": lost_combo})
	if skate_clips:
		skate_clips.stop()
	var d := heading_dir()
	_spawn_loose(global_position + Vector3(0, 0.4, 0), d * speed * 0.8 + Vector3(0, 2.5, 0), Vector3(randf_range(-6, 6), randf_range(-4, 4), randf_range(-8, 8)))
	velocity = d * speed * 0.55 + Vector3(0, 1.5, 0)
	bail_t = 1.8
	model.clear_skate_pose()
	model.rotation = Vector3(0, heading, 0)
	_trick("BAIL! " + why + ("" if park_mode else "  ([E] grab your board)"), 0)

func _bail_tick(delta: float) -> void:
	bail_t -= delta
	if not is_on_floor():
		velocity.y -= gravity * delta
	var hv := Vector2(velocity.x, velocity.z)
	hv = hv.move_toward(Vector2.ZERO, 7.0 * delta)
	velocity.x = hv.x
	velocity.z = hv.y
	move_and_slide()
	var u := clampf(1.0 - bail_t / 1.8, 0.0, 1.0)
	# ragdoll-lite (procedural, no assets): launch + tumble (flips scale with speed), impact bounce, lie, push up, stand
	var tumble := PI * 0.5 + TAU * _bail_flips
	if u < 0.3:
		var k := u / 0.3
		model.rotation.x = tumble * k
		model.rotation.z = _bail_roll * 0.6 * sin(k * PI)
		model.position.y = 0.45 * sin(k * PI)
	elif u < 0.42:
		var k2 := (u - 0.3) / 0.12
		model.rotation.x = PI * 0.5
		model.rotation.z = _bail_roll * 0.15 * (1.0 - k2)
		model.position.y = 0.12 * sin(k2 * PI)          # bounce on impact
	elif u < 0.75:
		model.rotation.x = PI * 0.5
		model.rotation.z = 0.0
		model.position.y = 0.15 + 0.01 * sin(u * 40.0)  # lying there, breathing
	else:
		var k3 := (u - 0.75) / 0.25
		model.rotation.x = lerpf(PI * 0.5, 0.0, k3 * k3 * (3.0 - 2.0 * k3))
		model.position.y = 0.0
	model.animate(delta, 0.0)
	if bail_t <= 0.0:
		model.rotation = Vector3(0, _bail_heading, 0)
		model.position.y = 0.0
		speed = 0.0
		if park_mode and board_state == "ground":
			# back on the board (loose board snaps back under you)
			pick_up_board()
			board_action()
			_trick("Back on the board", 0)

func _water_check(delta: float) -> void:
	_safe_t -= delta
	if is_on_floor() and _safe_t <= 0.0 and global_position.y > -0.2 and not climbing:
		_safe_pos = global_position
		_safe_t = 1.0
	if global_position.y < (-6.0 if park_mode else -1.2):      # the skatepark's bowl is a 2 m pit, not the harbor
		_end_grind("water")
		if board_state == "ride":
			_attach_board("carry")
		global_position = _safe_pos + Vector3(0, 0.3, 0)
		velocity = Vector3.ZERO
		speed = 0.0
		_trick("Splash! The harbor is cold. Back on dry land.", 0)

## Sit down at an exact spot (physics off while seated, so furniture can't shove him).
func sit_at(pos: Vector3, face: float) -> void:
	if board_state == "ride":
		board_action()
	seated = true
	global_position = pos
	model.rotation.y = face
	collision_layer = 0
	collision_mask = 0

func stand_up(pos: Vector3) -> void:
	seated = false
	model.sitting = false
	collision_layer = 1
	collision_mask = 1 | Vehicle.LAYER     # Dec 11: world + traffic cars
	global_position = pos
	_safe_pos = pos

func facing() -> Vector3:
	if board_state == "ride":
		return heading_dir()
	return Vector3(sin(model.rotation.y), 0, cos(model.rotation.y))

# ---------------- Dec 9 skate hooks: grounded pop, telemetry, events, baked-clip bridge ----------------
## Vertical take-off speed for an ollie (or a pop out of a grind) at a given roll speed.
static func ollie_v(roll_speed: float) -> float:
	return OLLIE + OLLIE_SPEED * roll_speed

## Predicted apex height (m) for a pop at roll_speed (continuous physics; the 60 Hz sim lands ~2 cm lower).
func ollie_apex(roll_speed: float) -> float:
	var v := ollie_v(roll_speed)
	return v * v / (2.0 * gravity)

func _set_manual(on: bool, why := "") -> void:
	if on == manual:
		return
	manual = on
	if on:
		manual_t = 0.0
		_skate_ev("manual_start", {"speed": snappedf(speed, 0.001)})
		_clip_trick("manual", {"speed": speed})
	else:
		_skate_ev("manual_end", {"t": snappedf(manual_t, 0.001), "why": why})

func _skate_ev(kind: String, info := {}) -> void:
	_skate_seq += 1
	var e := info.duplicate()
	e["seq"] = _skate_seq
	e["kind"] = kind
	e["t_ms"] = int(SimTime.ms)
	var p := global_position
	e["pos"] = [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)]
	skate_events.append(e)
	if skate_events.size() > 64:
		skate_events.pop_front()
	if log_skate:
		print("SKATE_EV ", JSON.stringify(e))
	skate_event.emit(kind, e)

## Hand a named trick to the baked-clip player (no-op until skate_clips.json + clips exist).
func _clip_trick(name: String, params: Dictionary) -> void:
	if skate_clips and model and model.has_method("play_trick"):
		model.play_trick(name, params)

func travel_dir() -> Vector3:
	return Vector3(sin(husky_skate.travel_heading), 0, cos(husky_skate.travel_heading))

## API: force the powerslide on/off (tests, tricks). husky_skate.clear_powerslide_override() returns to input control.
func set_powerslide(active: bool) -> void:
	husky_skate.set_powerslide(active)

## Grounded powerslide: brake (S) + carve above POWERSLIDE_MIN_SPEED, the API, or a very fast sharp carve.
## No new keybind: S, A/D, Shift, Space, Ctrl and every protected key keep their current roles.
func _powerslide_ground(delta: float, inp: Vector2) -> void:
	var brake := inp.y > 0.3
	var active := husky_skate.wants_powerslide(brake, inp.x, speed, true, manual)
	if not _slide_travel and not active:
		husky_skate.travel_heading = heading
		husky_skate.powerslide_angle = 0.0
		return
	var res := husky_skate.step_powerslide(delta, active, heading, speed, inp.x)
	if active:
		# yaw the board into the slide: heading = travel heading + slide angle
		heading = wrapf(husky_skate.travel_heading + float(res["angle"]), -PI, PI)
		speed = float(res["speed"])
	_slide_travel = active or absf(husky_skate.powerslide_angle) > 0.0
	if not _slide_travel:
		husky_skate.travel_heading = heading
	if bool(res["started"]):
		_skate_ev("powerslide", {"speed": snappedf(speed, 0.001), "side": husky_skate.slide_side, "grip": HuskySkatePhysics.POWERSLIDE_GRIP})
	elif bool(res["ended"]):
		_skate_ev("powerslide_end", {"speed": snappedf(speed, 0.001), "angle": snappedf(husky_skate.powerslide_angle, 0.001)})

## 4 downward wheel rays + bushing spring-damper, then feed compression & per-wheel spin to the rig.
func _update_wheel_contact(delta: float, airborne: bool) -> void:
	if not is_inside_tree() or board == null or board_state != "ride":
		return
	var bt := board.global_transform
	var frame := Transform3D(bt.basis, global_position)
	husky_skate.probe_wheels(get_world_3d().direct_space_state, frame, [get_rid()], delta, airborne)
	husky_skate.advance_wheel_spins(delta, speed, airborne)
	if not airborne:
		husky_skate.probe_air_slope(get_world_3d().direct_space_state, global_position, heading, velocity, [get_rid()], delta, false)
	var spins: Array = husky_skate.wheel_spin_each.duplicate()
	# all 4 wheels down: keep the shared spin (identical look to before on flat ground)
	if husky_skate.grounded_wheels == 4:
		for i in range(4):
			spins[i] = husky_skate.wheel_spin
			husky_skate.wheel_spin_each[i] = husky_skate.wheel_spin
	HuskySkateRig.apply_wheel_contact(board, husky_skate.wheel_compression, spins)

## Four wheel ray casts (board space -> world). Off the board every wheel reports grounded=false, pos=null.
func _wheel_rays() -> void:
	wheels.clear()
	if board_state != "ride" or not is_inside_tree():
		for id in WHEELS:
			wheels.append({"id": id, "grounded": false, "pos": null, "n": null})
		return
	var space := get_world_3d().direct_space_state
	var bt := board.global_transform
	for id in WHEELS:
		var c: Vector3 = bt * (WHEELS[id] as Vector3)
		var q := PhysicsRayQueryParameters3D.create(c + Vector3(0, 0.3, 0), c + Vector3(0, -0.45, 0), 1)
		q.exclude = [get_rid()]
		var hit := space.intersect_ray(q)
		var bottom := c - bt.basis.y * WHEEL_R
		var w := {"id": id, "grounded": false, "pos": _r3(bottom), "n": null}
		if not hit.is_empty():
			var gap: float = (bottom - (hit["position"] as Vector3)).dot(hit["normal"])
			w["grounded"] = gap < 0.08 and gap > -0.12
			w["n"] = _r3(hit["normal"])
			w["ground_y"] = snappedf((hit["position"] as Vector3).y, 0.001)
		wheels.append(w)

static func _r3(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]

## Skate telemetry for the skate suite (spec 4.5). Safe to call any time, on or off the board.
func skate_snapshot() -> Dictionary:
	if wheels.size() != 4 or board_state != "ride":
		_wheel_rays()
	var st := "bail" if bail_t > 0.0 else ("grind" if not grinding.is_empty() else ("manual" if manual else board_state))
	if board_state == "ride" and st == "ride" and not is_on_floor():
		st = "air"
	var hv := Vector2(velocity.x, velocity.z)
	var fn := get_floor_normal() if is_on_floor() else Vector3.ZERO
	return {
		"pos": _r3(global_position), "vel": _r3(velocity),
		"speed": snappedf(speed if board_state == "ride" else hv.length(), 0.001),
		"heading": snappedf(heading, 0.0001), "state": st, "board": board_state,
		"surface": surface if board_state == "ride" else _surface_below(),
		"floor_normal": _r3(fn), "wheels": wheels.duplicate(true),
		"grinding": {} if grinding.is_empty() else {"kind": grinding["kind"], "dist": snappedf(float(grinding["dist"]), 0.001), "len": snappedf(float(grinding["len"]), 0.001)},
		"manual": manual, "manual_t": snappedf(manual_t, 0.001) if manual else 0.0,
		"air_t": snappedf(_air_t, 0.001) if st == "air" else 0.0, "takeoff_y": snappedf(_takeoff_y, 0.001),
		"trick_text": trick_text if trick_timer > 0.0 else "",
		"clip": skate_clips.current() if skate_clips else "",
		"deck_lean": snappedf(husky_skate.deck_lean, 0.0001),
		"truck_yaw": snappedf(husky_skate.truck_yaw, 0.0001),
		"truck_preset": husky_skate.preset_name,
		"trick_mold_preset": trick_mold.get_preset(),
		"pose_phase": husky_skate.pose_phase,
		"contact": husky_skate.contact_snapshot(),
		"physics_engine": str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT")),
	}


# ---------------- Dec 12 skatepark (park_mode) ----------------
func set_park_mode(on: bool, seed_ := 1212) -> void:
	park_mode = on
	rng.seed = seed_
	combo_names.clear()
	combo_pts = 0
	combo_t = 0.0
	score_total = 0
	_air_tricks.clear()
	_flip_t = 0.0
	flip_roll = 0.0
	trick_mold.reset()
	_land_shock = 0.0
	if on:
		_ensure_hero_rig()
	else:
		floor_max_angle = deg_to_rad(50.0)
	_sync_hero_visibility()

## Unit vector along the floor in the heading direction (the way the board actually rolls).
func _surface_tangent(n: Vector3) -> Vector3:
	var d0 := heading_dir()
	var t := d0 - n * d0.dot(n)
	return t.normalized() if t.length() > 0.01 else d0

## Nose pitch of the surface under the board, along the heading (what a clean landing should match).
func _surface_pitch_below() -> float:
	if not is_inside_tree():
		return 0.0
	var space := get_world_3d().direct_space_state
	var ray_to := global_position + Vector3(0, -8.0, 0)
	if _air_from == "lip":
		ray_to = global_position + heading_dir() * 3.0 + Vector3(0, -4.5, 0)      # dropping in: read the transition ahead / below, not the flat under it
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.3, 0), ray_to, 1)
	q.exclude = [get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return 0.0
	var nrm: Vector3 = hit["normal"]
	if nrm.y < 0.0:
		nrm = -nrm
	return asin(clampf(_surface_tangent(nrm).y, -1.0, 1.0))

func _street_air_tricks(delta: float, inp: Vector2) -> void:
	if _flip_t > 0.0:
		_flip_t -= delta
		flip_roll = _flip_dir * TAU * (1.0 - clampf(_flip_t / FLIP_TIME, 0.0, 1.0))
		if _flip_t <= 0.0:
			_flip_t = 0.0
			flip_roll = 0.0
			_trick(_flip_name, 150)
			_skate_ev("trick", {"name": _flip_name, "street": true})
	elif not frozen and Input.is_action_just_pressed("trick_flip") and _air_t > 0.05:
		_flip_dir = 1.0 if inp.x > 0.3 else -1.0
		_flip_name = "Heelflip" if inp.x > 0.3 else "Kickflip"
		_flip_t = FLIP_TIME
		trick_mold.start_trick("heelflip" if _flip_name == "Heelflip" else "kickflip", FLIP_TIME)
		_skate_ev("trick_start", {"name": _flip_name, "street": true})
	if not frozen and Input.is_action_pressed("grab"):
		_grab_t += delta
		trick_mold.set_overlay("indy_grab", {"legs": 0.25, "torso": 0.9, "arms": 1.0, "head": 0.85})
	elif _grab_t > 0.0:
		if _grab_t > 0.2:
			_trick("Indy Grab", 80)
			_skate_ev("trick", {"name": "Indy Grab", "street": true})
		_grab_t = 0.0
		trick_mold.clear_overlay()

func _park_air(delta: float, inp: Vector2) -> void:
	if _air_t < delta * 1.5:
		_air_tricks.clear()
		_flip_t = 0.0
		flip_roll = 0.0
		_grab_t = 0.0
		_pitch_off = 0.0
		air_pitch = _last_surf_pitch
	if not frozen and Input.is_action_just_pressed("jump"):
		_jump_buf = 0.12
	_jump_buf = maxf(_jump_buf - delta, 0.0)
	# the rider eases the board toward the surface below; forward / back tilts it off
	if absf(inp.y) > 0.3:
		_pitch_off = clampf(_pitch_off + inp.y * 2.2 * delta, -1.4, 1.4)
	else:
		_pitch_off = move_toward(_pitch_off, 0.0, 1.0 * delta)
	air_pitch = move_toward(air_pitch, _surface_pitch_below() + _pitch_off, 4.0 * delta)
	# flip tricks (Z): left = kickflip, right = heelflip
	if _flip_t > 0.0:
		_flip_t -= delta
		flip_roll = _flip_dir * TAU * (1.0 - clampf(_flip_t / FLIP_TIME, 0.0, 1.0))
		if _flip_t <= 0.0:
			_flip_t = 0.0
			flip_roll = 0.0
			_air_tricks.append([_flip_name, 200 if _flip_name == "Kickflip" else 220])
			_skate_ev("trick", {"name": _flip_name})
	elif not frozen and Input.is_action_just_pressed("trick_flip") and _air_t > 0.05:
		_flip_dir = 1.0 if inp.x > 0.3 else -1.0
		_flip_name = "Heelflip" if inp.x > 0.3 else "Kickflip"
		_flip_t = FLIP_TIME
		trick_mold.start_trick("heelflip" if _flip_name == "Heelflip" else "kickflip", FLIP_TIME)
		_skate_ev("trick_start", {"name": _flip_name})
	# grab (X): hold for points, release before landing
	if not frozen and Input.is_action_pressed("grab"):
		_grab_t += delta
		trick_mold.set_overlay("indy_grab", {"legs": 0.25, "torso": 0.9, "arms": 1.0, "head": 0.85})
	elif _grab_t > 0.0:
		if _grab_t > 0.25:
			_air_tricks.append(["Indy Grab", 60 + int(_grab_t * 100.0)])
			_skate_ev("trick", {"name": "Indy Grab"})
		_grab_t = 0.0
		trick_mold.clear_overlay()

## Landing check (park): finished the flip, and nose pitch within LAND_TOL_DEG of the surface. [] = clean.
func _park_land_check() -> Array:
	if _flip_t > 0.0:
		return ["unfinished_trick", "Landed mid-flip"]
	var surf := asin(clampf(_surface_tangent(get_floor_normal()).y, -1.0, 1.0))
	var err := absf(rad_to_deg(air_pitch - surf))
	if err > LAND_TOL_DEG:
		return ["landing", "Bad landing (board %d deg off the ground)" % int(err)]
	return []

func _park_land_score() -> void:
	if _grab_t > 0.25:
		_air_tricks.append(["Indy Grab", 60 + int(_grab_t * 100.0)])
	_grab_t = 0.0
	var spins := int(round(absf(_air_spin) / PI)) * 180
	if spins > 0:
		_air_tricks.append(["%d" % spins, spins / 2])
	if _air_tricks.is_empty() and _air_t > 0.35:
		_air_tricks.append(["Ollie", int(_air_t * 100.0)])
	for t in _air_tricks:
		_combo_add(str(t[0]), int(t[1]))
	_air_tricks.clear()
	combo_t = COMBO_WINDOW
	if _jump_buf > 0.0:
		_buf_fire = true
		_jump_buf = 0.0

## Revert: tap Ctrl within 150 ms of landing on a transition: pivot 180, keep the speed, the combo keeps going.
func _do_revert() -> void:
	_set_manual(false, "revert")
	heading = wrapf(heading + PI, -PI, PI)
	speed *= 0.92
	_manual_lock = 0.4
	trick_mold.start_trick("revert")
	_skate_ev("revert", {"why": "landing", "speed": snappedf(speed, 0.001)})
	_combo_add("Revert", 40)

## The balance meter that is live right now: [label, value -1..1] or [] (HUD).
func active_balance() -> Array:
	if not grinding.is_empty():
		return ["GRIND", grind_bal]
	if not lip.is_empty():
		return ["LIP", lip_bal]
	if manual and park_mode:
		return ["MANUAL", manual_bal]
	return []

## Lip stall (X near the coping): hold on the lip, balance up/down, drop in on release / Space; hold limit 1.5 s.
func _try_lip() -> bool:
	if route == null:
		return false
	var hd := heading_dir()
	var best: Dictionary = {}
	var bd := LIP_REACH
	for e in route.edges:
		if e["kind"] != "lip":
			continue
		var a: Vector3 = e["a"]
		var bb: Vector3 = e["b"]
		var ab := bb - a
		var t := clampf(Vector2(global_position.x - a.x, global_position.z - a.z).dot(Vector2(ab.x, ab.z)) / maxf(Vector2(ab.x, ab.z).length_squared(), 0.0001), 0.0, 1.0)
		var p := a + ab * t
		var dh := Vector2(global_position.x - p.x, global_position.z - p.z).length()
		var dy := p.y - global_position.y
		if dh < bd and dy > -0.4 and dy < 0.5:
			bd = dh
			best = {"edge": e, "pos": p}
	if best.is_empty():
		return false
	var down: Vector3 = best["edge"]["down"]
	if hd.dot(-down) < LIP_ANGLE_COS or velocity.y > LIP_MAX_UP or velocity.y < -0.6:
		return false
	for tr in _air_tricks:
		_combo_add(str(tr[0]), int(tr[1]))
	_air_tricks.clear()
	_grab_t = 0.0
	_flip_t = 0.0
	flip_roll = 0.0
	_airborne = false
	_set_manual(false, "lip")
	lip = {"edge": best["edge"], "pos": best["pos"] + Vector3(0, 0.03, 0) - down * 0.05, "down": down, "t": 0.0}
	lip_bal = rng.randf_range(-0.12, 0.12)
	speed = 0.0
	velocity = Vector3.ZERO
	heading = atan2(-down.x, -down.z)
	global_position = lip["pos"]
	_skate_ev("lip_start", {"speed": 0.0})
	return true

func _lip_tick(delta: float) -> void:
	lip["t"] += delta
	var t: float = lip["t"]
	var inp := Vector2.ZERO if frozen else Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var rate := 0.5 if t < 0.8 else 1.0
	var lean := 1.0 if lip_bal >= 0.0 else -1.0
	lip_bal += (lean * rate + rng.randf_range(-0.25, 0.25)) * delta + inp.y * 2.2 * delta
	global_position = lip["pos"]
	velocity = Vector3.ZERO
	if not combo_names.is_empty():
		combo_t = COMBO_WINDOW
	var rb := Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, -0.35 - lip_bal * 0.3)
	board.basis = rb
	model.basis = rb * Basis(Vector3.UP, PI / 2)
	model.position.y = 0.12
	model.skate_pose(delta, 0.55, lip_bal * 0.6, 0.0)
	if park_mode:
		if trick_mold.active_trick != "lip_stall":
			trick_mold.start_trick("lip_stall")
		_update_hero_rig(delta, true, inp)
	_wheel_rays()
	if absf(lip_bal) >= 1.0:
		bail("Lost the stall", "balance")
		return
	if t > LIP_HOLD_MAX:
		bail("Held the stall too long", "lip_overhold")
		return
	if frozen or not Input.is_action_pressed("grab") or Input.is_action_just_pressed("jump"):
		_end_lip()

func _end_lip() -> void:
	var down: Vector3 = lip["down"]
	var t: float = lip["t"]
	_combo_add("Lip stall", 100 + int(t * 120.0))
	_skate_ev("lip_end", {"t": snappedf(t, 0.001), "bal": snappedf(lip_bal, 0.001)})
	heading = atan2(down.x, down.z)               # drop in: face back down the transition
	global_position += down * 0.3
	velocity = down * 2.5 + Vector3(0, -0.5, 0)
	speed = 2.5
	lip = {}
	_lip_cd = 0.8
	_airborne = true
	_takeoff_y = global_position.y
	_air_t = 0.0
	_air_spin = 0.0
	_air_from = "lip"
	_last_surf_pitch = -1.0
	_grind_cd = 0.4
	move_and_slide()        # refresh is_on_floor(): the stall pinned the rider, a stale "on floor" would land him at once

func _combo_add(tname: String, pts: int) -> void:
	combo_names.append(tname)
	combo_pts += pts
	combo_t = COMBO_WINDOW
	var mult := maxi(combo_names.size(), 1)
	_trick(" + ".join(combo_names) + "  x%d" % mult, 0)
	trick_text += "  %d" % (combo_pts * mult)

## Banks the combo once the board has rolled COMBO_WINDOW s without another trick.
func _park_tick(delta: float, on_floor: bool) -> void:
	_manual_lock = maxf(_manual_lock - delta, 0.0)
	if Input.is_action_just_pressed("manual") and not frozen:
		_manual_pre = REVERT_WINDOW
	else:
		_manual_pre = maxf(_manual_pre - delta, 0.0)
	if _revert_window > 0.0:
		_revert_window -= delta
		if on_floor and _manual_pre > 0.0:
			_revert_window = 0.0
			_do_revert()
	if combo_names.is_empty():
		return
	if not on_floor or not grinding.is_empty() or manual or get_floor_normal().y < 0.9:
		combo_t = COMBO_WINDOW        # air, grind, manual or riding a transition keeps the combo going
		return
	combo_t -= delta
	if combo_t <= 0.0:
		var total := combo_pts * maxi(combo_names.size(), 1)
		score_total += total
		_skate_ev("combo_bank", {"names": combo_names.duplicate(), "points": total, "score": score_total})
		_trick("COMBO %d  (score %d)" % [total, score_total], 0)
		combo_names.clear()
		combo_pts = 0

## Board + rider follow the surface (on the ground) or the air pitch / flip roll (in the air).
func _park_visuals(on_floor: bool) -> void:
	var rb: Basis
	var rm: Basis          # the rider leans into a transition (55 %) instead of standing square on a wall
	if on_floor:
		var up := get_floor_normal()
		var fwd := _surface_tangent(up)
		rb = Basis(up.cross(fwd).normalized(), up, fwd)
		var upm := Vector3.UP.lerp(up, 0.55).normalized()
		var fwm := (fwd - upm * fwd.dot(upm)).normalized()
		rm = Basis(upm.cross(fwm).normalized(), upm, fwm)
	else:
		rb = Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, -air_pitch)
		if husky_skate.air_slope_found and absf(husky_skate.air_slope_roll) > 0.001:
			rb = rb * Basis(Vector3.BACK, husky_skate.air_slope_roll)
		rm = rb
	board.basis = rb * Basis(Vector3(0, 0, 1), flip_roll) * (Basis(Vector3.RIGHT, -0.28) if manual else Basis.IDENTITY)
	model.basis = rm * Basis(Vector3.UP, PI / 2)
