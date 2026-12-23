extends SceneTree
## Loads the saved populated scene, runs the live crowd for N seconds of fixed 1/60 s ticks with a
## walking player stand-in pushing up the sidewalk against the flow, logs tiers/states/positions,
## checks grounding / T-pose / clearance, then renders the three 1280x720 stills.
## usage: xvfb-run -a godot --path . --rendering-driver vulkan --script tools/crowd/verify_crowd.gd -- [--secs=5] [--norender] [--shot=hero]

const SHOTS := {"Cam_CrowdHero": "render_crowd_hero.png", "Cam_CrowdSidewalk": "render_crowd_sidewalk_closeup.png", "Cam_CrowdFlow": "render_crowd_flow_overview.png"}

func _init() -> void:
	call_deferred("_run")

func _args() -> Dictionary:
	var d := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=")
			d[kv[0]] = kv[1] if kv.size() > 1 else "1"
	return d

func _run() -> void:
	var a := _args()
	var secs := float(a.get("secs", "5"))
	var scene: PackedScene = load("res://harbor_end_street_populated.tscn")
	var inst := scene.instantiate()
	var mgr = inst.get_node("HarborCrowd")
	mgr.auto_start = false
	get_root().add_child(inst)
	await process_frame
	var frame: Node3D = inst.get_node("CrowdFrame")
	(frame.get_node("Cam_CrowdHero") as Camera3D).current = true
	print("SPAWNED rigged=", mgr.agents.size(), " far=", mgr.far.size(), " spots=", mgr.spots.size())
	# player stand-in walking UP the near sidewalk against the downhill flow
	var player := Node3D.new()
	player.name = "PlayerStandIn"
	frame.add_child(player)
	mgr.player = player
	var pz := -30.0
	for ag in mgr.agents:      # start the stand-in 7 m below a downhill walker on the near sidewalk, so they meet
		if ag.side > 0 and ag.dir < 0 and ag.state_name() == "WALKING" and ag.p.y < 10.0 and ag.p.y > -30.0:
			pz = ag.p.y - 7.0
			print("PLAYER stand-in starts at z=%.1f, walking uphill into %s" % [pz, ag.name])
			break
	var min_player := 99.0
	var min_pair := 99.0
	var min_pole := 99.0
	var bounds_bad := 0
	var steps := int(secs * 60.0)
	var t0 := Time.get_ticks_usec()
	var states_seen := {}
	for i in steps:
		pz += 1.4 / 60.0
		player.position = Vector3(1.4, 0.15, pz)
		mgr.step(1.0 / 60.0)
		for ag in mgr.agents:
			states_seen[ag.state_name()] = true
			if ag.tier < 2:
				min_player = minf(min_player, ag.p.distance_to(Vector2(1.4, pz)))
				for ob in mgr.obstacles:
					min_pole = minf(min_pole, ag.p.distance_to(Vector2(ob.x, ob.y)))
				var b: Vector2 = mgr.walk_bounds(ag.side)
				if ag.p.x < b.x - 0.01 or ag.p.x > b.y + 0.01:
					bounds_bad += 1
		for x in mgr.agents.size():
			for y in range(x + 1, mgr.agents.size()):
				var p1 = mgr.agents[x]; var p2 = mgr.agents[y]
				if p1.tier < 2 and p2.tier < 2:
					var dd: float = p1.p.distance_to(p2.p)
					if dd < 0.55 and i % 30 == 0:
						print("   CLOSE %.2f m: %s (%s) <-> %s (%s)" % [dd, p1.name, p1.state_name(), p2.name, p2.state_name()])
					min_pair = minf(min_pair, dd)
		if i % 60 == 59:
			var st: Dictionary = mgr.stats()
			print("T=%.1fs tier0=%d tier1=%d tier2_far=%d tier2_proxy=%d states=%s" % [(i + 1) / 60.0, st.tier0, st.tier1, st.tier2_far, st.tier2_proxy, str(st.states)])
			for k in [0, 4, 9, 14, 19, 24]:
				if k < mgr.agents.size():
					var ag = mgr.agents[k]
					print("   %-34s tier%d %-14s lane(x=%.2f z=%.2f) v=%.2f clip=%s" % [ag.name, ag.tier, ag.state_name(), ag.p.x, ag.p.y, ag.vel.length(), ag.cur_clip])
	var ms := (Time.get_ticks_usec() - t0) / 1000.0
	var bumps := 0
	for ag in mgr.agents:
		bumps += ag.bumps
	print("SIM %d ticks in %.1f ms (%.3f ms/tick incl. checks) | min agent-agent %.2f m | min agent-player %.2f m | player bumps %d | min pole clearance %.2f m | out-of-bounds samples %d" % [steps, ms, ms / steps, min_pair, min_player, bumps, min_pole, bounds_bad])
	print("STATES_SEEN ", states_seen.keys())
	print("BUDGET ", mgr.budget())
	player.queue_free()
	mgr.player = null
	await process_frame
	if a.has("norender"):
		quit()
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://renders"))
	var only: String = a.get("shot", "")
	for cam_name in SHOTS:
		if only != "" and not cam_name.to_lower().contains(only):
			continue
		var cam := frame.get_node(cam_name) as Camera3D
		cam.current = true
		mgr.simulate(1.0 / 60.0, 45)
		_check_bodies(mgr, cam_name)
		for i in 90:
			await process_frame
		await RenderingServer.frame_post_draw
		var img := get_root().get_texture().get_image()
		var p := ProjectSettings.globalize_path("res://renders/" + SHOTS[cam_name])
		print("RENDER ", cam_name, " ", img.get_size(), " -> ", p, " err=", img.save_png(p))
	quit()

func _check_bodies(mgr, cam_name: String) -> void:
	var st: Dictionary = mgr.stats()
	var frame_inv: Transform3D = mgr.frame.global_transform.affine_inverse()
	var worst_float := -9.0
	var worst_sink := 9.0
	var tpose := 0
	var checked := 0
	for ag in mgr.agents:
		if ag.tier >= 2:
			continue
		var sk: Skeleton3D = ag.skel
		var feet := []
		for b in ["ball_l", "ball_r", "foot_l", "foot_r"]:
			var id := sk.find_bone(b)
			var g: Vector3 = sk.global_transform * sk.get_bone_global_pose(id).origin
			feet.append((frame_inv * g).y - mgr.sidewalk_top_y)
		var lowest: float = minf(minf(feet[0], feet[1]), minf(feet[2] - 0.06, feet[3] - 0.06))
		worst_float = maxf(worst_float, lowest)
		worst_sink = minf(worst_sink, lowest)
		var sh: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("upperarm_r")).origin
		var hr: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hand_r")).origin
		var hl: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hand_l")).origin
		if hr.y > sh.y - 0.2 and hl.y > sh.y - 0.2 and ag.cur_clip != "talk_explain":
			tpose += 1
			print("   TPOSE? ", ag.name, " clip=", ag.cur_clip)
		checked += 1
	print("CHECK %s tier0=%d tier1=%d tier2_far=%d tier2_proxy=%d | rigged checked=%d | lowest-foot range [%.3f, %.3f] m vs sidewalk | t-pose suspects=%d" % [cam_name, st.tier0, st.tier1, st.tier2_far, st.tier2_proxy, checked, worst_sink, worst_float, tpose])
