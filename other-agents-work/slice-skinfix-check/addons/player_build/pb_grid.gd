class_name PBGrid
extends RefCounted
## Pure snapping + overlap math for live building (no nodes, fully deterministic, unit-testable).
## World axes match world_build and town_data.gd: metres, +x east, +z south, +y up; rot_y = Godot rotation.y (deg).
## Overlap rules mirror shared-tools/world_build/world_build/checks.py exactly (2D SAT on rotated footprints +
## vertical overlap, touching does not count), so anything the game accepts also imports into world_build.
## MIT License - original code for White Hat, Black Tricks.

const TOL := 1e-4

## Godot rotation about +Y: x' = c*x + s*z ; z' = -s*x + c*z (same as world_build geometry.footprint_polygon).
static func rotate_y(v: Vector3, deg: float) -> Vector3:
	var a := deg_to_rad(deg)
	var c := cos(a)
	var s := sin(a)
	return Vector3(c * v.x + s * v.z, v.y, -s * v.x + c * v.z)

static func wrap_deg(deg: float) -> float:
	var r := fposmod(deg, 360.0)
	if r > 359.999:
		r = 0.0
	return snappedf(r, 0.001)

static func quantize_deg(deg: float, step: float) -> float:
	return wrap_deg(roundf(deg / step) * step)

## Camera yaw (deg) from a forward vector: the rotation.y that points local -Z along `fwd`.
static func yaw_of(fwd: Vector3) -> float:
	return wrap_deg(rad_to_deg(atan2(-fwd.x, -fwd.z)))

static func cell_of(p: Vector3, cell: float) -> Vector2i:
	return Vector2i(floori(p.x / cell), floori(p.z / cell))

static func cell_center(c: Vector2i, cell: float) -> Vector3:
	return Vector3((c.x + 0.5) * cell, 0.0, (c.y + 0.5) * cell)

static func snap_step(p: Vector3, step: float) -> Vector3:
	return Vector3(snappedf(p.x, step), p.y, snappedf(p.z, step))

## Which cell edge the aim point is nearest to, as the wall rotation that puts an edge piece there
## (offset (0,0,-1.9) rotated): north (-z) = 0, west (-x) = 90, south (+z) = 180, east (+x) = 270.
static func edge_rot(aim: Vector3, center: Vector3) -> float:
	var d := aim - center
	if absf(d.z) >= absf(d.x):
		return 0.0 if d.z < 0.0 else 180.0
	return 90.0 if d.x < 0.0 else 270.0

## Level base y for a grid placement. on_piece: aiming at a build piece (snap to the level grid of origin_y);
## otherwise ground: snap to the nearest level if within 1 m, else follow the ground.
static func level_y(hit_y: float, origin_y: float, level_h: float, on_piece: bool) -> float:
	if on_piece:
		return origin_y + floorf((hit_y - origin_y + 0.3) / level_h) * level_h
	var l := roundf((hit_y - origin_y) / level_h)
	var y := origin_y + l * level_h
	return y if absf(hit_y - y) <= 1.0 else hit_y

## Grid placement of a structure def (see PBPieces) for an aim point. Returns {pos: Vector3, rot_y: float}.
static func snap_structure(def: Dictionary, aim: Vector3, base_y: float, yaw_deg: float, user_rot: float, cell: float) -> Dictionary:
	var c := cell_center(cell_of(aim, cell), cell)
	var rot := 0.0
	if String(def["snap"]) == "edge":
		rot = edge_rot(aim, c)   # walls follow the aimed edge; R does not move them to the other side
	else:
		rot = wrap_deg(quantize_deg(yaw_deg, 90.0) + user_rot)
	var off: Vector3 = rotate_y(def["offset"], rot)
	var p := Vector3(c.x + off.x, base_y + float(def["y_offset"]), c.z + off.z)
	return {"pos": round_v(p), "rot_y": rot}

## Fine / free placement: 0.5 m (or `step`) x/z snap, rotation from yaw + user steps.
static func snap_free(def: Dictionary, aim: Vector3, base_y: float, rot: float, step: float) -> Dictionary:
	var p := snap_step(aim, step)
	var off: Vector3 = rotate_y(def.get("offset", Vector3.ZERO), rot)
	return {"pos": round_v(Vector3(p.x + off.x, base_y + float(def.get("y_offset", 0.0)), p.z + off.z)), "rot_y": wrap_deg(rot)}

static func round_v(v: Vector3) -> Vector3:
	return Vector3(snappedf(v.x, 0.0001), snappedf(v.y, 0.0001), snappedf(v.z, 0.0001))

static func footprint_polygon(pos: Vector3, fp: Vector2, rot_deg: float) -> PackedVector2Array:
	var a := deg_to_rad(rot_deg)
	var c := cos(a)
	var s := sin(a)
	var hw := fp.x / 2.0
	var hd := fp.y / 2.0
	var out := PackedVector2Array()
	for l in [Vector2(-hw, -hd), Vector2(hw, -hd), Vector2(hw, hd), Vector2(-hw, hd)]:
		out.append(Vector2(pos.x + c * l.x + s * l.y, pos.z - s * l.x + c * l.y))
	return out

static func _axes(poly: PackedVector2Array) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i in poly.size():
		var e := poly[(i + 1) % poly.size()] - poly[i]
		if e.length() > 1e-6:
			out.append(Vector2(-e.y, e.x).normalized())
	return out

## True if two convex polygons overlap by more than `tol` (touching edges do not count).
static func polygons_overlap(a: PackedVector2Array, b: PackedVector2Array, tol := TOL) -> bool:
	for ax in _axes(a) + _axes(b):
		var amin := INF
		var amax := -INF
		var bmin := INF
		var bmax := -INF
		for p in a:
			var v := p.dot(ax)
			amin = minf(amin, v)
			amax = maxf(amax, v)
		for p in b:
			var v := p.dot(ax)
			bmin = minf(bmin, v)
			bmax = maxf(bmax, v)
		if amax - bmin <= tol or bmax - amin <= tol:
			return false
	return true

static func vertical_overlap(y0: float, h0: float, y1: float, h1: float) -> bool:
	return minf(y0 + h0, y1 + h1) - maxf(y0, y1) > TOL

## Box = {pos: Vector3, footprint: Vector2, height: float, rot_y: float}
static func boxes_overlap(a: Dictionary, b: Dictionary) -> bool:
	if not vertical_overlap(a["pos"].y, a["height"], b["pos"].y, b["height"]):
		return false
	return polygons_overlap(footprint_polygon(a["pos"], a["footprint"], a["rot_y"]),
		footprint_polygon(b["pos"], b["footprint"], b["rot_y"]))
