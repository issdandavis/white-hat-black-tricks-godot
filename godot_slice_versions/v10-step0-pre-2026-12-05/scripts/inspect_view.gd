class_name InspectView
extends Node
## v9: pick-up-and-look view for the two quiet objects on Jules's desk (Graphy 2's Dec 5
## inspect glbs, art-work/props/quiet/*_inspect.glb). The plain glbs sit on the desk; [E] swaps
## to a small dark stage with its own key + fill light, and you turn the object by rotating only
## its InspectPivot child (so it spins in place). Framing follows the props README table.
##   A/D or drag: turn · W/S: tilt · scroll or Q/Z: closer/further · F: open/close the book · E/Esc: put it down

const STAGE := Vector3(0, 600, 0)   # above the height fog (fog_height 6), far from any view
const DIR := "res://assets/props/quiet/"
# kind -> [glb, distance m, pitch deg, yaw deg, min distance, caption]
const VIEWS := {
	"bird": ["carved_bird_inspect.glb", 0.25, -18.0, 55.0, 0.15, "A carved bird, a bit chipped. You keep meaning to explain it to yourself."],
	"book": ["notebook_name_log_closed_inspect.glb", 0.50, -40.0, 35.0, 0.28, "A notebook. The label just says \"names\". [F] open it"],
	"book_open": ["notebook_name_log_open_inspect.glb", 0.60, -55.0, 0.0, 0.45, "The Name Log. People, written by name, not as user numbers. [F] close it"],
}
const DESK := {"bird": Vector3(-5.3, 0.84, -12.95), "book": Vector3(-4.0, 0.84, -12.9)}

var main: Node
var desk_props := {}
var active := ""
var stage: Node3D
var cam: Camera3D
var obj: Node3D
var pivot: Node3D
var yaw := 0.0
var pitch := 0.0
var dist := 0.4
var _prev_cam: Camera3D
var _cool := 0.0
var caption: Label

func setup(m: Node) -> InspectView:
	main = m
	var y0 := WorldBuilder.FLOOR_Y
	for k in DESK:
		var f: String = DIR + ("carved_bird.glb" if k == "bird" else "notebook_name_log_closed.glb")
		if not ResourceLoader.exists(f):
			continue
		var n: Node3D = (load(f) as PackedScene).instantiate()
		var p: Vector3 = DESK[k]
		n.position = Vector3(p.x, y0 + p.y, p.z)
		n.rotation_degrees.y = 160.0 if k == "bird" else 12.0   # A5 portrait: 148 x 210 mm footprint
		main.world.root.add_child(n)
		desk_props[k] = n
	return self

func focus(p: Vector3) -> Array:
	if active != "":
		return []
	for k in desk_props:
		var n: Node3D = desk_props[k]
		if Vector2(p.x - n.global_position.x, p.z - n.global_position.z).length() < 1.3 and absf(p.y - n.global_position.y) < 1.6:
			return ["inspect:" + k, "[E] look at the carved bird" if k == "bird" else "[E] pick up the notebook"]
	return []

func interact(key: String) -> void:
	open(key.trim_prefix("inspect:"))

func _build_stage() -> void:
	stage = Node3D.new()
	stage.name = "InspectStage"
	stage.position = STAGE
	main.add_child(stage)
	var back := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(6, 6, 6)
	bm.flip_faces = true
	back.mesh = bm
	var bmat := StandardMaterial3D.new()
	bmat.albedo_color = Color(0.13, 0.13, 0.15)
	bmat.roughness = 1.0
	back.material_override = bmat
	stage.add_child(back)
	var key := OmniLight3D.new()           # warm key, upper left
	key.light_color = Color(1.0, 0.86, 0.7)
	key.light_energy = 1.4
	key.omni_range = 4.0
	key.position = Vector3(-0.8, 0.9, 0.7)
	stage.add_child(key)
	var fill := OmniLight3D.new()          # weak cool fill, behind right
	fill.light_color = Color(0.7, 0.8, 1.0)
	fill.light_energy = 0.35
	fill.omni_range = 4.0
	fill.position = Vector3(0.9, 0.4, -0.8)
	stage.add_child(fill)
	cam = Camera3D.new()
	cam.fov = 30.0
	cam.near = 0.02
	stage.add_child(cam)
	var cl := CanvasLayer.new()
	cl.layer = 12
	stage.add_child(cl)
	caption = Label.new()
	caption.anchor_left = 0.0
	caption.anchor_right = 1.0
	caption.anchor_top = 1.0
	caption.anchor_bottom = 1.0
	caption.offset_top = -86
	caption.offset_bottom = -20
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size", 22)
	caption.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	caption.add_theme_constant_override("outline_size", 6)
	cl.add_child(caption)

func open(kind: String) -> void:
	if not VIEWS.has(kind) or not ResourceLoader.exists(DIR + VIEWS[kind][0]):
		return
	if stage == null:
		_build_stage()
	stage.visible = true
	if obj:
		obj.queue_free()
	var v: Array = VIEWS[kind]
	obj = (load(DIR + v[0]) as PackedScene).instantiate()
	stage.add_child(obj)
	pivot = obj.find_child("InspectPivot", true, false) as Node3D
	if pivot == null:
		pivot = obj
	if active == "":
		_prev_cam = main.get_viewport().get_camera_3d()
		main.beats.mode = "inspect"
		main.player.frozen = true
	active = kind
	dist = v[1]
	pitch = 0.0
	yaw = deg_to_rad(v[3])
	cam.current = true
	caption.text = v[5] + "\nA/D turn · W/S tilt · scroll closer · E put it down"
	_cool = 0.25
	_place(v)

func _place(v: Array) -> void:
	pivot.rotation = Vector3(pitch, yaw, 0)
	var c: Vector3 = pivot.global_position
	var el := deg_to_rad(v[2])
	cam.global_position = c + Vector3(0, -sin(el), cos(el)) * dist
	cam.look_at(c, Vector3.UP)

func close() -> void:
	if active == "":
		return
	active = ""
	if obj:
		obj.queue_free()
		obj = null
	stage.visible = false
	if _prev_cam and is_instance_valid(_prev_cam):
		_prev_cam.current = true
	main.beats.mode = ""
	main.player.frozen = false

## Turn the object (radians); used by input and the smoke test.
func spin(dyaw: float, dpitch := 0.0) -> void:
	yaw += dyaw
	pitch = clampf(pitch + dpitch, -0.45, 0.45)

func _unhandled_input(e: InputEvent) -> void:
	if active == "":
		return
	if e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT):
		spin(e.relative.x * 0.01, e.relative.y * 0.006)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(VIEWS[active][4], dist * 0.92)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(VIEWS[active][1] * 1.3, dist / 0.92)

func _process(delta: float) -> void:
	if active == "":
		return
	_cool -= delta
	var v: Array = VIEWS[active]
	var turn := Input.get_axis("move_left", "move_right")
	var tilt := Input.get_axis("move_forward", "move_back")
	spin(turn * 1.8 * delta, tilt * 0.9 * delta)
	if Input.is_key_pressed(KEY_Q):
		dist = maxf(v[4], dist - 0.3 * delta)
	if Input.is_key_pressed(KEY_Z):
		dist = minf(v[1] * 1.3, dist + 0.3 * delta)
	_place(v)
	if _cool > 0.0:
		return
	if Input.is_key_pressed(KEY_F) and active.begins_with("book"):
		open("book" if active == "book_open" else "book_open")
	elif Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("ui_cancel"):
		close()
