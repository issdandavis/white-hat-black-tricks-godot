class_name SkatePark
extends Node3D
## Dec 12: Cafe Row Skatepark, a separately loaded greybox area on the Interiors system (door at the east end
## of Front St, x 40). Room-local layout (origin = middle of the lot, riders enter from +Z and ride north / -Z):
##   flat lot z 2..18 · kicker (-16, z 12->10) · funbox (-6, z 15->8) · long flat rail (x 8, z 16->4, 0.55 m)
##   quarter pipe (0, z -4) · half-pipe (two quarter pipes, floor x 10..18, z -8) · bowl (centre (-10,-8), 14 x 10 x 2 m deep)
##   stair set + down rail (x 14..21, rail x 18.6) · fence round the lot, gap at the entrance.
## Transitions are closed prisms / a height-grid mesh with trimesh (ConcavePolygonShape3D) collision, so the board
## rides them smoothly (player.gd park_mode: floor_max_angle 86, slope gravity, surface-aligned board).
## All geometry is made here from primitives (no imported assets), so nothing new to credit.

const SPAWN := Vector3(0, 0.1, 15.5)
const EXIT_DOOR := Vector3(0, 0, 17.6)
const HALF_X := 24.0
const Z_N := -20.0
const Z_S := 18.5
const ARC_STEPS := 14

var spawn := SPAWN
var exit_door := EXIT_DOOR
var title := "Cafe Row Skatepark"
var main: Node
var player
var route: RouteNet
var _edges: Array = []
var lips_local: Array = []      # [{a, b, down}] room-local coping edges, for tests
var rails_local: Array = []     # [{a, b, kind}] room-local, for tests
var hud: Label
var bar_bg: ColorRect
var bar_fill: ColorRect
var bar_lab: Label
var bowl_rect := Rect2(-17, -13, 14, 10)   # lip rectangle (x, z, w, h)
var _mats := {}

func setup(m: Node) -> void:
	main = m
	build(m.route, m.player)

## Builds everything. route / player may come from a test harness (no Main).
func build(r: RouteNet, pl) -> void:
	route = r
	player = pl
	_ground()
	_fence()
	_features()
	_rails()
	_lips()
	_lights()
	_hud()
	if player and player.has_method("set_park_mode"):
		player.set_park_mode(true, 1212)

func _exit_tree() -> void:
	if route:
		for e in _edges:
			route.edges.erase(e)
	if player and is_instance_valid(player) and player.has_method("set_park_mode"):
		player.set_park_mode(false)

func mat(c: Color) -> StandardMaterial3D:
	var key := c.to_html()
	if not _mats.has(key):
		var mm := StandardMaterial3D.new()
		mm.albedo_color = c
		mm.roughness = 0.9
		_mats[key] = mm
	return _mats[key]

func _body(pos: Vector3, c: Color, meta := "") -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.position = pos
	if meta != "":
		sb.set_meta("surface", meta)
	add_child(sb)
	return sb

func _box(size: Vector3, pos: Vector3, c: Color, meta := "") -> StaticBody3D:
	var sb := _body(pos, c, meta)
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	sb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat(c)
	sb.add_child(mi)
	return sb

## A closed prism: profile = polyline of (u, y) points describing the top, closed down to y = -0.3.
## u runs along the travel direction after yaw; width is along local X. Trimesh collision.
func prism(profile: Array, width: float, origin: Vector3, yaw: float, c: Color) -> StaticBody3D:
	var poly := PackedVector2Array()
	for p in profile:
		poly.append(p)
	poly.append(Vector2(profile[-1].x, -0.3))
	poly.append(Vector2(profile[0].x, -0.3))
	var tri := Geometry2D.triangulate_polygon(poly)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hw := width * 0.5
	# side caps
	for side in [-1, 1]:
		for i in range(0, tri.size(), 3):
			var ids: Array = [tri[i], tri[i + 1], tri[i + 2]]
			if side < 0:
				ids = [tri[i], tri[i + 2], tri[i + 1]]
			for id in ids:
				st.add_vertex(Vector3(hw * side, poly[id].y, poly[id].x))
	# strip around the polygon (top surface = edges 0..n-2, then back, bottom, front)
	var n := poly.size()
	for i in n:
		var p0 := poly[i]
		var p1 := poly[(i + 1) % n]
		var a := Vector3(-hw, p0.y, p0.x)
		var b := Vector3(hw, p0.y, p0.x)
		var c1 := Vector3(hw, p1.y, p1.x)
		var d := Vector3(-hw, p1.y, p1.x)
		st.add_vertex(a); st.add_vertex(d); st.add_vertex(c1)
		st.add_vertex(a); st.add_vertex(c1); st.add_vertex(b)
	st.generate_normals()
	var mesh := st.commit()
	var sb := _body(origin, c)
	sb.rotation.y = yaw
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat(c)
	mi.material_override.cull_mode = BaseMaterial3D.CULL_DISABLED
	sb.add_child(mi)
	var cs := CollisionShape3D.new()
	var shp := mesh.create_trimesh_shape()
	shp.backface_collision = true
	cs.shape = shp
	sb.add_child(cs)
	return sb

## Concave quarter arc: from the ground (u = 0) up to angle theta, radius R, then a flat deck.
func quarter_profile(R: float, theta: float, deck: float) -> Array:
	var pts: Array = []
	for i in ARC_STEPS + 1:
		var t := theta * float(i) / ARC_STEPS
		pts.append(Vector2(R * sin(t), R * (1.0 - cos(t))))
	var top: Vector2 = pts[-1]
	pts.append(Vector2(top.x + deck, top.y))
	return pts

func _ground() -> void:
	var gc := Color(0.27, 0.28, 0.31)
	var bx := bowl_rect
	var z0 := Z_N
	var z1 := Z_S
	var w := HALF_X * 2.0
	# the slab, with a rectangular hole where the bowl is
	var left := bx.position.x - (-HALF_X)
	_box(Vector3(left, 0.6, z1 - z0), Vector3((-HALF_X + bx.position.x) * 0.5, -0.3, (z0 + z1) * 0.5), gc)
	var right := HALF_X - (bx.position.x + bx.size.x)
	_box(Vector3(right, 0.6, z1 - z0), Vector3((HALF_X + bx.position.x + bx.size.x) * 0.5, -0.3, (z0 + z1) * 0.5), gc)
	var north := bx.position.y - z0
	_box(Vector3(bx.size.x, 0.6, north), Vector3(bx.position.x + bx.size.x * 0.5, -0.3, z0 + north * 0.5), gc)
	var south := z1 - (bx.position.y + bx.size.y)
	_box(Vector3(bx.size.x, 0.6, south), Vector3(bx.position.x + bx.size.x * 0.5, -0.3, bx.position.y + bx.size.y + south * 0.5), gc)
	_bowl()

## Bowl: a height grid. Flat floor in the middle, quarter-circle transitions (R 2.5 m, 78.5 deg) to the lip.
func _bowl() -> void:
	var R := 2.5
	var theta := deg_to_rad(78.5)
	var s_max := R * sin(theta)
	var depth := R * (1.0 - cos(theta))
	var bx := bowl_rect
	var inner := Rect2(bx.position.x + s_max, bx.position.y + s_max, bx.size.x - 2.0 * s_max, bx.size.y - 2.0 * s_max)
	var step := 0.25
	var nx := int(round(bx.size.x / step))
	var nz := int(round(bx.size.y / step))
	var hs: Array = []
	for iz in nz + 1:
		var row: Array = []
		for ix in nx + 1:
			var x := bx.position.x + ix * step
			var z := bx.position.y + iz * step
			var dx := maxf(maxf(inner.position.x - x, x - inner.end.x), 0.0)
			var dz := maxf(maxf(inner.position.y - z, z - inner.end.y), 0.0)
			var s := minf(sqrt(dx * dx + dz * dz), s_max)
			row.append(-depth + R - sqrt(maxf(R * R - s * s, 0.0)) if s < s_max else 0.0)
		hs.append(row)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for iz in nz:
		for ix in nx:
			var p00 := Vector3(bx.position.x + ix * step, hs[iz][ix], bx.position.y + iz * step)
			var p10 := Vector3(p00.x + step, hs[iz][ix + 1], p00.z)
			var p01 := Vector3(p00.x, hs[iz + 1][ix], p00.z + step)
			var p11 := Vector3(p00.x + step, hs[iz + 1][ix + 1], p00.z + step)
			for v in [p00, p01, p10, p10, p01, p11]:
				st.add_vertex(v)
	st.generate_normals()
	var mesh := st.commit()
	var sb := _body(Vector3.ZERO, Color(0.36, 0.34, 0.32))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var bm := mat(Color(0.36, 0.34, 0.32))
	mi.material_override = bm
	sb.add_child(mi)
	var cs := CollisionShape3D.new()
	var shp := mesh.create_trimesh_shape()
	shp.backface_collision = true
	cs.shape = shp
	sb.add_child(cs)
	# a floor box under the grid so nothing can fall through a seam
	_box(Vector3(bx.size.x + 1.0, 0.4, bx.size.y + 1.0), Vector3(bx.position.x + bx.size.x * 0.5, -depth - 0.25, bx.position.y + bx.size.y * 0.5), Color(0.3, 0.3, 0.32))

func _fence() -> void:
	var fc := Color(0.2, 0.22, 0.26)
	var h := 1.4
	_box(Vector3(HALF_X * 2.0 + 0.6, h, 0.3), Vector3(0, h * 0.5, Z_N - 0.15), fc)
	_box(Vector3(0.3, h, Z_S - Z_N), Vector3(-HALF_X - 0.15, h * 0.5, (Z_N + Z_S) * 0.5), fc)
	_box(Vector3(0.3, h, Z_S - Z_N), Vector3(HALF_X + 0.15, h * 0.5, (Z_N + Z_S) * 0.5), fc)
	var gap := 2.4
	var seg := HALF_X - gap
	_box(Vector3(seg, h, 0.3), Vector3(-(gap + seg * 0.5), h * 0.5, Z_S + 0.15), fc)
	_box(Vector3(seg, h, 0.3), Vector3(gap + seg * 0.5, h * 0.5, Z_S + 0.15), fc)
	var lb := Label3D.new()
	lb.text = "CAFE ROW SKATEPARK"
	lb.font_size = 72
	lb.pixel_size = 0.01
	lb.modulate = Color(1.0, 0.85, 0.3)
	lb.position = Vector3(0, 2.6, Z_S + 0.2)
	add_child(lb)
	var lb2 := Label3D.new()
	lb2.text = "EXIT  [E]"
	lb2.font_size = 40
	lb2.pixel_size = 0.01
	lb2.modulate = Color(0.6, 1.0, 0.7)
	lb2.position = Vector3(0, 1.4, Z_S - 0.8)
	add_child(lb2)

func _features() -> void:
	var ramp := Color(0.62, 0.5, 0.36)
	var hot := Color(0.85, 0.35, 0.3)
	# kicker: 2 m long, 0.6 m high
	prism([Vector2(0, 0), Vector2(2.0, 0.6)], 2.4, Vector3(-16, 0, 12), PI, hot)
	# funbox: up 2 m to 0.7, flat 3 m, down 2 m
	prism([Vector2(0, 0), Vector2(2.0, 0.7), Vector2(5.0, 0.7), Vector2(7.0, 0)], 4.0, Vector3(-6, 0, 15), PI, ramp)
	# quarter pipe, R 3 m, 82 deg (2.6 m high), 2.5 m deck
	prism(quarter_profile(3.0, deg_to_rad(82.0), 2.5), 6.0, Vector3(0, 0, -4), PI, ramp)
	# half-pipe: two quarter pipes (R 3 m) facing each other across an 8 m flat
	prism(quarter_profile(3.0, deg_to_rad(82.0), 2.5), 6.0, Vector3(10, 0, -8), -PI / 2, ramp)
	prism(quarter_profile(3.0, deg_to_rad(82.0), 2.5), 6.0, Vector3(18, 0, -8), PI / 2, ramp)
	# stair set: platform 1 m high, five 0.2 m steps (tagged "stairs": landing on them bails)
	_box(Vector3(7.0, 1.0, 4.0), Vector3(17.5, 0.5, 0.0), Color(0.5, 0.52, 0.56))
	for i in 5:
		_box(Vector3(4.0, 1.0 - 0.2 * (i + 1), 0.5), Vector3(16.0, (1.0 - 0.2 * (i + 1)) * 0.5, 2.25 + 0.5 * i), Color(0.58, 0.58, 0.62), "stairs")
	# coping blocks and a low manual pad
	_box(Vector3(8.0, 0.2, 2.0), Vector3(-16, 0.1, 3.0), Color(0.7, 0.7, 0.72))

func _rail_visual(a: Vector3, b: Vector3, c: Color) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.06, 0.06, a.distance_to(b))
	mi.mesh = bm
	mi.material_override = mat(c)
	add_child(mi)
	mi.transform = Transform3D(Basis.looking_at(b - a, Vector3.UP), (a + b) * 0.5)
	# posts
	var posts := int(a.distance_to(b) / 3.0) + 2
	for i in posts:
		var t := float(i) / (posts - 1)
		var p := a.lerp(b, t)
		var pm := MeshInstance3D.new()
		var cm := BoxMesh.new()
		cm.size = Vector3(0.08, p.y, 0.08)
		pm.mesh = cm
		pm.material_override = mat(Color(0.25, 0.25, 0.3))
		pm.position = Vector3(p.x, p.y * 0.5, p.z)
		add_child(pm)

func _rails() -> void:
	var defs := [
		[Vector3(8.0, 0.55, 16.0), Vector3(8.0, 0.55, 4.0)],      # long flat rail, 12 m
		[Vector3(18.6, 1.55, 1.6), Vector3(18.6, 0.55, 5.6)],     # down rail beside the stairs
	]
	for d in defs:
		_rail_visual(d[0], d[1], Color(0.95, 0.85, 0.3))
		rails_local.append({"a": d[0], "b": d[1], "kind": "rail"})
		if route:
			route.add(global_position + d[0], global_position + d[1], "rail", false)
			_edges.append(route.edges[-1])

## Coping (lip) edges: stall targets for player.gd (route kind "lip", extra key "down" = way down the transition).
func _lips() -> void:
	var R := 3.0
	var th := deg_to_rad(82.0)
	var lz := R * sin(th)
	var ly := R * (1.0 - cos(th))
	var defs: Array = [
		[Vector3(-3, ly, -4 - lz), Vector3(3, ly, -4 - lz), Vector3(0, 0, 1)],           # quarter pipe
		[Vector3(10 - lz, ly, -11), Vector3(10 - lz, ly, -5), Vector3(1, 0, 0)],         # half-pipe, west wall
		[Vector3(18 + lz, ly, -11), Vector3(18 + lz, ly, -5), Vector3(-1, 0, 0)],        # half-pipe, east wall
	]
	var bx := bowl_rect
	var sm := 2.5 * sin(deg_to_rad(78.5))
	defs.append([Vector3(bx.position.x, 0, bx.position.y + sm), Vector3(bx.position.x, 0, bx.end.y - sm), Vector3(1, 0, 0)])
	defs.append([Vector3(bx.end.x, 0, bx.position.y + sm), Vector3(bx.end.x, 0, bx.end.y - sm), Vector3(-1, 0, 0)])
	defs.append([Vector3(bx.position.x + sm, 0, bx.position.y), Vector3(bx.end.x - sm, 0, bx.position.y), Vector3(0, 0, 1)])
	defs.append([Vector3(bx.position.x + sm, 0, bx.end.y), Vector3(bx.end.x - sm, 0, bx.end.y), Vector3(0, 0, -1)])
	for d in defs:
		lips_local.append({"a": d[0], "b": d[1], "down": d[2]})
		# visible coping: a thin steel bar on the lip
		var len: float = d[0].distance_to(d[1])
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.1, 0.1, len)
		mi.mesh = bm
		mi.material_override = mat(Color(0.75, 0.75, 0.8))
		add_child(mi)
		mi.transform = Transform3D(Basis.looking_at(d[1] - d[0], Vector3.UP), (d[0] + d[1]) * 0.5 + Vector3(0, 0.03, 0))
		if route:
			route.add(global_position + d[0], global_position + d[1], "lip", false)
			route.edges[-1]["down"] = d[2]
			_edges.append(route.edges[-1])

func _lights() -> void:
	for p in [Vector3(-12, 7, 8), Vector3(10, 7, 8), Vector3(-10, 7, -10), Vector3(12, 7, -8)]:
		var l := OmniLight3D.new()
		l.position = p
		l.light_color = Color(1.0, 0.95, 0.85)
		l.light_energy = 2.2
		l.omni_range = 22.0
		add_child(l)

func _hud() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	hud = Label.new()
	hud.position = Vector2(24, 96)
	hud.add_theme_font_size_override("font_size", 22)
	hud.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	hud.add_theme_constant_override("outline_size", 6)
	cl.add_child(hud)
	bar_bg = ColorRect.new()
	bar_bg.color = Color(0, 0, 0, 0.55)
	bar_bg.position = Vector2(24, 215)
	bar_bg.size = Vector2(220, 14)
	cl.add_child(bar_bg)
	bar_lab = Label.new()
	bar_lab.position = Vector2(0, -22)
	bar_lab.add_theme_font_size_override("font_size", 14)
	bar_bg.add_child(bar_lab)
	bar_fill = ColorRect.new()
	bar_fill.color = Color(0.4, 1.0, 0.5)
	bar_fill.size = Vector2(8, 14)
	bar_bg.add_child(bar_fill)

func _process(_d: float) -> void:
	if not player or not is_instance_valid(player) or hud == null:
		return
	var lines := "SKATEPARK  score %d" % player.score_total
	if not player.combo_names.is_empty():
		lines += "\n" + " + ".join(player.combo_names) + "  x%d  %d" % [maxi(player.combo_names.size(), 1), player.combo_pts * maxi(player.combo_names.size(), 1)]
	elif player.trick_timer > 0.0:
		lines += "\n" + player.trick_text
	hud.text = lines
	var ab: Array = player.active_balance()
	var on: bool = not ab.is_empty()
	bar_bg.visible = on
	if on:
		var b: float = clampf(float(ab[1]), -1.0, 1.0)
		bar_lab.text = str(ab[0])
		bar_fill.position.x = (b * 0.5 + 0.5) * (bar_bg.size.x - 8.0)
		bar_fill.color = Color(0.4, 1.0, 0.5).lerp(Color(1.0, 0.3, 0.2), absf(b))
