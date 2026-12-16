extends Node3D
## SkateRig: target node for the skate_gen AnimationLibrary (skatepipe, MIT).
## Tracks drive RootMotion / Board / FootSocket_L/R / Rider transforms plus these three members.

signal skate_event(name: String)

## Foot IK blend the clip asks for: 1.0 riding, 0.3 during flips, 0.0 in bails (WORLD_ART 3.5).
@export var ik_weight: float = 1.0
## Grind / manual balance in -1..1 (0 = centered).
@export var balance: float = 0.0

var events_seen: PackedStringArray = PackedStringArray()


func _on_skate_event(event_name: String) -> void:
	events_seen.append(event_name)
	skate_event.emit(event_name)
