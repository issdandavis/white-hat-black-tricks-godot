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
	p.stream = looped(path) if loop else load(path)
	p.volume_db = db
	p.max_distance = max_d
	p.unit_size = 4.0
	p.position = pos
	parent.add_child(p)
	if loop:
		p.play()
	return p

func setup(world: WorldBuilder, parent: Node3D) -> void:
	day_player = AudioStreamPlayer.new()
	day_player.stream = looped("res://audio/city_day.wav")
	add_child(day_player)
	night_player = AudioStreamPlayer.new()
	night_player.stream = looped("res://audio/night.wav")
	add_child(night_player)
	day_player.play()
	night_player.play()
	_emitter(parent, "res://audio/laundromat.wav", world.sound_spots["laundromat"], -4.0, 16.0)
	_emitter(parent, "res://audio/cafe.wav", world.sound_spots["cafe"], -6.0, 16.0)
	_emitter(parent, "res://audio/neon_buzz.wav", world.sound_spots["neon"], -14.0, 9.0)
	radio = _emitter(parent, "res://audio/apartment_radio.wav", world.sound_spots["radio"], -8.0, 14.0)
	engine = _emitter(world.refs["bus"], "res://audio/bus_engine.wav", Vector3(0, 1, 0), -2.0, 30.0)
	chime = _emitter(world.refs["bus"], "res://audio/bus_chime.wav", Vector3(0, 2, 1.3), 0.0, 40.0, false)
	sfx = AudioStreamPlayer.new()
	add_child(sfx)

func set_daylight(d: float) -> void:
	day_player.volume_db = linear_to_db(clampf(0.05 + 0.55 * d, 0.001, 1.0))
	night_player.volume_db = linear_to_db(clampf(0.5 * (1.0 - d), 0.001, 1.0))

func set_radio(on: bool) -> void:
	if on and not radio.playing:
		radio.play()
	elif not on:
		radio.stop()

func play(path: String, db := -4.0) -> void:
	sfx.stream = load(path)
	sfx.volume_db = db
	sfx.play()
