class_name SkatePark
extends Node3D
## Dec 12-17: Cafe Row Skatepark ("A Day at the Skatepark" vertical slice), a separately loaded area on the
## Interiors system (door at the east end of Front St, x 40). Room-local layout (origin = middle of the lot,
## riders enter from +Z and ride north / -Z):
##   flat lot z 2..18 · kicker (-16, z 12->10) · funbox (-6, z 15->8) · long flat rail (x 8, z 16->4, 0.55 m)
##   quarter pipe (0, z -4) · half-pipe (two quarter pipes, floor x 10..18, z -8) · bowl (centre (-10,-8), 14 x 10 x 2 m deep)
##   stair set + down rail (x 14..21, rail x 18.6) · fence round the lot, gap at the entrance.
## Dec 17 upgrades:
##   - Graphy 2's curved cedar-log walls & roller ramp (with trimesh collision) + Harbor skateboard rack + MLPathBender
##   - Codet's 9-pack / 146-clip MotionPackBank (res://data/motion_packs/)
##   - Morning -> Golden Hour -> Dusk + 6 floodlight towers (press L to cycle, or call set_day_phase())

const SPAWN := Vector3(0, 0.1, 15.5)
const EXIT_DOOR := Vector3(0, 0, 17.6)
const HALF_X := 24.0
const Z_N := -20.0
const Z_S := 18.5
const ARC_STEPS := 14

const DAY_PHASES := ["morning", "golden", "dusk"]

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
var hud_bg: ColorRect
var bar_bg: ColorRect
var bar_fill: ColorRect
var bar_lab: Label
var charge_bg: ColorRect
var charge_fill: ColorRect
var phase_lab: Label
var bowl_rect := Rect2(-17, -13, 14, 10)   # lip rectangle (x, z, w, h)
var _mats := {}

# Dec 17: Day-cycle atmosphere, floodlights, cedar-log kit, ML bender, mocap bank
var day_phase: String = "morning"
var _world_env: WorldEnvironment
var _sky_mat: ProceduralSkyMaterial
var _env: Environment
var _sun: DirectionalLight3D
var _flood_spots: Array = []
var _flood_fills: Array = []
var _flood_lens_mats: Array = []
var _sign_mat: StandardMaterial3D
var ml_bender: MLPathBender
var motion_bank: MotionPackBank
var cedar_nodes: Array = []
var best_combo: int = 0
var coastal_env: SkateparkCoastalEnv
var ml_policy_mode: String = "skatepark"
var blend_bridge: SkateparkBlendBridge
var last_blend_pose: Dictionary = {}
var npc_cast: SkateparkNpcCast
var audio_ctrl: SkateparkAudio

func setup(m: Node) -> void:
	main = m
	build(m.route, m.player)

## Builds everything. route / player may come from a test harness (no Main).
func build(r: RouteNet, pl) -> void:
	route = r
	player = pl
	_init_ml_and_mocap()
	coastal_env = SkateparkCoastalEnv.new()
	coastal_env.name = "SkateparkCoastalEnv"
	add_child(coastal_env)
	coastal_env.build()
	_world_env = coastal_env.world_env
	_sky_mat = coastal_env.sky_mat
	_env = coastal_env.world_env.environment
	_sun = coastal_env.sun_light
	_ground()
	_fence()
	_features()
	_cedar_features()
	_rails()
	_lips()
	_lights()
	npc_cast = SkateparkNpcCast.new()
	npc_cast.name = "SkateparkNpcCast"
	add_child(npc_cast)
	npc_cast.setup(7, _initial_phase())
	audio_ctrl = SkateparkAudio.new()
	audio_ctrl.name = "SkateparkAudio"
	add_child(audio_ctrl)
	audio_ctrl.setup()
	_hud()
	set_day_phase(_initial_phase())
	if player and player.has_method("set_park_mode"):
		player.set_park_mode(true, 1212)
	if player and player.has_signal("skate_event") and not player.skate_event.is_connected(_on_player_skate_event):
		player.skate_event.connect(_on_player_skate_event)
	elif player and player.has_signal("park_event") and not player.park_event.is_connected(_on_player_park_event):
		player.park_event.connect(_on_player_park_event)

func _initial_phase() -> String:
	var gs := get_node_or_null("/root/GameState")
	if gs != null and "time_hour" in gs:
		var h: float = float(gs.time_hour)
		if h >= 19.0 or h < 6.0:
			return "dusk"
		elif h >= 15.5:
			return "golden"
	return "morning"

func _init_ml_and_mocap() -> void:
	ml_bender = MLPathBender.new()
	set_ml_policy("skatepark")
	motion_bank = MotionPackBank.new()
	motion_bank.load_manifest("res://data/motion_packs")
	blend_bridge = SkateparkBlendBridge.new()
	blend_bridge.load_table("res://data/skatepark/skatepark_mocap_blends.json")

## A/B switch between Codet's skatepark shock/landing policy ("skatepark") and Graphy 2's baseline ("baseline").
func set_ml_policy(mode: String) -> bool:
	var path := "res://data/skatepark/ml_path_bend_policy_skatepark.json" if mode == "skatepark" else "res://data/ml_path_bend_policy.json"
	if ml_bender != null and ml_bender.load_policy(path):
		ml_policy_mode = "skatepark" if mode == "skatepark" else "baseline"
		return true
	return false

func _on_player_skate_event(kind: String, info: Dictionary) -> void:
	var ev := info.duplicate()
	ev["kind"] = kind
	if kind == "combo_bank" and not ev.has("mult") and ev.has("names") and ev["names"] is Array:
		ev["mult"] = maxi((ev["names"] as Array).size(), 1)
	_on_player_park_event(ev)

func _on_player_park_event(ev: Dictionary) -> void:
	if npc_cast != null and player != null and is_instance_valid(player):
		npc_cast.on_player_event(ev, player.global_position - global_position)
	if audio_ctrl != null and player != null and is_instance_valid(player):
		var cc: int = int(ev.get("combo", maxi(player.combo_names.size(), 1) if "combo_names" in player else 1))
		var on_wood: bool = ("surface" in player) and str(player.surface) == "wood"
		audio_ctrl.on_park_event(ev, cc, on_wood)

## Evaluates the 60 Hz MLPathBender policy for a given speed (m/s) and path curvature (1/m).
func ml_bend_preview(spd: float, curvature: float) -> Dictionary:
	if ml_bender == null or not ml_bender.loaded:
		return {}
	var inp := PackedFloat32Array([
		curvature, curvature * 0.85, 0.0, 0.0, 0.0,
		spd, 0.0, 0.0, 1.0, 0.0, 0.0
	])
	return ml_bender.predict(inp)

func _exit_tree() -> void:
	if route:
		for e in _edges:
			route.edges.erase(e)
	if player and is_instance_valid(player):
		if player.has_signal("skate_event") and player.skate_event.is_connected(_on_player_skate_event):
			player.skate_event.disconnect(_on_player_skate_event)
		if player.has_signal("park_event") and player.park_event.is_connected(_on_player_park_event):
			player.park_event.disconnect(_on_player_park_event)
		if player.has_method("set_park_mode"):
			player.set_park_mode(false)

func mat(c: Color, rough := 0.88, metal := 0.0) -> StandardMaterial3D:
	var key := "%s_%.2f_%.2f" % [c.to_html(), rough, metal]
	if not _mats.has(key):
		var mm := StandardMaterial3D.new()
		mm.albedo_color = c
		mm.roughness = rough
		mm.metallic = metal
		_mats[key] = mm
	return _mats[key]

func _body(pos: Vector3, _c: Color, meta := "") -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.position = pos
	if meta != "":
		sb.set_meta("surface", meta)
	add_child(sb)
	return sb

func _box(size: Vector3, pos: Vector3, c: Color, meta := "", rough := 0.88, metal := 0.0) -> StaticBody3D:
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
	if coastal_env != null and coastal_env.mat_concrete != null and meta != "fence" and rough >= 0.78 and metal == 0.0:
		mi.material_override = coastal_env.mat_concrete
	else:
		mi.material_override = mat(c, rough, metal)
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
	if coastal_env != null and coastal_env.mat_plywood != null:
		mi.material_override = coastal_env.mat_plywood
	else:
		var rm := mat(c, 0.72, 0.0)
		rm.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = rm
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
	var gc := Color(0.32, 0.33, 0.36)
	var bx := bowl_rect
	var z0 := Z_N
	var z1 := Z_S
	# the slab, with a rectangular hole where the bowl is
	var left := bx.position.x - (-HALF_X)
	_box(Vector3(left, 0.6, z1 - z0), Vector3((-HALF_X + bx.position.x) * 0.5, -0.3, (z0 + z1) * 0.5), gc, "", 0.90)
	var right := HALF_X - (bx.position.x + bx.size.x)
	_box(Vector3(right, 0.6, z1 - z0), Vector3((HALF_X + bx.position.x + bx.size.x) * 0.5, -0.3, (z0 + z1) * 0.5), gc, "", 0.90)
	var north := bx.position.y - z0
	_box(Vector3(bx.size.x, 0.6, north), Vector3(bx.position.x + bx.size.x * 0.5, -0.3, z0 + north * 0.5), gc, "", 0.90)
	var south := z1 - (bx.position.y + bx.size.y)
	_box(Vector3(bx.size.x, 0.6, south), Vector3(bx.position.x + bx.size.x * 0.5, -0.3, bx.position.y + bx.size.y + south * 0.5), gc, "", 0.90)
	# visual-only concrete expansion joints & plaza court stripe (zero collision impact)
	var seam_m := mat(Color(0.22, 0.23, 0.26), 0.95)
	for gz in [4.0, 10.0, 16.0]:
		var sm := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(HALF_X * 1.92, 0.008, 0.05)
		sm.mesh = bm
		sm.material_override = seam_m
		sm.position = Vector3(0, 0.004, gz)
		add_child(sm)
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
	var sb := _body(Vector3.ZERO, Color(0.45, 0.43, 0.40))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = coastal_env.mat_concrete_scuffed if (coastal_env != null and coastal_env.mat_concrete_scuffed != null) else (coastal_env.mat_concrete if (coastal_env != null and coastal_env.mat_concrete != null) else mat(Color(0.45, 0.43, 0.40), 0.80))
	sb.add_child(mi)
	var cs := CollisionShape3D.new()
	var shp := mesh.create_trimesh_shape()
	shp.backface_collision = true
	cs.shape = shp
	sb.add_child(cs)
	# turquoise pool-tile rim border around the bowl deck (visual only, flush)
	var tile_m := mat(Color(0.16, 0.56, 0.68), 0.30, 0.1)
	tile_m.clearcoat_enabled = true
	tile_m.clearcoat = 0.65
	var rim_w := 0.28
	var rims := [
		[Vector3(bx.size.x + rim_w * 2.0, 0.012, rim_w), Vector3(bx.position.x + bx.size.x * 0.5, 0.006, bx.position.y - rim_w * 0.5)],
		[Vector3(bx.size.x + rim_w * 2.0, 0.012, rim_w), Vector3(bx.position.x + bx.size.x * 0.5, 0.006, bx.end.y + rim_w * 0.5)],
		[Vector3(rim_w, 0.012, bx.size.y), Vector3(bx.position.x - rim_w * 0.5, 0.006, bx.position.y + bx.size.y * 0.5)],
		[Vector3(rim_w, 0.012, bx.size.y), Vector3(bx.end.x + rim_w * 0.5, 0.006, bx.position.y + bx.size.y * 0.5)],
	]
	for r in rims:
		var rmi := MeshInstance3D.new()
		var rbm := BoxMesh.new()
		rbm.size = r[0]
		rmi.mesh = rbm
		rmi.material_override = tile_m
		rmi.position = r[1]
		add_child(rmi)
	# a floor box under the grid so nothing can fall through a seam
	_box(Vector3(bx.size.x + 1.0, 0.4, bx.size.y + 1.0), Vector3(bx.position.x + bx.size.x * 0.5, -depth - 0.25, bx.position.y + bx.size.y * 0.5), Color(0.32, 0.33, 0.35))

func _fence() -> void:
	var fc := Color(0.22, 0.24, 0.28)
	var h := 1.4
	_box(Vector3(HALF_X * 2.0 + 0.6, h, 0.3), Vector3(0, h * 0.5, Z_N - 0.15), fc, "", 0.85)
	_box(Vector3(0.3, h, Z_S - Z_N), Vector3(-HALF_X - 0.15, h * 0.5, (Z_N + Z_S) * 0.5), fc, "", 0.85)
	_box(Vector3(0.3, h, Z_S - Z_N), Vector3(HALF_X + 0.15, h * 0.5, (Z_N + Z_S) * 0.5), fc, "", 0.85)
	var gap := 2.4
	var seg := HALF_X - gap
	_box(Vector3(seg, h, 0.3), Vector3(-(gap + seg * 0.5), h * 0.5, Z_S + 0.15), fc, "", 0.85)
	_box(Vector3(seg, h, 0.3), Vector3(gap + seg * 0.5, h * 0.5, Z_S + 0.15), fc, "", 0.85)
	# entrance arch posts + sign beam (visual only)
	var post_m := mat(Color(0.16, 0.18, 0.22), 0.45, 0.65)
	for sx in [-gap - 0.15, gap + 0.15]:
		var pm := MeshInstance3D.new()
		var pbm := BoxMesh.new()
		pbm.size = Vector3(0.18, 3.3, 0.18)
		pm.mesh = pbm
		pm.material_override = post_m
		pm.position = Vector3(sx, 1.65, Z_S + 0.15)
		add_child(pm)
	var arch := MeshInstance3D.new()
	var abm := BoxMesh.new()
	abm.size = Vector3(gap * 2.0 + 0.6, 0.22, 0.22)
	arch.mesh = abm
	arch.material_override = post_m
	arch.position = Vector3(0, 3.25, Z_S + 0.15)
	add_child(arch)
	var lb := Label3D.new()
	lb.text = "CAFE ROW SKATEPARK"
	lb.font_size = 72
	lb.pixel_size = 0.01
	lb.modulate = Color(1.0, 0.88, 0.38)
	lb.position = Vector3(0, 2.75, Z_S + 0.28)
	add_child(lb)
	var lb2 := Label3D.new()
	lb2.text = "EXIT  [E]"
	lb2.font_size = 40
	lb2.pixel_size = 0.01
	lb2.modulate = Color(0.6, 1.0, 0.72)
	lb2.position = Vector3(0, 1.4, Z_S - 0.8)
	add_child(lb2)

func _features() -> void:
	var ramp := Color(0.68, 0.54, 0.38)
	var hot := Color(0.84, 0.34, 0.26)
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
	_box(Vector3(7.0, 1.0, 4.0), Vector3(17.5, 0.5, 0.0), Color(0.52, 0.54, 0.58))
	for i in 5:
		_box(Vector3(4.0, 1.0 - 0.2 * (i + 1), 0.5), Vector3(16.0, (1.0 - 0.2 * (i + 1)) * 0.5, 2.25 + 0.5 * i), Color(0.60, 0.60, 0.64), "stairs")
	# coping blocks and a low manual pad
	_box(Vector3(8.0, 0.2, 2.0), Vector3(-16, 0.1, 3.0), Color(0.72, 0.72, 0.74), "", 0.75)

## Graphy 2's curved cedar-log walls, roller ramp, and Harbor skateboard showcase
## placed in perimeter zones clear of existing skatepark_check trajectories.
func _cedar_features() -> void:
	# 1. North-west banked cedar-log wall (north of bowl, inside north fence)
	_place_glb("res://assets/skatepark/curved_log_wall.glb", "CedarLogWallNW",
		Transform3D(Basis(Vector3.UP, deg_to_rad(90.0)), Vector3(-12.5, 0.0, -15.6)), true)
	# 2. North-east banked cedar-log wall (north of half-pipe)
	_place_glb("res://assets/skatepark/curved_log_wall.glb", "CedarLogWallNE",
		Transform3D(Basis(Vector3.UP, deg_to_rad(75.0)), Vector3(10.5, 0.0, -15.6)), true)
	# 3. West cedar-log roller ramp (west of kicker along x = -21.2)
	var ramp_pos := Vector3(-21.2, 0.17, 13.0)
	var ramp_node := _place_glb("res://assets/skatepark/curved_log_ramp.glb", "CedarLogRampW",
		Transform3D(Basis.IDENTITY, ramp_pos), true)
	if ramp_node != null:
		# timber approach wedge at south entry of cedar ramp
		var pm := PrismMesh.new()
		pm.size = Vector3(1.25, 0.17, 3.8)
		pm.left_to_right = 0.0
		var wmi := MeshInstance3D.new()
		wmi.name = "CedarRampWedgeS"
		wmi.mesh = pm
		wmi.material_override = mat(Color(0.56, 0.39, 0.25), 0.85)
		wmi.transform = Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(ramp_pos.x, 0.085, ramp_pos.z + 0.625))
		add_child(wmi)
		wmi.create_trimesh_collision()
	# Register coastal showcase props (kiosk, resting board) in cedar_nodes alongside the 3 curved cedar-log GLBs
	if coastal_env != null:
		var hp := coastal_env.get_node_or_null("HarborEndProps")
		if hp != null:
			for nm in ["HarborEndSignKiosk", "RestingSkateboard"]:
				var n := hp.get_node_or_null(nm)
				if n != null:
					cedar_nodes.append(n)

func _place_glb(path: String, nm: String, xf: Transform3D, with_collision: bool) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var res := load(path)
	if not (res is PackedScene):
		return null
	var inst: Node3D = (res as PackedScene).instantiate()
	inst.name = nm
	inst.transform = xf
	add_child(inst)
	cedar_nodes.append(inst)
	if with_collision:
		for mi in _mesh_instances(inst):
			mi.create_trimesh_collision()
			for c in mi.get_children():
				if c is StaticBody3D:
					(c as StaticBody3D).collision_layer = 1
					(c as StaticBody3D).collision_mask = 1
					(c as StaticBody3D).set_meta("surface", "wood")
	return inst

func _mesh_instances(n: Node) -> Array:
	var out: Array = []
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		out.append_array(_mesh_instances(c))
	return out

func _rail_visual(a: Vector3, b: Vector3, c: Color) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.06, 0.06, a.distance_to(b))
	mi.mesh = bm
	mi.material_override = mat(c, 0.30, 0.55)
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
		pm.material_override = mat(Color(0.22, 0.24, 0.28), 0.45, 0.65)
		pm.position = Vector3(p.x, p.y * 0.5, p.z)
		add_child(pm)

func _rails() -> void:
	var defs := [
		[Vector3(8.0, 0.55, 16.0), Vector3(8.0, 0.55, 4.0)],      # long flat rail, 12 m
		[Vector3(18.6, 1.55, 1.6), Vector3(18.6, 0.55, 5.6)],     # down rail beside the stairs
	]
	for d in defs:
		_rail_visual(d[0], d[1], Color(0.95, 0.82, 0.24))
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
	var coping_m: StandardMaterial3D = coastal_env.mat_steel if (coastal_env != null and coastal_env.mat_steel != null) else mat(Color(0.80, 0.82, 0.86), 0.25, 0.85)
	for d in defs:
		lips_local.append({"a": d[0], "b": d[1], "down": d[2]})
		var len: float = d[0].distance_to(d[1])
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.1, 0.1, len)
		mi.mesh = bm
		mi.material_override = coping_m
		add_child(mi)
		mi.transform = Transform3D(Basis.looking_at(d[1] - d[0], Vector3.UP), (d[0] + d[1]) * 0.5 + Vector3(0, 0.03, 0))
		if route:
			route.add(global_position + d[0], global_position + d[1], "lip", false)
			route.edges[-1]["down"] = d[2]
			_edges.append(route.edges[-1])

## Day-cycle sky, sun, and fog (no real-time GI; cheap Forward+ lighting).
func _setup_atmosphere() -> void:
	_sky_mat = ProceduralSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = _sky_mat
	_env = Environment.new()
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_env.ambient_light_sky_contribution = 0.65
	_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	_env.tonemap_exposure = 1.05
	_env.glow_enabled = true
	_env.glow_intensity = 0.35
	_env.glow_bloom = 0.15
	_env.fog_enabled = true
	_env.fog_density = 0.004
	_world_env = WorldEnvironment.new()
	_world_env.name = "SkateparkEnvironment"
	_world_env.environment = _env
	add_child(_world_env)

	_sun = DirectionalLight3D.new()
	_sun.name = "SkateparkSun"
	_sun.shadow_enabled = true
	_sun.shadow_blur = 1.5
	_sun.directional_shadow_max_distance = 75.0
	add_child(_sun)

## 6 perimeter skatepark floodlight towers casting warm pools at dusk (visual poles + SpotLight3D + cheap fill).
func _lights() -> void:
	var pole_m := mat(Color(0.18, 0.20, 0.24), 0.45, 0.72)
	var head_m := mat(Color(0.12, 0.13, 0.16), 0.40, 0.75)
	var tower_defs := [
		[Vector3(-22.8, 0, 15.0), Vector3(-10.0, 0, 9.0)],
		[Vector3(22.8, 0, 15.0), Vector3(8.0, 0, 9.0)],
		[Vector3(-22.8, 0, -4.0), Vector3(-10.0, -1.0, -8.0)],
		[Vector3(22.8, 0, -4.0), Vector3(13.0, 0.5, -8.0)],
		[Vector3(-22.8, 0, -18.5), Vector3(-11.0, 0.5, -13.0)],
		[Vector3(22.8, 0, -18.5), Vector3(11.0, 0.5, -13.0)],
	]
	for td in tower_defs:
		var base_p: Vector3 = td[0]
		var aim_p: Vector3 = td[1]
		var top_p := base_p + Vector3(0, 8.2, 0)
		# steel pole
		var pole := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.09
		cm.bottom_radius = 0.14
		cm.height = 8.2
		pole.mesh = cm
		pole.material_override = pole_m
		pole.position = base_p + Vector3(0, 4.1, 0)
		add_child(pole)
		# twin lamp housing crossbar
		var head := MeshInstance3D.new()
		var hbm := BoxMesh.new()
		hbm.size = Vector3(1.1, 0.28, 0.42)
		head.mesh = hbm
		head.material_override = head_m
		head.transform = Transform3D(Basis.looking_at(aim_p - top_p, Vector3.UP), top_p)
		add_child(head)
		# glowing lens face
		var lmat := StandardMaterial3D.new()
		lmat.albedo_color = Color(1.0, 0.92, 0.76)
		lmat.emission_enabled = true
		lmat.emission = Color(1.0, 0.80, 0.48)
		lmat.emission_energy_multiplier = 0.0
		_flood_lens_mats.append(lmat)
		var lens := MeshInstance3D.new()
		var lbm := BoxMesh.new()
		lbm.size = Vector3(0.92, 0.18, 0.06)
		lens.mesh = lbm
		lens.material_override = lmat
		lens.position = Vector3(0, -0.02, -0.22)
		head.add_child(lens)
		# warm spotlight pool (no shadows on spotlights to stay cheap)
		var sp := SpotLight3D.new()
		sp.light_color = Color(1.0, 0.78, 0.46)
		sp.light_energy = 0.0
		sp.spot_range = 34.0
		sp.spot_angle = 54.0
		sp.spot_attenuation = 1.15
		sp.shadow_enabled = false
		sp.transform = Transform3D(Basis.looking_at(aim_p - top_p, Vector3.UP), top_p + Vector3(0, -0.2, 0))
		add_child(sp)
		_flood_spots.append(sp)
		# local warm bounce fill around tower
		var fl := OmniLight3D.new()
		fl.light_color = Color(1.0, 0.82, 0.56)
		fl.light_energy = 0.0
		fl.omni_range = 18.0
		fl.position = base_p.lerp(aim_p, 0.42) + Vector3(0, 5.2, 0)
		add_child(fl)
		_flood_fills.append(fl)

## Switch skatepark atmosphere, coastal lamps & floodlights: "morning", "golden", or "dusk".
func set_day_phase(phase: String) -> void:
	if not DAY_PHASES.has(phase):
		phase = "morning"
	day_phase = phase
	if coastal_env != null:
		coastal_env.apply_phase(phase)
	if npc_cast != null:
		npc_cast.set_park_phase(phase)
	if audio_ctrl != null:
		audio_ctrl.set_day_phase(phase)
	var spot_e := 0.0
	var fill_e := 0.0
	var lens_e := 0.0
	if phase == "golden":
		spot_e = 3.5
		fill_e = 0.65
		lens_e = 1.8
	elif phase == "dusk":
		spot_e = 20.0
		fill_e = 2.6
		lens_e = 6.5
	for sp in _flood_spots:
		(sp as SpotLight3D).light_energy = spot_e
	for fl in _flood_fills:
		(fl as OmniLight3D).light_energy = fill_e
	for lm in _flood_lens_mats:
		(lm as StandardMaterial3D).emission_energy_multiplier = lens_e
	_update_phase_label()

func cycle_day_phase() -> void:
	var idx := DAY_PHASES.find(day_phase)
	set_day_phase(DAY_PHASES[(idx + 1) % DAY_PHASES.size()])

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_L:
			cycle_day_phase()
		elif event.keycode == KEY_M and audio_ctrl != null:
			audio_ctrl.toggle_music()
		elif event.keycode == KEY_U and player != null and is_instance_valid(player) and player.has_method("toggle_truck_preset"):
			player.toggle_truck_preset()
		elif event.keycode == KEY_Y and player != null and is_instance_valid(player) and player.has_method("cycle_trick_mold_preset"):
			player.cycle_trick_mold_preset()

func _update_phase_label() -> void:
	if phase_lab == null:
		return
	if day_phase == "morning":
		phase_lab.text = "MORNING  [L] Light"
		phase_lab.modulate = Color(0.76, 0.92, 1.0)
	elif day_phase == "golden":
		phase_lab.text = "GOLDEN HOUR  [L] Light"
		phase_lab.modulate = Color(1.0, 0.80, 0.44)
	else:
		phase_lab.text = "DUSK · LIGHTS ON  [L] Light"
		phase_lab.modulate = Color(1.0, 0.78, 0.52)

func _hud() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 5
	add_child(cl)
	hud_bg = ColorRect.new()
	hud_bg.color = Color(0.05, 0.07, 0.11, 0.62)
	hud_bg.position = Vector2(16, 86)
	hud_bg.size = Vector2(360, 108)
	cl.add_child(hud_bg)
	phase_lab = Label.new()
	phase_lab.position = Vector2(24, 90)
	phase_lab.add_theme_font_size_override("font_size", 14)
	phase_lab.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	phase_lab.add_theme_constant_override("outline_size", 4)
	cl.add_child(phase_lab)
	_update_phase_label()
	hud = Label.new()
	hud.position = Vector2(24, 110)
	hud.add_theme_font_size_override("font_size", 20)
	hud.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	hud.add_theme_constant_override("outline_size", 5)
	cl.add_child(hud)
	# Ollie charge bar (visible while holding Space to charge)
	charge_bg = ColorRect.new()
	charge_bg.color = Color(0, 0, 0, 0.55)
	charge_bg.position = Vector2(24, 200)
	charge_bg.size = Vector2(160, 8)
	charge_bg.visible = false
	cl.add_child(charge_bg)
	charge_fill = ColorRect.new()
	charge_fill.color = Color(0.35, 0.92, 1.0)
	charge_fill.size = Vector2(0, 8)
	charge_bg.add_child(charge_fill)
	# Grind / Manual / Lip balance bar with center sweet-spot tick
	bar_bg = ColorRect.new()
	bar_bg.color = Color(0, 0, 0, 0.62)
	bar_bg.position = Vector2(24, 232)
	bar_bg.size = Vector2(220, 14)
	cl.add_child(bar_bg)
	var tick := ColorRect.new()
	tick.color = Color(1, 1, 1, 0.45)
	tick.position = Vector2(109, 0)
	tick.size = Vector2(2, 14)
	bar_bg.add_child(tick)
	bar_lab = Label.new()
	bar_lab.position = Vector2(0, -22)
	bar_lab.add_theme_font_size_override("font_size", 14)
	bar_lab.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	bar_lab.add_theme_constant_override("outline_size", 4)
	bar_bg.add_child(bar_lab)
	bar_fill = ColorRect.new()
	bar_fill.color = Color(0.4, 1.0, 0.5)
	bar_fill.size = Vector2(10, 14)
	bar_bg.add_child(bar_fill)

func _physics_process(delta: float) -> void:
	if npc_cast != null:
		npc_cast.advance_clock(delta)
	if audio_ctrl != null and player != null and is_instance_valid(player):
		var spd_a: float = float(player.speed) if "speed" in player else 0.0
		var air_a: bool = bool(player._airborne) if "_airborne" in player else false
		var gr_a: bool = (not player.grinding.is_empty()) if "grinding" in player else ((not player.grind.is_empty()) if "grind" in player else false)
		var stone_g: bool = gr_a and ("grinding" in player) and str(player.grinding.get("kind", "")) == "ledge"
		var on_wood_a: bool = ("surface" in player) and str(player.surface) == "wood"
		audio_ctrl.update_motion(spd_a, not air_a, gr_a, on_wood_a, stone_g, delta)
	if blend_bridge != null and blend_bridge.loaded and player != null and is_instance_valid(player):
		var want := "idle"
		if "bail_t" in player and float(player.bail_t) > 0.0:
			want = "bail_fall" if float(player.bail_t) > 0.7 else "getup_recover"
		elif "_airborne" in player and bool(player._airborne):
			want = "air_grab"
		elif "speed" in player and float(player.speed) > 1.2:
			want = "cruise"
		blend_bridge.request_state(want)
		last_blend_pose = blend_bridge.advance(delta)

func _process(_d: float) -> void:
	if not player or not is_instance_valid(player) or hud == null:
		return
	var cur_combo: int = int(player.combo_pts) * maxi(player.combo_names.size(), 1)
	if cur_combo > best_combo:
		best_combo = cur_combo
	var preset_tag: String = str(player.get_truck_preset()).to_upper() if player.has_method("get_truck_preset") else "STIFF"
	var style_tag: String = str(player.get_trick_mold_preset()).to_upper() if player.has_method("get_trick_mold_preset") else "CLEAN"
	var lines := "SCORE %d   ·   %.1f m/s   ·   TRUCKS: %s [U]   ·   STYLE: %s [Y]" % [player.score_total, player.speed, preset_tag, style_tag]
	if best_combo > 0:
		lines += "   ·   BEST %d" % best_combo
	if not player.combo_names.is_empty():
		lines += "\n" + " + ".join(player.combo_names) + "  x%d  (%d)" % [maxi(player.combo_names.size(), 1), cur_combo]
	elif player.trick_timer > 0.0:
		lines += "\n" + player.trick_text
	if npc_cast != null and npc_cast.last_bark != "":
		lines += "\n" + npc_cast.last_bark
	hud.text = lines
	# ollie charge feedback
	var ch_on: bool = ("_charging" in player) and bool(player._charging)
	charge_bg.visible = ch_on
	if ch_on:
		var frac: float = clampf(float(player._charge) / 0.4, 0.0, 1.0)
		charge_fill.size.x = charge_bg.size.x * frac
		charge_fill.color = Color(0.35, 0.92, 1.0).lerp(Color(1.0, 0.85, 0.25), frac)
	# grind / manual / lip balance bar
	var ab: Array = player.active_balance()
	var on: bool = not ab.is_empty()
	bar_bg.visible = on
	if on:
		var b: float = clampf(float(ab[1]), -1.0, 1.0)
		bar_lab.text = str(ab[0]).to_upper() + " BALANCE"
		bar_fill.position.x = (b * 0.5 + 0.5) * (bar_bg.size.x - 10.0)
		bar_fill.color = Color(0.32, 0.96, 0.55).lerp(Color(1.0, 0.28, 0.22), absf(b))
