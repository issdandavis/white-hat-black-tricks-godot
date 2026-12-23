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
var sky_mat: ShaderMaterial           # v5: custom sky (clouds, stars) in shaders/town_sky.gdshader
var neon: Array[StandardMaterial3D] = []
var spill: Array[Decal] = []
var heavy := 0.0                  # v6: heavy-beat lighting mood blend (0 = normal)      # v5: shop light pools (TownArt.spill_decals)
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
	sky_mat = ShaderMaterial.new()
	sky_mat.shader = load("res://shaders/town_sky.gdshader")
	var sky := Sky.new()
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_64          # v5: tiny reflection cubemap = cheap updates
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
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
	env.tonemap_mode = Environment.TONE_MAPPER_AGX     # v5: filmic, grounded highlight roll-off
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
	env.fog_aerial_perspective = 0.1     # v5: less milky haze up close
	# v5: low "harbor haze" hugging the ground (height fog), thicker at night
	env.fog_height = 6.0
	env.fog_height_density = 0.0
	# v6 art direction: storybook grade (cool shade, warm light, gentle vibrance)
	# and a warm glow in the haze toward the sun (golden-hour backlight)
	env.adjustment_color_correction = ArtDirection.grade_lut()
	env.fog_sun_scatter = 0.18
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

## v9 perf: on a CPU (software) Vulkan driver the High extras (SDFGI, SSIL, SSR, volumetric fog,
## full-res 3D) cost 3x Medium for little visible gain, so High keeps its shadows, glow, tree counts
## and filters but drops those four there. Real GPUs keep the full High. --no-soft-caps to measure.
static func software_gpu() -> bool:
	if "--no-soft-caps" in OS.get_cmdline_user_args():
		return false
	var n := RenderingServer.get_video_adapter_name().to_lower()
	return n.contains("llvmpipe") or n.contains("lavapipe") or n.contains("swiftshader") or n.contains("software")

func set_quality(q: String) -> void:
	quality = q
	var fplus := RenderingServer.get_current_rendering_method() == "forward_plus"
	var full_high := q == "high" and not software_gpu()
	env.ssao_enabled = fplus and q != "low"
	env.ssil_enabled = fplus and full_high
	env.sdfgi_enabled = fplus and full_high
	if env.sdfgi_enabled:
		env.sdfgi_use_occlusion = false   # v9 perf cap (was true)
		env.sdfgi_cascades = 3            # v9 perf cap (was 4)
		env.sdfgi_min_cell_size = 0.4
		env.sdfgi_energy = 0.7
		env.sdfgi_bounce_feedback = 0.4
	# v5 perf: shadows only as far as you can read them; 2 cascades below high
	sun.directional_shadow_max_distance = {"low": 45.0, "medium": 70.0, "high": 90.0}[q]   # v9 perf: high 110 -> 90
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if q == "high" else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 0.25
	sun.directional_shadow_fade_start = 0.75
	RenderingServer.directional_shadow_atlas_set_size(4096 if q == "high" else 2048, true)
	# v5 perf (measured on the box): cheaper contact shadows + glow + shadow filter at medium,
	# and draw the 3D view at 80% resolution with FSR sharpening (UI stays full-res)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_HIGH if q == "high" else RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, 0.5, 2, 50.0, 300.0)
	RenderingServer.environment_glow_set_use_bicubic_upscale(q == "high")
	for lv in 7:
		env.set_glow_level(lv, lv in [1, 3, 5] if q == "high" else lv in [2, 4])

	env.ssr_enabled = fplus and full_high          # wet-street reflections on real GPUs
	env.ssr_max_steps = 48
	env.volumetric_fog_enabled = fplus and full_high
	# v6: thinner volumetric fog (it was washing the whole street grey); a little
	# forward scatter so low sun makes soft shafts instead of milk
	env.volumetric_fog_density = 0.0022
	env.volumetric_fog_length = 64.0
	env.volumetric_fog_ambient_inject = 0.12
	env.volumetric_fog_anisotropy = 0.55
	env.volumetric_fog_albedo = Color(0.95, 0.92, 0.88)
	env.glow_enabled = q != "low"
	var vp := get_viewport()
	if vp:
		vp.msaa_3d = Viewport.MSAA_DISABLED
		vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if q != "low" else Viewport.SCREEN_SPACE_AA_DISABLED
		vp.use_taa = false
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if fplus else Viewport.SCALING_3D_MODE_BILINEAR
		vp.scaling_3d_scale = 1.0 if full_high else 0.8
		vp.fsr_sharpness = 0.3
	sun.shadow_blur = 1.6 if q == "low" else 1.1
	# v9 (characters_3d README §9b): the cloth "moire" was the sun's soft-shadow dither. Medium and
	# high: almost no angular size, more normal bias, SOFT_HIGH filter. Low/web stays cheap.
	sun.light_angular_distance = 0.0 if q == "low" else 0.05
	sun.shadow_normal_bias = 2.0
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

## ART_DIRECTION §16.3 (punch list 23): golden hour lasts. At normal speed the clock slows to
## 0.75 game-min per second from 18:30 to 21:00 (fast-forward and automation speeds are left alone).
const GOLDEN_SLOW := 0.75
var golden_slow := true

func rate() -> float:
	if golden_slow and is_equal_approx(min_per_sec, 2.0) and minute >= 18.5 * 60.0 and minute < 21.0 * 60.0:
		return GOLDEN_SLOW
	return min_per_sec

func _process(delta: float) -> void:
	if paused:
		return
	advance(delta * rate())

func advance(mins: float) -> void:
	minute += mins
	while minute >= 1440.0:
		minute -= 1440.0
		day += 1
	apply()

func apply() -> void:
	var d := daylight()
	var h := minute / 60.0
	var sun_angle := remap(clampf(h, 5.0, 22.0), 5.0, 22.0, -5.0, -175.0)
	# v6 art direction: the sun follows a real arc (low in the morning and evening,
	# about 68 degrees at 13:00) so golden hour has long shadows. The moon sits at 25 degrees.
	var arc := pow(maxf(sin(PI * (h - 5.3) / 16.0), 0.0), 1.3)
	var elev := lerpf(25.0, maxf(68.0 * arc, 4.0), clampf(d * 3.0, 0.0, 1.0))
	sun.rotation_degrees = Vector3(-elev, sun_angle, 0)
	# v6 art direction: colours, energies and grade come from the time-of-day
	# moods in ArtDirection (dawn, morning, midday, golden hour, sunset, blue hour, night)
	var md := ArtDirection.mood(h)
	sun.light_color = md["sun"]
	sun.light_energy = md["sun_e"]
	var hor: Color = md["horizon"]
	sky_mat.set_shader_parameter("top_color", md["top"])
	sky_mat.set_shader_parameter("horizon_color", hor)
	sky_mat.set_shader_parameter("ground_color", Color(0.1, 0.08, 0.2).lerp(hor.darkened(0.3), 0.85))
	sky_mat.set_shader_parameter("sun_tint", sun.light_color)
	sky_mat.set_shader_parameter("night", 1.0 - d)
	sky_mat.set_shader_parameter("warm", md["warm"])
	sky_mat.set_shader_parameter("cloud_time", float(day) * 1440.0 + minute)
	env.ambient_light_color = md["ambient"]
	# §16.3 (punch list 22): shade keeps its colour, ambient never drops under 0.5 outside heavy beats
	env.ambient_light_energy = maxf(md["amb_e"], 0.5)
	env.fog_light_color = md["fog"]
	var night := 1.0 - d
	env.fog_height_density = md["fog_h"]
	for sp in spill:
		sp.emission_energy = 0.5 * clampf(night * 1.4 - 0.1, 0.0, 1.0)
	# v5: streets get wet-looking at night (puddle patches in the asphalt texture go glossy)
	for am in LookPass.asphalt_mats:
		am.set_shader_parameter("roughness_mul", lerpf(1.0, 0.42, night))
	# day/night grade: crisp + bright by day, punchier colour and more bloom on signs at night
	env.glow_intensity = 0.45 + 0.45 * night
	# v5 perf: at medium, bloom only once signs/windows are lit (saves ~20 ms/frame on the box by day)
	env.glow_enabled = quality == "high" or (quality == "medium" and night > 0.15)
	env.glow_bloom = 0.04 + 0.12 * night
	env.adjustment_saturation = md["sat"]
	env.adjustment_contrast = md["contrast"]
	env.tonemap_exposure = md["exposure"]
	# v6 heavy-beat mood (ART_DIRECTION §0A): story beats set `heavy` 0..1. Same world,
	# more tired: weaker low sun, ~25% less colour, warm navy-brown shade, dimmer neon.
	if heavy > 0.0:
		sun.light_energy *= lerpf(1.0, 0.55, heavy)
		env.adjustment_saturation *= lerpf(1.0, 0.75, heavy)
		env.ambient_light_color = env.ambient_light_color.lerp(Color("#2B2A33").lightened(0.35), 0.6 * heavy)
		env.glow_intensity *= lerpf(1.0, 0.6, heavy)
	for m in _neon_base:
		m.emission_energy_multiplier = _neon_base[m] * (1.0 + 1.8 * night) * lerpf(1.0, 0.62, heavy)
	for l in lamps:
		l.light_energy = 2.2 * clampf(night * 1.5, 0.0, 1.0)
