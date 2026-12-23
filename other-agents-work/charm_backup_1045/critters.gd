class_name Critters
extends Node
## Dec 21 charm pass (Fable II research borrow 2): critters with attitude, on the gulls.gd pattern.
## A grumpy harbor seal hauled out on the pier, crows on the Larkspur rooftops, and a talking lawn
## flamingo in a Larkspur Heights front yard. Each one turns to look at Jules when he comes near and
## comments in a speech bubble as he passes. They never follow or seek out Jules and never leave
## their spot: the seal only flops a little further from him if he crowds it, then settles back.
## Meshes are built from code (ArtKit), no outside assets.

const SAY_R := 9.0
const CROWD_R := 2.6
const LINES := {
	"seal": ["MRRF.", "MY SPOT.", "NO FISH FOR YOU.", "I LIVE HERE.", "DON'T.", "HM.", "TOO LOUD.", "STILL MY SPOT."],
	"crow": ["CAW.", "NICE HAT.", "SEEN WORSE.", "OOH, SHINY?", "MINE NOW?", "...", "CAW CAW.", "WE SAW THAT."],
	"flamingo": ["I'M AN ORNAMENT.\nI HAVE OPINIONS.", "NICE SHOES.", "DON'T MIND ME.", "PLASTIC? RUDE.", "I'VE STOOD HERE\nSINCE TUESDAY.", "WAVE BACK.", "LAWN'S TAKEN."],
}

var main: Node
var critters: Array = []    # dicts: node, kind, home, yaw, label, say_t, cool, phase, head
var log_events: Array = []
var _rng := RandomNumberGenerator.new()

func setup(m: Node) -> Critters:
	main = m
	if "--no-charm" in OS.get_cmdline_user_args():
		return self
	_rng.seed = 2121
	call_deferred("_spawn")
	return self

func _ground(x: float, z: float, from_y := 60.0) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, from_y, z), Vector3(x, -5, z))
	var hit := space.intersect_ray(q)
	return float(hit["position"].y) if hit else TownData.ground_y(x, z)

func _add(kind: String, mesh: ArrayMesh, pos: Vector3, label_h: float) -> void:
	var n := MeshInstance3D.new()
	n.name = "Critter_" + kind
	n.mesh = mesh
	n.material_override = ArtKit.vc_mat()
	if kind == "crow":
		var dm := StandardMaterial3D.new()
		dm.albedo_color = Color(1, 0, 1)
		dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		n.material_override = dm
	main.world.root.add_child(n)
	n.position = pos
	n.rotation.y = _rng.randf() * TAU
	var lbl := Label3D.new()
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 40
	lbl.pixel_size = 0.006
	lbl.outline_size = 10
	lbl.modulate = Color(1, 1, 0.85)
	lbl.position = Vector3(0, label_h, 0)
	lbl.visible = false
	lbl.no_depth_test = false
	n.add_child(lbl)
	critters.append({"node": n, "kind": kind, "home": pos, "yaw": n.rotation.y, "label": lbl, "say_t": 0.0,
		"cool": _rng.randf_range(0.0, 3.0), "phase": _rng.randf() * TAU, "near": false, "shift": Vector3.ZERO})

func _spawn() -> void:
	# harbor seal on the pier deck, beside the walkway to the Tide Clock
	var sy := _ground(-146.3, 111.0, 20.0)
	_add("seal", seal_mesh(), Vector3(-146.3, sy, 111.0), 1.25)
	# crows: on Larkspur rooftops. Scan the Heights for roof tops (a ray from high up that lands
	# well above the ground and is flat around it), prefer ones near Larkspur Ave, keep them apart.
	var cand: Array = []
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var gx := -215.0
	while gx <= -85.0:
		var gz := -125.0
		while gz <= -20.0:
			var q := PhysicsRayQueryParameters3D.create(Vector3(gx, 60.0, gz), Vector3(gx, -5.0, gz))
			var hit := space.intersect_ray(q)
			if not hit.is_empty():
				var ry: float = hit["position"].y
				var gy := TownData.ground_y(gx, gz)
				var flat := true
				for d in [Vector2(0.6, 0), Vector2(-0.6, 0), Vector2(0, 0.6), Vector2(0, -0.6)]:
					var q2 := PhysicsRayQueryParameters3D.create(Vector3(gx + d.x, 60.0, gz + d.y), Vector3(gx + d.x, -5.0, gz + d.y))
					var h2 := space.intersect_ray(q2)
					if h2.is_empty() or absf(float(h2["position"].y) - ry) > 0.15:
						flat = false
				if flat and ry > gy + 3.0 and ry < gy + 12.0:
					cand.append(Vector3(gx, ry, gz))
			gz += 2.0
		gx += 2.0
	cand.sort_custom(func(a, b): return absf(a.x + 150.0) + absf(a.z + 45.0) * 0.3 < absf(b.x + 150.0) + absf(b.z + 45.0) * 0.3)
	var placed := 0
	var crow_at: Array = []
	for c in cand:
		if placed >= 6:
			break
		var ok := true
		for o in crow_at:
			if Vector2(o.x - c.x, o.z - c.z).length() < 12.0:
				ok = false
		if ok:
			crow_at.append(c)
			_add("crow", crow_mesh(), Vector3(c.x, c.y + 0.45, c.z), 0.75)
			(critters[-1]["node"] as MeshInstance3D).scale = Vector3.ONE * 2.0   # readable from the street
			placed += 1
	print("CHARM_CROWS roof_candidates=", cand.size(), " at=", crow_at)
	# lawn flamingo in a Larkspur Heights front yard
	# in front of the yard hedge, on the street side, so it can be seen from Larkspur Ave
	var fx := -157.5
	var fz := -47.0
	for f in [Vector2(-163.6, -45.6), Vector2(-157.5, -47.0), Vector2(-160.0, -52.0)]:
		fx = f.x
		fz = f.y
		break
	_add("flamingo", flamingo_mesh(), Vector3(fx, _ground(fx, fz, 20.0), fz), 2.0)
	(critters[-1]["node"] as MeshInstance3D).scale = Vector3.ONE * 1.35
	print("CHARM_CRITTERS ", critters.size(), " crows_on_roofs=", placed, " flamingo=", critters[-1]["home"])

func _say(c: Dictionary) -> void:
	var lines: Array = LINES[c["kind"]]
	var l: Label3D = c["label"]
	l.text = lines[_rng.randi() % lines.size()]
	l.visible = true
	c["say_t"] = 2.6
	c["cool"] = _rng.randf_range(7.0, 12.0)
	log_events.append([c["kind"] + "_say"])

func _process(delta: float) -> void:
	if critters.is_empty() or main == null or main.get("player") == null:
		return
	var pp: Vector3 = main.player.global_position
	var cam: Camera3D = main.get_viewport().get_camera_3d()
	var t := Time.get_ticks_msec() * 0.001
	for c in critters:
		var n: MeshInstance3D = c["node"]
		c["say_t"] -= delta
		c["cool"] -= delta
		(c["label"] as Label3D).visible = c["say_t"] > 0.0
		var far: bool = cam != null and cam.global_position.distance_to(n.global_position) > 110.0
		n.visible = not far
		if far:
			continue
		var to_j := Vector3(pp.x - n.position.x, 0, pp.z - n.position.z)
		var d := Vector2(to_j.x, to_j.z).length()
		var dy := absf(pp.y - n.position.y)
		var kind: String = c["kind"]
		if d < SAY_R * (1.6 if kind == "crow" else 1.0) and dy < (14.0 if kind == "crow" else 4.0):
			# look at Jules (turn in place only)
			var want := atan2(to_j.x, to_j.z)
			c["yaw"] = lerp_angle(c["yaw"], want, minf(1.0, delta * 1.4))
			if not c["near"] and c["cool"] <= 0.0:
				_say(c)
			c["near"] = true
		else:
			c["near"] = false
		# idle motion: crow head bob, flamingo sway, seal breathing
		var ph: float = c["phase"]
		if kind == "crow":
			n.rotation.x = sin(t * 3.0 + ph) * 0.06
		elif kind == "flamingo":
			n.rotation.z = sin(t * 0.8 + ph) * 0.025
		if kind == "seal":
			# crowded: flop a short way directly away from Jules, then settle back home (never toward him)
			var home: Vector3 = c["home"]
			var shift: Vector3 = c["shift"]
			if d < CROWD_R and dy < 2.0:
				var away := (-to_j).normalized() if d > 0.05 else Vector3.FORWARD
				shift = shift.lerp(away * 0.9, minf(1.0, delta * 2.0))
				if c["cool"] <= 0.0:
					_say(c)
			elif Vector2(pp.x - home.x, pp.z - home.z).length() > CROWD_R + 1.5:
				shift = shift.lerp(Vector3.ZERO, minf(1.0, delta * 0.8))
			c["shift"] = shift
			n.position = home + shift
			n.scale.y = 1.0 + sin(t * 1.3 + ph) * 0.02
		n.rotation.y = c["yaw"]

# ------------------------------------------------------------------ meshes (code-built, original)
static func seal_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	var fur := Color("#7A756E")
	var belly := Color("#A39E95")
	k.blob(Vector3(0, 0.32, -0.1), Vector3(0.42, 0.32, 0.95), fur, 8, 5, 0.04, 3)          # body
	k.blob(Vector3(0, 0.2, -0.1), Vector3(0.36, 0.18, 0.85), belly, 7, 4)                   # underside
	k.blob(Vector3(0, 0.62, 0.72), Vector3(0.27, 0.26, 0.28), fur, 7, 5)                    # raised head
	k.blob(Vector3(0, 0.56, 0.95), Vector3(0.14, 0.1, 0.1), belly, 6, 3)                    # muzzle
	k.blob(Vector3(0, 0.6, 1.03), Vector3(0.05, 0.035, 0.03), Color("#1C1A1A"), 5, 3)       # nose
	for sx in [-0.13, 0.13]:
		k.blob(Vector3(sx, 0.7, 0.9), Vector3(0.045, 0.045, 0.035), Color("#0E0D0D"), 5, 3)  # eyes
		k.blob(Vector3(sx * 2.3, 0.12, 0.25), Vector3(0.1, 0.05, 0.3), fur.darkened(0.1), 5, 3)  # front flippers
	k.blob(Vector3(-0.14, 0.1, -1.0), Vector3(0.12, 0.05, 0.25), fur.darkened(0.1), 5, 3)   # tail flippers
	k.blob(Vector3(0.14, 0.1, -1.0), Vector3(0.12, 0.05, 0.25), fur.darkened(0.1), 5, 3)
	return k.mesh()

static func crow_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	var blk := Color("#1B1B22")
	k.blob(Vector3(0, 0.2, 0), Vector3(0.1, 0.11, 0.19), blk, 6, 4)
	k.blob(Vector3(0, 0.36, 0.12), Vector3(0.075, 0.075, 0.075), blk, 6, 4)                 # head
	k.tube(Vector3(0, 0.35, 0.18), Vector3(0, 0.33, 0.3), 0.018, Color("#3A3A40"), 4)       # beak
	k.box(Vector3(0, 0.2, -0.24), Vector3(0.09, 0.02, 0.18), blk.lightened(0.05))           # tail
	for sx in [-0.05, 0.05]:
		k.tube(Vector3(sx, 0.1, 0.0), Vector3(sx, 0.0, 0.0), 0.01, Color("#2A2A2A"), 4)
	return k.mesh()

static func flamingo_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	var pink := Color("#F58FB0")
	var leg := Color("#E8A0B8")
	k.tube(Vector3(0.03, 0, 0), Vector3(0.03, 0.78, 0), 0.018, leg, 5)                      # standing leg
	k.tube(Vector3(-0.05, 0.8, 0.0), Vector3(-0.05, 0.62, 0.06), 0.016, leg, 5)             # tucked leg
	k.blob(Vector3(0, 0.98, 0), Vector3(0.17, 0.16, 0.27), pink, 7, 5)                      # body
	k.blob(Vector3(0, 1.0, -0.24), Vector3(0.08, 0.07, 0.1), pink.lightened(0.1), 5, 3)     # tail
	for i in 5:                                                                             # S-curved neck
		var a := float(i) / 4.0
		var p0 := Vector3(0, 1.08 + a * 0.42, 0.16 + sin(a * PI) * 0.1)
		var b := float(i + 1) / 4.0
		var p1 := Vector3(0, 1.08 + b * 0.42, 0.16 + sin(b * PI) * 0.1)
		k.tube(p0, p1, 0.035, pink, 5)
	k.blob(Vector3(0, 1.52, 0.2), Vector3(0.07, 0.065, 0.08), pink, 6, 4)                   # head
	k.tube(Vector3(0, 1.51, 0.27), Vector3(0, 1.4, 0.36), 0.025, Color("#F2D7C0"), 5)       # beak
	k.blob(Vector3(0, 1.39, 0.365), Vector3(0.022, 0.025, 0.025), Color("#1C1A1A"), 4, 3)
	for sx in [-0.05, 0.05]:
		k.blob(Vector3(sx, 1.54, 0.25), Vector3(0.012, 0.012, 0.012), Color("#1C1A1A"), 4, 3)
	k.tube(Vector3(0, 0.0, 0), Vector3(0, 0.02, 0), 0.08, Color("#4A7A3A"), 6)              # little base
	return k.mesh()
