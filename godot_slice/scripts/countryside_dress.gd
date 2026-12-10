class_name CountrysideDress
extends RefCounted
## Looks pass §6: countryside ground shader (CC0 grass + dirt road, soft edges), grass clumps and rocks
## as chunked MultiMeshes. Uses its OWN random generator so Outskirts' RNG (travellers, deer: things the
## agent bridge observes) keeps exactly the same sequence.

const CELL := 30.0
const CLUMPS := {"low": 1.5, "medium": 3.0, "high": 6.0}       # per 10 m2
const CLUMP_RANGE := {"low": 20.0, "medium": 32.0, "high": 45.0}
const CLUMP_AREA := Rect2(190, -340, 280, 410)
static var clump_mmis: Array = []
static var _clump_tex: ImageTexture

static func ground_material(o: Outskirts) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/countryside_ground.gdshader")
	m.set_shader_parameter("grass_alb", PbrLib.tex("leafy_grass", "diff"))
	m.set_shader_parameter("grass_nor", PbrLib.tex("leafy_grass", "nor"))
	m.set_shader_parameter("grass_rgh", PbrLib.tex("leafy_grass", "rough"))
	m.set_shader_parameter("path_alb", PbrLib.tex("grass_path_3", "diff"))
	m.set_shader_parameter("path_nor", PbrLib.tex("grass_path_3", "nor"))
	m.set_shader_parameter("path_rgh", PbrLib.tex("grass_path_3", "rough"))
	var gm: Vector3 = PbrLib.SETS["leafy_grass"][0]
	var pm: Vector3 = PbrLib.SETS["grass_path_3"][0]
	m.set_shader_parameter("grass_mean", gm)
	m.set_shader_parameter("path_mean", pm)
	m.set_shader_parameter("half_w", Outskirts.ROAD_W * 0.5)
	var segs := PackedVector4Array()
	for e in Outskirts.EDGES:
		var a: Vector2 = Outskirts.NODES[e[0]]
		var b: Vector2 = Outskirts.NODES[e[1]]
		segs.append(Vector4(a.x, a.y, b.x, b.y))
	m.set_shader_parameter("segs", segs)
	m.set_shader_parameter("seg_count", segs.size())
	var discs := PackedVector4Array()
	for k in Outskirts.NODES:
		var p: Vector2 = Outskirts.NODES[k]
		discs.append(Vector4(p.x, p.y, Outskirts.ROAD_W * 0.8, 0))
	m.set_shader_parameter("discs", discs)
	m.set_shader_parameter("disc_count", discs.size())
	PbrLib._users.append([m, "leafy_grass"])    # retier swaps albedo/normal/rough for the grass set
	return m

static func _blade_texture() -> ImageTexture:
	if _clump_tex:
		return _clump_tex
	var s := 64
	var im := Image.create(s, s, true, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var r := RandomNumberGenerator.new()
	r.seed = 31
	for b in 14:
		var x0 := r.randf_range(6, s - 6)
		var lean := r.randf_range(-10, 10)
		var hgt := r.randf_range(s * 0.55, s * 0.98)
		var g := r.randf_range(0.75, 1.0)
		for y in int(hgt):
			var t := float(y) / hgt
			var w := lerpf(2.2, 0.4, t)
			var cx := x0 + lean * t * t
			for x in range(int(cx - w), int(cx + w) + 1):
				if x >= 0 and x < s:
					im.set_pixel(x, s - 1 - y, Color(0.55 * g * lerpf(0.75, 1.1, t), 0.72 * g * lerpf(0.75, 1.1, t), 0.36 * g, 1.0))
	im.generate_mipmaps()
	_clump_tex = ImageTexture.create_from_image(im)
	return _clump_tex

static func _clump_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 3:
		var a := k * PI / 3.0
		var dx := Vector3(cos(a), 0, sin(a)) * 0.3
		var n := Vector3(-sin(a), 0.6, cos(a)).normalized()
		var v := [-dx, dx, dx + Vector3(0, 0.5, 0), -dx + Vector3(0, 0.5, 0)]
		var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for i in [0, 2, 1, 0, 3, 2]:
			st.set_normal(Vector3.UP.lerp(n, 0.3).normalized())
			st.set_uv(uv[i])
			st.add_vertex(v[i])
	return st.commit()

static func dress(o: Outskirts, q: String) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6161
	var root := Node3D.new()
	root.name = "CountrysideDress"
	o.root.add_child(root)
	# --- grass clumps: crossed 3-quad cards, alpha scissor, no shadows, chunked 30 m cells
	var cm := StandardMaterial3D.new()
	cm.albedo_texture = _blade_texture()
	cm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	cm.alpha_scissor_threshold = 0.5
	cm.cull_mode = BaseMaterial3D.CULL_DISABLED
	cm.vertex_color_use_as_albedo = true
	cm.roughness = 0.9
	cm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var mesh := _clump_mesh()
	var per_cell := int(CELL * CELL / 10.0 * CLUMPS["high"])
	var nx := int(ceil(CLUMP_AREA.size.x / CELL))
	var nz := int(ceil(CLUMP_AREA.size.y / CELL))
	var tints := [Color("#668F54"), Color("#57854D"), Color("#8C9452"), Color("#739961")]
	for ix in nx:
		for iz in nz:
			var x0 := CLUMP_AREA.position.x + ix * CELL
			var z0 := CLUMP_AREA.position.y + iz * CELL
			var xf: Array[Transform3D] = []
			var cols: Array[Color] = []
			for i in per_cell:
				var p := Vector2(x0 + rng.randf() * CELL, z0 + rng.randf() * CELL)
				var rd := o.road_dist(p)
				var sc := rng.randf_range(0.7, 1.5)
				var hf := rng.randf_range(0.8, 1.4)
				var yaw := rng.randf() * TAU
				var c: Color = tints[rng.randi() % 4]
				if rd < Outskirts.ROAD_W * 0.5 + 1.5 + rng.randf_range(-0.6, 0.6):
					continue
				xf.append(Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(sc, sc * hf, sc)), Vector3(p.x, 0.0, p.y)))
				cols.append(c.lightened(rng.randf_range(-0.08, 0.1)))
			if xf.is_empty():
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = mesh
			mm.instance_count = xf.size()
			for i in xf.size():
				mm.set_instance_transform(i, xf[i])
				mm.set_instance_color(i, cols[i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = cm
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.visibility_range_end_margin = 8.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			mi.set_meta("full", xf.size())
			root.add_child(mi)
			clump_mmis.append(mi)
	# --- rocks: squashed spheres, dry_mud_field_001 tinted #85807A, 0.2 per 10 m2 (0.4 near the path), 20% sunk
	var sph := SphereMesh.new()
	sph.radius = 0.5
	sph.height = 1.0
	sph.radial_segments = 10
	sph.rings = 6
	var rmat := PbrLib.material("dry_mud_field_001", Color("#85807A"), 1.2)
	var rocks: Array[Transform3D] = []
	var area := CLUMP_AREA.size.x * CLUMP_AREA.size.y
	for i in int(area / 10.0 * 0.2):
		var p := Vector2(CLUMP_AREA.position.x + rng.randf() * CLUMP_AREA.size.x, CLUMP_AREA.position.y + rng.randf() * CLUMP_AREA.size.y)
		var roll := rng.randf()
		var s := rng.randf_range(0.15, 0.25) if roll < 0.7 else (rng.randf_range(0.25, 0.6) if roll < 0.96 else rng.randf_range(0.45, 1.8))
		var rd := o.road_dist(p)
		if rd < Outskirts.ROAD_W * 0.5 + 0.3 or (rd > 8.0 and rng.randf() < 0.5):
			continue
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(1.3, 0.6, 1.0) * s * 2.0)
		rocks.append(Transform3D(b, Vector3(p.x, s * 0.36, p.y)))   # 20% of the height sunk
	var rmm := MultiMesh.new()
	rmm.transform_format = MultiMesh.TRANSFORM_3D
	rmm.mesh = sph
	rmm.instance_count = rocks.size()
	for i in rocks.size():
		rmm.set_instance_transform(i, rocks[i])
	var rmi := MultiMeshInstance3D.new()
	rmi.multimesh = rmm
	rmi.material_override = rmat
	rmi.visibility_range_end = 70.0
	rmi.visibility_range_end_margin = 8.0
	rmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	rmi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	root.add_child(rmi)
	apply_quality(q)

static func apply_quality(q: String) -> void:
	# looks pass: on lavapipe, alpha-scissor grass is the next cut after SSIL / SSAO High (already off at Medium).
	# Real GPUs keep the Medium density (3 / 10 m2). High --no-soft-caps keeps High density on the box too.
	var use := q
	if DayNight.software_gpu() and q != "high":
		use = "off"
	var share: float = 0.0 if use == "off" else CLUMPS.get(use, 3.0) / CLUMPS["high"]
	for mi in clump_mmis:
		if not is_instance_valid(mi):
			continue
		mi.visible = use != "off"
		if use == "off":
			mi.multimesh.visible_instance_count = 0
			continue
		mi.visibility_range_end = CLUMP_RANGE.get(use, 32.0)
		mi.multimesh.visible_instance_count = maxi(1, int(int(mi.get_meta("full")) * share))
