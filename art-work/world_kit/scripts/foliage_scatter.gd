## FoliageScatter — deterministic PNW forest scatter as per-cell MultiMeshInstance3D (Graphy 2 World Graphics Kit, ours).
## Rules (WORLD_ART 4.4): no trees on road / town pad / trail strip / open water / cliffs; a dense 10-15 m forest edge band
## around the town and along the trail; alders + ferns favour wet ground (moisture map), firs the drier slopes;
## overlook clearing (from features.json) kept open. Trees close to the trail, road or pad get cheap cylinder colliders.
## Visibility ranges follow Codet's world_build classes (tree/foliage 220 m + 30 m margin; ferns closer).
extends Node3D

const KIT := "res://world_kit"
@export var seed := 1909
@export var cell_size := 128.0
@export var fern_cell_size := 64.0
## trees per hectare in ordinary forest / in the near-trail corridor & forest edge
@export var tree_density_ha := 34.0
@export var corridor_density_ha := 70.0
@export var corridor_width_m := 140.0
@export var fern_density_m2 := 0.01
@export var fern_corridor_density_m2 := 0.11
@export var boulder_density_ha := 1.2
@export var tree_visibility_end := 220.0
@export var tree_visibility_margin := 30.0
@export var fern_visibility_end := 60.0
## far-forest impostors (crossed billboard quads baked from the props, 4 tris) take over from the real trees out to this distance
@export var far_trees := true
@export var far_visibility_end := 2600.0
@export var boulder_visibility_end := 150.0
@export var collider_near_trail_m := 40.0
@export var build_colliders := true
@export var cast_shadows := true

var heightmap: WKHeightmap
var features := {}
## optional (set by HarborValleyWorld before _ready): per-district tree/fern density + alder bias, and extra clearings
var district_map: WKDistrictMap
var extra_keep_out: Array = []   # [[Vector2 centre, radius_m], ...] e.g. district buildings / props
var sea_y := -1000.0
## Harbor (Dec 11): nothing grows below sea level + margin (features.json "sea"); set by harbor terrain
@export var sea_margin_m := 1.2
var _dgrid := {}                 # 16 m grid: Vector2i -> Vector3(tree_mul, fern_mul, alder_bias)
const DGRID := 16.0
var stats := {}
var _masks: Image
var _moist: Image
var _fields: Image   # R trail dist, G town dist, B creek dist (metres, 0-255)

class Species:
	var id: String
	var mesh: Mesh
	var trunk_r := 0.4
	var far_mesh: Mesh
	var scale_min := 0.8
	var scale_max := 1.15
	var xforms := {}   # cell key -> Array[Transform3D]

func _ready() -> void:
	if heightmap == null: heightmap = WKHeightmap.load_default()
	if features.is_empty(): features = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/data/features.json"))
	var t0 := Time.get_ticks_msec()
	_masks = _img(KIT + "/terrain/terrain_masks.png")
	_moist = _img(KIT + "/terrain/terrain_moisture.png")
	_fields = _img(KIT + "/terrain/scatter_fields.png")
	scatter()
	stats["build_ms"] = Time.get_ticks_msec() - t0
	print("FoliageScatter: ", stats)

func _build_dgrid() -> void:
	_dgrid.clear()
	if district_map == null and extra_keep_out.is_empty(): return
	var x := heightmap.min_x
	while x <= heightmap.max_x + DGRID:
		var z := heightmap.min_z
		while z <= heightmap.max_z + DGRID:
			var w: Dictionary = district_map.weights_at(x, z) if district_map else {}
			var v := Vector3(1, 1, 0) if w.is_empty() else Vector3.ZERO
			for k in w:
				var f: Dictionary = district_map.get_district(k).get("foliage", {})
				v += Vector3(f.get("tree_density_mul", 1.0), f.get("fern_density_mul", 1.0), f.get("alder_bias", 0.0)) * float(w[k])
			_dgrid[Vector2i(roundi((x - heightmap.min_x) / DGRID), roundi((z - heightmap.min_z) / DGRID))] = v
			z += DGRID
		x += DGRID
	# clearings: zero trees/ferns in every grid cell a clearing circle touches (cheap; no per-candidate loop)
	for ko in extra_keep_out:
		var c: Vector2 = ko[0]; var r: float = ko[1] + DGRID * 0.5
		for gx in range(roundi((c.x - r - heightmap.min_x) / DGRID), roundi((c.x + r - heightmap.min_x) / DGRID) + 1):
			for gz in range(roundi((c.y - r - heightmap.min_z) / DGRID), roundi((c.y + r - heightmap.min_z) / DGRID) + 1):
				var cell := Vector2(heightmap.min_x + gx * DGRID, heightmap.min_z + gz * DGRID)
				if cell.distance_to(c) <= r: _dgrid[Vector2i(gx, gz)] = Vector3(0, 0, 0)

func _dmul(x: float, z: float) -> Vector3:
	if _dgrid.is_empty(): return Vector3(1, 1, 0)
	return _dgrid.get(Vector2i(roundi((x - heightmap.min_x) / DGRID), roundi((z - heightmap.min_z) / DGRID)), Vector3(1, 1, 0))

static func _img(p: String) -> Image:
	var tex: Texture2D = load(p)
	var im := tex.get_image()
	if im.is_compressed(): im.decompress()
	return im

static func mesh_from_glb(path: String) -> Mesh:
	var inst := (load(path) as PackedScene).instantiate()
	var found: Mesh = null
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		found = (mi as MeshInstance3D).mesh
		break
	inst.free()
	return found

func _sp(id: String, trunk_r: float, smin: float, smax: float) -> Species:
	var s := Species.new(); s.id = id; s.mesh = mesh_from_glb(KIT + "/props/%s.glb" % id)
	s.trunk_r = trunk_r; s.scale_min = smin; s.scale_max = smax
	return s

func _field(x: float, z: float) -> Color:
	var uv := heightmap.uv_at(x, z)
	return _fields.get_pixel(clampi(int(uv.x * _fields.get_width()), 0, _fields.get_width() - 1), clampi(int(uv.y * _fields.get_height()), 0, _fields.get_height() - 1))

func _mask(x: float, z: float) -> Color:
	var uv := heightmap.uv_at(x, z)
	return _masks.get_pixel(clampi(int(uv.x * _masks.get_width()), 0, _masks.get_width() - 1), clampi(int(uv.y * _masks.get_height()), 0, _masks.get_height() - 1))

func _moisture(x: float, z: float) -> float:
	var uv := heightmap.uv_at(x, z)
	return _moist.get_pixel(clampi(int(uv.x * _moist.get_width()), 0, _moist.get_width() - 1), clampi(int(uv.y * _moist.get_height()), 0, _moist.get_height() - 1)).r

func scatter() -> void:
	var firA := _sp("fir_a", 0.5, 0.8, 1.15)
	var firB := _sp("fir_b", 0.33, 0.8, 1.2)
	var alder := _sp("alder", 0.3, 0.85, 1.15)
	var fern := _sp("fern_cluster", 0.0, 0.7, 1.35)
	var bA := _sp("boulder_a", 0.0, 0.6, 1.4)
	var bB := _sp("boulder_b", 0.0, 0.6, 1.5)
	var trees := [firA, firB, alder]
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var over: Dictionary = features.get("overlook", {})
	var over_p := Vector2(over.get("x", 1e9), over.get("z", 1e9))
	var over_r: float = over.get("radius_m", 18.0) + 6.0
	var bridge: Dictionary = features.get("bridge", {})
	var th: Dictionary = features.get("trailhead", {})
	var keep_out := []   # [Vector2, radius]
	keep_out.append([over_p, over_r])
	_build_dgrid()
	if not bridge.is_empty(): keep_out.append([Vector2(bridge.x, bridge.z), 9.0])
	if not th.is_empty(): keep_out.append([Vector2(th.x, th.z), 7.0])
	var wet: Dictionary = features.get("wetland", {})
	var sea_d = features.get("sea", null)
	sea_y = float(sea_d.get("y", -1000.0)) if sea_d is Dictionary else -1000.0
	var tree_cnt := 0; var fern_cnt := 0; var rock_cnt := 0; var col_cnt := 0
	var col_bodies := {}
	# ---- trees + boulders: jittered candidates on a 4 m grid, accepted by density probability ----
	var g := 4.0
	var x := heightmap.min_x + 2.0
	while x < heightmap.max_x - 2.0:
		var z := heightmap.min_z + 2.0
		while z < heightmap.max_z - 2.0:
			var px := x + rng.randf_range(-1.8, 1.8); var pz := z + rng.randf_range(-1.8, 1.8)
			z += g
			var m := _mask(px, pz)
			if m.r > 0.05 or m.g > 0.05 or m.a > 0.65: continue
			var n := heightmap.normal_at(px, pz)
			var slope := 1.0 - n.y
			var y := heightmap.height_at(px, pz)
			if not wet.is_empty() and y < float(wet.water_y) + 0.4 and Vector2(px - wet.x, pz - wet.z).length() < wet.radius_m * 1.3: continue
			if y < sea_y + sea_margin_m: continue                                  # bay / beach
			var blocked := false
			for ko in keep_out:
				if Vector2(px, pz).distance_to(ko[0]) < ko[1]: blocked = true; break
			if blocked: continue
			var f := _field(px, pz)
			var td := f.r * 255.0
			var near_town := f.g * 255.0
			var creek_d := f.b * 255.0
			var moist := _moisture(px, pz)
			var dens := tree_density_ha
			if td < corridor_width_m: dens = lerpf(corridor_density_ha, tree_density_ha, td / corridor_width_m)
			if near_town < 30.0: dens = maxf(dens, corridor_density_ha * 1.3)    # dense forest edge band
			if td < 3.2: continue                                                  # keep the trail walkable
			if slope > 0.42: dens *= 0.15                                          # cliffs
			if creek_d < 4.0: continue                                             # creek bed
			if creek_d < 12.0 and moist > 0.4: dens *= 1.4                         # riparian alders
			var dm := _dmul(px, pz)
			dens *= dm.x
			var p_accept := dens * g * g / 10000.0
			var roll := rng.randf()
			if roll < p_accept:
				# species: alder on wet ground, firs elsewhere (young firs on edges)
				var sp: Species
				var r2 := rng.randf()
				if (moist > 0.55 or creek_d < 14.0 or m.a > 0.2) and r2 < 0.65: sp = alder
				elif r2 < dm.z * 0.8: sp = alder
				elif near_town < 30.0 and r2 < 0.45: sp = firB
				elif r2 < 0.62: sp = firA
				elif r2 < 0.9: sp = firB
				else: sp = alder
				var sc := rng.randf_range(sp.scale_min, sp.scale_max)
				var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc)
				if sp == alder: basis = Basis(Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)).normalized(), rng.randf_range(0.0, 0.08)) * basis
				var yy := minf(y, minf(heightmap.height_at(px + 0.8, pz), heightmap.height_at(px - 0.8, pz))) - 0.15
				_add(sp, Transform3D(basis, Vector3(px, yy, pz)), cell_size)
				tree_cnt += 1
				if build_colliders and (td < collider_near_trail_m or near_town < collider_near_trail_m):
					_collider(col_bodies, Vector3(px, yy, pz), sp.trunk_r * sc, 4.0)
					col_cnt += 1
			elif roll < p_accept + boulder_density_ha * g * g / 10000.0 * (1.0 + slope * 6.0 + (2.0 if td < 25.0 else 0.0)):
				var sp2: Species = bA if rng.randf() < 0.45 else bB
				var sc2 := rng.randf_range(sp2.scale_min, sp2.scale_max)
				var b2 := Basis(Vector3.UP, rng.randf() * TAU) * Basis(n.cross(Vector3.UP).normalized() if slope > 0.01 else Vector3.RIGHT, -acos(clampf(n.y, -1, 1)) * 0.6)
				_add(sp2, Transform3D(b2.scaled(Vector3(sc2, sc2 * rng.randf_range(0.8, 1.1), sc2)), Vector3(px, y, pz)), cell_size)
				rock_cnt += 1
		x += g
	# ---- ferns: finer pass, dense along the trail and on moist ground ----
	var gf := 2.0
	x = heightmap.min_x + 1.0
	while x < heightmap.max_x - 1.0:
		var z2 := heightmap.min_z + 1.0
		while z2 < heightmap.max_z - 1.0:
			var px2 := x + rng.randf_range(-0.9, 0.9); var pz2 := z2 + rng.randf_range(-0.9, 0.9)
			z2 += gf
			var base_p := fern_density_m2 * gf * gf
			var rr := rng.randf()
			if rr > fern_corridor_density_m2 * gf * gf: continue                # cheap early out (max possible)
			var m2 := _mask(px2, pz2)
			if m2.r > 0.05 or m2.g > 0.05 or m2.a > 0.7: continue
			var n2 := heightmap.normal_at(px2, pz2)
			if 1.0 - n2.y > 0.3: continue
			if heightmap.height_at(px2, pz2) < sea_y + sea_margin_m: continue
			var f2 := _field(px2, pz2)
			var td2 := f2.r * 255.0
			if f2.b * 255.0 < 1.5: continue
			var mo := _moisture(px2, pz2)
			var p2 := base_p * (0.4 + 1.6 * mo) * _dmul(px2, pz2).y
			if td2 < 40.0: p2 = lerpf(fern_corridor_density_m2 * gf * gf, p2, td2 / 40.0)
			if td2 < 1.6: continue
			if rr < p2:
				var sc3 := rng.randf_range(fern.scale_min, fern.scale_max)
				var b3 := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc3)
				_add(fern, Transform3D(b3, Vector3(px2, heightmap.height_at(px2, pz2) + 0.05, pz2)), fern_cell_size)
				fern_cnt += 1
		x += gf
	firA.far_mesh = billboard_mesh("fir_a")
	firB.far_mesh = billboard_mesh("fir_b")
	alder.far_mesh = billboard_mesh("alder")
	for sp in trees:
		_emit(sp, tree_visibility_end, tree_visibility_margin, cast_shadows)
		if far_trees: _emit_far(sp)
	_emit(fern, fern_visibility_end, 10.0, false)
	_emit(bA, boulder_visibility_end, 15.0, cast_shadows)
	_emit(bB, boulder_visibility_end, 15.0, cast_shadows)
	for b in col_bodies.values(): add_child(b)
	stats = {"trees": tree_cnt, "ferns": fern_cnt, "boulders": rock_cnt, "tree_colliders": col_cnt,
		"multimesh_nodes": get_child_count() - col_bodies.size()}

func _add(sp: Species, xf: Transform3D, cs: float) -> void:
	var k := Vector2i(floori(xf.origin.x / cs), floori(xf.origin.z / cs))
	if not sp.xforms.has(k): sp.xforms[k] = []
	sp.xforms[k].append(xf)

func _emit(sp: Species, vis_end: float, margin: float, shadows: bool) -> void:
	if sp.mesh == null:
		push_warning("FoliageScatter: no mesh for " + sp.id); return
	for k in sp.xforms:
		var arr: Array = sp.xforms[k]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = sp.mesh
		mm.instance_count = arr.size()
		for i in arr.size(): mm.set_instance_transform(i, arr[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "%s_%d_%d" % [sp.id, k.x, k.y]
		mmi.multimesh = mm
		mmi.visibility_range_end = vis_end
		mmi.visibility_range_end_margin = margin
		mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)

## far LOD: two crossed alpha-tested quads with a side-view billboard baked from the real prop (4 tris per tree)
static func billboard_mesh(id: String) -> ArrayMesh:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/props/textures/%s_billboard.json" % id))
	var W: float = info.width_m; var H: float = info.height_m
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 2:
		var ax := Vector3(1, 0, 0) if k == 0 else Vector3(0, 0, 1)
		var nrm := Vector3(0, 0, 1) if k == 0 else Vector3(-1, 0, 0)
		var p := [-ax * W * 0.5, ax * W * 0.5, ax * W * 0.5 + Vector3(0, H, 0), -ax * W * 0.5 + Vector3(0, H, 0)]
		var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for i in [0, 1, 2, 0, 2, 3]:
			st.set_color(Color.WHITE)
			st.set_normal((nrm * 0.35 + Vector3.UP).normalized())    # soft, sky-facing shading on both sides
			st.set_uv(uv[i]); st.add_vertex(p[i])
	var m := st.commit()
	var mat := ShaderMaterial.new()
	mat.shader = load(KIT + "/shaders/tree_billboard.gdshader")
	mat.set_shader_parameter("albedo_tex", load(KIT + "/props/textures/%s_billboard.png" % id))
	m.surface_set_material(0, mat)
	return m

func _emit_far(sp: Species) -> void:
	if sp.far_mesh == null: return
	var rng := RandomNumberGenerator.new(); rng.seed = seed + 7
	for k in sp.xforms:
		var arr: Array = sp.xforms[k]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = sp.far_mesh
		mm.instance_count = arr.size()
		for i in arr.size():
			mm.set_instance_transform(i, arr[i])
			var v := rng.randf_range(0.8, 1.2)
			mm.set_instance_color(i, Color(v, v * rng.randf_range(0.95, 1.05), v))
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "%s_far_%d_%d" % [sp.id, k.x, k.y]
		mmi.multimesh = mm
		mmi.visibility_range_begin = tree_visibility_end
		mmi.visibility_range_begin_margin = tree_visibility_margin
		mmi.visibility_range_end = far_visibility_end
		mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)

func _collider(bodies: Dictionary, p: Vector3, r: float, h: float) -> void:
	var k := Vector2i(floori(p.x / cell_size), floori(p.z / cell_size))
	if not bodies.has(k):
		var b := StaticBody3D.new(); b.name = "TreeColliders_%d_%d" % [k.x, k.y]; bodies[k] = b
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new(); sh.radius = maxf(r, 0.15); sh.height = h
	cs.shape = sh; cs.position = p + Vector3(0, h * 0.5, 0)
	bodies[k].add_child(cs)
