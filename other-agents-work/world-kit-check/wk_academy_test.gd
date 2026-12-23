## Scratch (not shipped): Dec 10 academy kit checks - props, catalog, screens, origin seeds, cutscene rig, toggles.
extends SceneTree
func _initialize() -> void:
	create_timer(700.0).timeout.connect(func(): print("WATCHDOG"); quit(2))
	_run.call_deferred()

func _aabb(n: Node) -> AABB:
	var out := AABB(); var first := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var a: AABB = m.global_transform * m.get_aabb()
		if first: out = a; first = false
		else: out = out.merge(a)
	return out

func _case(label: String, props: Dictionary) -> Node3D:
	var w: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	for k in props: w.set(k, props[k])
	root.add_child(w)
	for i in 6: await process_frame
	var ac := w.get_node_or_null("AcademySetpiece")
	print("ACADEMY %s node=%s stats=%s cafe_tv=%s nook=%s town=%s foliage=%s" % [label, ac != null, str(ac.stats) if ac else "-",
		ac != null and ac.get_node_or_null("CafeCornerTV") != null, ac != null and ac.get_node_or_null("BackroomNook") != null, w.get_node_or_null("TownBuilder") != null, w.get_node("Foliage").stats])
	return w

func _run() -> void:
	var ids := ["tv_news_monitor", "arcade_cabinet_spy", "backroom_booth_lamp", "origin_locker_trunk"]
	var cat = JSON.parse_string(FileAccess.get_file_as_string("res://world_kit/prop_catalog.json"))
	var bad := []; var byid := {}
	for p in cat.props:
		byid[p.id] = p
		if not (p.license in ["original", "CC0"]): bad.append(p.id)
		if not ResourceLoader.exists("res://world_kit/" + p.glb_path): bad.append("missing:" + p.id)
	print("CATALOG props=%d bad=%s new_present=%s" % [cat.props.size(), bad, ids.all(func(i): return byid.has(i))])
	for id in ids:
		var n: Node3D = (load("res://world_kit/props/%s.glb" % id) as PackedScene).instantiate()
		root.add_child(n); await process_frame
		var a := _aabb(n)
		var bodies := n.find_children("*", "StaticBody3D", true, false).size()
		var shapes := 0
		for cs in n.find_children("*", "CollisionShape3D", true, false):
			if (cs as CollisionShape3D).shape is ConvexPolygonShape3D: shapes += 1
		var tris := 0
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var mesh := (mi as MeshInstance3D).mesh
			for s in mesh.get_surface_count(): tris += mesh.surface_get_array_index_len(s) / 3
		var front := ""
		if id == "tv_news_monitor" or id == "arcade_cabinet_spy":
			front = "screens_dressed=%d" % WKAcademySetpiece.dress_screens(n)
		print("PROP %s min_y=%.3f centre_xz=(%.2f,%.2f) size=%s scale=%s tris=%d convex_shapes=%d bodies=%d %s" % [id, a.position.y, a.get_center().x, a.get_center().z, a.size.snapped(Vector3.ONE * 0.01), n.scale, tris, shapes, bodies, front])
		if id == "origin_locker_trunk":
			for v in [1, 2, "harbor_flats_local"]:
				WKAcademySetpiece.set_origin_variant(n, v)
				var offs := []
				for mi in n.find_children("*", "MeshInstance3D", true, false):
					var m := mi as MeshInstance3D
					for s in m.mesh.get_surface_count():
						var om := m.get_surface_override_material(s)
						var bm := m.mesh.surface_get_material(s)
						if bm and bm.resource_name == "trim_origin": offs.append(om.uv1_offset.y if om else 0.0)
				print("TRUNK variant=%s meta=%s trim_uv_offset_y=%s" % [v, n.get_meta("origin_variant"), offs])
		n.queue_free(); await process_frame
	var seeds := WKAcademySetpiece.load_seeds()
	var dm := WKDistrictMap.load_default(); var hm := WKHeightmap.load_default()
	for o in seeds.origins:
		var sp: Array = o.spawn.xyz
		var cbd := {}
		for c in o.callbacks: cbd[dm.district_at(c.xyz[0], c.xyz[2])] = 1
		print("ORIGIN %s spawn_district=%s want=%s spawn_dy=%.2f callback_districts=%d %s mood=%d" % [o.id, dm.district_at(sp[0], sp[2]), o.starting_district,
			float(sp[1]) - hm.height_at(sp[0], sp[2]), cbd.size(), cbd.keys(), int(o.mood.world_lighting)])
	var w := await _case("default", {})
	var ac = w.get_node("AcademySetpiece")
	var rig = ac.rig
	var A: Node3D = ac.get_node("BackroomNook/SpeakerA"); var B: Node3D = ac.get_node("BackroomNook/SpeakerB")
	var prev := w.get_viewport().get_camera_3d()
	for p in rig.presets():
		var ok: bool = rig.play_shot(p, A, B, 0.0)
		for i in 3: await process_frame
		var cp: Vector3 = rig.camera.global_position
		var inside := cp.x > 46.0 and cp.x < 54.5 and cp.z > 139.0 and cp.z < 147.5
		var fwd: Vector3 = -rig.camera.global_transform.basis.z
		var mid := (A.global_position + B.global_position) * 0.5
		print("RIG %s ok=%s cam=%s inside_nook=%s faces_pair=%.2f current=%s key_energy=%.2f" % [p, ok, cp.snapped(Vector3.ONE * 0.01), inside, fwd.dot((mid - cp).normalized()), rig.camera.current, (rig.practical_light as Light3D).light_energy])
	print("RIG bad_preset=%s" % rig.play_shot(&"nope", A, B))
	rig.stop(); await process_frame
	print("RIG stop restores camera=%s key_energy=%.2f" % [w.get_viewport().get_camera_3d() == prev, (rig.practical_light as Light3D).light_energy])
	var lit = w.get_node("WorldLighting")
	for m in [0, 1, 2]:
		lit.mood = m; lit.apply(); await process_frame
	print("MOODS ok")
	var space := w.get_world_3d().direct_space_state
	for pt in [Vector3(49.2, 3, 142.4), Vector3(50.2, 3, 142.4), Vector3(52.6, 2, 145.4)]:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(pt, pt - Vector3(0, 8, 0)))
		print("RAY %s -> %s y=%.2f" % [pt, (hit.collider as Node).name if hit else "none", hit.position.y if hit else NAN])
	w.queue_free(); await process_frame
	w = await _case("use_academy_kit=false", {"use_academy_kit": false}); w.queue_free(); await process_frame
	w = await _case("use_town_kit=false", {"use_town_kit": false}); w.queue_free(); await process_frame
	w = await _case("placeholder_town=false", {"placeholder_town": false}); w.queue_free(); await process_frame
	w = await _case("use_districts=false", {"use_districts": false}); w.queue_free(); await process_frame
	quit()
