class_name HarborAudio
extends Node
## Drop-in audio director for White Hat, Black Tricks (MELON DIABLO's first audio pass).
## NEW FILE: it does not touch any existing script. Wire it up as an Autoload (name it "HarborAudio"),
## or add_child(HarborAudio.new()) from main.gd. See audio/AUDIO_PLAN.md for the hook-up list.
##
## Buses (created at runtime if missing, so no .tres is required):
##   Master
##    |- Music     (-6 dB)  campus_day / night_town / campusos_tension loops + stingers
##    |- Ambience  (-3 dB)  waterfront, quad, CampusOS room bed (and the existing city/cafe/etc loops)
##    |- SFX       ( 0 dB)  world one-shots
##    |- UI        (-2 dB)  CampusOS terminal + menus
##    '- Voice     ( 0 dB)  reserved for future VO

const MUSIC_DIR := "res://audio/music/"
const SFX_DIR := "res://audio/sfx/"
const AMB_DIR := "res://audio/ambience/"

const BUSES := {
	"Music": -6.0,
	"Ambience": -3.0,
	"SFX": 0.0,
	"UI": -2.0,
	"Voice": 0.0,
}

var current_music := ""
var _music_a: AudioStreamPlayer
var _music_b: AudioStreamPlayer
var _active: AudioStreamPlayer
var _music_tween: Tween
var _duck_tween: Tween
var _pool: Array[AudioStreamPlayer] = []
var _amb: Dictionary = {}          # name -> AudioStreamPlayer
var _cache: Dictionary = {}
var _lowpass: AudioEffectLowPassFilter
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.randomize()
	ensure_buses()
	_music_a = _make_player("Music")
	_music_b = _make_player("Music")
	_active = _music_a
	for i in 10:
		_pool.append(_make_player("UI"))

# ---------------------------------------------------------------- setup
static func ensure_buses() -> void:
	for bus_name in BUSES:
		if AudioServer.get_bus_index(bus_name) == -1:
			AudioServer.add_bus()
			var idx := AudioServer.bus_count - 1
			AudioServer.set_bus_name(idx, bus_name)
			AudioServer.set_bus_send(idx, "Master")
			AudioServer.set_bus_volume_db(idx, BUSES[bus_name])

func _make_player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p

func _get_stream(path: String, looped := false) -> AudioStream:
	var key := path + ("#loop" if looped else "")
	if _cache.has(key):
		return _cache[key]
	if not ResourceLoader.exists(path):
		push_warning("HarborAudio: missing " + path)
		return null
	var s: AudioStream = load(path)
	if looped and s is AudioStreamOggVorbis:
		s = s.duplicate()
		(s as AudioStreamOggVorbis).loop = true
	_cache[key] = s
	return s

# ---------------------------------------------------------------- music
## Which loop should play right now? daylight is Clock/DayNight.daylight() (0..1).
static func music_for(daylight: float, campusos_open: bool) -> String:
	if campusos_open:
		return "campusos_tension"
	return "campus_day" if daylight > 0.35 else "night_town"

func play_music(track: String, fade := 2.0, db := 0.0) -> void:
	if track == current_music:
		return
	current_music = track
	var s := _get_stream(MUSIC_DIR + track + ".ogg", true)
	if s == null:
		return
	var old := _active
	var nxt := _music_b if _active == _music_a else _music_a
	_active = nxt
	nxt.stream = s
	nxt.volume_db = -60.0
	nxt.play()
	if _music_tween:
		_music_tween.kill()
	_music_tween = create_tween().set_parallel(true)
	_music_tween.tween_property(nxt, "volume_db", db, fade)
	if old.playing:
		_music_tween.tween_property(old, "volume_db", -60.0, fade)
		_music_tween.chain().tween_callback(old.stop)

func stop_music(fade := 2.0) -> void:
	current_music = ""
	if _music_tween:
		_music_tween.kill()
	_music_tween = create_tween()
	_music_tween.tween_property(_active, "volume_db", -60.0, fade)
	_music_tween.tween_callback(_active.stop)

## One-shot music sting (discovery, mission complete, caught, access granted). Ducks the loop under it.
func play_stinger(stinger: String, duck_db := -9.0) -> void:
	var s := _get_stream(MUSIC_DIR + "stinger_" + stinger + ".ogg")
	if s == null:
		return
	var p := _free_player()
	p.bus = "SFX"
	p.stream = s
	p.volume_db = 0.0
	p.pitch_scale = 1.0
	p.play()
	var bus := AudioServer.get_bus_index("Music")
	if _duck_tween:
		_duck_tween.kill()
	var base: float = BUSES["Music"]
	_duck_tween = create_tween()
	_duck_tween.tween_method(func(v: float): AudioServer.set_bus_volume_db(bus, v), AudioServer.get_bus_volume_db(bus), base + duck_db, 0.25)
	_duck_tween.tween_interval(maxf(s.get_length() - 1.2, 0.5))
	_duck_tween.tween_method(func(v: float): AudioServer.set_bus_volume_db(bus, v), base + duck_db, base, 1.5)

## Muffle the music while a UI screen (CampusOS, map) is up: true = low-pass, false = open.
func muffle_music(on: bool, hz := 1800.0, secs := 0.35) -> void:
	var bus := AudioServer.get_bus_index("Music")
	if _lowpass == null:
		_lowpass = AudioEffectLowPassFilter.new()
		_lowpass.cutoff_hz = 20000.0
		AudioServer.add_bus_effect(bus, _lowpass)
	var tw := create_tween()
	tw.tween_property(_lowpass, "cutoff_hz", hz if on else 20000.0, secs)

# ---------------------------------------------------------------- SFX / UI
func _free_player() -> AudioStreamPlayer:
	for p in _pool:
		if not p.playing:
			return p
	return _pool[0]

## Play a file from audio/sfx by base name, e.g. play_sfx("ui_login_success").
func play_sfx(sfx_name: String, db := 0.0, bus := "UI", pitch_jitter := 0.0) -> void:
	var s := _get_stream(SFX_DIR + sfx_name + ".ogg")
	if s == null:
		return
	var p := _free_player()
	p.bus = bus
	p.stream = s
	p.volume_db = db
	p.pitch_scale = 1.0 + _rng.randf_range(-pitch_jitter, pitch_jitter)
	p.play()

## Keystroke in the CampusOS input line: random one of 4 clicks with slight pitch jitter.
func play_key(kind := "") -> void:
	match kind:
		"enter": play_sfx("ui_key_enter")
		"backspace": play_sfx("ui_key_backspace")
		_: play_sfx("ui_key_click_%d" % _rng.randi_range(1, 4), 0.0, "UI", 0.04)

# ---------------------------------------------------------------- ambience beds
## Start/stop a looping bed from audio/ambience (names without amb_ prefix / .ogg), e.g. "harbor_waterfront".
func set_ambience(bed: String, on: bool, db := 0.0, fade := 1.5) -> void:
	if on:
		if not _amb.has(bed):
			var s := _get_stream(AMB_DIR + "amb_" + bed + ".ogg", true)
			if s == null:
				return
			var p := _make_player("Ambience")
			p.stream = s
			p.volume_db = -60.0
			_amb[bed] = p
		var pl: AudioStreamPlayer = _amb[bed]
		if not pl.playing:
			pl.play()
		create_tween().tween_property(pl, "volume_db", db, fade)
	elif _amb.has(bed):
		var pl2: AudioStreamPlayer = _amb[bed]
		var tw := create_tween()
		tw.tween_property(pl2, "volume_db", -60.0, fade)
		tw.tween_callback(pl2.stop)
