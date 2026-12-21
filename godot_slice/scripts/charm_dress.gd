class_name CharmDress
extends RefCounted
## Dec 21 charm pass (Fable II research borrow 3): street greenery and clutter along Front St,
## Shore Dr, Larkspur Ave/Ct, Cafe Row and the edges of Old Mill Square: flower boxes, hedges,
## planters, benches, bike racks, flower beds on the flat lawns, and fuller real trees
## (the Graphy 2 PNW tree set already in assets/skatepark/foliage). Visual only, no colliders,
## so movement, skating, traffic and routines are untouched. Fixed seed. Chunked MultiMeshes
## with tiered visibility. Every candidate spot is checked against the road, solid boxes already
## in the world, bus stops, skate features and ramps/stairs, and against the ground under it.

const SEED := 21212
const TARGET_ROADS := ["Front St", "Shore Dr", "Larkspur Ave", "Larkspur Ct"]
const VIS_SMALL := 85.0
const LANDMARK_SIGNS := [Vector2(71.0, -6.2), Vector2(71.0, -8.0)]
const VIS_TREE := 260.0

var main: Node
var town: TownBuilder
var rng := RandomNumberGenerator.new()
var solids: Array = []          # [Rect2, bottom_y, top_y]
var taken: Array[Vector3] = []  # placed spots (x, radius, z)
var lists := {}                 # kind -> Array[Transform3D]
var trees: Array = []           # [variant, Transform3D]
var stats := {"flowerbox": 0, "hedge": 0, "planter": 0, "bench": 0, "bikerack": 0, "flowerbed": 0, "tree": 0, "rejected": 0}
var root: Node3D

func build(m: Node) -> void:
	main = m
	town = m.town
	if "--no-charm" in OS.get_cmdline_user_args():
		return
	rng.seed = SEED
	trace = "--charm-trace" in OS.get_cmdline_user_args()
	root = Node3D.new()
	root.name = "CharmDress"
	town.root.add_child(root)
	_collect_solids()
	for k in ["flowerbox", "hedge", "planter", "bench", "bikerack", "bed_soil", "bed_pink", "bed_yellow", "bed_white", "bed_purple"]:
		lists[k] = []
	for r in TownData.ROADS:
		if str(r[5]) in TARGET_ROADS:
			_dress_road(r)
	_mill_square_edges()
	_pier_planters()
	_campus_quad()
	_flush()
	_place_trees()
	print("CHARM_DRESS ", stats)

# ------------------------------------------------------------------ blockers
func _collect_solids() -> void:
	var stack: Array[Node] = [town.root, main.world.root]
	var seen := {}
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is CollisionShape3D and (n as CollisionShape3D).shape is BoxShape3D and not seen.has(n):
			seen[n] = true
			var sz: Vector3 = (n.shape as BoxShape3D).size
			if sz.x > 120.0 or sz.z > 120.0:
				continue
			var aabb: AABB = (n as CollisionShape3D).global_transform * AABB(-sz * 0.5, sz)
			if aabb.size.y < 0.3 and aabb.position.y < 0.5:
				continue
			if aabb.size.x > 45.0 or aabb.size.z > 45.0:
				continue
			solids.append([Rect2(aabb.position.x, aabb.position.z, aabb.size.x, aabb.size.z), aabb.position.y, aabb.end.y])

func _seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	return p.distance_to(a + ab * t)

## Ground height from a downward ray (catches low platforms the data height misses), or INF if blocked.
func _ground(x: float, z: float) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var gy := TownData.ground_y(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, gy + 1.6, z), Vector3(x, gy - 2.5, z))
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return gy
	var hy: float = hit["position"].y
	if hy > gy + 0.35:
		return INF       # something sits here (bench, crate, planter, wall foot)
	return hy

func _ok(x: float, z: float, radius: float, allow_platform := false) -> bool:
	var r := _ok_why(x, z, radius, allow_platform)
	if trace and r != "":
		print("CHARM_REJECT ", Vector2(x, z), " ", r)
	return r == ""

func _ok_why(x: float, z: float, radius: float, allow_platform := false) -> String:
	var p := Vector2(x, z)
	for r in TownData.ROADS:
		if _seg_dist(p, Vector2(r[0], r[1]), Vector2(r[2], r[3])) < float(r[4]) * 0.5 + 0.9 + radius * 0.5:
			return "road"
	var gy := TownData.ground_y(x, z)
	for s in solids:
		var rc: Rect2 = s[0]
		if rc.grow(radius).has_point(p) and float(s[2]) > gy + 0.25 and float(s[1]) < gy + 2.2:
			return "solid"
	for rp in TownData.RAMPS:
		if Rect2(rp[0], rp[1], rp[2] - rp[0], rp[3] - rp[1]).grow(2.0 + radius).has_point(p):
			return "ramp"
	for st in TownData.STAIRS:
		if Rect2(st[0], st[2], st[1] - st[0], st[3] - st[2]).grow(2.5 + radius).has_point(p):
			return "stairs"
	for l in TownData.LEDGES:
		if p.distance_to(Vector2(l[0], l[1])) < float(l[2]) * 0.5 + 0.9 + radius:
			return "ledge"
	for q in TownData.QPIPES:
		if p.distance_to(Vector2(q[0], q[1])) < float(q[2]) * 0.5 + 3.0 + radius:
			return "qpipe"
	for l in TownData.RAILS:
		if _seg_dist(p, Vector2(l[0], l[2]), Vector2(l[3], l[5])) < 2.0 + radius:
			return "rail"
	for s in TownData.BUS_STOPS:
		if p.distance_to(Vector2(s[3], s[4])) < 5.0 + radius or p.distance_to(Vector2(s[1], s[2])) < 4.0:
			return "busstop"
	for k in town.spots:
		var sp: Vector3 = town.spots[k]["pos"]
		if p.distance_to(Vector2(sp.x, sp.z)) < 2.5 + radius:
			return "spot"
	for t in taken:
		if p.distance_to(Vector2(t.x, t.z)) < radius + t.y:
			return "taken"
	# keep town landmark signs in view (the MILL SQUARE gateway sign at (71, -8))
	for sg in LANDMARK_SIGNS:
		if p.distance_to(sg) < 6.0 + radius:
			return "landmark_sign"
	# flat ground only
	for d in [Vector2(radius, 0), Vector2(-radius, 0), Vector2(0, radius), Vector2(0, -radius)]:
		if absf(TownData.ground_y(x + d.x, z + d.y) - gy) > 0.05:
			return "slope"
	var g := _ground(x, z)
	if g == INF:
		return "hit"
	if not allow_platform and absf(g - gy) > 0.3:
		return "platform"
	return ""

func _take(x: float, z: float, radius: float) -> void:
	taken.append(Vector3(x, radius, z))

func _xf(x: float, z: float, yaw: float, s := 1.0, allow_platform := false) -> Transform3D:
	var y := _ground(x, z)
	if y == INF:
		y = TownData.ground_y(x, z)
	return Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * s), Vector3(x, y, z))

# ------------------------------------------------------------------ roads
func _dress_road(r: Array) -> void:
	var a := Vector2(r[0], r[1])
	var b := Vector2(r[2], r[3])
	var w: float = r[4]
	var nm: String = r[5]
	var dir := (b - a).normalized()
	var side := Vector2(-dir.y, dir.x)
	var len := a.distance_to(b)
	var along_yaw := atan2(dir.x, dir.y)      # yaw so local +Z follows the road
	var k := 7.0
	var i := 0
	while k < len - 6.0:
		var q := a + dir * k
		for sgn in [-1.0, 1.0]:
			var face_road := atan2(-side.x * sgn, -side.y * sgn)   # faces the road
			# sidewalk band: flower boxes, benches, bike racks, planters (outer half of the sidewalk)
			var sw: Vector2 = q + side * sgn * (w * 0.5 + 2.35)
			var pick := (i + int(sgn > 0.0)) % 4
			var kind: String = ["flowerbox", "bench", "planter", "bikerack"][pick]
			if nm.begins_with("Larkspur") and kind == "bikerack":
				kind = "flowerbox"
			if _ok(sw.x, sw.y, 1.1):
				var yaw := face_road if kind == "bench" else along_yaw + rng.randf_range(-0.05, 0.05)
				if kind == "bikerack":
					yaw = along_yaw
				lists[kind].append(_xf(sw.x, sw.y, yaw))
				_take(sw.x, sw.y, 1.3)
				stats[kind] += 1
			else:
				stats["rejected"] += 1
			# verge / lawn band: hedges, flower beds, trees
			var lawn: Vector2 = q + side * sgn * (w * 0.5 + 6.2)
			var lp := (i + int(sgn > 0.0) * 2) % 3
			if lp == 0:
				if _ok(lawn.x, lawn.y, 1.6):
					lists["hedge"].append(_xf(lawn.x, lawn.y, along_yaw, rng.randf_range(0.9, 1.15)))
					_take(lawn.x, lawn.y, 1.8)
					stats["hedge"] += 1
			elif lp == 1:
				if _ok(lawn.x, lawn.y, 1.5):
					_bed(lawn.x, lawn.y, rng.randf() * TAU)
			else:
				var tv := rng.randi() % 3
				if nm.begins_with("Larkspur") and rng.randf() < 0.5:
					tv = 1
				if _ok(lawn.x, lawn.y, 1.2):
					trees.append([tv, _xf(lawn.x, lawn.y, rng.randf() * TAU, rng.randf_range(0.75, 1.0))])
					_take(lawn.x, lawn.y, 1.6)
					stats["tree"] += 1
		k += 8.0
		i += 1

func _bed(x: float, z: float, yaw: float) -> void:
	lists["bed_soil"].append(_xf(x, z, yaw))
	var cols := ["bed_pink", "bed_yellow", "bed_white", "bed_purple"]
	var b := Basis(Vector3.UP, yaw)
	for j in 9:
		var lx := -1.2 + (j % 3) * 1.2 + rng.randf_range(-0.15, 0.15)
		var lz := -0.6 + float(j / 3) * 0.6 + rng.randf_range(-0.1, 0.1)
		var off := b * Vector3(lx, 0.0, lz)
		var t := _xf(x + off.x, z + off.z, rng.randf() * TAU, rng.randf_range(0.8, 1.2))
		t.origin.y += 0.1
		lists[cols[(j + rng.randi() % 2) % 4]].append(t)
	_take(x, z, 1.8)
	stats["flowerbed"] += 1

func _try(kind: String, x: float, z: float, yaw: float, radius := 1.1) -> bool:
	if not _ok(x, z, radius, true):
		stats["rejected"] += 1
		return false
	lists[kind].append(_xf(x, z, yaw))
	_take(x, z, radius + 0.2)
	stats[kind] += 1
	return true

## Old Mill Square plaza is a skate spot: only dress its outer rim, never the skating floor.
var trace := false
func _mill_square_edges() -> void:
	# north rim, just inside the Mill St sidewalk
	for x in [56.0, 62.0, 82.0, 88.0]:
		_try("planter", x, -48.0, 0.0)
		_try("flowerbox", x + 2.6, -48.0, 0.0)
	for x in [68.0, 76.0]:
		_try("bench", x, -48.0, PI, 1.2)
	# west and east rims, inside Dock Rd / Pine St
	for z in [-44.0, -38.0, -14.0, -8.0]:
		_try("hedge", 51.5, z, PI / 2, 1.4)
		_try("hedge", 90.0, z, PI / 2, 1.4)
	for x in [56.0, 86.0]:
		_try("flowerbox", x, -4.6, PI, 0.9)
		_try("planter", x + 4.0, -4.6, 0.0, 0.9)

func _pier_planters() -> void:
	for z in [92.0, 108.0, 124.0, 138.0]:
		_pier_box(-152.7, z)
		_pier_box(-147.3, z + 6.0)

## Pier flower boxes sit just inside the pier rails (the rails are grindable, so keep 1.2 m off them).
func _pier_box(x: float, z: float) -> void:
	var p := Vector2(x, z)
	for l in TownData.RAILS:
		if _seg_dist(p, Vector2(l[0], l[2]), Vector2(l[3], l[5])) < 1.2:
			stats["rejected"] += 1
			return
	if _ground(x, z) == INF:
		stats["rejected"] += 1
		return
	lists["flowerbox"].append(_xf(x, z, 0.0, 0.8))
	_take(x, z, 0.7)
	stats["flowerbox"] += 1

func _campus_quad() -> void:
	for p in [Vector2(60.0, -160.0), Vector2(88.0, -160.0), Vector2(62.0, -176.0), Vector2(90.0, -180.0)]:
		if _ok(p.x, p.y, 1.5, true):
			_bed(p.x, p.y, 0.0)
	for p in [Vector2(76.0, -161.0), Vector2(84.0, -172.0)]:
		_try("bench", p.x, p.y, PI, 1.2)

# ------------------------------------------------------------------ meshes
static func flowerbox_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	k.box(Vector3(0, 0.24, 0), Vector3(1.5, 0.48, 0.55), Color("#8A5A3B"))
	k.box(Vector3(0, 0.47, 0), Vector3(1.58, 0.06, 0.62), Color("#6E4630"))
	k.box(Vector3(0, 0.5, 0), Vector3(1.4, 0.05, 0.46), Color("#3B2A20"))
	var leaf := Color("#3E8A45")
	for i in 5:
		var x := -0.56 + i * 0.28
		k.blob(Vector3(x, 0.62, 0.0), Vector3(0.2, 0.14, 0.2), leaf, 5, 3, 0.1, i)
	var cols := [Color("#F25FA0"), Color("#FFD84A"), Color("#F4F1FF"), Color("#B07CFF"), Color("#FF7A4A")]
	for i in 5:
		var x := -0.56 + i * 0.28
		k.blob(Vector3(x, 0.74, 0.02 * (i % 2)), Vector3(0.1, 0.08, 0.1), cols[i], 5, 3)
	return k.mesh()

static func hedge_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	k.box(Vector3(0, 0.5, 0), Vector3(3.2, 1.0, 0.8), Color("#2F6B36"))
	for i in 4:
		k.blob(Vector3(-1.2 + i * 0.8, 1.0, 0), Vector3(0.55, 0.28, 0.48), Color("#3C8040") if i % 2 == 0 else Color("#356F3A"), 6, 3, 0.12, i + 3)
	return k.mesh()

static func bikerack_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	var steel := Color("#7D8A94")
	for j in 3:
		var x := -0.8 + j * 0.8
		k.tube(Vector3(x, 0, -0.38), Vector3(x, 0.72, -0.38), 0.03, steel, 6)
		k.tube(Vector3(x, 0, 0.38), Vector3(x, 0.72, 0.38), 0.03, steel, 6)
		k.tube(Vector3(x, 0.72, -0.38), Vector3(x, 0.8, -0.2), 0.03, steel, 6)
		k.tube(Vector3(x, 0.8, -0.2), Vector3(x, 0.8, 0.2), 0.03, steel, 6)
		k.tube(Vector3(x, 0.8, 0.2), Vector3(x, 0.72, 0.38), 0.03, steel, 6)
	for z in [-0.38, 0.38]:
		k.tube(Vector3(-1.0, 0.06, z), Vector3(1.0, 0.06, z), 0.025, steel, 5)
	return k.mesh()

static func bed_soil_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	k.box(Vector3(0, 0.05, 0), Vector3(3.2, 0.1, 1.9), Color("#5A4030"))
	k.box(Vector3(0, 0.07, 0), Vector3(3.4, 0.12, 0.12), Color("#9A9A96"))
	k.box(Vector3(0, 0.07, 0), Vector3(3.4, 0.12, 0.12), Color("#9A9A96"))
	return k.mesh()

static func bloom_mesh(col: Color, seed: int) -> ArrayMesh:
	var k := ArtKit.new()
	for i in 3:
		var a := i * TAU / 3.0 + seed
		var p := Vector3(cos(a) * 0.12, 0.16 + 0.03 * i, sin(a) * 0.12)
		k.tube(p - Vector3(0, 0.16, 0), p, 0.012, Color("#3E8A45"), 4)
		k.blob(p + Vector3(0, 0.04, 0), Vector3(0.09, 0.06, 0.09), col, 5, 3)
	k.blob(Vector3(0, 0.1, 0), Vector3(0.2, 0.08, 0.2), Color("#3A7A3E"), 5, 3, 0.1, seed)
	return k.mesh()

func _flush() -> void:
	var meshes := {"flowerbox": flowerbox_mesh(), "hedge": hedge_mesh(), "planter": TownArt.planter_mesh(7),
		"bench": TownArt.bench_mesh(), "bikerack": bikerack_mesh(), "bed_soil": bed_soil_mesh(),
		"bed_pink": bloom_mesh(Color("#F25FA0"), 1), "bed_yellow": bloom_mesh(Color("#FFD84A"), 2),
		"bed_white": bloom_mesh(Color("#F4F1FF"), 3), "bed_purple": bloom_mesh(Color("#B07CFF"), 4)}
	var vc := ArtKit.vc_mat()
	for kind in lists:
		var by_chunk := {}
		for t in lists[kind]:
			var ch: Node3D = town.chunk_at(t.origin.x, t.origin.z)
			if not by_chunk.has(ch):
				by_chunk[ch] = []
			by_chunk[ch].append(t)
		for ch in by_chunk:
			var arr: Array = by_chunk[ch]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = meshes[kind]
			mm.instance_count = arr.size()
			for j in arr.size():
				mm.set_instance_transform(j, arr[j])
			var mi := MultiMeshInstance3D.new()
			mi.name = "Charm_" + str(kind)
			mi.multimesh = mm
			mi.material_override = vc
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kind in ["hedge", "planter", "bench"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = VIS_SMALL
			mi.visibility_range_end_margin = 8.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			(ch as Node3D).add_child(mi)

func _place_trees() -> void:
	for e in trees:
		var v: int = e[0]
		var path: String = TownArt.REAL_TREE_GLBS[v]
		if not ResourceLoader.exists(path):
			continue
		var n := (load(path) as PackedScene).instantiate() as Node3D
		n.transform = e[1]
		n.name = "CharmTree"
		var stack: Array[Node] = [n]
		while not stack.is_empty():
			var cur: Node = stack.pop_back()
			if cur is MeshInstance3D:
				var mi := cur as MeshInstance3D
				mi.visibility_range_end = VIS_TREE
				mi.visibility_range_end_margin = 20.0
				if mi.mesh != null:
					for s_idx in mi.mesh.get_surface_count():
						var smat := mi.mesh.surface_get_material(s_idx) as BaseMaterial3D
						if smat != null:
							var rn := smat.resource_name.to_lower()
							if rn.contains("needle") or rn.contains("leav") or rn.contains("foliage") or rn.contains("blossom"):
								smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
								smat.alpha_scissor_threshold = 0.45
								smat.cull_mode = BaseMaterial3D.CULL_DISABLED
			for c in cur.get_children():
				stack.append(c)
		town.chunk_at(n.position.x, n.position.z).add_child(n)
