class_name SkateparkTimeController
extends Node

## Single-call Morning -> Golden Hour -> Dusk AAA Forward+ lighting & HDRI sky controller
## for "A Day at the Skatepark" (Harbor End, Port Angeles-inspired PNW coast).
## Uses verified CC0 2K Poly Haven Pure-Sky HDRIs (PanoramaSkyMaterial) for real photographic IBL,
## AgX tonemapping, SSAO + SSIL + SSR, selective HDR bloom on warm lamps/windows,
## and a warm pale-gold moon (never blue moon).

enum TimeOfDay { MORNING = 0, GOLDEN_HOUR = 1, DUSK = 2 }

const HDRI_MORNING := "res://assets/cc0/hdris/morning_autumn_field_puresky_2k.hdr"
const HDRI_GOLDEN  := "res://assets/cc0/hdris/golden_belfast_sunset_puresky_2k.hdr"
const HDRI_DUSK    := "res://assets/cc0/hdris/dusk_qwantani_dusk_2_puresky_2k.hdr"

var sun_light: DirectionalLight3D
var moon_light: DirectionalLight3D
var world_env: WorldEnvironment
var sky_mat: Material
var water_mat: ShaderMaterial

var _hdri_morning_tex: Texture2D
var _hdri_golden_tex: Texture2D
var _hdri_dusk_tex: Texture2D
var _active_hdri_slot: int = -1

var lamp_lights: Array[Light3D] = []
var lamp_base_energies: Array[float] = []
var lamp_bulb_mats: Array[StandardMaterial3D] = []
var lamp_bulb_colors: Array[Color] = []

var emissive_mats: Array[StandardMaterial3D] = []
var emissive_colors: Array[Color] = []
var emissive_energies: Array[float] = []

var current_preset: int = TimeOfDay.MORNING
var current_t: float = 0.0

func setup(p_sun: DirectionalLight3D, p_moon: DirectionalLight3D, p_env: WorldEnvironment, p_sky: Material, p_water: ShaderMaterial) -> void:
	sun_light = p_sun
	moon_light = p_moon
	world_env = p_env
	sky_mat = p_sky
	water_mat = p_water
	_preload_hdris()

func _preload_hdris() -> void:
	if _hdri_morning_tex == null and ResourceLoader.exists(HDRI_MORNING):
		_hdri_morning_tex = load(HDRI_MORNING) as Texture2D
	if _hdri_golden_tex == null and ResourceLoader.exists(HDRI_GOLDEN):
		_hdri_golden_tex = load(HDRI_GOLDEN) as Texture2D
	if _hdri_dusk_tex == null and ResourceLoader.exists(HDRI_DUSK):
		_hdri_dusk_tex = load(HDRI_DUSK) as Texture2D

func register_lamp(light: Light3D, base_energy: float, bulb_mat: StandardMaterial3D, bulb_color: Color) -> void:
	lamp_lights.append(light)
	lamp_base_energies.append(base_energy)
	lamp_bulb_mats.append(bulb_mat)
	lamp_bulb_colors.append(bulb_color)

func register_emissive_accent(mat: StandardMaterial3D, color: Color, base_energy: float) -> void:
	emissive_mats.append(mat)
	emissive_colors.append(color)
	emissive_energies.append(base_energy)

func apply_time_of_day(preset: int) -> void:
	current_preset = clampi(preset, 0, 2)
	match current_preset:
		TimeOfDay.MORNING:
			set_time_t(0.0)
		TimeOfDay.GOLDEN_HOUR:
			set_time_t(0.5)
		TimeOfDay.DUSK:
			set_time_t(1.0)

func get_time_label() -> String:
	if current_t < 0.25:
		return "MORNING · Marine Mist (8:15 AM)"
	elif current_t < 0.75:
		return "GOLDEN HOUR · Strait Sunset (6:40 PM)"
	else:
		return "DUSK · Harbor Twilight (8:25 PM)"

func set_time_t(t: float) -> void:
	current_t = clampf(t, 0.0, 1.0)
	if sun_light == null or world_env == null or sky_mat == null:
		return

	var env: Environment = world_env.environment
	var k_a: Dictionary
	var k_b: Dictionary
	var w: float = 0.0
	if current_t <= 0.5:
		k_a = _preset_morning()
		k_b = _preset_golden()
		w = current_t * 2.0
	else:
		k_a = _preset_golden()
		k_b = _preset_dusk()
		w = (current_t - 0.5) * 2.0

	w = w * w * (3.0 - 2.0 * w)

	var sun_pitch: float = lerpf(k_a.sun_pitch, k_b.sun_pitch, w)
	var sun_yaw: float   = lerpf(k_a.sun_yaw,   k_b.sun_yaw,   w)
	sun_light.rotation_degrees = Vector3(sun_pitch, sun_yaw, 0.0)
	sun_light.light_color = (k_a.sun_color as Color).lerp(k_b.sun_color as Color, w)
	sun_light.light_energy = lerpf(k_a.sun_energy, k_b.sun_energy, w)
	sun_light.visible = sun_light.light_energy > 0.02

	if moon_light != null:
		var moon_e: float = lerpf(k_a.moon_energy, k_b.moon_energy, w)
		moon_light.light_energy = moon_e
		# Warm pale-gold moon (NEVER blue moon)
		moon_light.light_color = Color(1.0, 0.94, 0.80)
		moon_light.rotation_degrees = Vector3(-34.0, 138.0, 0.0)
		moon_light.visible = moon_e > 0.01

	# Swap CC0 2K HDRI PanoramaSkyMaterial per phase (or fallback cleanly to ProceduralSkyMaterial)
	if sky_mat is PanoramaSkyMaterial:
		var psky := sky_mat as PanoramaSkyMaterial
		var slot: int = 0
		var target_tex: Texture2D = _hdri_morning_tex
		if current_t >= 0.72:
			slot = 2
			target_tex = _hdri_dusk_tex
		elif current_t >= 0.30:
			slot = 1
			target_tex = _hdri_golden_tex
		if slot != _active_hdri_slot and target_tex != null:
			psky.panorama = target_tex
			_active_hdri_slot = slot
		psky.energy_multiplier = lerpf(k_a.hdri_energy, k_b.hdri_energy, w)
		env.sky_rotation = Vector3(0.0, deg_to_rad(lerpf(k_a.sky_rot_y, k_b.sky_rot_y, w)), 0.0)
	elif sky_mat is ProceduralSkyMaterial:
		var proc := sky_mat as ProceduralSkyMaterial
		proc.sky_top_color        = (k_a.sky_top as Color).lerp(k_b.sky_top as Color, w)
		proc.sky_horizon_color    = (k_a.sky_horizon as Color).lerp(k_b.sky_horizon as Color, w)
		proc.ground_bottom_color  = (k_a.ground_bot as Color).lerp(k_b.ground_bot as Color, w)
		proc.ground_horizon_color = (k_a.ground_hor as Color).lerp(k_b.ground_hor as Color, w)

	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = lerpf(k_a.exposure, k_b.exposure, w)
	env.background_energy_multiplier = lerpf(k_a.bg_energy, k_b.bg_energy, w)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = lerpf(k_a.sky_contrib, k_b.sky_contrib, w)
	env.ambient_light_color = (k_a.amb_color as Color).lerp(k_b.amb_color as Color, w)
	env.ambient_light_energy = lerpf(k_a.amb_energy, k_b.amb_energy, w)

	env.adjustment_enabled = true
	env.adjustment_brightness = 1.0
	env.adjustment_contrast = lerpf(k_a.contrast, k_b.contrast, w)
	env.adjustment_saturation = lerpf(k_a.saturation, k_b.saturation, w)

	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = (k_a.fog_color as Color).lerp(k_b.fog_color as Color, w)
	env.fog_light_energy = lerpf(k_a.fog_energy, k_b.fog_energy, w)
	env.fog_density = lerpf(k_a.fog_density, k_b.fog_density, w)
	env.fog_sky_affect = lerpf(k_a.fog_sky, k_b.fog_sky, w)
	env.fog_aerial_perspective = lerpf(k_a.aerial, k_b.aerial, w)

	env.glow_enabled = true
	env.glow_normalized = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.glow_hdr_threshold = lerpf(k_a.glow_thresh, k_b.glow_thresh, w)
	env.glow_hdr_scale = 1.65
	env.glow_intensity = lerpf(k_a.glow_int, k_b.glow_int, w)
	env.glow_bloom = lerpf(k_a.glow_bloom, k_b.glow_bloom, w)

	var lamp_factor: float = lerpf(k_a.lamp_on, k_b.lamp_on, w)
	for i in lamp_lights.size():
		var l: Light3D = lamp_lights[i]
		l.light_energy = lamp_base_energies[i] * lamp_factor
		l.visible = lamp_factor > 0.01
		var bm: StandardMaterial3D = lamp_bulb_mats[i]
		if bm != null:
			bm.emission_enabled = lamp_factor > 0.01
			bm.emission = lamp_bulb_colors[i]
			bm.emission_energy_multiplier = 9.5 * lamp_factor

	for i in emissive_mats.size():
		var em: StandardMaterial3D = emissive_mats[i]
		if em != null:
			em.emission_enabled = lamp_factor > 0.01
			em.emission = emissive_colors[i]
			em.emission_energy_multiplier = emissive_energies[i] * lamp_factor

	if water_mat != null:
		water_mat.set_shader_parameter("deep_color", (k_a.water_deep as Color).lerp(k_b.water_deep as Color, w))
		water_mat.set_shader_parameter("shallow_color", (k_a.water_shallow as Color).lerp(k_b.water_shallow as Color, w))
		water_mat.set_shader_parameter("horizon_tint", (k_a.sky_horizon as Color).lerp(k_b.sky_horizon as Color, w))

func _preset_morning() -> Dictionary:
	return {
		"sun_pitch": -29.0,
		"sun_yaw": -44.0,
		"sun_color": Color(1.0, 0.96, 0.88),
		"sun_energy": 2.45,
		"moon_energy": 0.0,
		"hdri_energy": 0.95,
		"bg_energy": 1.0,
		"sky_rot_y": -35.0,
		"sky_top": Color(0.24, 0.48, 0.78),
		"sky_horizon": Color(0.74, 0.84, 0.90),
		"ground_bot": Color(0.16, 0.21, 0.24),
		"ground_hor": Color(0.60, 0.70, 0.76),
		"exposure": 0.94,
		"sky_contrib": 0.88,
		"amb_color": Color(0.50, 0.64, 0.82),
		"amb_energy": 0.42,
		"contrast": 1.06,
		"saturation": 1.05,
		"fog_color": Color(0.74, 0.82, 0.88),
		"fog_energy": 0.95,
		"fog_density": 0.0012,
		"fog_sky": 0.14,
		"aerial": 0.44,
		"glow_thresh": 1.55,
		"glow_int": 0.24,
		"glow_bloom": 0.03,
		"lamp_on": 0.0,
		"water_deep": Color(0.025, 0.11, 0.19),
		"water_shallow": Color(0.07, 0.23, 0.29),
	}

func _preset_golden() -> Dictionary:
	return {
		"sun_pitch": -11.0,
		"sun_yaw": 58.0,
		"sun_color": Color(1.0, 0.63, 0.31),
		"sun_energy": 2.75,
		"moon_energy": 0.0,
		"hdri_energy": 1.05,
		"bg_energy": 1.02,
		"sky_rot_y": 55.0,
		"sky_top": Color(0.20, 0.33, 0.56),
		"sky_horizon": Color(0.96, 0.58, 0.34),
		"ground_bot": Color(0.18, 0.14, 0.12),
		"ground_hor": Color(0.74, 0.46, 0.30),
		"exposure": 0.98,
		"sky_contrib": 0.86,
		"amb_color": Color(0.48, 0.54, 0.72),
		"amb_energy": 0.42,
		"contrast": 1.08,
		"saturation": 1.10,
		"fog_color": Color(0.90, 0.58, 0.36),
		"fog_energy": 1.0,
		"fog_density": 0.0011,
		"fog_sky": 0.13,
		"aerial": 0.40,
		"glow_thresh": 1.42,
		"glow_int": 0.48,
		"glow_bloom": 0.06,
		"lamp_on": 0.52,
		"water_deep": Color(0.04, 0.10, 0.18),
		"water_shallow": Color(0.16, 0.18, 0.19),
	}

func _preset_dusk() -> Dictionary:
	return {
		"sun_pitch": -3.5,
		"sun_yaw": 74.0,
		"sun_color": Color(0.95, 0.44, 0.28),
		"sun_energy": 0.16,
		"moon_energy": 0.28,
		"hdri_energy": 0.24,
		"bg_energy": 0.52,
		"sky_rot_y": 80.0,
		"sky_top": Color(0.04, 0.07, 0.17),
		"sky_horizon": Color(0.48, 0.24, 0.28),
		"ground_bot": Color(0.035, 0.045, 0.075),
		"ground_hor": Color(0.24, 0.15, 0.18),
		"exposure": 1.00,
		"sky_contrib": 0.72,
		"amb_color": Color(0.16, 0.16, 0.26),
		"amb_energy": 0.14,
		"contrast": 1.09,
		"saturation": 1.08,
		"fog_color": Color(0.13, 0.11, 0.20),
		"fog_energy": 0.75,
		"fog_density": 0.0016,
		"fog_sky": 0.16,
		"aerial": 0.36,
		"glow_thresh": 1.28,
		"glow_int": 0.82,
		"glow_bloom": 0.13,
		"lamp_on": 1.18,
		"water_deep": Color(0.018, 0.045, 0.095),
		"water_shallow": Color(0.055, 0.075, 0.135),
	}
