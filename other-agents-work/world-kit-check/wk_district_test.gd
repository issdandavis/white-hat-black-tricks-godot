## Scratch test (not shipped): fly the camera through all six districts at 25 m/s in each mood with a fixed 60 fps step,
## record the largest per-frame change of every blended Environment value, and print district hits + lamp colours.
## godot --headless --fixed-fps 60 --path . -s wk_district_test.gd
extends SceneTree

func _initialize() -> void:
	create_timer(3000.0).timeout.connect(func(): print("WATCHDOG quit"); quit(2))
	_run.call_deferred()

func _vals(e: Environment, sun: DirectionalLight3D) -> PackedFloat32Array:
	var f := e.fog_light_color; var a := e.ambient_light_color
	return PackedFloat32Array([f.r, f.g, f.b, e.fog_density, e.fog_depth_end / 1000.0, a.r, a.g, a.b, e.ambient_light_energy,
		e.ambient_light_sky_contribution, e.adjustment_saturation, e.adjustment_contrast, e.glow_intensity, sun.light_color.r, sun.light_color.g, sun.light_color.b])

func _run() -> void:
	var world: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	root.add_child(world)
	var cam: Camera3D = world.get_node("Camera"); cam.set_process(false)
	var light = world.get_node("WorldLighting"); var dzm = world.get_node("DistrictZoneManager")
	var hm: WKHeightmap = world.heightmap
	var route := [Vector2(740, 90), Vector2(560, 110), Vector2(60, 40), Vector2(-60, -175), Vector2(40, -430), Vector2(-150, -640),
		Vector2(-372, -794), Vector2(-150, -640), Vector2(-60, -175), Vector2(-41, 161), Vector2(-177, 124), Vector2(-300, 400), Vector2(-414, 802)]
	var names := ["PNW_OVERCAST", "GOLDEN_HOUR", "SODIUM_NIGHT"]
	var hits := {}
	dzm.district_changed.connect(func(id, _n): hits[id] = hits.get(id, 0) + 1)
	for mood in 3:
		light.mood = mood
		cam.global_position = Vector3(route[0].x, hm.height_at(route[0].x, route[0].y) + 3, route[0].y)
		dzm.snap_to_target()
		await process_frame
		var e: Environment = light.env_node.environment
		var prev := _vals(e, light.sun)
		var maxd := PackedFloat32Array(); maxd.resize(prev.size())
		var frames := 0
		for k in range(1, route.size()):
			var a: Vector2 = route[k - 1]; var b: Vector2 = route[k]
			var n := int(a.distance_to(b) / (25.0 / 60.0))
			for s in n:
				var p := a.lerp(b, float(s) / n)
				cam.global_position = Vector3(p.x, hm.height_at(p.x, p.y) + 3, p.y)
				await process_frame
				var v := _vals(e, light.sun)
				for i in v.size(): maxd[i] = maxf(maxd[i], absf(v[i] - prev[i]))
				prev = v; frames += 1
		var worst := 0.0
		for x in maxd: worst = maxf(worst, x)
		print("MOOD %s frames=%d max_per_frame_delta=%.5f per-channel=%s" % [names[mood], frames, worst, str(Array(maxd).map(func(x): return snappedf(x, 0.00001)))])
	cam.global_position = Vector3(40, 3, -430); dzm.snap_to_target(); light.mood = 0; await process_frame
	var e2: Environment = light.env_node.environment
	var d0 := e2.fog_density
	light.mood = 2
	print("MOOD_SWITCH industrial: overcast fog_density %.3f -> night %.3f (expect 0.7*1.35=%.3f), saturation %.3f" % [d0, e2.fog_density, minf(0.7 * 1.35, 1.0), e2.adjustment_saturation])
	print("DISTRICT_HITS ", hits)
	var lamps := {}
	for l in world.get_tree().get_nodes_in_group("wk_sodium_light"):
		var h := (l as Light3D).light_color.to_html(false); lamps[h] = lamps.get(h, 0) + 1
	print("LAMP_COLOURS ", lamps)
	print("GLINTS ", world.get_node("RouteGlint").count())
	quit()
