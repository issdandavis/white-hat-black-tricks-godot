## Scratch capture script for the World Graphics Kit (not shipped). Usage:
##   xvfb-run -a godot --rendering-driver vulkan --rendering-method forward_plus --path . -s wk_shot.gd -- <shot> <out.png>
extends SceneTree

func _initialize() -> void:
	create_timer(240.0).timeout.connect(quit)
	_run.call_deferred()

func _look(cam: Camera3D, from: Vector3, to: Vector3) -> void:
	cam.global_position = from
	cam.look_at(to, Vector3.UP)

func _props_lineup(out: String, set2 := false) -> void:
	var w := Node3D.new(); root.add_child(w)
	var lit = load("res://world_kit/scripts/world_lighting.gd").new(); w.add_child(lit); lit.mood = 1
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); ground.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.25, 0.22, 0.17); gm.roughness = 1.0; ground.material_override = gm; w.add_child(ground)
	var ids := ["fir_a", "fir_b", "alder", "fern_cluster", "boulder_a", "boulder_b", "trailhead_sign", "footbridge", "sodium_streetlamp"]
	var xs := [-26.0, -15.0, -4.0, 4.0, 8.0, 12.0, 16.0, 23.0, 31.0]
	if set2:
		ids = ["campus_banner_post", "industrial_utility_shed", "wetland_boardwalk_reeds", "ridge_lantern_cairn"]
		xs = [-6.5, -1.0, 5.0, 9.5]
	for k in ids.size():
		var n: Node3D = (load("res://world_kit/props/%s.glb" % ids[k]) as PackedScene).instantiate()
		w.add_child(n); n.position = Vector3(xs[k], 0, 0)
		if ids[k] == "footbridge": n.rotation.y = PI * 0.5
		if ids[k] == "sodium_streetlamp": n.rotation.y = -PI * 0.5
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true; cam.fov = 50
	cam.global_position = Vector3(2, 9, 52); cam.look_at(Vector3(2, 8, 0), Vector3.UP)
	if set2:
		cam.global_position = Vector3(1.5, 2.8, 15.5); cam.look_at(Vector3(1.5, 1.7, 0), Vector3.UP)
	for k in 14:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(out)
	print("STATS shot=props prims=%d" % Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()

func _town_lineup(out: String, which: String) -> void:
	var w := Node3D.new(); root.add_child(w)
	var lit = load("res://world_kit/scripts/world_lighting.gd").new(); w.add_child(lit); lit.mood = 1 if not which.ends_with("n") else 2
	var ground := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(200, 200); ground.mesh = pm
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.25, 0.22, 0.17); gm.roughness = 1.0; ground.material_override = gm; w.add_child(ground)
	var ids := ["town_storefront_brick", "town_corner_shop_clapboard", "town_walkup_apartments", "town_utility_shopfront"]
	var xs := [-24.0, -12.0, 2.0, 18.0]
	var cp := Vector3(-3, 7, 40); var ct := Vector3(-3, 5, 0)
	if which.begins_with("t2"):
		ids = ["hillside_stair_flight", "timber_path_steps", "alley_lane_segment", "alley_dumpster", "utility_box_pair", "alley_lamp", "dead_end_barrier", "sidewalk_segment", "sidewalk_end_ramp"]
		xs = [-14.0, -10.0, -4.0, -4.0, 1.5, 4.5, 9.0, 14.0, 17.0]
		cp = Vector3(1.5, 5.5, 17); ct = Vector3(1.5, 1.3, -1)
	for k in ids.size():
		var n: Node3D = (load("res://world_kit/props/%s.glb" % ids[k]) as PackedScene).instantiate()
		w.add_child(n); n.position = Vector3(xs[k], 0, 0)
		if ids[k] == "alley_dumpster": n.position.z = 3.0
	var cam := Camera3D.new(); w.add_child(cam); cam.current = true; cam.fov = 55
	cam.global_position = cp; cam.look_at(ct, Vector3.UP)
	for k in 14:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(out)
	quit()

func _gy(hm: WKHeightmap, x: float, z: float, up: float) -> Vector3:
	return Vector3(x, hm.height_at(x, z) + up, z)

func _district_shot(shot: String, cam: Camera3D, light, hm: WKHeightmap, fe: Dictionary, pts: Array) -> void:
	var parts := shot.split(":")
	var id := parts[0]
	light.mood = int(parts[1]) if parts.size() > 1 else 1
	cam.fov = 62
	match id:
		"d_campus": _look(cam, _gy(hm, 690, 110, 2.0), _gy(hm, 762, 110, 18.0))
		"d_main": _look(cam, _gy(hm, 0, 108, 2.2), _gy(hm, 56, 124, 9.0))
		"d_industrial": _look(cam, _gy(hm, -46, -384, 2.2), _gy(hm, 60, -436, 12.0))
		"d_woods":
			var i := int(pts.size() * 0.36)
			var p: Array = pts[i]; var q: Array = pts[mini(i + 24, pts.size() - 1)]
			_look(cam, _gy(hm, p[0], p[2], 1.7), _gy(hm, q[0], q[2], 1.0))
		"d_wetland":
			var a := Vector2(-226, -636).lerp(Vector2(-334, -744), 0.42); var b := Vector2(-342, -753)
			_look(cam, Vector3(a.x, maxf(hm.height_at(a.x, a.y), hm.height_at(a.x + 2, a.y + 2)) + 2.3, a.y), Vector3(b.x, -14.0, b.y))
		"d_ridge":
			var o: Dictionary = fe.overlook
			var c := Vector2(o.x, o.z); var vd := (Vector2(60, 40) - c).normalized()
			var f := c - vd * 1.5 + Vector2(vd.y, -vd.x) * 1.2
			_look(cam, _gy(hm, f.x, f.y, 1.6), Vector3(60, -30, 40))

const TOWN_SHOTS := {
	"tw_main": [-34.0, 110.0, 1.7, 70.0, 116.0, 5.0, 62.0],
	"tw_main_far": [-58.0, 112.0, 2.2, 60.0, 116.0, 6.0, 55.0],
	"tw_alley": [57.2, 126.0, 1.7, 58.6, 166.0, 1.0, 66.0],
	"tw_stairs": [608.5, 139.5, 1.7, 622.0, 132.5, 6.0, 66.0],
	"tw_stairs_top": [651.0, 112.0, 1.8, 612.0, 135.0, -2.0, 60.0],
	"tw_deadend": [-38.5, 230.5, 1.9, -60.0, 241.5, -0.8, 66.0],
	"tw_sidewalk": [-72.5, -104.0, 2.0, -65.5, -86.0, 0.3, 66.0],
	"tw_creek": [-58.0, 112.0, 1.7, -150.0, 118.0, -2.0, 60.0],
	"tw_creek_steps": [-162.5, 127.5, 1.6, -172.0, 121.0, -2.6, 66.0],
	"tw_apt": [-20.0, 108.0, 2.0, -20.0, 124.0, 5.5, 60.0],
	"tw_air": [-120.0, 40.0, 70.0, 60.0, 115.0, 0.0, 55.0],
}

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var shot := args[0] if args.size() > 0 else "overview"
	var out := args[1] if args.size() > 1 else "/tmp/wk_%s.png" % shot
	var t0 := Time.get_ticks_msec()
	if shot == "baseline":
		var w0 := Node3D.new(); root.add_child(w0)
		var l0 = load("res://world_kit/scripts/world_lighting.gd").new(); w0.add_child(l0)
		var c0 := Camera3D.new(); w0.add_child(c0); c0.current = true
		for k in 14:
			await process_frame
		print("STATS shot=baseline vmem_MB=%.1f tex_MB=%.1f buf_MB=%.1f" % [Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
		quit()
		return
	if shot.begins_with("t1") or shot.begins_with("t2"):
		await _town_lineup(out, shot)
		return
	if shot == "props" or shot == "props2":
		await _props_lineup(out, shot == "props2")
		return
	var world: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	root.add_child(world)
	print("SCENE_READY_MS ", Time.get_ticks_msec() - t0)
	var cam: Camera3D = world.get_node("Camera")
	cam.set_process(false)
	var light = world.get_node("WorldLighting")
	var hm: WKHeightmap = world.heightmap
	var fe: Dictionary = world.features
	var pts: Array = fe.trail.points_xyz
	if shot.begins_with("tw_"):
		var tp := shot.split(":")
		light.mood = int(tp[1]) if tp.size() > 1 else 1
		var v: Array = TOWN_SHOTS[tp[0]]
		cam.fov = v[6]
		_look(cam, _gy(hm, v[0], v[1], v[2]), _gy(hm, v[3], v[4], v[5]))
		light.apply()
		for k in 16:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_viewport().get_texture().get_image().save_png(out)
		var tb = world.get_node_or_null("TownBuilder")
		print("STATS shot=%s prims=%d draws=%d objs=%d vmem_MB=%.1f tex_MB=%.1f buf_MB=%.1f town=%s" % [shot,
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0,
			str(tb.stats) if tb else "none"])
		quit()
		return
	match shot:
		"overview":
			light.mood = 0
			cam.fov = 60
			_look(cam, Vector3(380, 120, -760), Vector3(-160, 40, 420))
		"trail_golden":
			light.mood = 1
			var i := int(pts.size() * 0.72)
			var p: Array = pts[i]; var q: Array = pts[mini(i + 26, pts.size() - 1)]
			cam.fov = 62
			_look(cam, Vector3(p[0], hm.height_at(p[0], p[2]) + 1.7, p[2]), Vector3(q[0], hm.height_at(q[0], q[2]) + 0.6, q[2]))
		"town_night":
			light.mood = 2
			cam.fov = 64
			var from := Vector3(-50.0, 0, 92.0); from.y = hm.height_at(from.x, from.z) + 1.7
			var to := Vector3(-12.0, 0, 270.0); to.y = hm.height_at(to.x, to.z) + 5.0
			_look(cam, from, to)
		"wetland":
			light.mood = 0
			cam.fov = 60
			var w: Dictionary = fe.wetland
			var f := Vector3(w.x + 90.0, 0, w.z + 70.0); f.y = maxf(hm.height_at(f.x, f.z), w.water_y) + 2.2
			_look(cam, f, Vector3(w.x - 20.0, w.water_y - 2.0, w.z - 20.0))
		"wetland_top":
			light.mood = 0
			var w2: Dictionary = fe.wetland
			_look(cam, Vector3(w2.x + 150.0, 160.0, w2.z + 150.0), Vector3(w2.x, w2.water_y, w2.z))
		"bridge":
			light.mood = 1
			var b: Dictionary = fe.bridge
			var bf := Vector3(b.x + 12.0, 0, b.z + 9.0); bf.y = hm.height_at(bf.x, bf.z) + 1.7
			_look(cam, bf, Vector3(b.x, b.y + 0.5, b.z))
		"trailhead":
			light.mood = 0
			var th: Dictionary = fe.trailhead
			var tf := Vector3(th.x + 9.0, 0, th.z - 7.0); tf.y = hm.height_at(tf.x, tf.z) + 1.7
			_look(cam, tf, Vector3(th.x, th.y + 1.2, th.z))
		"overlook":
			light.mood = 1
			var o: Dictionary = fe.overlook
			var of := Vector3(o.x, o.y + 1.7, o.z)
			_look(cam, of, Vector3(60, 0, 40))
	if shot.begins_with("d_"):
		_district_shot(shot, cam, light, hm, fe, pts)
		var dzm = world.get_node_or_null("DistrictZoneManager")
		if dzm: dzm.snap_to_target()
	for k in 14:
		await process_frame
	await RenderingServer.frame_post_draw
	var dz = world.get_node_or_null("DistrictZoneManager")
	if dz: print("DISTRICT ", dz.current_district(), " ", dz.weights())
	var img := root.get_viewport().get_texture().get_image()
	img.save_png(out)
	var pm := Performance
	print("STATS shot=%s objects=%d prims=%d draws=%d vmem_MB=%.1f tex_MB=%.1f buf_MB=%.1f" % [shot,
		pm.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), pm.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		pm.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), pm.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		pm.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, pm.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0])
	print("TOTAL_MS ", Time.get_ticks_msec() - t0)
	quit()
