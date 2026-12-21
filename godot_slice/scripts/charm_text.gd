class_name CharmText
extends RefCounted
## Dec 21 charm pass (Fable II research borrow 1): funny readable world text in Harbor End's dry
## tone, all original. Hand-written shop boards, a campus notice board of odd notes beside the
## quad TODAY board, small brass plaques on benches, boat names on the kayaks and the ferry.
## Positions are hand-picked and then checked against solids / the ground at build time; a spot
## that turns out blocked is nudged or skipped and printed, never forced into a wall.

var main: Node
var town: TownBuilder
var root: Node3D
var solids: Array = []
var stats := {"shop_signs": 0, "notice_notes": 0, "plaques": 0, "boat_names": 0, "skipped": 0}
var skipped: Array = []

# x, z, yaw deg (the side people read from), text
const SHOP_SIGNS := [
	[-30.0, 62.2, 180.0, "KAYAKS\nno experience?\nperfect."],
	[27.5, 62.0, 180.0, "ICE CREAM\nflavours:\nyes"],
	[-111.0, 62.3, 180.0, "GULL & GALLEY\nfish so fresh\nit complains"],
	[56.0, 14.6, 0.0, "BAKERY\nwarm bread\ncold mornings"],
	[-44.5, 12.6, 180.0, "DEPOT\nbuses leave\nwhen they leave"],
	[127.0, -11.6, 180.0, "OLD VIDEO STORE\nstill a video store\nin our hearts"],
	[118.5, -36.5, 0.0, "NIGHT OWL DINER\nopen late\nowls only*"],
	[128.0, -68.0, 0.0, "LIBRARY\nquiet please\n(gulls exempt)"],
	[-196.0, 11.5, 0.0, "SPUR LABS\nwe cowork\nmostly alone"],
	[-186.0, -30.0, 0.0, "LARKSPUR\nporch season\nall year"],
	[19.0, -3.0, 180.0, "CAFE ROW COFFEE\ntoday's mood:\nfroth"],
	[-20.0, -3.0, 180.0, "LAUNDROMAT\nbring quarters\nand patience"],
]
# bench seats (x, z) and the side the plaque faces; boardwalk benches sit at z 74 facing the water (+z)
const PLAQUES := [
	[-80.0, 74.34, 0.0, "IN MEMORY OF A PERFECT\nPARKING SPOT · 2019"],
	[-160.0, 74.34, 0.0, "SIT HERE. THE TIDE\nWILL DO THE REST."],
	[0.0, 74.34, 0.0, "FOR ANYONE WAITING\nFOR THE FERRY (SORRY)"],
	[80.0, 74.34, 0.0, "REST A WHILE.\nTHE GULLS CAN WAIT."],
]
const KAYAK_NAMES := ["S.S. MAYBE", "DRY SOCKS", "THE OTHER ONE", "NOTION OF MOTION", "BORROWED COURAGE"]
const NOTICE_NOTES := [
	["LOST: ONE LEFT\nAIRPOD", Color(1.0, 0.95, 0.7)],
	["STUDY GROUP\n(we mostly snack)\nTUE 4PM", Color(0.85, 0.95, 1.0)],
	["ANNEX B IS\nSTILL TEMPORARY\n(since 1979)", Color(1.0, 0.8, 0.82)],
	["FOUND: PENCIL\nit has seen\nthings", Color(0.9, 1.0, 0.85)],
	["ROOMMATE WANTED\nmust like ferns\nand silence", Color(1.0, 0.95, 0.7)],
	["FREE PIANO\nLESSONS*\n*not free", Color(0.85, 0.95, 1.0)],
]

func build(m: Node) -> void:
	main = m
	town = m.town
	if "--no-charm" in OS.get_cmdline_user_args():
		return
	root = Node3D.new()
	root.name = "CharmText"
	town.root.add_child(root)
	_collect_solids()
	for s in SHOP_SIGNS:
		_shop_sign(s)
	_notice_board()
	for p in PLAQUES:
		_plaque(p)
	_boat_names()
	print("CHARM_TEXT ", stats, " skipped=", skipped)

func _collect_solids() -> void:
	var stack: Array[Node] = [town.root, main.world.root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is CollisionShape3D and (n as CollisionShape3D).shape is BoxShape3D:
			var sz: Vector3 = (n.shape as BoxShape3D).size
			if sz.x > 120.0 or sz.z > 120.0:
				continue
			var aabb: AABB = (n as CollisionShape3D).global_transform * AABB(-sz * 0.5, sz)
			if aabb.size.y < 0.3 and aabb.position.y < 0.5:
				continue
			if aabb.size.x > 45.0 or aabb.size.z > 45.0:
				continue
			solids.append([Rect2(aabb.position.x, aabb.position.z, aabb.size.x, aabb.size.z), aabb.position.y, aabb.end.y])

func _blocked(x: float, z: float, r: float) -> bool:
	var gy := TownData.ground_y(x, z)
	for s in solids:
		if (s[0] as Rect2).grow(r).has_point(Vector2(x, z)) and float(s[2]) > gy + 0.3 and float(s[1]) < gy + 1.6:
			return true
	for rd in TownData.ROADS:
		var a := Vector2(rd[0], rd[1])
		var b := Vector2(rd[2], rd[3])
		var ab := b - a
		var p := Vector2(x, z)
		var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		if p.distance_to(a + ab * t) < float(rd[4]) * 0.5 + 0.4:
			return true
	return false

func _ground(x: float, z: float) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var gy := TownData.ground_y(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, gy + 1.2, z), Vector3(x, gy - 2.0, z))
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return gy
	return float(hit["position"].y)

func _mat(c: Color, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.85
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

func _box(size: Vector3, pos: Vector3, c: Color, parent: Node3D = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = _mat(c)
	(parent if parent else root).add_child(mi)
	mi.position = pos
	return mi

func _label(text: String, pos: Vector3, yaw_deg: float, col: Color, px: int, parent: Node3D = null, far := 32.0) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = px
	l.pixel_size = 0.005
	l.modulate = col
	l.outline_size = 0
	l.double_sided = false
	l.visibility_range_end = far
	l.visibility_range_end_margin = 4.0
	(parent if parent else root).add_child(l)
	l.position = pos
	l.rotation_degrees.y = yaw_deg
	return l

## Chalkboard A-frame on the sidewalk. Tries the spot, then small nudges along x, then skips.
func _shop_sign(s: Array) -> void:
	var x: float = s[0]
	var z: float = s[1]
	var yaw: float = s[2]
	var spot := Vector2(INF, INF)
	for dx in [0.0, 1.5, -1.5, 3.0, -3.0, 4.5, -4.5]:
		if not _blocked(x + dx, z, 0.45):
			spot = Vector2(x + dx, z)
			break
	if spot.x == INF:
		stats["skipped"] += 1
		skipped.append(["shop", s[3], x, z])
		return
	var y := _ground(spot.x, spot.y)
	var n := Node3D.new()
	root.add_child(n)
	n.position = Vector3(spot.x, y, spot.y)
	n.rotation_degrees.y = yaw
	for side in [-1.0, 1.0]:
		var b := _box(Vector3(0.7, 1.0, 0.04), Vector3.ZERO, Color(0.45, 0.32, 0.22), n)
		b.position = Vector3(0, 0.52, 0.2 * side)
		b.rotation.x = -0.2 * side
		var board := _box(Vector3(0.6, 0.84, 0.01), Vector3.ZERO, Color(0.12, 0.16, 0.14), n)
		board.position = Vector3(0, 0.55, 0.225 * side)
		board.rotation.x = -0.2 * side
		var l := _label(s[3], Vector3(0, 0.56, 0.245 * side), 0.0 if side > 0 else 180.0, Color(0.95, 0.95, 0.88), 17, n, 26.0)
		l.rotation.x = -0.2 * side
	stats["shop_signs"] += 1

## Cork notice board on the quad, beside the TODAY board (70, -156), facing the Hill Stairs (+z).
func _notice_board() -> void:
	var x := 75.6
	var z := -156.0
	for dx in [0.0, 1.0, -1.0, 2.0]:
		if not _blocked(x + dx, z, 0.9):
			x += dx
			break
	var y := TownData.ground_y(x, z)
	var n := Node3D.new()
	n.name = "CampusNoticeBoard"
	root.add_child(n)
	n.position = Vector3(x, y, z)
	for sx in [-1.25, 1.25]:
		_box(Vector3(0.12, 2.3, 0.12), Vector3(sx, 1.15, 0), Color(0.3, 0.26, 0.24), n)
	_box(Vector3(2.9, 1.7, 0.12), Vector3(0, 1.95, 0), Color(0.36, 0.25, 0.16), n)
	_box(Vector3(2.66, 1.46, 0.02), Vector3(0, 1.9, 0.07), Color(0.72, 0.55, 0.36), n)
	_box(Vector3(3.1, 0.12, 0.5), Vector3(0, 2.86, 0.1), Color(0.25, 0.2, 0.18), n)   # little rain roof
	_label("CAMPUS NOTICE BOARD", Vector3(0, 2.62, 0.085), 0.0, Color(1.0, 0.92, 0.7), 20, n, 45.0)
	var i := 0
	for note in NOTICE_NOTES:
		var col_i := i % 3
		var row_i := i / 3
		var px := -0.86 + col_i * 0.86
		var py := 2.2 - row_i * 0.66
		var tilt := deg_to_rad([-4.0, 3.0, -2.0, 5.0, -3.0, 2.0][i])
		var paper := _box(Vector3(0.72, 0.56, 0.01), Vector3(px, py, 0.085), note[1], n)
		paper.rotation.z = tilt
		var l := _label(note[0], Vector3(px, py, 0.095), 0.0, Color(0.12, 0.1, 0.16), 12, n, 22.0)
		l.rotation.z = tilt
		_box(Vector3(0.04, 0.04, 0.02), Vector3(px, py + 0.25, 0.095), Color(0.85, 0.2, 0.25), n)
		i += 1
	stats["notice_notes"] = NOTICE_NOTES.size()

func _plaque(p: Array) -> void:
	var x: float = p[0]
	var z: float = p[1]
	var y := TownData.ground_y(x, z)
	var n := Node3D.new()
	root.add_child(n)
	n.position = Vector3(x, y, z)
	n.rotation_degrees.y = p[2]
	# brass plate on the bench back, sized so the two lines read from the boardwalk
	var pl := _box(Vector3(1.5, 0.4, 0.02), Vector3(0, 0.86, 0.0), Color(0.8, 0.64, 0.3), n)
	pl.material_override = _mat(Color(0.8, 0.64, 0.3), 0.08)
	_box(Vector3(1.56, 0.48, 0.012), Vector3(0, 0.86, -0.004), Color(0.45, 0.34, 0.14), n)
	var pl_l := _label(p[3], Vector3(0, 0.86, 0.014), 0.0, Color(0.13, 0.08, 0.03), 24, n, 18.0)
	pl_l.pixel_size = 0.0032
	stats["plaques"] += 1

func _boat_names() -> void:
	for i in 5:
		var x := -46.0 + i * 1.1
		# painted on the deck, read from the boardwalk side
		var l := _label(KAYAK_NAMES[i], Vector3(x, 0.72, 67.75), 0.0, Color(0.04, 0.03, 0.08), 30, null, 26.0)
		l.rotation_degrees = Vector3(-90.0, 90.0, 0.0)   # flat on the deck, reading along the kayak
		l.pixel_size = 0.0075
		l.outline_size = 8
		l.outline_modulate = Color(1, 1, 1, 0.85)
		l.rotation_degrees.x = -90.0
		stats["boat_names"] += 1
	var ferry: Node3D = town.refs.get("ferry", main.world.refs.get("ferry"))
	if ferry:
		# the ferry's east hull faces the pier (+x)
		var fl := _label("M.V. MOSTLY ON TIME", Vector3(4.08, 0.8, -6.5), 90.0, Color(0.08, 0.1, 0.3), 44, ferry, 60.0)
		fl.outline_size = 6
		fl.outline_modulate = Color(1, 1, 1, 0.7)
		stats["boat_names"] += 1
