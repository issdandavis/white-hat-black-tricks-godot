## Valley terrain: instances terrain/terrain_valley.glb (8x8 chunks, auto-LOD), applies terrain_splat.gdshader,
## and builds HeightMapShape3D collision from the r16. Graphy 2 World Graphics Kit (ours).
extends Node3D

const KIT := "res://world_kit"
@export var build_collision := true
@export var cast_shadows := true
var heightmap: WKHeightmap
var material: ShaderMaterial

func _ready() -> void:
	if heightmap == null:
		heightmap = WKHeightmap.load_default()
	material = make_material()
	var glb: PackedScene = load(KIT + "/terrain/terrain_valley.glb")
	var inst := glb.instantiate()
	inst.name = "TerrainMesh"
	add_child(inst)
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = material
		(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if build_collision:
		add_child(heightmap.make_collision_body())

static func make_material() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(KIT + "/shaders/terrain_splat.gdshader")
	m.set_shader_parameter("layer_albedo_rough", load(KIT + "/textures/packed/terrain_albedo_rough_array.png"))
	m.set_shader_parameter("layer_normal", load(KIT + "/textures/packed/terrain_normal_array.png"))
	m.set_shader_parameter("masks", load(KIT + "/terrain/terrain_masks.png"))
	m.set_shader_parameter("moisture", load(KIT + "/terrain/terrain_moisture.png"))
	return m
