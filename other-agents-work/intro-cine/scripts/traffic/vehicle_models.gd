class_name VehicleModels
extends RefCounted
## Ambient traffic: the four car types, modelled in code (original, no outside assets) as extruded side
## profiles with wheel arches, a tapered glasshouse, pillars, bumpers, lamps and spinning wheels.
## PBR StandardMaterial3D surfaces: clear-coated metallic paint, dark tinted glass, satin black trim, chrome,
## rubber. Meshes are built once per type and shared; paint colours are shared materials from a palette.
## Local frame: +Z = forward, +Y = up, origin = centre of the footprint on the ground.

const TYPES := {
	"sedan": {"len": 4.6, "hw": 0.91, "height": 1.44, "wheel_r": 0.33, "axles": [1.36, -1.36], "track": 0.78, "tw": 0.22},
	"hatchback": {"len": 4.0, "hw": 0.87, "height": 1.47, "wheel_r": 0.31, "axles": [1.25, -1.25], "track": 0.75, "tw": 0.21},
	"van": {"len": 5.6, "hw": 1.05, "height": 2.55, "wheel_r": 0.38, "axles": [1.78, -1.6], "track": 0.86, "tw": 0.24},
	"shuttle": {"len": 8.6, "hw": 1.15, "height": 2.95, "wheel_r": 0.46, "axles": [2.7, -2.45], "track": 0.92, "tw": 0.28},
}
const PALETTE := [Color(0.62, 0.64, 0.67), Color(0.08, 0.09, 0.1), Color(0.93, 0.93, 0.92), Color(0.55, 0.06, 0.07),
	Color(0.08, 0.17, 0.36), Color(0.2, 0.3, 0.26), Color(0.36, 0.37, 0.39), Color(0.72, 0.6, 0.42), Color(0.16, 0.42, 0.62),
	Color(0.85, 0.42, 0.12)]

static var _meshes := {}
static var _wheels := {}
static var _tails := {}
static var _mats := {}

# ------------------------------------------------------------------ materials
static func mat(key: String) -> StandardMaterial3D:
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	match key:
		"glass":
			m.albedo_color = Color(0.035, 0.05, 0.065)
			m.metallic = 0.3
			m.roughness = 0.04
			m.metallic_specular = 0.9
		"trim":
			m.albedo_color = Color(0.035, 0.036, 0.04)
			m.roughness = 0.55
		"chrome":
			m.albedo_color = Color(0.78, 0.79, 0.8)
			m.metallic = 1.0
			m.roughness = 0.16
		"rubber":
			m.albedo_color = Color(0.028, 0.028, 0.03)
			m.roughness = 0.92
		"rim":
			m.albedo_color = Color(0.62, 0.63, 0.65)
			m.metallic = 0.9
			m.roughness = 0.3
		"head":
			m.albedo_color = Color(1.0, 0.97, 0.9)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.95, 0.85)
			m.emission_energy_multiplier = 0.4
			m.roughness = 0.1
		"tail":
			m.albedo_color = Color(0.45, 0.02, 0.03)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.05, 0.04)
			m.emission_energy_multiplier = 0.35
			m.roughness = 0.15
		"brake":
			m.albedo_color = Color(0.9, 0.05, 0.05)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.06, 0.04)
			m.emission_energy_multiplier = 4.0
			m.roughness = 0.15
		"plate":
			m.albedo_color = Color(0.9, 0.9, 0.86)
			m.roughness = 0.5
		"navy":
			m.albedo_color = Color(0.06, 0.12, 0.3)
			m.metallic = 0.4
			m.roughness = 0.3
		"gold":
			m.albedo_color = Color(0.95, 0.72, 0.18)
			m.metallic = 0.5
			m.roughness = 0.3
		_:
			pass
	_mats[key] = m
	return m

## Clear-coated metallic car paint, shared per colour.
static func paint(c: Color) -> StandardMaterial3D:
	var key := "paint_" + c.to_html(false)
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = 0.5
	m.roughness = 0.32
	m.clearcoat_enabled = true
	m.clearcoat = 0.9
	m.clearcoat_roughness = 0.08
	_mats[key] = m
	return m

## Night: headlamps + tail lamps glow (shared, so one call per frame for every car).
static func set_night(night: float) -> void:
	mat("head").emission_energy_multiplier = lerpf(0.35, 5.0, clampf(night, 0.0, 1.0))
	mat("tail").emission_energy_multiplier = lerpf(0.3, 1.6, clampf(night, 0.0, 1.0))

# ------------------------------------------------------------------ mesh builder
class Builder:
	var surf := {}         # name -> [PackedVector3Array verts, PackedVector3Array normals]
	var order: Array = []

	func _s(name: String) -> Array:
		if not surf.has(name):
			surf[name] = [PackedVector3Array(), PackedVector3Array()]
			order.append(name)
		return surf[name]

	func tri(a: Vector3, b: Vector3, c: Vector3, outward: Vector3, name: String) -> void:
		var n := (b - a).cross(c - a)
		if n.length_squared() < 1e-12:
			return
		if n.dot(outward) < 0.0:
			var t := b
			b = c
			c = t
			n = -n
		n = n.normalized()
		var s := _s(name)
		# Godot: clockwise = front face, so store a, c, b for a counter-clockwise (from outside) triangle
		s[0].append(a); s[0].append(c); s[0].append(b)
		s[1].append(n); s[1].append(n); s[1].append(n)

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, outward: Vector3, name: String) -> void:
		tri(a, b, c, outward, name)
		tri(a, c, d, outward, name)

	func box(center: Vector3, size: Vector3, name: String, basis := Basis()) -> void:
		var h := size * 0.5
		var p: Array[Vector3] = []
		for z in [-1, 1]:
			for y in [-1, 1]:
				for x in [-1, 1]:
					p.append(center + basis * Vector3(h.x * x, h.y * y, h.z * z))
		# index = (z+1)/2*4 + (y+1)/2*2 + (x+1)/2
		quad(p[0], p[1], p[3], p[2], basis * Vector3(0, 0, -1), name)
		quad(p[4], p[5], p[7], p[6], basis * Vector3(0, 0, 1), name)
		quad(p[0], p[2], p[6], p[4], basis * Vector3(-1, 0, 0), name)
		quad(p[1], p[3], p[7], p[5], basis * Vector3(1, 0, 0), name)
		quad(p[2], p[3], p[7], p[6], basis * Vector3(0, 1, 0), name)
		quad(p[0], p[1], p[5], p[4], basis * Vector3(0, -1, 0), name)

	## A thin box from a to b (pillars, rails).
	func beam(a: Vector3, b: Vector3, th: Vector2, name: String) -> void:
		var d := b - a
		var z := d.normalized()
		var up := Vector3.UP if absf(z.dot(Vector3.UP)) < 0.95 else Vector3.RIGHT
		var x := up.cross(z).normalized()
		var y := z.cross(x)
		box((a + b) * 0.5, Vector3(th.x, th.y, d.length()), name, Basis(x, y, z))

	## Extrude a side profile (u = z forward, v = y up) across the car, half width hw_bot at the lowest point
	## tapering to hw_top at the highest. roof_name gets the near-horizontal top faces.
	func extrude(profile: PackedVector2Array, hw_bot: float, hw_top: float, name: String, roof_name := "", caps_name := "") -> void:
		var area := 0.0
		for i in profile.size():
			var p := profile[i]
			var q := profile[(i + 1) % profile.size()]
			area += p.x * q.y - q.x * p.y
		if area < 0.0:
			profile.reverse()
		var vmin := 1e9
		var vmax := -1e9
		for p in profile:
			vmin = minf(vmin, p.y)
			vmax = maxf(vmax, p.y)
		var hw := func(v: float) -> float:
			return lerpf(hw_bot, hw_top, clampf((v - vmin) / maxf(vmax - vmin, 0.001), 0.0, 1.0))
		var cn := caps_name if caps_name != "" else name
		var idx := Geometry2D.triangulate_polygon(profile)
		for side in [-1.0, 1.0]:
			for t in range(0, idx.size(), 3):
				var pts: Array[Vector3] = []
				for k in 3:
					var p := profile[idx[t + k]]
					pts.append(Vector3(side * hw.call(p.y), p.y, p.x))
				tri(pts[0], pts[1], pts[2], Vector3(side, 0, 0), cn)
		for i in profile.size():
			var p := profile[i]
			var q := profile[(i + 1) % profile.size()]
			var e := q - p
			var out := Vector3(0, -e.x, e.y).normalized()
			var nm := name
			if roof_name != "" and out.y > 0.85:
				nm = roof_name
			quad(Vector3(-hw.call(p.y), p.y, p.x), Vector3(hw.call(p.y), p.y, p.x), Vector3(hw.call(q.y), q.y, q.x), Vector3(-hw.call(q.y), q.y, q.x), out, nm)

	## Cylinder along X (wheels).
	func cyl_x(center: Vector3, r: float, w: float, segs: int, name: String, caps := true) -> void:
		for i in segs:
			var a0 := TAU * i / segs
			var a1 := TAU * (i + 1) / segs
			var p0 := Vector3(0, cos(a0) * r, sin(a0) * r)
			var p1 := Vector3(0, cos(a1) * r, sin(a1) * r)
			var hx := Vector3(w * 0.5, 0, 0)
			var mid := (p0 + p1) * 0.5
			quad(center + p0 - hx, center + p0 + hx, center + p1 + hx, center + p1 - hx, mid, name)
			if caps:
				tri(center + hx, center + p0 + hx, center + p1 + hx, Vector3.RIGHT, name)
				tri(center - hx, center + p0 - hx, center + p1 - hx, Vector3.LEFT, name)

	func commit(mats: Dictionary) -> ArrayMesh:
		var m := ArrayMesh.new()
		for name in order:
			var s: Array = surf[name]
			if (s[0] as PackedVector3Array).is_empty():
				continue
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = s[0]
			arr[Mesh.ARRAY_NORMAL] = s[1]
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			m.surface_set_name(m.get_surface_count() - 1, name)
			m.surface_set_material(m.get_surface_count() - 1, mats.get(name, VehicleModels.mat(name)))
		return m

# ------------------------------------------------------------------ profiles
static func _arch_profile(front: Array, back: Array, bottom: float, axles: Array, r_arch: float, wheel_y: float) -> PackedVector2Array:
	## front: points from the front-bottom corner up and over the top to the rear-bottom corner (u, v).
	## The bottom edge (rear to front) gets semicircular wheel arches cut in.
	var pts := PackedVector2Array()
	for p in front:
		pts.append(p)
	for p in back:
		pts.append(p)
	var ax: Array = axles.duplicate()
	ax.sort()
	for a in ax:      # rear axle first, walking forward along the bottom
		var c := float(a)
		pts.append(Vector2(c - r_arch, bottom))
		for k in range(1, 8):
			var ang := PI - PI * k / 8.0
			pts.append(Vector2(c + cos(ang) * r_arch, wheel_y + sin(ang) * r_arch))
		pts.append(Vector2(c + r_arch, bottom))
	return pts

static func body_mesh(type: String) -> ArrayMesh:
	if _meshes.has(type):
		return _meshes[type]
	var t: Dictionary = TYPES[type]
	var b := Builder.new()
	var L: float = t["len"] * 0.5
	var hw: float = t["hw"]
	var r: float = t["wheel_r"]
	var ra: float = r + 0.07
	match type:
		"sedan":
			var top := [Vector2(L - 0.02, 0.3), Vector2(L + 0.03, 0.56), Vector2(L - 0.04, 0.76), Vector2(1.18, 0.92), Vector2(-1.5, 0.95), Vector2(-L + 0.06, 0.93)]
			var back := [Vector2(-L - 0.02, 0.72), Vector2(-L, 0.3)]
			b.extrude(_arch_profile(top, back, 0.3, t["axles"], ra, r), hw, hw - 0.03, "paint")
			var gh := PackedVector2Array([Vector2(1.2, 0.915), Vector2(0.36, 1.4), Vector2(-0.72, 1.44), Vector2(-1.55, 0.945)])
			b.extrude(gh, hw - 0.05, hw - 0.2, "glass", "paint")
			_pillars(b, gh, hw - 0.05, hw - 0.2, [-0.18])
		"hatchback":
			var top := [Vector2(L - 0.02, 0.3), Vector2(L + 0.03, 0.55), Vector2(L - 0.04, 0.76), Vector2(0.98, 0.92), Vector2(-1.82, 0.95)]
			var back := [Vector2(-L + 0.02, 0.92), Vector2(-L - 0.02, 0.55), Vector2(-L, 0.3)]
			b.extrude(_arch_profile(top, back, 0.3, t["axles"], ra, r), hw, hw - 0.03, "paint")
			var gh := PackedVector2Array([Vector2(1.0, 0.915), Vector2(0.22, 1.45), Vector2(-1.58, 1.47), Vector2(-1.9, 0.945)])
			b.extrude(gh, hw - 0.05, hw - 0.18, "glass", "paint")
			_pillars(b, gh, hw - 0.05, hw - 0.18, [-0.3, -1.25])
		"van":
			# cab (narrower) + tall cargo box
			var cab_top := [Vector2(L - 0.02, 0.4), Vector2(L + 0.05, 0.82), Vector2(L - 0.06, 1.1), Vector2(2.05, 1.22), Vector2(1.28, 1.22)]
			var cab_back := [Vector2(1.28, 0.4)]
			var cab := PackedVector2Array()
			for p in cab_top: cab.append(p)
			for p in cab_back: cab.append(p)
			var fa: float = t["axles"][0]
			# front arch cut into the cab bottom
			var cab_arch := PackedVector2Array()
			for p in cab: cab_arch.append(p)
			cab_arch.append(Vector2(fa - ra, 0.4))
			for k in range(1, 8):
				var ang := PI - PI * k / 8.0
				cab_arch.append(Vector2(fa + cos(ang) * ra, r + sin(ang) * ra))
			cab_arch.append(Vector2(fa + ra, 0.4))
			b.extrude(cab_arch, hw - 0.06, hw - 0.08, "paint")
			var gh := PackedVector2Array([Vector2(2.07, 1.2), Vector2(1.5, 2.02), Vector2(1.29, 2.05), Vector2(1.29, 1.2)])
			b.extrude(gh, hw - 0.1, hw - 0.18, "glass", "paint")
			var ra2: float = t["axles"][1]
			var box_arch := PackedVector2Array([Vector2(1.3, 2.55), Vector2(-L, 2.55), Vector2(-L, 0.45)])
			box_arch.append(Vector2(ra2 - ra, 0.45))
			for k in range(1, 8):
				var ang := PI - PI * k / 8.0
				box_arch.append(Vector2(ra2 + cos(ang) * ra, r + sin(ang) * ra))
			box_arch.append(Vector2(ra2 + ra, 0.45))
			box_arch.append(Vector2(1.3, 0.45))
			b.extrude(box_arch, hw, hw, "body2")
			b.box(Vector3(0, 0.62, -0.7), Vector3(hw * 2.0 + 0.02, 0.18, 3.9), "accent")   # livery stripe
			b.box(Vector3(0, 2.52, -0.75), Vector3(hw * 2.0 + 0.01, 0.06, 4.1), "trim")    # roof rail
		"shuttle":
			var top := [Vector2(L - 0.02, 0.42), Vector2(L + 0.04, 1.22), Vector2(-L, 1.22)]
			var back := [Vector2(-L, 0.42)]
			b.extrude(_arch_profile(top, back, 0.42, t["axles"], ra, r), hw, hw, "paint")
			var band := PackedVector2Array([Vector2(L + 0.04, 1.22), Vector2(L - 0.08, 2.42), Vector2(-L + 0.02, 2.42), Vector2(-L, 1.22)])
			b.extrude(band, hw - 0.02, hw - 0.03, "glass")
			var roof := PackedVector2Array([Vector2(L - 0.08, 2.42), Vector2(L - 0.2, 2.86), Vector2(-L + 0.15, 2.88), Vector2(-L + 0.02, 2.42)])
			b.extrude(roof, hw - 0.02, hw - 0.12, "paint")
			var z := L - 0.75
			while z > -L + 0.3:       # window pillars
				for sx in [-1.0, 1.0]:
					b.box(Vector3(sx * (hw - 0.015), 1.82, z), Vector3(0.03, 1.2, 0.12), "paint")
				z -= 1.45
			for sx in [-1.0, 1.0]:
				b.box(Vector3(sx * (hw + 0.005), 1.18, 0.0), Vector3(0.02, 0.14, L * 2.0 - 0.1), "navy")
				b.box(Vector3(sx * (hw + 0.006), 0.98, 0.0), Vector3(0.02, 0.05, L * 2.0 - 0.1), "accent")
			b.box(Vector3(hw - 0.4, 1.7, L - 0.02), Vector3(0.06, 1.0, 0.04), "trim")   # door seam (front right)
			b.box(Vector3(0, 2.62, L - 0.02), Vector3(1.5, 0.26, 0.05), "trim")          # destination sign housing
	# shared details: bumpers, grille, lamps, mirrors, plates, skirts
	var by := 0.32 if type in ["sedan", "hatchback"] else 0.45
	b.box(Vector3(0, by + 0.08, L + 0.03), Vector3(hw * 2.0 - 0.06, 0.18, 0.12), "trim")
	b.box(Vector3(0, by + 0.08, -L - 0.03), Vector3(hw * 2.0 - 0.06, 0.18, 0.12), "trim")
	var hy := 0.66 if type in ["sedan", "hatchback"] else (0.86 if type == "van" else 0.8)
	b.box(Vector3(0, hy - 0.06, L + 0.045), Vector3(hw * 0.75, 0.13, 0.03), "trim")       # grille
	for sx in [-1.0, 1.0]:
		b.box(Vector3(sx * (hw - 0.22), hy, L + 0.04), Vector3(0.32, 0.11, 0.04), "head")
		b.box(Vector3(sx * (hw + 0.07), (1.0 if type in ["sedan", "hatchback"] else 1.55), (1.05 if type == "sedan" else (0.85 if type == "hatchback" else (1.95 if type == "van" else L - 0.4)))), Vector3(0.12, 0.1, 0.16), "trim")   # mirrors
		b.box(Vector3(sx * (hw + 0.004), by + 0.02, 0.0), Vector3(0.02, 0.1, t["len"] * 0.5), "trim")   # skirt
	b.box(Vector3(0, by + 0.1, L + 0.1), Vector3(0.42, 0.11, 0.01), "plate")
	b.box(Vector3(0, by + 0.3, -L - 0.05), Vector3(0.42, 0.11, 0.01), "plate")
	var accent := mat("gold") if type == "shuttle" else mat("navy")
	var mesh := b.commit({"accent": accent, "body2": mat("plate") if type == "van" else mat("trim")})
	_meshes[type] = mesh
	return mesh

static func _pillars(b: Builder, gh: PackedVector2Array, hb: float, ht: float, b_pillars: Array) -> void:
	var vmin := minf(gh[0].y, gh[3].y)
	var vmax := maxf(gh[1].y, gh[2].y)
	var hw := func(v: float) -> float:
		return lerpf(hb, ht, clampf((v - vmin) / (vmax - vmin), 0.0, 1.0)) + 0.012
	for sx in [-1.0, 1.0]:
		var p := func(q: Vector2) -> Vector3:
			return Vector3(sx * hw.call(q.y), q.y, q.x)
		b.beam(p.call(gh[0]), p.call(gh[1]), Vector2(0.07, 0.07), "paint")    # A
		b.beam(p.call(gh[2]), p.call(gh[3]), Vector2(0.09, 0.09), "paint")    # C
		b.beam(p.call(gh[0]), p.call(gh[3]), Vector2(0.05, 0.05), "trim")     # sill
		for z in b_pillars:
			var zz := float(z)
			var t_top := clampf((zz - gh[2].x) / (gh[1].x - gh[2].x), 0.0, 1.0)
			var y_top := lerpf(gh[2].y, gh[1].y, t_top)
			var y_bot := lerpf(gh[3].y, gh[0].y, clampf((zz - gh[3].x) / (gh[0].x - gh[3].x), 0.0, 1.0))
			b.beam(p.call(Vector2(zz, y_bot)), p.call(Vector2(zz, y_top)), Vector2(0.06, 0.1), "trim")

## Tail lamps as their own mesh so a car can swap tail <-> brake material.
static func tail_mesh(type: String) -> ArrayMesh:
	if _tails.has(type):
		return _tails[type]
	var t: Dictionary = TYPES[type]
	var L: float = t["len"] * 0.5
	var hw: float = t["hw"]
	var b := Builder.new()
	var y := 0.8 if type in ["sedan", "hatchback"] else (1.0 if type == "van" else 0.95)
	for sx in [-1.0, 1.0]:
		b.box(Vector3(sx * (hw - 0.2), y, -L - 0.035), Vector3(0.34, 0.12 if type != "van" else 0.3, 0.04), "lamp")
	if type == "shuttle":
		b.box(Vector3(0, 2.75, -L - 0.03), Vector3(0.6, 0.06, 0.04), "lamp")
	var m := b.commit({"lamp": mat("tail")})
	_tails[type] = m
	return m

static func wheel_mesh(type: String) -> ArrayMesh:
	if _wheels.has(type):
		return _wheels[type]
	var t: Dictionary = TYPES[type]
	var r: float = t["wheel_r"]
	var w: float = t["tw"]
	var b := Builder.new()
	b.cyl_x(Vector3.ZERO, r, w, 18, "rubber")
	b.cyl_x(Vector3.ZERO, r * 0.82, w * 0.55, 14, "rubber")   # sidewall bulge reads as a tyre
	b.cyl_x(Vector3.ZERO, r * 0.6, w + 0.012, 14, "rim")
	for sx in [-1.0, 1.0]:
		for k in 5:      # spokes (so the spin reads)
			var a := TAU * k / 5.0
			var d := Vector3(0, cos(a), sin(a))
			b.beam(Vector3(sx * (w * 0.5 + 0.008), 0, 0) + d * r * 0.12, Vector3(sx * (w * 0.5 + 0.008), 0, 0) + d * r * 0.56, Vector2(0.012, r * 0.16), "trim")
		b.cyl_x(Vector3(sx * (w * 0.5 + 0.01), 0, 0), r * 0.13, 0.02, 10, "rim")
	var m := b.commit({"rubber": mat("rubber"), "rim": mat("rim")})
	_wheels[type] = m
	return m
