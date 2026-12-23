class_name AptPlayer
extends CharacterBody3D
## Jules, third-person (the game's usual view). Walk with WASD / arrows, look with the mouse
## (hold right mouse button or click to capture), interact with E.

signal interact_pressed

var model: Node3D
var sk: Skeleton3D
var ap: AnimationPlayer
var poser
var cam_pivot: Node3D
var spring: SpringArm3D
var cam_holder: Node3D
var cam_side := 0.35      # shoulder offset actually applied (smoothed)
var shoulder_sign := 1.0  # +1 right shoulder, -1 left shoulder
var cam: Camera3D
var yaw := 0.0
var pitch := -0.18
var seated := false
var busy := false
var control_enabled := true
var speed := 2.1
var current_anim := ""
var right_hand_attach: BoneAttachment3D
var left_hand_attach: BoneAttachment3D
var held_right: Node3D
var held_left: Node3D
var sitting_pose_applied := false
var reach_target = null   # Vector3 or null, skeleton-space? world target for right hand reach
var anim_time := 0.0

const PoserScript := preload("res://scripts/poser.gd")

func setup() -> void:
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.7
	cs.shape = cap
	cs.position = Vector3(0, 0.85, 0)
	add_child(cs)
	model = load("res://assets/characters/jules/jules.glb").instantiate()
	add_child(model)
	# The rig faces -Z in its file? Checked in pose tests: characters face +Z.
	sk = model.find_children("*", "Skeleton3D", true, false)[0]
	ap = model.find_children("*", "AnimationPlayer", true, false)[0]
	poser = PoserScript.new(sk)
	for m in model.find_children("*", "MeshInstance3D", true, false):
		if String(m.name).begins_with("Jules_Backpack") or String(m.name).begins_with("Jules_Strap"):
			m.visible = false
	right_hand_attach = BoneAttachment3D.new()
	right_hand_attach.bone_name = "hand_r"
	sk.add_child(right_hand_attach)
	left_hand_attach = BoneAttachment3D.new()
	left_hand_attach.bone_name = "hand_l"
	sk.add_child(left_hand_attach)
	cam_pivot = Node3D.new()
	cam_pivot.name = "CamPivot"
	add_child(cam_pivot)
	cam_pivot.position = Vector3(0, 1.55, 0)
	spring = SpringArm3D.new()
	spring.spring_length = 2.6
	spring.margin = 0.2
	var sph := SphereShape3D.new()
	sph.radius = 0.15
	spring.shape = sph
	spring.add_excluded_object(get_rid())
	cam_pivot.add_child(spring)
	cam = Camera3D.new()
	cam.fov = 62
	# SpringArm3D moves its DIRECT children onto the hit point every physics frame, which
	# wiped the old shoulder offset and left the camera dead-centre behind the head.
	# So the spring moves a holder, and the camera hangs off the holder with the offset.
	cam_holder = Node3D.new()
	cam_holder.name = "CamHolder"
	spring.add_child(cam_holder)
	cam_holder.add_child(cam)
	cam.position = Vector3(0.35, 0.1, 0)   # over the right shoulder
	_apply_cam()
	play("jules_idle")

func play(a: String) -> void:
	if current_anim == a:
		return
	current_anim = a
	ap.active = true
	ap.play(a)

func _arm_dir() -> Vector3:
	# world direction from the pivot toward the camera (spring extends along its local +Z)
	return (cam_pivot.global_transform.basis * spring.transform.basis * Vector3(0, 0, 1)).normalized()

func _clearance(from: Vector3, to: Vector3) -> float:
	# distance from 'from' to the first wall/furniture along the segment (large if clear)
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.exclude = [get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return from.distance_to(to)
	return from.distance_to(hit.position)

func _update_shoulder() -> void:
	if cam_holder == null or seated:
		return
	var hit_len := spring.get_hit_length()
	var pivot := cam_pivot.global_position
	var back := _arm_dir()
	# sideways axis of the camera rig
	var right := (cam_pivot.global_transform.basis * spring.transform.basis * Vector3(1, 0, 0)).normalized()
	var squeezed := hit_len < 1.1
	var mag := 1.05 if squeezed else 0.38
	if squeezed:
		# pick the shoulder with more room beside the head
		var head := pivot + back * minf(hit_len, 0.3)
		var room_r := _clearance(head, head + right * 1.3)
		var room_l := _clearance(head, head - right * 1.3)
		var want := 1.0 if room_r >= room_l else -1.0
		if absf(room_r - room_l) > 0.15 or shoulder_sign == 0.0:
			shoulder_sign = want
	cam_side = lerpf(cam_side, mag * shoulder_sign, 0.12)
	var off := Vector3(cam_side, 0.1, 0.0)
	# never push the offset camera into a wall: shorten the sideways offset if blocked
	var base := cam_holder.global_position
	var target := cam_holder.to_global(off)
	var d := base.distance_to(target)
	if d > 0.01:
		var c := _clearance(base, target + (target - base).normalized() * 0.2)
		if c < d + 0.2:
			off.x *= clampf((c - 0.2) / d, 0.0, 1.0)
	cam.position = off

func _apply_cam() -> void:
	cam_pivot.rotation = Vector3(0, yaw, 0)
	spring.rotation = Vector3(pitch, 0, 0)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif not event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)):
		yaw -= event.relative.x * 0.004
		pitch = clampf(pitch - event.relative.y * 0.003, -1.1, 0.45)
		_apply_cam()
	if (event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_E) and control_enabled:
		interact_pressed.emit()

func _physics_process(delta: float) -> void:
	_update_shoulder()
	if seated or busy:
		velocity = Vector3.ZERO
		return
	var input := Vector2.ZERO
	if control_enabled:
		input.x = float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
		input.y = float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))
	# scripted verification (--playthrough) drives apt_forward while player control is off
	if Input.is_action_pressed("apt_forward"):
		input.y -= 1.0
	var basis_yaw := Basis(Vector3.UP, yaw)
	var dir := (basis_yaw * Vector3(input.x, 0, input.y))
	dir.y = 0
	if dir.length() > 1.0:
		dir = dir.normalized()
	velocity.x = dir.x * speed
	velocity.z = dir.z * speed
	if not is_on_floor():
		velocity.y -= 9.81 * delta
	else:
		velocity.y = 0
	move_and_slide()
	if dir.length() > 0.05:
		# face movement direction; model faces +Z
		var target_rot := atan2(dir.x, dir.z)
		model.rotation.y = lerp_angle(model.rotation.y, target_rot, 1.0 - exp(-12.0 * delta))
		play("jules_walk")
	else:
		play("jules_idle_relaxed")

func hold_right(node: Node3D, offset := Vector3.ZERO, rot := Vector3.ZERO) -> void:
	clear_right()
	held_right = node
	if node.get_parent() != null:
		node.get_parent().remove_child(node)
	right_hand_attach.add_child(node)
	node.position = offset
	node.rotation_degrees = rot

func clear_right() -> void:
	if held_right:
		held_right.queue_free()
		held_right = null
