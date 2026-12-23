extends SceneTree
## Probe: waypoint-follow autopilot for the live skater; logs trajectory.

var world: Node3D
var park: SkatePark
var pl
var lines: Array[String] = []

# path variants via user arg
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

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	root.size = Vector2i(640, 360)
	world = Node3D.new()
	world.name = "ProbeWorld"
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
	for i in 6:
		await physics_frame
	if pl.board_state != "ride":
		pl.board_action()
	pl.global_position = Vector3(3.0, 0.1, 17.6)
	pl.heading = PI
	pl.speed = 2.0
	pl.velocity = Vector3(sin(PI), 0, cos(PI)) * 2.0
	pl.model.rotation = Vector3(0, PI, 0)
	var wp := 1
	var dt := 1.0 / 60.0
	var t := 0.0
	var steer_sign := 1.0
	var args := OS.get_cmdline_user_args()
	if "--flip" in args:
		steer_sign = -1.0
	for step in 60 * 17:
		var p: Vector3 = pl.global_position
		while wp < WPS.size() - 1 and Vector2(p.x - WPS[wp].x, p.z - WPS[wp].z).length() < 2.2:
			wp += 1
		var tgt: Vector3 = WPS[wp]
		var desired := atan2(tgt.x - p.x, tgt.z - p.z)
		var err := wrapf(desired - pl.heading, -PI, PI)
		var s := clampf(err / deg_to_rad(18.0), -1.0, 1.0) * steer_sign
		Input.action_release("move_left")
		Input.action_release("move_right")
		if s > 0.02:
			Input.action_press("move_right", s)
		elif s < -0.02:
			Input.action_press("move_left", -s)
		if pl.speed < 6.2:
			Input.action_press("move_forward")
		else:
			Input.action_release("move_forward")
		await physics_frame
		t += dt
		if true:
			lines.append("%.4f %.3f %.3f %.3f %.4f %.2f %.2f %.2f %.2f %d" % [t, p.x, p.y, p.z, pl.heading, rad_to_deg(pl.husky_skate.deck_lean), rad_to_deg(pl.husky_skate.truck_yaw), pl.speed, pl.bail_t, int(pl._airborne)])
			if false: wp=%d pos=(%.2f, %.2f, %.2f) hd=%.1f err=%.1f spd=%.2f lean=%.1f tyaw=%.1f bail=%.2f air=%s" % [t, wp, p.x, p.y, p.z, rad_to_deg(pl.heading), rad_to_deg(err), pl.speed, rad_to_deg(pl.husky_skate.deck_lean), rad_to_deg(pl.husky_skate.truck_yaw), pl.bail_t, str(pl._airborne)])
	var f := FileAccess.open("/workspace/drone-flyover/probe_traj_a.txt", FileAccess.WRITE)
	f.store_string("\n".join(lines))
	f.close()
	print("PATH_DONE")
	quit(0)
