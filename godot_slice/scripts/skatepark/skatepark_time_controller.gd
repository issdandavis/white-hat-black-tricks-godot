class_name SkateparkTimeController
extends Node

## Single-call Morning -> Golden Hour -> Dusk lighting & atmosphere controller
## for "A Day at the Skatepark" (Harbor End, Port Angeles-inspired PNW coast).
## Uses AgX tonemapping, mixed warm-amber/warm-white streetlamps + festoon string lights
## + skate-shack interior glow at dusk, and a warm pale-gold moon (never blue moon).

enum TimeOfDay { MORNING = 0, GOLDEN_HOUR = 1, DUSK = 2 }

var sun_light: DirectionalLight3D
var moon_light: DirectionalLight3D
var world_env: WorldEnvironment
var sky_mat: ProceduralSkyMaterial
var water_mat: ShaderMaterial

var lamp_lights: Array[Light3D] = []
var lamp_base_energies: Array[float] = []
var lamp_bulb_mats: Array[StandardMaterial3D] = []
var lamp_bulb_colors: Array[Color] = []

var emissive_mats: Array[StandardMaterial3D] = []
var emissive_colors: Array[Color] = []
var emissive_energies: Array[float] = []

var current_preset: int = TimeOfDay.MORNING
var current_t: float = 0.0

func setup(p_sun: DirectionalLight3D, p_moon: DirectionalLight3D, p_env: WorldEnvironment, p_sky: ProceduralSkyMaterial, p_water: ShaderMaterial) -> void:
	sun_light = p_sun
	moon_light = p_moon
	world_env = p_env
	sky_mat = p_sky
	water_mat = p_water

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

	sky_mat.sky_top_color        = (k_a.sky_top as Color).lerp(k_b.sky_top as Color, w)
	sky_mat.sky_horizon_color    = (k_a.sky_horizon as Color).lerp(k_b.sky_horizon as Color, w)
	sky_mat.ground_bottom_color  = (k_a.ground_bot as Color).lerp(k_b.ground_bot as Color, w)
	sky_mat.ground_horizon_color = (k_a.ground_hor as Color).lerp(k_b.ground_hor as Color, w)
	sky_mat.sky_curve            = lerpf(k_a.sky_curve, k_b.sky_curve, w)
	sky_mat.sun_angle_max        = lerpf(k_a.sun_disc, k_b.sun_disc, w)

	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = lerpf(k_a.exposure, k_b.exposure, w)
	env.ambient_light_sky_contribution = lerpf(k_a.sky_contrib, k_b.sky_contrib, w)
	env.ambient_light_color = (k_a.amb_color as Color).lerp(k_b.amb_color as Color, w)
	env.ambient_light_energy = lerpf(k_a.amb_energy, k_b.amb_energy, w)

	env.fog_enabled = true
	env.fog_light_color = (k_a.fog_color as Color).lerp(k_b.fog_color as Color, w)
	env.fog_density = lerpf(k_a.fog_density, k_b.fog_density, w)
	env.fog_sky_affect = lerpf(k_a.fog_sky, k_b.fog_sky, w)
	env.fog_aerial_perspective = lerpf(k_a.aerial, k_b.aerial, w)

	env.glow_enabled = true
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
			bm.emission_energy_multiplier = 8.5 * lamp_factor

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
		"sun_pitch": -24.0,
		"sun_yaw": -52.0,
		"sun_color": Color(1.0, 0.945, 0.86),
		"sun_energy": 1.65,
		"moon_energy": 0.0,
		"sky_top": Color(0.28, 0.50, 0.76),
		"sky_horizon": Color(0.74, 0.84, 0.90),
		"ground_bot": Color(0.16, 0.21, 0.24),
		"ground_hor": Color(0.60, 0.70, 0.76),
		"sky_curve": 0.14,
		"sun_disc": 16.0,
		"exposure": 1.02,
		"sky_contrib": 0.85,
		"amb_color": Color(0.48, 0.62, 0.80),
		"amb_energy": 0.50,
		"fog_color": Color(0.74, 0.82, 0.87),
		"fog_density": 0.0011,
		"fog_sky": 0.15,
		"aerial": 0.30,
		"glow_int": 0.35,
		"glow_bloom": 0.06,
		"lamp_on": 0.0,
		"water_deep": Color(0.03, 0.13, 0.21),
		"water_shallow": Color(0.08, 0.25, 0.31),
	}

func _preset_golden() -> Dictionary:
	return {
		"sun_pitch": -10.5,
		"sun_yaw": 58.0,
		"sun_color": Color(1.0, 0.64, 0.32),
		"sun_energy": 2.55,
		"moon_energy": 0.0,
		"sky_top": Color(0.20, 0.33, 0.56),
		"sky_horizon": Color(0.96, 0.58, 0.34),
		"ground_bot": Color(0.18, 0.14, 0.12),
		"ground_hor": Color(0.74, 0.46, 0.30),
		"sky_curve": 0.11,
		"sun_disc": 24.0,
		"exposure": 1.04,
		"sky_contrib": 0.82,
		"amb_color": Color(0.46, 0.54, 0.72),
		"amb_energy": 0.46,
		"fog_color": Color(0.88, 0.58, 0.38),
		"fog_density": 0.0010,
		"fog_sky": 0.14,
		"aerial": 0.26,
		"glow_int": 0.58,
		"glow_bloom": 0.11,
		"lamp_on": 0.48,
		"water_deep": Color(0.05, 0.11, 0.19),
		"water_shallow": Color(0.18, 0.19, 0.20),
	}

func _preset_dusk() -> Dictionary:
	return {
		"sun_pitch": -3.5,
		"sun_yaw": 74.0,
		"sun_color": Color(0.94, 0.44, 0.30),
		"sun_energy": 0.14,
		"moon_energy": 0.26,
		"sky_top": Color(0.035, 0.065, 0.16),
		"sky_horizon": Color(0.50, 0.25, 0.30),
		"ground_bot": Color(0.035, 0.045, 0.075),
		"ground_hor": Color(0.24, 0.15, 0.18),
		"sky_curve": 0.085,
		"sun_disc": 14.0,
		"exposure": 1.14,
		"sky_contrib": 0.64,
		"amb_color": Color(0.22, 0.20, 0.28),
		"amb_energy": 0.22,
		"fog_color": Color(0.20, 0.15, 0.22),
		"fog_density": 0.0015,
		"fog_sky": 0.14,
		"aerial": 0.24,
		"glow_int": 0.94,
		"glow_bloom": 0.22,
		"lamp_on": 1.0,
		"water_deep": Color(0.02, 0.05, 0.10),
		"water_shallow": Color(0.06, 0.08, 0.14),
	}
