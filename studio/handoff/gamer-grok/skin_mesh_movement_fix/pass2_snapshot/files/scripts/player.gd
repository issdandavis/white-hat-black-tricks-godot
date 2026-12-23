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
const BAIL_CAUSES := ["wall", "drop", "sideways", "off_rail", "stairs", "forced"]
# board wheels in board space (make_board_visual): front = +z (heading), left = +x
const WHEELS := {"fl": Vector3(0.09, 0.04, 0.28), "fr": Vector3(-0.09, 0.04, 0.28), "bl": Vector3(0.09, 0.04, -0.28), "br": Vector3(-0.09, 0.04, -0.28)}
const WHEEL_R := 0.035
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
var grinding := {}             # {} or {a, b, dir, s, kind, len}
var _grind_cd := 0.0
var _air_t := 0.0
var _air_spin := 0.0
var _takeoff_y := 0.0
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

# --- Dec 9 skate telemetry (skate_snapshot / skate_event); read-only, never changes feel ---
signal skate_event(kind: String, info: Dictionary)
var skate_events: Array = []   # last 64 events: {seq, t_ms, kind, pos, ...}
var _skate_seq := 0
var wheels: Array = []         # 4 x {id, grounded, pos, n}, refreshed every physics tick while riding
var skate_clips                # SkateClipPlayer (set in _ready when the model has an AnimationPlayer)
var log_skate := false         # tests: print every skate event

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
# --- Dec 11 movement pass (Graphy 2, studio/handoff/gamer-grok/skin_mesh_movement_fix/) ---
var loco_v2 := not ("--old-loco" in OS.get_cmdline_user_args())   # LocoFeel speeds/turns + smooth camera
var foot_speed := 0.0          # v2: ground speed along the facing (m/s)
var _turn_from := 0.0
var _turn_to := 0.0
var _turn_len := 0.0
var _turn_age := 0.0
var _turn_acc := 0.0           # pass 2: clip Root yaw accumulated during a turn-in-place
var _plant_t := 0.0            # pass 2: > 0 while a hard reversal plants into run_stop
var _ahead_s := 0.0            # v2: smoothed camera look-ahead (m)
var _cam_h_s := 1.4            # v2: smoothed pivot height
var log_loco := false          # tests: print one line per physics tick
const CAM_V2 := {              # on-foot follow camera: low, behind-the-back (ref: "Memories of School Days" remake shot)
	"walk": [3.8, 1.38, 58.0, 0.25], "jog": [4.1, 1.4, 61.0, 0.55], "sprint": [4.5, 1.4, 65.0, 0.9], "talk": [3.0, 1.55, 50.0, 0.0]}
const PITCH_V2 := -0.12        # default look pitch (rad): camera ~1.8 m up, horizon a little above centre
var _cam_pos := Vector3.ZERO
var _cam_init := false

# --- parkour ---
var _move_tween: Tween
var climbing := false

func _ready() -> void:
	log_loco = OS.get_environment("LOCO_LOG") != ""
	collision_mask = 1 | Vehicle.LAYER     # Dec 11: Jules bumps into traffic cars (cars sit on their own layer)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	floor_snap_length = 0.4
	if loco_v2:
		# Dec 11: no camera/character judder on 75-165 Hz screens. Physics interpolation is switched on for the
		# player's own subtree only (Jules, his camera); the rest of the game keeps today's behaviour.
		get_tree().physics_interpolation = true
		get_tree().root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
		pitch = PITCH_V2
	floor_max_angle = deg_to_rad(50)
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
	var b := Node3D.new()
	b.name = "Board"
	var deck := MeshInstance3D.new()
	var dm := BoxMesh.new()
	dm.size = Vector3(0.24, 0.035, 0.84)
	deck.mesh = dm
	deck.material_override = PersonModel.m(Color(1.0, 0.3, 0.55))
	deck.position.y = 0.11
	b.add_child(deck)
	var grip := MeshInstance3D.new()
	var gm := BoxMesh.new()
	gm.size = Vector3(0.22, 0.01, 0.8)
	grip.mesh = gm
	grip.material_override = PersonModel.m(Color(0.12, 0.1, 0.18))
	grip.position.y = 0.13
	b.add_child(grip)
	for z in [-0.28, 0.28]:
		for x in [-0.09, 0.09]:
			var w := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.035
			cm.bottom_radius = 0.035
			cm.height = 0.04
			w.mesh = cm
			w.material_override = PersonModel.m(Color(0.2, 0.95, 1.0), 0.6)
			w.rotation.z = PI / 2
			w.position = Vector3(x, 0.04, z)
			b.add_child(w)
	return b

func _attach_board(where: String) -> void:
	if board.get_parent():
		board.get_parent().remove_child(board)
	board_state = where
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

func _unhandled_input(event: InputEvent) -> void:
	if frozen:
		return
	if event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
		yaw -= event.relative.x * 0.005
		pitch = clampf(pitch - event.relative.y * 0.004, -1.2, 0.25)
		_cam_idle = 0.0

var _last_phys_pos := Vector3.INF
func _physics_process(delta: float) -> void:
	if loco_v2:
		# Dec 11: something teleported Jules outside the physics tick (cutscenes, demos, save load, sit/stand):
		# drop the interpolation history so he doesn't smear across the gap for a frame
		if _last_phys_pos != Vector3.INF and global_position.distance_to(_last_phys_pos) > 2.5:
			reset_physics_interpolation()
			_cam_init = false
		_last_phys_pos = global_position
	var ax := Input.get_axis("cam_left", "cam_right")
	var py := Input.get_axis("cam_down", "cam_up")
	if loco_v2:
		var lk := LocoFeel.look_input("cam_left", "cam_right", "cam_down", "cam_up")
		ax = lk.x
		py = lk.y
	yaw -= ax * 2.2 * delta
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
	if not frozen and Input.is_action_just_pressed("drop_board") and board_state == "carry":
		drop_board()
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
	if low_cam:
		h = 0.85
		L = 2.4
		fov = 74.0
	var ahead := 0.0
	if loco_v2 and board_state != "ride" and not low_cam and not seated:
		# Dec 11: 3.8 m / fov 58 low follow at a walk; values ease between gaits instead of stepping
		var hs2 := Vector2(velocity.x, velocity.z).length()
		var key := "talk" if model.talking else ("sprint" if hs2 > JOG + 0.4 else ("jog" if hs2 > WALK + 0.4 else "walk"))
		var cv: Array = CAM_V2[key]
		L = cv[0]; fov = cv[2]
		_cam_h_s = lerpf(_cam_h_s, cv[1], 1.0 - exp(-4.0 * delta))
		h = _cam_h_s
		_ahead_s = lerpf(_ahead_s, cv[3] if hs2 > 0.2 else 0.0, 1.0 - exp(-3.0 * delta))
		ahead = _ahead_s
		# gentle recentre behind Jules while sprinting with the camera untouched (spec §5)
		# only when the stick points roughly camera-forward: recentring under a sideways stick turns the input
		# with the camera and Jules runs in circles
		var mi := LocoFeel.move_input("move_left", "move_right", "move_forward", "move_back")
		if key == "sprint" and _cam_idle > 0.8 and not frozen and mi.y < -0.3 and absf(mi.x) < 0.5 * absf(mi.y):
			yaw = lerp_angle(yaw, model.rotation.y + PI, 1.2 * delta)
	elif board_state != "ride" and not low_cam and not seated:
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
	var want := global_position + Vector3(0, h if not seated else 1.2, 0)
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
	cam_pivot.rotation = Vector3(pitch, yaw, 0)
	# hide Jules when the camera is squeezed inside 0.9 m of the pivot (shown again past 1.1 m)
	var arm := spring.get_hit_length()
	if model.visible and arm < 0.9:
		model.visible = false
	elif not model.visible and arm > 1.1 and not _model_hidden_by_other:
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
	if loco_v2:
		_foot_tick_v2(delta)
		return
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

## Dec 11 movement pass (Graphy 2). Same gaits/clips/one-shots as v10, but:
## - analog stick: radial deadzone 0.18, under half tilt = slower walk (LocoFeel.target_speed)
## - speed lives on the facing (no sideways drift while the body turns = no foot skate), front-loaded accel,
##   planted stop; facing eases toward the input (turn_toward) instead of a constant-rate clamp
## - turn-in-place only for >= 90 deg flicks at rest; yaw is eased by code (no end snap), lock 0.30 s
## - hard reversal (>= 135 deg) while moving: brake, then pivot_180 at a near-stop
func _foot_tick_v2(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta * (FALL_MUL if velocity.y < 0.0 else 1.0)
	_gait_input(delta)
	var inp := Vector2.ZERO
	if not frozen:
		inp = LocoFeel.move_input("move_left", "move_right", "move_forward", "move_back")
		if Input.is_action_just_pressed("jump"):
			if not try_parkour(Vector2(velocity.x, velocity.z).length()) and is_on_floor():
				velocity.y = JUMP
				_air_shot = model.one_shot("jump", 1.0, 0.30, 0.75, false, 0.0, 0.1)
	var dir := Basis(Vector3.UP, yaw) * Vector3(inp.x, 0, inp.y)
	var mag := minf(inp.length(), 1.0)
	if not is_on_floor() and velocity.y < 0.0 and mag > 0.3 and not frozen:
		_try_ledge_grab()
	var want_yaw := atan2(dir.x, dir.z) if mag > 0.05 else model.rotation.y
	var diff := wrapf(want_yaw - model.rotation.y, -PI, PI)
	var spd_t := LocoFeel.target_speed(mag, gait, WALK, JOG, SPRINT * (sprint_mul if gait == "sprint" else 1.0))
	var hs0 := foot_speed
	# --- turn in place (at rest, >= 90 deg flick) ---
	if turn_t > 0.0:
		_turn_age += delta
		var u := clampf(_turn_age / _turn_len, 0.0, 1.0)
		# pass 2: the clip's own Root yaw turns the body (feet stay planted on the clip's steps); the eased code
		# curve only bounds it (+-25 deg) and lands it exactly on the target at the end
		var code := _turn_from + (_turn_to - _turn_from) * (u * u * (3.0 - 2.0 * u))
		_turn_acc += model.root_yaw
		model.rotation.y = code if u >= 1.0 else clampf(_turn_from + _turn_acc, code - 0.44, code + 0.44)
		if u >= 1.0 or (_turn_age >= 0.30 and mag > 0.5 and absf(wrapf(want_yaw - model.rotation.y, -PI, PI)) < 0.6):
			if u < 1.0:
				log_moves.append(["turn_release", int(rad_to_deg(wrapf(_turn_to - model.rotation.y, -PI, PI)))])
			log_moves.append(["turn_done", rad_to_deg(wrapf(model.rotation.y - _turn_from, -PI, PI)), 0.0])
			turn_t = 0.0
			model.stop_shot()
		else:
			spd_t = 0.0 if _turn_age < 0.30 else spd_t * 0.4
	elif mag > 0.5 and hs0 < 0.25 and is_on_floor() and skid_t <= 0.0 and absf(rad_to_deg(diff)) >= 90.0:
		var deg := rad_to_deg(diff)
		var clip := "pivot_180" if absf(deg) > 135.0 else ("turn_l90" if deg > 0.0 else "turn_r90")
		_turn_len = 0.62 if clip == "pivot_180" else 0.45
		var sc := clampf((1.6 if clip == "pivot_180" else 1.2) / _turn_len, 1.5, 3.2)
		if model.one_shot(clip, sc, 0.0, _turn_len * sc, true, deg, 0.1):
			_turn_acc = 0.0
			turn_t = _turn_len
			_turn_age = 0.0
			_turn_from = model.rotation.y
			_turn_to = model.rotation.y + diff
			log_moves.append(["turn", int(deg)])
			spd_t = 0.0
	# --- hard reversal while moving: brake hard; the turn-in-place above takes over at a near-stop ---
	var reversing := turn_t <= 0.0 and mag > 0.5 and hs0 > 1.0 and absf(rad_to_deg(diff)) >= 135.0
	if reversing:
		spd_t = 0.0
		# pass 2 plant: a hard reversal at speed plants into the run_stop clip; its Root travel sets the braking
		# speed so the feet stay planted, then pivot_180 takes over near rest
		if _plant_t <= 0.0 and skid_t <= 0.0 and hs0 > 1.6 and is_on_floor():
			if model.one_shot("run_stop", clampf(hs0 / 4.72 * 1.15, 0.7, 1.4), 0.0, 1.0, true, 0.0, 0.08):
				_plant_t = 0.75
				log_moves.append(["plant", snappedf(hs0, 0.01)])
	if _plant_t > 0.0:
		_plant_t -= delta
		spd_t = 0.0
		if mag < 0.5 or hs0 < 0.3 or _plant_t <= 0.0:
			_plant_t = 0.0
			if model.shot == "run_stop" and skid_t <= 0.0:
				model.stop_shot()
	# --- speed ---
	var accel: float = {"walk": WALK_ACCEL, "jog": JOG_ACCEL, "sprint": SPRINT_ACCEL}[gait]
	if gait == "sprint" and hs0 < JOG:
		accel = JOG_ACCEL
	var decel := 14.0 if (reversing or _plant_t > 0.0) else 11.0
	if skid_t > 0.0:
		skid_t -= delta
		spd_t = 0.0
		decel = SKID_DECEL
		if hs0 < 0.4 or skid_t <= 0.0:
			skid_t = 0.0
			model.stop_shot()
	elif hs0 > 4.5 and mag < 0.1 and is_on_floor():
		model.one_shot("run_stop", 1.3, 0.0, 0.9, true, 0.0, 0.1)
		skid_t = 0.7                           # Peyton §8: keep the comedy skid, cap it at 0.7 s
		decel = SKID_DECEL
		spd_t = 0.0
		log_moves.append(["skid"])
	if not is_on_floor():
		accel *= 0.35
		decel *= 0.35
	var was := foot_speed
	foot_speed = LocoFeel.approach_speed(foot_speed, spd_t, accel, decel, delta)
	if (_plant_t > 0.0 or skid_t > 0.0) and model.shot == "run_stop" and delta > 0.0:
		# braking follows the clip's own Root travel (bounded so it never speeds up or stops in one frame)
		var clip_v := Vector2(model.root_pos.x, model.root_pos.z).length() / delta
		if clip_v > 0.05:
			# skid: the clip sets the pace; plant: never slower to stop than the normal brake (decel 14)
			foot_speed = clampf(clip_v, was - 22.0 * delta, was if skid_t > 0.0 else foot_speed)
	# --- facing: eases toward the input; speed travels along it (no crab-walking while turning) ---
	if turn_t <= 0.0 and mag > 0.05 and not reversing and _plant_t <= 0.0:
		var rate_deg: float = TURN_RATE.get(gait if gait != "walk" or foot_speed < WALK + 0.4 else "jog", 720.0)
		if foot_speed < 0.6:
			rate_deg = 900.0
		model.rotation.y = LocoFeel.turn_toward(model.rotation.y, want_yaw, rate_deg, delta)
	var fwd := Vector3(sin(model.rotation.y), 0, cos(model.rotation.y))
	velocity.x = fwd.x * foot_speed
	velocity.z = fwd.z * foot_speed
	var was_air := not is_on_floor()
	move_and_slide()
	# walls: keep foot_speed honest when sliding along / into something
	var real := Vector2(velocity.x, velocity.z).length()
	if is_on_wall() and real < foot_speed:
		foot_speed = real
	if was_air and is_on_floor() and _air_shot:
		_air_shot = false
		model.one_shot("jump", 1.2, 0.9, 1.3, false, 0.0, 0.05)
	elif _air_shot and model.shot == "" and not is_on_floor():
		model.one_shot("jump", 0.0001, 0.6, 0.75, false, 0.0, 0.0)
		model.hold_shot()
	var moving := foot_speed > 0.2
	if moving and turn_t <= 0.0 and skid_t <= 0.0 and model.shot == "walk_stop":
		model.stop_shot()
	if is_on_floor() and skid_t <= 0.0 and turn_t <= 0.0 and model.shot == "":
		if moving and not _was_moving and mag > 0.5:
			model.one_shot("walk_start", 1.0, 0.9, 1.5, false, 0.0, 0.15)
		elif not moving and _was_moving and hs0 > 0.6 and hs0 < JOG:
			model.one_shot("walk_stop", 1.3, 0.0, 0.65, false, 0.0, 0.15)
	if model.shot == "walk_start" and (not moving or foot_speed > WALK + 0.4):
		model.stop_shot()
	_was_moving = moving
	model.rotation.x = 0.0
	model.position.y = 0.0
	model.sitting = seated
	model.gait_hint = gait
	model.animate(delta, foot_speed)
	if log_loco:
		print("LOCO t=%.3f spd=%.3f tgt=%.2f gait=%s yaw=%.1f shot=%s" % [Time.get_ticks_msec() / 1000.0, foot_speed, spd_t, gait, rad_to_deg(model.rotation.y), model.shot])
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
	if loco_v2:
		_move_tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)   # Dec 11: moves on physics ticks (interpolated)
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
func board_action() -> void:
	match board_state:
		"carry":
			_airborne = false
			heading = model.rotation.y
			speed = clampf(Vector2(velocity.x, velocity.z).length(), 0.0, 7.0)
			_attach_board("ride")
			_trick("Drop in", 0)
		"ride":
			_end_grind("dismount")
			_set_manual(false, "dismount")
			_attach_board("carry")
			model.clear_skate_pose()
			model.rotation.y = heading
			velocity = Vector3(sin(heading), 0, cos(heading)) * minf(speed, SPRINT)
		"ground":
			if loose_board and global_position.distance_to(loose_board.global_position) < 2.2:
				pick_up_board()

func drop_board() -> void:
	_spawn_loose(global_position + facing() * 0.8 + Vector3(0, 0.3, 0), facing() * 0.5, Vector3.ZERO)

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

func _board_tick(delta: float) -> void:
	_push_cd -= delta
	_grind_cd -= delta
	if not grinding.is_empty():
		_grind_tick(delta)
		return
	var inp := Vector2.ZERO if frozen else Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var on_floor := is_on_floor()
	surface = _surface_below() if on_floor else "air"
	if on_floor:
		# Dec 9 fix: this used to test `not _was_floor`, but _was_floor is refreshed right after move_and_slide,
		# so it was already true by the next tick and _land() (drop / sideways bails, trick score) never ran.
		if _airborne:
			_airborne = false
			_land()
			if board_state != "ride":
				return
		var turn := lerpf(2.8, 1.5, clampf(speed / 12.0, 0.0, 1.0))
		heading -= inp.x * turn * delta
		# push (hold forward = keep pushing, Shift = push harder)
		var cap := MAX_PUSH_RUN if Input.is_action_pressed("run") else MAX_PUSH
		if inp.y < -0.3 and _push_cd <= 0.0 and not manual:
			if speed < cap:
				speed = minf(speed + PUSH * (0.6 if surface == "grass" else 1.0), cap)
			_push_cd = 0.55
			_push_t = 0.001
		if inp.y > 0.3:
			speed = maxf(speed - 7.0 * delta, 0.0)
		# friction: smooth on pavement, sticky on grass (like Bully's board)
		var fr: float = SURFACE_FRICTION.get(surface, 0.22)
		if manual:
			fr *= 0.5
		speed = maxf(speed - (fr + 0.008 * speed * speed) * delta, 0.0)
		# hills: roll faster downhill, slower uphill
		var n := get_floor_normal()
		speed += gravity * Vector2(n.x, n.z).dot(Vector2(sin(heading), cos(heading))) * delta
		speed = maxf(speed, 0.0)
		# manual (hold Ctrl / L3)
		var want_manual := not frozen and Input.is_action_pressed("manual") and speed > 1.5
		if want_manual and not manual:
			_set_manual(true)
		elif not want_manual and manual:
			_set_manual(false, "released")
			if manual_t > 0.6:
				_trick("Manual %.1fs" % manual_t, int(manual_t * 40))
		if manual:
			manual_t += delta
			if manual_t > 5.0:
				_set_manual(false, "timeout")
				_trick("Manual %.1fs" % manual_t, int(manual_t * 40))
		if not frozen and Input.is_action_just_pressed("jump"):
			velocity.y = ollie_v(speed)
			_takeoff_y = global_position.y
			_air_t = 0.0
			_air_spin = 0.0
			_air_from = "ground"
			_airborne = true
			_set_manual(false, "ollie")
			_skate_ev("pop", {"from": "ground", "vy": snappedf(velocity.y, 0.001), "speed": snappedf(speed, 0.001)})
			_clip_trick("ollie", {"speed": speed, "vy": velocity.y})
		else:
			velocity.y = -0.5
	else:
		if not _airborne:
			# rolled off an edge (no pop): measure the drop from here, not from the last ollie
			_airborne = true
			_takeoff_y = global_position.y
			_air_t = 0.0
			_air_spin = 0.0
			_air_from = ""
		velocity.y -= gravity * delta
		_air_t += delta
		var spin := inp.x * 4.2 * delta
		heading -= spin
		_air_spin += spin
		if _grind_cd <= 0.0 and route:
			_try_grind()
			if not grinding.is_empty():
				return
	var d := heading_dir()
	var hv := Vector2(velocity.x, velocity.z)
	if on_floor:
		velocity.x = d.x * speed
		velocity.z = d.z * speed
	else:
		# in the air, momentum keeps going where it was going (spins don't steer)
		velocity.x = hv.x
		velocity.z = hv.y
	var hv_before := Vector2(velocity.x, velocity.z)
	move_and_slide()
	_was_floor = is_on_floor()
	# wall checks (Dec 9 retune: impact speed into the wall, not total speed; low seams never bail)
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var nn := c.get_normal()
		if absf(nn.y) < 0.4 and nn.dot(d) < -0.6:
			var impact := -hv_before.dot(Vector2(nn.x, nn.z).normalized())
			var lip := c.get_position().y - global_position.y < WALL_LIP
			if impact > WALL_BAIL_IMPACT and not lip:
				var hit_car := c.get_collider() is Object and (c.get_collider() as Object).has_meta("vehicle")
				bail("Slammed into a car" if hit_car else "Slammed into a wall", "wall")
				return
			speed *= 0.3
	# visuals
	board.rotation = Vector3(-0.28 if manual else 0.0, heading, 0)
	model.rotation.y = heading + PI / 2
	model.position.y = 0.12
	if _push_t > 0.0:
		_push_t += delta * 2.0
		if _push_t >= 1.0:
			_push_t = 0.0
	var crouch := 0.25 + (0.4 if not on_floor else 0.0) + (0.2 if speed > 7.0 else 0.0)
	model.skate_pose(delta, crouch, -inp.x * clampf(speed / 6.0, 0.0, 1.0), _push_t)
	_wheel_rays()

func _land() -> void:
	var fall := _takeoff_y - global_position.y
	var hv := Vector2(velocity.x, velocity.z)
	var mis := 0.0
	if hv.length() > 0.5:
		var vel_heading := atan2(hv.x, hv.y)
		mis = absf(wrapf(heading - vel_heading, -PI, PI))
	var on_stairs := _surface_below() == "stairs"     # reserved tag: no collider sets it yet
	if fall > 4.5:
		bail("Too big a drop", "stairs" if on_stairs else "drop")
		return
	if mis > deg_to_rad(65) and mis < deg_to_rad(125) and hv.length() > 3.0:
		bail("Landed sideways", "off_rail" if _air_from == "grind" else ("stairs" if on_stairs else "sideways"))
		return
	var switch := mis >= deg_to_rad(125)
	if switch:
		heading = wrapf(heading + PI, -PI, PI)     # landed switch: roll away backwards-turned-forwards
	speed = hv.length()
	_skate_ev("land", {"air_t": snappedf(_air_t, 0.001), "fall": snappedf(fall, 0.001), "from": _air_from,
		"spin_deg": int(round(rad_to_deg(absf(_air_spin)))), "switch": switch, "speed": snappedf(speed, 0.001)})
	_clip_trick("land", {"fall": fall, "air_t": _air_t})
	_air_from = ""
	if _air_t > 0.35:
		var spins := int(round(absf(_air_spin) / PI)) * 180
		var name := "Ollie" if spins == 0 else "%d" % spins
		_trick(name + (" (%.1fs air)" % _air_t), int(_air_t * 100) + spins / 2)

func _try_grind() -> void:
	var near := route.nearest(global_position, ["rail", "ledge"], 0.65, -0.35, 0.55)
	if near.is_empty():
		return
	var dy: float = near["dy"]
	if dy < -0.35 or dy > 0.55 or velocity.y > 2.0:
		return
	var e: Dictionary = near["edge"]
	var dir: Vector3 = (e["b"] - e["a"]).normalized()
	var hv := Vector3(velocity.x, 0, velocity.z)
	var flat_dir := Vector3(dir.x, 0, dir.z).normalized()
	if flat_dir.length() < 0.1 or hv.length() < 1.0:
		return
	var align := hv.normalized().dot(flat_dir)
	if absf(align) < 0.5:
		return
	var sgn := 1.0 if align > 0.0 else -1.0
	var len: float = e["a"].distance_to(e["b"])
	grinding = {"a": e["a"], "b": e["b"], "dir": dir * sgn, "s": near["t"] * len if sgn > 0 else (1.0 - near["t"]) * len,
		"len": len, "kind": e["kind"], "dist": 0.0, "sgn": sgn}
	speed = maxf(hv.length(), 3.5)
	heading = atan2(dir.x * sgn, dir.z * sgn)
	sparks.emitting = true
	_skate_ev("grind_start", {"kind": e["kind"], "len": snappedf(len, 0.001), "speed": snappedf(speed, 0.001)})
	_clip_trick("grind_50" if e["kind"] == "rail" else "grind_5050_ledge", {"speed": speed})

func _grind_tick(delta: float) -> void:
	var g := grinding
	var dir: Vector3 = g["dir"]
	speed += -gravity * dir.y * delta - 0.35 * delta
	var step := speed * delta
	g["s"] += step
	g["dist"] += step
	var start: Vector3 = g["a"] if g["sgn"] > 0 else g["b"]
	global_position = start + dir * g["s"] + Vector3(0, 0.02, 0)
	velocity = Vector3.ZERO
	board.rotation = Vector3(0, heading + (0.0 if g["kind"] == "ledge" else PI / 2 * 0.0), 0)
	model.rotation.y = heading + PI / 2
	model.skate_pose(delta, 0.45, sin(Time.get_ticks_msec() / 160.0) * 0.4, 0.0)
	var inp := Vector2.ZERO if frozen else Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	_wheel_rays()
	if not frozen and Input.is_action_just_pressed("jump"):
		_leave_grind(Vector3(0, ollie_v(speed), 0), "pop")      # was a flat 4.6 m/s (~1.1 m); now the same grounded pop as an ollie
	elif g["s"] >= g["len"] or speed < 1.2:
		_leave_grind(Vector3(0, 1.2, 0), "end")
	elif absf(inp.x) > 0.85:
		_leave_grind(Vector3(-inp.x * 2.0 * cos(heading), 1.5, inp.x * 2.0 * sin(heading)), "steer_off")

func _leave_grind(pop: Vector3, why := "end") -> void:
	var g := grinding
	var name := "50-50 grind" if g["kind"] == "rail" else "5-0 ledge grind"
	_trick("%s %.1fm" % [name, g["dist"]], int(g["dist"] * 20))
	var dir: Vector3 = g["dir"]
	velocity = Vector3(dir.x, 0, dir.z).normalized() * speed + pop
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
	_skate_ev("bail", {"cause": cause, "why": why, "speed": snappedf(speed, 0.001)})
	if skate_clips:
		skate_clips.stop()
	var d := heading_dir()
	_spawn_loose(global_position + Vector3(0, 0.4, 0), d * speed * 0.8 + Vector3(0, 2.5, 0), Vector3(randf_range(-6, 6), randf_range(-4, 4), randf_range(-8, 8)))
	velocity = d * speed * 0.55 + Vector3(0, 1.5, 0)
	bail_t = 1.8
	model.clear_skate_pose()
	model.rotation.y = heading
	_trick("BAIL! " + why + "  ([E] grab your board)", 0)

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
	# tumble forward, lie there a beat, get up
	if u < 0.35:
		model.rotation.x = lerpf(0.0, PI * 0.5, u / 0.35)
		model.position.y = 0.2 * sin(u / 0.35 * PI)
	elif u < 0.75:
		model.rotation.x = PI * 0.5
		model.position.y = 0.15
	else:
		model.rotation.x = lerpf(PI * 0.5, 0.0, (u - 0.75) / 0.25)
		model.position.y = 0.0
	model.animate(delta, 0.0)
	if bail_t <= 0.0:
		model.rotation.x = 0.0
		model.position.y = 0.0
		speed = 0.0

func _water_check(delta: float) -> void:
	_safe_t -= delta
	if is_on_floor() and _safe_t <= 0.0 and global_position.y > -0.2 and not climbing:
		_safe_pos = global_position
		_safe_t = 1.0
	if global_position.y < -1.2:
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

## Four wheel ray casts (board space -> world). Off the board every wheel reports grounded=false, pos=null.
func _wheel_rays() -> void:
	wheels.clear()
	if board_state != "ride" or not is_inside_tree():
		for id in WHEELS:
			wheels.append({"id": id, "grounded": false, "pos": null, "n": null})
		return
	var space := get_world_3d().direct_space_state
	var bt := Transform3D(Basis.from_euler(Vector3(-0.28 if manual else 0.0, heading, 0)), global_position)
	for id in WHEELS:
		var c: Vector3 = bt * (WHEELS[id] as Vector3)
		var q := PhysicsRayQueryParameters3D.create(c + Vector3(0, 0.3, 0), c + Vector3(0, -0.45, 0), 1)
		q.exclude = [get_rid()]
		var hit := space.intersect_ray(q)
		var w := {"id": id, "grounded": false, "pos": _r3(c - Vector3(0, WHEEL_R, 0)), "n": null}
		if not hit.is_empty():
			var gap: float = (c.y - WHEEL_R) - (hit["position"] as Vector3).y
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
	}
