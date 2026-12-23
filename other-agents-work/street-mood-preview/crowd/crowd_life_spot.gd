@tool
class_name CrowdLifeSpot
extends Node3D
## AC-style "crowd station" / smart object: a tagged ambient-life slot on the street.
## Place it as a child of the crowd frame (the tilted street node). Its local +Z is the
## direction the occupant FACES (shop window, the street, the partner). Y is ignored: the
## crowd grounds occupants on the sidewalk itself.
## Graphy 2 · White Hat, Black Tricks · Dec 2026 · original code, no third-party assets.

enum SpotType { WINDOW_SHOP, CHAT_PAIR, LEAN_CURB, AWNING_SHELTER, PHONE_PAUSE }
const TYPE_NAMES := ["WINDOW_SHOP", "CHAT_PAIR", "LEAN_CURB", "AWNING_SHELTER", "PHONE_PAUSE"]
const GIZMO_COLORS := [Color(0.95, 0.75, 0.25), Color(0.35, 0.85, 1.0), Color(0.6, 0.9, 0.4), Color(0.85, 0.45, 0.95), Color(1.0, 0.45, 0.4)]

@export var spot_type: SpotType = SpotType.WINDOW_SHOP:
	set(v):
		spot_type = v
		_refresh_gizmo()
## Seconds an occupant stays (random in [min, max]).
@export var dwell_min := 6.0
@export var dwell_max := 16.0
## CHAT_PAIR: distance between the two people (they stand on this node's local X axis and face each other).
@export var pair_spacing := 1.1
## Fill this spot with NPCs when the crowd spawns (good for hero shots and set dressing).
@export var start_occupied := false
## Height (m above the sidewalk) Tier 0 heads look at, e.g. the middle of a display window.
@export var look_height := 1.35
## Other agents may not claim this spot for this long after it empties (keeps spots from flickering).
@export var cooldown_s := 3.0

var _occupants: Array = [null, null]
var _cool := 0.0
var _gizmo: MeshInstance3D

func slot_count() -> int:
	return 2 if spot_type == SpotType.CHAT_PAIR else 1

func type_name() -> String:
	return TYPE_NAMES[spot_type]

func free_slots() -> int:
	var n := 0
	for i in slot_count():
		if _occupants[i] == null:
			n += 1
	return n

func is_claimable() -> bool:
	return _cool <= 0.0 and free_slots() > 0

## Lock a slot for agent (occupancy lock). Returns the slot index or -1.
func claim(agent: Object, want_slot := -1) -> int:
	if want_slot >= 0:
		if want_slot < slot_count() and _occupants[want_slot] == null:
			_occupants[want_slot] = agent
			return want_slot
		return -1
	for i in slot_count():
		if _occupants[i] == null:
			_occupants[i] = agent
			return i
	return -1

func release(agent: Object) -> void:
	for i in slot_count():
		if _occupants[i] == agent:
			_occupants[i] = null
	if free_slots() == slot_count():
		_cool = cooldown_s

func occupant(i: int) -> Object:
	return _occupants[i] if i < slot_count() else null

func partner_of(agent: Object) -> Object:
	if spot_type != SpotType.CHAT_PAIR:
		return null
	if _occupants[0] == agent:
		return _occupants[1]
	if _occupants[1] == agent:
		return _occupants[0]
	return null

func tick(dt: float) -> void:
	if _cool > 0.0:
		_cool -= dt

## Slot transform in the parent crowd frame: returns [Vector2(x, z), facing_yaw].
func slot_in_frame(frame_inv: Transform3D, i: int) -> Array:
	var t := frame_inv * global_transform
	var o := t.origin
	var fwd := t.basis.z
	var right := t.basis.x
	if spot_type == SpotType.CHAT_PAIR:
		var s := -1.0 if i == 0 else 1.0
		o += right.normalized() * s * pair_spacing * 0.5
		fwd = -right * s      # face the partner
	return [Vector2(o.x, o.z), atan2(fwd.x, fwd.z)]

func _ready() -> void:
	_refresh_gizmo()

func _refresh_gizmo() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	if _gizmo == null:
		_gizmo = MeshInstance3D.new()
		add_child(_gizmo)     # no owner: never saved into the scene
	var m := CylinderMesh.new()
	m.top_radius = 0.0; m.bottom_radius = 0.18; m.height = 0.45
	_gizmo.mesh = m
	_gizmo.rotation_degrees = Vector3(90, 0, 0)
	_gizmo.position = Vector3(0, 0.25, 0.2)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = GIZMO_COLORS[spot_type]
	_gizmo.material_override = mat
