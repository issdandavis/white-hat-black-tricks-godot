class_name BusLoop
extends RefCounted
## The Harbor Transit loop: one line through every district. Each timetabled
## run is its own bus trip: it pulls out of the depot shed on Ferry Way, stops
## at Cafe Row at its run minute (dwells DWELL minutes), then drives the whole
## loop and pulls back into the shed. Positions are a pure function of the
## clock, so time skips and saves can never desync it. The Cafe Row timetable
## (and the 23:45 last bus) is still owned by beats.gd.

const SPEED := 7.0          # metres per game minute (~14 m/s at the normal 2 min/s clock)
const SHED_GAP := 60.0      # trips start/end this far before Cafe Row (inside the depot shed)
var pts: Array[Vector3] = []
var cum: Array[float] = []
var length := 0.0
var stops: Array = []       # [{name, s, walk: Vector3}]

func _init() -> void:
	for p in TownData.BUS_LOOP:
		pts.append(Vector3(p[0], 0, p[1]))
	pts.append(pts[0])
	cum.append(0.0)
	for i in range(1, pts.size()):
		length += pts[i - 1].distance_to(pts[i])
		cum.append(length)
	for s in TownData.BUS_STOPS:
		var w := Vector3(s[3], 0, s[4])
		w.y = TownData.ground_y(w.x, w.z)
		stops.append({"name": s[0], "s": project(Vector3(s[1], 0, s[2])), "walk": w})

func project(p: Vector3) -> float:
	var best := 0.0
	var bd := 1e9
	for i in range(1, pts.size()):
		var a := pts[i - 1]
		var b := pts[i]
		var ab := b - a
		var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		var d := (a + ab * t).distance_to(Vector3(p.x, 0, p.z))
		if d < bd:
			bd = d
			best = cum[i - 1] + ab.length() * t
	return best

## World position + heading at arc length s.
func sample(s: float) -> Array:
	s = fposmod(s, length)
	for i in range(1, pts.size()):
		if s <= cum[i] or i == pts.size() - 1:
			var a := pts[i - 1]
			var b := pts[i]
			var seg := b - a
			var t := clampf((s - cum[i - 1]) / seg.length(), 0.0, 1.0)
			var p := a + seg * t
			p.y = TownData.ground_y(p.x, p.z)
			return [p, seg.normalized()]
	return [pts[0], Vector3.RIGHT]

## Arc length of the bus for timetabled run `run` at minute m, or -1 if that
## trip isn't on the road. Trips that started yesterday evening are handled
## by also testing m + 1440.
func trip_s(run: int, m: float, dwell: float) -> float:
	for mm in [m, m + 1440.0]:
		var before: float = float(run) - mm
		var approach := SHED_GAP / SPEED
		if before > 0.0 and before <= approach:
			return length - before * SPEED
		if before <= 0.0 and -before < dwell:
			return 0.0
		var after: float = (mm - float(run) - dwell) * SPEED
		if after >= 0.0 and after <= length - SHED_GAP:
			return after
	return -1.0

## Next stop at or after arc length s (wrapping). Returns the stop dict.
func next_stop(s: float) -> Dictionary:
	var best := {}
	var bd := 1e9
	for st in stops:
		var d := fposmod(float(st["s"]) - s, length)
		if d < bd:
			bd = d
			best = st
	return best
