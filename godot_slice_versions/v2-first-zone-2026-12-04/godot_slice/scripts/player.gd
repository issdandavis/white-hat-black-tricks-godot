extends CharacterBody3D
## Jules. Direct third-person control (Sims 2 console style): the stick/WASD
## moves him relative to the camera and he turns to face where he walks.

const WALK := 3.6
const RUN := 6.5
const JUMP := 4.6
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity", 9.8)

var model: PersonModel
var cam_pivot: Node3D
var spring: SpringArm3D
var camera: Camera3D
var yaw := 0.0
var pitch := -0.35
var frozen := false
var seated := false

func _ready() -> void:
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	model = PersonModel.new()
	model.body_color = Color(0.45, 0.25, 0.85)
	model.accent = Color(0.2, 0.95, 1.0)
	model.skin = Color(0.62, 0.42, 0.3)
	model.hair = Color(0.08, 0.06, 0.1)
	model.hat = true
	model.build()
	add_child(model)
	cam_pivot = Node3D.new()
	cam_pivot.top_level = true
	add_child(cam_pivot)
	spring = SpringArm3D.new()
	spring.spring_length = 5.5
	spring.margin = 0.3
	spring.add_excluded_object(get_rid())
	var sph := SphereShape3D.new()
	sph.radius = 0.25
	spring.shape = sph
	cam_pivot.add_child(spring)
	camera = Camera3D.new()
	camera.fov = 62.0
	spring.add_child(camera)
	camera.current = true

func _unhandled_input(event: InputEvent) -> void:
	if frozen:
		return
	if event is InputEventMouseMotion and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)):
		yaw -= event.relative.x * 0.005
		pitch = clampf(pitch - event.relative.y * 0.004, -1.2, 0.25)

func _physics_process(delta: float) -> void:
	var ax := Input.get_axis("cam_left", "cam_right")
	yaw -= ax * 2.2 * delta
	var py := Input.get_axis("cam_down", "cam_up")
	pitch = clampf(pitch + py * 1.5 * delta, -1.2, 0.25)
	if seated:
		velocity = Vector3.ZERO
		model.sitting = true
		model.animate(delta, 0.0)
		cam_pivot.global_position = global_position + Vector3(0, 1.2, 0)
		cam_pivot.rotation = Vector3(pitch, yaw, 0)
		return
	if not is_on_floor():
		velocity.y -= gravity * delta
	var dir := Vector3.ZERO
	if not frozen and not seated:
		var inp := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		dir = (Basis(Vector3.UP, yaw) * Vector3(inp.x, 0, inp.y))
		if dir.length() > 1.0:
			dir = dir.normalized()
		if Input.is_action_just_pressed("jump") and is_on_floor():
			velocity.y = JUMP
	var spd := RUN if Input.is_action_pressed("run") else WALK
	velocity.x = move_toward(velocity.x, dir.x * spd, 30.0 * delta)
	velocity.z = move_toward(velocity.z, dir.z * spd, 30.0 * delta)
	move_and_slide()
	var flat := Vector2(velocity.x, velocity.z)
	if flat.length() > 0.2:
		var target := atan2(velocity.x, velocity.z)
		model.rotation.y = lerp_angle(model.rotation.y, target, 12.0 * delta)
	model.sitting = seated
	model.animate(delta, flat.length())
	cam_pivot.global_position = global_position + Vector3(0, 1.5, 0)
	cam_pivot.rotation = Vector3(pitch, yaw, 0)

## Sit down at an exact spot (physics off while seated, so furniture can't shove him).
func sit_at(pos: Vector3, face: float) -> void:
	seated = true
	global_position = pos
	model.rotation.y = face
	collision_layer = 0
	collision_mask = 0

func stand_up(pos: Vector3) -> void:
	seated = false
	model.sitting = false
	collision_layer = 1
	collision_mask = 1
	global_position = pos

func facing() -> Vector3:
	return Vector3(sin(model.rotation.y), 0, cos(model.rotation.y))
