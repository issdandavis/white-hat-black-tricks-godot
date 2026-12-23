class_name Ambience
extends Node
## Generated ambient sound (see tools/make_audio.py): city by day, crickets at
## night, washers in the laundromat, cafe murmur, neon buzz, the bus engine,
## and Jules's radio. 3D emitters fade with distance from the camera.

var day_player: AudioStreamPlayer
var night_player: AudioStreamPlayer
var radio: AudioStreamPlayer3D
var engine: AudioStreamPlayer3D
var chime: AudioStreamPlayer3D
var sfx: AudioStreamPlayer
# v6 step 4: MELON DIABLO's audio (audio-work/README.md): block theme, bus sounds, interiors
var music_day: AudioStreamPlayer      # harbor_end_jaunt: the playful Cafe Row theme
var music_night: AudioStreamPlayer    # night_town (first pass): soft, only late on the block
var bus_arrive: AudioStreamPlayer3D
var bus_depart: AudioStreamPlayer3D
var _music_gain := 0.0
var bus_log: Array[String] = []     # "arrive@1422" etc. (the smoke test reads it)

func bus_event(kind: String, minute: float) -> void:
	bus_log.append("%s@%d" % [kind, int(minute)])
	(bus_arrive if kind == "arrive" else bus_depart).play()
const BUSES := {"Music": -6.0, "Ambience": -3.0, "SFX": 0.0, "UI": -2.0}

static func make_buses() -> void:
	for b in BUSES:
		if AudioServer.get_bus_index(b) == -1:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, b)
			AudioServer.set_bus_send(i, "Master")
			AudioServer.set_bus_volume_db(i, BUSES[b])

static func ogg_loop(path: String) -> AudioStream:
	var s: AudioStream = load(path)
	if s is AudioStreamOggVorbis:
		s = s.duplicate()
		(s as AudioStreamOggVorbis).loop = true
	return s

static func looped(path: String) -> AudioStreamWAV:
	var s: AudioStreamWAV = load(path)
	if s == null:
		return null
	s = s.duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_begin = 0
	s.loop_end = int(s.get_length() * s.mix_rate)
	return s

func _emitter(parent: Node3D, path: String, pos: Vector3, db: float, max_d: float, loop := true) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	if path.ends_with(".ogg"):
		p.stream = ogg_loop(path) if loop else load(path)
	else:
		p.stream = looped(path) if loop else load(path)
	p.bus = "Ambience" if loop else "SFX"
	p.volume_db = db
	p.max_distance = max_d
	p.unit_size = 4.0
	p.position = pos
	parent.add_child(p)
	if loop:
		p.play()
	return p

func setup(world: WorldBuilder, parent: Node3D) -> void:
	make_buses()
	day_player = AudioStreamPlayer.new()
	day_player.stream = looped("res://audio/city_day.wav")
	day_player.bus = "Ambience"
	add_child(day_player)
	night_player = AudioStreamPlayer.new()
	night_player.stream = looped("res://audio/night.wav")
	night_player.bus = "Ambience"
	add_child(night_player)
	day_player.play()
	night_player.play()
	# v6: MELON DIABLO's new interiors (-26 LUFS loops, so a bit more gain than the old WAVs)
	_emitter(parent, "res://audio/ambience/amb_laundromat_interior.ogg", world.sound_spots["laundromat"], 2.0, 18.0)
	_emitter(parent, "res://audio/ambience/amb_cafe_interior.ogg", world.sound_spots["cafe"], 1.0, 18.0)
	_emitter(parent, "res://audio/neon_buzz.wav", world.sound_spots["neon"], -14.0, 9.0)
	radio = _emitter(parent, "res://audio/apartment_radio.wav", world.sound_spots["radio"], -8.0, 14.0)
	engine = _emitter(world.refs["bus"], "res://audio/sfx/bus/bus_idle_loop.ogg", Vector3(0, 1, 0), 2.0, 34.0)
	chime = _emitter(world.refs["bus"], "res://audio/bus_chime.wav", Vector3(0, 2, 1.3), 0.0, 40.0, false)   # stop-request ding
	bus_arrive = _emitter(world.refs["bus"], "res://audio/sfx/bus/bus_arrive.ogg", Vector3(0, 1.5, 1.3), 2.0, 60.0, false)
	bus_depart = _emitter(world.refs["bus"], "res://audio/sfx/bus/bus_depart.ogg", Vector3(0, 1.5, 1.3), 2.0, 60.0, false)
	sfx = AudioStreamPlayer.new()
	sfx.bus = "SFX"
	add_child(sfx)
	music_day = AudioStreamPlayer.new()
	music_day.stream = ogg_loop("res://audio/music/harbor_end_jaunt.ogg")
	music_day.bus = "Music"
	music_day.volume_db = -60.0
	add_child(music_day)
	music_night = AudioStreamPlayer.new()
	music_night.stream = ogg_loop("res://audio/music/night_town.ogg")
	music_night.bus = "Music"
	music_night.volume_db = -60.0
	add_child(music_night)
	music_day.play()
	music_night.play()

## Block theme by day on Cafe Row, the soft night tune late, nothing elsewhere.
## Heavy story beats fade the music out and leave the room sound (MELON's darkness rule).
func set_music(minute: float, on_block: bool, heavy: float, delta: float) -> void:
	var want := 0.0
	if on_block and heavy < 0.05:
		want = 1.0
	_music_gain = move_toward(_music_gain, want, delta / 2.5)
	var day := 1.0 if minute >= 7 * 60 and minute < 21 * 60 else 0.0
	var night := 1.0 if minute >= 21 * 60 + 30 or minute < 5 * 60 else 0.0
	music_day.volume_db = linear_to_db(maxf(0.0005, _music_gain * day * 0.9))
	music_night.volume_db = linear_to_db(maxf(0.0005, _music_gain * night * 0.45))

func set_daylight(d: float) -> void:
	day_player.volume_db = linear_to_db(clampf(0.05 + 0.55 * d, 0.001, 1.0))
	night_player.volume_db = linear_to_db(clampf(0.5 * (1.0 - d), 0.001, 1.0))

func set_radio(on: bool) -> void:
	if on and not radio.playing:
		radio.play()
	elif not on:
		radio.stop()

## One of several takes at random, never the same one twice in a row (MELON's README rule).
var _last_take := {}
func play_take(prefix: String, takes: int, db := -4.0) -> void:
	var i := randi_range(1, takes)
	if takes > 1 and i == int(_last_take.get(prefix, 0)):
		i = i % takes + 1
	_last_take[prefix] = i
	play("%s_%d.ogg" % [prefix, i], db)

func play(path: String, db := -4.0) -> void:
	sfx.stream = load(path)
	sfx.volume_db = db
	sfx.play()
