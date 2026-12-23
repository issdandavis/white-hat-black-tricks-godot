class_name PbrLib
extends RefCounted
## Looks pass step 4: real PBR surfaces from CC0 Poly Haven sets (res://assets/materials/pbr/<id>/).
## Each set ships at 512 / 1k (and 2k for the hero sets). Tier rule (LOOKS_PASS_FIRST_DAY §2):
## Low 512, Medium 1K, High 2K for hero sets, 1K for the rest.
## Calibration: albedo tint = target_linear / map_mean_linear (clamped 0.2..2.6) so a set lands on
## the palette hex but keeps its detail.

const DIR := "res://assets/materials/pbr/"
## id -> [mean linear rgb of the diffuse map, hero?]
const SETS := {
	"asphalt_02": [Vector3(0.10508, 0.10342, 0.09141), true],
	"concrete_pavement": [Vector3(0.21425, 0.17644, 0.13465), true],
	"leafy_grass": [Vector3(0.31502, 0.2317, 0.1029), true],
	"white_stucco_02": [Vector3(0.42442, 0.41922, 0.40074), true],
	"red_brick_03": [Vector3(0.15181, 0.09652, 0.08003), true],
	"wood_floor_worn": [Vector3(0.25283, 0.09939, 0.02868), true],
	"grass_path_3": [Vector3(0.17733, 0.14131, 0.07698), true],
	"white_plaster_02": [Vector3(0.27037, 0.24452, 0.19702), false],
	"concrete_floor_worn_001": [Vector3(0.09309, 0.09415, 0.08894), false],
	"rectangular_parquet": [Vector3(0.18755, 0.1074, 0.03342), false],
	"wooden_planks": [Vector3(0.20975, 0.13302, 0.08196), false],
	"roof_tiles_14": [Vector3(0.11487, 0.08372, 0.04728), false],
	"roof_slates_03": [Vector3(0.16825, 0.16166, 0.14222), false],
	"dirty_carpet": [Vector3(0.03709, 0.02954, 0.01905), false],
	"dry_mud_field_001": [Vector3(0.13214, 0.09929, 0.06081), false],
	"withered_grass": [Vector3(0.41875, 0.29743, 0.19572), false],
	"worn_corrugated_iron": [Vector3(0.19184, 0.18656, 0.17983), false],
	"concrete_floor_damaged_01": [Vector3(0.07888, 0.05796, 0.03705), false],
}

static var quality := ""
static var _tex := {}
static var _users: Array = []      # [ShaderMaterial or StandardMaterial3D, id]

static var _enabled := -1
static func enabled() -> bool:
	if _enabled < 0:
		_enabled = 1 if ResourceLoader.exists(DIR + "asphalt_02/asphalt_02_diff_1k.jpg") and not "--no-pbr" in OS.get_cmdline_user_args() else 0
	return _enabled == 1

static func pick_quality() -> String:
	if quality != "":
		return quality
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--quality="):
			quality = a.substr(10)
			return quality
	if OS.has_feature("web") or RenderingServer.get_current_rendering_method() != "forward_plus":
		quality = "low"
		return quality
	var cf := ConfigFile.new()
	quality = "high"
	if cf.load("user://settings.cfg") == OK:
		quality = cf.get_value("graphics", "quality", "high")
	return quality

static func _use_raw_512() -> bool:
	# Software-only cap (A/B 20:10 PT): lavapipe's CPU BC decoder was 1.6–5x at Medium.
	# Uncompressed 512 ImageTextures: cafe 463->268 ms, classroom 985->183 ms (both ~6% *faster*
	# than the BEFORE medium times). Real GPUs keep the imported BC 1K/2K maps. --pbr-bc disables
	# the cap; --pbr-raw-512 forces it; --no-soft-caps (High stills) also disables it.
	if "--pbr-bc" in OS.get_cmdline_user_args():
		return false
	if "--pbr-raw-512" in OS.get_cmdline_user_args():
		return true
	return DayNight.software_gpu()

static func size_tag(id: String) -> String:
	if _use_raw_512():
		return "512"
	var q := pick_quality()
	if q == "low":
		return "512"
	if q == "high" and SETS.has(id) and SETS[id][1]:
		return "2k"
	return "1k"

static func _load_raw(res_path: String) -> Texture2D:
	var path := ProjectSettings.globalize_path(res_path)
	var img := Image.new()
	if img.load(path) != OK:
		return load(res_path) if ResourceLoader.exists(res_path) else null
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

static func tex(id: String, map: String) -> Texture2D:
	var p := "%s%s/%s_%s_%s.jpg" % [DIR, id, id, map, size_tag(id)]
	var key := ("raw:" if _use_raw_512() else "") + p
	if not _tex.has(key):
		_tex[key] = _load_raw(p) if _use_raw_512() else (load(p) if ResourceLoader.exists(p) else null)
	return _tex[key]

## albedo tint (sRGB colour) so that map_mean * tint == target, per channel, in linear light
static func tint(id: String, target: Color) -> Color:
	var mean: Vector3 = SETS[id][0]
	var t := target.srgb_to_linear()
	var r := Color(clampf(t.r / mean.x, 0.2, 2.6), clampf(t.g / mean.y, 0.2, 2.6), clampf(t.b / mean.z, 0.2, 2.6))
	return r.linear_to_srgb()

## Point an existing town_surface ShaderMaterial at a PBR set.
static func apply_to_shader(m: ShaderMaterial, id: String, target: Color, tile_m: float, normal_strength := 1.0) -> void:
	if not enabled() or not SETS.has(id):
		return
	m.set_shader_parameter("albedo_tex", tex(id, "diff"))
	m.set_shader_parameter("normal_tex", tex(id, "nor"))
	m.set_shader_parameter("rough_tex", tex(id, "rough"))
	m.set_shader_parameter("tint", tint(id, target))
	m.set_shader_parameter("tile_m", tile_m)
	m.set_shader_parameter("normal_strength", normal_strength)
	_users.append([m, id])

## A world-triplanar StandardMaterial3D (doc §2 "Material API") for interiors and props.
static func material(id: String, target: Color, tile_m: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = target
	if not enabled() or not SETS.has(id):
		return m
	m.albedo_color = tint(id, target)
	m.albedo_texture = tex(id, "diff")
	m.normal_enabled = true
	m.normal_texture = tex(id, "nor")
	m.roughness_texture = tex(id, "rough")
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.roughness = 1.0
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE / tile_m
	_users.append([m, id])
	return m

## F2 quality change: swap every PBR user to the new texture size.
static func retier(q: String) -> void:
	if q == quality:
		return
	quality = q
	for u in _users:
		var m = u[0]
		var id: String = u[1]
		if m is ShaderMaterial:
			m.set_shader_parameter("albedo_tex", tex(id, "diff"))
			m.set_shader_parameter("normal_tex", tex(id, "nor"))
			m.set_shader_parameter("rough_tex", tex(id, "rough"))
		elif m is StandardMaterial3D:
			m.albedo_texture = tex(id, "diff")
			m.normal_texture = tex(id, "nor")
			m.roughness_texture = tex(id, "rough")
