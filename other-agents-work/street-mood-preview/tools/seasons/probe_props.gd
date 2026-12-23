extends SceneTree
func _init() -> void:
	call_deferred("_run")
func _shot(cam: Camera3D, a, nm: String) -> void:
	var head: Vector3 = a.global_position + Vector3.UP * 1.55
	var fwd: Vector3 = (Vector3(-5.0, head.y, head.z + 1.2) - head).normalized()
	cam.global_position = head + fwd * 2.0 + Vector3.UP * 0.2
	cam.look_at(head + Vector3.UP * 0.1, Vector3.UP)
	cam.current = true
	for i in 12:
		await process_frame
	await RenderingServer.frame_post_draw
	get_root().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://renders/debug/" + nm))
func _run() -> void:
	var inst: Node = load("res://harbor_end_street_seasons.tscn").instantiate()
	var mgr = inst.get_node("Populated/HarborCrowd")
	mgr.auto_start = false
	get_root().add_child(inst)
	await process_frame
	var cs = inst.get_node("HarborCrowdSeasons")
	var ctrl = inst.get_node("HarborSeasonController")
	var cam := Camera3D.new(); cam.fov = 45.0; get_root().add_child(cam)
	for s in [0, 3, 1]:
		ctrl.apply_season(s)
		for i in 60:
			mgr.step(1.0 / 60.0); cs.tick(1.0 / 60.0)
		var key: String = ["umbrella", "glasses", "scarf", "beanie"][s]
		var k := 0
		for a in mgr.agents:
			var R: Dictionary = cs.rig_of(a)
			if a.tier == 0 and (R[key] as Node3D).visible and k < 1:
				k += 1
				if s == 0:
					var u: Node3D = R.umbrella
					print(a.name, " st=", a.state_name(), " umb=", u.global_transform, " canopy_aabb=", (R.canopy as MeshInstance3D).get_aabb(), " vis_tree=", (R.canopy as MeshInstance3D).is_visible_in_tree())
				await _shot(cam, a, "probe_s%d_%d.png" % [s, k])
	quit()
