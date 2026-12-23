class_name LanAvatar
extends Node3D
## Dec 10 LAN: a lightweight stand-in for another player in the session (scripts/lan_multiplayer.gd).
## Capsule body + head tinted with the bot colour, a facing nose, and a floating Label3D name tag.
## No collision (teammates never block Jules or the builder). Smoothly follows the replicated transform.

const ANIMS := ["idle", "walk", "run", "jump", "skate", "build"]

var peer_id := 0
var bot_name := ""
var color := Color(0.36, 0.88, 0.9)
var anim := "idle"
var target_pos := Vector3.ZERO
var target_yaw := 0.0
var yaw := 0.0
var _body: MeshInstance3D
var _head: MeshInstance3D
var _nose: MeshInstance3D
var _tag: Label3D
var _mat: StandardMaterial3D
var _t := 0.0
var _placed := false

func setup(id: int, name_s: String, col: Color) -> LanAvatar:
	peer_id = id
	name = "Peer_%d" % id
	process_mode = Node.PROCESS_MODE_ALWAYS
	_mat = StandardMaterial3D.new()
	_mat.albedo_color = col
	_mat.roughness = 0.6
	_body = MeshInstance3D.new()
	_body.name = "Body"
	var cap := CapsuleMesh.new()
	cap.radius = 0.3
	cap.height = 1.5
	_body.mesh = cap
	_body.position.y = 0.75
	_body.material_override = _mat
	add_child(_body)
	_head = MeshInstance3D.new()
	_head.name = "Head"
	var sph := SphereMesh.new()
	sph.radius = 0.17
	sph.height = 0.34
	_head.mesh = sph
	_head.position.y = 1.67
	_head.material_override = _mat
	add_child(_head)
	_nose = MeshInstance3D.new()
	_nose.name = "Facing"
	var bx := BoxMesh.new()
	bx.size = Vector3(0.1, 0.08, 0.22)
	_nose.mesh = bx
	_nose.position = Vector3(0, 1.66, -0.2)   # -Z is forward (player yaw convention)
	var nm := StandardMaterial3D.new()
	nm.albedo_color = Color(0.08, 0.08, 0.1)
	_nose.material_override = nm
	add_child(_nose)
	_tag = Label3D.new()
	_tag.name = "NameTag"
	_tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_tag.no_depth_test = true
	_tag.fixed_size = false
	_tag.pixel_size = 0.004
	_tag.font_size = 48
	_tag.outline_size = 12
	_tag.position.y = 2.15
	add_child(_tag)
	set_meta_info(name_s, col)
	return self

func set_meta_info(name_s: String, col: Color) -> void:
	bot_name = name_s
	color = col
	if _mat:
		_mat.albedo_color = col
	if _tag:
		_tag.text = name_s
		_tag.modulate = col.lightened(0.35)
		_tag.outline_modulate = Color(0.02, 0.03, 0.05, 0.9)

func set_state(pos: Vector3, yaw_r: float, anim_s: String) -> void:
	target_pos = pos
	target_yaw = yaw_r
	anim = anim_s if anim_s in ANIMS else "idle"
	if not _placed:
		_placed = true
		global_position = pos
		yaw = yaw_r
		rotation.y = yaw

func _process(delta: float) -> void:
	if not _placed or not is_inside_tree():
		return
	_t += delta
	var k := clampf(delta * 12.0, 0.0, 1.0)
	global_position = global_position.lerp(target_pos, k)
	if global_position.distance_to(target_pos) > 8.0:   # teleports (bus, reset) snap instead of sliding
		global_position = target_pos
	yaw = lerp_angle(yaw, target_yaw, k)
	rotation.y = yaw
	# cheap pose cues so other players can read what a teammate is doing
	var bob := 0.0
	match anim:
		"walk": bob = sin(_t * 9.0) * 0.03
		"run": bob = sin(_t * 14.0) * 0.06
		"jump": bob = 0.15
	_body.position.y = 0.75 + bob
	_head.position.y = 1.67 + bob
	_body.rotation.x = -0.35 if anim == "skate" else (-0.12 if anim == "run" else 0.0)
	_tag.text = bot_name + ("  [BUILD]" if anim == "build" else "")
