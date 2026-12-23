# Drives skin_wrinkle.gdshader from the skeleton: measures each finger joint's flexion
# (twist about the bone's local X axis relative to rest, + = toward the palm) and writes
# 30 slot values into a 32x1 float texture bound to the shader uniform 'joint_flex'.
# Attach to the character root (or any node above the Skeleton3D and the body MeshInstance3D).
extends Node

@export var skeleton_path: NodePath
@export var body_mesh_path: NodePath
@export var skin_surface: int = 0

const FINGERS := ["thumb", "index", "middle", "ring", "pinky"]
var skeleton: Skeleton3D
var mesh: MeshInstance3D
var img: Image
var tex: ImageTexture
var slots: Array = []   # [{slot, bone_idx, rest_x}]
var shader_mat: ShaderMaterial

static func twist_x(q: Quaternion) -> float:
	# swing-twist decomposition about X
	var t := atan2(q.x, q.w) * 2.0
	if t > PI: t -= TAU
	if t < -PI: t += TAU
	return t

func rel(bi: int) -> Quaternion:
	return skeleton.get_bone_rest(bi).basis.get_rotation_quaternion().inverse() * skeleton.get_bone_pose_rotation(bi)

func _ready() -> void:
	skeleton = get_node(skeleton_path)
	mesh = get_node(body_mesh_path)
	var slot := 0
	for s in ["l", "r"]:
		for f in FINGERS:
			for j in [1, 2, 3]:
				slot += 1
				var bi := skeleton.find_bone("%s_0%d_%s" % [f, j, s])
				if bi >= 0:
					slots.append({"slot": slot, "bone": bi})
	img = Image.create(32, 1, false, Image.FORMAT_RF)
	tex = ImageTexture.create_from_image(img)
	var base := mesh.get_active_material(skin_surface)
	shader_mat = ShaderMaterial.new()
	shader_mat.shader = load("res://skin_wrinkle.gdshader")
	if base is BaseMaterial3D and base.albedo_texture:
		shader_mat.set_shader_parameter("albedo_tex", base.albedo_texture)
	shader_mat.set_shader_parameter("joint_flex", tex)
	mesh.set_surface_override_material(skin_surface, shader_mat)

func _process(_dt: float) -> void:
	for s in slots:
		var q: Quaternion = rel(s.bone)
		img.set_pixel(s.slot, 0, Color(twist_x(q), 0, 0))
	tex.update(img)

func get_flex_degrees() -> Dictionary:
	var out := {}
	for s in slots:
		out[skeleton.get_bone_name(s.bone)] = rad_to_deg(twist_x(rel(s.bone)))
	return out
