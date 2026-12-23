class_name ArtKit
extends RefCounted
## Tiny procedural mesh kit for the Harbor End art pass. Everything is built
## from code (no outside assets): boxes, gable prisms, cylinders and low-poly
## blobs are merged into ONE vertex-coloured mesh per building/prop, so a
## whole storefront is a single draw call (important for the browser build
## and for software-rendered captures).

var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var xf := Transform3D.IDENTITY     # applied to everything added

static var _mats := {}

## Shared vertex-colour material (rough concrete / paint).
static func vc_mat(rough := 0.82) -> Material:
	var key := "vc%s" % rough
	if not _mats.has(key):
		# v5: subtle plaster grain + normal so props aren't flat-shaded plastic
		var m := TexGen.make("plaster", Color.WHITE, true, 2.0, false)
		m.set_shader_parameter("roughness_mul", rough / 0.85)
		m.set_shader_parameter("normal_strength", 0.6)
		PbrLib.apply_to_shader(m, "white_stucco_02", Color(0.8, 0.8, 0.8), 2.0, 0.5)   # looks pass: real stucco grain, vertex colour keeps the palette
		m.set_shader_parameter("roughness_mul", rough / 0.85)
		_mats[key] = m
	return _mats[key]

func _tri(a: Vector3, b: Vector3, d: Vector3, col: Color) -> void:
	var pa := xf * a
	var pb := xf * b
	var pd := xf * d
	var nn := (pb - pa).cross(pd - pa).normalized()
	# Godot treats clockwise triangles as front-facing: emit a, d, b
	v.append(pa); v.append(pd); v.append(pb)
	for i in 3:
		n.append(nn)
		c.append(col)

## Quad a-b-d-e given counter-clockwise as seen from the outside.
func quad(a: Vector3, b: Vector3, d: Vector3, e: Vector3, col: Color) -> void:
	_tri(a, b, d, col)
	_tri(a, d, e, col)

func box(center: Vector3, size: Vector3, col: Color, bottom := false) -> void:
	var h := size * 0.5
	var p := [center + Vector3(-h.x, -h.y, -h.z), center + Vector3(h.x, -h.y, -h.z), center + Vector3(h.x, h.y, -h.z), center + Vector3(-h.x, h.y, -h.z),
		center + Vector3(-h.x, -h.y, h.z), center + Vector3(h.x, -h.y, h.z), center + Vector3(h.x, h.y, h.z), center + Vector3(-h.x, h.y, h.z)]
	quad(p[4], p[5], p[6], p[7], col)                       # +z front
	quad(p[1], p[0], p[3], p[2], col.darkened(0.03))        # -z back
	quad(p[5], p[1], p[2], p[6], col.darkened(0.06))        # +x
	quad(p[0], p[4], p[7], p[3], col.darkened(0.06))        # -x
	quad(p[7], p[6], p[2], p[3], col.lightened(0.04))       # top
	if bottom:
		quad(p[0], p[1], p[5], p[4], col.darkened(0.2))

## Box rotated around Y by yaw (radians) about its own centre.
func box_yaw(center: Vector3, size: Vector3, col: Color, yaw: float) -> void:
	var keep := xf
	xf = xf * Transform3D(Basis(Vector3.UP, yaw), center)
	box(Vector3.ZERO, size, col)
	xf = keep

## Box with an arbitrary basis (for sloped awnings and roof panels).
func box_basis(center: Vector3, size: Vector3, col: Color, bas: Basis) -> void:
	var keep := xf
	xf = xf * Transform3D(bas, center)
	box(Vector3.ZERO, size, col, true)
	xf = keep

## Gable roof: ridge along X (ridge_x) or Z, sitting on y = base.
func gable(center_base: Vector3, size: Vector3, col: Color, ridge_x := true, gable_col := Color(0, 0, 0, 0)) -> void:
	var gc := col if gable_col.a == 0.0 else gable_col
	var h := size * 0.5
	var y0 := center_base.y
	var y1 := center_base.y + size.y
	var cx := center_base.x
	var cz := center_base.z
	if ridge_x:
		var a := Vector3(cx - h.x, y0, cz + h.z); var b := Vector3(cx + h.x, y0, cz + h.z)
		var r0 := Vector3(cx - h.x, y1, cz); var r1 := Vector3(cx + h.x, y1, cz)
		var a2 := Vector3(cx - h.x, y0, cz - h.z); var b2 := Vector3(cx + h.x, y0, cz - h.z)
		quad(a, b, r1, r0, col)                 # front slope
		quad(b2, a2, r0, r1, col.darkened(0.08))# back slope
		_tri(b, b2, r1, gc.darkened(0.04))      # east gable
		_tri(a2, a, r0, gc.darkened(0.04))      # west gable
	else:
		var a := Vector3(cx + h.x, y0, cz + h.z); var b := Vector3(cx + h.x, y0, cz - h.z)
		var r0 := Vector3(cx, y1, cz + h.z); var r1 := Vector3(cx, y1, cz - h.z)
		var a2 := Vector3(cx - h.x, y0, cz + h.z); var b2 := Vector3(cx - h.x, y0, cz - h.z)
		quad(a, b, r1, r0, col.darkened(0.04))
		quad(b2, a2, r0, r1, col.darkened(0.08))
		_tri(a2, a, r0, gc)
		_tri(b, b2, r1, gc.darkened(0.06))

## Upright cylinder (or cone when r_top differs) standing on base.
func cyl(base: Vector3, r: float, h: float, col: Color, sides := 8, r_top := -1.0, cap := true) -> void:
	var rt := r if r_top < 0.0 else r_top
	for i in sides:
		var a0 := TAU * i / sides
		var a1 := TAU * (i + 1) / sides
		var p0 := base + Vector3(cos(a0) * r, 0, sin(a0) * r)
		var p1 := base + Vector3(cos(a1) * r, 0, sin(a1) * r)
		var q0 := base + Vector3(cos(a0) * rt, h, sin(a0) * rt)
		var q1 := base + Vector3(cos(a1) * rt, h, sin(a1) * rt)
		quad(p1, p0, q0, q1, col.darkened(0.08 * absf(sin(a0))))
		if cap and rt > 0.001:
			_tri(base + Vector3(0, h, 0), q1, q0, col.lightened(0.05))

## Cylinder between two arbitrary points (rails, poles, arms).
func tube(a: Vector3, b: Vector3, r: float, col: Color, sides := 6) -> void:
	var d := b - a
	var len := d.length()
	if len < 0.001:
		return
	var up := d / len
	var x := up.cross(Vector3.FORWARD if absf(up.dot(Vector3.FORWARD)) < 0.9 else Vector3.RIGHT).normalized()
	var z := x.cross(up).normalized()
	var keep := xf
	xf = xf * Transform3D(Basis(x, up, z), a)
	cyl(Vector3.ZERO, r, len, col, sides)
	xf = keep

## Low-poly faceted blob (tree crowns, bushes).
func blob(center: Vector3, r: Vector3, col: Color, seg := 6, rings := 4, jitter := 0.0, seed := 0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var pts := []
	for j in rings + 1:
		var row := []
		var phi := PI * j / rings
		for i in seg:
			var th := TAU * i / seg + (0.5 if j % 2 == 1 else 0.0) * TAU / seg
			var k := 1.0 + (rng.randf_range(-jitter, jitter) if j > 0 and j < rings else 0.0)
			row.append(center + Vector3(sin(phi) * cos(th) * r.x * k, cos(phi) * r.y * k, sin(phi) * sin(th) * r.z * k))
		pts.append(row)
	for j in rings:
		for i in seg:
			var a: Vector3 = pts[j][i]
			var b: Vector3 = pts[j][(i + 1) % seg]
			var d: Vector3 = pts[j + 1][(i + 1) % seg]
			var e: Vector3 = pts[j + 1][i]
			var shade := col.darkened(0.18 * float(j) / rings).lightened(0.06 if j == 0 else 0.0)
			quad(a, b, d, e, shade)

func is_empty() -> bool:
	return v.is_empty()

func mesh() -> ArrayMesh:
	var am := ArrayMesh.new()
	if v.is_empty():
		return am
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_COLOR] = c
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am

## Bake into a MeshInstance3D under parent.
func commit(parent: Node, m: Material = null, shadows := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh()
	mi.material_override = m if m else vc_mat()
	if not shadows:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi
