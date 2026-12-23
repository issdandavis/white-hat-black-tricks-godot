class_name DayNight
extends Node
## Fixed-clock day/night. 1 real second = MIN_PER_SEC game minutes.
## Bright, saturated "cyberpunk academy" palette: sunny cyan days, pink dusk,
## purple-teal nights where the neon takes over (never gloomy).

var minute := 14.0 * 60.0
var day := 1
var min_per_sec := 2.0
var paused := false
var sun: DirectionalLight3D
var env: Environment
var sky_mat: ProceduralSkyMaterial
var neon: Array[StandardMaterial3D] = []
var lamps: Array[OmniLight3D] = []
var _neon_base := {}

func setup(parent: Node3D) -> void:
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0
	sun.shadow_blur = 1.6               # soft shadow edges
	sun.light_angular_distance = 0.8    # soft penumbra (Forward+ desktop builds)
	sun.shadow_bias = 0.04
	parent.add_child(sun)
	sky_mat = ProceduralSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	# Graphics pass: sky-lit ambient (blue-ish shadows on white walls, the
	# "minty" Mirror's Edge read), contact shadows + bounce light where the
	# renderer supports it (Forward+: SSAO/SSIL; the web build quietly skips
	# them), gentle depth fog so the town fades instead of popping.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 0.7
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.05
	env.tonemap_white = 6.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.12
	env.glow_hdr_threshold = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 1.8
	env.ssao_power = 1.4
	env.ssil_enabled = true
	env.ssil_radius = 4.0
	env.ssil_intensity = 0.9
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	env.adjustment_contrast = 1.04
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 110.0
	env.fog_depth_end = 330.0
	env.fog_depth_curve = 1.4
	env.fog_density = 1.0
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.35
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)
	for m in neon:
		_neon_base[m] = m.emission_energy_multiplier
	apply()

func clock_text() -> String:
	var h := int(minute / 60.0) % 24
	var m := int(minute) % 60
	return "%02d:%02d" % [h, m]

func daylight() -> float:
	# 0 at night, 1 at midday; sunrise ~6:00, sunset ~21:00 (Seattle summer)
	var h := minute / 60.0
	if h < 5.0 or h > 22.0:
		return 0.0
	if h < 7.0:
		return (h - 5.0) / 2.0
	if h > 20.0:
		return (22.0 - h) / 2.0
	return 1.0

func _process(delta: float) -> void:
	if paused:
		return
	advance(delta * min_per_sec)

func advance(mins: float) -> void:
	minute += mins
	while minute >= 1440.0:
		minute -= 1440.0
		day += 1
	apply()

func apply() -> void:
	var d := daylight()
	var h := minute / 60.0
	var dusk := clampf(1.0 - absf(h - 20.8) / 1.6, 0.0, 1.0) + clampf(1.0 - absf(h - 6.0) / 1.2, 0.0, 1.0) * 0.6
	var sun_angle := remap(clampf(h, 5.0, 22.0), 5.0, 22.0, -5.0, -175.0)
	sun.rotation_degrees = Vector3(-15.0 - 55.0 * d, sun_angle, 0)
	var day_col := Color(1.0, 0.97, 0.9)
	var dusk_col := Color(1.0, 0.55, 0.6)
	sun.light_color = day_col.lerp(dusk_col, dusk)
	sun.light_energy = 0.15 + 1.05 * d
	var night_top := Color(0.18, 0.08, 0.38)
	var night_hor := Color(0.45, 0.15, 0.55)
	var day_top := Color(0.25, 0.6, 1.0)
	var day_hor := Color(0.65, 0.9, 1.0)
	var dusk_hor := Color(1.0, 0.5, 0.55)
	sky_mat.sky_top_color = night_top.lerp(day_top, d)
	sky_mat.sky_horizon_color = night_hor.lerp(day_hor, d).lerp(dusk_hor, dusk * 0.8)
	sky_mat.ground_horizon_color = sky_mat.sky_horizon_color
	sky_mat.ground_bottom_color = Color(0.1, 0.08, 0.2).lerp(sky_mat.sky_horizon_color.darkened(0.15), 0.85)
	env.ambient_light_color = Color(0.45, 0.35, 0.75).lerp(Color(0.85, 0.85, 0.95), d)
	env.ambient_light_energy = 0.75 + 0.25 * d
	env.fog_light_color = sky_mat.sky_horizon_color.lerp(Color(1, 1, 1), 0.2 * d)
	var night := 1.0 - d
	for m in _neon_base:
		m.emission_energy_multiplier = _neon_base[m] * (1.0 + 1.8 * night)
	for l in lamps:
		l.light_energy = 2.2 * clampf(night * 1.5, 0.0, 1.0)
