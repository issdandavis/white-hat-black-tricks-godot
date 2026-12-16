extends Control
## EXAMPLE ONLY (Graphy 2, Dec 5 2026). Not in godot_slice; Gamer Grok copies/adapts it.
## Plays the Moving Day still panels with a slow pan + gentle zoom. Panel masters are 2208x1242 (1.15x of 1920x1080),
## shown inside a 1920x1080 clip box, so the pan never reveals an edge. Works at any window size (Control scales).
##
## Scene: Control (this script, clip_contents = true, size 1920x1080, anchors full rect)
##          TextureRect "Art"  (stretch_mode = KEEP, expand_mode = IGNORE_SIZE, mouse_filter = IGNORE)

@onready var art: TextureRect = $Art
const MASTER := Vector2(2208, 1242)
const VIEW := Vector2(1920, 1080)

## Each beat: texture, start/end normalised crop centre (0..1 of the master), start/end zoom (1.0 = 1920x1080 window), seconds, ease
## "cut" in = hard cut (jokes), "fade" in = 0.5 s cross-fade (place changes)
var beats := [
	{"tex": "res://art/cutscenes/panel_01_wide_arrival_2208x1242.png", "from": Vector2(0.43, 0.5), "to": Vector2(0.57, 0.5), "z0": 1.0, "z1": 1.06, "t": 9.0, "in": "fade", "hold_for_input": false},
	{"tex": "res://art/cutscenes/panel_06_couch_jam_2208x1242.png",   "from": Vector2(0.50, 0.5), "to": Vector2(0.50, 0.5), "z0": 1.0, "z1": 1.08, "t": 0.7, "in": "cut", "punch": true, "hold_for_input": true},
	{"tex": "res://art/cutscenes/panel_08_landing_hold_2208x1242.png", "from": Vector2(0.52, 0.5), "to": Vector2(0.49, 0.5), "z0": 1.0, "z1": 1.03, "t": 14.0, "in": "fade", "hold_for_input": true, "no_autoadvance": true},
]
signal beat_finished(index: int)
var _tween: Tween

func play_beat(i: int) -> void:
	var b: Dictionary = beats[i]
	art.texture = load(b["tex"])
	art.size = MASTER
	art.pivot_offset = MASTER * 0.5
	if b["in"] == "fade":
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.5)
	else:
		modulate.a = 1.0
	_apply(b["from"], b["z0"])
	if _tween: _tween.kill()
	_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_method(func(v: float): _apply(b["from"].lerp(b["to"], v), lerpf(b["z0"], b["z1"], v)), 0.0, 1.0, b["t"])
	await _tween.finished
	beat_finished.emit(i)   # panel 8 (no_autoadvance) just keeps holding; the choice UI sits on top and decides what happens next

## centre = normalised crop centre on the master, zoom = how far in (1.0 = whole 1920x1080 window of the master)
func _apply(centre: Vector2, zoom: float) -> void:
	art.scale = Vector2.ONE * zoom
	# the pan can only go as far as the 1.15x spare room allows at this zoom
	var c := centre * MASTER
	var half := VIEW * 0.5 / zoom
	c = c.clamp(half, MASTER - half)
	art.position = VIEW * 0.5 - (c - MASTER * 0.5) * zoom - MASTER * 0.5
