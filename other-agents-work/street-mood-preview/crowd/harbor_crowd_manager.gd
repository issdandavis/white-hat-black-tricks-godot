class_name HarborCrowdManager
extends Node3D
## AC-style 3-ring crowd director for the Harbor End street (White Hat, Black Tricks).
##   Tier 0  near  (0-24 m):  full rigged NPC, 60 Hz steering, every-frame animation, smart-object
##                            life spots, head/upper-body turn toward the partner / shop window.
##   Tier 1  mid  (24-55 m):  same rigged NPC, steering throttled to 10 Hz (movement still
##                            integrated every frame), animation stepped at 20 Hz, no head IK.
##   Tier 2  far (55-140 m):  one MultiMeshInstance3D: ~100-tri walkers animated in the vertex
##                            shader. Rigged agents that wander past 55 m hide and hand their slot
##                            to the MultiMesh (a "proxy"), like AC Unity's bulk <-> puppet swap.
## Everything moves in the crowd frame's lane space (x across, z along the street), so the -4 degree
## slope is handled by the frame transform, not per-agent raycasts.
## Graphy 2 · Dec 2026 · original code and assets.

const AgentScript := preload("harbor_crowd_agent.gd")
const CLOTH_SHADER := preload("crowd_cloth_tint.gdshader")
const FAR_SHADER := preload("crowd_far_walker.gdshader")

## Palettes adapted from the WITNESSED -> Harbor End NPC bible (witnessed_npcs/npcs.json) plus
## generic locals. body = preferred base rig. top/bottom/accent are clothing tints.
const LOOKS := [
	{"name": "ruth_sandford", "body": "mara", "top": "#D9CDB6", "bottom": "#3A3C40", "accent": "#3E5344"},
	{"name": "dottie_pell", "body": "mara", "top": "#C9972F", "bottom": "#6E6A5A", "accent": "#B8B4AE"},
	{"name": "sal_forty_okada", "body": "gus", "top": "#7A2E24", "bottom": "#4A3B2A", "accent": "#B9A98A", "cap": true},
	{"name": "enzo_ferrante", "body": "theo", "top": "#EDEAE2", "bottom": "#2E2E30", "accent": "#2E2E30"},
	{"name": "walt_pruitt", "body": "gus", "top": "#2C3E5A", "bottom": "#2C3E5A", "accent": "#6B4A2B"},
	{"name": "loretta_cobb", "body": "mara", "top": "#B9A3CF", "bottom": "#7D6A9E", "accent": "#7D6A9E"},
	{"name": "pip_navarro", "body": "theo", "top": "#2F8F8A", "bottom": "#3B3A4A", "accent": "#E0A030"},
	{"name": "adaeze_okafor", "body": "mara", "top": "#7A2E33", "bottom": "#4A3628", "accent": "#D9A93A", "apron": true},
	{"name": "juno_reyes", "body": "mara", "top": "#4C5250", "bottom": "#2F3330", "accent": "#3F5440", "apron": true},
	{"name": "hank_delacroix", "body": "gus", "top": "#2B3A52", "bottom": "#2B3A52", "accent": "#4A4A48"},
	{"name": "mei_lin_cho", "body": "mara", "top": "#EDEAE2", "bottom": "#6E7276", "accent": "#B0433C"},
	{"name": "tomas_rivera", "body": "theo", "top": "#5B3F8C", "bottom": "#4F5538", "accent": "#D9712B"},
	{"name": "freya_lindqvist", "body": "mara", "top": "#4F6D8C", "bottom": "#5C5A45", "accent": "#B5542A"},
	{"name": "malik_osei", "body": "theo", "top": "#E0B42A", "bottom": "#4B4A36", "accent": "#D9602A"},
	{"name": "priya_nair", "body": "mara", "top": "#26344E", "bottom": "#2A3244", "accent": "#9AA0A6"},
	{"name": "local_raincoat_green", "body": "theo", "top": "#3F5B45", "bottom": "#2B2F3A", "accent": "#3F5B45"},
	{"name": "local_fleece_rust", "body": "gus", "top": "#9A4E2C", "bottom": "#3A3A36", "accent": "#5A4A3A"},
	{"name": "local_denim", "body": "mara", "top": "#5E7A9A", "bottom": "#23262E", "accent": "#5E7A9A"},
	{"name": "local_charcoal_parka", "body": "theo", "top": "#3A3D42", "bottom": "#55504A", "accent": "#3A3D42"},
	{"name": "local_cream_knit", "body": "mara", "top": "#D8CBB0", "bottom": "#46404A", "accent": "#8E5A3A"},
]

@export var frame_path: NodePath = ^"../CrowdFrame"
@export var spots_root_path: NodePath = ^"../CrowdFrame/LifeSpots"
## Optional: the player (any Node3D). Agents part around it and log shoulder bumps.
@export var player_path: NodePath
## Shared-rig bodies (same 55-bone rig and clip names <id>_walk, <id>_idle ...).
@export var body_scenes: Array[PackedScene] = []
@export var body_ids: PackedStringArray = PackedStringArray(["mara", "theo", "gus"])
@export var rigged_count := 28
@export var far_count := 44
@export var seed_value := 20261216
@export var auto_start := true
## Chance per think tick (every 1.5-3.5 s) that a walker looks for a free life spot ahead.
@export var spot_interest := 0.22
@export var walking_pairs := 3

@export_group("LOD rings")
@export var tier0_radius := 24.0
@export var tier1_radius := 55.0
@export var tier2_radius := 140.0
@export var tier_hysteresis := 2.0
@export var tier1_steer_hz := 10.0
@export var tier1_anim_hz := 20.0
@export var tier2_steer_hz := 2.0
@export var tier1_cast_shadows := true
## Tiny body parts (lashes, laces, buttons, brow strands) are hidden beyond this distance.
@export var detail_range := 18.0
## Minimum centre-to-centre distance between two people. Contacts closer than this are resolved by
## nudging positions apart (AC Unity bulks do the same: no physics, just a position shift).
@export var contact_radius := 0.55

@export_group("Street lanes (crowd-frame metres)")
@export var sidewalk_top_y := 0.15
## Walkable x range [min, max] of the near (rockery side) and far (storefront side) sidewalks.
@export var near_walk_x := Vector2(0.4, 2.25)
@export var far_walk_x := Vector2(-13.62, -10.45)
## Lane centres: x = uphill (+z) lane, y = downhill (-z) lane. Keep-right on both sidewalks.
@export var near_lanes := Vector2(0.9, 1.75)
@export var far_lanes := Vector2(-12.7, -11.2)
@export var rigged_z_span := Vector2(-52.0, 40.0)
@export var far_z_span := Vector2(-185.0, -42.0)
## Static round obstacles in the frame: (x, z, radius). Defaults = the utility poles.
@export var obstacles := PackedVector3Array([Vector3(2.7, 20, 0.16), Vector3(2.7, -10, 0.16), Vector3(2.7, -40, 0.16), Vector3(2.7, -70, 0.16), Vector3(2.7, -100, 0.16), Vector3(2.7, -130, 0.16)])

var frame: Node3D
var agents: Array = []
var spots: Array = []
var far: Array = []
var far_mmi: MultiMeshInstance3D
var player: Node3D
var paused := false
var _rng := RandomNumberGenerator.new()
var _cloth_cache := {}
var _lum_cache := {}
var _frame_inv := Transform3D.IDENTITY
var _speeds := {}
var _stats := {}

func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	frame = get_node_or_null(frame_path) as Node3D
	if frame == null:
		push_error("HarborCrowdManager: frame_path does not point at a Node3D")
		return
	if player_path != NodePath(""):
		player = get_node_or_null(player_path) as Node3D
	_rng.seed = seed_value
	_frame_inv = frame.global_transform.affine_inverse()
	var sr := get_node_or_null(spots_root_path)
	if sr != null:
		for c in sr.find_children("*", "Node3D", true, false):
			if c.has_method("claim"):
				spots.append(c)
	_speeds = {
		"mara": {"walk": 0.738, "walk_brisk": 1.284}, "theo": {"walk": 0.874, "walk_brisk": 1.52},
		"jules": {"walk": 0.851, "walk_brisk": 1.48}, "gus": {"walk": 0.85, "walk_brisk": 1.48},
	}
	_build_far_mmi()
	_spawn_rigged()
	set_process(auto_start)

## --- helpers shared with agents ----------------------------------------------------------

func frame_to_world(v: Vector3) -> Vector3:
	return frame.global_transform * v

func lane_to_world(pz: Vector2) -> Vector3:
	return frame.global_transform * Vector3(pz.x, sidewalk_top_y, pz.y)

func walk_bounds(side: int) -> Vector2:
	return near_walk_x if side > 0 else far_walk_x

func lane_for(side: int, dir: int) -> float:
	var l := near_lanes if side > 0 else far_lanes
	return l.x if dir > 0 else l.y

func slot_frame(s: Node, k: int) -> Array:
	return s.slot_in_frame(_frame_inv, k)

func cloth_material(base: StandardMaterial3D, tint: Color) -> ShaderMaterial:
	var key := "%d_%s" % [base.get_instance_id(), tint.to_html(false)]
	if _cloth_cache.has(key):
		return _cloth_cache[key]
	var m := ShaderMaterial.new()
	m.shader = CLOTH_SHADER
	m.set_shader_parameter("base_color", base.albedo_color)
	if base.albedo_texture:
		m.set_shader_parameter("albedo_tex", base.albedo_texture)
		m.set_shader_parameter("use_albedo_tex", true)
	if base.normal_enabled and base.normal_texture:
		m.set_shader_parameter("normal_tex", base.normal_texture)
		m.set_shader_parameter("use_normal_tex", true)
		m.set_shader_parameter("normal_depth", base.normal_scale)
	if base.roughness_texture:
		m.set_shader_parameter("roughness_tex", base.roughness_texture)
		m.set_shader_parameter("use_roughness_tex", true)
		var ch := [Vector4(1, 0, 0, 0), Vector4(0, 1, 0, 0), Vector4(0, 0, 1, 0), Vector4(0, 0, 0, 1), Vector4(0.333, 0.333, 0.333, 0)]
		m.set_shader_parameter("roughness_channel", ch[clampi(base.roughness_texture_channel, 0, 4)])
	m.set_shader_parameter("roughness", base.roughness)
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("src_mean_lum", _mean_lum(base))
	m.set_shader_parameter("damp", 0.25)
	_cloth_cache[key] = m
	return m

func _mean_lum(base: StandardMaterial3D) -> float:
	var c := base.albedo_color.srgb_to_linear()
	var l := 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
	if base.albedo_texture == null:
		return maxf(l, 0.02)
	var id := base.albedo_texture.get_instance_id()
	if not _lum_cache.has(id):
		var v := 0.3
		var img := base.albedo_texture.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			if not img.is_compressed() and img.get_width() > 0:
				img.convert(Image.FORMAT_RGBA8)
				img.resize(8, 8, Image.INTERPOLATE_BILINEAR)
				var acc := 0.0
				for y in 8:
					for x in 8:
						var px := img.get_pixel(x, y).srgb_to_linear()
						acc += 0.2126 * px.r + 0.7152 * px.g + 0.0722 * px.b
				v = acc / 64.0
		_lum_cache[id] = v
	return maxf(float(_lum_cache[id]) * l, 0.02)

func find_spot(a: Node) -> Node:
	var best: Node = null
	var best_score := -1.0
	for s in spots:
		if not s.is_claimable():
			continue
		var t: int = s.spot_type
		if t == 1 and s.free_slots() == 2 and a.follower == null:
			continue                      # chat spots need a pair, or someone already waiting
		if a.follower != null and (t != 1 or s.free_slots() < 2):
			continue                      # walking pairs only stop together, at a free chat spot
		var sp: Vector2 = s.slot_in_frame(_frame_inv, 0)[0]
		if (1 if sp.x > -5.0 else -1) != a.side:
			continue
		var ahead: float = (sp.y - a.p.y) * a.dir
		if ahead < 2.0 or ahead > 16.0:
			continue
		var score := 1.0 - ahead / 16.0 + _rng.randf() * 0.5
		if score > best_score:
			best_score = score
			best = s
	return best

## --- spawning --------------------------------------------------------------------------

func _body_index_for(look: Dictionary) -> int:
	var want: String = look.get("body", "")
	var idx := body_ids.find(want)
	if idx < 0 or idx >= body_scenes.size():
		idx = _rng.randi() % mini(body_ids.size(), body_scenes.size())
	return idx

func _make_agent(i: int) -> HarborCrowdAgent:
	var look: Dictionary = LOOKS[i % LOOKS.size()].duplicate()
	for k in ["top", "bottom", "accent"]:
		var c := Color(String(look[k]))
		# small per-person jitter so repeated palettes still differ
		c = Color.from_hsv(fposmod(c.h + _rng.randf_range(-0.025, 0.025), 1.0), clampf(c.s * _rng.randf_range(0.85, 1.1), 0.0, 1.0), clampf(c.v * _rng.randf_range(0.88, 1.08), 0.0, 1.0))
		look[k] = c
	var bi := _body_index_for(look)
	var a: HarborCrowdAgent = AgentScript.new()
	a.name = "Crowd_%02d_%s" % [i, look["name"]]
	add_child(a)
	a.setup(self, body_scenes[bi], body_ids[bi], look, seed_value + i * 7919, _speeds.get(body_ids[bi], {"walk": 0.85, "walk_brisk": 1.48}))
	a.pref_speed = _rng.randf_range(1.0, 1.42)
	a.lane_jitter = _rng.randf_range(-0.22, 0.22)
	a.tier = -1
	agents.append(a)
	return a

func _spawn_rigged() -> void:
	if body_scenes.is_empty():
		push_error("HarborCrowdManager: no body_scenes assigned")
		return
	var order := range(LOOKS.size())
	# deterministic shuffle so neighbours in the list are different people
	for i in range(order.size() - 1, 0, -1):
		var j := _rng.randi_range(0, i)
		var t: int = order[i]; order[i] = order[j]; order[j] = t
	var n := 0
	# 1) seeded life spots (window shoppers, chats, awning shelter, curb leaners, phone pauses)
	for s in spots:
		if not s.start_occupied:
			continue
		for k in s.slot_count():
			if n >= rigged_count:
				break
			var a := _make_agent(order[n % order.size()] + (n / order.size()) * LOOKS.size())
			var sp: Vector2 = s.slot_in_frame(_frame_inv, k)[0]
			a.side = 1 if sp.x > -5.0 else -1
			a.dir = -1 if _rng.randf() < 0.5 else 1
			a.lane_x = lane_for(a.side, a.dir)
			a.place_in_spot(s, k)
			a.dwell = _rng.randf_range(s.dwell_min, s.dwell_max) + 4.0
			n += 1
	# 2) walkers: some in pairs, the rest solo, spread along both sidewalks and both directions
	var pairs := walking_pairs
	var zspan := rigged_z_span
	while n < rigged_count:
		var a := _make_agent(order[n % order.size()] + (n / order.size()) * LOOKS.size())
		a.side = 1 if (n % 2 == 0) else -1
		a.dir = -1 if _rng.randf() < 0.55 else 1
		a.lane_x = lane_for(a.side, a.dir)
		# 60 % of walkers start in the busy block in front of the shops, the rest anywhere on the span
		var zz := _rng.randf_range(-32.0, 6.0) if _rng.randf() < 0.6 else _rng.randf_range(zspan.x + 4.0, zspan.y - 14.0)
		a.p = Vector2(a.lane_x + a.lane_jitter, zz)
		a.heading = 0.0 if a.dir > 0 else PI
		n += 1
		if pairs > 0 and n < rigged_count:
			pairs -= 1
			var f := _make_agent(order[n % order.size()] + (n / order.size()) * LOOKS.size())
			f.side = a.side
			f.dir = a.dir
			f.buddy = a
			a.follower = f
			var b := walk_bounds(a.side)
			var room_right := b.y - a.p.x
			f.buddy_offset = 0.72 if room_right > 0.8 else -0.72
			f.p = Vector2(a.p.x + f.buddy_offset, a.p.y + _rng.randf_range(-0.2, 0.2))
			f.heading = a.heading
			f.pref_speed = a.pref_speed
			a.pref_speed = minf(a.pref_speed, 1.22)       # pairs stroll a little slower
			n += 1
	# spread walkers so nobody spawns inside someone else
	for _it in 6:
		for a in agents:
			if not a.is_moving_state():
				continue
			for o in agents:
				if o == a or o == a.buddy or o == a.follower:
					continue
				var off: Vector2 = a.p - o.p
				if off.length() < 1.3:
					a.p.y += (1.4 - off.length()) * (1.0 if off.y >= 0.0 else -1.0)
	for a in agents:
		a.vel = Vector2(0, a.dir * a.pref_speed) if a.is_moving_state() else Vector2.ZERO
		a.desired_vel = a.vel
		_place(a)

## --- far tier (MultiMesh) -------------------------------------------------------------

static func make_far_walker_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# [centre, size, region, limb]
	var parts := [
		[Vector3(0.09, 0.48, 0), Vector3(0.14, 0.86, 0.16), 0.33, 0.25],    # leg L (model +X is its left)
		[Vector3(-0.09, 0.48, 0), Vector3(0.14, 0.86, 0.16), 0.33, 0.5],    # leg R
		[Vector3(0.09, 0.04, 0.03), Vector3(0.12, 0.08, 0.26), 1.0, 0.25],  # shoe L
		[Vector3(-0.09, 0.04, 0.03), Vector3(0.12, 0.08, 0.26), 1.0, 0.5],  # shoe R
		[Vector3(0, 1.19, 0), Vector3(0.40, 0.60, 0.24), 0.0, 0.0],         # torso / jacket
		[Vector3(0.255, 1.13, 0), Vector3(0.1, 0.6, 0.12), 0.0, 0.75],      # arm L
		[Vector3(-0.255, 1.13, 0), Vector3(0.1, 0.6, 0.12), 0.0, 1.0],      # arm R
		[Vector3(0.255, 0.8, 0), Vector3(0.08, 0.1, 0.09), 0.66, 0.75],     # hand L
		[Vector3(-0.255, 0.8, 0), Vector3(0.08, 0.1, 0.09), 0.66, 1.0],     # hand R
		[Vector3(0, 1.53, 0), Vector3(0.1, 0.1, 0.1), 0.66, 0.0],           # neck
		[Vector3(0, 1.64, 0.01), Vector3(0.19, 0.22, 0.21), 0.66, 0.0],     # head
		[Vector3(0, 1.74, -0.01), Vector3(0.2, 0.06, 0.22), 1.0, 0.0],      # hair
	]
	for pt in parts:
		_box(st, pt[0], pt[1], pt[2], pt[3])
	st.generate_tangents()
	return st.commit()

static func _box(st: SurfaceTool, c: Vector3, s: Vector3, region: float, limb: float) -> void:
	var h := s * 0.5
	var faces := [
		[Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, 1, 0)], [Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 1, 0)],
		[Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1)], [Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)],
		[Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 1, 0)], [Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 1, 0)],
	]
	for f in faces:
		var n: Vector3 = f[0]; var u: Vector3 = f[1]; var v: Vector3 = f[2]
		var o := c + n * h
		var du := u * h; var dv := v * h
		var q := [o - du - dv, o + du - dv, o + du + dv, o - du + dv]
		for idx in [0, 2, 1, 0, 3, 2]:
			st.set_normal(n)
			st.set_uv(Vector2(region, limb))
			st.add_vertex(q[idx])

func _build_far_mmi() -> void:
	far_mmi = MultiMeshInstance3D.new()
	far_mmi.name = "Tier2_FarWalkers"
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = make_far_walker_mesh()
	mm.instance_count = far_count + rigged_count
	far_mmi.multimesh = mm
	var mat := ShaderMaterial.new()
	mat.shader = FAR_SHADER
	far_mmi.material_override = mat
	far_mmi.custom_aabb = AABB(Vector3(-400, -60, -400), Vector3(800, 160, 800))
	add_child(far_mmi)
	var tops := ["#3F5B45", "#7A2E24", "#2C3E5A", "#D9CDB6", "#C9972F", "#5B3F8C", "#E0B42A", "#4F6D8C", "#3A3D42", "#9A4E2C", "#B9A3CF", "#2F8F8A", "#EDEAE2", "#26344E"]
	for i in far_count:
		var w := {}
		w.side = 1 if i % 2 == 0 else -1
		w.dir = -1 if _rng.randf() < 0.5 else 1
		w.x = lane_for(w.side, w.dir) + _rng.randf_range(-0.35, 0.35)
		w.z = _rng.randf_range(far_z_span.x, far_z_span.y)
		w.speed = _rng.randf_range(1.0, 1.45)
		w.phase = _rng.randf()
		w.scale = _rng.randf_range(0.93, 1.07)
		w.col = Color(String(tops[_rng.randi() % tops.size()]))
		w.pants = _rng.randf()
		w.stop = 0.0
		far.append(w)
		mm.set_instance_color(i, w.col)
	for i in rigged_count:
		mm.set_instance_transform(far_count + i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))

## --- simulation --------------------------------------------------------------------------

func _process(delta: float) -> void:
	if not paused:
		step(minf(delta, 0.1))

## Deterministic stepping for tests / cutscenes: simulate(1.0 / 60.0, 300) = 5 s.
func simulate(dt: float, steps: int) -> void:
	for i in steps:
		step(dt)

func _camera_pos() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	return cam.global_position if cam else frame.global_position

func step(dt: float) -> void:
	if frame == null:
		return
	_frame_inv = frame.global_transform.affine_inverse()
	var cam := _camera_pos()
	var has_player := player != null and is_instance_valid(player)
	var pp := Vector2.ZERO
	if has_player:
		var lp := _frame_inv * player.global_position
		pp = Vector2(lp.x, lp.z)
	for s in spots:
		s.tick(dt)
	# uniform grid (2 m cells) for neighbour queries
	var grid := {}
	for a in agents:
		var key := Vector2i(floori(a.p.x * 0.5), floori(a.p.y * 0.5))
		if not grid.has(key):
			grid[key] = []
		grid[key].append(a)
	var t0 := 0; var t1 := 0; var t2p := 0
	var states := {}
	for a in agents:
		var d: float = cam.distance_to(a.global_position)
		var t: int = a.tier
		var hy := tier_hysteresis if t >= 0 else 0.0
		# hysteresis: you must go hy metres past a ring to change tier, so nobody flickers on the line
		var r0 := tier0_radius + (hy if t == 0 else -hy)
		var r1 := tier1_radius + (hy if t <= 1 else -hy)
		var nt := 0
		if d > r1:
			nt = 2
		elif d > r0:
			nt = 1
		a.set_tier(nt)
		var rate := 0.0 if nt == 0 else (1.0 / tier1_steer_hz if nt == 1 else 1.0 / tier2_steer_hz)
		a.steer_accum += dt
		if a.steer_accum >= rate:
			var nb := []
			var cx := floori(a.p.x * 0.5); var cz := floori(a.p.y * 0.5)
			for ix in range(cx - 1, cx + 2):
				for iz in range(cz - 1, cz + 2):
					var k := Vector2i(ix, iz)
					if grid.has(k):
						nb.append_array(grid[k])
			a.steer(a.steer_accum, nb, has_player, pp, obstacles)
			a.steer_accum = 0.0
		a.think(dt)
		a.integrate(dt)
		_place(a)
		if nt < 2:
			a.tick_anim(dt, nt == 0)
		if nt == 0: t0 += 1
		elif nt == 1: t1 += 1
		else: t2p += 1
		states[a.state_name()] = int(states.get(a.state_name(), 0)) + 1
	_resolve_contacts(grid)
	var t2f := _update_far(dt, cam)
	_stats = {"tier0": t0, "tier1": t1, "tier2_proxy": t2p, "tier2_far": t2f, "tier2_total": t2p + t2f, "states": states}

func _resolve_contacts(grid: Dictionary) -> void:
	for a in agents:
		if a.tier >= 2:
			continue
		var cx := floori(a.p.x * 0.5); var cz := floori(a.p.y * 0.5)
		for ix in range(cx - 1, cx + 2):
			for iz in range(cz - 1, cz + 2):
				var k := Vector2i(ix, iz)
				if not grid.has(k):
					continue
				for o in grid[k]:
					if o == a or o.get_instance_id() < a.get_instance_id() and o.tier < 2:
						continue
					var off: Vector2 = a.p - o.p
					var d := off.length()
					if d >= contact_radius:
						continue
					var n := off / d if d > 0.001 else Vector2(1, 0)
					var push := contact_radius - d
					var am: bool = a.is_moving_state()
					var om: bool = o.is_moving_state()
					if am and om:
						a.p += n * push * 0.5
						o.p -= n * push * 0.5
					elif am:
						a.p += n * push
					elif om:
						o.p -= n * push
	for a in agents:
		var b := walk_bounds(a.side)
		a.p.x = clampf(a.p.x, b.x, b.y)
		_place(a)

func _place(a: HarborCrowdAgent) -> void:
	var yaw := a.heading + frame.global_basis.get_euler().y
	a.global_transform = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * a.height_scale), lane_to_world(a.p))

func _update_far(dt: float, cam: Vector3) -> int:
	var mm := far_mmi.multimesh
	var shown := 0
	var hidden := Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO)
	var fyaw := frame.global_basis.get_euler().y
	for i in far.size():
		var w: Dictionary = far[i]
		w.z += w.dir * w.speed * dt
		if w.z < far_z_span.x:
			w.z = far_z_span.y
		elif w.z > far_z_span.y:
			w.z = far_z_span.x
		var pos := lane_to_world(Vector2(w.x, w.z))
		var d := cam.distance_to(pos)
		if d < tier1_radius or d > tier2_radius:
			mm.set_instance_transform(i, hidden)
			continue
		var yaw: float = (0.0 if w.dir > 0 else PI) + fyaw
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * w.scale), pos))
		mm.set_instance_custom_data(i, Color(w.phase, w.speed / 1.38, 0.42, w.pants))
		shown += 1
	for j in agents.size():
		var a: HarborCrowdAgent = agents[j]
		var idx := far.size() + j
		if a.tier < 2 or cam.distance_to(a.global_position) > tier2_radius:
			mm.set_instance_transform(idx, hidden)
			continue
		var moving: bool = a.is_moving_state() and a.vel.length() > 0.2
		mm.set_instance_transform(idx, Transform3D(Basis(Vector3.UP, a.heading + fyaw).scaled(Vector3.ONE * a.height_scale), a.global_position))
		mm.set_instance_color(idx, a.top_tint)
		mm.set_instance_custom_data(idx, Color(float(j % 7) / 7.0, a.vel.length() / 1.38, 0.42 if moving else 0.0, 0.2))
	return shown

func stats() -> Dictionary:
	return _stats

## Rough per-frame budget numbers for the HUD / profiler overlay.
func budget() -> Dictionary:
	var surf := 0
	var detail := 0
	for a in agents:
		if a.tier < 2:
			for m in a._meshes:
				if m.visible:
					surf += m.mesh.get_surface_count()
			detail += a._detail_meshes
	return {"rigged_visible_surfaces": surf, "detail_meshes_range_culled": detail, "far_multimesh_draw_calls": 1, "far_instances": far_mmi.multimesh.instance_count, "far_tris_per_instance": far_mmi.multimesh.mesh.get_faces().size() / 3}
