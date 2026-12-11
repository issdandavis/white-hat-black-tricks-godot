extends CharacterBody3D
## Stand-in walker for the camera_rig demo (MIT, original). NOT the game's locomotion: just enough movement to show
## the camera (1.5 / 3.3 / 5.2 m/s like godot_slice, simple climbing on "climbable" walls). It implements the
## camera_rig locomotion contract: get_camera_hint() + set_camera_body_visible().

const WALK := 1.5
const JOG := 3.3
const SPRINT := 5.2
var rig: CameraRig
var gait := "idle"
var crouch := false
var climbing := false
var wall_normal := Vector3.ZERO
var stamina := 1.0
var scripted := false                  ## verify tour: ignore keys
var scripted_velocity := Vector3.ZERO
var talking := false
var model: Node3D
var head_parts: Array = []
var body_parts: Array = []
var gravity := 9.8

func _ready() -> void:
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	model = Node3D.new()
	add_child(model)
	_part(CapsuleMesh.new(), Color(0.2, 0.21, 0.24), Vector3(0, 1.02, 0), Vector3.ONE, false, {"radius": 0.27, "height": 0.8})  # hoodie
	_part(CapsuleMesh.new(), Color(0.2, 0.21, 0.24), Vector3(-0.31, 1.02, -0.03), Vector3.ONE, false, {"radius": 0.085, "height": 0.62})  # arms
	_part(CapsuleMesh.new(), Color(0.2, 0.21, 0.24), Vector3(0.31, 1.02, -0.03), Vector3.ONE, false, {"radius": 0.085, "height": 0.62})
	_part(CapsuleMesh.new(), Color(0.13, 0.15, 0.22), Vector3(-0.12, 0.42, 0), Vector3.ONE, false, {"radius": 0.1, "height": 0.85})       # legs
	_part(CapsuleMesh.new(), Color(0.13, 0.15, 0.22), Vector3(0.12, 0.42, 0), Vector3.ONE, false, {"radius": 0.1, "height": 0.85})
	_part(BoxMesh.new(), Color(0.16, 0.16, 0.18), Vector3(-0.12, 0.05, -0.05), Vector3.ONE, false, {"size": Vector3(0.14, 0.1, 0.3)})   # shoes
	_part(BoxMesh.new(), Color(0.16, 0.16, 0.18), Vector3(0.12, 0.05, -0.05), Vector3.ONE, false, {"size": Vector3(0.14, 0.1, 0.3)})
	_part(BoxMesh.new(), Color(1.0, 0.42, 0.36), Vector3(0, 1.08, 0.3), Vector3.ONE, false, {"size": Vector3(0.34, 0.4, 0.16)})      # coral backpack
	_part(SphereMesh.new(), Color(0.62, 0.42, 0.3), Vector3(0, 1.62, 0), Vector3.ONE, true, {"radius": 0.15, "height": 0.3})        # head
	_part(CylinderMesh.new(), Color(0.08, 0.08, 0.1), Vector3(0, 1.74, 0), Vector3.ONE, true, {"top_radius": 0.15, "bottom_radius": 0.16, "height": 0.08})  # cap
	_part(BoxMesh.new(), Color(0.08, 0.08, 0.1), Vector3(0, 1.71, -0.14), Vector3.ONE, true, {"size": Vector3(0.22, 0.02, 0.14)})    # brim

func _part(mesh: Mesh, col: Color, pos: Vector3, scl: Vector3, is_head: bool, props: Dictionary) -> void:
	for k in props:
		mesh.set(k, props[k])
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.85
	mi.material_override = m
	mi.position = pos
	mi.scale = scl
	model.add_child(mi)
	(head_parts if is_head else body_parts).append(mi)

## camera_rig contract
func get_camera_hint() -> Dictionary:
	var h := {"velocity": velocity, "gait": gait, "crouch": crouch, "climbing": climbing, "grounded": is_on_floor(),
		"talking": talking}
	if climbing:
		h["wall_normal"] = wall_normal
		h["stamina"] = stamina
		h["climb_focus"] = global_position + Vector3.UP * 2.6
	return h

func set_camera_body_visible(v: bool, first_person: bool) -> void:
	for p in head_parts:
		p.visible = v and not first_person      # first person: never render your own head
	for p in body_parts:
		p.visible = v

func _physics_process(delta: float) -> void:
	if scripted:
		velocity = scripted_velocity
		gait = "sprint" if velocity.length() > 4.4 else ("jog" if velocity.length() > 2.2 else ("walk" if velocity.length() > 0.2 else "idle"))
		if not climbing:
			move_and_slide()
		return
	var inp := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	crouch = Input.is_physical_key_pressed(KEY_CTRL)
	if climbing:
		_climb_tick(inp, delta)
		return
	var run := Input.is_physical_key_pressed(KEY_SHIFT) and not (rig and rig.aiming)
	var top := SPRINT if run and Input.is_physical_key_pressed(KEY_ALT) else (JOG if run else WALK)
	if crouch:
		top = WALK * 0.6
	var dir := Vector3.ZERO
	if inp.length() > 0.1 and rig:
		dir = rig.get_move_basis() * Vector3(inp.x, 0, inp.y)
		dir = dir.normalized()
		model.rotation.y = lerp_angle(model.rotation.y, atan2(dir.x, dir.z) + PI, 10.0 * delta)
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(dir * top, (9.0 if inp.length() > 0.1 else 12.0) * delta)
	velocity = Vector3(hv.x, velocity.y - gravity * delta, hv.z)
	var s := hv.length()
	gait = "sprint" if s > 4.4 else ("jog" if s > 2.2 else ("walk" if s > 0.2 else "idle"))
	stamina = minf(1.0, stamina + 0.3 * delta)
	move_and_slide()
	if inp.y < -0.5 and is_on_wall():
		for i in get_slide_collision_count():
			var c := get_slide_collision(i)
			var col := c.get_collider()
			if col is Node and (col as Node).is_in_group("climbable"):
				start_climb(c.get_normal())
				break

func start_climb(n: Vector3) -> void:
	climbing = true
	wall_normal = Vector3(n.x, 0, n.z).normalized()
	velocity = Vector3.ZERO
	model.rotation.y = atan2(wall_normal.x, wall_normal.z)

func stop_climb() -> void:
	climbing = false

func _climb_tick(inp: Vector2, delta: float) -> void:
	var right := wall_normal.cross(Vector3.UP)
	var mv := (Vector3.UP * -inp.y + right * -inp.x) * 1.1
	velocity = mv
	stamina = maxf(0.0, stamina - (0.08 if mv.length() > 0.1 else 0.02) * delta)
	global_position += mv * delta
	if stamina <= 0.0 or Input.is_physical_key_pressed(KEY_SPACE):
		stop_climb()
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 1.4, global_position + Vector3.UP * 1.4 - wall_normal * 0.8)
	q.exclude = [get_rid()]
	if space.intersect_ray(q).is_empty():
		global_position += Vector3.UP * 0.6 - wall_normal * 0.7    # mantle onto the top
		stop_climb()
