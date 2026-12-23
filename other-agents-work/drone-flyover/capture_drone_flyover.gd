extends SceneTree
## GRA-41: cinematic drone-camera flyover of the live integrated Harbor End Skatepark gameplay.
## Runs against a read-only git-archive snapshot of commit f81b1b9 (godot_slice itself is never touched).
##   Godot 4.7.2 Vulkan Forward+, fixed 24 fps, 240 frames = 10 s.
##   0.0-3.0 s  high golden-hour coastal reveal over the Skate Shack / festoon lights / kiosk / crowd
##   3.0-6.7 s  low sweeping chase alongside the live hero skater carving the park
##   6.7-10 s   warm dusk pull-back orbit (golden -> dusk cross-transition 6.6-8.2 s)
## The skater is driven by real input actions (move_forward pushes, move_left/right carve through
## the HUSKY lean-to-turn physics), following a waypoint line with a proportional steering controller.

const OUT_DIR := "/workspace/drone-flyover/frames"
const FPS := 24
const N_FRAMES := 240
const CAP_W := 1280
const CAP_H := 720

var world: Node3D
var park: SkatePark
var pl
var cam: Camera3D
var pilot: Node

var WPS := [
	Vector3(3.0, 0, 17.0),
	Vector3(3.4, 0, 12.0),
	Vector3(3.2, 0, 6.0),
	Vector3(1.5, 0, 1.0),
	Vector3(-1.5, 0, -1.0),
	Vector3(-6.0, 0, -1.0),
	Vector3(-12.0, 0, -0.8),
	Vector3(-18.6, 0, -2.0),
	Vector3(-19.8, 0, -7.0),
	Vector3(-19.0, 0, -12.0),
	Vector3(-15.5, 0, -14.3),
	Vector3(-10.0, 0, -14.6),
	Vector3(-5.5, 0, -14.7),
	Vector3(-1.0, 0, -14.5),
	Vector3(2.6, 0, -13.2),
	Vector3(3.7, 0, -10.0),
	Vector3(3.7, 0, -5.0),
	Vector3(4.2, 0, 0.0),
	Vector3(5.4, 0, 4.0),
	Vector3(5.6, 0, 9.0),
	Vector3(4.0, 0, 13.0),
]
var wp := 1

# camera spline keys: [time, Vector3] ; chase keys are relative offsets from the (smoothed) skater
var pos_keys: Array = []
var look_keys: Array = []

var sk_hist: Array[Vector3] = []
var hd_hist: Array[float] = []
var log_lines: Array[String] = []

class Pilot extends Node:
	var owner_tree
	func _physics_process(_d: float) -> void:
		owner_tree.steer()

func _initialize() -> void:
	_run.call_deferred()

func steer() -> void:
	if pl == null or wp >= WPS.size():
		return
	var p: Vector3 = pl.global_position
	while wp < WPS.size() - 1 and Vector2(p.x - WPS[wp].x, p.z - WPS[wp].z).length() < 2.2:
		wp += 1
	var tgt: Vector3 = WPS[wp]
	var desired := atan2(tgt.x - p.x, tgt.z - p.z)
	var err := wrapf(desired - pl.heading, -PI, PI)
	# move_right decreases heading; positive err needs move_left
	var s := clampf(err / deg_to_rad(18.0), -1.0, 1.0)
	Input.action_release("move_left")
	Input.action_release("move_right")
	if s > 0.02:
		Input.action_press("move_left", s)
	elif s < -0.02:
		Input.action_press("move_right", -s)
	if pl.speed < 6.2:
		Input.action_press("move_forward")
	else:
		Input.action_release("move_forward")

func _cr(keys: Array, t: float) -> Vector3:
	var n := keys.size()
	if t <= float(keys[0][0]):
		return keys[0][1]
	if t >= float(keys[n - 1][0]):
		return keys[n - 1][1]
	var i := 0
	while i < n - 2 and t > float(keys[i + 1][0]):
		i += 1
	var t0 := float(keys[i][0])
	var t1 := float(keys[i + 1][0])
	var u := (t - t0) / (t1 - t0)
	var p1: Vector3 = keys[i][1]
	var p2: Vector3 = keys[i + 1][1]
	var p0: Vector3 = keys[maxi(i - 1, 0)][1]
	var p3: Vector3 = keys[mini(i + 2, n - 1)][1]
	# Catmull-Rom (uniform) with endpoint duplication
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u * u + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u * u * u)

func _smoothstep(a: float, b: float, x: float) -> float:
	var u := clampf((x - a) / (b - a), 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)

func _hide_hud() -> int:
	var n := 0
	var stack: Array = [root]
	while not stack.is_empty():
		var c = stack.pop_back()
		if c is CanvasLayer:
			(c as CanvasLayer).visible = false
			n += 1
		for ch in c.get_children():
			stack.append(ch)
	return n

func _cam_clearance(p: Vector3) -> float:
	# distance from camera to nearest physics collider (sphere overlap probe radius)
	var space := world.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var sph := SphereShape3D.new()
	sph.radius = 0.6
	q.shape = sph
	q.transform = Transform3D(Basis(), p)
	q.collision_mask = 0xFFFFFFFF
	var hits := space.intersect_shape(q, 4)
	return 0.0 if hits.size() > 0 else 1.0

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	root.size = Vector2i(CAP_W, CAP_H)
	DisplayServer.window_set_size(Vector2i(CAP_W, CAP_H))
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	world = Node3D.new()
	world.name = "DroneFlyoverWorld"
	root.add_child(world)
	var route := RouteNet.new()
	world.add_child(route)
	pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0.0, 0.1, 15.5)
	world.add_child(pl)
	park = load("res://scenes/skatepark/skatepark.tscn").instantiate()
	world.add_child(park)
	park.build(route, pl)
	pl.route = route
	park.set_day_phase("golden")
	pl.set_truck_preset("soft")
	var hidden := _hide_hud()
	for i in 8:
		await physics_frame
	if pl.board_state != "ride":
		pl.board_action()
	pl.global_position = Vector3(3.0, 0.1, 17.6)
	pl.heading = PI
	pl.speed = 2.0
	pl.velocity = Vector3(sin(PI), 0, cos(PI)) * 2.0
	pl.model.rotation = Vector3(0, PI, 0)
	pilot = Pilot.new()
	pilot.owner_tree = self
	root.add_child(pilot)
	for i in 2:
		await physics_frame

	cam = Camera3D.new()
	cam.name = "DroneCam"
	cam.fov = 55.0
	cam.near = 0.08
	cam.far = 2000.0
	world.add_child(cam)
	cam.current = true

	# --- camera position spline (absolute keys for reveal & pull-back; chase keys are skater-relative) ---
	# reveal: high over the SW Skate Shack / festoon lights, drifting east and descending toward the skater
	pos_keys = [
		[0.0, Vector3(-15.5, 11.5, 27.0)],
		[1.5, Vector3(-9.0, 10.0, 25.0)],
		[3.0, Vector3(-2.0, 7.0, 21.0)],
		[3.6, "chase"],
		[6.6, "chase"],
		[7.6, Vector3(-22.0, 9.0, 8.0)],
		[8.8, Vector3(-17.0, 10.5, 19.0)],
		[10.0, Vector3(-1.0, 14.0, 28.5)],
	]
	look_keys = [
		[0.0, Vector3(-5.0, 0.5, -24.0)],
		[1.5, Vector3(-4.0, 0.5, -22.0)],
		[3.0, Vector3(-1.0, 0.8, -6.0)],
		[3.6, "chase"],
		[6.6, "chase"],
		[7.6, Vector3(-12.0, 1.0, -9.0)],
		[8.8, Vector3(-6.0, 0.5, -10.0)],
		[10.0, Vector3(-3.0, 0.0, -22.0)],
	]

	var flood_g := [3.5, 0.65, 1.8]
	var flood_d := [20.0, 2.6, 6.5]
	var t_start := Time.get_ticks_msec()
	var tc: SkateparkTimeController = park.coastal_env.time_ctrl
	var dusk_npc_done := false
	var min_clear := 99.0
	var clip_frames := 0

	for f in N_FRAMES:
		var t := float(f) / float(FPS)
		# record skater history
		sk_hist.append(pl.global_position)
		hd_hist.append(pl.heading)
		# smoothed skater position / heading (trailing average ~0.35 s)
		var k := mini(8, sk_hist.size())
		var sp := Vector3.ZERO
		var hx := 0.0
		var hz := 0.0
		for j in k:
			var idx := sk_hist.size() - 1 - j
			sp += sk_hist[idx]
			hx += sin(hd_hist[idx])
			hz += cos(hd_hist[idx])
		sp /= float(k)
		var sh := atan2(hx, hz)
		var fwd := Vector3(sin(sh), 0, cos(sh))
		var left := Vector3(cos(sh), 0, -sin(sh))
		# choose the side of the skater that faces the park interior (x ~ -2) when near edges
		var side := 1.0
		var to_center := Vector3(-2.0 - sp.x, 0, -2.0 - sp.z)
		if left.dot(to_center) < 0.0:
			side = -1.0
		# chase: behind-left/right quarter, slightly above, looking ahead of the skater
		var chase_pos := sp - fwd * 3.6 + left * side * 2.9 + Vector3(0, 1.75 + 0.25 * sin(t * 0.9), 0)
		chase_pos.y = maxf(chase_pos.y, sp.y + 1.35)
		var chase_look := sp + fwd * 2.2 + Vector3(0, 0.75, 0)

		# resolve key lists with chase substitution
		var pk: Array = []
		for key in pos_keys:
			pk.append([key[0], chase_pos if typeof(key[1]) == TYPE_STRING else key[1]])
		var lk: Array = []
		for key in look_keys:
			lk.append([key[0], chase_look if typeof(key[1]) == TYPE_STRING else key[1]])
		var cp := _cr(pk, t)
		var cl := _cr(lk, t)
		# blend the spline result with the live chase in the middle so the chase tracks the skater exactly
		var w_chase := _smoothstep(2.9, 3.7, t) * (1.0 - _smoothstep(6.5, 7.3, t))
		cp = cp.lerp(chase_pos, w_chase)
		cl = cl.lerp(chase_look, w_chase)
		cp.y = maxf(cp.y, 1.1)
		cam.global_position = cp
		cam.look_at(cl, Vector3.UP)
		cam.fov = lerpf(55.0, 50.0, _smoothstep(3.0, 4.2, t)) + 6.0 * _smoothstep(7.6, 10.0, t)

		# time of day: golden -> dusk cross transition
		var u := _smoothstep(6.6, 8.2, t)
		tc.set_time_t(lerpf(0.5, 1.0, u))
		for i in park._flood_spots.size():
			(park._flood_spots[i] as SpotLight3D).light_energy = lerpf(flood_g[0], flood_d[0], u)
		for i in park._flood_fills.size():
			(park._flood_fills[i] as OmniLight3D).light_energy = lerpf(flood_g[1], flood_d[1], u)
		for i in park._flood_lens_mats.size():
			(park._flood_lens_mats[i] as StandardMaterial3D).emission_energy_multiplier = lerpf(flood_g[2], flood_d[2], u)
		if u > 0.5 and not dusk_npc_done:
			dusk_npc_done = true
			park.npc_cast.set_park_phase("dusk")
			park.day_phase = "dusk"

		await process_frame
		await RenderingServer.frame_post_draw
		var img := root.get_viewport().get_texture().get_image()
		var path := "%s/frame_%04d.jpg" % [OUT_DIR, f]
		img.save_jpg(path, 0.92)
		var clear := _cam_clearance(cp)
		if clear < 0.5:
			clip_frames += 1
		var p: Vector3 = pl.global_position
		log_lines.append("f=%d t=%.3f cam=(%.2f, %.2f, %.2f) look=(%.2f, %.2f, %.2f) skater=(%.2f, %.2f, %.2f) spd=%.2f lean=%.1f tyaw=%.1f bail=%.2f tod=%.2f clear=%d img=%dx%d" % [f, t, cp.x, cp.y, cp.z, cl.x, cl.y, cl.z, p.x, p.y, p.z, pl.speed, rad_to_deg(pl.husky_skate.deck_lean), rad_to_deg(pl.husky_skate.truck_yaw), pl.bail_t, tc.current_t, int(clear), img.get_width(), img.get_height()])

	var lf := FileAccess.open("/workspace/drone-flyover/capture_log.txt", FileAccess.WRITE)
	lf.store_string("\n".join(log_lines))
	lf.close()
	print("FLYOVER_CAPTURE_DONE frames=%d hidden_canvas_layers=%d clip_frames=%d elapsed_s=%.1f" % [N_FRAMES, hidden, clip_frames, float(Time.get_ticks_msec() - t_start) / 1000.0])
	quit(0)
