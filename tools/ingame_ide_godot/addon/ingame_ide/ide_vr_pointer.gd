class_name IdeVrPointer
extends Node3D
## Laser pointer for IDE panels (MIT, original). Points along -Z of its parent (an XRController3D's aim pose).
## trigger = left click (press/drag/release), thumbstick Y = scroll, grip on a panel = grab to move,
## thumbstick X while grabbing = resize. Everything is callable directly so tests can simulate a controller.

signal hovered(screen: Node, uv: Vector2)

var rig: IdeVrRig
var max_length := 4.0
var scroll_deadzone := 0.35
var scroll_repeat_s := 0.12
var hover := {}               # last ray hit ({"hit": false} when none)
var trigger_down := false
var grabbing: IdeWorldScreen = null
var _grab_offset := Transform3D.IDENTITY
var _press_screen: IdeWorldScreen = null
var _stick := Vector2.ZERO
var _scroll_t := 0.0
var _beam: MeshInstance3D
var _dot: MeshInstance3D


func _ready() -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(IdeTheme.TEAL, 0.7)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_beam = MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.0025
	cm.bottom_radius = 0.0025
	cm.height = 1.0
	_beam.mesh = cm
	_beam.material_override = m
	_beam.rotation.x = -PI * 0.5
	add_child(_beam)
	_dot = MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.008
	sm.height = 0.016
	_dot.mesh = sm
	var dm: StandardMaterial3D = m.duplicate()
	dm.albedo_color = IdeTheme.GOLD
	_dot.material_override = dm
	_dot.top_level = true
	add_child(_dot)
	_set_beam(max_length)


func _set_beam(length: float) -> void:
	if _beam:
		_beam.scale = Vector3(1, length, 1)
		_beam.position = Vector3(0, 0, -length * 0.5)


func _physics_process(delta: float) -> void:
	update_pointer()
	if absf(_stick.y) > scroll_deadzone and grabbing == null:
		_scroll_t -= delta
		if _scroll_t <= 0.0:
			scroll(-signf(_stick.y))
			_scroll_t = scroll_repeat_s
	if grabbing and absf(_stick.x) > scroll_deadzone:
		resize(_stick.x * delta * 2.0)


## Cast the laser, move grabbed panels, send hover motion. Returns the hit dictionary.
func update_pointer() -> Dictionary:
	var origin := global_transform.origin
	var dir := -global_transform.basis.z
	if grabbing:
		grabbing.global_transform = global_transform * _grab_offset
	var best := {"hit": false}
	if rig:
		for s in rig.screens():
			var h: Dictionary = s.ray_hit(origin, dir)
			if h.get("hit", false) and h["distance"] <= max_length and (not best["hit"] or h["distance"] < best["distance"]):
				best = h
	var target: IdeWorldScreen = _press_screen if trigger_down and _press_screen else (best.get("screen") as IdeWorldScreen)
	if hover.get("hit", false) and hover["screen"] != best.get("screen") and hover["screen"] != _press_screen:
		(hover["screen"] as IdeWorldScreen).pointer_exit()
	hover = best
	if best["hit"]:
		_set_beam(best["distance"])
		_dot.visible = true
		_dot.global_position = best["point"]
		if target == best["screen"]:
			target.pointer_event(best["uv"], "move")
		hovered.emit(best["screen"], best["uv"])
	else:
		_set_beam(max_length)
		if _dot:
			_dot.visible = false
	return best


func set_trigger(pressed: bool) -> void:
	if pressed == trigger_down:
		return
	update_pointer()
	trigger_down = pressed
	if pressed:
		if hover.get("hit", false):
			_press_screen = hover["screen"]
			_press_screen.pointer_event(hover["uv"], "button", MOUSE_BUTTON_LEFT, true)
	else:
		if _press_screen:
			var uv: Vector2 = hover["uv"] if hover.get("hit", false) and hover["screen"] == _press_screen else Vector2(-1, -1)
			if uv.x < 0:
				_press_screen.pointer_exit()
			else:
				_press_screen.pointer_event(uv, "button", MOUSE_BUTTON_LEFT, false)
		_press_screen = null


## amount > 0 scrolls down, < 0 up (one notch per unit).
func scroll(amount: float) -> void:
	update_pointer()
	if not hover.get("hit", false) or amount == 0.0:
		return
	var btn := MOUSE_BUTTON_WHEEL_DOWN if amount > 0 else MOUSE_BUTTON_WHEEL_UP
	(hover["screen"] as IdeWorldScreen).pointer_event(hover["uv"], "wheel", btn, true, absf(amount))


func set_grip(pressed: bool) -> void:
	update_pointer()
	if pressed and grabbing == null and hover.get("hit", false) and hover["screen"].grabbable:
		grabbing = hover["screen"]
		_grab_offset = global_transform.affine_inverse() * grabbing.global_transform
	elif not pressed:
		grabbing = null


func resize(amount: float) -> void:
	if grabbing:
		grabbing.scale_panel(1.0 + amount)
		_grab_offset = global_transform.affine_inverse() * grabbing.global_transform


func bind_controller(c: XRController3D) -> void:
	c.button_pressed.connect(func(n: String): _on_button(n, true))
	c.button_released.connect(func(n: String): _on_button(n, false))
	c.input_vector2_changed.connect(_on_vector2)


func _on_vector2(n: String, v: Vector2) -> void:
	if n in ["primary", "thumbstick"]:
		_stick = v


func _on_button(n: String, pressed: bool) -> void:
	match n:
		"trigger_click", "trigger":
			set_trigger(pressed)
		"grip_click", "grip":
			set_grip(pressed)
		"by_button", "menu_button":         # off-hand B/Y or menu: show/hide the kneeboard
			if pressed and rig and rig.kneeboard:
				rig.kneeboard.toggle()
