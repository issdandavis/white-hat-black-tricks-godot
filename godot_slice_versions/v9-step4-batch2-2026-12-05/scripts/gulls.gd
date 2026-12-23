class_name Gulls
extends Node
## v9: Graphy 2's gull (assets/props/gull/gull.glb, clips gull_idle/flap/glide/hop) with a
## stare-and-hop script. A gull stares at Jules when he's near (body turns, head turns the rest),
## hops away if he gets close, and if he keeps coming (or runs at it) it flaps off with a squawk,
## circles, and glides back to its spot a while later. Gulls never follow Jules: they only ever
## move away from him or back home.

const GLB := "res://assets/props/gull/gull.glb"
# where they hang out (x, z); ground height comes from a raycast
const SPOTS := [
	Vector2(-80, 75), Vector2(-77, 76.5), Vector2(-150, 125), Vector2(-149, 138),   # boardwalk + pier
	Vector2(68, -31), Vector2(74, -33),                                            # Old Mill Square plaza
	Vector2(156, -205), Vector2(158, -170),                                        # College Hill edge
]
const STARE_R := 11.0
const HOP_R := 4.2
const FLEE_R := 2.2
const SQUAWKS := ["SKRAAA!", "MINE!", "HEH-HEH-HEH!", "?!", "RUDE.", "SKREE!"]

var main: Node
var gulls: Array = []   # dicts: node, ap, skel, head, head_rest, home, state, t, vel, hops, yaw
var log_events: Array = []
var _rng := RandomNumberGenerator.new()

func setup(m: Node) -> Gulls:
	main = m
	if not ResourceLoader.exists(GLB) or "--no-gulls" in OS.get_cmdline_user_args():
		return self
	_rng.seed = 77
	call_deferred("_spawn")
	return self

func _ground(x: float, z: float) -> float:
	var space: PhysicsDirectSpaceState3D = main.get_viewport().world_3d.direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 60, z), Vector3(x, -5, z))
	var hit := space.intersect_ray(q)
	return float(hit["position"].y) if hit else 0.0

func _spawn() -> void:
	var ps := load(GLB) as PackedScene
	for p in SPOTS:
		var n: Node3D = ps.instantiate()
		var y := _ground(p.x, p.y)
		n.position = Vector3(p.x, y, p.y)
		n.rotation.y = _rng.randf() * TAU
		main.world.root.add_child(n)
		var ap := n.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
		for a in ap.get_animation_list():
			ap.get_animation(a).loop_mode = Animation.LOOP_NONE if a == "gull_hop" else Animation.LOOP_LINEAR
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		ap.play("gull_idle")
		ap.advance(_rng.randf() * 3.0)
		var sk := n.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var hb := sk.find_bone("head")
		var lbl := Label3D.new()
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 48
		lbl.pixel_size = 0.006
		lbl.outline_size = 10
		lbl.modulate = Color(1, 1, 0.85)
		lbl.position = Vector3(0, 0.85, 0)
		lbl.visible = false
		n.add_child(lbl)
		gulls.append({"node": n, "ap": ap, "skel": sk, "head": hb, "home": n.position, "state": "idle", "t": 0.0,
			"vel": Vector3.ZERO, "hops": 0, "yaw": n.rotation.y, "label": lbl, "say_t": 0.0, "clip": "gull_idle"})

func _play(g: Dictionary, clip: String) -> void:
	if g["clip"] != clip:
		g["clip"] = clip
		(g["ap"] as AnimationPlayer).play(clip, 0.15)

func _squawk(g: Dictionary) -> void:
	var l: Label3D = g["label"]
	l.text = SQUAWKS[_rng.randi() % SQUAWKS.size()]
	l.visible = true
	g["say_t"] = 1.4

func _process(delta: float) -> void:
	if gulls.is_empty():
		return
	var pp: Vector3 = main.player.global_position
	var running: bool = Input.is_action_pressed("run") and main.player.velocity.length() > 3.0
	var cam: Camera3D = main.get_viewport().get_camera_3d()
	for g in gulls:
		var n: Node3D = g["node"]
		var ap: AnimationPlayer = g["ap"]
		g["t"] -= delta
		g["say_t"] -= delta
		(g["label"] as Label3D).visible = g["say_t"] > 0.0
		var far: bool = cam != null and cam.global_position.distance_to(n.global_position) > 90.0 and g["state"] == "idle"
		n.visible = not far
		if far:
			continue
		var to_j := Vector3(pp.x - n.position.x, 0, pp.z - n.position.z)
		var d := to_j.length()
		var head_yaw := 0.0
		match g["state"]:
			"idle":
				_play(g, "gull_idle")
				if d < STARE_R:
					# the stare: turn to face Jules, the head does the last bit
					var want := atan2(to_j.x, to_j.z)
					g["yaw"] = lerp_angle(g["yaw"], want, minf(1.0, delta * 1.6))
					head_yaw = clampf(wrapf(want - g["yaw"], -PI, PI), -1.0, 1.0)
					if d < FLEE_R or (running and d < HOP_R * 1.6) or (d < HOP_R and g["hops"] >= 2):
						g["state"] = "flee"
						g["t"] = 4.0
						var away := (-to_j).normalized() if d > 0.05 else Vector3.FORWARD
						g["vel"] = away * 6.0 + Vector3(0, 3.2, 0)
						_squawk(g)
						log_events.append(["gull_flee"])
					elif d < HOP_R and g["t"] <= 0.0:
						g["state"] = "hop"
						g["t"] = 0.8
						g["hops"] += 1
						g["vel"] = (-to_j).normalized() * 0.9
						g["yaw"] = atan2(-to_j.x, -to_j.z)
						_play(g, "gull_hop")
						ap.seek(0.0, true)
						if _rng.randf() < 0.5:
							_squawk(g)
						log_events.append(["gull_hop"])
				elif g["hops"] > 0 and g["t"] < -6.0:
					g["hops"] = 0
			"hop":
				n.position += g["vel"] * delta
				if g["t"] <= 0.0:
					n.position.y = _ground(n.position.x, n.position.z)
					g["state"] = "idle"
					g["t"] = 1.2
			"flee":
				_play(g, "gull_flap")
				n.position += g["vel"] * delta
				g["vel"].y = maxf(g["vel"].y - 0.6 * delta, 1.2)
				g["yaw"] = atan2(g["vel"].x, g["vel"].z)
				if g["t"] <= 0.0:
					g["state"] = "away"
					g["t"] = _rng.randf_range(18.0, 32.0)
			"away":
				# circle high over its spot (out of Jules's way), then come home
				_play(g, "gull_glide")
				var h: Vector3 = g["home"]
				var ang := Time.get_ticks_msec() * 0.0004 + float(h.x)
				n.position = n.position.lerp(h + Vector3(cos(ang) * 22.0, 16.0, sin(ang) * 22.0), minf(1.0, delta * 0.8))
				g["yaw"] = ang + PI
				if g["t"] <= 0.0 and Vector2(pp.x - h.x, pp.z - h.z).length() > STARE_R:
					g["state"] = "return"
			"return":
				_play(g, "gull_glide")
				var h2: Vector3 = g["home"]
				var v := h2 - n.position
				if v.length() < 0.3:
					n.position = h2
					g["state"] = "idle"
					g["hops"] = 0
					g["t"] = 1.0
				else:
					n.position += v.normalized() * minf(v.length(), 7.0 * delta)
					g["yaw"] = lerp_angle(g["yaw"], atan2(v.x, v.z), minf(1.0, delta * 3.0))
					if Vector2(pp.x - h2.x, pp.z - h2.z).length() < HOP_R:
						g["state"] = "away"     # Jules is standing on its spot: go round again
						g["t"] = 8.0
		n.rotation.y = g["yaw"]
		ap.advance(delta)
		var hb: int = g["head"]
		if hb >= 0 and absf(head_yaw) > 0.01:
			var sk: Skeleton3D = g["skel"]
			sk.set_bone_pose_rotation(hb, sk.get_bone_pose_rotation(hb) * Quaternion(Vector3.UP, head_yaw))
