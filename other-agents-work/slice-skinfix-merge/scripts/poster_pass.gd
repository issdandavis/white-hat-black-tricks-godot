class_name PosterPass
extends RefCounted
## v6 (F1 extra): Graphy 2's painted posters/signs (art-work/posters/README.md),
## placed per its "Where it goes" table. Flat quads, light emission 0.15 so the
## text reads at dusk, anisotropic mipmaps, no normal map (grain is baked in).
## The three "quiet" pieces are NOT placed on the street (README rule 1): they're
## for inspect views / desks and wait for that feature.

const DIR := "res://assets/posters/"
static var _mats := {}

static func mat(file: String, crop := Rect2(0, 0, 1, 1)) -> StandardMaterial3D:
	var key := file + str(crop)
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(DIR + file)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.emission_enabled = true
	m.emission_texture = m.albedo_texture
	m.emission_energy_multiplier = 0.15
	m.roughness = 0.8
	m.uv1_scale = Vector3(crop.size.x, crop.size.y, 1)
	m.uv1_offset = Vector3(crop.position.x, crop.position.y, 0)
	_mats[key] = m
	return m

## A poster quad at pos, facing `normal` (the side people look at), size in metres.
static func quad(parent: Node3D, file: String, pos: Vector3, normal: Vector3, size: Vector2, crop := Rect2(0, 0, 1, 1), tilt := 0.0, far := 70.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size
	mi.mesh = q
	mi.material_override = mat(file, crop)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = far
	mi.visibility_range_end_margin = 4.0
	parent.add_child(mi)
	mi.position = pos
	mi.rotation.y = atan2(normal.x, normal.z)
	mi.rotation.x = tilt
	return mi

## Shelter ads (called from TownArt.shelter for every Harbor Transit stop).
static func shelter_ads(h: Node3D) -> void:
	quad(h, "poster_joust_night_1024x1408.png", Vector3(1.25, 1.45, -0.95), Vector3.FORWARD * -1.0, Vector2(0.88, 1.21), Rect2(0, 0, 1, 1), 0.0, 50.0)
	quad(h, "ad_hermes_express_2048x512.png", Vector3(-0.6, 2.15, -0.97), Vector3.BACK, Vector2(2.2, 0.55), Rect2(0, 0, 1, 1), 0.0, 50.0)

## Cafe Row block (the first zone) + the bus.
static func apply(world: WorldBuilder) -> void:
	var refs: Dictionary = world.refs
	var root := Node3D.new()
	root.name = "Posters"
	world.root.add_child(root)
	# Zeus mural on the laundromat's west side wall (6 x 3 m README, fits under the apartment floor)
	quad(root, "mural_zeus_chief_lightning_officer_2048x1024.png", Vector3(-6.13, 1.65, -9.0), Vector3.LEFT, Vector2(5.6, 2.8))
	# Cafe Row bus stop: the two ad panels on the back glass
	var p: Vector3 = refs.get("bus_stop", Vector3(-13, 0, -2.2))
	quad(root, "ad_hermes_express_2048x512.png", p + Vector3(-0.85, 1.95, -0.85), Vector3.BACK, Vector2(1.7, 0.425))
	quad(root, "ad_harbor_transit_2048x512.png", p + Vector3(0.9, 1.95, -0.85), Vector3.BACK, Vector2(1.7, 0.425))
	quad(root, "poster_joust_night_1024x1408.png", p + Vector3(-1.75, 1.35, -0.3), Vector3.RIGHT, Vector2(0.6, 0.83))
	# Cafe sidewalk A-frame chalkboard (front panel, cropped to portrait)
	var ab := Vector3(12.4, 0, -2.4)
	quad(root, "board_cafe_chalkboard_1024x1024.png", ab + Vector3(0, 0.56, 0.215), Vector3.BACK, Vector2(0.62, 0.9), Rect2(0.155, 0.0, 0.69, 1.0), -0.25)
	# Cafe quest board on the inside wall
	quad(root, "board_cafe_quest_board_1024x1024.png", Vector3(10.16, 1.55, -9.8), Vector3.RIGHT, Vector2(1.0, 1.0), Rect2(0, 0, 1, 1), 0.0, 30.0)
	# Rocket Ride sign on a pole outside Pixel Arcade (arcade front faces the street, -Z)
	var pole := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.035
	cm.bottom_radius = 0.035
	cm.height = 1.4
	pole.mesh = cm
	pole.material_override = PersonModel.m(Color(0.3, 0.3, 0.38))
	root.add_child(pole)
	pole.position = Vector3(-12.6, 0.7, 12.7)
	quad(root, "sign_rocket_ride_1024x1024.png", Vector3(-12.6, 1.6, 12.66), Vector3.FORWARD, Vector2(0.6, 0.6))
	quad(root, "sign_rocket_ride_1024x1024.png", Vector3(-12.6, 1.6, 12.74), Vector3.BACK, Vector2(0.6, 0.6))
	# the bus: Harbor Transit side panels
	var bus: Node3D = refs.get("bus")
	if bus:
		quad(bus, "ad_harbor_transit_2048x512.png", Vector3(1.6, 1.3, 1.27), Vector3.BACK, Vector2(2.4, 0.6), Rect2(0, 0, 1, 1), 0.0, 90.0)
		quad(bus, "ad_harbor_transit_2048x512.png", Vector3(1.6, 1.3, -1.27), Vector3.FORWARD, Vector2(2.4, 0.6), Rect2(0, 0, 1, 1), 0.0, 90.0)
