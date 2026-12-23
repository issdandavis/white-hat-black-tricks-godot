class_name Outskirts
extends Node
## v9: Cedar Ridge Outskirts, the countryside east of Harbor End (after KCD-style research:
## dense rather than huge, roads + signposts + landmarks instead of quest markers, a day you can feel).
## Dirt-road loop with signposts at every crossroads, a windmill, a pond, a cairn, a waystone and a
## lookout; instanced forests (count + shadows follow F2 quality); grazing deer that bolt when you
## get close; a bird flock; travellers who walk their own loop by day (they never follow Jules);
## lanterns, fireflies and morning mist by time of day.

const GROUND := Rect2(190, -340, 280, 410)       # x, z, width, depth (collidable)
const NODES := {
	"gate": Vector2(156, 4.5), "cross": Vector2(235, 4.5), "waystone": Vector2(320, -35),
	"mill": Vector2(400, -140), "pond": Vector2(330, -235), "cairn": Vector2(240, -285),
	"lookout": Vector2(215, -165), "hilltrail": Vector2(197, -250),
}
const EDGES := [["gate", "cross"], ["cross", "waystone"], ["waystone", "mill"], ["mill", "pond"], ["pond", "cairn"],
	["cairn", "hilltrail"], ["hilltrail", "lookout"], ["lookout", "cross"]]
const NAMES := {"gate": "HARBOR END", "cross": "CROSSROADS", "waystone": "HERMES' WAYSTONE", "mill": "WINDY KNOLL MILL",
	"pond": "FOXGLOVE POND", "cairn": "CAIRN WOOD", "lookout": "LOOKOUT BENCH", "hilltrail": "COLLEGE HILL (trail up)"}
const SIGNPOSTS := ["cross", "waystone", "pond", "cairn", "lookout", "hilltrail"]
const ROAD_W := 4.0
const TREES_MAX := 1500
const QUALITY_SHARE := {"low": 0.35, "medium": 0.65, "high": 1.0}
const TRAVELLER_LINES := [
	"Mind the windmill. It's friendly, but it's a windmill.",
	"Lovely day for a walk. Lovely day for most things, honestly.",
	"If you see a deer, act natural. They can smell a lecture.",
	"Hermes walks this road, they say. Never stops for tea. Rude.",
	"The cairn? Somebody stacks it back up every morning. Not me. Probably not me.",
]

var main: Node
var root: Node3D
var adj := {}
var chunks: Array = []          # [Node3D, center Vector3]
var multimeshes: Array = []     # MultiMeshInstance3D (trees/bushes), scaled by quality
var tree_points: Array = []     # Vector3 trunk bases (tests / collision)
var signposts: Array = []       # Node3D
var lanterns: Array[OmniLight3D] = []
var lamp_meshes: Array = []
var fireflies: CPUParticles3D
var mists: Array = []
var deer: Array = []            # dicts: node, state, t, vel, home, head
var birds: Node3D
var _bird_c := Vector3(330, 26, -130)
var travellers: Array = []      # dicts: m, path, i, speed, said_t, home
var _quality := ""
var _vis_t := 0.0
var _rng := RandomNumberGenerator.new()
var log_events: Array = []
var disabled := false
var _foliage_mat: StandardMaterial3D
var _foliage_near_mat: StandardMaterial3D   # PIXEL_DITHER only on chunks the camera could brush
const FOREST_CHUNK := 100.0
const NEAR_FADE_R := 8.0     # metres: dither only if the camera is this close to a chunk
var bush_mesh_ref: Mesh
## v9 perf (after Codet's high-tier bench): per-chunk LOD. Near chunks get the tier's full share,
## far chunks half; tree shadows only within SHADOW_R of the camera; bushes stop at 130 m.
const SHADOW_R := {"low": 0.0, "medium": 110.0, "high": 130.0}
const LOD_NEAR := 150.0
const VIS_R := {"low": 230.0, "medium": 300.0, "high": 320.0}

func setup(m: Node) -> Outskirts:
	main = m
	disabled = "--no-outskirts" in OS.get_cmdline_user_args()
	if disabled:
		return self
	_rng.seed = 1403
	for k in NODES:
		adj[k] = []
	for e in EDGES:
		adj[e[0]].append(e[1])
		adj[e[1]].append(e[0])
	root = Node3D.new()
	root.name = "Outskirts"
	main.add_child(root)
	_ground()
	_roads()
	_hill_trail()
	_landmarks()
	_signposts()
	_forest()
	_fields()
	_wildlife()
	_travellers()
	_time_of_day_bits()
	if PbrLib.enabled():
		CountrysideDress.dress(self, main.clock.quality)    # looks pass §6: grass clumps + rocks (own RNG)
	apply_quality(main.clock.quality)
	return self

func _gp(v: Vector2, y := 0.0) -> Vector3:
	return Vector3(v.x, y, v.y)

static func seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
	return p.distance_to(a + ab * t)

func road_dist(p: Vector2) -> float:
	var d := 1e9
	for e in EDGES:
		d = minf(d, seg_dist(p, NODES[e[0]], NODES[e[1]]))
	return d

# ------------------------------------------------------------------ ground, roads, edges
func _ground() -> void:
	var w: WorldBuilder = main.world
	var c := GROUND.position + GROUND.size * 0.5
	var gb := w.box(root, Vector3(GROUND.size.x, 1.0, GROUND.size.y), Vector3(c.x, -0.5, c.y), Color(0.42, 0.68, 0.36), true)
	if PbrLib.enabled():     # looks pass §6: CC0 grass + soft dirt roads in one ground shader
		InteriorDress._skin(gb, CountrysideDress.ground_material(self))
	# meadow patches (colour breakup, KCD-style "not one flat green")
	for k in 26:
		var p := Vector2(_rng.randf_range(GROUND.position.x + 10, GROUND.end.x - 10), _rng.randf_range(GROUND.position.y + 10, GROUND.end.y - 10))
		var s := _rng.randf_range(14, 40)
		var col: Color = [Color(0.5, 0.72, 0.38), Color(0.38, 0.6, 0.32), Color(0.58, 0.7, 0.36), Color(0.46, 0.64, 0.42)][k % 4]
		var pm := w.box(root, Vector3(s, 0.02, s * _rng.randf_range(0.5, 1.0)), Vector3(p.x, 0.005 + k * 0.0004, p.y), col, false)
		pm.rotation.y = _rng.randf() * PI
		pm.visible = not PbrLib.enabled()     # looks pass: the ground shader's 35 m noise replaces the patch boxes
	# edges: invisible walls so nobody wanders off the world (the hedge of Absolutely Not)
	var walls := StaticBody3D.new()
	root.add_child(walls)
	for r in [[Vector3(GROUND.end.x, 2, c.y), Vector3(1, 4, GROUND.size.y)], [Vector3(c.x, 2, GROUND.position.y), Vector3(GROUND.size.x, 4, 1)],
			[Vector3(c.x, 2, GROUND.end.y), Vector3(GROUND.size.x, 4, 1)], [Vector3(GROUND.position.x, 2, -320.5), Vector3(1, 4, 39)]]:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = r[1]
		cs.shape = bs
		cs.position = r[0]
		walls.add_child(cs)
	# hedge rows along the far edges so the walls read as something
	for k in 40:
		var t := float(k) / 39.0
		w.box(root, Vector3(7.5, 1.6, 1.4), Vector3(lerpf(GROUND.position.x, GROUND.end.x, t), 0.8, GROUND.position.y + 1.5), Color(0.2, 0.42, 0.22), false)
		w.box(root, Vector3(1.4, 1.6, 10.8), Vector3(GROUND.end.x - 1.5, 0.8, lerpf(GROUND.position.y, GROUND.end.y, t)), Color(0.2, 0.42, 0.22), false)

func _roads() -> void:
	var w: WorldBuilder = main.world
	for e in EDGES:
		var a: Vector2 = NODES[e[0]]
		var b: Vector2 = NODES[e[1]]
		if e[0] == "cairn" and e[1] == "hilltrail":
			pass
		var mid := (a + b) * 0.5
		var len := a.distance_to(b)
		var rd := w.box(root, Vector3(ROAD_W, 0.03, len + ROAD_W * 0.5), Vector3(mid.x, 0.02, mid.y), Color(0.62, 0.5, 0.36), false)
		rd.rotation.y = atan2(b.x - a.x, b.y - a.y)
		rd.visible = not PbrLib.enabled()     # looks pass: roads are drawn by the ground shader (soft edges)
		# wheel ruts + grassy crown, so it reads as a country road
		var crown := w.box(root, Vector3(0.6, 0.03, len), Vector3(mid.x, 0.035, mid.y), Color(0.5, 0.58, 0.34), false)
		crown.rotation.y = rd.rotation.y
		crown.visible = rd.visible
	for k in NODES:
		var p: Vector2 = NODES[k]
		w.cyl(root, ROAD_W * 0.8, 0.03, Vector3(p.x, 0.021, p.y), Color(0.62, 0.5, 0.36)).visible = not PbrLib.enabled()

## A path from the east edge of College Hill (y 6) down to the countryside, so campus has a back door.
func _hill_trail() -> void:
	var w: WorldBuilder = main.world
	var a := Vector3(165.0, 6.0, -250.0)
	var b := Vector3(NODES["hilltrail"].x, 0.0, NODES["hilltrail"].y)
	var mid := (a + b) * 0.5
	var run := Vector2(b.x - a.x, b.z - a.z).length()
	var ang := atan2(a.y - b.y, run)
	var ramp := w.box(root, Vector3(run / cos(ang), 0.4, 5.0), mid + Vector3(0, -0.2, 0), Color(0.62, 0.5, 0.36), true)
	ramp.rotation = Vector3(0, 0, -ang)
	w.box(root, Vector3(6, 0.4, 7), Vector3(162, 5.8, -250), Color(0.62, 0.5, 0.36), true)
	# rail posts
	for k in 6:
		var t := float(k) / 5.0
		var p := a.lerp(b, t)
		w.box(root, Vector3(0.15, 1.0, 0.15), p + Vector3(0, 0.5, 2.7), Color(0.4, 0.28, 0.18), false)
		w.box(root, Vector3(0.15, 1.0, 0.15), p + Vector3(0, 0.5, -2.7), Color(0.4, 0.28, 0.18), false)

# ------------------------------------------------------------------ landmarks (visible from far: wayfinding without markers)
func _landmarks() -> void:
	var w: WorldBuilder = main.world
	# windmill on the knoll
	var mp := Vector3(414, 0, -150)
	var knoll := w.cyl(root, 11.0, 2.0, mp + Vector3(0, -0.4, 0), Color(0.45, 0.66, 0.36), true)
	knoll.scale = Vector3(1, 1, 1)
	w.cyl(root, 2.6, 9.0, mp + Vector3(0, 5.0, 0), Color(0.93, 0.88, 0.78), true)
	var cap := w.cyl(root, 3.0, 2.2, mp + Vector3(0, 10.4, 0), Color(0.55, 0.25, 0.2), false)
	cap.scale = Vector3(1, 1, 1)
	w.box(root, Vector3(1.4, 2.2, 0.2), mp + Vector3(0, 1.6, 2.6), Color(0.35, 0.22, 0.15), false)
	var hub := Node3D.new()
	hub.position = mp + Vector3(0, 9.2, 3.0)
	root.add_child(hub)
	for k in 4:
		var arm := Node3D.new()
		arm.rotation.z = k * PI / 2
		hub.add_child(arm)
		w.box(arm, Vector3(0.35, 7.5, 0.12), Vector3(0, 3.9, 0), Color(0.45, 0.3, 0.2), false)
		w.box(arm, Vector3(1.5, 6.0, 0.05), Vector3(0.9, 4.3, 0.05), Color(0.95, 0.93, 0.85), false)
	hub.set_meta("speed", 0.6)
	main.world.spinners.append(hub)
	w.make_sign(root, "WINDY KNOLL MILL", mp + Vector3(0, 13.5, 0), Color(1.0, 0.92, 0.7), 64, 0.0).visibility_range_end = 400.0
	# Foxglove Pond
	var pp := Vector3(350, 0, -238)
	var water := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 11.0
	cm.bottom_radius = 11.0
	cm.height = 0.05
	cm.radial_segments = 24
	water.mesh = cm
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.22, 0.45, 0.55)
	wm.roughness = 0.08
	wm.metallic = 0.3
	water.material_override = wm
	water.position = pp + Vector3(0, 0.05, 0)
	water.scale = Vector3(1.0, 1, 0.7)
	root.add_child(water)
	for k in 22:
		var a := k * TAU / 22.0
		var rp := pp + Vector3(cos(a) * 11.2, 0, sin(a) * 7.8)
		if k % 3 == 0:
			w.box(root, Vector3(0.9, 0.5, 0.7), rp + Vector3(0, 0.25, 0), Color(0.55, 0.55, 0.58), false)
		else:
			for r in 3:
				w.cyl(root, 0.04, _rng.randf_range(0.9, 1.6), rp + Vector3(_rng.randf_range(-0.4, 0.4), 0.6, _rng.randf_range(-0.4, 0.4)), Color(0.4, 0.55, 0.25))
	w.make_sign(root, "FOXGLOVE POND\n(no swimming: the frogs have a union)", pp + Vector3(-12, 1.6, 6), Color(0.85, 1.0, 0.9), 22, 0.6).visibility_range_end = 40.0
	# Hermes' waystone
	var hp := _gp(NODES["waystone"]) + Vector3(5, 0, -5)
	w.box(root, Vector3(1.0, 2.6, 0.7), hp + Vector3(0, 1.3, 0), Color(0.7, 0.7, 0.72), true)
	w.box(root, Vector3(1.2, 0.3, 0.9), hp + Vector3(0, 0.15, 0), Color(0.6, 0.6, 0.62), false)
	w.box(root, Vector3(0.5, 0.14, 0.04), hp + Vector3(-0.15, 2.0, 0.37), Color(1.0, 0.85, 0.4), false, 0.8)   # winged sandal, more or less
	w.box(root, Vector3(0.3, 0.1, 0.04), hp + Vector3(0.25, 2.12, 0.37), Color(1.0, 0.85, 0.4), false, 0.8)
	w.make_sign(root, "HERMES' WAYSTONE\n'I was here. I did not stop.'", hp + Vector3(0, 3.1, 0.4), Color(1.0, 0.9, 0.6), 22, 0.0).visibility_range_end = 45.0
	# the cairn (off the path: KCD players read stacked stones as "look here")
	var cp := _gp(NODES["cairn"]) + Vector3(16, 0, -14)
	for k in 6:
		var s := 1.3 - k * 0.18
		var st := w.box(root, Vector3(s, 0.32, s * 0.85), cp + Vector3(_rng.randf_range(-0.05, 0.05), 0.16 + k * 0.3, 0), Color(0.6, 0.6, 0.6).lerp(Color(0.45, 0.47, 0.5), k / 6.0), k == 0)
		st.rotation.y = _rng.randf() * PI
	var hexs := w.cyl(root, 0.45, 0.12, cp + Vector3(1.6, 0.3, 0.6), Color(0.85, 0.75, 1.0), false, 0.9)
	hexs.rotation.x = 0.4
	w.make_sign(root, "KO · AV · RU · CA · UM · DR", cp + Vector3(1.6, 0.75, 0.75), Color(0.8, 0.7, 1.0), 12, 0.0).visibility_range_end = 9.0
	w.make_sign(root, "a cairn. someone wants you to look closer.", cp + Vector3(0, 2.5, 0), Color(1, 1, 1), 14, 0.0).visibility_range_end = 14.0
	# lookout bench facing the campus cliff
	var lp := _gp(NODES["lookout"]) + Vector3(-6, 0, 0)
	w.box(root, Vector3(0.6, 0.45, 2.2), lp + Vector3(0, 0.45, 0), Color(0.5, 0.33, 0.2), true)
	w.box(root, Vector3(0.12, 0.6, 2.2), lp + Vector3(0.3, 0.9, 0), Color(0.5, 0.33, 0.2), false)
	w.make_sign(root, "LOOKOUT BENCH\nbest view of Harbor State (and its parking deck)", lp + Vector3(0.4, 1.8, 0), Color(1.0, 0.95, 0.8), 18, -PI / 2).visibility_range_end = 35.0
	# a scarecrow knight by the fields
	var sk := _gp(NODES["waystone"]) + Vector3(-30, 0, -22)
	w.box(root, Vector3(0.12, 2.4, 0.12), sk + Vector3(0, 1.2, 0), Color(0.45, 0.3, 0.2), false)
	w.box(root, Vector3(1.8, 0.12, 0.12), sk + Vector3(0, 1.9, 0), Color(0.45, 0.3, 0.2), false)
	w.box(root, Vector3(0.7, 0.8, 0.35), sk + Vector3(0, 1.6, 0), Color(0.7, 0.7, 0.75), false)
	w.box(root, Vector3(0.45, 0.45, 0.45), sk + Vector3(0, 2.3, 0), Color(0.75, 0.75, 0.8), false)
	w.box(root, Vector3(0.12, 0.5, 0.06), sk + Vector3(0, 2.75, 0), Color(0.85, 0.2, 0.2), false)
	w.make_sign(root, "SIR STRAWSALOT\ndefender of turnips", sk + Vector3(0, 3.3, 0), Color(1.0, 0.85, 0.5), 18, 0.0).visibility_range_end = 40.0

# ------------------------------------------------------------------ signposts (distances by road)
func path_len(a: String, b: String) -> float:
	var dist := {a: 0.0}
	var q := [a]
	while not q.is_empty():
		q.sort_custom(func(x, y): return dist[x] < dist[y])
		var c: String = q.pop_front()
		if c == b:
			return dist[c]
		for n in adj[c]:
			var nd: float = dist[c] + (NODES[c] as Vector2).distance_to(NODES[n])
			if not dist.has(n) or nd < dist[n]:
				dist[n] = nd
				q.append(n)
	return -1.0

func _signposts() -> void:
	var w: WorldBuilder = main.world
	for k in SIGNPOSTS:
		var c: Vector2 = NODES[k]
		var base := Vector3(c.x + 3.4, 0, c.y + 3.4)
		var post := Node3D.new()
		post.name = "Signpost_" + k
		post.position = base
		root.add_child(post)
		signposts.append(post)
		w.box(post, Vector3(0.18, 3.0, 0.18), Vector3(0, 1.5, 0), Color(0.45, 0.3, 0.2), true)
		w.make_sign(post, NAMES[k], Vector3(0, 3.35, 0), Color(1.0, 0.95, 0.8), 18, 0.0).visibility_range_end = 40.0
		var y := 2.6
		for n in adj[k]:
			var to: Vector2 = (NODES[n] as Vector2) - c
			var arm := Node3D.new()
			arm.position = Vector3(0, y, 0)
			arm.rotation.y = atan2(-to.y, to.x)
			post.add_child(arm)
			w.box(arm, Vector3(1.9, 0.32, 0.06), Vector3(1.0, 0, 0), Color(0.78, 0.62, 0.42), false)
			w.box(arm, Vector3(0.3, 0.22, 0.06), Vector3(2.05, 0, 0), Color(0.78, 0.62, 0.42), false)
			var dm := int(round(path_len(k, n) / 10.0) * 10)
			var txt := "%s  %d m" % [NAMES[n].split(" (")[0], dm]
			var a := w.make_sign(arm, txt, Vector3(1.0, 0, 0.04), Color(0.2, 0.12, 0.06), 11, 0.0)
			a.outline_size = 0
			a.visibility_range_end = 22.0
			var b := w.make_sign(arm, txt, Vector3(1.0, 0, -0.04), Color(0.2, 0.12, 0.06), 11, PI)
			b.outline_size = 0
			b.visibility_range_end = 22.0
			y -= 0.42
		# lantern
		w.box(post, Vector3(0.1, 0.1, 0.6), Vector3(0, 2.9, 0.3), Color(0.25, 0.2, 0.15), false)
		var lamp: Node3D = w.box(post, Vector3(0.22, 0.3, 0.22), Vector3(0, 2.7, 0.6), Color(1.0, 0.8, 0.45), false, 0.0)
		lamp_meshes.append(lamp)
		var l := OmniLight3D.new()
		l.position = base + Vector3(0, 2.7, 0.6)
		l.omni_range = 9.0
		l.light_color = Color(1.0, 0.75, 0.45)
		l.light_energy = 0.0
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 70.0
		l.distance_fade_length = 20.0
		root.add_child(l)
		lanterns.append(l)

# ------------------------------------------------------------------ forest (MultiMesh, chunked, quality-scaled)
func _forest() -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 77
	noise.frequency = 0.012
	var keep_out := []
	for k in NODES:
		keep_out.append([NODES[k], 9.0])
	keep_out.append([Vector2(414, -150), 14.0])      # mill
	keep_out.append([Vector2(350, -238), 14.0])      # pond
	keep_out.append([Vector2(256, -299), 4.0])       # cairn
	keep_out.append([Vector2(262, -45), 26.0])       # fields
	keep_out.append([Vector2(370, -190), 18.0])      # deer meadow
	var pts: Array = []
	var tries := 0
	while pts.size() < TREES_MAX and tries < TREES_MAX * 12:
		tries += 1
		var p := Vector2(_rng.randf_range(GROUND.position.x + 3, GROUND.end.x - 4), _rng.randf_range(GROUND.position.y + 4, GROUND.end.y - 3))
		var n := noise.get_noise_2d(p.x, p.y)
		# forests where the noise is high; scattered trees elsewhere
		if n < 0.05 and _rng.randf() > 0.08:
			continue
		if road_dist(p) < ROAD_W * 0.5 + 2.5:
			continue
		var bad := false
		for ko in keep_out:
			if p.distance_to(ko[0]) < ko[1]:
				bad = true
				break
		if bad:
			continue
		# looks pass §6: real tree heights, 42% 6-8 m, 33% 8-11 m, 25% 11-14 m (lerp(6, 14, r^1.6)); same RNG draws as before
		pts.append([p, _rng.randf() < 0.6, lerpf(6.0, 14.0, pow(_rng.randf(), 1.6)) / 7.3])
	# shuffle so visible_instance_count cuts evenly across the forest
	for i in range(pts.size() - 1, 0, -1):
		var j := _rng.randi_range(0, i)
		var tmp = pts[i]
		pts[i] = pts[j]
		pts[j] = tmp
	var body := StaticBody3D.new()
	body.name = "TreeTrunks"
	root.add_child(body)
	var size := FOREST_CHUNK
	var buckets := {}
	for t in pts:
		var key := Vector2i(int(floor((t[0].x - GROUND.position.x) / size)), int(floor((t[0].y - GROUND.position.y) / size)))
		if not buckets.has(key):
			buckets[key] = []
		buckets[key].append(t)
		tree_points.append(_gp(t[0]))
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = 0.35 * float(t[2])
		sh.height = 3.0
		cs.shape = sh
		cs.position = _gp(t[0], 1.5)
		body.add_child(cs)
	var trunk_m := _mesh_cyl(0.16, 0.26, 2.4, 6)
	var pine_m := _mesh_cone(1.7, 4.2, 7)
	var pine2_m := _mesh_cone(1.2, 3.0, 7)
	var round_m := _mesh_sphere(1.9, 7, 5)
	var bush_m := _mesh_sphere(0.9, 6, 4)
	for key in buckets:
		var arr: Array = buckets[key]
		var ch := Node3D.new()
		var cc := Vector3(GROUND.position.x + (key.x + 0.5) * size, 0, GROUND.position.y + (key.y + 0.5) * size)
		ch.name = "ForestChunk_%d_%d" % [key.x, key.y]
		root.add_child(ch)
		ch.set_meta("center", cc)
		chunks.append([ch, cc])
		var pines := arr.filter(func(t): return t[1])
		var rounds := arr.filter(func(t): return not t[1])
		_mm(ch, trunk_m, arr, func(t): return Transform3D(Basis.from_scale(Vector3.ONE * t[2]), _gp(t[0], 1.2 * t[2])), Color(0.42, 0.3, 0.2), false)
		_mm(ch, pine_m, pines, func(t): return Transform3D(Basis.from_scale(Vector3.ONE * t[2]), _gp(t[0], 3.8 * t[2])), Color(0.16, 0.38, 0.22), true)
		_mm(ch, pine2_m, pines, func(t): return Transform3D(Basis.from_scale(Vector3.ONE * t[2]), _gp(t[0], 5.8 * t[2])), Color(0.2, 0.45, 0.26), true)
		_mm(ch, round_m, rounds, func(t): return Transform3D(Basis.from_scale(Vector3(1, 0.9, 1) * t[2]), _gp(t[0], 3.9 * t[2])), Color(0.3, 0.55, 0.26), true)
		var bushes := []
		for t in arr:
			if _rng.randf() < 0.35:
				bushes.append([t[0] + Vector2(_rng.randf_range(-2.5, 2.5), _rng.randf_range(-2.5, 2.5)), false, _rng.randf_range(0.6, 1.3)])
		bush_mesh_ref = bush_m
		_mm(ch, bush_m, bushes, func(t): return Transform3D(Basis.from_scale(Vector3(1, 0.7, 1) * t[2]), _gp(t[0], 0.45 * t[2])), Color(0.26, 0.5, 0.24), false)

func _ensure_foliage_mats() -> void:
	if _foliage_mat != null:
		return
	_foliage_mat = StandardMaterial3D.new()
	_foliage_mat.vertex_color_use_as_albedo = true
	_foliage_mat.albedo_color = Color(1, 1, 1)
	_foliage_mat.roughness = 0.9
	_foliage_near_mat = _foliage_mat.duplicate()
	# v10: trees the camera brushes past dither out instead of filling the frame (v9b dusk clip)
	_foliage_near_mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	_foliage_near_mat.distance_fade_min_distance = 0.8
	_foliage_near_mat.distance_fade_max_distance = 3.2

func _mm(parent: Node3D, mesh: Mesh, items: Array, xf: Callable, base: Color, shadow: bool) -> void:
	if items.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = items.size()
	for i in items.size():
		mm.set_instance_transform(i, xf.call(items[i]))
		var v := _rng.randf_range(-0.07, 0.07)
		mm.set_instance_color(i, Color(base.r + v, base.g + v * 1.4, base.b + v * 0.6))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	_ensure_foliage_mats()
	mi.material_override = _foliage_mat          # cheap default; _lod swaps in the near-fade mat
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED   # v9 perf: keep 1,500 trees out of SDFGI voxelization
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("full", items.size())
	mi.set_meta("shadow", shadow)
	mi.set_meta("small", mesh == bush_mesh_ref)
	mi.visibility_range_end = 340.0
	mi.visibility_range_end_margin = 20.0
	mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	parent.add_child(mi)
	multimeshes.append(mi)

func _mesh_cyl(top: float, bottom: float, h: float, seg: int) -> Mesh:
	var m := CylinderMesh.new()
	m.top_radius = top
	m.bottom_radius = bottom
	m.height = h
	m.radial_segments = seg
	m.rings = 1
	return m

func _mesh_cone(r: float, h: float, seg: int) -> Mesh:
	return _mesh_cyl(0.0, r, h, seg)

func _mesh_sphere(r: float, seg: int, rings: int) -> Mesh:
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 2.0
	m.radial_segments = seg
	m.rings = rings
	return m

## F2 quality: how many trees/bushes draw, whether canopies cast shadows, how far they draw.
func apply_quality(q: String) -> void:
	_quality = q
	CountrysideDress.apply_quality(q)
	for mi in multimeshes:
		mi.visibility_range_end = 130.0 if mi.get_meta("small") else {"low": 180.0, "medium": 260.0, "high": 300.0}.get(q, 300.0)
	_lod(_last_cam, true)

var _last_cam := Vector3(330, 2, -130)

## Per-chunk LOD + shadow distance (runs every 0.5 s from tick, and on a quality change).
func _lod(cam_pos: Vector3, force := false) -> void:
	_last_cam = cam_pos
	var share: float = QUALITY_SHARE.get(_quality, 1.0)
	var sr: float = SHADOW_R.get(_quality, 0.0)
	for mi in multimeshes:
		var ch := mi.get_parent() as Node3D
		var c: Vector3 = ch.get_meta("center", Vector3.ZERO)
		var d := Vector2(cam_pos.x - c.x, cam_pos.z - c.z).length()
		var full: int = mi.get_meta("full")
		var k := share * (1.0 if d < LOD_NEAR else 0.5)
		var want := maxi(1, int(full * k))
		if force or mi.multimesh.visible_instance_count != want:
			mi.multimesh.visible_instance_count = want
		var sh: bool = mi.get_meta("shadow") and d < sr
		var mode := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sh else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mi.cast_shadow != mode:
			mi.cast_shadow = mode
		# PIXEL_DITHER on every tree was a Lavapipe tax (v10 idle bench: medium quad 140→239 ms).
		# Keep the pine fix only on chunks the camera could actually fly through.
		_ensure_foliage_mats()
		var half := FOREST_CHUNK * 0.5
		var closest := Vector3(clampf(cam_pos.x, c.x - half, c.x + half), clampf(cam_pos.y, 0.0, 12.0), clampf(cam_pos.z, c.z - half, c.z + half))
		var want_mat := _foliage_near_mat if cam_pos.distance_to(closest) < NEAR_FADE_R else _foliage_mat
		if mi.material_override != want_mat:
			mi.material_override = want_mat

# ------------------------------------------------------------------ fields
func _fields() -> void:
	var w: WorldBuilder = main.world
	var fc := Vector2(262, -45)
	for row in 14:
		var col := Color(0.62, 0.6, 0.3) if row % 2 == 0 else Color(0.45, 0.58, 0.28)
		var r := w.box(root, Vector3(34, 0.25, 1.6), Vector3(fc.x, 0.12, fc.y - 11 + row * 1.6), col, false)
		r.rotation.y = 0.12
	for k in 5:
		var hb := w.cyl(root, 0.7, 1.2, Vector3(fc.x - 12 + k * 6, 0.7, fc.y + 14), Color(0.85, 0.72, 0.35), false)
		hb.rotation.z = PI / 2
	# fence along the road side
	for k in 18:
		var x := fc.x - 18 + k * 2.1
		w.box(root, Vector3(0.12, 1.0, 0.12), Vector3(x, 0.5, fc.y + 17), Color(0.5, 0.36, 0.22), false)
	w.box(root, Vector3(38, 0.08, 0.06), Vector3(fc.x, 0.75, fc.y + 17), Color(0.55, 0.4, 0.25), false)
	w.box(root, Vector3(38, 0.08, 0.06), Vector3(fc.x, 0.4, fc.y + 17), Color(0.55, 0.4, 0.25), false)

# ------------------------------------------------------------------ wildlife
func _wildlife() -> void:
	var w: WorldBuilder = main.world
	var home := Vector3(370, 0, -190)
	for k in 6:
		var d := Node3D.new()
		d.position = home + Vector3(_rng.randf_range(-10, 10), 0, _rng.randf_range(-8, 8))
		root.add_child(d)
		var c := Color(0.62, 0.42, 0.26)
		w.box(d, Vector3(0.5, 0.55, 1.2), Vector3(0, 1.0, 0), c, false)
		for lx in [-0.17, 0.17]:
			for lz in [-0.45, 0.45]:
				w.box(d, Vector3(0.1, 0.75, 0.1), Vector3(lx, 0.38, lz), c.darkened(0.25), false)
		var head := Node3D.new()
		head.position = Vector3(0, 1.25, -0.6)
		d.add_child(head)
		w.box(head, Vector3(0.16, 0.6, 0.18), Vector3(0, 0.25, -0.05), c, false)
		w.box(head, Vector3(0.24, 0.24, 0.4), Vector3(0, 0.55, -0.2), c.lightened(0.05), false)
		w.box(head, Vector3(0.08, 0.08, 0.04), Vector3(0, 0.55, -0.42), Color(0.1, 0.08, 0.06), false)
		w.box(d, Vector3(0.12, 0.12, 0.06), Vector3(0, 1.15, 0.62), Color(0.95, 0.95, 0.92), false)   # white tail
		if k == 0:
			for ax in [-0.12, 0.12]:
				w.box(head, Vector3(0.04, 0.4, 0.04), Vector3(ax, 0.85, -0.12), Color(0.85, 0.78, 0.6), false)
		deer.append({"node": d, "state": "graze", "t": _rng.randf_range(1, 4), "vel": Vector3.ZERO, "home": home, "head": head})
	birds = Node3D.new()
	root.add_child(birds)
	for k in 8:
		var b := Node3D.new()
		b.position = Vector3(cos(k) * 6, sin(k * 1.7) * 2, sin(k) * 6)
		birds.add_child(b)
		var wl := w.box(b, Vector3(0.7, 0.05, 0.2), Vector3(-0.3, 0, 0), Color(0.12, 0.12, 0.15), false)
		wl.rotation.z = 0.3
		var wr := w.box(b, Vector3(0.7, 0.05, 0.2), Vector3(0.3, 0, 0), Color(0.12, 0.12, 0.15), false)
		wr.rotation.z = -0.3

# ------------------------------------------------------------------ travellers on the road (their own loop, never Jules)
const LOOP := ["gate", "cross", "waystone", "mill", "pond", "cairn", "hilltrail", "lookout", "cross", "gate"]
const T_LOOKS := [
	[Color(0.55, 0.3, 0.25), "short", Color(0.85, 0.66, 0.52), Color(0.4, 0.3, 0.2), "glasses", "Wanda the Walker"],
	[Color(0.3, 0.45, 0.6), "bun", Color(0.5, 0.35, 0.25), Color(0.1, 0.08, 0.06), "", "Mo, delivering a pie"],
	[Color(0.5, 0.55, 0.3), "buzz", Color(0.72, 0.55, 0.42), Color(0.2, 0.15, 0.1), "headphones", "Birdwatcher Pell"],
]

func _travellers() -> void:
	for k in T_LOOKS.size():
		var l: Array = T_LOOKS[k]
		var pm := PersonModel.new()
		pm.body_color = l[0]
		pm.hair_style = l[1]
		pm.skin = l[2]
		pm.hair = l[3]
		if l[4] != "":
			pm.accessory = l[4]
		pm.display_name = l[5]
		pm.build()
		root.add_child(pm)
		var start := (k * 3) % (LOOP.size() - 1)
		pm.position = _gp(NODES[LOOP[start]])
		travellers.append({"m": pm, "i": start, "speed": [1.25, 1.45, 1.1][k], "said_t": 0.0, "name": l[5], "off": [-1.0, 0.0, 1.0][k]})

## v9 (ART_DIRECTION §16.6, punch list 26-28): each traveller has a schedule (hours on the road,
## home in town otherwise), runs errands that happen even when nobody is watching (and mentions
## them next time you meet), and stops to face another traveller for a quick chat. They turn to
## face Jules when they greet him, then carry on with their own route: nobody ever follows Jules.
const T_SCHEDULE := [[[390, 720], [960, 1230]], [[600, 1080]], [[360, 600], [1080, 1230]]]
const T_ERRANDS := [
	{"waystone": "Touched Hermes' Waystone for luck. Results pending."},
	{"mill": "Just dropped a pie at the mill. The miller wept a little. Good pie.", "pond": "Delivered a pie to the pond. Don't ask. The ducks paid."},
	{"pond": "Heron at Foxglove Pond today. It saw me first. Humbling.", "cairn": "Someone added a stone to the cairn. Bold. I approve."},
]

func on_shift(k: int, m: float) -> bool:
	for w in T_SCHEDULE[k]:
		if m >= float(w[0]) and m <= float(w[1]):
			return true
	return false

func _tick_travellers(delta: float, m: float, cam_pos: Vector3) -> void:
	for k in travellers.size():
		var t: Dictionary = travellers[k]
		var pm: PersonModel = t["m"]
		var dcam := pm.global_position.distance_to(cam_pos)
		var near := dcam < 70.0
		if not on_shift(k, m):
			# home in town between shifts; back out from the gate next time
			pm.visible = false
			t["i"] = 0
			pm.position = _gp(NODES["gate"])
			continue
		pm.visible = dcam < 160.0
		t["meet_cd"] = float(t.get("meet_cd", 0.0)) - delta
		t["face_t"] = float(t.get("face_t", 0.0)) - delta
		if t["face_t"] > 0.0:
			# paused: facing a chat partner or Jules (turn-to-face), never walking toward them
			var fp: Vector3 = t["face_to"]
			pm.rotation.y = lerp_angle(pm.rotation.y, atan2(fp.x - pm.position.x, fp.z - pm.position.z), minf(1.0, delta * 8.0))
			pm.talking = true
			if near:
				pm.animate(delta, 0.0)
			continue
		pm.talking = false
		var nxt_name: String = LOOP[(t["i"] + 1) % LOOP.size()]
		var target := _gp(NODES[nxt_name]) + Vector3(0, 0, t["off"])
		var to := target - pm.position
		to.y = 0.0
		var step: float = t["speed"] * delta
		if to.length() <= step:
			pm.position = target
			t["i"] = (t["i"] + 1) % (LOOP.size() - 1)
			# off-screen errands: they happen whether or not anyone is looking
			var er: Dictionary = T_ERRANDS[k]
			if er.has(nxt_name) and not near:
				t["news"] = er[nxt_name]
				log_events.append(["errand", t["name"], nxt_name])
		else:
			pm.position += to.normalized() * step
			pm.rotation.y = lerp_angle(pm.rotation.y, atan2(to.x, to.z), minf(1.0, delta * 6.0))
		if near:
			pm.animate(delta, t["speed"])
		# two travellers meet on the road: stop, face each other, chat for a moment
		if t["meet_cd"] <= 0.0:
			for k2 in travellers.size():
				if k2 == k:
					continue
				var o: Dictionary = travellers[k2]
				var om: PersonModel = o["m"]
				if on_shift(k2, m) and float(o.get("meet_cd", 0.0)) <= 0.0 and om.position.distance_to(pm.position) < 2.6:
					for pair in [[t, om], [o, pm]]:
						pair[0]["face_t"] = 2.5
						pair[0]["face_to"] = (pair[1] as Node3D).position
						pair[0]["meet_cd"] = 45.0
					log_events.append(["meet", t["name"], o["name"]])
					break
		t["said_t"] -= delta
		if t["said_t"] <= 0.0 and pm.global_position.distance_to(main.player.global_position) < 3.2 and main.beats.mode == "":
			t["said_t"] = 60.0
			t["face_t"] = 1.6
			t["face_to"] = main.player.global_position
			var line: String = TRAVELLER_LINES[_rng.randi() % TRAVELLER_LINES.size()]
			if t.has("news"):
				line = t["news"]
				t.erase("news")
			log_events.append(["greet", t["name"]])
			if main.automation == "":
				main.say(t["name"], line)

# ------------------------------------------------------------------ time of day: lanterns, fireflies, mist
func _time_of_day_bits() -> void:
	fireflies = CPUParticles3D.new()
	fireflies.position = Vector3(350, 1.2, -238)
	fireflies.amount = 40
	fireflies.lifetime = 4.0
	fireflies.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	fireflies.emission_box_extents = Vector3(14, 1.0, 10)
	fireflies.gravity = Vector3.ZERO
	fireflies.initial_velocity_min = 0.1
	fireflies.initial_velocity_max = 0.4
	fireflies.direction = Vector3(0, 1, 0)
	fireflies.spread = 180.0
	var qm := QuadMesh.new()
	qm.size = Vector2(0.09, 0.09)
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.albedo_color = Color(1.0, 0.95, 0.45)
	fm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	fm.emission_enabled = true
	fm.emission = Color(1.0, 0.9, 0.4)
	qm.material = fm
	fireflies.mesh = qm
	fireflies.emitting = false
	fireflies.visibility_aabb = AABB(Vector3(-16, -2, -12), Vector3(32, 6, 24))
	root.add_child(fireflies)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.92, 0.94, 1.0, 0.0)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	# soft round patches: a radial white->clear gradient, so mist has no hard square edges
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(0.5, 0.0)
	gt.width = 128
	gt.height = 128
	mat.albedo_texture = gt
	mat.proximity_fade_enabled = true
	mat.proximity_fade_distance = 1.5
	for k in 12:
		var q := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(60, 60)
		q.mesh = pm
		q.material_override = mat
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var px: float = [260, 330, 400, 300, 230, 370][k % 6] + (k / 6) * 14.0
		var pz: float = [-60, -120, -200, -260, -200, -30][k % 6] - (k / 6) * 10.0
		q.position = Vector3(px, 0.6 + (k / 6) * 1.1 + (k % 6) * 0.15, pz)
		q.visibility_range_end = 300.0
		root.add_child(q)
		mists.append(q)
	mists.append(mat)

func _tick_time(m: float) -> void:
	var night: float = 1.0 - main.clock.daylight()
	var lamp := clampf(night * 1.6 - 0.35, 0.0, 1.0)
	for l in lanterns:
		l.light_energy = 1.8 * lamp
	fireflies.emitting = night > 0.55 and m > 19 * 60 + 30 or m < 4 * 60
	# morning mist: 05:00-08:30, fading in and out
	var mist := 0.0
	if m > 300 and m < 510:
		mist = sin((m - 300.0) / 210.0 * PI) * 0.55
	var mat: StandardMaterial3D = mists[mists.size() - 1]
	mat.albedo_color.a = mist
	for k in mists.size() - 1:
		mists[k].visible = mist > 0.01

# ------------------------------------------------------------------ tick
func tick(delta: float, cam_pos: Vector3) -> void:
	if disabled:
		return
	if main.clock.quality != _quality:
		apply_quality(main.clock.quality)
	var m: float = main.clock.minute
	_tick_time(m)
	var in_view: bool = cam_pos.x > 60.0 and cam_pos.y < 300.0 and cam_pos.x < 2000.0 and main.beats.mode != "dive"
	root.visible = in_view or (cam_pos.x > 30.0 and main.beats.mode != "dive")
	if not in_view:
		_tick_travellers(delta, m, cam_pos)   # schedules and errands keep running off-screen
		return
	_vis_t -= delta
	if _vis_t <= 0.0:
		_vis_t = 0.5
		var r: float = VIS_R.get(_quality, 320.0)
		for c in chunks:
			(c[0] as Node3D).visible = Vector2(cam_pos.x - c[1].x, cam_pos.z - c[1].z).length() < r
		_lod(cam_pos)
	# deer: graze, wander, bolt when Jules gets close
	var pp: Vector3 = main.player.global_position
	for d in deer:
		var n: Node3D = d["node"]
		var dist := Vector2(n.position.x - pp.x, n.position.z - pp.z).length()
		if dist < 14.0 and d["state"] != "flee":
			d["state"] = "flee"
			d["t"] = 3.5
			var away := Vector3(n.position.x - pp.x, 0, n.position.z - pp.z).normalized()
			d["vel"] = away * 7.5
			log_events.append(["deer_flee"])
		d["t"] -= delta
		match d["state"]:
			"graze":
				d["head"].rotation.x = lerpf(d["head"].rotation.x, 1.0 + sin(Time.get_ticks_msec() * 0.002 + n.position.x) * 0.15, delta * 3.0)
				if d["t"] <= 0.0:
					d["state"] = "walk"
					d["t"] = _rng.randf_range(2, 4)
					var a := _rng.randf() * TAU
					var toward_home: Vector3 = (d["home"] - n.position) * 0.05
					d["vel"] = Vector3(cos(a), 0, sin(a)) * 0.8 + toward_home
			"walk", "flee":
				d["head"].rotation.x = lerpf(d["head"].rotation.x, 0.0, delta * 6.0)
				n.position += d["vel"] * delta
				n.position.y = absf(sin(Time.get_ticks_msec() * 0.012)) * (0.25 if d["state"] == "flee" else 0.0)
				var v: Vector3 = d["vel"]
				if v.length() > 0.01:
					n.rotation.y = lerp_angle(n.rotation.y, atan2(-v.x, -v.z), delta * 6.0)
				n.position.x = clampf(n.position.x, GROUND.position.x + 6, GROUND.end.x - 6)
				n.position.z = clampf(n.position.z, GROUND.position.y + 6, GROUND.end.y - 6)
				if d["t"] <= 0.0:
					d["state"] = "graze"
					d["t"] = _rng.randf_range(3, 7)
					n.position.y = 0.0
					if d["home"].distance_to(n.position) > 40.0:
						d["home"] = n.position
	# birds circle over the woods by day
	var day: float = main.clock.daylight()
	birds.visible = day > 0.25
	if birds.visible:
		var tt := Time.get_ticks_msec() * 0.001
		birds.position = _bird_c + Vector3(cos(tt * 0.15) * 40, sin(tt * 0.3) * 3, sin(tt * 0.15) * 40)
		birds.rotation.y = -tt * 0.15
		for k in birds.get_child_count():
			var b: Node3D = birds.get_child(k)
			b.rotation.z = sin(tt * 9.0 + k) * 0.5
	_tick_travellers(delta, m, cam_pos)
