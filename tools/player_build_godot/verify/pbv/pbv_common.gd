class_name PBVCommon
extends RefCounted
## Shared helpers for the player_build verification scenes (scratch project only; never shipped). MIT, original.

## The game's keyboard/mouse InputMap (godot_slice/scripts/input_config.gd DEFAULTS, read-only copy, Dec 9) so the
## verification exercises the same key collisions Build Mode has to live with.
const GAME_KEYS := {
	"move_forward": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
	"cam_left": [KEY_LEFT], "cam_right": [KEY_RIGHT], "cam_up": [KEY_UP], "cam_down": [KEY_DOWN],
	"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E], "punch": [KEY_F], "board": [KEY_Q],
	"drop_board": [KEY_G], "manual": [KEY_CTRL], "low_cam": [KEY_C], "route_view": [KEY_V], "map": [KEY_M],
	"skip_hour": [KEY_T], "slower": [KEY_BRACKETLEFT], "faster": [KEY_BRACKETRIGHT], "help": [KEY_F1],
	"quality": [KEY_F2], "save": [KEY_F5], "load": [KEY_F9], "new_game": [KEY_F8], "planner": [KEY_J],
	"marker": [KEY_B], "dive_attack": [KEY_F], "dive_heavy_mod": [KEY_SHIFT], "dive_parry": [KEY_C],
	"dive_dodge": [KEY_SPACE], "dive_rise_step": [KEY_R], "dive_logout": [KEY_E]}
const GAME_MOUSE := {"dive_attack": [MOUSE_BUTTON_LEFT], "dive_parry": [MOUSE_BUTTON_RIGHT]}

static func install_game_input() -> void:
	for a in GAME_KEYS:
		if not InputMap.has_action(a):
			InputMap.add_action(a, 0.2)
		InputMap.action_erase_events(a)
		for k in GAME_KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
	for a in GAME_MOUSE:
		for b in GAME_MOUSE[a]:
			var m := InputEventMouseButton.new()
			m.button_index = b
			InputMap.action_add_event(a, m)

## Flat test ground (400 m square, top at y = 0) + sky light.
static func make_stage(root: Node3D, with_env := true) -> void:
	var body := StaticBody3D.new()
	body.name = "Ground"
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(400, 2, 400)
	cs.shape = bs
	cs.position.y = -1.0
	body.add_child(cs)
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400, 400)
	mi.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.36, 0.42, 0.36)
	m.roughness = 0.95
	mi.material_override = m
	body.add_child(mi)
	root.add_child(body)
	if with_env:
		var we := WorldEnvironment.new()
		var env := Environment.new()
		env.background_mode = Environment.BG_SKY
		var sky := Sky.new()
		var sm := ProceduralSkyMaterial.new()
		sm.sky_top_color = Color(0.32, 0.5, 0.72)
		sm.sky_horizon_color = Color(0.85, 0.78, 0.68)
		sky.sky_material = sm
		env.sky = sky
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		env.tonemap_mode = Environment.TONE_MAPPER_AGX
		env.glow_enabled = true
		we.environment = env
		root.add_child(we)
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = Vector3(-38, -35, 0)
		sun.shadow_enabled = true
		sun.light_energy = 1.2
		root.add_child(sun)

## Stand-in player: CharacterBody3D with the game's capsule (r 0.35, h 1.8), floor_max_angle 50°, a camera rig
## 5 m behind / 3 m up looking ~7 m ahead (like player.gd's spring arm). Returns [body, camera].
static func make_player(root: Node3D, at: Vector3, with_model := false) -> Array:
	var p := CharacterBody3D.new()
	p.name = "PlayerStandIn"
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	p.add_child(cs)
	p.floor_max_angle = deg_to_rad(50)
	p.floor_snap_length = 0.4
	if with_model:
		var body := MeshInstance3D.new()
		var cm := CapsuleMesh.new()
		cm.radius = 0.3
		cm.height = 1.75
		body.mesh = cm
		body.position.y = 0.88
		var bm := StandardMaterial3D.new()
		bm.albedo_color = Color(0.17, 0.18, 0.21)
		bm.roughness = 0.9
		body.material_override = bm
		p.add_child(body)
		var head := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.15
		sm.height = 0.3
		head.mesh = sm
		head.position = Vector3(0, 1.62, 0)
		var hm := StandardMaterial3D.new()
		hm.albedo_color = Color(0.55, 0.42, 0.34)
		head.material_override = hm
		p.add_child(head)
	root.add_child(p)
	p.global_position = at
	var cam := Camera3D.new()
	cam.name = "Cam"
	cam.fov = 62.0
	p.add_child(cam)
	cam.position = Vector3(0, 3.0, 5.0)
	cam.look_at(p.global_position + Vector3(0, 0, -7), Vector3.UP)
	cam.current = true
	return [p, cam]

static func key_event(code: Key, pressed: bool, ctrl := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = pressed
	e.ctrl_pressed = ctrl
	return e
