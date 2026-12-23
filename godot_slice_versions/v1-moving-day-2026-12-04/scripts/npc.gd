class_name TownNPC
extends Node3D
## A townsperson with their own day (Sims-style schedule). They walk between
## named spots on the block. GUARDRAIL: targets only ever come from the
## schedule table, never from the player's position, so nobody follows or
## stalks Jules.

var npc_name := ""
var schedule: Array = []        # [[minute_of_day, spot_name, line_when_talked_to], ...] sorted
var spots: Dictionary = {}
var speed := 2.2
var model: PersonModel

var _current_spot := ""
var _path: Array[Vector3] = []
var _hidden_here := false

func setup(n: String, sched: Array, spot_table: Dictionary, look: Dictionary, spd := 2.2) -> TownNPC:
	npc_name = n
	schedule = sched
	spots = spot_table
	speed = spd
	model = PersonModel.new()
	model.display_name = n
	for k in look:
		model.set(k, look[k])
	model.build()
	add_child(model)
	return self

func entry_for(minute: float) -> Array:
	var e: Array = schedule[schedule.size() - 1]   # wraps from previous day
	for s in schedule:
		if minute >= s[0]:
			e = s
	return e

func current_line(minute: float) -> String:
	var e := entry_for(minute)
	return e[2] if e.size() > 2 else "Hey."

func target_spot(minute: float) -> String:
	return entry_for(minute)[1]

## Snap to wherever the schedule says they'd be right now (used at load / time skip).
func place_at(minute: float) -> void:
	_current_spot = target_spot(minute)
	position = spots[_current_spot]["pos"]
	_path.clear()
	_hidden_here = spots[_current_spot]["hidden"]
	visible = not _hidden_here

func tick(delta: float, minute: float) -> void:
	var want := target_spot(minute)
	if want != _current_spot and _path.is_empty():
		_plan_route(_current_spot, want)
		_current_spot = want
		visible = true
	var moving := 0.0
	if not _path.is_empty():
		var next: Vector3 = _path[0]
		var to := next - position
		var step := speed * delta
		if to.length() <= step:
			position = next
			_path.pop_front()
			if _path.is_empty():
				_hidden_here = spots[_current_spot]["hidden"]
				visible = not _hidden_here
		else:
			position += to.normalized() * step
			var flat := Vector2(to.x, to.z)
			if flat.length() > 0.01:
				model.rotation.y = lerp_angle(model.rotation.y, atan2(to.x, to.z), 10.0 * delta)
		moving = speed
	model.animate(delta, moving)

func _plan_route(from: String, to: String) -> void:
	_path.clear()
	if from != "" and spots.has(from):
		var ex: Array = spots[from]["exits"].duplicate()
		ex.reverse()
		for p in ex:
			_path.append(p)
	for p in spots[to]["exits"]:
		_path.append(p)
	_path.append(spots[to]["pos"])

func is_moving() -> bool:
	return not _path.is_empty()
