class_name TrafficNet
extends RefCounted
## Ambient traffic: the lane graph, built from TownData.ROADS + data/traffic_lanes.json.
## Pure data (no nodes), all 2D on the ground plane: Vector2(x, z). Heights come from TownData.ground_y.
##   nodes : crossings, corners and dead ends.  kind = "stop" (all-way stop), "signal", "none" (corner /
##           pass-through), "dead" (turn-around at a dead end)
##   lanes : one per direction per road stretch between two nodes. A lane runs from just past the crossing at
##           its start to the stop line (front bumper) before the next crossing. Right-hand traffic.
##   moves : how a car gets from one lane's stop line to the next lane's start, through a node (straight,
##           left, right, U-turn), as a sampled curve with a curvature speed limit. Moves that cross or
##           merge closer than CONFLICT_M "conflict": a node never lets two conflicting moves run at once.

const DATA := "res://data/traffic_lanes.json"
const SAMPLE_M := 0.75
const CONFLICT_M := 2.8
const LAT_ACC := 2.4                  # m/s^2 comfortable sideways acceleration in turns

var cfg: Dictionary = {}
var roads: Array = []                 # {name, axis "h"/"v", c, lo, hi, w}
var nodes: Array = []                 # {id, pos, kind, roads[], lanes_in[], lanes_out[], moves[], signal_offset}
var lanes: Array = []                 # {id, road, axis, from, to, dir, a, b, len, speed, offset, moves[]}
var moves: Array = []                 # {id, node, lane_in, lane_out, turn, pts, cum, vmax, len}
var conflicts: Dictionary = {}        # move id -> {other move id: true}
var _node_at: Dictionary = {}

static func load_cfg() -> Dictionary:
	if not FileAccess.file_exists(DATA):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return d if typeof(d) == TYPE_DICTIONARY else {}

## Crossings that have traffic lights (StreetDensity skips its stop sign there).
static func signal_points() -> Array:
	var out: Array = []
	for s in load_cfg().get("signals", []):
		out.append(Vector2(float(s["x"]), float(s["z"])))
	return out

static func right_of(d: Vector2) -> Vector2:
	return Vector2(-d.y, d.x)

func build() -> TrafficNet:
	cfg = load_cfg()
	for r in TownData.ROADS:
		var h := absf(float(r[1]) - float(r[3])) < 0.01
		roads.append({"name": str(r[5]), "axis": "h" if h else "v", "c": float(r[1]) if h else float(r[0]),
			"lo": minf(r[0], r[2]) if h else minf(r[1], r[3]), "hi": maxf(r[0], r[2]) if h else maxf(r[1], r[3]), "w": float(r[4])})
	# crossings
	for h in roads:
		if h["axis"] != "h":
			continue
		for v in roads:
			if v["axis"] != "v":
				continue
			if v["c"] < h["lo"] - 0.1 or v["c"] > h["hi"] + 0.1 or h["c"] < v["lo"] - 0.1 or h["c"] > v["hi"] + 0.1:
				continue
			var n := _node(Vector2(v["c"], h["c"]))
			n["roads"].append(h)
			n["roads"].append(v)
	# per-road node lists + dead ends
	var per_road := {}
	for r in roads:
		var cs: Array = []
		for n in nodes:
			if (n["roads"] as Array).has(r):
				cs.append(_along(r, n["pos"]))
		cs.sort()
		var ends := [[r["lo"], r["lo"] + r["w"] * 0.5], [r["hi"], r["hi"] - r["w"] * 0.5]]
		for e in ends:
			var near := false
			for c in cs:
				if absf(float(c) - float(e[0])) < 6.0:
					near = true
			if not near:
				var p := _pt(r, float(e[1]))
				var dn := _node(p)
				dn["roads"].append(r)
				dn["dead"] = true
				cs.append(float(e[1]))
		cs.sort()
		per_road[r["name"]] = cs
	# lanes
	var back := float(cfg.get("stop_line_back", 4.0))
	for r in roads:
		var cs: Array = per_road[r["name"]]
		for i in range(cs.size() - 1):
			var c0: float = cs[i]
			var c1: float = cs[i + 1]
			var mid := (c0 + c1) * 0.5
			if _excluded(r, mid):
				continue
			var ow := _oneway(r, mid)
			for sgn in [1, -1]:
				if not ow.is_empty() and int(ow["dir"]) != sgn:
					continue
				var n0: Dictionary = _node_at[_key(_pt(r, c0 if sgn > 0 else c1))]
				var n1: Dictionary = _node_at[_key(_pt(r, c1 if sgn > 0 else c0))]
				var d := (n1["pos"] - n0["pos"] as Vector2).normalized()
				var off: float = float(ow["offset"]) if not ow.is_empty() else r["w"] * 0.25
				var rt := right_of(d)
				var a: Vector2 = n0["pos"] + d * _clear(n0, r, back) + rt * off
				var b: Vector2 = n1["pos"] - d * _clear(n1, r, back) + rt * off
				if (b - a).dot(d) < 3.0:
					continue
				var ln := {"id": lanes.size(), "road": r["name"], "axis": r["axis"], "from": n0["id"], "to": n1["id"], "dir": d,
					"a": a, "b": b, "len": a.distance_to(b), "speed": _speed(r, (a + b) * 0.5), "offset": off, "moves": [], "w": r["w"]}
				lanes.append(ln)
				n0["lanes_out"].append(ln["id"])
				n1["lanes_in"].append(ln["id"])
	# node control
	var sig := signal_points()
	for n in nodes:
		var arms := {}
		for li in n["lanes_in"] + n["lanes_out"]:
			arms[_arm_key(n, lanes[li])] = true
		n["arms"] = arms.size()
		if n.get("dead", false):
			n["kind"] = "dead"
		elif sig.any(func(p): return (p as Vector2).distance_to(n["pos"]) < 1.0):
			n["kind"] = "signal"
			for s in cfg.get("signals", []):
				if Vector2(float(s["x"]), float(s["z"])).distance_to(n["pos"]) < 1.0:
					n["signal_offset"] = float(s.get("offset_s", 0.0))
		elif arms.size() >= 3 and (n["lanes_in"] as Array).size() >= 2:
			n["kind"] = "stop"
		else:
			n["kind"] = "none"
	# moves
	for n in nodes:
		for li in n["lanes_in"]:
			var lin: Dictionary = lanes[li]
			var outs: Array = []
			var uturns: Array = []
			for lo in n["lanes_out"]:
				var lout: Dictionary = lanes[lo]
				if (lout["dir"] as Vector2).dot(lin["dir"]) < -0.9:
					uturns.append(lo)
				else:
					outs.append(lo)
			if outs.is_empty():
				outs = uturns
			for lo in outs:
				_add_move(n, lin, lanes[lo])
	# conflicts per node
	for n in nodes:
		var ms: Array = n["moves"]
		for i in ms.size():
			for j in range(i + 1, ms.size()):
				var m1: Dictionary = moves[ms[i]]
				var m2: Dictionary = moves[ms[j]]
				if m1["lane_in"] == m2["lane_in"]:
					continue    # same lane: plain car-following handles it
				if _curves_close(m1, m2):
					if not conflicts.has(m1["id"]): conflicts[m1["id"]] = {}
					if not conflicts.has(m2["id"]): conflicts[m2["id"]] = {}
					conflicts[m1["id"]][m2["id"]] = true
					conflicts[m2["id"]][m1["id"]] = true
	return self

func _key(p: Vector2) -> String:
	return "%d,%d" % [roundi(p.x * 10.0), roundi(p.y * 10.0)]

func _node(p: Vector2) -> Dictionary:
	var k := _key(p)
	if _node_at.has(k):
		return _node_at[k]
	var n := {"id": nodes.size(), "pos": p, "kind": "none", "roads": [], "lanes_in": [], "lanes_out": [], "moves": [], "signal_offset": 0.0}
	nodes.append(n)
	_node_at[k] = n
	return n

func _along(r: Dictionary, p: Vector2) -> float:
	return p.x if r["axis"] == "h" else p.y

func _pt(r: Dictionary, c: float) -> Vector2:
	return Vector2(c, r["c"]) if r["axis"] == "h" else Vector2(r["c"], c)

func _excluded(r: Dictionary, c: float) -> bool:
	for e in cfg.get("exclude", []):
		if str(e["road"]) == r["name"] and c >= float(e["lo"]) and c <= float(e["hi"]):
			return true
	return false

func _oneway(r: Dictionary, c: float) -> Dictionary:
	for o in cfg.get("oneway", []):
		if str(o["road"]) == r["name"] and c >= float(o["lo"]) and c <= float(o["hi"]):
			return o
	return {}

## How far from a node's centre the lane on road r starts/stops: past the crossing road and its crosswalk.
func _clear(n: Dictionary, r: Dictionary, back: float) -> float:
	if n.get("dead", false):
		return 8.0
	var wx := 0.0
	for o in n["roads"]:
		if o != r:
			wx = maxf(wx, float(o["w"]))
	return wx * 0.5 + back

func _speed(r: Dictionary, p: Vector2) -> float:
	var v := float((cfg.get("speeds", {}) as Dictionary).get(str(int(r["w"])), 9.0))
	for z in cfg.get("slow_zones", []):
		if p.x >= float(z["x0"]) and p.x <= float(z["x1"]) and p.y >= float(z["z0"]) and p.y <= float(z["z1"]):
			v = minf(v, float(z["speed"]))
	return v

func _arm_key(n: Dictionary, ln: Dictionary) -> String:
	var other: Vector2 = (ln["a"] if ln["to"] == n["id"] else ln["b"])
	var d := (other - n["pos"] as Vector2)
	if absf(d.x) > absf(d.y):
		return "E" if d.x > 0 else "W"
	return "S" if d.y > 0 else "N"

func _add_move(n: Dictionary, lin: Dictionary, lout: Dictionary) -> void:
	var p0: Vector2 = lin["b"]
	var p3: Vector2 = lout["a"]
	var d0: Vector2 = lin["dir"]
	var d3: Vector2 = lout["dir"]
	var dot := d0.dot(d3)
	var crs := d0.x * d3.y - d0.y * d3.x
	var turn := "straight"
	var p1: Vector2
	var p2: Vector2
	if dot > 0.9:
		var k := p0.distance_to(p3) / 3.0
		p1 = p0 + d0 * k
		p2 = p3 - d3 * k
	elif dot < -0.9:
		turn = "uturn"
		var k2 := 5.5
		p1 = p0 + d0 * k2
		p2 = p3 - d3 * k2
	else:
		turn = "right" if crs > 0 else "left"
		# corner = where the two lane lines meet; 0.552 handles ~ a quarter circle
		var den := d0.x * (-d3.y) - d0.y * (-d3.x)
		var t := ((p3.x - p0.x) * (-d3.y) - (p3.y - p0.y) * (-d3.x)) / den
		var c := p0 + d0 * t
		p1 = p0 + (c - p0) * 0.552
		p2 = p3 + (c - p3) * 0.552
	var raw: Array[Vector2] = []
	for i in 65:
		var u := i / 64.0
		var w := 1.0 - u
		raw.append(p0 * (w * w * w) + p1 * (3.0 * w * w * u) + p2 * (3.0 * w * u * u) + p3 * (u * u * u))
	var pts := PackedVector2Array()
	var cum := PackedFloat32Array()
	pts.append(raw[0])
	cum.append(0.0)
	var acc := 0.0
	var run := 0.0
	for i in range(1, raw.size()):
		var seg := raw[i - 1].distance_to(raw[i])
		run += seg
		if run >= SAMPLE_M or i == raw.size() - 1:
			acc += pts[pts.size() - 1].distance_to(raw[i])
			pts.append(raw[i])
			cum.append(acc)
			run = 0.0
	var vmax := PackedFloat32Array()
	vmax.resize(pts.size())
	for i in pts.size():
		var ia := maxi(i - 2, 0)
		var ib := mini(i + 2, pts.size() - 1)
		var v := 99.0
		if ib - ia >= 2:
			var ha := (pts[ia + 1] - pts[ia]).angle()
			var hb := (pts[ib] - pts[ib - 1]).angle()
			var dang := absf(wrapf(hb - ha, -PI, PI))
			var dl := cum[ib] - cum[ia]
			if dang > 0.001:
				v = sqrt(LAT_ACC * dl / dang)
		vmax[i] = clampf(v, 3.0, 99.0)
	var mv := {"id": moves.size(), "node": n["id"], "lane_in": lin["id"], "lane_out": lout["id"], "turn": turn,
		"pts": pts, "cum": cum, "vmax": vmax, "len": acc}
	moves.append(mv)
	n["moves"].append(mv["id"])
	lin["moves"].append(mv["id"])

func _curves_close(m1: Dictionary, m2: Dictionary) -> bool:
	var a: PackedVector2Array = m1["pts"]
	var b: PackedVector2Array = m2["pts"]
	for i in range(0, a.size(), 2):
		for j in range(0, b.size(), 2):
			if a[i].distance_squared_to(b[j]) < CONFLICT_M * CONFLICT_M:
				return true
	return false

## Which axis a lane approaches a node on: "h" (east-west road) or "v".
func approach_axis(lane_id: int) -> String:
	return lanes[lane_id]["axis"]

## Traffic-light phase at a signal node for an approach axis: "green" / "yellow" / "red".
## The east-west road is the main road. t is the traffic system's own sim clock (seconds).
func signal_phase(node_id: int, axis: String, t: float) -> String:
	var sc: Dictionary = cfg.get("signal_cycle", {})
	var g1 := float(sc.get("main_green", 14.0))
	var y := float(sc.get("yellow", 3.0))
	var ar := float(sc.get("all_red", 1.5))
	var g2 := float(sc.get("cross_green", 10.0))
	var cyc := g1 + y + ar + g2 + y + ar
	var u := fposmod(t + float(nodes[node_id]["signal_offset"]), cyc)
	if axis == "h":
		if u < g1: return "green"
		if u < g1 + y: return "yellow"
		return "red"
	var s := g1 + y + ar
	if u >= s and u < s + g2: return "green"
	if u >= s + g2 and u < s + g2 + y: return "yellow"
	return "red"

func summary() -> Dictionary:
	var kinds := {}
	for n in nodes:
		kinds[n["kind"]] = int(kinds.get(n["kind"], 0)) + 1
	var total := 0.0
	for l in lanes:
		total += float(l["len"])
	return {"nodes": nodes.size(), "lanes": lanes.size(), "moves": moves.size(), "kinds": kinds, "lane_m": int(total)}
