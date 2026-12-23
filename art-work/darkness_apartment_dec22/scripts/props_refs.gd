class_name PropsRefs
extends RefCounted
## Photo-referenced apartment props for the Darkness-style "couch night" apartment (Dec 22 2026).
## Standalone module: nothing here touches apartment.gd. Builders return a Node3D whose origin
## sits on the floor / resting surface under the prop, unless noted otherwise.
## Shapes, colours and proportions were modelled by eye from the openly licensed reference photos
## in art-work/refs_apartment_props_dec22/ (see PROPS_REFS_NOTES.md). No photo is used as a
## texture; every material here is original (procedural noise or a drawn label).

# ------------------------------------------------------------------ materials

static var _cache := {}

static func mat(color: Color, rough := 0.8, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	return m

static func _noise_tex(key: String, freq: float, a: Color, b: Color, octaves := 4) -> NoiseTexture2D:
	if _cache.has(key):
		return _cache[key]
	var n := FastNoiseLite.new()
	n.seed = absi(key.hash()) % 10000
	n.frequency = freq
	n.fractal_octaves = octaves
	var nt := NoiseTexture2D.new()
	nt.width = 256
	nt.height = 256
	nt.seamless = true
	nt.noise = n
	var g := Gradient.new()
	g.set_color(0, a)
	g.set_color(1, b)
	nt.color_ramp = g
	_cache[key] = nt
	return nt

## Streaked wood grain (long fibres along U) instead of blobby noise. Original, procedural.
static func wood_grain_tex() -> ImageTexture:
	if _cache.has("woodgrain"):
		return _cache["woodgrain"]
	var W := 256
	var img := Image.create(W, W, false, Image.FORMAT_RGB8)
	var warp := FastNoiseLite.new()
	warp.seed = 17
	warp.frequency = 0.012
	warp.fractal_octaves = 3
	var fine := FastNoiseLite.new()
	fine.seed = 91
	fine.frequency = 0.08
	var dark := Color(0.36, 0.21, 0.10)
	var light := Color(0.72, 0.52, 0.31)
	for y in W:
		for x in W:
			var wv := warp.get_noise_2d(x * 0.35, y * 3.0) * 9.0
			var rings := sin((y + wv) * 1.1 + sin(x * 0.02) * 1.5) * 0.6 + sin((y + wv * 0.5) * 2.7) * 0.25
			var t := 0.5 + 0.5 * rings
			t = 0.35 + 0.45 * t
			var f := fine.get_noise_2d(x * 0.25, y * 4.0) * 0.12
			var plank := 0.93 if (y % 64) < 2 else 1.0
			var c := dark.lerp(light, clampf(t + f, 0.0, 1.0)) * plank
			img.set_pixel(x, y, c)
	var tex := ImageTexture.create_from_image(img)
	_cache["woodgrain"] = tex
	return tex

static func wood(tint := Color(1, 1, 1), rough := 0.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = wood_grain_tex()
	m.albedo_color = tint
	m.roughness = rough
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(1.0, 7.0, 1.0)
	return m

static func fabric(c: Color, rough := 0.95) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = _noise_tex("fab", 0.4, Color(0.80, 0.80, 0.80), Color(1, 1, 1), 2)
	m.albedo_color = c
	m.roughness = rough
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 3.0
	return m

static func crumb_mat() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = _noise_tex("crumb", 0.22, Color(0.84, 0.76, 0.60), Color(1.0, 0.96, 0.86), 3)
	m.roughness = 0.95
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 5.0
	return m

static func stone(c := Color(0.62, 0.58, 0.52), rough := 0.32) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = _noise_tex("stone", 0.06, Color(0.72, 0.72, 0.72), Color(1, 1, 1), 4)
	m.albedo_color = c
	m.roughness = rough
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 1.5
	return m

static func plastic(c: Color, rough := 0.35) -> StandardMaterial3D:
	var m := mat(c, rough)
	m.clearcoat_enabled = true
	m.clearcoat = 0.4
	return m

static func glass(c: Color, alpha := 0.55, rough := 0.06) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(c.r, c.g, c.b, alpha)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = rough
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

static func emissive(c: Color, energy := 1.0) -> StandardMaterial3D:
	var m := mat(c, 0.6)
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = energy
	return m

# ------------------------------------------------------------------ mesh helpers

static func mesh_node(parent: Node, name: String, mesh: Mesh, m: Material, pos := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.material_override = m
	if parent:
		parent.add_child(mi)
	mi.position = pos
	return mi

static func box(parent: Node, name: String, center: Vector3, size: Vector3, m: Material) -> MeshInstance3D:
	var bm := BoxMesh.new()
	bm.size = size
	return mesh_node(parent, name, bm, m, center)

static func rbox(parent: Node, name: String, center: Vector3, size: Vector3, r: float, m: Material, seg := 3) -> MeshInstance3D:
	return mesh_node(parent, name, rounded_box_mesh(size, r, seg), m, center)

static func cyl(parent: Node, name: String, center: Vector3, r_top: float, r_bot: float, h: float, m: Material, segs := 24) -> MeshInstance3D:
	var cm := CylinderMesh.new()
	cm.top_radius = r_top
	cm.bottom_radius = r_bot
	cm.height = h
	cm.radial_segments = segs
	return mesh_node(parent, name, cm, m, center)

static func sphere(parent: Node, name: String, center: Vector3, r: float, m: Material, scale := Vector3.ONE) -> MeshInstance3D:
	var sm := SphereMesh.new()
	sm.radius = r
	sm.height = r * 2.0
	sm.radial_segments = 20
	sm.rings = 10
	var mi := mesh_node(parent, name, sm, m, center)
	mi.scale = scale
	return mi

static func torus(parent: Node, name: String, center: Vector3, r_in: float, r_out: float, m: Material) -> MeshInstance3D:
	var tm := TorusMesh.new()
	tm.inner_radius = r_in
	tm.outer_radius = r_out
	tm.rings = 24
	tm.ring_segments = 8
	return mesh_node(parent, name, tm, m, center)

static func node(parent: Node, name: String, pos := Vector3.ZERO) -> Node3D:
	var n := Node3D.new()
	n.name = name
	if parent:
		parent.add_child(n)
	n.position = pos
	return n

## Box with rounded edges and corners (cube-sphere sampling clamped to the inner box).
static func rounded_box_mesh(size: Vector3, r: float, seg := 3) -> ArrayMesh:
	var key := "rb_%s_%.4f_%d" % [str(size), r, seg]
	if _cache.has(key):
		return _cache[key]
	var h := size * 0.5
	r = minf(r, minf(h.x, minf(h.y, h.z)) * 0.98)
	var inner := h - Vector3.ONE * r
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := seg * 2 + 1
	var faces := [
		[Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)],
		[Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1)],
		[Vector3(0, 1, 0), Vector3(0, 0, 1), Vector3(1, 0, 0)],
		[Vector3(0, -1, 0), Vector3(0, 0, -1), Vector3(1, 0, 0)],
		[Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 1, 0)],
		[Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 1, 0)],
	]
	for f in faces:
		var grid := []
		for i in n + 1:
			var row := []
			for j in n + 1:
				var u := -1.0 + 2.0 * i / n
				var v := -1.0 + 2.0 * j / n
				var d: Vector3 = (f[0] + f[1] * u + f[2] * v).normalized()
				var p := d * (h.length() * 3.0)
				var c := Vector3(clampf(p.x, -inner.x, inner.x), clampf(p.y, -inner.y, inner.y), clampf(p.z, -inner.z, inner.z))
				var rem := p - c
				var nrm := rem.normalized() if rem.length() > 0.00001 else d
				row.append([c + nrm * r, nrm])
			grid.append(row)
		for i in n:
			for j in n:
				var a = grid[i][j]
				var b = grid[i + 1][j]
				var c = grid[i + 1][j + 1]
				var d = grid[i][j + 1]
				for vtx in [a, c, b, a, d, c]:
					st.set_normal(vtx[1])
					st.set_uv(Vector2(vtx[0].x, vtx[0].z))
					st.add_vertex(vtx[0])
	var mesh := st.commit()
	_cache[key] = mesh
	return mesh

## Surface of revolution around Y. profile: Array of Vector2(radius, y), bottom to top.
static func lathe_mesh(profile: Array, segs := 28, closed_bottom := true, closed_top := true) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := profile.size()
	var grid := []
	for i in rows:
		var p: Vector2 = profile[i]
		var prev: Vector2 = profile[maxi(i - 1, 0)]
		var next: Vector2 = profile[mini(i + 1, rows - 1)]
		var t := (next - prev).normalized()
		var n2 := Vector2(t.y, -t.x)
		var row := []
		for s in segs + 1:
			var a := TAU * s / segs
			row.append([Vector3(cos(a) * p.x, p.y, sin(a) * p.x), Vector3(cos(a) * n2.x, n2.y, sin(a) * n2.x).normalized(), Vector2(float(s) / segs, float(i) / maxi(rows - 1, 1))])
		grid.append(row)
	for i in rows - 1:
		for s in segs:
			var a = grid[i][s]
			var b = grid[i][s + 1]
			var c = grid[i + 1][s + 1]
			var d = grid[i + 1][s]
			for vtx in [a, b, c, a, c, d]:
				st.set_normal(vtx[1]); st.set_uv(vtx[2]); st.add_vertex(vtx[0])
	if closed_bottom and profile[0].x > 0.0001:
		var p0: Vector2 = profile[0]
		for s in segs:
			var a0 := TAU * s / segs
			var a1 := TAU * (s + 1) / segs
			for vtx in [Vector3(0, p0.y, 0), Vector3(cos(a0) * p0.x, p0.y, sin(a0) * p0.x), Vector3(cos(a1) * p0.x, p0.y, sin(a1) * p0.x)]:
				st.set_normal(Vector3.DOWN); st.add_vertex(vtx)
	if closed_top and profile[rows - 1].x > 0.0001:
		var p1: Vector2 = profile[rows - 1]
		for s in segs:
			var a0 := TAU * s / segs
			var a1 := TAU * (s + 1) / segs
			for vtx in [Vector3(0, p1.y, 0), Vector3(cos(a1) * p1.x, p1.y, sin(a1) * p1.x), Vector3(cos(a0) * p1.x, p1.y, sin(a0) * p1.x)]:
				st.set_normal(Vector3.UP); st.add_vertex(vtx)
	return st.commit()

## Open tube (no caps) with outward faces and u running left-to-right when seen from outside.
static func open_tube_mesh(r_top: float, r_bot: float, y0: float, y1: float, segs := 28) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in segs:
		var u0 := float(s) / segs
		var u1 := float(s + 1) / segs
		var a0 := -TAU * u0
		var a1 := -TAU * u1
		var b0 := Vector3(sin(a0) * r_bot, y0, cos(a0) * r_bot)
		var b1 := Vector3(sin(a1) * r_bot, y0, cos(a1) * r_bot)
		var t0 := Vector3(sin(a0) * r_top, y1, cos(a0) * r_top)
		var t1 := Vector3(sin(a1) * r_top, y1, cos(a1) * r_top)
		for pair in [[b0, Vector2(u0, 1), t1, Vector2(u1, 0), t0, Vector2(u0, 0)], [b0, Vector2(u0, 1), b1, Vector2(u1, 1), t1, Vector2(u1, 0)]]:
			for k in range(0, 6, 2):
				var v: Vector3 = pair[k]
				st.set_uv(pair[k + 1])
				st.set_normal(Vector3(v.x, 0, v.z).normalized())
				st.add_vertex(v)
	return st.commit()

## Prism from a 2D outline (x, z), extruded from y0 to y1 with caps.
static func prism_mesh(outline: PackedVector2Array, y0: float, y1: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := outline.size()
	for i in n:
		var a := outline[i]
		var b := outline[(i + 1) % n]
		var p0 := Vector3(a.x, y0, a.y); var p1 := Vector3(b.x, y0, b.y)
		var p2 := Vector3(b.x, y1, b.y); var p3 := Vector3(a.x, y1, a.y)
		for vtx in [p0, p2, p1, p0, p3, p2]:
			st.add_vertex(vtx)
	var idx := Geometry2D.triangulate_polygon(outline)
	for t in range(0, idx.size(), 3):
		for k in [0, 2, 1]:
			var q := outline[idx[t + k]]
			st.add_vertex(Vector3(q.x, y1, q.y))
		for k in [0, 1, 2]:
			var q := outline[idx[t + k]]
			st.add_vertex(Vector3(q.x, y0, q.y))
	st.generate_normals()
	return st.commit()

## Superellipse outline. power 2 = ellipse, 4..6 = rounded square.
static func squircle(w: float, d: float, power := 4.0, n := 40, wobble := 0.0, seed := 1) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var ph := rng.randf() * TAU
	for i in n:
		var a := TAU * i / n
		var c := cos(a); var s := sin(a)
		var x := signf(c) * pow(absf(c), 2.0 / power) * w * 0.5
		var z := signf(s) * pow(absf(s), 2.0 / power) * d * 0.5
		var k := 1.0 + wobble * sin(a * 5.0 + ph) + wobble * 0.6 * sin(a * 9.0 - ph)
		pts.append(Vector2(x * k, z * k))
	return pts

static func scale_outline(o: PackedVector2Array, k: float) -> PackedVector2Array:
	var r := PackedVector2Array()
	for p in o:
		r.append(p * k)
	return r

# ------------------------------------------------------------------ drawn labels (original art)

const FONT := {
	"A": ["01110","10001","10001","11111","10001","10001","10001"],
	"B": ["11110","10001","10001","11110","10001","10001","11110"],
	"C": ["01110","10001","10000","10000","10000","10001","01110"],
	"D": ["11110","10001","10001","10001","10001","10001","11110"],
	"E": ["11111","10000","10000","11110","10000","10000","11111"],
	"F": ["11111","10000","10000","11110","10000","10000","10000"],
	"G": ["01110","10001","10000","10111","10001","10001","01111"],
	"H": ["10001","10001","10001","11111","10001","10001","10001"],
	"I": ["11111","00100","00100","00100","00100","00100","11111"],
	"J": ["00111","00010","00010","00010","00010","10010","01100"],
	"K": ["10001","10010","10100","11000","10100","10010","10001"],
	"L": ["10000","10000","10000","10000","10000","10000","11111"],
	"M": ["10001","11011","10101","10101","10001","10001","10001"],
	"N": ["10001","11001","10101","10011","10001","10001","10001"],
	"O": ["01110","10001","10001","10001","10001","10001","01110"],
	"P": ["11110","10001","10001","11110","10000","10000","10000"],
	"Q": ["01110","10001","10001","10001","10101","10010","01101"],
	"R": ["11110","10001","10001","11110","10100","10010","10001"],
	"S": ["01111","10000","10000","01110","00001","00001","11110"],
	"T": ["11111","00100","00100","00100","00100","00100","00100"],
	"U": ["10001","10001","10001","10001","10001","10001","01110"],
	"V": ["10001","10001","10001","10001","10001","01010","00100"],
	"W": ["10001","10001","10001","10101","10101","11011","10001"],
	"X": ["10001","10001","01010","00100","01010","10001","10001"],
	"Y": ["10001","10001","01010","00100","00100","00100","00100"],
	"Z": ["11111","00001","00010","00100","01000","10000","11111"],
	"0": ["01110","10001","10011","10101","11001","10001","01110"],
	"1": ["00100","01100","00100","00100","00100","00100","01110"],
	"2": ["01110","10001","00001","00010","00100","01000","11111"],
	"3": ["11110","00001","00001","01110","00001","00001","11110"],
	"4": ["00010","00110","01010","10010","11111","00010","00010"],
	"5": ["11111","10000","11110","00001","00001","10001","01110"],
	"6": ["01110","10000","10000","11110","10001","10001","01110"],
	"7": ["11111","00001","00010","00100","01000","01000","01000"],
	"8": ["01110","10001","10001","01110","10001","10001","01110"],
	"9": ["01110","10001","10001","01111","00001","00001","01110"],
	" ": ["00000","00000","00000","00000","00000","00000","00000"],
	"-": ["00000","00000","00000","11111","00000","00000","00000"],
	".": ["00000","00000","00000","00000","00000","01100","01100"],
}

static func draw_text(img: Image, text: String, cx: int, top: int, px: int, col: Color) -> void:
	var total := text.length() * 6 * px - px
	var x0 := cx - total / 2
	for ci in text.length():
		var ch := text.substr(ci, 1).to_upper()
		var glyph: Array = FONT.get(ch, FONT[" "])
		for gy in 7:
			var row: String = glyph[gy]
			for gx in 5:
				if row.substr(gx, 1) == "1":
					for yy in px:
						for xx in px:
							var X := x0 + (ci * 6 + gx) * px + xx
							var Y := top + gy * px + yy
							if X >= 0 and Y >= 0 and X < img.get_width() and Y < img.get_height():
								img.set_pixel(X, Y, col)
	
## Original beer label, 256x128, wrapped around the bottle. variant picks the colour scheme.
static func beer_label_tex(variant := 0) -> ImageTexture:
	var key := "label%d" % variant
	if _cache.has(key):
		return _cache[key]
	var schemes := [
		[Color(0.93, 0.88, 0.70), Color(0.12, 0.25, 0.45), Color(0.75, 0.55, 0.15), "HARBOR", "LAGER"],
		[Color(0.16, 0.30, 0.20), Color(0.95, 0.85, 0.45), Color(0.85, 0.70, 0.30), "PIER 9", "AMBER"],
		[Color(0.55, 0.12, 0.10), Color(0.96, 0.90, 0.75), Color(0.90, 0.75, 0.35), "GULL", "PALE ALE"],
	]
	var s: Array = schemes[variant % schemes.size()]
	var img := Image.create(256, 128, false, Image.FORMAT_RGB8)
	img.fill(s[0])
	for y in 128:
		for x in 256:
			if y < 7 or y > 120 or (y > 12 and y < 15) or (y > 112 and y < 115):
				img.set_pixel(x, y, s[2])
	# roundel
	for y in 128:
		for x in 256:
			var dd := Vector2(x - 128, y - 64).length()
			if dd < 47 and dd > 43:
				img.set_pixel(x, y, s[2])
	draw_text(img, s[3], 128, 36, 4, s[1])
	draw_text(img, s[4], 128, 72, 2, s[1])
	draw_text(img, "EST 1987", 30, 56, 1, s[1])
	draw_text(img, "33 CL", 226, 56, 1, s[1])
	img.flip_x()  # tube u runs right-to-left as seen from outside
	var t := ImageTexture.create_from_image(img)
	_cache[key] = t
	return t

static func neck_label_tex(variant := 0) -> ImageTexture:
	var key := "neck%d" % variant
	if _cache.has(key):
		return _cache[key]
	var cols := [Color(0.12, 0.25, 0.45), Color(0.75, 0.55, 0.15), Color(0.55, 0.12, 0.10)]
	var img := Image.create(128, 32, false, Image.FORMAT_RGB8)
	img.fill(cols[variant % 3])
	for y in 32:
		for x in 128:
			if y < 3 or y > 28:
				img.set_pixel(x, y, Color(0.85, 0.7, 0.3))
	draw_text(img, "HB", 64, 9, 2, Color(0.95, 0.9, 0.75))
	img.flip_x()
	var t := ImageTexture.create_from_image(img)
	_cache[key] = t
	return t

# ------------------------------------------------------------------ beer bottle

## Long-neck beer bottle, 0.23 m tall. Origin at the BASE centre by default.
## center_origin = true puts the origin at mid-body like the old apartment _beer_bottle(),
## so it can replace held / table bottles without moving them.
static func beer_bottle(parent: Node = null, pos := Vector3.ZERO, variant := 0, center_origin := false) -> Node3D:
	var n := node(parent, "BeerBottle", pos)
	var body := node(n, "BottleMesh")
	if center_origin:
		body.position.y = -0.085
	var glass_cols := [Color(0.30, 0.14, 0.04), Color(0.10, 0.25, 0.07), Color(0.32, 0.16, 0.05)]
	var gm := glass(glass_cols[variant % 3], 0.82, 0.05)
	gm.metallic = 0.05
	gm.cull_mode = BaseMaterial3D.CULL_DISABLED
	# profile from wiki_beer_5 / beer_1: straight body, rounded shoulder, long neck, lip ring
	var prof := [
		Vector2(0.0, 0.0), Vector2(0.024, 0.0), Vector2(0.030, 0.004), Vector2(0.0315, 0.012),
		Vector2(0.0315, 0.125), Vector2(0.0305, 0.138), Vector2(0.027, 0.150), Vector2(0.021, 0.162),
		Vector2(0.0155, 0.174), Vector2(0.0132, 0.186), Vector2(0.0125, 0.205), Vector2(0.0125, 0.218),
		Vector2(0.0148, 0.221), Vector2(0.0148, 0.227), Vector2(0.0128, 0.230), Vector2(0.0, 0.230),
	]
	mesh_node(body, "Glass", lathe_mesh(prof, 28, false, false), gm)
	# beer inside (slightly smaller, amber, opaque)
	var liquid := [
		Vector2(0.0, 0.004), Vector2(0.0285, 0.006), Vector2(0.0285, 0.124), Vector2(0.026, 0.140),
		Vector2(0.018, 0.156), Vector2(0.0115, 0.172), Vector2(0.0105, 0.196), Vector2(0.0, 0.196),
	]
	mesh_node(body, "Beer", lathe_mesh(liquid, 20, false, false), mat(Color(0.55, 0.28, 0.05), 0.2))
	# body label and neck label
	var lm := StandardMaterial3D.new()
	lm.albedo_texture = beer_label_tex(variant)
	lm.roughness = 0.55
	mesh_node(body, "Label", open_tube_mesh(0.0322, 0.0322, 0.066 - 0.035, 0.066 + 0.035, 28), lm)
	var nm := StandardMaterial3D.new()
	nm.albedo_texture = neck_label_tex(variant)
	nm.roughness = 0.55
	mesh_node(body, "NeckLabel", open_tube_mesh(0.0134, 0.0150, 0.187, 0.211, 24), nm)
	# crown cap with crimped skirt
	var capm := mat(Color(0.78, 0.62, 0.22), 0.32, 0.85)
	var cap := [
		Vector2(0.0, 0.2365), Vector2(0.0135, 0.2365), Vector2(0.0152, 0.234), Vector2(0.0156, 0.2285),
		Vector2(0.0148, 0.2275),
	]
	var cm := lathe_mesh(cap, 21, false, false)
	mesh_node(body, "Cap", cm, capm)
	return n

# ------------------------------------------------------------------ bread, sandwich, board

## Slice of sandwich bread, ~0.125 m square, origin at its centre. Crust rim + pale crumb.
static func bread_slice(parent: Node = null, pos := Vector3.ZERO, thickness := 0.015, seed := 3) -> Node3D:
	var n := node(parent, "BreadSlice", pos)
	var outer := squircle(0.128, 0.122, 4.5, 40, 0.012, seed)
	var crust := mat(Color(0.50, 0.27, 0.10), 0.7)
	crust.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh_node(n, "Crust", prism_mesh(outer, -thickness * 0.5, thickness * 0.5), crust)
	var inner := scale_outline(squircle(0.128, 0.122, 4.5, 40, 0.012, seed), 0.86)
	mesh_node(n, "Crumb", prism_mesh(inner, -thickness * 0.5 - 0.0008, thickness * 0.5 + 0.0008), crumb_mat())
	# domed top like a loaf slice: slightly raised crumb cap
	var top := scale_outline(inner, 0.8)
	mesh_node(n, "CrumbDome", prism_mesh(top, thickness * 0.5, thickness * 0.5 + 0.0015), crumb_mat())
	return n

static func _leaf(parent: Node, name: String, y: float, size: float, col: Color, seed: int, rot := 0.0) -> MeshInstance3D:
	var o := squircle(size, size * 0.92, 2.6, 44, 0.09, seed)
	var mi := mesh_node(parent, name, prism_mesh(o, y, y + 0.0035), mat(col, 0.7))
	mi.rotation.y = rot
	return mi

## Cheese slice, a square with slightly uneven corners.
static func cheese_slice(parent: Node = null, pos := Vector3.ZERO, rot_deg := 22.0) -> Node3D:
	var n := node(parent, "CheeseSlice", pos)
	var o := squircle(0.122, 0.122, 9.0, 36, 0.01, 5)
	mesh_node(n, "Cheese", prism_mesh(o, 0.0, 0.004), mat(Color(0.98, 0.76, 0.20), 0.35))
	n.rotation_degrees.y = rot_deg
	return n

static func lettuce_leaf(parent: Node = null, pos := Vector3.ZERO, rot_deg := -14.0) -> Node3D:
	var n := node(parent, "LettuceLeaf", pos)
	_leaf(n, "Leaf", 0.0, 0.165, Color(0.42, 0.68, 0.25), 11)
	_leaf(n, "LeafLight", 0.0025, 0.13, Color(0.58, 0.78, 0.34), 12, 0.6)
	n.rotation_degrees.y = rot_deg
	return n

static func tomato_slices(parent: Node = null, pos := Vector3.ZERO) -> Node3D:
	var n := node(parent, "TomatoSlices", pos)
	var tm := mat(Color(0.78, 0.14, 0.09), 0.3)
	var seedm := mat(Color(0.95, 0.55, 0.30), 0.35)
	for i in 2:
		var p := Vector3(-0.028 + i * 0.056, 0.003, 0.012 - i * 0.024)
		cyl(n, "Tomato", p, 0.034, 0.034, 0.006, tm, 24)
		cyl(n, "TomatoCore", p + Vector3(0, 0.0006, 0), 0.022, 0.022, 0.0062, seedm, 20)
		cyl(n, "TomatoRing", p + Vector3(0, 0.001, 0), 0.014, 0.014, 0.0062, tm, 18)
	return n

static func ham_slices(parent: Node = null, pos := Vector3.ZERO) -> Node3D:
	var n := node(parent, "HamSlices", pos)
	var hm := mat(Color(0.86, 0.52, 0.50), 0.45)
	var fat := mat(Color(0.95, 0.82, 0.78), 0.5)
	for i in 3:
		var s := rbox(n, "Ham", Vector3(-0.03 + i * 0.03, 0.004 + i * 0.003, 0.01 - i * 0.012), Vector3(0.075, 0.006, 0.095), 0.003, hm if i != 1 else fat, 2)
		s.rotation_degrees = Vector3(0, -25 + i * 30, 4 - i * 3)
	return n

## Full sandwich. Origin at the bottom centre. layers: 1 bottom bread, 2 +cheese,
## 3 +lettuce, 4 +tomato/ham and top slice (finished). Matches apartment sandwich_step.
static func sandwich(parent: Node = null, pos := Vector3.ZERO, layers := 4) -> Node3D:
	var n := node(parent, "Sandwich", pos)
	var y := 0.0
	var b1 := bread_slice(n, Vector3(0, 0.0075, 0), 0.015, 3)
	y = 0.015
	if layers >= 2:
		cheese_slice(n, Vector3(0, y, 0), 22.0)
		y += 0.004
	if layers >= 3:
		lettuce_leaf(n, Vector3(0, y, 0), -14.0)
		y += 0.006
	if layers >= 4:
		tomato_slices(n, Vector3(0, y, 0))
		y += 0.006
		ham_slices(n, Vector3(0, y, 0))
		y += 0.012
		var b2 := bread_slice(n, Vector3(0, y - 0.0015, 0), 0.017, 8)
		b2.rotation_degrees.y = 4
		y += 0.017
	n.set_meta("height", y)
	return n

## Wooden cutting board with a juice groove, rounded corners and a handle hole. Origin at bottom centre.
static func cutting_board(parent: Node = null, pos := Vector3.ZERO, w := 0.46, d := 0.32) -> Node3D:
	var n := node(parent, "CuttingBoard", pos)
	var wm := wood(Color(1.05, 0.95, 0.8), 0.55)
	var o := squircle(w, d, 7.0, 48)
	mesh_node(n, "Board", prism_mesh(o, 0.0, 0.024), wm)
	# juice groove: a darker rounded-rect ring inset from the edge, made of 4 thin strips following edges
	var gm := wood(Color(0.55, 0.42, 0.28), 0.7)
	var inset := 0.028
	var gw := 0.009
	box(n, "GrooveA", Vector3(0, 0.0235, d * 0.5 - inset), Vector3(w - inset * 2 - 0.02, 0.0015, gw), gm)
	box(n, "GrooveB", Vector3(0, 0.0235, -d * 0.5 + inset), Vector3(w - inset * 2 - 0.02, 0.0015, gw), gm)
	box(n, "GrooveC", Vector3(w * 0.5 - inset, 0.0235, 0), Vector3(gw, 0.0015, d - inset * 2 - 0.02), gm)
	box(n, "GrooveD", Vector3(-w * 0.5 + inset, 0.0235, 0), Vector3(gw, 0.0015, d - inset * 2 - 0.02), gm)
	# plank seams
	for i in 3:
		box(n, "Seam", Vector3(0, 0.0241, -d * 0.25 + i * d * 0.25), Vector3(w - 0.03, 0.0004, 0.0015), wood(Color(0.6, 0.48, 0.34), 0.7))
	return n

## Loaf of bread with a few cut slices leaning, for the counter. Origin at bottom centre.
static func bread_loaf(parent: Node = null, pos := Vector3.ZERO) -> Node3D:
	var n := node(parent, "BreadLoaf", pos)
	var crust := mat(Color(0.70, 0.43, 0.19), 0.7)
	var loaf := rbox(n, "Loaf", Vector3(-0.05, 0.055, 0), Vector3(0.17, 0.11, 0.12), 0.035, crust, 3)
	var top := rbox(n, "LoafTop", Vector3(-0.05, 0.085, 0), Vector3(0.15, 0.06, 0.105), 0.028, mat(Color(0.58, 0.33, 0.13), 0.65), 3)
	for i in 3:
		var s := bread_slice(n, Vector3(0.075 + i * 0.018, 0.062, 0.0), 0.014, 4 + i)
		s.rotation_degrees = Vector3(90, 0, -12 + i * 3)
	return n

# ------------------------------------------------------------------ fridge

static func milk_carton(parent: Node, pos: Vector3) -> Node3D:
	var n := node(parent, "MilkCarton", pos)
	box(n, "Body", Vector3(0, 0.09, 0), Vector3(0.07, 0.18, 0.07), mat(Color(0.92, 0.93, 0.95), 0.5))
	var roof_a := box(n, "RoofA", Vector3(-0.018, 0.195, 0), Vector3(0.04, 0.006, 0.07), mat(Color(0.25, 0.42, 0.70), 0.5))
	roof_a.rotation_degrees.z = 35
	var roof_b := box(n, "RoofB", Vector3(0.018, 0.195, 0), Vector3(0.04, 0.006, 0.07), mat(Color(0.25, 0.42, 0.70), 0.5))
	roof_b.rotation_degrees.z = -35
	box(n, "Band", Vector3(0, 0.08, 0.0355), Vector3(0.07, 0.06, 0.001), mat(Color(0.22, 0.40, 0.70), 0.5))
	return n

static func jar(parent: Node, pos: Vector3, c: Color, h := 0.11, r := 0.035, lid := Color(0.75, 0.62, 0.2)) -> Node3D:
	var n := node(parent, "Jar", pos)
	var gm := glass(Color(0.85, 0.9, 0.85), 0.45, 0.08)
	cyl(n, "GlassJar", Vector3(0, h * 0.5, 0), r * 0.9, r, h, gm, 18)
	cyl(n, "Contents", Vector3(0, h * 0.42, 0), r * 0.86, r * 0.92, h * 0.78, mat(c, 0.5), 18)
	cyl(n, "Lid", Vector3(0, h + 0.006, 0), r * 0.92, r * 0.92, 0.014, mat(lid, 0.4, 0.6), 18)
	return n

static func egg_carton(parent: Node, pos: Vector3) -> Node3D:
	var n := node(parent, "EggCarton", pos)
	rbox(n, "Carton", Vector3(0, 0.018, 0), Vector3(0.15, 0.036, 0.1), 0.008, mat(Color(0.72, 0.66, 0.55), 0.9), 2)
	var em := mat(Color(0.90, 0.82, 0.68), 0.55)
	for i in 6:
		sphere(n, "Egg", Vector3(-0.05 + (i % 3) * 0.05, 0.045, -0.024 + (i / 3) * 0.048), 0.021, em, Vector3(1, 1.25, 1))
	return n

## Fridge, 0.80 wide x 1.90 tall x 0.72 deep. Front faces local -Z, matching the apartment's
## Fridge node (which is rotated 180 degrees so the door faces the room). Origin on the floor
## at the body centre. Children: "FridgeDoorPivot" (hinged on the left front edge, rotate its
## rotation.y to open; negative swings it open toward -Z... see notes), "FridgeBeer" (the bottle
## the player takes), "FridgeLightAnchor".
static func fridge(parent: Node = null, pos := Vector3.ZERO, open_deg := 0.0) -> Node3D:
	var n := node(parent, "Fridge", pos)
	var shell := plastic(Color(0.86, 0.86, 0.83), 0.28)
	var liner := plastic(Color(0.93, 0.94, 0.95), 0.25)
	var W := 0.80; var H := 1.90; var D := 0.72
	# hollow body: back, sides, top, bottom
	rbox(n, "Back", Vector3(0, H * 0.5, D * 0.5 - 0.025), Vector3(W, H, 0.05), 0.015, shell)
	for sx in [-1.0, 1.0]:
		rbox(n, "Side", Vector3(sx * (W * 0.5 - 0.025), H * 0.5, 0), Vector3(0.05, H, D), 0.015, shell)
	rbox(n, "Top", Vector3(0, H - 0.025, 0), Vector3(W, 0.05, D), 0.015, shell)
	box(n, "Bottom", Vector3(0, 0.07, 0), Vector3(W, 0.06, D), shell)
	box(n, "Kick", Vector3(0, 0.025, -D * 0.5 + 0.06), Vector3(W - 0.04, 0.05, 0.02), mat(Color(0.2, 0.2, 0.2), 0.5))
	# interior liner
	box(n, "LinerBack", Vector3(0, 1.0, D * 0.5 - 0.052), Vector3(W - 0.1, H - 0.14, 0.004), liner)
	for sx in [-1.0, 1.0]:
		box(n, "LinerSide", Vector3(sx * (W * 0.5 - 0.052), 1.0, 0), Vector3(0.004, H - 0.14, D - 0.08), liner)
	box(n, "LinerTop", Vector3(0, H - 0.052, 0), Vector3(W - 0.1, 0.004, D - 0.08), liner)
	box(n, "LinerFloor", Vector3(0, 0.102, 0), Vector3(W - 0.1, 0.004, D - 0.08), liner)
	# interior lamp housing at top (wiki_refrigerator_1 / _2)
	rbox(n, "LampHousing", Vector3(0.12, H - 0.075, -0.18), Vector3(0.26, 0.04, 0.12), 0.015, emissive(Color(0.95, 0.97, 1.0), 1.6), 2)
	var la := node(n, "FridgeLightAnchor", Vector3(0.0, 1.55, -0.2))
	# glass shelves with a pale front trim
	var shelf_glass := glass(Color(0.80, 0.88, 0.90), 0.45, 0.08)
	var trim := plastic(Color(0.85, 0.88, 0.88), 0.3)
	var shelf_y := [0.50, 0.86, 1.20]
	for y in shelf_y:
		box(n, "Shelf", Vector3(0, y, 0.01), Vector3(W - 0.11, 0.012, D - 0.13), shelf_glass)
		box(n, "ShelfTrim", Vector3(0, y, -D * 0.5 + 0.075), Vector3(W - 0.11, 0.018, 0.018), trim)
	# wire shelf in the freezer? no freezer here; top compartment is the top shelf area
	# crisper drawers at the bottom with clear fronts
	var drawer := glass(Color(0.85, 0.9, 0.92), 0.35, 0.1)
	for sx in [-1.0, 1.0]:
		box(n, "Crisper", Vector3(sx * 0.175, 0.27, 0.0), Vector3(0.33, 0.30, D - 0.16), drawer)
		box(n, "CrisperHandle", Vector3(sx * 0.175, 0.39, -D * 0.5 + 0.085), Vector3(0.16, 0.015, 0.012), trim)
	# food
	var om := mat(Color(0.95, 0.50, 0.08), 0.55)
	for i in 5:
		sphere(n, "Orange", Vector3(-0.27 + (i % 3) * 0.075, 0.16 + (i / 3) * 0.05, -0.12 + (i % 2) * 0.12), 0.04, om)
	var tm := mat(Color(0.80, 0.12, 0.08), 0.35)
	for i in 4:
		sphere(n, "Tomato", Vector3(0.10 + (i % 2) * 0.08, 0.155, -0.12 + (i / 2) * 0.13), 0.036, tm, Vector3(1, 0.85, 1))
	sphere(n, "LettuceHead", Vector3(0.27, 0.19, 0.12), 0.075, mat(Color(0.45, 0.68, 0.28), 0.8), Vector3(1, 0.8, 1))
	# bottom shelf y=0.50: beer bottles in a row (the take-able one in front)
	for i in 3:
		beer_bottle(n, Vector3(-0.27 + i * 0.085, 0.506, 0.10), i % 3)
	var fb := beer_bottle(n, Vector3(-0.02, 0.506, -0.12), 0)
	fb.name = "FridgeBeer"
	jar(n, Vector3(0.24, 0.506, 0.08), Color(0.55, 0.12, 0.10), 0.14, 0.038, Color(0.8, 0.15, 0.1))
	jar(n, Vector3(0.26, 0.506, -0.10), Color(0.35, 0.50, 0.18), 0.10, 0.034, Color(0.2, 0.2, 0.2))
	# middle shelf y=0.86: milk, leftovers, butter
	milk_carton(n, Vector3(-0.26, 0.866, 0.06))
	rbox(n, "Leftovers", Vector3(0.02, 0.906, 0.08), Vector3(0.18, 0.08, 0.14), 0.01, plastic(Color(0.75, 0.85, 0.85), 0.2), 2)
	rbox(n, "LeftoverLid", Vector3(0.02, 0.95, 0.08), Vector3(0.19, 0.012, 0.15), 0.005, plastic(Color(0.25, 0.50, 0.65), 0.3), 2)
	box(n, "Butter", Vector3(0.24, 0.886, -0.10), Vector3(0.11, 0.04, 0.06), mat(Color(0.95, 0.88, 0.55), 0.5))
	sphere(n, "Apple", Vector3(0.25, 0.906, 0.12), 0.04, mat(Color(0.65, 0.12, 0.10), 0.35))
	sphere(n, "Apple2", Vector3(0.17, 0.906, 0.16), 0.038, mat(Color(0.55, 0.65, 0.18), 0.35))
	# top shelf y=1.20: cheese wheel, eggs, cans, yogurt
	egg_carton(n, Vector3(-0.20, 1.206, 0.05))
	cyl(n, "CheeseWheel", Vector3(0.10, 1.236, 0.10), 0.085, 0.085, 0.06, mat(Color(0.93, 0.80, 0.40), 0.6), 24)
	for i in 3:
		cyl(n, "Can", Vector3(0.20 + i * 0.0, 1.256, -0.14 + i * 0.0), 0.033, 0.033, 0.10, mat([Color(0.7, 0.15, 0.12), Color(0.2, 0.35, 0.6), Color(0.85, 0.8, 0.7)][i], 0.35, 0.5), 18).position.x = 0.12 + i * 0.075
		cyl(n, "CanTop", Vector3(0.12 + i * 0.075, 1.307, -0.14), 0.031, 0.031, 0.003, mat(Color(0.75, 0.75, 0.75), 0.3, 0.9), 18)
	for i in 2:
		cyl(n, "Yogurt", Vector3(-0.28 + i * 0.07, 1.241, -0.15), 0.03, 0.026, 0.07, mat([Color(0.9, 0.5, 0.6), Color(0.5, 0.7, 0.9)][i], 0.4), 16)
	# ---- door, hinged on the left (-X) front edge
	var pivot := node(n, "FridgeDoorPivot", Vector3(-W * 0.5, 0, -D * 0.5))
	var door := node(pivot, "Door", Vector3(W * 0.5, 0, -0.035))
	rbox(door, "DoorSlab", Vector3(0, H * 0.5, 0), Vector3(W, H - 0.02, 0.07), 0.02, shell)
	# freezer door seam (top-freezer style, wiki_refrigerator_3)
	box(door, "FreezerSeam", Vector3(0, 1.50, -0.0355), Vector3(W - 0.01, 0.012, 0.003), mat(Color(0.35, 0.35, 0.35), 0.5))
	# handles: vertical brushed bars with two mounts, one per door
	var steel := mat(Color(0.70, 0.71, 0.72), 0.25, 0.9)
	for hy in [1.12, 1.70]:
		var hh := 0.42 if hy < 1.5 else 0.22
		rbox(door, "Handle", Vector3(W * 0.5 - 0.07, hy, -0.075), Vector3(0.026, hh, 0.022), 0.008, steel, 2)
		for e in [-1.0, 1.0]:
			box(door, "HandleMount", Vector3(W * 0.5 - 0.07, hy + e * (hh * 0.5 - 0.02), -0.05), Vector3(0.02, 0.025, 0.03), steel)
	# note and magnets on the door front
	box(door, "Note", Vector3(-0.06, 1.22, -0.0365), Vector3(0.16, 0.20, 0.003), mat(Color(0.96, 0.93, 0.72), 0.8))
	sphere(door, "Magnet", Vector3(-0.06, 1.31, -0.04), 0.012, mat(Color(0.8, 0.15, 0.12), 0.3))
	sphere(door, "Magnet2", Vector3(0.18, 1.05, -0.04), 0.014, plastic(Color(0.2, 0.45, 0.75), 0.3))
	rbox(door, "Photo", Vector3(0.16, 0.85, -0.0365), Vector3(0.12, 0.09, 0.003), 0.001, mat(Color(0.55, 0.62, 0.70), 0.6), 1)
	# gasket and inner door liner + bins (door inside faces +Z local)
	var gasket := mat(Color(0.75, 0.75, 0.73), 0.8)
	rbox(door, "InnerLiner", Vector3(0, 0.98, 0.045), Vector3(W - 0.10, H - 0.14, 0.03), 0.01, liner, 2)
	for sx in [-1.0, 1.0]:
		box(door, "Gasket", Vector3(sx * (W * 0.5 - 0.035), H * 0.5, 0.04), Vector3(0.02, H - 0.08, 0.012), gasket)
	for sy in [0.06, 1.0]:
		pass
	box(door, "GasketTop", Vector3(0, H - 0.05, 0.04), Vector3(W - 0.06, 0.02, 0.012), gasket)
	box(door, "GasketBottom", Vector3(0, 0.07, 0.04), Vector3(W - 0.06, 0.02, 0.012), gasket)
	var bin_glass := glass(Color(0.85, 0.92, 0.95), 0.38, 0.08)
	var bins := [[0.22, 0.16], [0.62, 0.14], [1.00, 0.14], [1.62, 0.12]]
	for b in bins:
		var by: float = b[0]; var bh: float = b[1]
		box(door, "BinFront", Vector3(0, by + bh * 0.5, 0.15), Vector3(W - 0.16, bh, 0.008), bin_glass)
		box(door, "BinFloor", Vector3(0, by, 0.105), Vector3(W - 0.16, 0.008, 0.10), bin_glass)
		for sx in [-1.0, 1.0]:
			box(door, "BinSide", Vector3(sx * (W * 0.5 - 0.08), by + bh * 0.5, 0.105), Vector3(0.008, bh, 0.10), bin_glass)
		box(door, "BinRail", Vector3(0, by + bh, 0.15), Vector3(W - 0.16, 0.012, 0.012), trim)
	# door bin contents
	for i in 3:
		beer_bottle(door, Vector3(-0.24 + i * 0.085, 0.226, 0.10), (i + 1) % 3)
	jar(door, Vector3(0.12, 0.226, 0.10), Color(0.85, 0.80, 0.65), 0.15, 0.034, Color(0.15, 0.35, 0.7))
	# condiments on second bin
	var conds := [[Color(0.80, 0.10, 0.08), Color(0.85, 0.1, 0.1)], [Color(0.90, 0.75, 0.12), Color(0.9, 0.8, 0.2)], [Color(0.92, 0.90, 0.80), Color(0.2, 0.2, 0.2)]]
	for i in 3:
		var cx := -0.22 + i * 0.09
		cyl(door, "Condiment", Vector3(cx, 0.626 + 0.06, 0.10), 0.026, 0.03, 0.12, plastic(conds[i][0], 0.3), 16)
		cyl(door, "CondimentCap", Vector3(cx, 0.626 + 0.13, 0.10), 0.016, 0.02, 0.02, plastic(conds[i][1], 0.3), 12)
	jar(door, Vector3(0.16, 0.626, 0.10), Color(0.45, 0.55, 0.15), 0.10, 0.035, Color(0.7, 0.1, 0.1))
	# eggs in the upper bin
	for i in 3:
		sphere(door, "DoorEgg", Vector3(-0.2 + i * 0.06, 1.03, 0.10), 0.021, mat(Color(0.90, 0.82, 0.68), 0.55), Vector3(1, 1.25, 1))
	box(door, "ButterPack", Vector3(0.12, 1.025, 0.10), Vector3(0.12, 0.045, 0.06), mat(Color(0.95, 0.88, 0.5), 0.5))
	set_fridge_open(n, open_deg)
	return n

## Rotate the door. 0 = closed, ~105 = open toward the viewer standing in front (-Z side).
static func set_fridge_open(f: Node3D, deg: float) -> void:
	var p := f.get_node_or_null("FridgeDoorPivot") as Node3D
	if p:
		p.rotation_degrees.y = deg

# ------------------------------------------------------------------ kitchen

## Raised-panel cabinet door in the XY plane, facing +Z. Origin at the door centre.
static func cabinet_door(parent: Node, pos: Vector3, w: float, h: float, m: Material, knob := true, knob_side := 1.0) -> Node3D:
	var n := node(parent, "CabinetDoor", pos)
	var frame := m
	var panel := m
	box(n, "Slab", Vector3(0, 0, 0), Vector3(w, h, 0.018), frame)
	var fw := 0.055
	# recessed groove around a raised centre panel: darker thin ring, then raised panel
	var groove := mat(Color(0.30, 0.20, 0.12), 0.6)
	box(n, "GrooveTop", Vector3(0, h * 0.5 - fw, 0.0095), Vector3(w - fw * 2, 0.006, 0.003), groove)
	box(n, "GrooveBot", Vector3(0, -h * 0.5 + fw, 0.0095), Vector3(w - fw * 2, 0.006, 0.003), groove)
	box(n, "GrooveL", Vector3(-w * 0.5 + fw, 0, 0.0095), Vector3(0.006, h - fw * 2, 0.003), groove)
	box(n, "GrooveR", Vector3(w * 0.5 - fw, 0, 0.0095), Vector3(0.006, h - fw * 2, 0.003), groove)
	rbox(n, "Panel", Vector3(0, 0, 0.012), Vector3(w - fw * 2 - 0.012, h - fw * 2 - 0.012, 0.012), 0.004, panel, 2)
	# bevel hint: a slightly smaller lighter inset on the panel
	if knob:
		var km := mat(Color(0.78, 0.76, 0.70), 0.35, 0.2)
		var kx := knob_side * (w * 0.5 - 0.035)
		var ky := h * 0.5 - 0.06 if h > 0.5 else 0.0
		var k := sphere(n, "Knob", Vector3(kx, ky, 0.03), 0.015, km)
		cyl(n, "KnobStem", Vector3(kx, ky, 0.016), 0.006, 0.006, 0.014, km, 10).rotation_degrees.x = 90
	return n

static func drawer_front(parent: Node, pos: Vector3, w: float, h: float, m: Material) -> Node3D:
	var n := node(parent, "Drawer", pos)
	box(n, "Slab", Vector3(0, 0, 0), Vector3(w, h, 0.018), m)
	var groove := mat(Color(0.30, 0.20, 0.12), 0.6)
	var fw := 0.04
	box(n, "GrooveTop", Vector3(0, h * 0.5 - fw, 0.0095), Vector3(w - fw * 2, 0.005, 0.003), groove)
	box(n, "GrooveBot", Vector3(0, -h * 0.5 + fw, 0.0095), Vector3(w - fw * 2, 0.005, 0.003), groove)
	box(n, "GrooveL", Vector3(-w * 0.5 + fw, 0, 0.0095), Vector3(0.005, h - fw * 2, 0.003), groove)
	box(n, "GrooveR", Vector3(w * 0.5 - fw, 0, 0.0095), Vector3(0.005, h - fw * 2, 0.003), groove)
	var km := mat(Color(0.78, 0.76, 0.70), 0.35, 0.2)
	sphere(n, "Knob", Vector3(0, 0, 0.03), 0.014, km)
	return n

## Kitchen run: base cabinets with raised-panel doors and a drawer stack, toe kick, stone
## countertop with front lip, tile backsplash, upper cabinets with doors, sink and faucet.
## Length along X, front faces +Z? No: front faces -Z so it matches the apartment counter on the
## +Z wall whose doors face the room (-Z). Origin on the floor at the centre of the run.
static func kitchen_run(parent: Node = null, pos := Vector3.ZERO, length := 4.6, depth := 0.64) -> Node3D:
	var n := node(parent, "KitchenRun", pos)
	var cab := wood(Color(1.15, 0.95, 0.70), 0.5)
	var cab_frame := wood(Color(1.0, 0.82, 0.60), 0.5)
	var fz := -depth * 0.5  # front plane
	# carcass
	box(n, "BaseCarcass", Vector3(0, 0.48, 0.01), Vector3(length, 0.76, depth - 0.02), cab_frame)
	box(n, "ToeKick", Vector3(0, 0.05, 0.06), Vector3(length - 0.04, 0.10, depth - 0.12), mat(Color(0.12, 0.09, 0.07), 0.7))
	# doors and drawers along the front
	var count := int(round(length / 0.9))
	var unit := length / count
	for i in count:
		var cx := -length * 0.5 + unit * (i + 0.5)
		if i == 1:
			# drawer stack of three
			for k in 3:
				var dr := drawer_front(n, Vector3(cx, 0.25 + k * 0.235 + 0.0, fz - 0.01), unit - 0.03, 0.215, cab)
				dr.rotation_degrees.y = 180
		else:
			cabinet_door(n, Vector3(cx - unit * 0.25, 0.47, fz - 0.01), unit * 0.5 - 0.02, 0.68, cab, true, 1.0).rotation_degrees.y = 180
			cabinet_door(n, Vector3(cx + unit * 0.25, 0.47, fz - 0.01), unit * 0.5 - 0.02, 0.68, cab, true, -1.0).rotation_degrees.y = 180
	# countertop: stone, slight overhang, rounded front lip
	var top := stone(Color(0.36, 0.30, 0.26), 0.28)
	box(n, "CounterTop", Vector3(0, 0.885, -0.01), Vector3(length + 0.08, 0.04, depth + 0.06), top)
	var lip := cyl(n, "CounterLip", Vector3(0, 0.885, fz - 0.04), 0.02, 0.02, length + 0.08, top, 16)
	lip.rotation_degrees.z = 90
	# backsplash tiles
	var tile := mat(Color(0.86, 0.82, 0.72), 0.25)
	var grout := mat(Color(0.55, 0.50, 0.42), 0.7)
	box(n, "Grout", Vector3(0, 1.17, depth * 0.5 - 0.004), Vector3(length, 0.53, 0.008), grout)
	var tx := 0.15; var ty := 0.15
	var nx := int(length / tx)
	for i in nx:
		for j in 3:
			box(n, "Tile", Vector3(-length * 0.5 + tx * (i + 0.5), 0.905 + 0.075 + j * ty + 0.0, depth * 0.5 - 0.009), Vector3(tx - 0.006, ty - 0.006, 0.006), tile)
	# upper cabinets
	var uh := 0.74
	var uy := 2.04
	var uppers := [[-length * 0.5 + 1.15, 2.3], [length * 0.5 - 0.65, 1.3]]
	for u in uppers:
		var ux: float = u[0]; var uw: float = u[1]
		box(n, "UpperCarcass", Vector3(ux, uy, depth * 0.5 - 0.19), Vector3(uw, uh, 0.38), cab_frame)
		var dc := int(round(uw / 0.58))
		var dw := uw / dc
		for k in dc:
			cabinet_door(n, Vector3(ux - uw * 0.5 + dw * (k + 0.5), uy, depth * 0.5 - 0.38 - 0.01), dw - 0.02, uh - 0.03, cab, true, 1.0 if k < dc - 1 or dc == 1 else -1.0).rotation_degrees.y = 180
		box(n, "UpperTrim", Vector3(ux, uy - uh * 0.5 - 0.015, depth * 0.5 - 0.2), Vector3(uw + 0.03, 0.03, 0.41), cab_frame)
	# sink: steel rim, basin, faucet with curved spout
	var steel := mat(Color(0.70, 0.71, 0.73), 0.22, 0.95)
	var sx := -length * 0.5 + 0.85 + unit * 0.0 + 0.55
	sx = -1.45
	rbox(n, "SinkRim", Vector3(sx, 0.906, 0.0), Vector3(0.64, 0.008, 0.46), 0.003, steel, 2)
	box(n, "SinkBasin", Vector3(sx, 0.907, 0.0), Vector3(0.56, 0.006, 0.38), mat(Color(0.42, 0.43, 0.45), 0.3, 0.9))
	cyl(n, "FaucetBase", Vector3(sx, 0.93, depth * 0.5 - 0.08), 0.022, 0.028, 0.05, steel, 16)
	var neck := cyl(n, "FaucetNeck", Vector3(sx, 1.06, depth * 0.5 - 0.08), 0.014, 0.014, 0.24, steel, 12)
	var arc := torus(n, "FaucetArc", Vector3(sx, 1.18, depth * 0.5 - 0.15), 0.055, 0.085, steel)
	arc.rotation_degrees.x = 90
	arc.scale = Vector3(1, 1, 1)
	cyl(n, "FaucetSpout", Vector3(sx, 1.14, depth * 0.5 - 0.22), 0.013, 0.015, 0.08, steel, 12)
	for hs in [-1.0, 1.0]:
		var handle := cyl(n, "FaucetHandle", Vector3(sx + hs * 0.09, 0.94, depth * 0.5 - 0.08), 0.012, 0.012, 0.05, steel, 10)
		box(n, "HandleLever", Vector3(sx + hs * 0.09, 0.965, depth * 0.5 - 0.08), Vector3(0.05, 0.01, 0.014), steel)
	return n

# ------------------------------------------------------------------ CRT TV

## Curved CRT screen patch facing -Z. Width w, height h, bulge b.
static func crt_screen_mesh(w: float, h: float, b: float, nx := 16, ny := 12) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var grid := []
	for j in ny + 1:
		var row := []
		for i in nx + 1:
			var u := float(i) / nx; var v := float(j) / ny
			var x := (u - 0.5) * w; var y := (v - 0.5) * h
			var z := -b * (1.0 - pow((u - 0.5) * 2.0, 2.0)) * (1.0 - pow((v - 0.5) * 2.0, 2.0))
			row.append([Vector3(x, y, z), Vector2(u, 1.0 - v)])
		grid.append(row)
	for j in ny:
		for i in nx:
			var a = grid[j][i]; var bb = grid[j][i + 1]; var c = grid[j + 1][i + 1]; var d = grid[j + 1][i]
			for vtx in [a, c, bb, a, d, c]:
				st.set_normal(Vector3(0, 0, -1)); st.set_uv(vtx[1]); st.add_vertex(vtx[0])
	st.generate_normals()
	return st.commit()

## CRT test card / standby picture, original drawing, used when no episode texture is supplied.
static func crt_picture_tex() -> ImageTexture:
	if _cache.has("crt"):
		return _cache["crt"]
	var img := Image.create(256, 192, false, Image.FORMAT_RGB8)
	var bars := [Color(0.75, 0.75, 0.75), Color(0.75, 0.75, 0.2), Color(0.2, 0.7, 0.75), Color(0.2, 0.7, 0.2), Color(0.7, 0.2, 0.7), Color(0.7, 0.2, 0.2), Color(0.2, 0.2, 0.7)]
	for y in 192:
		for x in 256:
			var c: Color = bars[mini(x * 7 / 256, 6)]
			if y > 140:
				c = [Color(0.1, 0.1, 0.4), Color(0.9, 0.9, 0.9), Color(0.2, 0.1, 0.4), Color(0.05, 0.05, 0.05)][mini((x - 0) * 4 / 256, 3)]
			if y % 3 == 0:
				c = c * 0.82
			img.set_pixel(x, y, c)
	var t := ImageTexture.create_from_image(img)
	_cache["crt"] = t
	return t

## Old CRT television on its own, origin at the bottom centre of the cabinet, screen faces -Z
## (toward the couch in the apartment). Returns root; the screen mesh is named "TVScreen" so
## the apartment can put its episode viewport texture on it.
static func crt_tv(parent: Node = null, pos := Vector3.ZERO, screen_tex: Texture2D = null) -> Node3D:
	var n := node(parent, "CRTTV", pos)
	var woodm := wood(Color(0.85, 0.62, 0.42), 0.45)
	var dark := plastic(Color(0.06, 0.06, 0.065), 0.35)
	var silver := mat(Color(0.72, 0.72, 0.70), 0.3, 0.8)
	var W := 0.98; var H := 0.66; var D := 0.46
	# wooden cabinet with rounded front edge
	rbox(n, "Cabinet", Vector3(0, H * 0.5 + 0.0, 0.02), Vector3(W, H, D - 0.06), 0.02, woodm, 3)
	# tapered back (CRT tube housing)
	var back := rbox(n, "BackHousing", Vector3(0, H * 0.5, D * 0.5 - 0.02), Vector3(W * 0.62, H * 0.66, 0.14), 0.03, mat(Color(0.10, 0.09, 0.08), 0.6), 3)
	# front bezel: dark frame with silver trim line
	rbox(n, "Bezel", Vector3(0, H * 0.5, -D * 0.5 + 0.035), Vector3(W - 0.01, H - 0.01, 0.03), 0.012, dark, 2)
	var trimc := Color(0.70, 0.70, 0.68)
	box(n, "TrimT", Vector3(-0.08, H - 0.035, -D * 0.5 + 0.018), Vector3(W - 0.20, 0.008, 0.004), mat(trimc, 0.3, 0.7))
	box(n, "TrimB", Vector3(-0.08, 0.035, -D * 0.5 + 0.018), Vector3(W - 0.20, 0.008, 0.004), mat(trimc, 0.3, 0.7))
	box(n, "TrimL", Vector3(-W * 0.5 + 0.035, H * 0.5, -D * 0.5 + 0.018), Vector3(0.008, H - 0.06, 0.004), mat(trimc, 0.3, 0.7))
	box(n, "TrimM", Vector3(0.25, H * 0.5, -D * 0.5 + 0.018), Vector3(0.008, H - 0.06, 0.004), mat(trimc, 0.3, 0.7))
	# screen
	var sm := StandardMaterial3D.new()
	var tex: Texture2D = screen_tex if screen_tex else crt_picture_tex()
	sm.albedo_texture = tex
	sm.emission_enabled = true
	sm.emission_texture = tex
	sm.emission_energy_multiplier = 1.25
	sm.roughness = 0.08
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var scr := mesh_node(n, "TVScreen", crt_screen_mesh(0.62, 0.50, 0.035), sm, Vector3(-0.085, H * 0.5, -D * 0.5 + 0.012))
	# screen surround: recessed black ring
	# control panel on the right
	var px := 0.365
	box(n, "ControlPanel", Vector3(px, H * 0.5, -D * 0.5 + 0.018), Vector3(0.17, H - 0.06, 0.004), mat(Color(0.16, 0.15, 0.14), 0.5))
	for i in 2:
		var k := cyl(n, "Knob", Vector3(px, H * 0.5 + 0.12 - i * 0.11, -D * 0.5 + 0.005), 0.026, 0.028, 0.022, silver, 20)
		k.rotation_degrees.x = 90
		box(n, "KnobMark", Vector3(px, H * 0.5 + 0.135 - i * 0.11, -D * 0.5 - 0.007), Vector3(0.004, 0.014, 0.002), dark)
	for i in 3:
		var b := cyl(n, "Button", Vector3(px - 0.04 + i * 0.04, 0.12, -D * 0.5 + 0.01), 0.011, 0.011, 0.012, mat(Color(0.55, 0.55, 0.52), 0.4), 12)
		b.rotation_degrees.x = 90
	# speaker grille slots under the knobs
	for i in 6:
		box(n, "SpeakerSlot", Vector3(px, 0.20 + i * 0.018, -D * 0.5 + 0.014), Vector3(0.12, 0.006, 0.003), dark)
	box(n, "Brand", Vector3(px, H - 0.07, -D * 0.5 + 0.014), Vector3(0.08, 0.012, 0.003), silver)
	# feet
	for sx in [-1.0, 1.0]:
		rbox(n, "Foot", Vector3(sx * 0.36, -0.012, 0.0), Vector3(0.10, 0.025, 0.30), 0.008, dark, 2)
	return n

## TV stand / media cabinet with shelves, wood, origin on floor centre, front faces -Z.
static func tv_stand(parent: Node = null, pos := Vector3.ZERO) -> Node3D:
	var n := node(parent, "TVStand", pos)
	var wm := wood(Color(0.75, 0.55, 0.38), 0.5)
	var dark := wood(Color(0.5, 0.36, 0.25), 0.6)
	box(n, "Top", Vector3(0, 0.50, 0), Vector3(1.6, 0.035, 0.5), wm)
	for sx in [-1.0, 1.0]:
		box(n, "Side", Vector3(sx * 0.785, 0.25, 0), Vector3(0.03, 0.47, 0.48), wm)
	box(n, "Bottom", Vector3(0, 0.08, 0), Vector3(1.54, 0.025, 0.48), wm)
	box(n, "Shelf", Vector3(0, 0.28, 0), Vector3(1.54, 0.02, 0.46), wm)
	box(n, "BackPanel", Vector3(0, 0.29, 0.23), Vector3(1.54, 0.42, 0.012), dark)
	box(n, "Divider", Vector3(0.0, 0.29, 0), Vector3(0.02, 0.4, 0.46), wm)
	# VHS tapes stacked on the shelf
	for i in 3:
		rbox(n, "VHS", Vector3(-0.45, 0.305 + i * 0.028, -0.02), Vector3(0.19, 0.026, 0.105), 0.003, plastic(Color(0.07, 0.07, 0.08), 0.4), 1).rotation_degrees.y = i * 4 - 4
		box(n, "VHSLabel", Vector3(-0.45, 0.305 + i * 0.028, -0.073), Vector3(0.12, 0.016, 0.002), mat([Color(0.85, 0.8, 0.7), Color(0.7, 0.3, 0.25), Color(0.3, 0.45, 0.6)][i], 0.7))
	return n

# ------------------------------------------------------------------ couch, lamps, books

## Cushion: rounded box, slightly flattened.
static func cushion(parent: Node, name: String, center: Vector3, size: Vector3, m: Material, r := 0.06) -> MeshInstance3D:
	return rbox(parent, name, center, size, r, m, 4)

## Two-seat couch, rust-brown fabric, rounded seat and back cushions, rolled arms, wood feet.
## 2.5 m wide. Origin on the floor at the centre; the back is on -Z, seat faces +Z (toward the TV).
static func couch(parent: Node = null, pos := Vector3.ZERO) -> Node3D:
	var n := node(parent, "Couch", pos)
	var fab := fabric(Color(0.38, 0.21, 0.15))
	var fab2 := fabric(Color(0.33, 0.18, 0.13))
	var seam := fabric(Color(0.26, 0.14, 0.10))
	var woodm := wood(Color(0.7, 0.5, 0.35), 0.45)
	var W := 2.10  # between arms
	# plinth / base
	rbox(n, "Base", Vector3(0, 0.21, 0.0), Vector3(W, 0.24, 0.92), 0.03, fab2, 3)
	# seat cushions
	for sx in [-1.0, 1.0]:
		cushion(n, "SeatCushion", Vector3(sx * 0.525, 0.40, 0.03), Vector3(1.03, 0.17, 0.86), fab, 0.065)
	# back frame and back cushions, slightly reclined
	var back := rbox(n, "BackFrame", Vector3(0, 0.62, -0.40), Vector3(W, 0.66, 0.20), 0.05, fab2, 3)
	back.rotation_degrees.x = -5
	for sx in [-1.0, 1.0]:
		var bc := cushion(n, "BackCushion", Vector3(sx * 0.525, 0.70, -0.27), Vector3(1.03, 0.50, 0.20), fab, 0.08)
		bc.rotation_degrees.x = -8
	# arms: boxed arms with a rolled top
	for sx in [-1.0, 1.0]:
		rbox(n, "Arm", Vector3(sx * (W * 0.5 + 0.10), 0.36, 0.0), Vector3(0.20, 0.52, 0.96), 0.04, fab2, 3)
		var roll := cyl(n, "ArmRoll", Vector3(sx * (W * 0.5 + 0.10), 0.62, 0.0), 0.105, 0.105, 0.96, fab, 20)
		roll.rotation_degrees.x = 90
		sphere(n, "ArmRollFront", Vector3(sx * (W * 0.5 + 0.10), 0.62, 0.48), 0.105, fab)
	# skirt seam line
	box(n, "SkirtLine", Vector3(0, 0.12, 0.465), Vector3(W - 0.02, 0.006, 0.004), seam)
	# feet
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var ft := cyl(n, "Foot", Vector3(sx * (W * 0.5 + 0.05), 0.045, sz * 0.38), 0.028, 0.022, 0.09, woodm, 12)
			ft.rotation_degrees.x = sz * 6
	# throw pillows
	var p1 := cushion(n, "Pillow", Vector3(-0.86, 0.62, -0.12), Vector3(0.38, 0.38, 0.14), fabric(Color(0.58, 0.47, 0.26)), 0.06)
	p1.rotation_degrees = Vector3(-14, 12, 10)
	var p2 := cushion(n, "Pillow2", Vector3(0.86, 0.62, -0.12), Vector3(0.36, 0.36, 0.14), fabric(Color(0.25, 0.34, 0.36)), 0.06)
	p2.rotation_degrees = Vector3(-14, -10, -8)
	# folded blanket over right arm
	rbox(n, "Blanket", Vector3(W * 0.5 + 0.10, 0.735, 0.02), Vector3(0.24, 0.03, 0.70), 0.012, fabric(Color(0.32, 0.38, 0.33)), 2)
	rbox(n, "BlanketHang", Vector3(W * 0.5 + 0.215, 0.60, 0.02), Vector3(0.025, 0.28, 0.70), 0.01, fabric(Color(0.32, 0.38, 0.33)), 2)
	return n

static func _shade_material(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = _noise_tex("shade", 0.5, Color(0.85, 0.85, 0.85), Color(1, 1, 1), 2)
	m.albedo_color = c
	m.roughness = 0.9
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 0.55
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

## Lamp shade: open truncated cone with trim rings at top and bottom.
static func lamp_shade(parent: Node, center: Vector3, r_top: float, r_bot: float, h: float, c: Color) -> void:
	var sm := _shade_material(c)
	var prof := [Vector2(r_bot, -h * 0.5), Vector2(r_top, h * 0.5)]
	mesh_node(parent, "Shade", lathe_mesh(prof, 32, false, false), sm, center)
	var trim := mat(Color(c.r * 0.7, c.g * 0.65, c.b * 0.55), 0.8)
	torus(parent, "ShadeTrimTop", center + Vector3(0, h * 0.5, 0), r_top - 0.006, r_top + 0.006, trim)
	torus(parent, "ShadeTrimBot", center + Vector3(0, -h * 0.5, 0), r_bot - 0.006, r_bot + 0.006, trim)
	# spider: 3 thin spokes to the centre
	for i in 3:
		var sp := box(parent, "Spoke", center + Vector3(0, h * 0.5 - 0.002, 0), Vector3(r_top * 2, 0.003, 0.003), trim)
		sp.rotation_degrees.y = i * 60
	cyl(parent, "Finial", center + Vector3(0, h * 0.5 + 0.015, 0), 0.008, 0.012, 0.025, mat(Color(0.65, 0.52, 0.25), 0.3, 0.8), 12)

## Table lamp with a turned ceramic base, brass neck and fabric drum/empire shade. Origin at base bottom.
static func table_lamp(parent: Node = null, pos := Vector3.ZERO, shade_color := Color(0.95, 0.80, 0.52)) -> Node3D:
	var n := node(parent, "TableLamp", pos)
	var ceramic := plastic(Color(0.16, 0.20, 0.24), 0.25)
	var brass := mat(Color(0.62, 0.48, 0.22), 0.3, 0.85)
	var prof := [
		Vector2(0.0, 0.0), Vector2(0.085, 0.0), Vector2(0.09, 0.015), Vector2(0.075, 0.03),
		Vector2(0.085, 0.08), Vector2(0.095, 0.15), Vector2(0.08, 0.22), Vector2(0.05, 0.27),
		Vector2(0.032, 0.30), Vector2(0.03, 0.33), Vector2(0.0, 0.33),
	]
	mesh_node(n, "Base", lathe_mesh(prof, 28, false, false), ceramic)
	torus(n, "BaseRing", Vector3(0, 0.16, 0), 0.088, 0.098, brass)
	cyl(n, "Neck", Vector3(0, 0.36, 0), 0.011, 0.011, 0.07, brass, 12)
	sphere(n, "Bulb", Vector3(0, 0.43, 0), 0.028, emissive(Color(1.0, 0.9, 0.7), 2.0))
	lamp_shade(n, Vector3(0, 0.45, 0), 0.135, 0.185, 0.22, shade_color)
	return n

## Floor lamp: round foot, slim pole, shade. Origin at floor.
static func floor_lamp(parent: Node = null, pos := Vector3.ZERO, shade_color := Color(0.92, 0.74, 0.48)) -> Node3D:
	var n := node(parent, "FloorLamp", pos)
	var brass := mat(Color(0.55, 0.42, 0.20), 0.32, 0.85)
	var dark := mat(Color(0.12, 0.10, 0.09), 0.4, 0.6)
	var foot := [Vector2(0.0, 0.0), Vector2(0.17, 0.0), Vector2(0.175, 0.012), Vector2(0.15, 0.025), Vector2(0.05, 0.04), Vector2(0.0, 0.04)]
	mesh_node(n, "Foot", lathe_mesh(foot, 28, false, false), dark)
	cyl(n, "Pole", Vector3(0, 0.75, 0), 0.014, 0.016, 1.44, brass, 14)
	sphere(n, "PoleKnuckle", Vector3(0, 0.62, 0), 0.024, brass)
	cyl(n, "Neck", Vector3(0, 1.49, 0), 0.01, 0.01, 0.06, brass, 12)
	lamp_shade(n, Vector3(0, 1.58, 0), 0.19, 0.27, 0.30, shade_color)
	return n

## One book. size = (thickness, height, depth). Spine faces -Z by default... spine faces +Z? We put spine at +Z? Use +X as spine? Simpler: spine faces -X? We'll orient: book standing, spine toward +Z.
static func book(parent: Node, pos: Vector3, thick: float, h: float, depth: float, col: Color, lean_deg := 0.0) -> Node3D:
	var n := node(parent, "Book", pos)
	var cover := mat(col, 0.65)
	var pages := mat(Color(0.90, 0.87, 0.78), 0.9)
	box(n, "Pages", Vector3(0, h * 0.5, -0.004), Vector3(thick - 0.004, h - 0.008, depth - 0.006), pages)
	for sx in [-1.0, 1.0]:
		box(n, "Cover", Vector3(sx * (thick * 0.5 - 0.001), h * 0.5, 0), Vector3(0.0022, h, depth), cover)
	rbox(n, "Spine", Vector3(0, h * 0.5, depth * 0.5 - 0.003), Vector3(thick, h, 0.007), 0.002, cover, 2)
	# spine bands / title block
	box(n, "SpineBand", Vector3(0, h * 0.78, depth * 0.5 + 0.001), Vector3(thick * 0.8, 0.006, 0.001), mat(Color(0.9, 0.82, 0.55), 0.5))
	box(n, "SpineBand2", Vector3(0, h * 0.18, depth * 0.5 + 0.001), Vector3(thick * 0.8, 0.006, 0.001), mat(Color(0.9, 0.82, 0.55), 0.5))
	if absf(lean_deg) > 0.01:
		n.rotation_degrees.z = lean_deg
	return n

## Bookshelf with books, a couple leaning, a horizontal stack. 1.0 wide, 2.0 tall. Back at -Z, open toward +Z.
static func bookshelf(parent: Node = null, pos := Vector3.ZERO, seed := 7) -> Node3D:
	var n := node(parent, "Bookshelf", pos)
	var wm := wood(Color(0.72, 0.52, 0.36), 0.55)
	var W := 1.0; var H := 2.0; var D := 0.32
	for sx in [-1.0, 1.0]:
		box(n, "Side", Vector3(sx * (W * 0.5 - 0.015), H * 0.5, 0), Vector3(0.03, H, D), wm)
	box(n, "Back", Vector3(0, H * 0.5, -D * 0.5 + 0.006), Vector3(W, H, 0.012), wood(Color(0.5, 0.36, 0.25), 0.7))
	box(n, "Top", Vector3(0, H - 0.015, 0), Vector3(W, 0.03, D), wm)
	box(n, "Plinth", Vector3(0, 0.04, 0), Vector3(W, 0.08, D), wm)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var rows := 4
	for r in rows:
		var y := 0.08 + r * 0.47
		box(n, "Shelf", Vector3(0, y + 0.012, 0), Vector3(W - 0.06, 0.024, D - 0.01), wm)
		var x := -W * 0.5 + 0.04
		var end := W * 0.5 - 0.05
		var i := 0
		while x < end - 0.04:
			var t := rng.randf_range(0.022, 0.055)
			var h := rng.randf_range(0.21, 0.33)
			var dep := rng.randf_range(0.16, 0.23)
			var col := Color.from_hsv(rng.randf(), rng.randf_range(0.3, 0.65), rng.randf_range(0.3, 0.72))
			var lean := 0.0
			if rng.randf() < 0.12 and x < end - 0.12:
				lean = -14.0
			book(n, Vector3(x + t * 0.5, y + 0.024, 0.02), t, h, dep, col, lean)
			x += t + 0.003 + (0.05 if lean != 0.0 else 0.0)
			i += 1
			if i > 3 and rng.randf() < 0.12:
				# horizontal stack
				var sw := rng.randf_range(0.14, 0.2)
				if x + sw < end:
					for k in 3:
						var b := book(n, Vector3(x + sw * 0.5, y + 0.024 + k * 0.03, 0.02), sw, 0.028, dep, Color.from_hsv(rng.randf(), 0.5, 0.55))
						b.rotation_degrees.z = 90
						b.rotation_degrees.y = 90
					x += sw + 0.01
		# small ornament on one shelf
		if r == 3:
			pass
	return n
