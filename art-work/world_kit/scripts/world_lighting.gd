## WorldLighting — AgX WorldEnvironment + sun/moon with three switchable moods (Graphy 2 World Graphics Kit, ours).
##   0 PNW_OVERCAST   soft grey-green daylight, low contrast, wet roads
##   1 GOLDEN_HOUR    low warm sun, long shadows, Fable-style warmth, warm haze
##   2 SODIUM_NIGHT   mixed bulbs (sodium 2000-2200 K, LED 3000-4000 K, porch 2700 K) under a yellow-white moon
## Streetlamps: any Light3D in group "wk_sodium_light" is switched on at night (dimmed at golden hour, off by day);
## lens materials registered with register_lens() get their emission scaled the same way.
## The terrain ShaderMaterial (if set) gets puddle_amount for the wet look.
## Districts (Dec 9): a lamp/lens may carry meta "lamp_color" (Color) to override SODIUM (campus warm white, industrial
## mercury, ridge brass). After every apply() the signal mood_applied(mood) fires so DistrictZoneManager can re-capture
## this mood's values as its baseline and re-apply district tints in the same frame (no snap).
@tool
extends Node3D

signal mood_applied(mood: int)

enum Mood { PNW_OVERCAST, GOLDEN_HOUR, SODIUM_NIGHT }
const SODIUM := Color("#FF9A3C")

@export var mood: Mood = Mood.PNW_OVERCAST:
	set(v):
		mood = v
		if is_inside_tree(): apply()
@export var terrain_material: ShaderMaterial
@export var shadow_distance := 320.0

var env_node: WorldEnvironment
var sun: DirectionalLight3D
var _lenses: Array[StandardMaterial3D] = []

func _ready() -> void:
	_ensure_nodes()
	apply()

func _unhandled_input(e: InputEvent) -> void:
	if Engine.is_editor_hint(): return
	if e is InputEventKey and e.pressed and not e.echo:
		match (e as InputEventKey).keycode:
			KEY_1: mood = Mood.PNW_OVERCAST
			KEY_2: mood = Mood.GOLDEN_HOUR
			KEY_3: mood = Mood.SODIUM_NIGHT

func register_lens(m: StandardMaterial3D) -> void:
	if m and not _lenses.has(m): _lenses.append(m)
	if is_inside_tree(): _apply_lamps()

func _ensure_nodes() -> void:
	env_node = get_node_or_null("WorldEnvironment")
	if env_node == null:
		env_node = WorldEnvironment.new(); env_node.name = "WorldEnvironment"; add_child(env_node)
	if env_node.environment == null: env_node.environment = Environment.new()
	sun = get_node_or_null("Sun")
	if sun == null:
		sun = DirectionalLight3D.new(); sun.name = "Sun"; add_child(sun)

func _sky(top: Color, hor: Color, ground: Color, sun_curve := 0.15, energy := 1.0) -> Sky:
	var s := ProceduralSkyMaterial.new()
	s.sky_top_color = top; s.sky_horizon_color = hor; s.sky_curve = sun_curve
	s.ground_bottom_color = ground; s.ground_horizon_color = hor.lerp(ground, 0.4)
	s.sun_angle_max = 30.0; s.sky_energy_multiplier = energy; s.ground_energy_multiplier = energy
	var sky := Sky.new(); sky.sky_material = s; sky.radiance_size = Sky.RADIANCE_SIZE_128
	return sky

func apply() -> void:
	_ensure_nodes()
	var e := env_node.environment
	e.background_mode = Environment.BG_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.ssao_enabled = true; e.ssao_radius = 1.2; e.ssao_intensity = 1.6; e.ssao_power = 1.4
	e.glow_enabled = true; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.2
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_depth_curve = 1.4
	e.fog_sky_affect = 0.35
	e.adjustment_enabled = true
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = shadow_distance
	sun.shadow_blur = 1.5
	var puddles := 0.0
	e.ambient_light_color = Color.WHITE
	match mood:
		Mood.PNW_OVERCAST:
			e.sky = _sky(Color(0.50, 0.56, 0.62), Color(0.70, 0.73, 0.74), Color(0.20, 0.22, 0.20), 0.12, 1.0)
			e.ambient_light_energy = 1.25; e.ambient_light_sky_contribution = 1.0
			e.tonemap_exposure = 1.15; e.tonemap_white = 6.0
			e.fog_light_color = Color(0.62, 0.67, 0.69); e.fog_light_energy = 1.0
			e.fog_depth_begin = 30.0; e.fog_depth_end = 2600.0; e.fog_density = 0.42
			e.adjustment_saturation = 0.95; e.adjustment_contrast = 1.02; e.adjustment_brightness = 1.0
			e.glow_intensity = 0.25
			sun.light_color = Color(0.86, 0.89, 0.92); sun.light_energy = 0.55
			sun.rotation_degrees = Vector3(-58, -35, 0)
			sun.shadow_opacity = 0.45; sun.light_angular_distance = 6.0
			puddles = 0.45
		Mood.GOLDEN_HOUR:
			e.sky = _sky(Color(0.34, 0.52, 0.80), Color(1.0, 0.66, 0.36), Color(0.26, 0.19, 0.12), 0.09, 1.0)
			e.ambient_light_energy = 1.1; e.ambient_light_sky_contribution = 0.85
			e.ambient_light_color = Color(1.0, 0.82, 0.62)
			e.tonemap_exposure = 1.0; e.tonemap_white = 8.0
			e.fog_light_color = Color(0.98, 0.76, 0.52); e.fog_light_energy = 0.9
			e.fog_depth_begin = 60.0; e.fog_depth_end = 3000.0; e.fog_density = 0.3
			e.adjustment_saturation = 1.12; e.adjustment_contrast = 1.06; e.adjustment_brightness = 1.0
			e.glow_intensity = 0.45
			sun.light_color = Color(1.0, 0.70, 0.42); sun.light_energy = 3.2
			sun.rotation_degrees = Vector3(-15, -118, 0)   # low in the west-south-west, shining east-north-east
			sun.shadow_opacity = 1.0; sun.light_angular_distance = 1.0
			puddles = 0.1
		Mood.SODIUM_NIGHT:
			e.sky = _sky(Color(0.022, 0.024, 0.032), Color(0.085, 0.080, 0.072), Color(0.012, 0.012, 0.011), 0.1, 0.6)   # neutral-warm night sky (Issac: no blue nights)
			e.ambient_light_energy = 0.35; e.ambient_light_sky_contribution = 1.0
			e.tonemap_exposure = 1.9; e.tonemap_white = 10.0
			e.fog_light_color = Color(0.15, 0.14, 0.12); e.fog_light_energy = 0.9   # neutral haze lit by mixed bulbs
			e.fog_depth_begin = 10.0; e.fog_depth_end = 900.0; e.fog_density = 0.7
			e.adjustment_saturation = 1.0; e.adjustment_contrast = 1.05; e.adjustment_brightness = 1.0
			e.glow_intensity = 0.9; e.glow_bloom = 0.05
			sun.light_color = Color(1.0, 0.94, 0.80); sun.light_energy = 0.14   # moonlight is yellow-white (Issac's rule, Dec 11), never blue
			sun.rotation_degrees = Vector3(-38, 150, 0)
			sun.shadow_opacity = 0.7; sun.light_angular_distance = 0.6
			puddles = 0.75
	if terrain_material:
		terrain_material.set_shader_parameter("puddle_amount", puddles)
	_apply_lamps()
	mood_applied.emit(mood)

func _apply_lamps() -> void:
	if not is_inside_tree(): return
	var lamp_level := 1.0 if mood == Mood.SODIUM_NIGHT else 0.0
	for n in get_tree().get_nodes_in_group("wk_sodium_light"):
		var l := n as Light3D
		if l == null: continue
		l.visible = lamp_level > 0.0
		l.light_color = l.get_meta("lamp_color", SODIUM)
		if l.has_meta("base_energy"): l.light_energy = l.get_meta("base_energy")
	for m in _lenses:
		m.emission_enabled = true
		m.emission = m.get_meta("lamp_color", SODIUM)
		m.emission_energy_multiplier = float(m.get_meta("lens_energy", 6.0)) if lamp_level > 0.0 else 0.0
