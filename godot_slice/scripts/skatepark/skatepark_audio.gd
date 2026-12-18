class_name SkateparkAudio
extends Node

## MELON DIABLO's 31-clip "A Day at the Skatepark" audio controller (Dec 17 2026).
## Headless-safe: loads all 31 Ogg Vorbis streams cleanly without throwing in --headless mode.
## Handles speed-scaled concrete/wood wheel roll loops, metal/stone grind loops,
## one-shot pools (push, ollie pop, landings, bails, grind locks), 6 combo chimes,
## equal-power coastal ambience crossfade (morning/golden/dusk), and 32-bar music loop.

const BASE := "res://assets/audio/skatepark/"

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

const LOOP_FILES := [
	"skate_roll_concrete_loop.ogg",
	"skate_roll_wood_loop.ogg",
	"skate_grind_metal_loop.ogg",
	"skate_grind_stone_loop.ogg",
	"amb_harbor_skatepark_morning.ogg",
	"amb_harbor_skatepark_afternoon.ogg",
	"amb_harbor_skatepark_dusk.ogg",
	"mus_skatepark_day_loop.ogg",
]

var streams: Dictionary = {}
var loaded_count: int = 0
var music_muted: bool = false
var current_phase: String = "morning"

var _roll_concrete: AudioStreamPlayer
var _roll_wood: AudioStreamPlayer
var _grind_metal: AudioStreamPlayer
var _grind_stone: AudioStreamPlayer
var _amb_morning: AudioStreamPlayer
var _amb_golden: AudioStreamPlayer
var _amb_dusk: AudioStreamPlayer
var _music: AudioStreamPlayer
var _sfx_pool: Array[AudioStreamPlayer] = []
var _sfx_idx: int = 0
var _rr_counter: int = 0

func setup() -> void:
	streams.clear()
	loaded_count = 0
	for fname in ALL_FILES:
		var p: String = BASE + fname
		if ResourceLoader.exists(p):
			var st: AudioStream = load(p) as AudioStream
			if st != null:
				if LOOP_FILES.has(fname) and st is AudioStreamOggVorbis:
					(st as AudioStreamOggVorbis).loop = true
				streams[fname] = st
				loaded_count += 1

	_roll_concrete = _make_player("RollConcrete", "skate_roll_concrete_loop.ogg", -60.0)
	_roll_wood = _make_player("RollWood", "skate_roll_wood_loop.ogg", -60.0)
	_grind_metal = _make_player("GrindMetal", "skate_grind_metal_loop.ogg", -60.0)
	_grind_stone = _make_player("GrindStone", "skate_grind_stone_loop.ogg", -60.0)
	_amb_morning = _make_player("AmbMorning", "amb_harbor_skatepark_morning.ogg", -60.0)
	_amb_golden = _make_player("AmbGolden", "amb_harbor_skatepark_afternoon.ogg", -60.0)
	_amb_dusk = _make_player("AmbDusk", "amb_harbor_skatepark_dusk.ogg", -60.0)
	_music = _make_player("SkateparkMusic", "mus_skatepark_day_loop.ogg", -10.0)

	for i in range(6):
		var p := AudioStreamPlayer.new()
		p.name = "SfxOneShot_%d" % i
		add_child(p)
		_sfx_pool.append(p)

	if not _is_headless():
		for lp in [_roll_concrete, _roll_wood, _grind_metal, _grind_stone, _amb_morning, _amb_golden, _amb_dusk]:
			if lp.stream != null:
				lp.play()
		if _music.stream != null and not music_muted:
			_music.play()

	set_day_phase(current_phase)

func _is_headless() -> bool:
	return DisplayServer.get_name() == "headless"

func _make_player(nm: String, fname: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.name = nm
	p.volume_db = db
	if streams.has(fname):
		p.stream = streams[fname]
	add_child(p)
	return p

func _play_one_shot(choices: Array, db: float = -4.0, pitch: float = 1.0) -> void:
	if _is_headless() or choices.is_empty() or _sfx_pool.is_empty():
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

func set_day_phase(phase: String) -> void:
	current_phase = phase
	# Equal-power linear gains per MELON DIABLO's wiring note
	var g_m: float = 1.0 if phase == "morning" else 0.0
	var g_g: float = 1.0 if phase == "golden" else 0.0
	var g_d: float = 1.0 if phase == "dusk" else 0.0
	if _amb_morning != null:
		_amb_morning.volume_db = linear_to_db(maxf(g_m * 0.55, 0.0001))
	if _amb_golden != null:
		_amb_golden.volume_db = linear_to_db(maxf(g_g * 0.55, 0.0001))
	if _amb_dusk != null:
		_amb_dusk.volume_db = linear_to_db(maxf(g_d * 0.55, 0.0001))

func toggle_music() -> void:
	music_muted = not music_muted
	if _music == null:
		return
	if music_muted:
		_music.stop()
	elif not _is_headless() and _music.stream != null:
		_music.play()

func update_motion(speed: float, grounded: bool, grinding: bool, on_wood: bool = false, stone_grind: bool = false) -> void:
	var spd_norm: float = clampf((speed - 0.4) / 10.0, 0.0, 1.0)
	var roll_gain: float = spd_norm * 0.65 if (grounded and not grinding and speed > 0.4) else 0.0
	if _roll_concrete != null:
		_roll_concrete.volume_db = linear_to_db(maxf(0.0 if on_wood else roll_gain, 0.0001))
		_roll_concrete.pitch_scale = lerpf(0.85, 1.25, spd_norm)
	if _roll_wood != null:
		_roll_wood.volume_db = linear_to_db(maxf(roll_gain if on_wood else 0.0, 0.0001))
		_roll_wood.pitch_scale = lerpf(0.85, 1.25, spd_norm)
	var grind_gain: float = clampf(0.35 + spd_norm * 0.45, 0.0, 0.85) if grinding else 0.0
	if _grind_metal != null:
		_grind_metal.volume_db = linear_to_db(maxf(0.0 if stone_grind else grind_gain, 0.0001))
	if _grind_stone != null:
		_grind_stone.volume_db = linear_to_db(maxf(grind_gain if stone_grind else 0.0, 0.0001))

func on_park_event(ev: Dictionary, combo_count: int = 1, on_wood: bool = false) -> void:
	var kind: String = str(ev.get("kind", ""))
	match kind:
		"push":
			_play_one_shot(["skate_push_01.ogg", "skate_push_02.ogg", "skate_push_03.ogg", "skate_push_04.ogg"], -5.0)
		"pop":
			_play_one_shot(["skate_ollie_pop_01.ogg", "skate_ollie_pop_02.ogg", "skate_ollie_pop_03.ogg"], -3.5)
		"land":
			if on_wood:
				_play_one_shot(["skate_land_wood_01.ogg", "skate_land_wood_02.ogg"], -3.0)
			else:
				_play_one_shot(["skate_land_concrete_01.ogg", "skate_land_concrete_02.ogg", "skate_land_concrete_03.ogg"], -3.0)
			var step_idx: int = clampi(combo_count, 1, 4)
			_play_one_shot(["skate_combo_0%d.ogg" % step_idx], -6.5)
		"grind_start":
			_play_one_shot(["skate_grind_lock_01.ogg", "skate_grind_lock_02.ogg"], -3.5)
		"combo_bank":
			_play_one_shot(["skate_combo_bank.ogg"], -4.0)
		"bail":
			_play_one_shot(["skate_bail_01.ogg", "skate_bail_02.ogg", "skate_bail_03.ogg"], -2.5)
			if combo_count > 1:
				_play_one_shot(["skate_combo_drop.ogg"], -5.5)
