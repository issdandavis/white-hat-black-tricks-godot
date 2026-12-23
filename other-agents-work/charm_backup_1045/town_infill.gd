class_name TownInfill
extends RefCounted
## v5: fills the empty grass between the streets so Harbor End feels like a
## dense little town: infill shops, a corner mart, small parking lots with
## parked cars, back alleys with dumpsters and fences, mural walls with bike
## racks. Lots are placed by a simple algorithm along both sides of every road
## and are rejected if they would touch anything that matters: buildings and
## other solid things, roads/sidewalks, ramps, stairs and terrace edges, skate
## features, bus stops, story spots, the NPC walking paths, the plaza, Cafe Row,
## the depot and the college hill. All shop names are made up for this game.

const NAMES := ["NORI NOODLE BAR", "TIDY TAILOR", "8-BIT REPAIR", "HARBOR HARDWARE", "MOSSY MUG TEA",
	"KITE & CO. TOYS", "DOCKSIDE DELI", "FOGLINE BARBER", "PEBBLE BAKERY", "GULL'S PAWN & PLAY",
	"SPROCKET BIKES", "BLUE HERON PHARMACY", "PLATE & PORT", "QUICK PRINT", "LANTERN LAUNDRY",
	"PIXEL PHO", "SECOND SPIN THRIFT", "MOON SNAIL BOOKS", "TIDEPOOL NAILS", "RIVET GYM"]
const CORNER_NAMES := ["LUCKY 8 MART", "HARBOR MINI MART", "OPEN LATE GROCERY"]
const WALL_COLS := ["#d98f7a", "#c9b48a", "#8fb3b8", "#b9a3c9", "#d6c7a1", "#9fb59a", "#c97f6d", "#a7b2c9"]
const NEONS := ["#ff4fa0", "#36e8ff", "#ffcc40", "#a8ff3a", "#ff8a3a"]
const CAR_COLS := [Color(0.62, 0.16, 0.2), Color(0.18, 0.3, 0.5), Color(0.82, 0.82, 0.8), Color(0.15, 0.15, 0.17), Color(0.35, 0.45, 0.38), Color(0.85, 0.65, 0.25)]

var tb: TownBuilder
var rng := RandomNumberGenerator.new()
var blockers: Array[Rect2] = []      # x/z rects nothing may overlap
var placed: Array[Rect2] = []
var seg_a: Array[Vector2] = []       # NPC walking graph edges
var seg_b: Array[Vector2] = []
var stats := {"shops": 0, "corner": 0, "parking": 0, "alley": 0, "mural": 0, "cars": 0, "bikes": 0}
var _name_i := 0
static var _car_meshes := []
static var _bike_mesh: ArrayMesh
var car_xf := {}      # chunk -> [Array of xf per car variant]
var bike_xf := {}     # chunk -> Array[Transform3D]

func _init(builder: TownBuilder) -> void:
	tb = builder
	rng.seed = 5150

# ------------------------------------------------------------------ rules
func _collect_blockers() -> void:
	# every solid box already in the world (buildings, crates, shelters, depot, trunks...)
	var stack: Array[Node] = [tb.root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is CollisionShape3D and n.shape is BoxShape3D:
			var sz: Vector3 = n.shape.size
			if sz.x > 120.0 or sz.z > 120.0:
				continue          # ground slab / world bounds
			var g: Transform3D = n.global_transform
			var aabb := g * AABB(-sz * 0.5, sz)
			if aabb.size.y < 0.3 and aabb.position.y < 0.5:
				continue          # flat paving
			if aabb.size.x > 45.0 or aabb.size.z > 45.0:
				continue          # terraces / boardwalk / big slabs: handled by the flat-ground test
			if aabb.end.y < 0.7:
				continue          # kerbs, low paving
			blockers.append(Rect2(aabb.position.x, aabb.position.z, aabb.size.x, aabb.size.z).grow(1.5))
	n_solid = blockers.size()
	for r in TownData.ROADS:      # road + sidewalk + a little verge
		var hw: float = float(r[4]) * 0.5 + 3.0 + 1.0
		var x0 := minf(r[0], r[2]) - hw
		var z0 := minf(r[1], r[3]) - hw
		blockers.append(Rect2(x0, z0, absf(r[2] - r[0]) + hw * 2.0, absf(r[3] - r[1]) + hw * 2.0))
	for rp in TownData.RAMPS:
		blockers.append(Rect2(rp[0], rp[1], rp[2] - rp[0], rp[3] - rp[1]).grow(3.0))
	for st in TownData.STAIRS:
		blockers.append(Rect2(st[0], st[2], st[1] - st[0], st[3] - st[2]).grow(3.0))
	for r in TownData.RAILS:
		var a := Vector2(r[0], r[2])
		var b := Vector2(r[3], r[5])
		blockers.append(Rect2(a, Vector2.ZERO).expand(b).grow(2.5))
	for l in TownData.LEDGES:
		blockers.append(Rect2(l[0] - l[2] * 0.5, l[1] - l[2] * 0.5, l[2], l[2]).grow(3.0))
	for q in TownData.QPIPES:
		blockers.append(Rect2(q[0] - q[2] * 0.5 - 4.0, q[1] - q[2] * 0.5 - 4.0, q[2] + 8.0, q[2] + 8.0))
	for c in TownData.CONTAINERS:
		blockers.append(Rect2(c[0] - c[2] * 0.5, c[1] - c[2] * 0.5, c[2], c[2]).grow(2.0))
	for s in TownData.BUS_STOPS:
		blockers.append(Rect2(s[1], s[2], 0, 0).expand(Vector2(s[3], s[4])).grow(6.0))
	var dp: Array = TownData.DEPOT
	blockers.append(Rect2(dp[0] - dp[2] * 0.5, dp[1] - dp[3] * 0.5, dp[2], dp[3]).grow(8.0))
	blockers.append(Rect2(-75, -45, 150, 68))          # Cafe Row block + backdrop
	blockers.append(Rect2(48, -54, 46, 52))            # Old Mill plaza (skate spot)
	blockers.append(Rect2(-45, -300, 215, 160))        # College Hill plateau + edge
	for k in tb.spots:
		var p: Vector3 = tb.spots[k]["pos"]
		blockers.append(Rect2(p.x - 5, p.z - 5, 10, 10))
	for k in tb.world.spots:
		var p: Vector3 = tb.world.spots[k]["pos"]
		blockers.append(Rect2(p.x - 5, p.z - 5, 10, 10))
	for e in TownData.GRAPH_EDGES:
		var a: Array = TownData.GRAPH_NODES[int(e[0])]
		var b: Array = TownData.GRAPH_NODES[int(e[1])]
		seg_a.append(Vector2(a[0], a[1]))
		seg_b.append(Vector2(b[0], b[1]))

var why := {}
var n_solid := 0
func _why(k: String) -> void:
	if k.begins_with("blk"):
		k = "solid"
	why[k] = why.get(k, 0) + 1

func _seg_hits(r: Rect2, a: Vector2, b: Vector2) -> bool:
	var rr := r.grow(1.5)
	for i in 21:      # sample the segment (edges are short, rects are big enough)
		if rr.has_point(a.lerp(b, i / 20.0)):
			return true
	return false

func _ok(r: Rect2) -> bool:
	if r.position.x < -350 or r.end.x > 175 or r.position.y < -295 or r.end.y > 60.5:
		_why("bounds")
		return false
	for bi in blockers.size():
		if blockers[bi].intersects(r):
			_why("solid" if bi < n_solid else "rules")
			return false
	for p in placed:
		if p.grow(0.8).intersects(r):
			_why("placed")
			return false
	# flat ground only (no terrace edges / slopes under a lot)
	var y0 := TownData.ground_y(r.get_center().x, r.get_center().y)
	for c in [r.position, r.end, Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y)]:
		if absf(TownData.ground_y(c.x, c.y) - y0) > 0.02:
			_why("slope")
			return false
	for i in seg_a.size():
		if _seg_hits(r, seg_a[i], seg_b[i]):
			_why("graph")
			return false
	return true

# ------------------------------------------------------------------ placing
func build() -> void:
	_collect_blockers()
	_row(0)
	_row(1)      # second row: taller backdrop blocks behind the street-front lots
	_flush_multimeshes_and_report()

func _row(row: int) -> void:
	for r in TownData.ROADS:
		var a := Vector2(r[0], r[1])
		var b := Vector2(r[2], r[3])
		var w: float = r[4]
		var len := a.distance_to(b)
		var along := (b - a) / len
		for side in [-1.0, 1.0]:
			var out: Vector2 = Vector2(-along.y, along.x) * side
			var t := 8.0
			while t < len - 8.0:
				var kind := _pick_kind(t, len, a.lerp(b, t / len)) if row == 0 else "back"
				var F: float = {"shops": rng.randf_range(16.0, 26.0), "corner": 13.0, "parking": rng.randf_range(15.0, 22.0), "alley": 18.0, "mural": 14.0, "house": 11.0, "yard": rng.randf_range(16.0, 24.0), "back": rng.randf_range(12.0, 20.0)}[kind]
				var D: float = {"shops": rng.randf_range(10.0, 13.0), "corner": 12.0, "parking": 13.0, "alley": 12.0, "mural": 7.0, "house": 10.0, "yard": 14.0, "back": rng.randf_range(10.0, 14.0)}[kind]
				var setback := w * 0.5 + 3.0 + 1.2 + (15.5 if row == 1 else 0.0)
				var mid: Vector2 = a + along * (t + F * 0.5) + out * (setback + D * 0.5)
				var horiz := absf(along.y) < 0.5
				var rect := Rect2(mid - (Vector2(F, D) if horiz else Vector2(D, F)) * 0.5, Vector2(F, D) if horiz else Vector2(D, F))
				# shrink-to-fit: try a smaller lot before giving up
				if not _ok(rect) and kind in ["shops", "parking", "yard", "back"]:
					F *= 0.6
					mid = a + along * (t + F * 0.5) + out * (setback + D * 0.5)
					rect = Rect2(mid - (Vector2(F, D) if horiz else Vector2(D, F)) * 0.5, Vector2(F, D) if horiz else Vector2(D, F))
				if _ok(rect):
					placed.append(rect)
					var y := TownData.ground_y(mid.x, mid.y)
					var face_dir: Vector2 = -out          # lots face the road
					_place(kind, Vector3(mid.x, y, mid.y), F, D, face_dir)
					t += F + rng.randf_range(0.5, 2.5)
				else:
					t += 3.0

func _flush_multimeshes_and_report() -> void:
	_flush_multimeshes()
	if OS.get_environment("INFILL_DEBUG") != "":
		for probe in [Rect2(10, 35, 16, 13), Rect2(-30, 35, 16, 13), Rect2(20, 35, 9, 13), Rect2(-120, -17, 16, 12), Rect2(60, 15, 16, 12), Rect2(-100, 15, 16, 12)]:
			var hits_dbg := []
			for bi in blockers.size():
				if blockers[bi].intersects(probe):
					hits_dbg.append(("S" if bi < n_solid else "R%d" % (bi - n_solid)) + str(blockers[bi]))
			print("PROBE ", probe, " -> ", hits_dbg.slice(0, 6), " slope=", TownData.ground_y(probe.position.x, probe.position.y), "/", TownData.ground_y(probe.end.x, probe.end.y))
	print("INFILL ", JSON.stringify(stats), " rejected: ", JSON.stringify(why))

func _pick_kind(t: float, len: float, p: Vector2) -> String:
	var ch := str(tb.chunk_at(p.x, p.y).name)
	if ch.ends_with("heights"):
		return "house" if rng.randf() < 0.8 else "mural"
	if ch.ends_with("college"):
		return "mural"
	if ch.ends_with("yards"):
		return ["yard", "parking", "alley"][rng.randi() % 3]
	if (t < 16.0 or t > len - 30.0) and stats["corner"] < 3 and rng.randf() < 0.5:
		return "corner"
	var roll := rng.randf()
	if roll < 0.48: return "shops"
	if roll < 0.62: return "parking"
	if roll < 0.84: return "alley"
	return "mural"

func _face(dir: Vector2) -> String:
	if absf(dir.x) > absf(dir.y):
		return "e" if dir.x > 0 else "w"
	return "s" if dir.y > 0 else "n"

func _next_name() -> String:
	_name_i += 1
	return NAMES[(_name_i * 7) % NAMES.size()]

func _bld(c: Vector3, along: Vector3, out_dir: Vector3, u: float, W: float, D: float, H: float, face: String, label: String, style := "shop") -> void:
	var pos := c + along * u
	var parent := tb.chunk_at(pos.x, pos.z)
	var wall := Color(WALL_COLS[rng.randi() % WALL_COLS.size()])
	var neon := Color(NEONS[rng.randi() % NEONS.size()])
	var size := Vector3(W, H, D) if face in ["n", "s"] else Vector3(D, H, W)
	tb.collider(parent, size, pos + Vector3(0, H * 0.5, 0), "paved")
	tb.art.building(parent, pos, W, D, H, wall, face, style, neon, 400 + _name_i * 13 + int(absf(pos.x) + absf(pos.z)), label)

func _place(kind: String, c: Vector3, F: float, D: float, face_dir: Vector2) -> void:
	var face := _face(face_dir)
	var fwd := Vector3(face_dir.x, 0, face_dir.y)          # toward the road
	var along := Vector3(fwd.z, 0, -fwd.x)
	var parent := tb.chunk_at(c.x, c.z)
	var k := ArtKit.new()
	match kind:
		"shops":
			var n := clampi(int(F / 8.0), 1, 3)
			var w := F / n
			for i in n:
				var u := -F * 0.5 + w * (i + 0.5)
				_bld(c, along, fwd, u, w - 0.4, D, rng.randf_range(4.6, 8.6), face, _next_name() if rng.randf() < 0.8 else "")
				if rng.randf() < 0.7:
					_poster(c + along * (u + (w - 0.4) * 0.33) + fwd * (D * 0.5 + 0.05), fwd, parent)
				stats["shops"] += 1
			_bikes(c + fwd * (D * 0.5 + 0.9) + along * (-F * 0.5 + 1.5), along, rng.randi_range(0, 3))
		"corner":
			_bld(c, along, fwd, 0.0, F, D, 4.8, face, CORNER_NAMES[stats["corner"] % CORNER_NAMES.size()])
			# ice chest + newspaper box + phone-free "OPEN" lightbox handled by the sign
			k.box(c + fwd * (D * 0.5 + 0.6) + along * (F * 0.3) + Vector3(0, 0.45, 0), Vector3(1.2, 0.9, 0.7), Color(0.85, 0.88, 0.95))
			k.box(c + fwd * (D * 0.5 + 0.6) + along * (F * 0.3) + Vector3(0, 0.75, 0.0) + fwd * 0.36, Vector3(1.0, 0.25, 0.02), Color(0.2, 0.55, 0.85))
			_poster(c + along * (-F * 0.3) + fwd * (D * 0.5 + 0.05), fwd, parent, "ICE · SNACKS\nBUS PASSES\nOPEN TIL 1AM")
			stats["corner"] += 1
		"parking":
			_parking(k, c, F, D, fwd, along, parent)
			stats["parking"] += 1
		"alley":
			var bw := (F - 3.4) * 0.5
			for s in [-1.0, 1.0]:
				_bld(c, along, fwd, s * (bw * 0.5 + 1.7), bw, D, rng.randf_range(5.0, 9.0), face, _next_name() if rng.randf() < 0.6 else "")
			_alley(k, c, D, fwd, along, parent)
			stats["alley"] += 1
		"mural":
			_mural(k, c, F, D, fwd, along, parent)
			stats["mural"] += 1
		"back":
			var ch := str(parent.name)
			if ch.ends_with("heights"):
				_bld(c, along, fwd, 0.0, F - 2.0, D - 2.0, rng.randf_range(4.2, 6.2), face, "", "house")
			elif ch.ends_with("yards"):
				_bld(c, along, fwd, 0.0, F, D, rng.randf_range(6.0, 9.0), face, "", "industrial")
			else:
				_bld(c, along, fwd, 0.0, F, D, rng.randf_range(8.0, 13.5), face, "", "block")
			stats["back"] = stats.get("back", 0) + 1
		"house":
			_bld(c, along, fwd, 0.0, F - 2.0, D - 2.0, rng.randf_range(4.2, 6.2), face, "", "house")
			_fence(k, c - fwd * (D * 0.5 - 0.2), along, F - 1.0, 1.1, Color(0.92, 0.9, 0.86))
		"yard":
			_bld(c, along, fwd, -F * 0.15, F * 0.6, D, rng.randf_range(5.5, 8.0), face, "", "industrial")
			_fence(k, c + along * (F * 0.32) + fwd * (D * 0.5 - 0.3), fwd.cross(Vector3.UP) * -1.0, D * 0.0 + F * 0.3, 1.8, Color(0.55, 0.57, 0.6))
			_dumpster(k, c + along * (F * 0.36) - fwd * 2.0, along, parent)
			stats["shops"] += 1
	if not k.is_empty():
		var mi := k.commit(parent)
		mi.visibility_range_end = 230.0

const POSTERS := ["BAND NIGHT\nFRI 9PM\nThe Gull Tones*", "LOST CAT\nMOCHI*\n(very orange)", "BIKE TUNE-UPS\n$10 SAT", "OPEN MIC\nTHURSDAY", "ROOM FOR RENT\nask at the deli", "SKATE JAM\nMill Square\nSUN 2PM", "FERRY\nTIMES\nposted inside", "YARD SALE\nLarkspur Ct",
	# v6: a few dry, grounded jokes (the town has a sense of humour; all made up)
	"FOUND: ONE SHOE\nif it's yours\nyou know", "FREE COUCH\nslightly haunted\nask for Theo*", "QUIET PLEASE\ngulls nesting\n(they will win)", "LOST: MY\nWILL TO STUDY\nreward: snacks", "DOG WALKER\nWANTED\nmust tolerate Biscuit*",
	# Dec 21 charm pass: more dry town humour (original)
	"CARPOOL TO FERRY\nif you enjoy\nsilence", "MISSING SOCK\nreward:\nits pair", "GUITAR LESSONS\nfirst one free", "PIANO FOR SALE\nplays itself\n(at 3 AM)", "COMMUNITY GARDEN\nplease don't\nname the slugs", "FOUND: UMBRELLA\nstill inside out\nclaim at deli", "LOST: ONE\nMOTIVATION\nno reward", "BUS CLUB\nwe wait\ntogether", "FREE KITTENS\n(they are socks)", "YOGA ON THE PIER\nbring a gull\nto blame"]

## v5: lived-in paper on the walls (readable, made-up, friendly)
func _poster(p: Vector3, fwd: Vector3, parent: Node3D, text := "") -> void:
	var paper := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(0.62, 0.86)
	paper.mesh = qm
	var col: Color = [Color(0.96, 0.93, 0.84), Color(1.0, 0.8, 0.3), Color(1.0, 0.55, 0.6), Color(0.85, 0.93, 0.98)][rng.randi() % 4]
	paper.material_override = tb.mat(col)
	paper.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	paper.visibility_range_end = 60.0
	parent.add_child(paper)
	paper.global_position = p + Vector3(0, 1.55, 0)
	paper.rotation.y = atan2(fwd.x, fwd.z) + rng.randf_range(-0.04, 0.04)
	paper.rotation.z = rng.randf_range(-0.06, 0.06)
	var t: String = text if text != "" else POSTERS[rng.randi() % POSTERS.size()]
	var lb := tb.tsign(parent, t, p + Vector3(0, 1.58, 0) + fwd * 0.012, Color(0.12, 0.1, 0.16), 18, rad_to_deg(atan2(fwd.x, fwd.z)))
	lb.outline_size = 0
	lb.pixel_size = 0.006
	lb.visibility_range_end = 40.0

# ------------------------------------------------------------------ pieces
func _parking(k: ArtKit, c: Vector3, F: float, D: float, fwd: Vector3, along: Vector3, parent: Node3D) -> void:
	var size := Vector3(F, 0.08, D) if absf(fwd.z) > 0.5 else Vector3(D, 0.08, F)
	tb.box(parent, size, c + Vector3(0, 0.02, 0), TownBuilder.C_ROAD, true, 0.0, "paved")
	var stalls := int((F - 2.0) / 2.8)
	var back := c - fwd * (D * 0.5 - 0.3)
	for i in stalls + 1:
		var u := -F * 0.5 + 1.0 + i * 2.8
		var p := back + along * u + fwd * 2.6 + Vector3(0, 0.075, 0)
		var lsz := Vector3(0.1, 0.01, 5.0) if absf(fwd.z) > 0.5 else Vector3(5.0, 0.01, 0.1)
		k.box(p, lsz, Color(0.92, 0.92, 0.9))
		if i < stalls:
			var wp := back + along * (u + 1.4) + fwd * 0.5 + Vector3(0, 0.1, 0)
			k.box(wp, Vector3(1.6, 0.14, 0.2) if absf(fwd.z) > 0.5 else Vector3(0.2, 0.14, 1.6), Color(0.8, 0.8, 0.78))   # wheel stop
			if rng.randf() < 0.6:
				var cp := back + along * (u + 1.4) + fwd * 2.8
				_car(cp, fwd if rng.randf() < 0.5 else -fwd, parent)
	# low hedge + a lamp mast along the back
	k.box(back - fwd * 0.1 + Vector3(0, 0.45, 0), Vector3(F, 0.9, 0.7) if absf(fwd.z) > 0.5 else Vector3(0.7, 0.9, F), Color(0.3, 0.42, 0.28))
	k.tube(c + along * (F * 0.5 - 0.6) - fwd * (D * 0.5 - 1.0), c + along * (F * 0.5 - 0.6) - fwd * (D * 0.5 - 1.0) + Vector3(0, 6.0, 0), 0.08, Color(0.3, 0.32, 0.36), 6)
	var sign_p := c + fwd * (D * 0.5 - 0.4) + along * (-F * 0.5 + 0.8)
	k.tube(sign_p, sign_p + Vector3(0, 2.4, 0), 0.04, Color(0.6, 0.6, 0.62), 5)
	k.box(sign_p + Vector3(0, 2.2, 0), Vector3(0.6, 0.6, 0.6) * Vector3(1, 1, 0.08) if absf(fwd.z) > 0.5 else Vector3(0.05, 0.6, 0.6), Color(0.2, 0.4, 0.8))
	var lb := tb.tsign(parent, "P", sign_p + Vector3(0, 2.2, 0) + fwd * 0.05, Color(1, 1, 1), 64, rad_to_deg(atan2(fwd.x, fwd.z)))
	lb.visibility_range_end = 80.0

func _alley(k: ArtKit, c: Vector3, D: float, fwd: Vector3, along: Vector3, parent: Node3D) -> void:
	var back := c - fwd * (D * 0.5 - 0.3)
	_fence(k, back, along, 3.4, 2.2, Color(0.55, 0.42, 0.32))
	_dumpster(k, c - fwd * (D * 0.5 - 2.0) + along * 0.4, along, parent)
	# pallets + crates + a pipe running down a wall
	k.box(c - fwd * 1.0 - along * 1.0 + Vector3(0, 0.07, 0), Vector3(1.2, 0.14, 1.0), Color(0.62, 0.5, 0.36))
	k.box(c - fwd * 1.0 - along * 1.0 + Vector3(0, 0.21, 0), Vector3(1.2, 0.14, 1.0), Color(0.58, 0.46, 0.33))
	k.box(c + fwd * 1.5 + along * 1.0 + Vector3(0, 0.3, 0), Vector3(0.6, 0.6, 0.6), Color(0.45, 0.5, 0.42))
	for s in [-1.0, 1.0]:
		k.tube(c + along * s * 1.6 + fwd * 2.0, c + along * s * 1.6 + fwd * 2.0 + Vector3(0, 4.6, 0), 0.06, Color(0.4, 0.42, 0.45), 5)
	# string lights across the alley (lit at night via the shared window material)
	var lights := ArtKit.new()
	for i in 6:
		var p := c + fwd * (2.5 - i * 1.4) + Vector3(0, 3.6 + sin(i * 1.3) * 0.15, 0)
		lights.blob(p, Vector3.ONE * 0.06, Color.WHITE, 5, 3)
	var lm := lights.commit(parent, tb.art.win_mat, false)
	lm.visibility_range_end = 150.0
	_poster(c + along * -1.62 + fwd * 1.0, along, parent)
	var side_wall := c + along * 1.62 + Vector3(0, 1.6, 0)
	LookPass.wall_tag(parent, side_wall, -along, 2.4)

func _dumpster(k: ArtKit, p: Vector3, along: Vector3, parent: Node3D) -> void:
	var col: Color = [Color(0.2, 0.42, 0.3), Color(0.22, 0.3, 0.5), Color(0.5, 0.3, 0.25)][rng.randi() % 3]
	var sz := Vector3(1.9, 1.2, 1.2) if absf(along.x) > 0.5 else Vector3(1.2, 1.2, 1.9)
	k.box(p + Vector3(0, 0.75, 0), sz, col)
	k.box(p + Vector3(0, 1.38, 0), sz * Vector3(1.04, 0.05, 1.04), col.darkened(0.3))
	for s in [-1.0, 1.0]:
		k.cyl(p + along * s * 0.75 + Vector3(0, 0.0, 0), 0.08, 0.15, Color(0.1, 0.1, 0.1), 6)
	tb.collider(parent, sz + Vector3(0, 0.2, 0), p + Vector3(0, 0.75, 0), "paved")

func _fence(k: ArtKit, center: Vector3, along: Vector3, length: float, h: float, col: Color) -> void:
	var n := maxi(2, int(length / 0.18))
	for i in n:
		var u := -length * 0.5 + (i + 0.5) * length / n
		k.box(center + along * u + Vector3(0, h * 0.5, 0), Vector3(0.12, h, 0.03) if absf(along.x) > 0.5 else Vector3(0.03, h, 0.12), col.darkened(rng.randf() * 0.12))
	for y in [h * 0.3, h * 0.8]:
		k.box(center + Vector3(0, y, 0) - along.cross(Vector3.UP) * 0.04, Vector3(length, 0.08, 0.05) if absf(along.x) > 0.5 else Vector3(0.05, 0.08, length), col.darkened(0.2))
	var pc := tb.collider(tb.chunk_at(center.x, center.z), Vector3(length, h, 0.15) if absf(along.x) > 0.5 else Vector3(0.15, h, length), center + Vector3(0, h * 0.5, 0))

func _mural(k: ArtKit, c: Vector3, F: float, D: float, fwd: Vector3, along: Vector3, parent: Node3D) -> void:
	var back := c - fwd * (D * 0.5 - 0.4)
	var wsz := Vector3(F, 3.4, 0.4) if absf(fwd.z) > 0.5 else Vector3(0.4, 3.4, F)
	k.box(back + Vector3(0, 1.7, 0), wsz, Color(0.75, 0.72, 0.7))
	k.box(back + Vector3(0, 3.45, 0), wsz * Vector3(1.0, 0.03, 1.0) + Vector3(0.1, 0, 0.1), Color(0.9, 0.9, 0.88))
	tb.collider(parent, wsz, back + Vector3(0, 1.7, 0), "paved")
	# the mural itself: a procedural painting on a quad on the road side
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(F - 0.6, 3.0)
	q.mesh = qm
	var mm := StandardMaterial3D.new()
	mm.albedo_texture = mural_tex(stats["mural"])
	mm.roughness = 0.85
	q.material_override = mm
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.visibility_range_end = 200.0
	parent.add_child(q)
	q.global_position = back + fwd * 0.21 + Vector3(0, 1.75, 0)
	q.rotation.y = atan2(fwd.x, fwd.z)
	# bench + planters + a bike rack in front
	k.box(c + fwd * 0.5 + Vector3(0, 0.45, 0) + along * 2.5, Vector3(2.0, 0.08, 0.5) if absf(fwd.z) > 0.5 else Vector3(0.5, 0.08, 2.0), Color(0.55, 0.4, 0.3))
	for s in [-0.8, 0.8]:
		k.box(c + fwd * 0.5 + along * (2.5 + s) + Vector3(0, 0.22, 0), Vector3(0.1, 0.44, 0.45) if absf(fwd.z) > 0.5 else Vector3(0.45, 0.44, 0.1), Color(0.3, 0.3, 0.32))
	for s in [-1.0, 1.0]:
		k.cyl(c + along * s * (F * 0.5 - 1.0) + fwd * 1.0, 0.45, 0.6, Color(0.6, 0.58, 0.55), 8)
		k.blob(c + along * s * (F * 0.5 - 1.0) + fwd * 1.0 + Vector3(0, 0.85, 0), Vector3(0.45, 0.35, 0.45), Color(0.35, 0.5, 0.3), 7, 4, 0.08, int(s + 3))
	_bikes(c + fwd * 1.6 - along * 3.5, along, rng.randi_range(1, 4))

static func mural_tex(seed: int) -> ImageTexture:
	var w := 384
	var h := 128
	var im := Image.create(w, h, false, Image.FORMAT_RGB8)
	var r := RandomNumberGenerator.new()
	r.seed = 777 + seed * 31
	var pal := [Color(1.0, 0.36, 0.55), Color(0.22, 0.85, 0.95), Color(1.0, 0.8, 0.3), Color(0.55, 0.38, 0.85), Color(0.98, 0.55, 0.3), Color(0.18, 0.2, 0.35)]
	var bg_top: Color = pal[r.randi() % 5]
	var bg_bot: Color = pal[(r.randi() % 5)]
	var sun := Vector2(r.randf_range(60, 320), r.randf_range(40, 70))
	for y in h:
		for x in w:
			var t := float(y) / h
			var c: Color = bg_top.lerp(bg_bot, t).lerp(Color(0.95, 0.92, 0.85), 0.15)
			if Vector2(x, y).distance_to(sun) < 30.0:
				c = Color(1.0, 0.92, 0.6)
			var wave := 85.0 + sin(x * 0.05 + seed) * 8.0 + sin(x * 0.13) * 3.0
			if y > wave:
				c = pal[5].lerp(pal[1], 0.4 + 0.2 * sin(x * 0.2 + y * 0.3))
			var hill := 70.0 + sin(x * 0.02 + seed * 2.0) * 14.0
			if y > hill and y < wave and int(x / 24) % 3 != 0:
				c = pal[3].darkened(0.2)
			im.set_pixel(x, y, c)
	# bold outline frame
	for x in w:
		for y in [0, 1, h - 1, h - 2]:
			im.set_pixel(x, y, Color(0.1, 0.08, 0.12))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

# ------------------------------------------------------------------ cars + bikes (MultiMesh per chunk)
static func car_mesh(variant: int) -> ArrayMesh:
	if _car_meshes.size() > variant:
		return _car_meshes[variant]
	while _car_meshes.size() <= variant:
		var v := _car_meshes.size()
		var col: Color = CAR_COLS[v % CAR_COLS.size()]
		var k := ArtKit.new()
		k.box(Vector3(0, 0.62, 0), Vector3(1.78, 0.62, 4.2), col)                         # body
		k.box(Vector3(0, 1.2, -0.25), Vector3(1.56, 0.58, 2.2), col.darkened(0.05))        # cabin
		k.box(Vector3(0, 1.2, -0.25), Vector3(1.6, 0.42, 2.0), Color(0.12, 0.15, 0.2))      # glass band
		k.box(Vector3(0, 1.2, -0.25), Vector3(1.4, 0.44, 2.24), Color(0.12, 0.15, 0.2))
		k.box(Vector3(0, 0.38, 2.1), Vector3(1.8, 0.22, 0.12), Color(0.2, 0.2, 0.22))       # bumpers
		k.box(Vector3(0, 0.38, -2.1), Vector3(1.8, 0.22, 0.12), Color(0.2, 0.2, 0.22))
		for sx in [-0.6, 0.6]:
			k.box(Vector3(sx, 0.72, 2.11), Vector3(0.36, 0.14, 0.04), Color(1.0, 0.96, 0.85))   # headlights
			k.box(Vector3(sx, 0.75, -2.11), Vector3(0.34, 0.12, 0.04), Color(0.8, 0.1, 0.12))   # tail lights
		for sx in [-0.84, 0.84]:
			for sz in [-1.35, 1.35]:
				k.tube(Vector3(sx - 0.12, 0.34, sz), Vector3(sx + 0.12, 0.34, sz), 0.34, Color(0.08, 0.08, 0.09), 10)
				k.tube(Vector3(sx + signf(sx) * 0.12, 0.34, sz), Vector3(sx + signf(sx) * 0.13, 0.34, sz), 0.18, Color(0.7, 0.7, 0.72), 8)
		_car_meshes.append(k.mesh())
	return _car_meshes[variant]

func _car(p: Vector3, fwd: Vector3, parent: Node3D) -> void:
	var v := rng.randi() % CAR_COLS.size()
	var yaw := atan2(fwd.x, fwd.z)
	if not car_xf.has(parent):
		car_xf[parent] = []
		for i in CAR_COLS.size():
			car_xf[parent].append([])
	car_xf[parent][v].append(Transform3D(Basis(Vector3.UP, yaw), p))
	var sz := Vector3(1.8, 1.5, 4.2)
	var cb := tb.collider(parent, sz, p + Vector3(0, 0.75, 0), "paved")
	cb.rotation.y = yaw
	stats["cars"] += 1

static func bike_mesh() -> ArrayMesh:
	if _bike_mesh:
		return _bike_mesh
	var k := ArtKit.new()
	var fc := Color(0.85, 0.3, 0.35)
	for z in [-0.52, 0.52]:     # wheels: thin rings made of 12 short tubes
		for i in 12:
			var a0 := i * TAU / 12.0
			var a1 := (i + 1) * TAU / 12.0
			k.tube(Vector3(0, 0.34 + sin(a0) * 0.32, z + cos(a0) * 0.32), Vector3(0, 0.34 + sin(a1) * 0.32, z + cos(a1) * 0.32), 0.02, Color(0.1, 0.1, 0.1), 4)
	k.tube(Vector3(0, 0.34, -0.52), Vector3(0, 0.75, -0.05), 0.022, fc, 5)
	k.tube(Vector3(0, 0.34, -0.52), Vector3(0, 0.36, 0.1), 0.022, fc, 5)
	k.tube(Vector3(0, 0.36, 0.1), Vector3(0, 0.75, -0.05), 0.022, fc, 5)
	k.tube(Vector3(0, 0.36, 0.1), Vector3(0, 0.82, 0.38), 0.022, fc, 5)
	k.tube(Vector3(0, 0.75, -0.05), Vector3(0, 0.82, 0.38), 0.022, fc, 5)
	k.tube(Vector3(0, 0.34, 0.52), Vector3(0, 0.95, 0.4), 0.02, Color(0.75, 0.75, 0.78), 5)
	k.tube(Vector3(-0.25, 0.97, 0.4), Vector3(0.25, 0.97, 0.4), 0.018, Color(0.15, 0.15, 0.15), 5)
	k.box(Vector3(0, 0.84, -0.08), Vector3(0.1, 0.05, 0.24), Color(0.12, 0.1, 0.1))
	_bike_mesh = k.mesh()
	return _bike_mesh

func _bikes(p: Vector3, along: Vector3, n: int) -> void:
	if n <= 0:
		return
	var parent := tb.chunk_at(p.x, p.z)
	if not bike_xf.has(parent):
		bike_xf[parent] = [] as Array[Transform3D]
	var yaw := atan2(along.x, along.z) + PI / 2
	for i in n:
		var xf := Transform3D(Basis(Vector3.UP, yaw + rng.randf_range(-0.08, 0.08)), p + along * i * 0.75)
		bike_xf[parent].append(xf)
		stats["bikes"] += 1

func _flush_multimeshes() -> void:
	var vc := ArtKit.vc_mat(0.45)
	for parent in car_xf:
		for v in car_xf[parent].size():
			var arr: Array[Transform3D] = []
			arr.assign(car_xf[parent][v])
			if arr.size() > 0:
				tb._multi(parent, arr, car_mesh(v), vc)
	for parent in bike_xf:
		var arr2: Array[Transform3D] = []
		arr2.assign(bike_xf[parent])
		tb._multi(parent, arr2, bike_mesh(), ArtKit.vc_mat())
