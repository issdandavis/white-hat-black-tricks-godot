## WKHeightmap — loads terrain/valley_heightmap.r16 + heightmap_meta.json (Graphy 2 World Graphics Kit, ours).
## World axes: metres, +x east, +z south, +y up. Town pad is y = 0.
class_name WKHeightmap
extends RefCounted

const KIT := "res://world_kit"

var width := 0
var height := 0
var min_x := 0.0
var max_x := 0.0
var min_z := 0.0
var max_z := 0.0
var spacing := 2.0
var min_y := 0.0
var max_y := 0.0
var heights := PackedFloat32Array()
var meta := {}

static func load_default() -> WKHeightmap:
	var hm := WKHeightmap.new()
	hm.load_from(KIT + "/terrain/valley_heightmap.r16", KIT + "/terrain/heightmap_meta.json")
	return hm

func load_from(r16_path: String, meta_path: String) -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string(meta_path))
	width = int(meta.width); height = int(meta.height)
	min_x = meta.min_x; max_x = meta.max_x; min_z = meta.min_z; max_z = meta.max_z
	spacing = meta.spacing_m; min_y = meta.min_elevation_m; max_y = meta.max_elevation_m
	var raw := FileAccess.get_file_as_bytes(r16_path)
	var n := width * height
	heights.resize(n)
	var k := (max_y - min_y) / 65535.0
	for i in n:
		heights[i] = min_y + raw.decode_u16(i * 2) * k

func height_at(x: float, z: float) -> float:
	var fx := clampf((x - min_x) / spacing, 0.0, width - 1.001)
	var fz := clampf((z - min_z) / spacing, 0.0, height - 1.001)
	var ix := int(fx); var iz := int(fz); var tx := fx - ix; var tz := fz - iz
	var i := iz * width + ix
	var a := lerpf(heights[i], heights[i + 1], tx)
	var b := lerpf(heights[i + width], heights[i + width + 1], tx)
	return lerpf(a, b, tz)

func normal_at(x: float, z: float) -> Vector3:
	var e := spacing
	var dx := height_at(x + e, z) - height_at(x - e, z)
	var dz := height_at(x, z + e) - height_at(x, z - e)
	return Vector3(-dx, 2.0 * e, -dz).normalized()

func uv_at(x: float, z: float) -> Vector2:
	return Vector2((x - min_x) / spacing + 0.5, (z - min_z) / spacing + 0.5) / Vector2(width, height)

## Collision: HeightMapShape3D at uniform scale = spacing (heights pre-divided), centred on the world bounds.
func make_collision_body() -> StaticBody3D:
	var shape := HeightMapShape3D.new()
	shape.map_width = width
	shape.map_depth = height
	var data := PackedFloat32Array(); data.resize(heights.size())
	for i in heights.size():
		data[i] = heights[i] / spacing
	shape.map_data = data
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.scale = Vector3.ONE * spacing
	var body := StaticBody3D.new()
	body.name = "TerrainCollision"
	body.position = Vector3((min_x + max_x) * 0.5, 0.0, (min_z + max_z) * 0.5)
	body.add_child(cs)
	return body
