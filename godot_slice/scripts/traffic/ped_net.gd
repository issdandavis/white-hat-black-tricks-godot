class_name PedNet
extends RefCounted
## Pedestrian sidewalk graph (Dec 11 systems pass). Built from TownData.ROADS + data/traffic_lanes.json "peds":
##   - a sidewalk line runs along both sides of every road, w/2 + sidewalk_m from its centre line
##   - sidewalk lines meet at the corners of every crossing
##   - crosswalks: on every arm of every crossing (on the zebra stripes, w/2 + crosswalk_m out from the crossing
##     road) plus the mid-block crosswalks listed in the data. Walkers only ever leave the sidewalk on a crosswalk.
## Pure data on the ground plane (Vector2(x, z)). Routing is Dijkstra with id tie-breaks, so it is deterministic.

var cfg: Dictionary = {}
var roads: Array = []           # {name, axis, c, lo, hi, w}
var pts: Array[Vector2] = []    # node positions
var adj: Array = []             # node -> [[other node, edge id]]
var edges: Array = []           # {id, a, b, kind "walk"/"cross", cw}
var crosswalks: Array = []      # {id, a, b, road, walk_axis, node_pos, kind ("junction"/"mid"), name, len}
var _key_to := {}
var _lines := {}                # "road|side" -> [[along, node id]]
var SW := 1.5
var XW := 2.2

func build(traffic_cfg: Dictionary) -> PedNet:
	cfg = traffic_cfg.get("peds", {})
	SW = float(cfg.get("sidewalk_m", 1.5))
	XW = float(cfg.get("crosswalk_m", 2.2))
	for r in TownData.ROADS:
		var h := absf(float(r[1]) - float(r[3])) < 0.01
		roads.append({"name": str(r[5]), "axis": "h" if h else "v", "c": float(r[1]) if h else float(r[0]),
			"lo": minf(r[0], r[2]) if h else minf(r[1], r[3]), "hi": maxf(r[0], r[2]) if h else maxf(r[1], r[3]), "w": float(r[4])})
	# crossings: corners + crosswalks on each arm
	for h in roads:
		if h["axis"] != "h":
			continue
		for v in roads:
			if v["axis"] != "v":
				continue
			if v["c"] < h["lo"] - 0.1 or v["c"] > h["hi"] + 0.1 or h["c"] < v["lo"] - 0.1 or h["c"] > v["hi"] + 0.1:
				continue
			var np := Vector2(v["c"], h["c"])
			var oh: float = h["w"] * 0.5 + SW
			var ov: float = v["w"] * 0.5 + SW
			for s in [-1.0, 1.0]:
				for t in [-1.0, 1.0]:
					var cp := Vector2(v["c"] + t * ov, h["c"] + s * oh)
					if _in_carriageway(cp, 0.2):
						continue
					var id := _node(cp)
					if _covers(h, cp.x):
						_line_add(h, s, cp.x, id)
					if _covers(v, cp.y):
						_line_add(v, t, cp.y, id)
			# across v (walking east-west along h's sidewalk side s)
			for s in [-1.0, 1.0]:
				var zx: float = h["c"] + s * (h["w"] * 0.5 + XW)
				if _covers(v, zx + s * 1.0) and _covers(v, zx):
					_crosswalk(v, zx, "h", np, "junction", "")
			# across h (walking north-south along v's sidewalk side t)
			for t in [-1.0, 1.0]:
				var xx: float = v["c"] + t * (v["w"] * 0.5 + XW)
				if _covers(h, xx + t * 1.0) and _covers(h, xx):
					_crosswalk(h, xx, "v", np, "junction", "")
	for m in cfg.get("midblock", []):
		for r in roads:
			if r["name"] == str(m["road"]):
				_crosswalk(r, float(m["at"]), "v" if r["axis"] == "h" else "h", Vector2(-9999, -9999), "mid", str(m.get("name", "")))
	# road ends
	for r in roads:
		for side in [-1.0, 1.0]:
			for e in [r["lo"], r["hi"]]:
				var p := _line_pt(r, side, float(e))
				if not _in_carriageway(p, 0.3):
					_line_add(r, side, float(e), _node(p))
	# sidewalk edges between neighbours on each line (never across another road's carriageway)
	var keys := _lines.keys()
	keys.sort()
	for k in keys:
		var arr: Array = _lines[k]
		arr.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
		for i in range(arr.size() - 1):
			var a: int = arr[i][1]
			var b: int = arr[i + 1][1]
			if a == b or pts[a].distance_to(pts[b]) < 0.05:
				continue
			if _seg_hits_carriageway(pts[a], pts[b]):
				continue
			_edge(a, b, "walk", -1)
	# outer corners of L-bends: the two line ends meet round the corner
	var ends: Array = []
	for k in keys:
		var arr2: Array = _lines[k]
		if arr2.size() > 0:
			ends.append(int(arr2[0][1]))
			ends.append(int(arr2[arr2.size() - 1][1]))
	for i in ends.size():
		for j in range(i + 1, ends.size()):
			var a2: int = ends[i]
			var b2: int = ends[j]
			if a2 != b2 and pts[a2].distance_to(pts[b2]) < 3.0 and not _seg_hits_carriageway(pts[a2], pts[b2]):
				var dup := false
				for nb in adj[a2]:
					if int(nb[0]) == b2:
						dup = true
				if not dup:
					_edge(a2, b2, "walk", -1)
	return self

# ------------------------------------------------------------------ building helpers
func _covers(r: Dictionary, c: float) -> bool:
	return c >= float(r["lo"]) - 0.05 and c <= float(r["hi"]) + 0.05

func _line_pt(r: Dictionary, side: float, along: float) -> Vector2:
	var off: float = side * (r["w"] * 0.5 + SW)
	return Vector2(along, r["c"] + off) if r["axis"] == "h" else Vector2(r["c"] + off, along)

func _line_add(r: Dictionary, side: float, along: float, id: int) -> void:
	var k := "%s|%d" % [r["name"], int(side)]
	if not _lines.has(k):
		_lines[k] = []
	for e in _lines[k]:
		if int(e[1]) == id:
			return
	_lines[k].append([along, id])

func _node(p: Vector2) -> int:
	var k := "%d,%d" % [roundi(p.x * 10.0), roundi(p.y * 10.0)]
	if _key_to.has(k):
		return _key_to[k]
	pts.append(p)
	adj.append([])
	_key_to[k] = pts.size() - 1
	return pts.size() - 1

func _edge(a: int, b: int, kind: String, cw: int) -> int:
	var e := {"id": edges.size(), "a": a, "b": b, "kind": kind, "cw": cw}
	edges.append(e)
	adj[a].append([b, e["id"]])
	adj[b].append([a, e["id"]])
	return e["id"]

## A crosswalk across road r at `along`, joining its two sidewalk lines.
func _crosswalk(r: Dictionary, along: float, walk_axis: String, node_pos: Vector2, kind: String, nm: String) -> void:
	var pa := _line_pt(r, -1.0, along)
	var pb := _line_pt(r, 1.0, along)
	if _in_carriageway(pa, 0.2, r) or _in_carriageway(pb, 0.2, r):
		return
	var ia := _node(pa)
	var ib := _node(pb)
	_line_add(r, -1.0, along, ia)
	_line_add(r, 1.0, along, ib)
	var cw := {"id": crosswalks.size(), "a": pa, "b": pb, "road": r["name"], "walk_axis": walk_axis, "node_pos": node_pos,
		"kind": kind, "name": nm, "len": pa.distance_to(pb), "edge": -1}
	crosswalks.append(cw)
	cw["edge"] = _edge(ia, ib, "cross", cw["id"])

## Inside some road's carriageway (shrunk by margin)? `skip` excludes one road.
func _in_carriageway(p: Vector2, margin: float, skip = null) -> bool:
	for r in roads:
		if skip != null and r == skip:
			continue
		if _in_road(r, p, margin):
			return true
	return false

func _in_road(r: Dictionary, p: Vector2, margin: float) -> bool:
	var hw: float = r["w"] * 0.5 - margin
	if r["axis"] == "h":
		return absf(p.y - float(r["c"])) < hw and p.x > float(r["lo"]) - 0.0 and p.x < float(r["hi"])
	return absf(p.x - float(r["c"])) < hw and p.y > float(r["lo"]) and p.y < float(r["hi"])

func _seg_hits_carriageway(a: Vector2, b: Vector2) -> bool:
	var n := maxi(2, int(a.distance_to(b) / 0.5) + 1)
	for i in range(1, n):
		if _in_carriageway(a.lerp(b, float(i) / float(n)), 0.25):
			return true
	return false

## Public: is this point on a road surface (not a sidewalk)? margin > 0 shrinks the roads.
func on_road(p: Vector2, margin := 0.0) -> bool:
	return _in_carriageway(p, margin)

## Public: which crosswalk band (if any) contains p (band = 1.6 m either side of the crossing line).
func crosswalk_at(p: Vector2, band := 1.6) -> int:
	for cw in crosswalks:
		var a: Vector2 = cw["a"]
		var b: Vector2 = cw["b"]
		var ab := b - a
		var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		if (a + ab * t).distance_to(p) < band:
			return cw["id"]
	return -1

# ------------------------------------------------------------------ routing
## Where a point joins the sidewalk graph: the nearest point on a sidewalk edge that it can reach without
## stepping onto a carriageway. Returns [edge id, point] or [-1, p].
func _entry(p: Vector2) -> Array:
	# Nearest edges first: the test "does the way there cross a road" is dear (it samples the line every half
	# metre against every road), so it is asked in order of distance and stops at the first yes. Same rule and same
	# answers as testing every edge (218 of 218 points), about 40 times faster: a plan no longer eats a frame.
	var near: Array = []
	for e in edges:
		if e["kind"] != "walk":
			continue
		var a: Vector2 = pts[e["a"]]
		var ab: Vector2 = pts[e["b"]] - a
		var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
		var q := a + ab * t
		near.append([q.distance_squared_to(p), int(e["id"]), q])
	if near.is_empty():
		return [-1, p]
	near.sort_custom(func(x, y): return x[0] < y[0] or (x[0] == y[0] and x[1] < y[1]))
	for c in near:
		if not _seg_hits_carriageway(p, c[2]):
			return [c[1], c[2]]
	return [near[0][1], near[0][2]]

## Route from a to b (3D, y from ground). Returns [{p: Vector3, cw: crosswalk id of the segment that ENDS at
## p, or -1}], ending at b.
func route(a3: Vector3, b3: Vector3) -> Array:
	var a := Vector2(a3.x, a3.z)
	var b := Vector2(b3.x, b3.z)
	var out: Array = []
	if a.distance_to(b) < 40.0 and not _seg_hits_carriageway(a, b):
		out.append({"p": b3, "cw": -1})
		return out
	var ea := _entry(a)
	var eb := _entry(b)
	if int(ea[0]) < 0 or int(eb[0]) < 0:
		out.append({"p": b3, "cw": -1})
		return out
	var ga := pts.size()          # virtual start / goal ids
	var gb := pts.size() + 1
	var e_a: Dictionary = edges[ea[0]]
	var e_b: Dictionary = edges[eb[0]]
	var pa: Vector2 = ea[1]
	var pb: Vector2 = eb[1]
	var dist := {ga: 0.0}
	var prev := {}
	var prev_e := {}
	var open := [ga]
	var done := {}
	while not open.is_empty():
		var u: int = open[0]
		for o in open:
			if float(dist[o]) < float(dist[u]) or (float(dist[o]) == float(dist[u]) and int(o) < u):
				u = o
		open.erase(u)
		if u == gb:
			break
		done[u] = true
		var nbrs: Array = []
		if u == ga:
			nbrs = [[e_a["a"], -1, pa.distance_to(pts[e_a["a"]])], [e_a["b"], -1, pa.distance_to(pts[e_a["b"]])]]
			if e_a["id"] == e_b["id"]:
				nbrs.append([gb, -1, pa.distance_to(pb)])
		else:
			for nb in adj[u]:
				nbrs.append([nb[0], nb[1], pts[u].distance_to(pts[nb[0]])])
			if u == e_b["a"] or u == e_b["b"]:
				nbrs.append([gb, -1, pts[u].distance_to(pb)])
		for nb in nbrs:
			var v: int = nb[0]
			if done.has(v):
				continue
			var nd: float = float(dist[u]) + float(nb[2])
			if not dist.has(v) or nd < float(dist[v]):
				dist[v] = nd
				prev[v] = u
				prev_e[v] = nb[1]
				if not open.has(v):
					open.append(v)
	if not prev.has(gb):
		out.append({"p": b3, "cw": -1})
		return out
	var chain: Array = []
	var c := gb
	while c != ga:
		chain.push_front([c, prev_e[c]])
		c = prev[c]
	out.append({"p": _p3(pa), "cw": -1})
	for k in chain:
		var nid: int = k[0]
		var eid: int = k[1]
		var cw := -1
		if eid >= 0 and edges[eid]["kind"] == "cross":
			cw = edges[eid]["cw"]
		var p2: Vector2 = pb if nid == gb else pts[nid]
		out.append({"p": _p3(p2), "cw": cw})
	out.append({"p": b3, "cw": -1})
	return out

func _p3(p: Vector2) -> Vector3:
	return Vector3(p.x, TownData.ground_y(p.x, p.y), p.y)

func summary() -> Dictionary:
	var walk := 0
	var walk_m := 0.0
	for e in edges:
		if e["kind"] == "walk":
			walk += 1
			walk_m += pts[e["a"]].distance_to(pts[e["b"]])
	var mid := 0
	for cw in crosswalks:
		if cw["kind"] == "mid":
			mid += 1
	return {"nodes": pts.size(), "sidewalk_edges": walk, "sidewalk_m": int(walk_m), "crosswalks": crosswalks.size(), "midblock": mid}
