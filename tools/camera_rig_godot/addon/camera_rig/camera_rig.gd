class_name CameraRig
extends Node3D
## Smooth third/first-person camera rig for Godot 4.7 (MIT, original). One node, no scene file needed:
##   var rig := CameraRig.new(); add_child(rig); rig.attach(player)          # player: any Node3D
## Modes: "ots" (over-the-shoulder, shoulder swap), "first_person" (optional visible body), "climb" (pull back,
## frame upward), "aim" (zoom + sway + breath-hold; works from OTS or first person), "framing" (dialogue / sit /
## cutscene hooks). Every rig value (arm length, height, shoulder offset, FOV, pitch bias) follows a critically damped
## spring, so any mode change, at any moment, blends without pops or overshoot. Collision: SpringArm3D sphere cast;
## pull-in is instant, easing back out is smooth.
##
## Locomotion contract (works with or without Graphy 2's locomotion; see studio/handoff/gamer-grok/camera_rig/note.md):
##   The rig reads, in priority order: 1) the last set_locomotion_hint(dict) (valid for hint_ttl s),
##   2) target.get_camera_hint() -> Dictionary, 3) target.velocity (CharacterBody3D). Hint keys (all optional):
##   speed (m/s, horizontal), velocity (Vector3), gait ("idle"|"walk"|"jog"|"sprint"), crouch (bool),
##   climbing (bool), wall_normal (Vector3), climb_focus (Vector3, next hold), stamina (0..1, HUD only),
##   grounded (bool), talking (bool), alert (0..1: authority nearby -> arm +0.6 m, fov +4; off with reduced motion),
##   move_input (Vector2, stick; y < 0 = forward) + facing_yaw (rad, body facing): loco_v2's conditional sprint recentre.
##   Movement code should steer with rig.get_move_basis() (camera yaw only) so "forward" is where the camera looks.
## Body visibility: calls target.set_camera_body_visible(visible: bool, first_person: bool) when it exists, else
## toggles `body_node.visible` when body_node is set.

signal mode_changed(old_mode: String, new_mode: String)
signal transition_finished(mode: String)
signal shoulder_changed(side: int)
signal aim_changed(aiming: bool)
signal breath_changed(holding: bool, air: float)
signal body_visibility_changed(visible: bool)
signal occlusion_changed(occluded: bool, arm_length: float)
signal framing_changed(active: bool, kind: String)

const CAMERA_ONLY_LAYER := 1 << 4      # godot_slice CameraColliders.LAYER (camera-only walls)

@export var target_path: NodePath
@export var collision_mask: int = 1 | CAMERA_ONLY_LAYER
@export var probe_radius := 0.22
@export var min_arm := 0.35             ## closest the camera may be squeezed in third person
@export var input_enabled := true       ## false = ignore all player input (menus, Build Mode, photo mode)
@export var use_builtin_input := true   ## read mouse motion + cam_* actions itself (false = host feeds add_look_*)
@export var external_look := false      ## host owns yaw/pitch and calls set_look() every frame (minimal wiring)
@export var allow_rmb_drag_look := false  ## look while RMB held with a free cursor (godot_slice habit; RMB is aim here)
@export var auto_climb := true          ## enter/leave climb mode from the locomotion hint
@export var update_in_physics := true   ## tick in _physics_process (matches CharacterBody3D); false = _process
@export var aim_magnification := 2.0    ## 1.0 = no zoom; scopes 4-8
@export var hint_ttl := 0.25
@export var stride := 0.75              ## metres per footfall (head-bob)
@export var body_node: Node3D

var settings := CamRigSettings.new()
var target: Node3D
var yaw_node: Node3D
var pitch_node: Node3D
var arm: SpringArm3D
var mount: Node3D                       ## SpringArm child; the camera sits on it (bob / body offsets live here)
var camera: Camera3D

var mode := CamRigModes.OTS
var pov_mode := CamRigModes.OTS         ## last OTS / first-person choice (climb + framing return here)
var yaw := 0.0
var pitch := CamRigModes.REST_PITCH
var aiming := false
var breath := {"air": 1.0, "holding": false, "penalty": 0.0}
var heart := 0.0
var want_breath := false
var climb_normal := Vector3.ZERO
var climb_focus := Vector3.ZERO
var has_climb_focus := false
var framing := {}                       ## {} or {kind, look, cam, fov, halflife}
var hud_stamina := -1.0                 ## < 0 hides the HUD ring
var gait_shape: Dictionary = CamRigModes.GAIT_SHAPE.duplicate(true)   ## OTS {gait: [arm, height]}

# springs: value + velocity per channel
var cur := {"arm": 4.2, "height": 1.55, "shoulder": 0.45, "fov": 65.0, "bias": 0.0, "fwd": 0.0}
var vel := {"arm": 0.0, "height": 0.0, "shoulder": 0.0, "fov": 0.0, "bias": 0.0, "fwd": 0.0}
var goal := {}
var _pivot := Vector3.ZERO
var _pivot_init := false
var _hint := {}
var _hint_age := 99.0
var _look_idle := 9.0
var _stick_held := 0.0
var _bob_phase := 0.0
var _sway_t := 0.0
var _sway := Vector2.ZERO
var _transitioning := false
var _body_visible := true
var _body_fp := false
var _occluded := false
var _last_air := 1.0
var _last_holding := false
var _fy := 0.0                          # framed view yaw / pitch (springs toward the framing goal)
var _fp := 0.0
var _fyv := 0.0
var _fpv := 0.0
var _fw := 0.0                          # 1 = view comes from framing, 0 = from yaw/pitch (blends back on release)
var _rc_off := 0.0                      # camera yaw offset from the last recentre (external_look hosts read it)
var _rc_raw := INF
var _fwv := 0.0
var _release_hl := 0.4
var _clear_side := -1.0
var _len1 := 0.0
var _len2 := 0.0

func _ready() -> void:
	top_level = true
	yaw_node = Node3D.new()
	yaw_node.name = "Yaw"
	add_child(yaw_node)
	pitch_node = Node3D.new()
	pitch_node.name = "Pitch"
	yaw_node.add_child(pitch_node)
	arm = SpringArm3D.new()
	arm.name = "Arm"
	var sph := SphereShape3D.new()
	sph.radius = probe_radius
	arm.shape = sph
	arm.margin = 0.05
	arm.collision_mask = collision_mask
	arm.spring_length = cur["arm"]
	pitch_node.add_child(arm)
	mount = Node3D.new()
	mount.name = "Mount"
	arm.add_child(mount)
	camera = Camera3D.new()
	camera.name = "Camera"
	camera.fov = cur["fov"]
	camera.near = 0.05
	mount.add_child(camera)
	if target == null and not target_path.is_empty():
		attach(get_node(target_path))

## Follow `t`. Excludes its physics body from the camera probe. opts: {yaw, pitch, mode, current (bool)}.
func attach(t: Node3D, opts := {}) -> void:
	target = t
	if arm and t is CollisionObject3D:
		arm.clear_excluded_objects()
		arm.add_excluded_object((t as CollisionObject3D).get_rid())
	if opts.has("yaw"):
		yaw = float(opts["yaw"])
	elif bool(opts.get("behind", false)):
		yaw = t.global_rotation.y           # arm +Z = the target's back: camera behind a model facing -Z
	pitch = float(opts.get("pitch", pitch))
	if opts.has("mode"):
		set_mode(str(opts["mode"]), true)
	if bool(opts.get("current", true)) and camera:
		camera.current = true
	snap()

# ================================================================ public API
## Returns false (and changes nothing) for unknown modes, "aim" (use set_aiming) and "framing" without a frame_* call.
func set_mode(m: String, instant := false) -> bool:
	if not CamRigModes.is_mode(m) or m == CamRigModes.AIM:
		return false
	if m == CamRigModes.FRAMING and framing.is_empty():
		return false
	var old := mode
	mode = m
	if old != m:
		_rc_off = 0.0                       # a mode change drops any recentre offset
	if m in CamRigModes.POV_CYCLE:
		pov_mode = m
	if old != m:
		_transitioning = true
		mode_changed.emit(old, m)
	if instant:
		snap()
	return true

func get_mode() -> String:
	return mode

## Over-the-shoulder <-> first person (the V-style POV key). Ignored while climbing or framed.
func cycle_pov() -> String:
	if mode == CamRigModes.CLIMB or mode == CamRigModes.FRAMING:
		pov_mode = CamRigModes.next_pov(pov_mode)
		return pov_mode
	set_mode(CamRigModes.next_pov(mode))
	return mode

## side: 1 right, -1 left, 0 = flip.
func swap_shoulder(side := 0) -> int:
	var s := side if side != 0 else -settings.shoulder
	if s != settings.shoulder:
		settings.shoulder = s
		shoulder_changed.emit(s)
	return s

func set_aiming(on: bool) -> void:
	if on == aiming:
		return
	aiming = on
	_rc_off = 0.0                           # aiming starts from the player's own look
	_transitioning = true
	if not on:
		want_breath = false
	aim_changed.emit(on)

func set_breath_hold(on: bool) -> void:
	want_breath = on

## Enter climb framing. wall_normal points out of the wall (toward the camera side).
func begin_climb(wall_normal := Vector3.ZERO, focus = null) -> void:
	climb_normal = Vector3(wall_normal.x, 0, wall_normal.z).normalized() if wall_normal.length() > 0.01 else Vector3.ZERO
	set_climb_focus(focus)
	if mode != CamRigModes.CLIMB:
		set_mode(CamRigModes.CLIMB)

func end_climb() -> void:
	climb_normal = Vector3.ZERO
	has_climb_focus = false
	if mode == CamRigModes.CLIMB:
		set_mode(pov_mode)

## The next hold / ledge to keep in frame (null clears).
func set_climb_focus(focus) -> void:
	has_climb_focus = focus is Vector3
	if has_climb_focus:
		climb_focus = focus

## Dialogue two-shot over the player's shoulder toward `speaker`. Keeps the camera on the side it is already on
## (180-degree rule). opts: {distance=1.5, side_offset=0.7, fov=48, halflife=0.45, head=1.6}
func frame_dialogue(speaker: Vector3, opts := {}) -> void:
	var head := float(opts.get("head", 1.6))
	var me := _target_pos() + Vector3.UP * head
	var them := speaker + Vector3.UP * head
	var dir := Vector3(them.x - me.x, 0, them.z - me.z)
	if dir.length() < 0.01:
		dir = -get_move_basis().z
	dir = dir.normalized()
	var right := dir.cross(Vector3.UP).normalized()
	var cam_now := camera.global_position if camera and camera.is_inside_tree() else me - dir
	var side := 1.0 if (cam_now - me).dot(right) >= 0.0 else -1.0
	var cam := me - dir * float(opts.get("distance", 1.5)) + right * side * float(opts.get("side_offset", 0.7)) + Vector3.UP * 0.12
	_set_framing("dialogue", me.lerp(them, 0.62), cam, float(opts.get("fov", 48.0)), float(opts.get("halflife", 0.45)))

## Seated framing: a little above and behind the seat, looking at the sitter. facing_yaw = which way the seat faces.
func frame_sit(seat_pos: Vector3, facing_yaw: float, opts := {}) -> void:
	var fwd := Vector3(-sin(facing_yaw), 0, -cos(facing_yaw))
	var look := seat_pos + Vector3.UP * 1.05
	var cam := look - fwd * float(opts.get("distance", 3.0)) + Vector3.UP * 0.55 \
		+ fwd.cross(Vector3.UP).normalized() * float(opts.get("side_offset", 0.6)) * settings.shoulder
	_set_framing("sit", look, cam, float(opts.get("fov", 55.0)), float(opts.get("halflife", 0.5)))

## Cutscene hook: put the camera at `cam_pos` looking at `look_at` (blended unless halflife = 0).
func frame_shot(cam_pos: Vector3, look_at_pos: Vector3, fov := 50.0, halflife := 0.4) -> void:
	_set_framing("shot", look_at_pos, cam_pos, fov, halflife)

## Drop-in for godot_slice's scripted shots (main.gd _cam/_pose): orbit `pivot` at yaw/pitch/dist like the old
## cam_pivot + spring did. halflife 0 = cut. fov <= 0 keeps the current FOV.
func pose_orbit(pivot: Vector3, p_yaw: float, p_pitch: float, dist: float, fov := -1.0, halflife := 0.0) -> void:
	var cam := pivot + Basis(Vector3.UP, p_yaw) * Basis(Vector3.RIGHT, p_pitch) * Vector3(0, 0, dist)
	_set_framing("shot", pivot, cam, fov if fov > 0.0 else camera.fov, halflife)

func release_framing() -> void:
	if framing.is_empty():
		return
	var kind := str(framing["kind"])
	_release_hl = maxf(float(framing["halflife"]) * 0.6, 0.12)
	framing = {}
	if not external_look:
		yaw = _fy                           # keep looking where the shot looked; the player steers from here
		pitch = _fp
		_fw = 0.0
	if mode == CamRigModes.FRAMING:
		set_mode(CamRigModes.CLIMB if climb_normal != Vector3.ZERO else pov_mode)
	framing_changed.emit(false, kind)

func is_framed() -> bool:
	return not framing.is_empty()

## Look deltas in radians (positive yaw = turn left, positive pitch = look up).
func add_look(dyaw: float, dpitch: float) -> void:
	if external_look:
		return
	yaw += dyaw
	pitch += dpitch
	if absf(dyaw) + absf(dpitch) > 1e-5:
		_look_idle = 0.0
		_rc_off = 0.0

## Raw mouse counts (InputEventMouseMotion.relative).
func add_look_mouse(rel: Vector2) -> void:
	var s := settings.mouse_sensitivity * _aim_scale()
	var dx := deg_to_rad(CamMath.mouse_degrees(rel.x, s)) * (-1.0 if settings.invert_x else 1.0)
	var dy := deg_to_rad(CamMath.mouse_degrees(rel.y, s)) * (-1.0 if settings.invert_y else 1.0)
	add_look(-dx, -dy)

## Stick vector (x right, y down as Godot reports it), applied over dt with curve + deadzone + edge boost.
func add_look_stick(v: Vector2, dt: float) -> void:
	var c := CamMath.stick_curve(v, settings.pad_deadzone, settings.pad_exponent)
	var r := CamMath.accel_ramp(v.length(), _stick_held, dt, 0.9, 0.25, 0.4, settings.pad_turn_boost if not aiming else 1.0)
	_stick_held = r.y
	var s := settings.pad_sensitivity * _aim_scale()
	var dx := deg_to_rad(c.x * settings.pad_yaw_rate * s * r.x * dt) * (-1.0 if settings.invert_x else 1.0)
	var dy := deg_to_rad(c.y * settings.pad_pitch_rate * s * dt) * (-1.0 if settings.invert_y else 1.0)
	add_look(-dx, -dy)

## External look (external_look = true): the host's own yaw/pitch, radians.
func set_look(new_yaw: float, new_pitch: float) -> void:
	if absf(CamMath.wrap_angle(new_yaw - yaw)) + absf(new_pitch - pitch) > 1e-5:
		_look_idle = 0.0                    # the host steered the camera
		_rc_off = 0.0
	yaw = new_yaw
	pitch = new_pitch

func set_locomotion_hint(h: Dictionary) -> void:
	_hint = h
	_hint_age = 0.0

## Yaw-only basis: basis.z = camera back, -basis.z = forward on the ground. Steer movement with this.
## Yaw the camera actually looks along (host yaw + recentre offset). Steer movement with -basis.z.
func view_yaw() -> float:
	return float(get_state()["view_yaw"])

func get_move_basis() -> Basis:
	var vy := yaw
	if framing.is_empty():
		vy += _rc_off
	if _fw > 0.0:
		vy = vy + CamMath.wrap_angle(_fy - vy) * _fw
	return Basis(Vector3.UP, vy)

## Where a shot goes (camera centre, sway included): {origin, direction}.
func get_aim_ray() -> Dictionary:
	var b := camera.global_transform.basis
	return {"origin": camera.global_position, "direction": (-b.z).normalized()}

func get_sway() -> Vector2:
	return _sway

## Point the CAMERA CENTRE at a world point (accounts for shoulder offset + arm length), e.g. cutscene aim, tests,
## lock-on. Uses the resting (goal) rig shape, so call it after set_aiming()/set_mode().
func look_at_point(p: Vector3) -> void:
	_compute_goal(0.0, _read_hint())        # the resting shape for the CURRENT state (aim may have just turned on)
	var pivot := _target_pos() + Vector3.UP * float(goal.get("height", cur["height"]))
	for i in 4:
		var vyw := yaw + (_rc_off if framing.is_empty() else 0.0)
		var b := Basis(Vector3.UP, vyw) * Basis(Vector3.RIGHT, pitch + float(goal.get("bias", 0.0)))
		var cam := pivot + Basis(Vector3.UP, vyw) * Vector3(float(goal.get("shoulder", 0.0)), 0, 0) + b * Vector3(0, 0, float(goal.get("arm", 0.0)))
		var d := p - cam
		yaw = atan2(-d.x, -d.z)
		pitch = atan2(d.y, Vector2(d.x, d.z).length()) - float(goal.get("bias", 0.0))
	_look_idle = 0.0

## Teleport/cut: every spring jumps to its goal, the pivot jumps to the target.
func snap() -> void:
	if target == null or arm == null:
		return
	_compute_goal(0.0)
	for k in goal:
		cur[k] = goal[k]
		vel[k] = 0.0
	_pivot_init = false
	tick(0.0)
	_transitioning = false
	if is_inside_tree():
		reset_physics_interpolation()       # Graphy 2 turns physics interpolation on for the player subtree

## Everything tests / the agent bridge want in one dictionary.
func get_state() -> Dictionary:
	return {"mode": mode, "pov": pov_mode, "aiming": aiming, "shoulder": settings.shoulder, "yaw": yaw, "pitch": pitch,
		"arm": cur["arm"], "arm_hit": arm.get_hit_length() if arm else 0.0, "height": cur["height"],
		"shoulder_x": cur["shoulder"], "fov": camera.fov if camera else 0.0, "bias": cur["bias"],
		"framed": str(framing.get("kind", "")), "breath_air": breath["air"], "breath_holding": breath["holding"],
		"heart": heart, "sway": [_sway.x, _sway.y], "body_visible": _body_visible, "occluded": _occluded,
		"transitioning": _transitioning, "reduced_motion": settings.reduced_motion,
		"view_yaw": (yaw_node.rotation.y - _sway.x) if yaw_node else yaw, "view_pitch": pitch_node.rotation.x if pitch_node else pitch}

# ================================================================ frame update
func _physics_process(delta: float) -> void:
	if update_in_physics:
		tick(delta)

func _process(delta: float) -> void:
	if not update_in_physics:
		tick(delta)

func _unhandled_input(event: InputEvent) -> void:
	if not input_enabled or not use_builtin_input or target == null:
		return
	if event is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or (allow_rmb_drag_look and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
			add_look_mouse(event.relative)
		return
	if event.is_echo():
		return
	if CamRigInput.has("cam_pov_cycle") and event.is_action_pressed("cam_pov_cycle"):
		cycle_pov()
	elif CamRigInput.has("cam_shoulder_swap") and event.is_action_pressed("cam_shoulder_swap"):
		swap_shoulder()
	elif aiming and event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_RIGHT_STICK:
		swap_shoulder()
	elif CamRigInput.has("cam_aim") and event.is_action_pressed("cam_aim"):
		set_aiming(true if settings.hold_to_aim else not aiming)
	elif CamRigInput.has("cam_aim") and event.is_action_released("cam_aim") and settings.hold_to_aim:
		set_aiming(false)

func _poll_input(dt: float) -> void:
	if not input_enabled or not use_builtin_input:
		return
	if InputMap.has_action("cam_left") and InputMap.has_action("cam_up"):
		var v := Vector2(Input.get_axis("cam_left", "cam_right"), Input.get_axis("cam_up", "cam_down"))
		if v.length() > 0.0:
			add_look_stick(v, dt)
		else:
			_stick_held = 0.0
	if aiming and CamRigInput.has("cam_breath"):
		want_breath = Input.is_action_pressed("cam_breath")

## Advance the rig by dt seconds (called automatically; call it yourself with update_in_physics=false + no _process
## if you drive time manually, e.g. in tests).
func tick(dt: float) -> void:
	if target == null or not is_instance_valid(target) or camera == null:
		return
	_hint_age += dt
	_look_idle += dt
	_poll_input(dt)
	var h := _read_hint()
	_auto_climb(h)
	_hunt_feel(h, dt)
	_compute_goal(dt, h)
	var hl: float = goal["halflife"]
	for k in ["arm", "height", "shoulder", "bias", "fwd"]:
		var r := CamMath.spring(cur[k], vel[k], goal[k], hl, dt)
		cur[k] = r.x
		vel[k] = r.y
	var rf := CamMath.spring(cur["fov"], vel["fov"], goal["fov"], goal["fov_hl"], dt)
	cur["fov"] = rf.x
	vel["fov"] = rf.y
	_follow(h, dt)
	_orient(h, dt)
	_collide(dt)
	_apply(h, dt)
	_events()

# ================================================================ internals
func _target_pos() -> Vector3:
	return target.global_position if target and target.is_inside_tree() else Vector3.ZERO

func _read_hint() -> Dictionary:
	var h := {}
	if _hint_age <= hint_ttl:
		h = _hint
	elif target.has_method("get_camera_hint"):
		h = target.call("get_camera_hint")
	var v := Vector3.ZERO
	if h.has("velocity"):
		v = h["velocity"]
	elif "velocity" in target:
		v = target.get("velocity")
	var out := h.duplicate()
	out["velocity"] = v
	if not out.has("speed"):
		out["speed"] = Vector2(v.x, v.z).length()
	if not out.has("gait"):
		var s: float = out["speed"]
		out["gait"] = "sprint" if s > 4.4 else ("jog" if s > 2.2 else ("walk" if s > 0.2 else "idle"))
	return out

func _auto_climb(h: Dictionary) -> void:
	if not auto_climb or not h.has("climbing"):
		return
	if bool(h["climbing"]):
		if mode != CamRigModes.CLIMB and framing.is_empty():
			begin_climb(h.get("wall_normal", Vector3.ZERO), h.get("climb_focus", null))
		else:
			if h.has("wall_normal"):
				var n: Vector3 = h["wall_normal"]
				climb_normal = Vector3(n.x, 0, n.z).normalized() if n.length() > 0.01 else climb_normal
			if h.has("climb_focus"):
				set_climb_focus(h["climb_focus"])
	elif mode == CamRigModes.CLIMB:
		end_climb()
	if h.has("stamina"):
		hud_stamina = float(h["stamina"])

func _hunt_feel(h: Dictionary, dt: float) -> void:
	var g := str(h.get("gait", "idle"))
	var exertion := 1.0 if g == "sprint" else (0.25 if g == "jog" else 0.0)
	if mode == CamRigModes.CLIMB:
		exertion = maxf(exertion, 0.4)
	heart = CamMath.heart_step(heart, exertion, dt)
	var steady := 1.0
	if aiming:
		steady = CamMath.breath_step(breath, want_breath, heart, dt)
	else:
		CamMath.breath_step(breath, false, heart, dt)
	_sway_t += dt
	_sway = CamMath.sway(_sway_t, heart, steady) * settings.effective_sway() if aiming else Vector2.ZERO

func _aim_scale() -> float:
	if not aiming:
		return 1.0
	var s := settings.aim_sensitivity
	if settings.zoom_scaled_aim:
		s *= CamMath.zoom_sensitivity_scale(_base_fov(), CamMath.fov_for_magnification(_base_fov(), aim_magnification))
	return s

func _base_fov() -> float:
	return settings.fov_first_person if _is_fp() else settings.fov

func _is_fp() -> bool:
	return mode == CamRigModes.FIRST_PERSON and framing.is_empty()

func _compute_goal(_dt: float, h := {}) -> void:
	var p: Dictionary = CamRigModes.get_preset(mode)
	var fp := _is_fp()
	if aiming and not fp and framing.is_empty() and mode != CamRigModes.CLIMB:
		p = CamRigModes.get_preset(CamRigModes.AIM)
	var g := {"arm": float(p["arm"]), "height": float(p["height"]), "shoulder": float(p["shoulder"]) * settings.shoulder,
		"bias": float(p["pitch_bias"]), "fwd": 0.0, "halflife": float(p["halflife"])}
	var fov := _base_fov() + float(p["fov_add"])
	var gait := str(h.get("gait", "idle"))
	if mode == CamRigModes.OTS and not aiming and framing.is_empty():
		var gs: Array = gait_shape.get(gait, [p["arm"], p["height"]])
		g["arm"] = float(gs[0])
		g["height"] = float(gs[1])
		if bool(h.get("talking", false)):
			g["arm"] = 3.0
			g["height"] = 1.55
			fov -= 8.0
		var alert := clampf(float(h.get("alert", 0.0)), 0.0, 1.0) * (0.0 if settings.reduced_motion else 1.0)
		g["arm"] += CamRigModes.ALERT["arm_add"] * alert
		fov += CamRigModes.ALERT["fov_add"] * alert
	if bool(h.get("crouch", false)) and framing.is_empty() and mode != CamRigModes.CLIMB:
		g["arm"] *= CamRigModes.CROUCH["arm_mul"]
		g["height"] += CamRigModes.CROUCH["height_add"] * (0.8 if fp else 1.0)
		fov += CamRigModes.CROUCH["fov_add"]
	if fp and settings.fp_body:
		g["fwd"] = 0.08          # eyes just ahead of the neck: looking down shows your own body
	if aiming and framing.is_empty() and mode != CamRigModes.CLIMB:
		fov = CamMath.fov_for_magnification(_base_fov(), aim_magnification)
	elif framing.is_empty() and mode != CamRigModes.CLIMB:
		var s: float = clampf((float(h.get("speed", 0.0)) - CamRigModes.KICK_FROM) / (CamRigModes.KICK_FULL - CamRigModes.KICK_FROM), 0.0, 1.0)
		fov += CamRigModes.SPRINT_FOV_KICK * settings.effective_fov_kick() * s
	if not framing.is_empty():
		fov = float(framing["fov"])
		g["halflife"] = float(framing["halflife"])
		g["shoulder"] = 0.0
		g["bias"] = 0.0
		g["height"] = 0.0
		g["arm"] = (framing["cam"] as Vector3).distance_to(framing["look"])
	g["fov"] = clampf(fov, 10.0, 120.0)
	# FOV changes slowly unless it's an aim zoom (Nesky: rapidly shifting FOV is a classic sickness trigger)
	g["fov_hl"] = float(g["halflife"]) if (aiming or not framing.is_empty()) else maxf(float(g["halflife"]), 0.28)
	goal = g

func _collide(_dt: float) -> void:
	if not arm.is_inside_tree():
		return
	var director := str(framing.get("kind", "")) == "shot"
	arm.collision_mask = 0 if director else collision_mask     # director shots (frame_shot / pose_orbit) don't get pushed
	# the hit was measured with the length applied one or two physics frames ago, so compare with those
	var hit := arm.get_hit_length()
	var squeezed: bool = not director and _len1 > 0.05 and _len2 > 0.05 and hit < minf(_len1, _len2) - 0.05
	if squeezed:
		cur["arm"] = maxf(hit, min_arm if not _is_fp() else 0.0)
		vel["arm"] = 0.0           # then springs back out smoothly when the obstacle is gone
	var occ: bool = not director and _len1 > 0.05 and hit < float(goal.get("arm", cur["arm"])) - 0.1
	if occ != _occluded:
		_occluded = occ
		occlusion_changed.emit(occ, hit)
	# shoulder clearance: shrink the sideways offset if a wall is right beside the head
	_clear_side = -1.0
	var space := get_world_3d().direct_space_state if is_inside_tree() else null
	if space and _pivot_init and absf(cur["shoulder"]) > 0.02:
		var from := pitch_node.global_position
		var side := pitch_node.global_transform.basis.x * signf(cur["shoulder"])
		var q := PhysicsRayQueryParameters3D.create(from, from + side * (absf(cur["shoulder"]) + 0.3), collision_mask)
		if target is CollisionObject3D:
			q.exclude = [(target as CollisionObject3D).get_rid()]
		var r := space.intersect_ray(q)
		if not r.is_empty():
			_clear_side = from.distance_to(r["position"])
			var c := CamMath.shoulder_clearance(cur["shoulder"], _clear_side, 0.25)
			if absf(c) < absf(cur["shoulder"]):
				cur["shoulder"] = c
				vel["shoulder"] = 0.0

func _follow(h: Dictionary, dt: float) -> void:
	var p: Dictionary = CamRigModes.get_preset(CamRigModes.AIM if aiming and not _is_fp() else mode)
	var want := _target_pos() + Vector3.UP * float(cur["height"])
	if not framing.is_empty():
		want = framing["look"]
	else:
		var v: Vector3 = h.get("velocity", Vector3.ZERO)
		var la := CamMath.look_ahead(Vector2(v.x, v.z), float(p["lead"]), 1.2)
		want += Vector3(la.x, 0, la.y)
		if mode == CamRigModes.CLIMB and has_climb_focus:
			want = want.lerp(climb_focus, 0.35)
	var fhl := float(p["follow_hl"])
	if not _pivot_init or _pivot.distance_to(want) > 6.0 or dt <= 0.0:
		_pivot = want
		_pivot_init = true
	elif not framing.is_empty():
		_pivot = CamMath.damper_v3(_pivot, want, float(framing["halflife"]) * 0.6, dt)
	else:
		var hz := CamMath.damper_v3(_pivot, want, fhl, dt)
		var vy := CamMath.damper(_pivot.y, want.y, fhl * 1.7, dt)
		_pivot = Vector3(hz.x, vy, hz.z)
	global_position = _pivot

## Recentre helpers (climb wall-facing, loco_v2 sprint behind-the-body). The offset lives in _rc_off on top of the
## host/own yaw, so it also works when the host owns yaw (external_look): movement steered with get_move_basis()
## follows the recentred view, like godot_slice's own recentre which writes player.yaw directly.
func _rc_src(own: float) -> float:
	if _rc_raw != own:                  # the player / host steered since the last recentre: hand control back
		_rc_off = 0.0
	return own + _rc_off

func _rc_set(src: float, ny: float) -> void:
	_rc_off = CamMath.wrap_angle(_rc_off + CamMath.wrap_angle(ny - src))
	_rc_raw = yaw

func recenter_offset() -> float:
	return _rc_off

func _orient(_h: Dictionary, dt: float) -> void:
	var p: Dictionary = CamRigModes.get_preset(CamRigModes.AIM if aiming and not _is_fp() else mode)
	if not framing.is_empty():
		var d: Vector3 = (framing["cam"] as Vector3) - (framing["look"] as Vector3)   # pivot -> camera (= +Z of the arm)
		var gy := atan2(d.x, d.z)
		var gp := -asin(clampf(d.normalized().y, -1.0, 1.0))
		var fhl := float(framing["halflife"])
		if dt <= 0.0 or fhl <= 0.0:
			_fy = gy
			_fp = gp
			_fyv = 0.0
			_fpv = 0.0
		else:
			var ry := CamMath.spring_angle(_fy, _fyv, gy, fhl, dt)
			var rp := CamMath.spring(_fp, _fpv, gp, fhl, dt)
			_fy = ry.x
			_fyv = ry.y
			_fp = rp.x
			_fpv = rp.y
		_fw = 1.0
		_fwv = 0.0
		return
	if _fw > 0.0:
		var rw := CamMath.spring(_fw, _fwv, 0.0, _release_hl, dt)
		_fw = rw.x
		_fwv = rw.y
		if _fw < 0.002:
			_fw = 0.0
	if mode == CamRigModes.CLIMB and climb_normal != Vector3.ZERO and settings.effective_recenter() \
			and _look_idle > 0.5:
		var gy := atan2(climb_normal.x, climb_normal.z)
		var src := _rc_src(yaw)
		var ny := gy - CamMath.wrap_angle(gy - src) * pow(2.0, -dt / 0.35) if dt > 0.0 else gy
		_rc_set(src, ny)
	# loco_v2 sprint recentre behind the body: only when the move input points roughly camera-forward (mi.y < -0.3,
	# |mi.x| < 0.5|mi.y|), because recentring under a sideways stick turns the input with the camera
	elif mode == CamRigModes.OTS and not aiming and settings.effective_recenter() and _h.has("move_input") \
			and str(_h.get("gait", "")) == "sprint" and _look_idle > 0.8 and _h.has("facing_yaw"):
		var mi := Vector2(_h["move_input"])
		if mi.y < -0.3 and absf(mi.x) < 0.5 * absf(mi.y):
			var src := _rc_src(yaw)
			var fy := float(_h["facing_yaw"])
			# loco_v2: yaw = lerp_angle(yaw, facing + PI, 1.2 * delta)  <=>  exponential damper, half-life ln2/1.2
			_rc_set(src, fy - CamMath.wrap_angle(fy - src) * pow(2.0, -dt * 1.2 / CamMath.LN2) if dt > 0.0 else src)
	# soft pitch limits: ease back inside after a mode change instead of snapping
	var lo := float(p["pitch_min"])
	var hi := float(p["pitch_max"])
	if pitch < lo or pitch > hi:
		pitch = CamMath.damper(pitch, clampf(pitch, lo, hi), 0.08, dt) if dt > 0.0 else clampf(pitch, lo, hi)
		if pitch < lo - 0.6 or pitch > hi + 0.6:
			pitch = clampf(pitch, lo - 0.6, hi + 0.6)

func _apply(h: Dictionary, dt: float) -> void:
	yaw = fposmod(yaw + PI, TAU) - PI
	var vy := yaw
	var vp := pitch
	if framing.is_empty():
		vy += _rc_off                       # recentre offset
	if _fw > 0.0:
		vy = vy + CamMath.wrap_angle(_fy - vy) * _fw
		vp = lerpf(pitch, _fp, _fw)
	yaw_node.rotation = Vector3(0, vy + _sway.x, 0)
	pitch_node.rotation = Vector3(vp + float(cur["bias"]) + _sway.y, 0, 0)
	arm.position = Vector3(cur["shoulder"], 0, 0)
	arm.spring_length = maxf(float(cur["arm"]), 0.0)
	_len2 = _len1
	_len1 = arm.spring_length
	camera.fov = cur["fov"]
	# head-bob (first person only, scaled by setting; zero when standing still)
	var bob := Vector2.ZERO
	var amt := settings.effective_head_bob()
	var spd := float(h.get("speed", 0.0))
	if _is_fp() and amt > 0.0 and spd > 0.2 and bool(h.get("grounded", true)):
		_bob_phase += spd * dt / stride
		bob = CamMath.head_bob(_bob_phase) * amt * clampf(spd / 3.3, 0.3, 1.2)
	else:
		_bob_phase = 0.0
	camera.position = Vector3(bob.x, bob.y, -float(cur["fwd"]))
	# body visibility
	var want_visible := true
	var fp_now := _is_fp()
	if fp_now:
		want_visible = settings.fp_body
	elif framing.is_empty():
		var hit := arm.get_hit_length() if arm.is_inside_tree() else float(cur["arm"])
		if hit <= 0.001 and _len2 <= 0.0:
			hit = float(cur["arm"])          # the arm hasn't cast yet (first frame)
		hit = minf(hit, float(cur["arm"]))
		want_visible = hit > 1.1 or (_body_visible and hit > 0.9)
	if want_visible != _body_visible or fp_now != _body_fp:
		_body_visible = want_visible
		_body_fp = fp_now
		if target and target.has_method("set_camera_body_visible"):
			target.call("set_camera_body_visible", want_visible, fp_now)
		elif body_node:
			body_node.visible = want_visible
		body_visibility_changed.emit(want_visible)

func _events() -> void:
	if _transitioning:
		var done := true
		for k in ["arm", "height", "shoulder", "fov", "bias"]:
			var tol := 0.25 if k == "fov" else 0.02
			if absf(float(cur[k]) - float(goal[k])) > tol and not (k == "arm" and _occluded):
				done = false
		if done:
			_transitioning = false
			transition_finished.emit("aim" if aiming and not _is_fp() else mode)
	var holding: bool = breath["holding"]
	var air: float = breath["air"]
	if holding != _last_holding or absf(air - _last_air) > 0.05 or (air >= 1.0 and _last_air < 1.0):
		_last_holding = holding
		_last_air = air
		breath_changed.emit(holding, air)

func _set_framing(kind: String, look: Vector3, cam: Vector3, fov: float, halflife: float) -> void:
	if _fw <= 0.0:
		_fy = yaw
		_fp = pitch
	_fyv = 0.0
	_fpv = 0.0
	framing = {"kind": kind, "look": look, "cam": cam, "fov": fov, "halflife": maxf(halflife, 0.0)}
	if mode != CamRigModes.FRAMING:
		var old := mode
		mode = CamRigModes.FRAMING
		_transitioning = true
		mode_changed.emit(old, mode)
	framing_changed.emit(true, kind)
	if halflife <= 0.0:
		snap()
