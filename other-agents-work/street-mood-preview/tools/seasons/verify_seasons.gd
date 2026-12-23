extends SceneTree
## Harbor End 4-season verification (Graphy 2). Loads harbor_end_street_seasons.tscn, warms the live
## crowd up, then for SPRING -> SUMMER -> FALL -> WINTER: apply_season(), simulate 3 s of fixed 1/60 s
## crowd ticks, run layer + prop-attachment checks, and render the hero street camera at 1280x720.
## usage: xvfb-run -a godot --path . --rendering-driver vulkan --script tools/seasons/verify_seasons.gd -- [--debugcams] [--only=0]

const NAMES := ["spring", "summer", "fall", "winter"]

func _init() -> void:
	call_deferred("_run")

func _args() -> Dictionary:
	var d := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=")
			d[kv[0]] = kv[1] if kv.size() > 1 else "1"
	return d

func _sim(mgr, cs, secs: float) -> void:
	for i in int(secs * 60.0):
		mgr.step(1.0 / 60.0)
		cs.tick(1.0 / 60.0)

func _run() -> void:
	var args := _args()
	var scene: PackedScene = load("res://harbor_end_street_seasons.tscn")
	var inst := scene.instantiate()
	var mgr = inst.get_node("Populated/HarborCrowd")
	mgr.auto_start = false
	get_root().add_child(inst)
	await process_frame
	await process_frame
	var ctrl = inst.get_node("HarborSeasonController")
	var cs = inst.get_node("HarborCrowdSeasons")
	var frame: Node3D = inst.get_node("Populated/CrowdFrame")
	var cam := frame.get_node("Cam_CrowdHero") as Camera3D
	cam.current = true
	print("BOUND road_mats=%d walk_mats=%d canopy_meshes=%d canopy_mats=%d shrub_mats=%d petal_meshes=%d windows=%d lenses=%d backdrops=%d snow_hosts=%d lamps=%d sky=%s env=%s" % [ctrl._road_mats.size(), ctrl._walk_mats.size(), ctrl._canopy_meshes.size(), ctrl._canopy_mats.size(), ctrl._shrub_mats.size(), ctrl._petal_meshes.size(), ctrl._window_mats.size(), ctrl._lens_mats.size(), ctrl._backdrop_mats.size(), ctrl._snow_hosts.size(), ctrl._lamps.size(), str(ctrl._sky != null), str(ctrl._env != null)])
	print("SPAWNED rigged=", mgr.agents.size(), " far=", mgr.far.size())
	_sim(mgr, cs, 2.0)
	var order := [0, 1, 2, 3]
	if args.has("only"):
		order = [int(args.only)]
	var total_bad := 0
	for s in order:
		var t0 := Time.get_ticks_usec()
		ctrl.apply_season(s)
		var apply_ms := (Time.get_ticks_usec() - t0) / 1000.0
		var t1 := Time.get_ticks_usec()
		_sim(mgr, cs, 3.0)
		var sim_ms := (Time.get_ticks_usec() - t1) / 1000.0 / 180.0
		var shots := {"Cam_CrowdHero": "render_season_%s.png" % NAMES[s]}
		if args.has("debugcams"):
			shots["Cam_CrowdSidewalk"] = "debug/season_%s_sidewalk.png" % NAMES[s]
		if args.has("propcam"):
			shots["PROP"] = "debug/season_%s_props.png" % NAMES[s]
		var checked := false
		for cn in shots:
			if cn == "PROP":
				_prop_cam(frame, mgr, cs, s)
			else:
				(frame.get_node(cn) as Camera3D).current = true
			for i in 14:
				await process_frame
			if not checked:
				checked = true
				var bad := _check(ctrl, cs, mgr, s)
				total_bad += bad
				print("SEASON %s apply=%.1f ms  sim=%.3f ms/tick (crowd + wardrobe)  props=%s  checks_failed=%d" % [NAMES[s].to_upper(), apply_ms, sim_ms, str(cs.stats()), bad])
			await RenderingServer.frame_post_draw
			var img := get_root().get_texture().get_image()
			var p := ProjectSettings.globalize_path("res://renders/" + shots[cn])
			print("RENDER ", NAMES[s], " ", cn, " ", img.get_size(), " -> ", p, " err=", img.save_png(p))
		cam.current = true
	print("VERIFY_DONE checks_failed_total=", total_bad)
	quit()

func _check(ctrl, cs, mgr, s: int) -> int:
	var bad := 0
	var P: Dictionary = ctrl.PRESETS[s]
	for m in ctrl._canopy_meshes:
		if m.visible != bool(P.canopy):
			bad += 1; print("   FAIL canopy visibility ", m.get_path())
	for m in ctrl._petal_meshes:
		if m.visible != bool(P.petals):
			bad += 1; print("   FAIL petal visibility ", m.get_path())
	var with_snow := 0
	for h in ctrl._snow_hosts:
		if h.next_pass != null: with_snow += 1
	if (with_snow > 0) != (float(P.snow) > 0.0):
		bad += 1; print("   FAIL snow next_pass hosts=", with_snow)
	var road: ShaderMaterial = ctrl._road_mats[0]
	print("   layers: canopy_visible=%s recolor=%.2f petals=%s snow_hosts_on=%d road(wet=%.2f snow=%.2f leaves=%.2f) sun(e=%.2f) lamps=%.1f rain=%s snowfall=%s" % [str(ctrl._canopy_meshes[0].visible), float(P.canopy_recolor), str(ctrl._petal_meshes[0].visible if ctrl._petal_meshes.size() > 0 else false), with_snow, road.get_shader_parameter("wetness"), road.get_shader_parameter("snow_amount"), road.get_shader_parameter("leaf_litter"), ctrl._sun.light_energy, ctrl._lamps[0].light_energy, str(ctrl._rain != null and ctrl._rain.emitting), str(ctrl._snowfall != null and ctrl._snowfall.emitting)])
	# prop attachment checks on visible (tier 0/1) agents
	var umb_checked := 0; var worst_clear := 9.0; var worst_off := 0.0; var worst_grip := 0.0
	var hat_checked := 0; var worst_hat := 0.0
	var feet_lo := 9.0; var feet_hi := -9.0
	var frame_inv: Transform3D = mgr.frame.global_transform.affine_inverse()
	for a in mgr.agents:
		if a.tier >= 2:
			continue
		var R: Dictionary = cs.rig_of(a)
		var sk: Skeleton3D = a.skel
		var head_g: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head")).origin
		var hand_g: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hand_r")).origin
		var low := 9.0
		for b in ["ball_l", "ball_r"]:
			var g: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin
			low = minf(low, (frame_inv * g).y - mgr.sidewalk_top_y)
		feet_lo = minf(feet_lo, low); feet_hi = maxf(feet_hi, low)
		var u: Node3D = R.umbrella
		if u.visible:
			umb_checked += 1
			var apex: Vector3 = u.global_transform * Vector3(0, 0.86, 0)
			var head_top := head_g.y + 0.2
			worst_clear = minf(worst_clear, apex.y - head_top)
			var off := Vector2(apex.x - head_g.x, apex.z - head_g.z).length()
			worst_off = maxf(worst_off, off)
			worst_grip = maxf(worst_grip, u.global_position.distance_to(hand_g))
			if apex.y - head_top < 0.12 or off > 0.42 or u.global_position.distance_to(hand_g) > 0.14:
				bad += 1; print("   FAIL umbrella ", a.name, " clear=%.2f off=%.2f grip=%.2f" % [apex.y - head_top, off, u.global_position.distance_to(hand_g)])
		for key in ["beanie", "cap", "glasses"]:
			var mi: Node3D = R[key]
			if mi.visible:
				hat_checked += 1
				var d: float = mi.global_position.distance_to(head_g)
				worst_hat = maxf(worst_hat, d)
				if d > 0.2:
					bad += 1; print("   FAIL detached ", key, " on ", a.name, " d=%.2f" % d)
	print("   attach: umbrellas_checked=%d min_canopy_over_head=%.2f m max_canopy_offset=%.2f m max_grip_gap=%.3f m | head_props_checked=%d max_head_prop_offset=%.3f m | feet_y[%.3f, %.3f]" % [umb_checked, worst_clear if umb_checked else 0.0, worst_off, worst_grip, hat_checked, worst_hat, feet_lo, feet_hi])
	if feet_lo < -0.05 or feet_hi > 0.08:
		bad += 1; print("   FAIL feet grounding")
	return bad

var _pcam: Camera3D
func _prop_cam(frame: Node3D, mgr, cs, s: int) -> void:
	var keys: Array = [["umbrella"], ["cap", "glasses", "pack"], ["beanie", "scarf"], ["beanie", "scarf", "collar"]][s]
	var best = null
	var best_d := 99.0
	var cam_pos: Vector3 = (frame.get_node("Cam_CrowdHero") as Camera3D).global_position
	for a in mgr.agents:
		if a.tier != 0:
			continue
		var R: Dictionary = cs.rig_of(a)
		var hit := false
		for k in keys:
			if (R[k] as Node3D).visible: hit = true
		if not hit:
			continue
		var d: float = a.global_position.distance_to(cam_pos)
		if d < best_d:
			best_d = d; best = a
	if best == null:
		print("   PROPCAM no agent")
		return
	if _pcam == null:
		_pcam = Camera3D.new()
		_pcam.fov = 40.0
		get_root().add_child(_pcam)
	var fwd: Vector3 = best.model.global_basis.z.normalized()
	var head: Vector3 = best.global_position + Vector3.UP * 1.5
	_pcam.global_position = head + fwd * 2.4 + best.model.global_basis.x.normalized() * -0.8 + Vector3.UP * 0.25
	_pcam.look_at(head + Vector3.UP * 0.05, Vector3.UP)
	_pcam.current = true
	print("   PROPCAM on ", best.name, " state=", best.state_name())
