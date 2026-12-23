extends Node3D
## SALTWATER DECKS skate shop prefab (Graphy 2). Night toggle: N key in play, or call set_night(true/false).
@export var night := false:
	set(v):
		night = v
		_apply()

func _ready() -> void:
	_apply()

func _apply() -> void:
	var nl := get_node_or_null("NightLights")
	if nl: nl.visible = night
	var st := get_node_or_null("StreetLamp_Sodium")
	if st: st.visible = night

func set_night(on: bool) -> void:
	night = on

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_N:
		set_night(not night)
