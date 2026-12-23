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
var hold := false            # a scripted beat is borrowing them (they resume their own schedule after)
var talk_timer := 0.0
var smart_uses: Array = []   # Dec 9: smart-object uses on arrival ({day, minute, spot, object, verb, anim}), newest last

func setup(n: String, sched: Array, spot_table: Dictionary, look: Dictionary, spd := 2.2) -> TownNPC:
	npc_name = n
	schedule = sched
	spots = spot_table
	speed = spd
	model = PersonModel.create(look)   # v6: Mara gets the detailed 3D model (HeroModel) when allowed
	model.display_name = n
	model.build()
	add_child(model)
	return self

## One-off scripted days that replace part of the normal routine, e.g. Mara on
## the landing for Moving Day. Each: {"day": 1, "from": min, "to": min, "spot": ..., "line": ...}.
## Still a fixed place on the block, never the player's position.
var overrides: Array = []
var day := 1

func entry_for(minute: float) -> Array:
	for o in overrides:
		if (int(o["day"]) == day or int(o["day"]) == -1) and minute >= float(o["from"]) and minute < float(o["to"]):
			return [o["from"], o["spot"], o.get("line", "")]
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
	note_arrival(minute)

## Dec 9: when they reach a spot with a smart object (smart_props.gd SPOT_OBJECT), log which offer
## they use (smart_objects.gd). Data only; the face/sit/gesture itself is _use_object().
func note_arrival(minute: float) -> void:
	var kind := SmartProps.object_at(_current_spot)
	if kind == "":
		return
	var offers: Array = SmartObjects.OFFERS.get(kind, [])
	if offers.is_empty():
		return
	var of: Dictionary = offers[0]
	smart_uses.append({"day": day, "minute": snappedf(minute, 0.1), "spot": _current_spot, "object": kind, "verb": of["verb"], "anim": of["anim"]})
	if smart_uses.size() > 32:
		smart_uses.pop_front()

## A beat places them somewhere for a scene; afterwards they walk back into
## their schedule from `spot_name` (still never toward the player).
func scene_place(pos: Vector3, spot_name: String, face := 0.0) -> void:
	hold = true
	position = pos
	_current_spot = spot_name
	_path.clear()
	visible = true
	model.rotation.y = face

func release() -> void:
	hold = false
	model.sitting = false

func say_anim(sec := 2.5) -> void:
	talk_timer = sec

func arrived() -> bool:
	return _path.is_empty() and not hold

func tick(delta: float, minute: float) -> void:
	talk_timer -= delta
	model.talking = talk_timer > 0.0
	if hold:
		model.animate(delta, 0.0)
		return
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
				note_arrival(minute)
		else:
			position += to.normalized() * step
			var flat := Vector2(to.x, to.z)
			if flat.length() > 0.01:
				model.rotation.y = lerp_angle(model.rotation.y, atan2(to.x, to.z), 10.0 * delta)
		moving = speed
	_use_object(delta, moving)
	model.animate(delta, moving)
	if _gesturing > 0.0:
		model.gesture(_gesturing)

## Borrowed from the Sims: when they reach a spot that has an object, they use
## it (face it, sit on the bench, fiddle with the washer). Purely cosmetic and
## driven by the spot table, never by anyone else's position.
var _use_t := 0.0
var _gesturing := 0.0
func _use_object(delta: float, moving: float) -> void:
	_gesturing = 0.0
	if moving > 0.0 or not spots.has(_current_spot) or not spots[_current_spot].has("use"):
		if moving > 0.0 and model.sitting and not hold:
			model.sitting = false
		return
	var u: Dictionary = spots[_current_spot]["use"]
	var f: Vector3 = u["face"] - position
	if Vector2(f.x, f.z).length() > 0.05:
		model.rotation.y = lerp_angle(model.rotation.y, atan2(f.x, f.z), 6.0 * delta)
	_use_t += delta
	match str(u["act"]):
		"sit":
			model.sitting = true
		"gesture":
			_gesturing = clampf(sin(_use_t * 1.7) * 1.4 - 0.6, 0.0, 0.7)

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
