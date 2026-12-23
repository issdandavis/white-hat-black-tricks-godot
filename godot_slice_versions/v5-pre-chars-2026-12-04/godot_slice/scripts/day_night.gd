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
## Graphics quality: "low" (browser / old laptops / software capture),
## "medium" (contact shadows), "high" (adds bounce light + global illumination
## on real graphics cards). F2 cycles it in game; saved to user://settings.cfg.
var quality := "high"
const QUALITIES := ["low", "medium", "high"]

func setup(parent: Node3D) -> void:
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0
	sun.shadow_blur = 1.1               # soft-but-crisp shadow edges
	sun.light_angular_distance = 0.35   # crisp sun, slightly soft edge (Forward+ desktop builds)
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
	env.adjustment_saturation = 1.12
	env.adjustment_contrast = 1.1
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 140.0
	env.fog_depth_end = 380.0
	env.fog_depth_curve = 1.4
	env.fog_density = 1.0
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.2
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)
	for m in neon:
		_neon_base[m] = m.emission_energy_multiplier
	quality = _pick_quality()
	set_quality(quality)
	apply()

func _pick_quality() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--quality="):
			var q := a.substr(10)
			if q in QUALITIES:
				return q
	if OS.has_feature("web") or RenderingServer.get_current_rendering_method() != "forward_plus":
		return "low"
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK:
		var q: String = cf.get_value("graphics", "quality", "high")
		if q in QUALITIES:
			return q
	return "high"

func cycle_quality() -> String:
	var i := (QUALITIES.find(quality) + 1) % QUALITIES.size()
	set_quality(QUALITIES[i])
	var cf := ConfigFile.new()
	cf.load("user://settings.cfg")
	cf.set_value("graphics", "quality", quality)
	cf.save("user://settings.cfg")
	return quality

func set_quality(q: String) -> void:
	quality = q
	var fplus := RenderingServer.get_current_rendering_method() == "forward_plus"
	env.ssao_enabled = fplus and q != "low"
	env.ssil_enabled = fplus and q == "high"
	env.sdfgi_enabled = fplus and q == "high"
	if env.sdfgi_enabled:
		env.sdfgi_use_occlusion = true
		env.sdfgi_cascades = 4
		env.sdfgi_min_cell_size = 0.4
		env.sdfgi_energy = 0.7
		env.sdfgi_bounce_feedback = 0.4
	sun.directional_shadow_max_distance = 60.0 if q == "low" else 90.0
	sun.shadow_blur = 1.6 if q == "low" else 1.1
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW if q == "low" else RenderingServer.SHADOW_QUALITY_SOFT_HIGH)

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
	sun.light_color = Color(0.62, 0.68, 1.0).lerp(day_col.lerp(dusk_col, dusk), clampf(d * 3.0, 0.0, 1.0))  # moonlight at night
	sun.light_energy = 0.15 + 1.4 * d
	var night_top := Color(0.18, 0.08, 0.38)
	var night_hor := Color(0.45, 0.15, 0.55)
	var day_top := Color(0.25, 0.6, 1.0)
	var day_hor := Color(0.65, 0.9, 1.0)
	var dusk_hor := Color(1.0, 0.5, 0.55)
	sky_mat.sky_top_color = night_top.lerp(day_top, d)
	sky_mat.sun_angle_max = lerpf(3.0, 30.0, clampf(d * 2.0, 0.0, 1.0))   # small moon at night, big sun glow by day
	sky_mat.sky_horizon_color = night_hor.lerp(day_hor, d).lerp(dusk_hor, dusk * 0.8)
	sky_mat.ground_horizon_color = sky_mat.sky_horizon_color
	sky_mat.ground_bottom_color = Color(0.1, 0.08, 0.2).lerp(sky_mat.sky_horizon_color.darkened(0.15), 0.85)
	env.ambient_light_color = Color(0.45, 0.35, 0.75).lerp(Color(0.85, 0.85, 0.95), d)
	env.ambient_light_energy = 0.75 - 0.2 * d   # lower ambient by day = crisper sun shadows
	env.fog_light_color = sky_mat.sky_horizon_color.lerp(Color(1, 1, 1), 0.2 * d)
	var night := 1.0 - d
	# day/night grade: crisp + bright by day, punchier colour and more bloom on signs at night
	env.glow_intensity = 0.45 + 0.45 * night
	env.glow_bloom = 0.04 + 0.12 * night
	env.adjustment_saturation = 1.12 + 0.12 * night
	env.adjustment_contrast = 1.1 - 0.04 * night
	env.tonemap_exposure = 1.0 + 0.1 * night
	for m in _neon_base:
		m.emission_energy_multiplier = _neon_base[m] * (1.0 + 1.8 * night)
	for l in lamps:
		l.light_energy = 2.2 * clampf(night * 1.5, 0.0, 1.0)
