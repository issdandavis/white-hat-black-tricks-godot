class_name IdeScreenMath
extends RefCounted
## Pure maths for in-world screens (MIT, original): local hit point <-> UV <-> SubViewport pixels, and analytic
## ray hits for flat and curved (cylindrical, concave toward the viewer) panels. No physics needed, so mouse rays
## and VR lasers map identically and are testable headless.
## Local space: x right, y up, the panel faces +Z (the viewer stands at +Z). Curved panels bend toward +Z at the edges
## around a vertical axis through (0, 0, radius); width is the arc length.


static func flat_local_to_uv(p: Vector3, size: Vector2) -> Vector2:
	return Vector2(p.x / size.x + 0.5, 0.5 - p.y / size.y)


static func curved_local_to_uv(p: Vector3, size: Vector2, radius: float) -> Vector2:
	var theta := atan2(p.x, radius - p.z)
	return Vector2(theta * radius / size.x + 0.5, 0.5 - p.y / size.y)


static func uv_to_flat_local(uv: Vector2, size: Vector2) -> Vector3:
	return Vector3((uv.x - 0.5) * size.x, (0.5 - uv.y) * size.y, 0.0)


static func uv_to_curved_local(uv: Vector2, size: Vector2, radius: float) -> Vector3:
	var theta := (uv.x - 0.5) * size.x / radius
	return Vector3(radius * sin(theta), (0.5 - uv.y) * size.y, radius * (1.0 - cos(theta)))


static func uv_inside(uv: Vector2) -> bool:
	return uv.x >= 0.0 and uv.x <= 1.0 and uv.y >= 0.0 and uv.y <= 1.0


static func uv_to_pixels(uv: Vector2, viewport_size: Vector2i) -> Vector2:
	return Vector2(uv.x * viewport_size.x, uv.y * viewport_size.y)


## Ray (local space) against the panel. Returns {"hit": bool, "t": float, "uv": Vector2, "point": Vector3}.
static func ray_hit_local(origin: Vector3, dir: Vector3, size: Vector2, radius := 0.0) -> Dictionary:
	var miss := {"hit": false}
	if dir.length_squared() < 1e-12:
		return miss
	dir = dir.normalized()
	if radius <= 0.0:
		if absf(dir.z) < 1e-6:
			return miss
		var t := -origin.z / dir.z
		if t <= 0.0:
			return miss
		var p := origin + dir * t
		var uv := flat_local_to_uv(p, size)
		return {"hit": uv_inside(uv), "t": t, "uv": uv, "point": p}
	# cylinder x^2 + (z - R)^2 = R^2, keep the front arc (|theta| <= half width)
	var ox := origin.x
	var oz := origin.z - radius
	var a := dir.x * dir.x + dir.z * dir.z
	if a < 1e-9:
		return miss
	var b := 2.0 * (ox * dir.x + oz * dir.z)
	var c := ox * ox + oz * oz - radius * radius
	var disc := b * b - 4.0 * a * c
	if disc < 0.0:
		return miss
	var sq := sqrt(disc)
	var best := {"hit": false}
	for t in [(-b - sq) / (2.0 * a), (-b + sq) / (2.0 * a)]:
		if t <= 1e-5:
			continue
		var p: Vector3 = origin + dir * t
		if radius - p.z <= 0.0:          # back half of the cylinder
			continue
		var uv := curved_local_to_uv(p, size, radius)
		if uv_inside(uv) and (not best["hit"] or t < best["t"]):
			best = {"hit": true, "t": t, "uv": uv, "point": p}
	return best


## Where the fullscreen texture lands in a window (keep aspect, centred). Returns Rect2.
static func fit_rect(tex_size: Vector2, window: Vector2) -> Rect2:
	var s := minf(window.x / tex_size.x, window.y / tex_size.y)
	var sz := tex_size * s
	return Rect2((window - sz) * 0.5, sz)


## Window position -> viewport pixels for fullscreen mode; Vector2(-1, -1) when outside the picture.
static func window_to_viewport(pos: Vector2, tex_size: Vector2, window: Vector2) -> Vector2:
	var r := fit_rect(tex_size, window)
	if not r.has_point(pos):
		return Vector2(-1, -1)
	return (pos - r.position) / r.size * tex_size


## A curved screen mesh (triangle strip as triangles) with UVs matching curved_local_to_uv.
static func curved_mesh(size: Vector2, radius: float, segments := 32) -> ArrayMesh:
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var uvs := PackedVector2Array()
	for i in segments + 1:
		var u := float(i) / segments
		for v in [0.0, 1.0]:
			var uv := Vector2(u, v)
			var p := uv_to_curved_local(uv, size, radius)
			verts.append(p)
			var th := (u - 0.5) * size.x / radius
			norms.append(Vector3(-sin(th), 0, cos(th)))
			uvs.append(uv)
	var idx := PackedInt32Array()
	for i in segments:
		var k := i * 2
		idx.append_array([k, k + 1, k + 2, k + 2, k + 1, k + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_TEX_UV] = uvs
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m
