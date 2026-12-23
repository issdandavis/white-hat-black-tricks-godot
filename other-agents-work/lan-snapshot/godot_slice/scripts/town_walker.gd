class_name TownWalker
extends TownNPC
## A townsperson outside the first block. Same schedule rules as TownNPC
## (targets only ever come from their own timetable), but they walk the
## town's sidewalk graph between spots, and far-away walkers skip animation.

var town: TownBuilder
var far := false

func setup_town(t: TownBuilder) -> void:
	town = t

func _plan_route(from: String, to: String) -> void:
	_path.clear()
	var a: Vector3 = position if from == "" or not spots.has(from) else spots[from]["pos"]
	var b: Vector3 = spots[to]["pos"]
	if a.distance_to(b) < 25.0:
		_path.append(b)
		return
	for p in town.route_between(a, b):
		_path.append(p)
	_path.append(b)

func tick(delta: float, minute: float) -> void:
	if far and not hold:
		# keep their day moving without animating the model
		var want := target_spot(minute)
		if want != _current_spot and _path.is_empty():
			_plan_route(_current_spot, want)
			_current_spot = want
		if not _path.is_empty():
			var next: Vector3 = _path[0]
			var to := next - position
			var step := speed * delta
			if to.length() <= step:
				position = next
				_path.pop_front()
				if _path.is_empty():
					note_arrival(minute)
			else:
				position += to.normalized() * step
		visible = false
		return
	super.tick(delta, minute)

func set_far(f: bool) -> void:
	if f == far:
		return
	far = f
	if not far:
		visible = not _path.is_empty() or not spots[_current_spot]["hidden"]
