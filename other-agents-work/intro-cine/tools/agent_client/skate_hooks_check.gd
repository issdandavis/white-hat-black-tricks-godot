extends SceneTree
## Dec 9 skate hooks check (no town, no story): builds a tiny skate lab (flat pad, a 5.7 % downhill slab with a wall
## at the bottom, a rail, a 6 m drop) around the real player.gd and checks
##   1. 5.7 % downhill (coast + push) never wall-bails; natural-speed wall hit at the bottom slows, doesn't bail
##   2. ollie apex standing / at 8 m/s is in the grounded band; grind-exit pop the same
##   3. skate_snapshot() has every field + 4 wheels (on and off the board)
##   4. skate events: pop, land, grind_start, grind_end, manual_start, manual_end, bail(wall|drop|sideways|off_rail|stairs)
##   5. SkateClipPlayer: fallback with no manifest (skate_pose intact) + loads a baked Animation from a manifest
##   6. physics engine + same-process determinism of the trajectory and the loose-board (RigidBody) bail
##   godot --headless --path . -s res://tools/agent_client/skate_hooks_check.gd -- --fixed-fps 60
var world: Node3D
var pl
var route: RouteNet
var fails: Array = []
var passes := 0
var events: Array = []

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("SKATE_OK   ", label)
	else:
		fails.append(label)
		print("SKATE_FAIL ", label)

func box(size: Vector3, pos: Vector3, rot := Vector3.ZERO, meta := "") -> StaticBody3D:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	sb.add_child(cs)
	if meta != "":
		sb.set_meta("surface", meta)
	world.add_child(sb)
	sb.position = pos
	sb.rotation = rot
	return sb

func place(pos: Vector3, hd: float, spd: float) -> void:
	pl._end_grind("reset")
	pl._grind_cd = 0.0
	if pl.bail_t > 0.0:
		pl.bail_t = 0.0
	if pl.board_state == "ground":
		pl.pick_up_board()
	pl.global_position = pos
	pl.velocity = Vector3.ZERO
	pl.model.rotation.y = hd
	if pl.board_state != "ride":
		pl.board_action()
	pl.heading = hd
	pl.speed = spd
	pl.velocity = Vector3(sin(hd), 0, cos(hd)) * spd
	pl._was_floor = true
	pl._airborne = false
	pl.manual = false
	await _frames(2)
	pl.heading = hd
	pl.speed = spd

func ev_kinds(from: int) -> Array:
	var out: Array = []
	for e in events.slice(from):
		out.append(e["kind"] + ("(" + e["cause"] + ")" if e.has("cause") else ""))
	return out

func tap(action: String, frames := 2) -> void:
	Input.action_press(action)
	await _frames(frames)
	Input.action_release(action)

func apex_after_pop(spd: float) -> Array:
	await place(Vector3(0, 0.05, -20), 0.0, spd)
	await _frames(6)
	var y0: float = pl.global_position.y
	var n0 := events.size()
	Input.action_press("jump")
	await _frames(1)
	Input.action_release("jump")
	var peak := y0
	for i in 90:
		await _frames(1)
		peak = maxf(peak, pl.global_position.y)
		if pl.is_on_floor() and i > 5:
			break
	await _frames(3)
	var pop_speed := -1.0
	for e in events.slice(n0):
		if e["kind"] == "pop":
			pop_speed = e["speed"]
	return [peak - y0, pop_speed, ev_kinds(n0)]

func _initialize() -> void:
	load("res://scripts/main.gd").setup_input()
	print("SKATE engine=", ProjectSettings.get_setting("physics/3d/physics_engine"), " server=", PhysicsServer3D.get_class(),
		" gravity=", ProjectSettings.get_setting("physics/3d/default_gravity"), " ticks=", Engine.physics_ticks_per_second,
		" render=", RenderingServer.get_current_rendering_method())
	world = Node3D.new()
	world.name = "SkateLab"
	root.add_child(world)
	route = RouteNet.new()
	world.add_child(route)
	# flat pad (x -40..40, z -60..60), top y = 0
	box(Vector3(80, 1, 120), Vector3(0, -0.5, 0))
	# wall at the pad's west side for flat wall tests (face at x = -30)
	box(Vector3(1, 3, 40), Vector3(-30.5, 1.5, 30))
	# rail on the pad: x 10 .. 10, z 20 .. 32, top 0.5
	route.add(Vector3(10, 0.5, 20), Vector3(10, 0.5, 32), "rail", false)
	# 5.7 % downhill slab: x = 200, top surface descends along +z from y 12 over 200 m run; wall at the bottom
	var grade := 0.057
	var ang := atan(grade)
	var run := 200.0
	var L := run / cos(ang)
	var mid := Vector3(200, 12.0 - grade * run * 0.5, run * 0.5)
	box(Vector3(8, 0.4, L), mid - Vector3(0, 0.2 / cos(ang), 0), Vector3(ang, 0, 0))
	box(Vector3(8, 1, 20), Vector3(200, -0.5 + 0.6, run + 10.0))       # run-out at y 0.6 (bottom of the slope)
	box(Vector3(8, 3, 1), Vector3(200, 2.1, run + 14.0))                # wall 14 m past the bottom
	# 6 m drop: platform at x = -200 top y 6, lands on a pad at y 0 (left half tagged "stairs" for the reserved cause)
	box(Vector3(10, 1, 10), Vector3(-200, 5.5, 0))
	box(Vector3(30, 1, 30), Vector3(-200, -0.5, 20))
	box(Vector3(30, 1, 30), Vector3(-240, -0.5, 20), Vector3.ZERO, "stairs")
	box(Vector3(10, 1, 10), Vector3(-240, 5.5, 0))
	pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0, 0.1, -20)
	world.add_child(pl)
	pl.route = route
	pl.skate_event.connect(func(k, e): events.append(e))
	await _frames(10)
	print("SKATE model=", pl.model.get_class(), " hero=", pl.model is HeroModel, " skate_clips=", pl.skate_clips != null)

	# ---------------- 2. ollie apex ----------------
	var a0: Array = await apex_after_pop(0.0)
	var a8: Array = await apex_after_pop(8.3)
	var old0: float = pow(5.4, 2) / (2.0 * pl.gravity)
	var old8: float = pow(5.4 + 0.05 * 8.0, 2) / (2.0 * pl.gravity)
	print("SKATE_APEX standing=%.3f m  rolling=%.3f m at pop speed %.2f m/s  (old constants: %.2f / %.2f m; predicted new %.3f / %.3f)" % [a0[0], a8[0], a8[1], old0, old8, pl.ollie_apex(0.0), pl.ollie_apex(8.0)])
	ok(a0[0] >= 0.55 and a0[0] <= 0.70, "ollie apex standing %.3f m in 0.55-0.70" % a0[0])
	ok(a8[0] >= 0.70 and a8[0] <= 0.90 and absf(a8[1] - 8.0) < 0.6, "ollie apex at %.2f m/s %.3f m in 0.70-0.90" % [a8[1], a8[0]])
	ok("pop" in a0[2] and "land" in a8[2], "pop + land events on an ollie (%s)" % [a8[2]])

	# ---------------- 3. snapshot ----------------
	await place(Vector3(0, 0.05, -20), 0.0, 3.0)
	await _frames(5)
	var s: Dictionary = pl.skate_snapshot()
	var keys := ["pos", "vel", "speed", "heading", "state", "surface", "floor_normal", "wheels", "grinding", "manual", "air_t", "takeoff_y", "trick_text"]
	var missing := keys.filter(func(k): return not s.has(k))
	ok(missing.is_empty(), "skate_snapshot has all %d fields (missing %s)" % [keys.size(), missing])
	var wg := 0
	for w in s["wheels"]:
		if w["grounded"] and w["pos"] is Array and w["n"] is Array:
			wg += 1
	ok(s["wheels"].size() == 4 and wg == 4 and s["state"] == "ride" and s["surface"] == "paved", "4 wheels grounded on the pad (%d/4, state %s, surface %s)" % [wg, s["state"], s["surface"]])
	print("SKATE_SNAPSHOT ", JSON.stringify(s))

	# ---------------- 4. manual + grind events ----------------
	var n0 := events.size()
	Input.action_press("manual")
	await _frames(50)
	Input.action_release("manual")
	await _frames(3)
	ok("manual_start" in ev_kinds(n0) and "manual_end" in ev_kinds(n0), "manual_start / manual_end (%s)" % [ev_kinds(n0)])
	# grind: come in above the rail (as the town smoke does)
	await place(Vector3(10, 0.9, 20.5), 0.0, 6.0)
	pl.velocity = Vector3(0, -0.5, 6.0)
	pl._was_floor = false
	n0 = events.size()
	await _frames(4)
	var grinding_now: bool = not pl.grinding.is_empty()
	var sg: Dictionary = pl.skate_snapshot()
	await _frames(20)
	Input.action_press("jump")
	await _frames(1)
	Input.action_release("jump")
	var gpeak: float = pl.global_position.y
	var gy0: float = 0.52
	for i in 60:
		await _frames(1)
		gpeak = maxf(gpeak, pl.global_position.y)
	ok(grinding_now and sg["state"] == "grind" and not sg["grinding"].is_empty(), "grind snapshot state=%s" % sg["state"])
	var gk := ev_kinds(n0)
	ok("grind_start" in gk and "grind_end" in gk and "pop" in gk, "grind_start / grind_end / pop from the rail (%s)" % [gk])
	print("SKATE_GRIND_POP apex above rail %.3f m (was 4.6 m/s flat -> %.2f m)" % [gpeak - gy0, 4.6 * 4.6 / (2.0 * pl.gravity)])

	# ---------------- 1. downhill 5.7 % ----------------
	# a) coast from rest, b) push hard then coast; no walls on the slab -> no bail; count any wall-like contact
	var res := {}
	for mode in ["coast", "push"]:
		await place(Vector3(200, 12.3, 1.0), 0.0, 0.0)
		n0 = events.size()
		var vmax := 0.0
		var t_over := 0.0
		var wallish := 0
		var wheels_ok := 0
		var ticks := 0
		if mode == "push":
			Input.action_press("move_forward")
			Input.action_press("run")
		while pl.global_position.z < run - 2.0 and ticks < 60 * 90:
			await _frames(1)
			ticks += 1
			if mode == "push" and ticks == 60 * 8:
				Input.action_release("move_forward")
				Input.action_release("run")
			vmax = maxf(vmax, pl.speed)
			if ticks % 300 == 0:
				print("SKATE_DH_TRACE %s t=%.0fs pos=%s speed=%.2f state=%s fn=%s" % [mode, ticks / 60.0, pl.global_position, pl.speed, pl.board_state, pl.get_floor_normal()])
			if pl.speed > 6.5:
				t_over += 1.0 / 60.0
			for i in pl.get_slide_collision_count():
				var nn: Vector3 = pl.get_slide_collision(i).get_normal()
				if absf(nn.y) < 0.4:
					wallish += 1
			var g := 0
			for w in pl.wheels:
				if w["grounded"]:
					g += 1
			if g == 4:
				wheels_ok += 1
		Input.action_release("move_forward")
		Input.action_release("run")
		var k := ev_kinds(n0)
		var bails := k.filter(func(x): return x.begins_with("bail"))
		res[mode] = {"vmax": vmax, "end_speed": pl.speed, "t_over_6_5": t_over, "wallish": wallish, "bails": bails, "ticks": ticks, "wheels4": float(wheels_ok) / maxf(ticks, 1)}
		print("SKATE_DOWNHILL %s: %.1f s, end speed %.2f m/s, max %.2f, %.1f s above 6.5 m/s, wall-like contacts %d, bails %s, 4 wheels grounded %.0f%% of ticks, floor_normal %s" % [mode, ticks / 60.0, pl.speed, vmax, t_over, wallish, bails, 100.0 * res[mode]["wheels4"], pl.skate_snapshot()["floor_normal"]])
		ok(bails.is_empty() and wallish == 0 and pl.board_state == "ride", "5.7%% downhill (%s): no bail, no wall-like contact" % mode)
	ok(absf(res["coast"]["end_speed"] - 6.5) < 0.35, "coast reaches ~terminal 6.5 m/s on 5.7%% (%.2f)" % res["coast"]["end_speed"])
	# c) roll on into the wall at the bottom at the natural speed (no push): old rule (total > 6.5) vs new
	await _frames(1)
	var before_wall: float = pl.speed
	n0 = events.size()
	for i in 240:
		await _frames(1)
		if pl.speed < 3.0 or pl.bail_t > 0.0:
			break
	var kw := ev_kinds(n0)
	print("SKATE_WALL_BOTTOM approach %.2f m/s -> after %.2f m/s, events %s (old rule: total speed > 6.50 -> would have bailed: %s)" % [before_wall, pl.speed, kw, before_wall > 6.5])
	ok(not kw.any(func(x): return x.begins_with("bail")) and pl.speed < before_wall * 0.5, "wall at the bottom of the 5.7%% run hit at %.2f m/s slows, no bail" % before_wall)

	# ---------------- wall bail threshold on the flat ----------------
	var wall_cases := [[6.9, PI * 1.5, false], [8.0, PI * 1.5, true], [9.0, PI * 1.5 - deg_to_rad(52), false]]
	for wc in wall_cases:
		await place(Vector3(-24, 0.05, 30), wc[1], wc[0])
		n0 = events.size()
		for i in 90:
			await _frames(1)
			if pl.bail_t > 0.0 or pl.speed < 2.5:
				break
		var kk := ev_kinds(n0)
		var bailed := "bail(wall)" in kk
		ok(bailed == wc[2], "flat wall at %.1f m/s, %.0f deg off head-on: bail=%s (want %s)" % [wc[0], rad_to_deg(absf(wc[1] - PI * 1.5)), bailed, wc[2]])
		await _frames(130)

	# ---------------- other bail causes ----------------
	# drop: roll off a 6 m platform
	for spot in [[-200.0, "drop"], [-240.0, "stairs"]]:
		await place(Vector3(spot[0], 6.05, -2), 0.0, 6.0)
		n0 = events.size()
		for i in 150:
			await _frames(1)
			if pl.bail_t > 0.0:
				break
		ok(("bail(%s)" % spot[1]) in ev_kinds(n0), "roll off 6 m -> bail(%s) (%s)" % [spot[1], ev_kinds(n0)])
		await _frames(130)
	# sideways: ollie at speed, turn the board 90 deg in the air
	await place(Vector3(20, 0.05, -40), 0.0, 6.0)
	n0 = events.size()
	await tap("jump", 1)
	await _frames(3)
	pl.heading += PI / 2
	for i in 80:
		await _frames(1)
		if pl.bail_t > 0.0:
			break
	ok("bail(sideways)" in ev_kinds(n0), "sideways landing -> bail(sideways) (%s)" % [ev_kinds(n0)])
	await _frames(130)
	# off_rail: pop off the rail, land 90 deg off
	await place(Vector3(10, 0.9, 20.5), 0.0, 6.0)
	pl.velocity = Vector3(0, -0.5, 6.0)
	pl._was_floor = false
	await _frames(6)
	n0 = events.size()
	await tap("jump", 1)
	await _frames(3)
	pl._grind_cd = 3.0          # don't let him re-catch the rail on the way down
	pl.heading += PI / 2
	for i in 80:
		await _frames(1)
		if pl.bail_t > 0.0:
			break
	ok("bail(off_rail)" in ev_kinds(n0), "sideways landing after a grind -> bail(off_rail) (%s)" % [ev_kinds(n0)])
	await _frames(130)
	# loose board determinism (same process): two identical forced bails
	var board_end: Array = []
	for rep in 2:
		await place(Vector3(-10, 0.05, -40), 0.0, 7.0)
		seed(4242)
		pl.bail("determinism", "forced")
		await _frames(120)
		board_end.append(pl.loose_board.global_position if pl.loose_board else Vector3.ZERO)
		await _frames(20)
	print("SKATE_RIGID board after bail #1 %s  #2 %s  diff %.6f m" % [board_end[0], board_end[1], board_end[0].distance_to(board_end[1])])
	pl.pick_up_board()

	# off the board: snapshot still complete, wheels report not grounded
	var so: Dictionary = pl.skate_snapshot()
	ok(so["wheels"].size() == 4 and not so["wheels"].any(func(w): return w["grounded"]) and so["state"] == "carry", "off-board snapshot: 4 wheels, none grounded, state %s" % so["state"])

	# ---------------- 5. SkateClipPlayer ----------------
	var hm := HeroModel.new()
	hm.hero = "jules"
	world.add_child(hm)
	hm.build()
	ok(hm.skate_clips != null and hm.skate_clips.names().is_empty() and hm.skate_clips.errors.is_empty(), "fallback: no skate_clips.json -> 0 clips, no errors")
	ok(hm.play_trick("ollie", {"vy": 3.5}) == false, "fallback: play_trick returns false")
	for i in 10:
		hm.skate_pose(1.0 / 60.0, 0.3, 0.2, 0.0)
	ok(String(hm._ap.current_animation) == "jules_skate_push", "fallback: skate_pose still drives jules_skate_push (%s)" % hm._ap.current_animation)
	# bake a test clip on the real rig: pelvis roll over 0.4 s, plus a broken clip and a missing one
	var dir := "user://skate_hooks_check"
	DirAccess.make_dir_recursive_absolute(dir)
	var rootn: Node = hm._ap.get_node(hm._ap.root_node)
	var skel_path := String(rootn.get_path_to(hm._skel))
	var an := Animation.new()
	an.length = 0.4
	var t := an.add_track(Animation.TYPE_ROTATION_3D)
	an.track_set_path(t, NodePath(skel_path + ":pelvis"))
	an.rotation_track_insert_key(t, 0.0, Quaternion.IDENTITY)
	an.rotation_track_insert_key(t, 0.2, Quaternion(Vector3.FORWARD, 0.6))
	an.rotation_track_insert_key(t, 0.4, Quaternion.IDENTITY)
	ResourceSaver.save(an, dir + "/jules_test_ollie.res")
	var bad := Animation.new()
	bad.length = 0.3
	var tb := bad.add_track(Animation.TYPE_ROTATION_3D)
	bad.track_set_path(tb, NodePath("NoSuchNode/Skel:nobone"))
	bad.rotation_track_insert_key(tb, 0.0, Quaternion.IDENTITY)
	ResourceSaver.save(bad, dir + "/bad_rig.res")
	var man := {"version": 1, "clips": {
		"ollie": {"res": dir + "/jules_test_ollie.res", "heroes": ["jules"], "loop": false, "blend": 0.0, "scale_by": {"param": "vy", "ref": 3.5}},
		"wrong_rig": {"res": dir + "/bad_rig.res"},
		"not_baked": {"res": dir + "/nope.res"},
		"mara_only": {"res": dir + "/jules_test_ollie.res", "heroes": ["mara"]}}}
	var f := FileAccess.open(dir + "/skate_clips.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(man))
	f.close()
	var nload: int = hm.skate_clips.setup(hm._ap, "jules", dir + "/skate_clips.json")
	print("SKATE_CLIPS loaded=%d names=%s errors=%s" % [nload, hm.skate_clips.names(), hm.skate_clips.errors])
	ok(nload == 1 and hm.skate_clips.errors.size() == 2 and hm._ap.has_animation("skate/ollie"), "manifest: 1 baked clip loaded into the AnimationPlayer (skate/ollie), 2 rejected with reasons")
	var bi: int = hm._skel.find_bone("pelvis")
	ok(hm.play_trick("ollie", {"vy": 3.5}) == true and hm.skate_clips.is_playing(), "play_trick('ollie') starts the baked clip")
	var max_roll := 0.0
	var frames_playing := 0
	for i in 40:
		hm.skate_pose(1.0 / 60.0, 0.3, 0.0, 0.0)
		if hm.skate_clips.is_playing():
			frames_playing += 1
			max_roll = maxf(max_roll, hm._skel.get_bone_pose_rotation(bi).get_angle())
	ok(frames_playing >= 22 and frames_playing <= 26 and max_roll > 0.4, "baked clip plays ~0.4 s through skate_pose (%d frames, pelvis peak %.2f rad)" % [frames_playing, max_roll])
	ok(not hm.skate_clips.is_playing() and String(hm._ap.current_animation) == "jules_skate_push", "after the clip, skate_pose falls back to jules_skate_push (%s)" % hm._ap.current_animation)
	hm.play_trick("ollie", {"vy": 7.0})
	ok(absf(float(hm.skate_clips.log_plays[-1][1]) - 0.5) < 0.01, "scale_by vy: double pop height -> half speed (%.2f)" % hm.skate_clips.log_plays[-1][1])
	hm.clear_skate_pose()
	ok(not hm.skate_clips.is_playing(), "clear_skate_pose stops a baked clip")

	# ---------------- summary ----------------
	var h := 0
	for e in events:
		h = hash([h, e["kind"], e["pos"], e.get("cause", "")])
	print("SKATE_EVENTS total=%d kinds=%s hash=%d" % [events.size(), _uniq(events), h])
	print("SKATE_HOOKS_CHECK %s %d/%d" % ["PASS" if fails.is_empty() else "FAIL", passes, passes + fails.size()])
	for x in fails:
		print("  failed: ", x)
	quit(0 if fails.is_empty() else 1)

func _uniq(evs: Array) -> Array:
	var u: Array = []
	for e in evs:
		var k: String = e["kind"] + ("(" + e["cause"] + ")" if e.has("cause") else "")
		if not k in u:
			u.append(k)
	return u
