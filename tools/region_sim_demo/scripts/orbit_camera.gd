extends Camera3D
## Simple orbit camera: right-drag to orbit, wheel to zoom, WASD to pan. Starts high over the harbor.

@export var target := Vector3(0, 0, 400)
@export var distance := 5200.0
@export var yaw := -0.35
@export var pitch := 0.85
var _drag := false


func _ready() -> void:
	_apply()


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_RIGHT:
			_drag = e.pressed
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
			distance = maxf(300.0, distance * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
			distance = minf(15000.0, distance * 1.1)
		_apply()
	elif e is InputEventMouseMotion and _drag:
		yaw -= e.relative.x * 0.005
		pitch = clampf(pitch + e.relative.y * 0.005, 0.15, 1.45)
		_apply()


func _process(dt: float) -> void:
	var v := Vector3.ZERO
	if Input.is_physical_key_pressed(KEY_W): v.z -= 1
	if Input.is_physical_key_pressed(KEY_S): v.z += 1
	if Input.is_physical_key_pressed(KEY_A): v.x -= 1
	if Input.is_physical_key_pressed(KEY_D): v.x += 1
	if v != Vector3.ZERO:
		target += v.rotated(Vector3.UP, yaw).normalized() * distance * 0.6 * dt
		_apply()


func _apply() -> void:
	var off := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * distance
	global_position = target + off
	look_at(target, Vector3.UP)
