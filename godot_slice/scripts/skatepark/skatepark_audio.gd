class_name SkateparkAudio
extends Node

## MELON DIABLO's 31-clip "A Day at the Skatepark" + 11-clip Milestone 1 Street-Skate & Town Continuity
## audio controller (42 Ogg Vorbis streams total, CC0 real Freesound recordings).
## Headless-safe: loads all 31 core + 11 M1 street streams cleanly without throwing in --headless mode.
## Routes to Music/Ambience/SFX buses, equal-power 2.5s phase & zone ambience crossfades,
## smoothed concrete/wood/asphalt roll & metal/stone grind gains, ±4% one-shot pitch variation,
## curb drop, stair clatter, board toss/pickup, campus class bell, combo step lift, and -4 dB bail ducking.

const BASE := "res://assets/audio/skatepark/"
const AMB_CROSSFADE_S := 2.5
const AMB_MAX_GAIN := 0.55
const MUSIC_BASE_DB := -10.0

const ALL_FILES := [
	"skate_roll_concrete_loop.ogg",
	"skate_roll_wood_loop.ogg",
	"skate_grind_metal_loop.ogg",
	"skate_grind_stone_loop.ogg",
	"amb_harbor_skatepark_morning.ogg",
	"amb_harbor_skatepark_afternoon.ogg",
	"amb_harbor_skatepark_dusk.ogg",
	"mus_skatepark_day_loop.ogg",
	"skate_push_01.ogg", "skate_push_02.ogg", "skate_push_03.ogg", "skate_push_04.ogg",
	"skate_ollie_pop_01.ogg", "skate_ollie_pop_02.ogg", "skate_ollie_pop_03.ogg",
	"skate_land_concrete_01.ogg", "skate_land_concrete_02.ogg", "skate_land_concrete_03.ogg",
	"skate_land_wood_01.ogg", "skate_land_wood_02.ogg",
	"skate_bail_01.ogg", "skate_bail_02.ogg", "skate_bail_03.ogg",
	"skate_grind_lock_01.ogg", "skate_grind_lock_02.ogg",
	"skate_combo_01.ogg", "skate_combo_02.ogg", "skate_combo_03.ogg", "skate_combo_04.ogg",
	"skate_combo_bank.ogg", "skate_combo_drop.ogg",
]

const M1_STREET_FILES := [
	"skate_roll_asphalt_loop.ogg",
	"skate_curb_drop_01.ogg", "skate_curb_drop_02.ogg",
	"skate_stair_clatter_01.ogg", "skate_stair_clatter_02.ogg",
	"skate_board_toss_01.ogg", "skate_board_toss_02.ogg",
	"skate_board_pickup_01.ogg", "skate_board_pickup_02.ogg",
	"amb_cafe_row_front_st_loop.ogg",
	"sfx_campus_class_bell.ogg",
]

const LOOP_FILES := [
	"skate_roll_concrete_loop.ogg",
	"skate_roll_wood_loop.ogg",
	"skate_roll_asphalt_loop.ogg",
	"skate_grind_metal_loop.ogg",
	"skate_grind_stone_loop.ogg",
	"amb_harbor_skatepark_morning.ogg",
	"amb_harbor_skatepark_afternoon.ogg",
	"amb_harbor_skatepark_dusk.ogg",
	"amb_cafe_row_front_st_loop.ogg",
	"mus_skatepark_day_loop.ogg",
]

var streams: Dictionary = {}
var loaded_count: int = 0        # 31 core skatepark streams (kept exact for skatepark_check.gd)
var street_loaded_count: int = 0 # 11 Milestone 1 street-skate & town continuity streams
var music_muted: bool = false
var current_phase: String = "morning"

# Telemetry counters for playtest verification (increment even in headless mode)
var push_plays: int = 0
var wood_land_plays: int = 0
var wood_roll_frames: int = 0
var asphalt_roll_frames: int = 0
var curb_drop_plays: int = 0
var stair_clatter_plays: int = 0
var board_toss_plays: int = 0
var board_pickup_plays: int = 0
var class_bell_plays: int = 0
var combo_step_plays: int = 0
var combo_drop_plays: int = 0
var phase_crossfades: int = 0
var last_one_shot_pitch: float = 1.0

var _roll_concrete: AudioStreamPlayer
var _roll_wood: AudioStreamPlayer
var _roll_asphalt: AudioStreamPlayer
var _grind_metal: AudioStreamPlayer
var _grind_stone: AudioStreamPlayer
var _amb_morning: AudioStreamPlayer
var _amb_golden: AudioStreamPlayer
var _amb_dusk: AudioStreamPlayer
var _amb_cafe_row: AudioStreamPlayer
var _bell_player: AudioStreamPlayer
var _music: AudioStreamPlayer
var _sfx_pool: Array[AudioStreamPlayer] = []
var _sfx_idx: int = 0
var _rr_counter: int = 0
var _rng := RandomNumberGenerator.new()

# Equal-power ambience phase & zone (0 = skatepark, 1 = Cafe Row / Front St) crossfade state
var _amb_from_phase: String = "morning"
var _amb_fade_t: float = 1.0
var _amb_weights: Dictionary = {"morning": 1.0, "golden": 0.0, "dusk": 0.0}
var zone_blend: float = 0.0
var _zone_target: float = 0.0

# Smoothed roll/grind gains & pitch
var _g_roll_conc: float = 0.0
var _g_roll_wood: float = 0.0
var _g_roll_asphalt: float = 0.0
var _g_grind_metal: float = 0.0
var _g_grind_stone: float = 0.0
var _roll_pitch: float = 1.0
var _clatter_duck_t: float = 0.0

# Bail ducking envelope (-4 dB, 150 ms attack, 600 ms release)
var _duck_db: float = 0.0
var _duck_hold_t: float = 0.0

func setup() -> void:
	_rng.seed = 20261217
	Ambience.make_buses()
	streams.clear()
	loaded_count = 0
	street_loaded_count = 0
	for fname in ALL_FILES:
		if _load_stream(fname):
			loaded_count += 1
	for fname in M1_STREET_FILES:
		if _load_stream(fname):
			street_loaded_count += 1

	_roll_concrete = _make_player("RollConcrete", "skate_roll_concrete_loop.ogg", -60.0, "SFX")
	_roll_wood = _make_player("RollWood", "skate_roll_wood_loop.ogg", -60.0, "SFX")
	_roll_asphalt = _make_player("RollAsphalt", "skate_roll_asphalt_loop.ogg", -60.0, "SFX")
	_grind_metal = _make_player("GrindMetal", "skate_grind_metal_loop.ogg", -60.0, "SFX")
	_grind_stone = _make_player("GrindStone", "skate_grind_stone_loop.ogg", -60.0, "SFX")
	_amb_morning = _make_player("AmbMorning", "amb_harbor_skatepark_morning.ogg", -60.0, "Ambience")
	_amb_golden = _make_player("AmbGolden", "amb_harbor_skatepark_afternoon.ogg", -60.0, "Ambience")
	_amb_dusk = _make_player("AmbDusk", "amb_harbor_skatepark_dusk.ogg", -60.0, "Ambience")
	_amb_cafe_row = _make_player("AmbCafeRow", "amb_cafe_row_front_st_loop.ogg", -60.0, "Ambience")
	_bell_player = _make_player("CampusClassBell", "sfx_campus_class_bell.ogg", -3.0, "Ambience")
	_music = _make_player("SkateparkMusic", "mus_skatepark_day_loop.ogg", MUSIC_BASE_DB, "Music")

	for i in range(8):
		var p := AudioStreamPlayer.new()
		p.name = "SfxOneShot_%d" % i
		p.bus = "SFX"
		add_child(p)
		_sfx_pool.append(p)

	if not _is_headless():
		for lp in [_roll_concrete, _roll_wood, _roll_asphalt, _grind_metal, _grind_stone, _amb_morning, _amb_golden, _amb_dusk, _amb_cafe_row]:
			if lp.stream != null:
				lp.play()
		if _music.stream != null and not music_muted:
			_music.play()

	set_day_phase(current_phase, true)

func _load_stream(fname: String) -> bool:
	var p: String = BASE + fname
	if not ResourceLoader.exists(p):
		return false
	var st: AudioStream = load(p) as AudioStream
	if st == null:
		return false
	if LOOP_FILES.has(fname) and st is AudioStreamOggVorbis:
		(st as AudioStreamOggVorbis).loop = true
	streams[fname] = st
	return true

func _is_headless() -> bool:
	return DisplayServer.get_name() == "headless"

func _make_player(nm: String, fname: String, db: float, bus_name: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.name = nm
	p.volume_db = db
	p.bus = bus_name
	if streams.has(fname):
		p.stream = streams[fname]
	add_child(p)
	return p

func _play_one_shot(choices: Array, db: float = -4.0, pitch: float = 1.0) -> void:
	if choices.is_empty():
		return
	last_one_shot_pitch = pitch
	if _is_headless() or _sfx_pool.is_empty():
		return
	var fname: String = str(choices[_rr_counter % choices.size()])
	_rr_counter += 1
	if not streams.has(fname):
		return
	var p: AudioStreamPlayer = _sfx_pool[_sfx_idx % _sfx_pool.size()]
	_sfx_idx += 1
	p.stream = streams[fname]
	p.volume_db = db
	p.pitch_scale = pitch
	p.play()

func set_day_phase(phase: String, immediate: bool = false) -> void:
	if phase == current_phase and not immediate:
		return
	_amb_from_phase = current_phase
	current_phase = phase
	if immediate:
		_amb_fade_t = 1.0
		for k in ["morning", "golden", "dusk"]:
			_amb_weights[k] = 1.0 if k == phase else 0.0
		_apply_ambience_gains()
	else:
		_amb_fade_t = 0.0
		phase_crossfades += 1

func set_zone_blend(target_z: float, immediate: bool = false) -> void:
	_zone_target = clampf(target_z, 0.0, 1.0)
	if immediate:
		zone_blend = _zone_target
		_apply_ambience_gains()

func _apply_ambience_gains() -> void:
	var duck_lin := db_to_linear(_duck_db)
	var g_park := cos(zone_blend * PI * 0.5)
	var g_cafe := sin(zone_blend * PI * 0.5)
	if _amb_morning != null:
		_amb_morning.volume_db = linear_to_db(maxf(float(_amb_weights["morning"]) * g_park * AMB_MAX_GAIN * duck_lin, 0.0001))
	if _amb_golden != null:
		_amb_golden.volume_db = linear_to_db(maxf(float(_amb_weights["golden"]) * g_park * AMB_MAX_GAIN * duck_lin, 0.0001))
	if _amb_dusk != null:
		_amb_dusk.volume_db = linear_to_db(maxf(float(_amb_weights["dusk"]) * g_park * AMB_MAX_GAIN * duck_lin, 0.0001))
	if _amb_cafe_row != null:
		_amb_cafe_row.volume_db = linear_to_db(maxf(g_cafe * AMB_MAX_GAIN * duck_lin, 0.0001))
	if _music != null:
		_music.volume_db = MUSIC_BASE_DB + _duck_db

func _process(delta: float) -> void:
	var dirty := false
	if _amb_fade_t < 1.0:
		_amb_fade_t = minf(1.0, _amb_fade_t + delta / AMB_CROSSFADE_S)
		var g_out := cos(_amb_fade_t * PI * 0.5)
		var g_in := sin(_amb_fade_t * PI * 0.5)
		for k in ["morning", "golden", "dusk"]:
			if k == current_phase:
				_amb_weights[k] = g_in
			elif k == _amb_from_phase:
				_amb_weights[k] = g_out
			else:
				_amb_weights[k] = maxf(0.0, float(_amb_weights[k]) - delta / AMB_CROSSFADE_S)
		dirty = true
	if absf(zone_blend - _zone_target) > 0.001:
		zone_blend = move_toward(zone_blend, _zone_target, delta / AMB_CROSSFADE_S)
		dirty = true
	if _clatter_duck_t > 0.0:
		_clatter_duck_t = maxf(0.0, _clatter_duck_t - delta)
	if _duck_hold_t > 0.0:
		_duck_hold_t = maxf(0.0, _duck_hold_t - delta)
		_duck_db = move_toward(_duck_db, -4.0, (4.0 / 0.15) * delta)
		dirty = true
	elif _duck_db < -0.001:
		_duck_db = move_toward(_duck_db, 0.0, (4.0 / 0.60) * delta)
		dirty = true
	if dirty:
		_apply_ambience_gains()

func toggle_music() -> void:
	music_muted = not music_muted
	if _music == null:
		return
	if music_muted:
		_music.stop()
	elif not _is_headless() and _music.stream != null:
		_music.play()

func _smooth_gain(cur: float, target: float, dt: float, fast_release := false) -> float:
	var tau := 0.04 if target > cur else (0.06 if fast_release else 0.12)
	return lerpf(cur, target, clampf(dt / maxf(tau, 0.001), 0.0, 1.0))

func update_motion(speed: float, grounded: bool, grinding: bool, on_wood: bool = false, stone_grind: bool = false, dt: float = 0.016667, on_asphalt: bool = false) -> void:
	var spd_norm: float = clampf((speed - 0.4) / 10.0, 0.0, 1.0)
	var roll_gain: float = pow(spd_norm, 0.6) * 0.65 if (grounded and not grinding and speed > 0.4) else 0.0
	if _clatter_duck_t > 0.0:
		roll_gain *= db_to_linear(-3.0)
	if on_wood and roll_gain > 0.01:
		wood_roll_frames += 1
	elif on_asphalt and roll_gain > 0.01:
		asphalt_roll_frames += 1
	var in_air := not grounded
	_g_roll_conc = _smooth_gain(_g_roll_conc, 0.0 if (on_wood or on_asphalt) else roll_gain, dt, in_air)
	_g_roll_wood = _smooth_gain(_g_roll_wood, roll_gain if on_wood else 0.0, dt, in_air)
	_g_roll_asphalt = _smooth_gain(_g_roll_asphalt, roll_gain if (on_asphalt and not on_wood) else 0.0, dt, in_air)
	_roll_pitch = lerpf(_roll_pitch, lerpf(0.85, 1.25, spd_norm), clampf(dt / 0.08, 0.0, 1.0))
	if _roll_concrete != null:
		_roll_concrete.volume_db = linear_to_db(maxf(_g_roll_conc, 0.0001))
		_roll_concrete.pitch_scale = _roll_pitch
	if _roll_wood != null:
		_roll_wood.volume_db = linear_to_db(maxf(_g_roll_wood, 0.0001))
		_roll_wood.pitch_scale = _roll_pitch
	if _roll_asphalt != null:
		_roll_asphalt.volume_db = linear_to_db(maxf(_g_roll_asphalt, 0.0001))
		_roll_asphalt.pitch_scale = _roll_pitch
	var grind_gain: float = clampf(0.35 + spd_norm * 0.45, 0.0, 0.85) if grinding else 0.0
	_g_grind_metal = _smooth_gain(_g_grind_metal, 0.0 if stone_grind else grind_gain, dt)
	_g_grind_stone = _smooth_gain(_g_grind_stone, grind_gain if stone_grind else 0.0, dt)
	if _grind_metal != null:
		_grind_metal.volume_db = linear_to_db(maxf(_g_grind_metal, 0.0001))
	if _grind_stone != null:
		_grind_stone.volume_db = linear_to_db(maxf(_g_grind_stone, 0.0001))

func play_curb_drop() -> void:
	curb_drop_plays += 1
	_play_one_shot(["skate_curb_drop_01.ogg", "skate_curb_drop_02.ogg"], -3.0, _rng.randf_range(0.96, 1.04))

func play_stair_clatter(long_stair: bool = false) -> void:
	stair_clatter_plays += 1
	_clatter_duck_t = 0.75 if long_stair else 0.45
	var choices := ["skate_stair_clatter_02.ogg"] if long_stair else ["skate_stair_clatter_01.ogg", "skate_stair_clatter_02.ogg"]
	_play_one_shot(choices, -2.5, _rng.randf_range(0.96, 1.04))

func play_board_toss() -> void:
	board_toss_plays += 1
	_play_one_shot(["skate_board_toss_01.ogg", "skate_board_toss_02.ogg"], -3.5, _rng.randf_range(0.96, 1.04))

func play_board_pickup() -> void:
	board_pickup_plays += 1
	_play_one_shot(["skate_board_pickup_01.ogg", "skate_board_pickup_02.ogg"], -3.5, _rng.randf_range(0.96, 1.04))

func play_class_bell() -> void:
	class_bell_plays += 1
	if _is_headless() or _bell_player == null or _bell_player.stream == null:
		return
	_bell_player.volume_db = -3.0
	_bell_player.play()

func on_park_event(ev: Dictionary, combo_count: int = 1, on_wood: bool = false) -> void:
	var kind: String = str(ev.get("kind", ""))
	match kind:
		"push":
			push_plays += 1
			_play_one_shot(["skate_push_01.ogg", "skate_push_02.ogg", "skate_push_03.ogg", "skate_push_04.ogg"], -5.0, _rng.randf_range(0.96, 1.04))
		"pop":
			_play_one_shot(["skate_ollie_pop_01.ogg", "skate_ollie_pop_02.ogg", "skate_ollie_pop_03.ogg"], -3.5, _rng.randf_range(0.98, 1.02))
		"land":
			var p_var := _rng.randf_range(0.96, 1.04)
			if on_wood:
				wood_land_plays += 1
				_play_one_shot(["skate_land_wood_01.ogg", "skate_land_wood_02.ogg"], -3.0, p_var)
			else:
				_play_one_shot(["skate_land_concrete_01.ogg", "skate_land_concrete_02.ogg", "skate_land_concrete_03.ogg"], -3.0, p_var)
			if combo_count >= 2:
				var step_idx: int = clampi(combo_count - 1, 1, 4)
				var lift_db: float = minf(float(step_idx - 1), 3.0)
				combo_step_plays += 1
				_play_one_shot(["skate_combo_0%d.ogg" % step_idx], -6.5 + lift_db, 1.0)
		"grind_start":
			_play_one_shot(["skate_grind_lock_01.ogg", "skate_grind_lock_02.ogg"], -3.5, _rng.randf_range(0.97, 1.03))
		"combo_bank":
			_play_one_shot(["skate_combo_bank.ogg"], -4.0, 1.0)
		"bail":
			_duck_hold_t = 0.20
			_play_one_shot(["skate_bail_01.ogg", "skate_bail_02.ogg", "skate_bail_03.ogg"], -2.5, _rng.randf_range(0.96, 1.04))
			if combo_count > 1:
				combo_drop_plays += 1
				_play_one_shot(["skate_combo_drop.ogg"], -5.5, 1.0)
