## Fly / walk camera for the World Graphics Kit demo (ours).
## Right mouse = look, WASD = move, Q/E = down/up (fly), Shift = fast, F = toggle fly/walk (walk snaps to the ground).
extends Camera3D

@export var fly_speed := 18.0
@export var walk_speed := 4.0
@export var eye_height := 1.7
@export var walking := false
@export var mouse_sens := 0.003
var heightmap: WKHeightmap
var _yaw := 0.0
var _pitch := 0.0

func _ready() -> void:
	_yaw = rotation.y; _pitch = rotation.x
	var w := get_parent()
	while w and not ("heightmap" in w): w = w.get_parent()
	if w: heightmap = w.get("heightmap")

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if e.pressed else Input.MOUSE_MODE_VISIBLE
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw -= e.relative.x * mouse_sens; _pitch = clampf(_pitch - e.relative.y * mouse_sens, -1.5, 1.5)
		rotation = Vector3(_pitch, _yaw, 0)
	elif e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F:
		walking = not walking

func _process(dt: float) -> void:
	var v := Vector3(
		Input.get_axis(&"ui_left", &"ui_right") + float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), 0,
		Input.get_axis(&"ui_up", &"ui_down") + float(Input.is_key_pressed(KEY_S)) - float(Input.is_key_pressed(KEY_W)))
	var up := float(Input.is_key_pressed(KEY_E)) - float(Input.is_key_pressed(KEY_Q))
	var spd := (walk_speed if walking else fly_speed) * (4.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	var b := Basis(Vector3.UP, _yaw)
	if walking:
		position += b * v.normalized() * spd * dt
		if heightmap: position.y = heightmap.height_at(position.x, position.z) + eye_height
	else:
		position += (global_transform.basis * v.normalized() + Vector3.UP * up) * spd * dt
		if heightmap: position.y = maxf(position.y, heightmap.height_at(position.x, position.z) + 0.5)
