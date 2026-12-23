class_name LookPass
extends RefCounted
## v5 graphics push: after the town is built, swap the flat greybox colours for
## procedural PBR surfaces (asphalt with cracks + puddles, slab sidewalks,
## grass, plaster), mute the over-bright base colours, and sprinkle decals
## (oil stains, manholes, grime, friendly graffiti tags) along the streets.

static var asphalt_mats: Array[ShaderMaterial] = []    # DayNight makes these wet at night
static var _swap := {}
const CC0_DIR := "res://assets/materials/decals_cc0/"
const CC0_DECALS := {"manhole": "ManholeCover009", "crack": "AsphaltDamage001", "gum": "ChewingGum001", "leak": "Leaking004"}     # old flat StandardMaterial3D -> new textured ShaderMaterial

static func _same(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.02

static func _texture(m: StandardMaterial3D, kind: String, tint: Color, scale_m: float, world_space: bool) -> void:
	var nm := TexGen.make(kind, tint, false, scale_m, not world_space)
	_swap[m] = nm
	# looks pass §2: real CC0 Poly Haven surfaces, calibrated to the same palette colour
	match kind:
		"asphalt": PbrLib.apply_to_shader(nm, "asphalt_02", Color("#4A4A4E"), 3.0)
		"sidewalk": PbrLib.apply_to_shader(nm, "concrete_pavement", Color("#AAA59B"), 1.8)
		"grass": PbrLib.apply_to_shader(nm, "leafy_grass", Color("#668F54"), 2.0)
		"plaster":
			if world_space:
				PbrLib.apply_to_shader(nm, "white_stucco_02", tint, 1.5, 0.7)
	if kind == "asphalt":
		asphalt_mats.append(nm)
		nm.set_shader_parameter("macro_var", 0.1)
	elif kind == "grass":     # v6: lawns get bigger, stronger patches (sun-dried vs lush)
		nm.set_shader_parameter("macro_var", 0.22)
		nm.set_shader_parameter("macro_m", 14.0)

static func _retexture_cache(cache: Dictionary, road: Color, walk: Color, grass: Color) -> void:
	for key in cache:
		var m = cache[key]
		if not (m is StandardMaterial3D) or m.emission_enabled or m.albedo_texture != null:
			continue
		var c: Color = m.albedo_color
		if c.a < 0.99 or m.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue
		if _same(c, road):
			_texture(m, "asphalt", Color(0.28, 0.28, 0.3), 6.0, true)
		elif _same(c, walk):
			_texture(m, "sidewalk", Color(0.79, 0.77, 0.74), 3.0, true)    # v6: warm stone, not lavender
		elif _same(c, grass) or (c.g > c.r + 0.2 and c.g > c.b + 0.2):
			_texture(m, "grass", ArtDirection.PAL["grass"].lightened(0.04), 5.0, true)    # v6: lush storybook green (was #6B9A6E)
		else:
			_texture(m, "plaster", TownArt.mute(c, 0.3), 2.0, false)

static func apply(world: WorldBuilder, town: TownBuilder) -> void:
	_retexture_cache(world._mat_cache, WorldBuilder.C_ROAD, WorldBuilder.C_SIDEWALK, TownBuilder.C_GRASS)
	_retexture_cache(town._cache, TownBuilder.C_ROAD, TownBuilder.C_WALK, TownBuilder.C_GRASS)
	# swap the flat materials on every mesh in the world for the textured ones
	var stack: Array[Node] = [town.root]
	var n_swapped := 0
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is GeometryInstance3D and n.material_override != null and _swap.has(n.material_override):
			n.material_override = _swap[n.material_override]
			n_swapped += 1
	_decals(town)
	# corner wear: oil + grime where every two roads cross (curb cuts, turning cars)
	for hr in TownData.ROADS:
		if absf(float(hr[1]) - float(hr[3])) > 0.01:
			continue
		for vr in TownData.ROADS:
			if absf(float(vr[0]) - float(vr[2])) > 0.01:
				continue
			var x: float = vr[0]
			var z: float = hr[1]
			if x < minf(hr[0], hr[2]) - 0.1 or x > maxf(hr[0], hr[2]) + 0.1 or z < minf(vr[1], vr[3]) - 0.1 or z > maxf(vr[1], vr[3]) + 0.1:
				continue
			var y := TownData.ground_y(x, z) + 0.1
			var p := town.chunk_at(x, z)
			for c in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				_decal(p, "grime", Vector3(x + c.x * 6.5, y, z + c.y * 6.5), 3.0, c.angle(), 45.0)
			_decal(p, "oil", Vector3(x + 2.0, y, z - 1.5), 2.6, 0.7, 50.0)

## v5: deliberate wear at ledge bases / corners / curb cuts (not random noise)
static func ground_wear(parent: Node3D, pos: Vector3, size: float) -> void:
	_decal(parent, "grime", pos + Vector3(0, 0.1, 0), size, randf() * TAU, 45.0)

static func _decal(parent: Node3D, kind: String, pos: Vector3, size: float, yaw: float, far := 50.0) -> Decal:
	var d := Decal.new()
	if CC0_DECALS.has(kind) and ResourceLoader.exists(CC0_DIR + CC0_DECALS[kind] + "_albedo.png"):
		# looks pass §3: ambientCG CC0 decals (cracks, manholes); High fades at 40 m, Medium 25 m, none at Low
		var q := PbrLib.pick_quality()
		if q == "low":
			d.free()
			return null
		d.texture_albedo = load(CC0_DIR + CC0_DECALS[kind] + "_albedo.png")
		d.texture_normal = load(CC0_DIR + CC0_DECALS[kind] + "_normal.png")
		d.normal_fade = 0.3
		d.upper_fade = 0.3
		d.lower_fade = 0.3
		far = 40.0 if q == "high" else 25.0
	else:
		d.texture_albedo = TexGen.decal_tex(kind)
	d.size = Vector3(size, 0.6, size)
	d.position = pos
	d.rotation.y = yaw
	d.distance_fade_enabled = true
	d.distance_fade_begin = far - (15.0 if far > 30.0 else 8.0)
	d.distance_fade_length = 15.0 if far > 30.0 else 8.0
	d.cull_mask = 1
	if kind == "puddle":
		d.albedo_mix = 0.55
	parent.add_child(d)
	return d

static func _decals(town: TownBuilder) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 9091
	for r in TownData.ROADS:
		var a := Vector3(r[0], 0, r[1])
		var b := Vector3(r[2], 0, r[3])
		var w: float = r[4]
		var horiz := absf(a.z - b.z) < 0.01
		var len := a.distance_to(b)
		var k := rng.randf_range(4.0, 12.0)
		while k < len:
			var q := a.lerp(b, k / len)
			var lateral := rng.randf_range(-w * 0.4, w * 0.4)
			q += Vector3(0, 0, lateral) if horiz else Vector3(lateral, 0, 0)
			q.y = TownData.ground_y(q.x, q.z) + 0.1
			var parent := town.chunk_at(q.x, q.z)
			var roll := rng.randf()
			if roll < 0.35:
				_decal(parent, "oil", q, rng.randf_range(1.2, 2.4), rng.randf() * TAU)
			elif roll < 0.5:
				var mh := q
				mh.x = a.x if not horiz else mh.x
				mh.z = a.z if horiz else mh.z
				_decal(parent, "manhole", mh, 0.75, 0.0, 40.0)
			elif roll < 0.75:
				_decal(parent, "puddle", q, rng.randf_range(1.5, 3.5), rng.randf() * TAU)
			elif roll < 0.87:
				_decal(parent, "grime", q, rng.randf_range(2.0, 4.0), rng.randf() * TAU)
			else:
				_decal(parent, "crack", q, rng.randf_range(1.0, 1.45), rng.randf() * TAU)   # looks pass: CC0 road cracks
			k += rng.randf_range(9.0, 20.0)

## Friendly graffiti tag on a wall: plane facing `normal`.
static func wall_tag(parent: Node3D, pos: Vector3, normal: Vector3, size := 2.2) -> void:
	var d := Decal.new()
	d.texture_albedo = TexGen.decal_tex("tag")
	d.size = Vector3(size, 0.5, size * 0.6)
	d.distance_fade_enabled = true
	d.distance_fade_begin = 75.0
	d.distance_fade_length = 15.0
	parent.add_child(d)
	# decals project along their local -Y: point -Y into the wall
	var up := normal.normalized()
	var side := up.cross(Vector3.UP).normalized()
	d.global_transform = Transform3D(Basis(side, up, side.cross(up)), pos)
