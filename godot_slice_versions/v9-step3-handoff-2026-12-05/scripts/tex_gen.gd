class_name TexGen
extends RefCounted
## Procedural PBR textures for the v5 graphics push, all generated in code at
## startup (original, no downloaded assets). Albedo maps are near-white/grey so
## the town's palette (vertex colour / albedo colour) still tints them; normal
## maps come from the same height field. Results are cached and shared, so the
## whole town uses a handful of materials (good for batching).

const SIZE := 256
static var _tex := {}
static var _mats := {}

static func _noise(seed: int, freq: float, octaves := 4) -> FastNoiseLite:
	var n := FastNoiseLite.new()
	n.seed = seed
	n.frequency = freq
	n.fractal_octaves = octaves
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	return n

static func _tile_noise(n: FastNoiseLite, x: float, y: float, s: int) -> float:
	# seamless: blend 4 samples (cheap trick, fine for 256 px tiles)
	var fx := x / s
	var fy := y / s
	var a := n.get_noise_2d(x, y)
	var b := n.get_noise_2d(x - s, y)
	var c := n.get_noise_2d(x, y - s)
	var d := n.get_noise_2d(x - s, y - s)
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fy)

## Returns [albedo ImageTexture, normal ImageTexture, roughness ImageTexture]
static func get_set(kind: String) -> Array:
	if _tex.has(kind):
		return _tex[kind]
	var alb := Image.create(SIZE, SIZE, false, Image.FORMAT_RGB8)
	var hgt := Image.create(SIZE, SIZE, false, Image.FORMAT_RGB8)
	var rgh := Image.create(SIZE, SIZE, false, Image.FORMAT_RGB8)
	var n1 := _noise(kind.hash() & 0xffff, 0.03)
	var n2 := _noise((kind.hash() >> 8) & 0xffff, 0.18, 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = kind.hash()
	var brick_tone := {}
	# native seamless noise images (fast) instead of per-pixel script noise
	var im1: Image = n1.get_seamless_image(SIZE, SIZE)
	var im2: Image = n2.get_seamless_image(SIZE, SIZE)
	for y in SIZE:
		for x in SIZE:
			var big := im1.get_pixel(x, y).r * 2.0 - 1.0      # -1..1 large stains
			var fine := im2.get_pixel(x, y).r * 2.0 - 1.0     # grain
			var v := 0.92 + big * 0.06 + fine * 0.03
			var h := 0.5 + fine * 0.15
			var r := 0.85 + fine * 0.08
			match kind:
				"brick":
					var row := y / 16
					var off := 16 if row % 2 == 1 else 0
					var bx := (x + off) % SIZE / 32
					var mortar := (y % 16) < 2 or ((x + off) % 32) < 2
					var key := row * 100 + bx
					if not brick_tone.has(key):
						brick_tone[key] = rng.randf_range(0.82, 1.0)
					if mortar:
						v = 1.0 + fine * 0.03
						h = 0.25
						r = 0.95
					else:
						v = brick_tone[key] * (0.9 + big * 0.08 + fine * 0.06)
						h = 0.6 + fine * 0.1
				"siding":
					var board := y % 20
					v = 0.95 - (0.12 if board < 2 else 0.0) - float(board) * 0.004 + fine * 0.03 + big * 0.03
					h = 0.3 if board < 2 else 0.55 + float(board) * 0.01
					r = 0.75
				"concrete":
					var seam := (x % 128) < 1 or (y % 128) < 1
					v = 0.9 + big * 0.07 + fine * 0.04 - (0.08 if seam else 0.0)
					h = 0.3 if seam else 0.5 + fine * 0.1
					# a few drip streaks
					if (x * 7 + 13) % 61 < 2 and fine > -0.2:
						v -= 0.05 * (1.0 - float(y) / SIZE)
				"metal":
					var ridge := sin(float(x) / SIZE * TAU * 16.0)
					v = 0.88 + ridge * 0.06 + big * 0.05
					h = 0.5 + ridge * 0.4
					r = 0.55 + big * 0.1
				"asphalt":
					var speck := 1.0 if fine > 0.55 else 0.0
					v = 0.82 + big * 0.12 + fine * 0.08 + speck * 0.12
					h = 0.5 + fine * 0.25
					r = 0.9 - (0.55 if big > 0.42 else 0.0)        # puddle patches: shiny when wet
				"sidewalk":
					var joint := (x % 85) < 2 or (y % 85) < 2
					v = 0.93 + big * 0.05 + fine * 0.035 - (0.12 if joint else 0.0)
					h = 0.25 if joint else 0.5 + fine * 0.08
					r = 0.9
				"grass":
					v = 0.86 + big * 0.12 + fine * 0.1
					h = 0.5 + fine * 0.3
					r = 0.95
				"plaster":
					v = 0.95 + big * 0.04 + fine * 0.025
					h = 0.5 + fine * 0.08
			alb.set_pixel(x, y, Color(v, v, v) if kind != "grass" else Color(v * 0.95, v, v * 0.92))
			hgt.set_pixel(x, y, Color(h, h, h))
			rgh.set_pixel(x, y, Color(r, r, r))
	if kind == "asphalt":
		_cracks(alb, hgt, rng)
	hgt.bump_map_to_normal_map(3.0 if kind in ["brick", "siding", "metal", "sidewalk"] else 1.5)
	for im in [alb, hgt, rgh]:
		im.generate_mipmaps()
	var set := [ImageTexture.create_from_image(alb), ImageTexture.create_from_image(hgt), ImageTexture.create_from_image(rgh)]
	_tex[kind] = set
	return set

static func _cracks(alb: Image, hgt: Image, rng: RandomNumberGenerator) -> void:
	for c in 6:
		var p := Vector2(rng.randf() * SIZE, rng.randf() * SIZE)
		var d := Vector2.from_angle(rng.randf() * TAU)
		for s in 90:
			d = d.rotated(rng.randf_range(-0.5, 0.5))
			p += d
			var x := int(posmod(int(p.x), SIZE))
			var y := int(posmod(int(p.y), SIZE))
			alb.set_pixel(x, y, Color(0.45, 0.45, 0.47))
			hgt.set_pixel(x, y, Color(0.15, 0.15, 0.15))

## A shared PBR material for a surface kind (ShaderMaterial using
## shaders/town_surface.gdshader). tint = colour multiplier; vc = multiply by
## mesh vertex colours; scale_m = metres per texture tile; local = object space
## projection (for things that move).
static var _shader: Shader
static func mat(kind: String, tint := Color.WHITE, vc := false, scale_m := 3.0, local := false) -> ShaderMaterial:
	var key := "%s|%s|%s|%s|%s" % [kind, tint.to_html(), vc, scale_m, local]
	if _mats.has(key):
		return _mats[key]
	var m := make(kind, tint, vc, scale_m, local)
	_mats[key] = m
	return m

## Always a new (unshared) material.
static func make(kind: String, tint := Color.WHITE, vc := false, scale_m := 3.0, local := false) -> ShaderMaterial:
	if _shader == null:
		_shader = load("res://shaders/town_surface.gdshader")
	var set := get_set(kind)
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("albedo_tex", set[0])
	m.set_shader_parameter("normal_tex", set[1])
	m.set_shader_parameter("rough_tex", set[2])
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("tile_m", scale_m)
	m.set_shader_parameter("use_vertex_color", vc)
	m.set_shader_parameter("local_space", local)
	return m

# ------------------------------------------------------------------ decals
static func decal_tex(kind: String) -> ImageTexture:
	var key := "decal_" + kind
	if _tex.has(key):
		return _tex[key]
	var s := 128
	var im := Image.create(s, s, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var rng := RandomNumberGenerator.new()
	rng.seed = kind.hash()
	var n := _noise(kind.hash() & 0xfff, 0.08, 3)
	var c := Vector2(s, s) * 0.5
	for y in s:
		for x in s:
			var p := Vector2(x, y)
			var r := p.distance_to(c) / (s * 0.5)
			var nz := n.get_noise_2d(x, y)
			match kind:
				"oil":
					var a := clampf((1.0 - r + nz * 0.5) * 1.6 - 0.5, 0.0, 0.75)
					im.set_pixel(x, y, Color(0.08, 0.07, 0.1, a))
				"manhole":
					if r < 0.92:
						var ring := absf(r - 0.85) < 0.05
						var grid := (x / 10 + y / 10) % 2 == 0 and r < 0.7
						var v := 0.22 if ring else (0.3 if grid else 0.26)
						im.set_pixel(x, y, Color(v, v, v * 1.1, 1.0))
				"grime":
					var a := clampf((0.8 - r) * 1.2 + nz * 0.6, 0.0, 0.55)
					im.set_pixel(x, y, Color(0.25, 0.22, 0.2, a))
				"spill":
					var a := clampf(1.0 - pow(r, 1.6), 0.0, 1.0)
					a *= clampf(float(y) / s * 1.6, 0.0, 1.0)    # brighter near the shop
					im.set_pixel(x, y, Color(1.0, 1.0, 1.0, a * 0.9))
				"puddle":
					var a := clampf((0.9 - r + nz * 0.4) * 3.0, 0.0, 0.85)
					im.set_pixel(x, y, Color(0.2, 0.22, 0.3, a))
	if kind == "tag":
		# a friendly made-up graffiti tag: a few thick coloured strokes
		var cols := [Color(1.0, 0.3, 0.7), Color(0.2, 0.9, 1.0), Color(1.0, 0.8, 0.25), Color(0.7, 1.0, 0.25)]
		for st in 5:
			var p := Vector2(rng.randf_range(15, 113), rng.randf_range(30, 98))
			var d := Vector2.from_angle(rng.randf() * TAU)
			var col: Color = cols[st % 4]
			for k in 60:
				d = d.rotated(rng.randf_range(-0.35, 0.35))
				p += d * 1.5
				for oy in range(-3, 4):
					for ox in range(-3, 4):
						var q := p + Vector2(ox, oy)
						if q.x >= 0 and q.y >= 0 and q.x < s and q.y < s and Vector2(ox, oy).length() < 3.2:
							im.set_pixel(int(q.x), int(q.y), col)
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	_tex[key] = t
	return t
