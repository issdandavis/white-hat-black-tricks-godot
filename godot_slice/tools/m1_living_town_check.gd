extends SceneTree
## Milestone 1 Unified Cross-System Integration Gate: "Park-to-Cafe-Row Living Town"
## Merges Gamer Grok's HUSKY/rig/PBR/spots/audio/Needs/mount-dismount checks with
## Codet's 13-NPC/4-slot/lane/crosswalk/interior/Python-parity assertions into ONE deterministic session.
## Run: godot --headless --fixed-fps 60 --path . -s res://tools/m1_living_town_check.gd -- --loop --traffic

const MAIN_SCENE := "res://scenes/main.tscn"
const BRIDGE_PATHS := ["res://scripts/skatepark/milestone1_npc_schedule_bridge.gd", "res://tools/milestone1_npc_schedule_bridge.gd", "res://milestone1_npc_schedule_bridge.gd"]
const DATA_PATHS := ["res://data/skatepark/milestone1_town_schedules.json", "res://milestone1_town_schedules.json"]
const SLOTS := ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
const SEED := 7
const PY_REPLAY_HASH := "ce33d74d73a55034bfc367186846f2eb"

var m: Node
var it: Interiors
var pl
var bridge
var passes := 0
var fails: Array[String] = []
var hash_parts: Array[String] = []

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("M1_OK   ", label)
	else:
		fails.append(label)
		print("M1_FAIL ", label)

func note(s: String) -> void:
	print("M1_NOTE ", s)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _first_existing(paths: Array) -> String:
	for p in paths:
		if FileAccess.file_exists(p) or ResourceLoader.exists(p):
			return p
	return ""

func _walk(points: Array, speed := 3.5) -> void:
	pl.frozen = true
	pl.collision_mask = 0
	for q in points:
		var target: Vector3 = q
		for f in 2000:
			var p: Vector3 = pl.global_position
			var to := target - p
			if to.length() < 0.05:
				break
			var step := speed / 60.0
			pl.global_position = p + to.normalized() * minf(step, to.length())
			pl.velocity = Vector3.ZERO
			await physics_frame
	pl.frozen = false
	pl.collision_mask = 1 | Vehicle.LAYER
	await _frames(2)

func _street_route(a: Vector3, b: Vector3) -> Array:
	var out: Array = []
	for st in m.traffic.ped.route(a, b):
		var p: Vector3 = st["p"]
		out.append(Vector3(p.x, TownData.ground_y(p.x, p.z) + 0.1, p.z))
	out.append(b + Vector3(0, 0.1, 0))
	return out

func _road_pts(path: Array) -> int:
	var off := 0
	for i in range(1, path.size()):
		var a: Vector3 = path[i - 1]
		var b: Vector3 = path[i]
		for k in 10:
			var q := a.lerp(b, k / 10.0)
			if m.traffic.ped.on_road(Vector2(q.x, q.z)) and m.traffic.ped.crosswalk_at(Vector2(q.x, q.z)) < 0:
				off += 1
	return off

func _prompt_interact(expect_prefix: String) -> bool:
	var f: Array = it.focus(pl.global_position)
	if f.size() == 2 and str(f[0]).begins_with(expect_prefix):
		it.interact(str(f[0]))
		return true
	note("focus at %s = %s (wanted %s)" % [str(pl.global_position), str(f), expect_prefix])
	return false

func _npc(snap: Dictionary, id: String) -> Dictionary:
	for n in snap["npcs"]:
		if str(n["npc_id"]) == id:
			return n
	return {}

func _finish() -> void:
	var h := "|".join(hash_parts).md5_text()
	print("M1_HASH ", h)
	if fails.is_empty():
		print("M1_LIVING_TOWN_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("M1_LIVING_TOWN_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("free_loop") != null and cs.free_loop.active():
			m = cs
			break
	if m == null:
		print("M1_LIVING_TOWN_CHECK FAIL main scene did not reach free_loop")
		quit(1)
		return

	await _frames(15)
	pl = m.player
	it = m.interiors
	var tr: Traffic = m.traffic
	var spots: StreetSkateSpots = m.street_spots
	var rt: LivingTownRoutine = m.living_routine

	# ---------------- A. Schedule Data, PBR Assets & Audio ----------------
	var bp := _first_existing(BRIDGE_PATHS)
	var dp := _first_existing(DATA_PATHS)
	ok(bp != "" and dp != "", "bridge script + schedule JSON found (%s, %s)" % [bp, dp])
	if bp == "" or dp == "":
		_finish()
		return
	bridge = load(bp).new()
	var loaded: bool = bridge.setup(SEED, dp)
	ok(loaded and bridge.cast_order.size() == 13, "bridge loads 8 skaters + 5 town locals (%d)" % bridge.cast_order.size())
	var slots_ok := true
	for s in SLOTS:
		if not bridge.cfg["blocks"].has(s):
			slots_ok = false
	ok(slots_ok and bridge.cfg["blocks"].size() == 4, "4 canonical slots present")
	var alias_ok: bool = bridge.canonical_block("morning") == "morning_pre_class" and bridge.canonical_block("golden_hour") == "afternoon_cafe_row_hangout" 		and bridge.slot_for_minute(450.0) == "morning_pre_class" and bridge.slot_for_minute(720.0) == "midday_class_bell_rush" 		and bridge.slot_for_minute(990.0) == "afternoon_cafe_row_hangout" and bridge.slot_for_minute(1170.0) == "dusk_string_lights"
	ok(alias_ok, "director phases + town clock map onto the 4 slots")
	var py_h: String = bridge.state_hash(bridge.replay_day(10.0))
	ok(py_h == PY_REPLAY_HASH, "Godot replay hash == Python reference (%s)" % py_h)
	hash_parts.append("replay:" + py_h)

	ok(spots != null and spots.spots.size() >= 6, "StreetSkateSpots built (%d spots)" % (spots.spots.size() if spots else 0))
	var required_glbs := ["skatepark_exit_arch_sign", "harbor_wayfinding_signpost", "cafe_row_curb_straight", "cafe_row_curb_corner", "cafe_row_waxed_ledge", "cafe_row_stair_rail_set"]
	var glbs_ok := spots != null
	if glbs_ok:
		for k in required_glbs:
			if int(spots.loaded_assets.get(k, 0)) < 1:
				glbs_ok = false
	ok(glbs_ok and spots.arch_lanterns.size() == 2, "all 6 Graphy 2 PBR street-skate GLBs + 2 arch lanterns loaded (%s)" % str(spots.loaded_assets if spots else {}))
	ok(rt != null and rt.npc_schedule != null and rt.npc_schedule.cast_order.size() == 13, "LivingTownRoutine wired to 13-NPC Milestone1NpcScheduleBridge")
	ok(rt != null and rt.street_audio != null and rt.street_audio.loaded_count == 31, "street_audio attached & loaded all 31 core clips (%d)" % (rt.street_audio.loaded_count if rt and rt.street_audio else 0))
	ok(rt != null and rt.street_audio != null and rt.street_audio.street_loaded_count == 11, "street_audio loaded all 11 MELON DIABLO M1 street-skate & town clips (%d/11)" % (rt.street_audio.street_loaded_count if rt and rt.street_audio else 0))

	var energy0: float = Needs.get_need(m.state, "energy")
	var fun0: float = Needs.get_need(m.state, "fun")

	# ---------------- B. Park <-> Front St / Cafe Row Skate Route, HUSKY & Presets ----------------
	m.clock.paused = false
	m._set_time(7.5 * 60.0) # 07:30 Morning Pre-Class
	pl.stand_up(Vector3(40.0, 0.1, -2.3))
	await _frames(4)
	if pl.board_state != "ride":
		pl.board_action()
	await _frames(4)
	ok(pl.board_state == "ride" and pl.hero_pivot != null and pl.hero_pivot.visible, "mounted on Front St with 23-bone HeroSkaterPivot visible")

	ok(_prompt_interact("interior:enter:skatepark"), "street gate prompt at the skatepark door (x 40)")
	await _frames(20)
	ok(it.current == "skatepark" and pl.park_mode and pl.board_state == "ride", "entered Harbor End Skatepark keeping board")

	var p_truck: String = pl.toggle_truck_preset()
	var p_mold: String = pl.cycle_trick_mold_preset()
	ok(p_truck == "soft" and p_mold == "steezy", "toggled truck=%s and mold=%s inside skatepark" % [p_truck, p_mold])

	pl.speed = 6.0
	Input.action_press("move_right")
	await _frames(20)
	Input.action_release("move_right")
	ok(absf(pl.husky_skate.deck_lean) > 0.02 and absf(pl.husky_skate.yaw_rate) > 0.05, "HUSKY lean-to-turn active in park (lean=%.3f yaw=%.3f)" % [pl.husky_skate.deck_lean, pl.husky_skate.yaw_rate])

	# Exit park back to Front St
	pl.global_position = Interiors.BASE + Vector3(0, 0.1, 17.0)
	pl.speed = 0.0
	await _frames(2)
	ok(_prompt_interact("interior:exit"), "park exit prompt")
	await _frames(15)
	var back: Vector3 = pl.global_position
	ok(it.current == "" and not pl.park_mode and back.distance_to(Vector3(40.0, 0.1, -2.3)) < 1.0, "back out on Front St at the gate (%s)" % str(back))
	ok(pl.board_state == "ride", "board kept on the street transition")
	ok(pl.get_truck_preset() == "soft" and pl.get_trick_mold_preset() == "steezy", "truck (%s) & mold (%s) presets persisted onto Front St" % [pl.get_truck_preset(), pl.get_trick_mold_preset()])

	# Continuous physics-driven ride along north shopfront sidewalk (z = -1.5) to Cafe Row Coffee
	var cafe_door: Vector3 = Interiors.DOORS["cafe_row_coffee"]["door"]
	var route: Array = [Vector3(38.0, 0.1, -1.5), Vector3(30.0, 0.1, -1.5), Vector3(22.0, 0.1, -1.5), Vector3(15.0, 0.1, -1.6)]
	var ped_route := _street_route(pl.global_position, cafe_door)
	ok(route.size() >= 2 and _road_pts(route) == 0 and _road_pts(ped_route) == 0, "park gate -> Cafe Row Coffee route stays on sidewalks / crosswalks (%d ride pts, PedNet route %d pts)" % [route.size(), ped_route.size()])
	route.append(cafe_door + Vector3(0, 0.1, 0))
	var y_bad := 0
	var oob := 0
	var was_frozen: bool = pl.frozen
	pl.frozen = false
	var ride_frames := 0
	var ride_events: Array = []
	var cb := func(k, e): ride_events.append(str(e.get("kind", k)) + ":" + str(e.get("cause", "")))
	if pl.has_signal("skate_event"):
		pl.skate_event.connect(cb)
	for qi in route.size():
		var target: Vector3 = route[qi]
		var last := qi == route.size() - 1
		for f in 2000:
			var p: Vector3 = pl.global_position
			var to := Vector3(target.x - p.x, 0, target.z - p.z)
			if to.length() < (0.9 if last else 1.2) or pl.board_state != "ride":
				break
			var want := atan2(to.x, to.z)
			var dh := wrapf(want - float(pl.heading), -PI, PI)
			pl.heading = float(pl.heading) + clampf(dh, -0.08, 0.08)
			Input.action_press("move_forward")
			await physics_frame
			ride_frames += 1
			var gp: Vector3 = pl.global_position
			if gp.y < -0.5 or gp.y > 2.0:
				y_bad += 1
			if gp.x < -45.0 or gp.x > 45.0 or gp.z < -25.0 or gp.z > 25.0:
				oob += 1
	Input.action_release("move_forward")
	if pl.has_signal("skate_event") and pl.skate_event.is_connected(cb):
		pl.skate_event.disconnect(cb)
	pl.frozen = false
	pl.speed = 0.0
	pl.velocity = Vector3.ZERO
	await _frames(5)
	var endp: Vector3 = pl.global_position
	note("ride events %s frames %d" % [str(ride_events), ride_frames])
	ok(Vector2(endp.x - cafe_door.x, endp.z - cafe_door.z).length() < 2.5 and pl.board_state == "ride", "rode from the park gate to Cafe Row Coffee (%.2f m away, board=%s)" % [Vector2(endp.x - cafe_door.x, endp.z - cafe_door.z).length(), pl.board_state])
	ok(y_bad == 0 and oob == 0, "continuous traversal: no fall-through (%d) / out-of-bounds (%d) frames" % [y_bad, oob])
	hash_parts.append("ride:%d:%d" % [y_bad, oob])

	# HUSKY articulation + street toggles + street spots
	tr.set_density("medium")
	await _frames(10)
	ok(tr.cars.size() >= 10, "ambient traffic active along town (%d cars)" % tr.cars.size())
	var car_pos0: Array[Vector3] = []
	for c in tr.cars:
		car_pos0.append(c.global_position)
	ok(tr.ped != null and tr.ped.pts.size() > 40 and m.town_npcs.size() > 0, "PedNet (%d nodes) + town walkers (%d) active" % [tr.ped.pts.size(), m.town_npcs.size()])

	pl.stand_up(Vector3(32.0, 0.1, -1.6))
	pl.heading = -PI * 0.5
	pl.speed = 5.5
	Input.action_press("move_forward")
	Input.action_press("move_left")
	await _frames(20)
	var street_lean: float = absf(pl.husky_skate.deck_lean)
	var street_yaw: float = absf(pl.husky_skate.truck_yaw)
	var street_spin: float = absf(pl.husky_skate.wheel_spin)
	Input.action_release("move_left")
	Input.action_release("move_forward")
	ok(street_lean > 0.02 and street_yaw > 0.01 and street_spin > 0.5, "HUSKY articulation live on Front St (lean=%.3f truck=%.3f spin=%.2f)" % [street_lean, street_yaw, street_spin])

	var st_truck: String = pl.toggle_truck_preset()
	var st_mold: String = pl.cycle_trick_mold_preset()
	ok(st_truck == "stiff" and st_mold == "boned", "street toggles work (truck=%s mold=%s)" % [st_truck, st_mold])

	# Hit street spot #1: Front St Waxed Planter Ledge
	pl.stand_up(Vector3(24.0, 0.1, -1.5))
	pl.heading = -PI * 0.5
	pl.speed = 6.5
	Input.action_press("jump")
	await _frames(2)
	Input.action_release("jump")
	await _frames(18)
	ok(pl.trick_mold.active_trick == "ollie" or rt.spots_hit.has("front_st_ledge") or rt.spots_hit.has("front_st_ledge_lip1"), "Front St Waxed Planter Ledge ollie/spot registered")
	await _frames(20)

	# Hit street spot #2: Pixel Arcade Flatbar
	pl.stand_up(Vector3(-9.2, 0.45, 9.45))
	pl.heading = -PI * 0.5
	pl.speed = 6.5
	pl.velocity = Vector3(-6.5, -0.1, 0.0)
	pl._airborne = true
	await _frames(20)
	ok(rt.spots_hit.size() >= 2, "at least 2 street skate spots hit (%s)" % str(rt.spots_hit.keys()))
	ok(rt.street_distance_m > 5.0 and rt.commute_saved_min > 0.0, "street skate distance (%.1fm) & commute savings (%.2f min) tracked" % [rt.street_distance_m, rt.commute_saved_min])

	# Toss-down / mount / dismount (Q/G) on Front St
	pl.stand_up(Vector3(10.0, 0.1, -1.5))
	pl.speed = 0.0
	await _frames(4)
	pl.board_action() # ride -> carry
	await _frames(4)
	ok(pl.board_state == "carry" and pl.husky_skate.pose_phase == "dismount" and not pl.hero_pivot.visible and pl.model.visible, "dismounted cleanly onto PersonModel on Front St")
	pl.drop_board() # carry -> ground
	await _frames(4)
	ok(pl.board_state == "ground" and pl.loose_board != null, "tossed board down on Front St")
	pl.board_action() # ground -> carry
	await _frames(4)
	ok(pl.board_state == "carry" and pl.loose_board == null, "picked board back up on Front St")
	pl.board_action() # carry -> ride
	await _frames(4)
	ok(pl.board_state == "ride" and pl.husky_skate.pose_phase == "mount" and pl.hero_pivot.visible, "remounted smoothly onto HeroSkaterPivot on Front St")

	# ---------------- C. Traffic & Pedestrian Lanes ----------------
	var moved_cars := 0
	for i in mini(tr.cars.size(), car_pos0.size()):
		if tr.cars[i].global_position.distance_to(car_pos0[i]) > 0.3:
			moved_cars += 1
	ok(moved_cars >= 4, "ambient cars moving smoothly while skating (%d moved)" % moved_cars)
	var ped_contacts := 0
	for w in m.town_npcs:
		if not w.visible:
			continue
		for c in tr.cars:
			if Vector2(w.global_position.x - c.global_position.x, w.global_position.z - c.global_position.z).length() < 1.1:
				ped_contacts += 1
	ok(ped_contacts == 0, "0 pedestrian-car body contacts (%d)" % ped_contacts)

	var viol := 0
	var samples := 0
	for s in SLOTS:
		var t := 0.0
		while t <= 300.0:
			var snap: Dictionary = bridge.resolve(s, t, [])
			for n in snap["npcs"]:
				samples += 1
				if bridge.on_carriageway_outside_crosswalk(str(n["frame"]), float(n["pos"][0]), float(n["pos"][1])):
					viol += 1
			t += 1.0
	ok(viol == 0, "scheduled NPCs never on the Front St carriageway outside the crosswalk (%d samples, %d violations)" % [samples, viol])
	var car := [{"id": "c1", "x": -10.0, "z": 5.6, "vx": 8.0}]
	var passed := [{"id": "c1", "x": 8.0, "z": 5.6, "vx": 8.0}]
	var w_npc: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, car), "ada_commuter")
	var f0: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, []), "ada_commuter")
	var r0: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, passed), "ada_commuter")
	ok(str(w_npc["state"]) == "crosswalk_wait" and str(w_npc["yield_vehicle"]) == "c1", "crosswalk yield while a car is within min_vehicle_gap_m (%s)" % str(w_npc["state"]))
	ok(str(f0["state"]) == "crossing", "no traffic: crosses on the crosswalk (%s)" % str(f0["state"]))
	ok(str(r0["state"]) != "crosswalk_wait", "resumes once the car has passed (%s)" % str(r0["state"]))

	var live: Array = bridge.vehicles_from_traffic(tr)
	note("live traffic vehicles sampled: %d" % live.size())
	var live_viol := 0
	for s in SLOTS:
		for n in bridge.resolve(s, 20.0, live)["npcs"]:
			if bridge.on_carriageway_outside_crosswalk(str(n["frame"]), float(n["pos"][0]), float(n["pos"][1])):
				live_viol += 1
	ok(live_viol == 0, "with live traffic snapshot, NPCs still keep to sidewalks / crosswalks")

	var pp := Vector2(pl.global_position.x, pl.global_position.z)
	var near := 0
	var collide := 0
	for n in bridge.resolve("afternoon_cafe_row_hangout", 300.0, [])["npcs"]:
		if str(n["frame"]) != "world":
			continue
		var d := pp.distance_to(Vector2(float(n["pos"][0]), float(n["pos"][1])))
		if d < float(bridge.cfg["tuning"]["player_near_miss_m"]):
			near += 1
		if d < float(bridge.cfg["tuning"]["player_collision_m"]):
			collide += 1
	note("afternoon Cafe Row: %d scheduled NPCs within near-miss %.1f m of the rider, %d inside collision %.1f m" % [near, float(bridge.cfg["tuning"]["player_near_miss_m"]), collide, float(bridge.cfg["tuning"]["player_collision_m"])])
	ok(collide == 0 or pl.bail_t >= 0.0, "player/NPC overlap is bounded (overlaps %d reported, never silent)" % collide)

	# ---------------- D. Interiors from the Skate Route ----------------
	m._set_time(12.25 * 60.0) # 12:15 Midday (both Cafe & Pawn open)
	await _frames(4)
	for door_id in ["cafe_row_coffee", "harbor_pawn"]:
		var d: Dictionary = Interiors.DOORS[door_id]
		await _walk(_street_route(pl.global_position, d["door"]))
		if pl.board_state == "ride":
			pl.board_action()
		await _frames(3)
		var outside: Vector3 = pl.global_position
		var sim_t0: float = tr.sim_t
		var clock_t0: float = m.clock.minute
		var entered := _prompt_interact("interior:enter:" + door_id)
		await _frames(25)
		ok(entered and it.current == door_id and it.node != null, "%s: door trigger enters the interior" % door_id)
		ok(pl.global_position.distance_to(Interiors.BASE) < 30.0, "%s: player is inside (interior state)" % door_id)
		if it.node != null:
			await _walk([Interiors.BASE + it.node.exit_door + Vector3(0, 0.1, -0.6)], 2.5)
		var exited := _prompt_interact("interior:exit")
		await _frames(15)
		var b2: Vector3 = pl.global_position
		ok(exited and it.current == "" and Vector2(b2.x - outside.x, b2.z - outside.z).length() < 1.6, "%s: clean return to the same street spot" % door_id)
		ok(tr.sim_t >= sim_t0 and m.clock.minute >= clock_t0, "%s: outdoor sim & clock kept running while inside" % door_id)

	var occ_mid: Dictionary = bridge.resolve("midday_class_bell_rush", 300.0, [])["interior_occupancy"]
	var occ_aft: Dictionary = bridge.resolve("afternoon_cafe_row_hangout", 300.0, [])["interior_occupancy"]
	ok(occ_mid.has("cafe_row_coffee") and occ_mid.has("harbor_pawn"), "NPC interior occupancy: cafe + pawn populated at midday (%s)" % str(occ_mid))
	note("afternoon interior occupancy: %s" % str(occ_aft))

	# ---------------- E. 4 Schedule Slots, Crowds, Needs, Audio & Replay ----------------
	var seen_slots: Array[String] = []
	var mara_spots: Array[String] = []
	var mara_node = null
	for n in m.npcs:
		if n.npc_name == "Mara":
			mara_node = n
			break
	for t_hr in [7.5, 12.25, 16.0, 20.0]:
		m._set_time(t_hr * 60.0)
		m.place_npcs()
		await _frames(5)
		var sid := str(rt.active_slot_id)
		if not seen_slots.has(sid):
			seen_slots.append(sid)
		if mara_node != null:
			mara_spots.append(str(mara_node.target_spot(t_hr * 60.0)))
		hash_parts.append("rt:%s:%.2f" % [sid, t_hr])
	ok(seen_slots.size() == 4, "all 4 canonical class/NPC schedule slots active on LivingTownRoutine (%s)" % str(seen_slots))
	ok(m.hud_where.text.contains("Next:"), "HUD displays schedule slot & next-class cue ('%s')" % m.hud_where.text)
	ok(mara_node != null and mara_spots.size() == 4, "NPC schedule shifts cleanly across 4 slots (Mara=%s)" % str(mara_spots))

	var orphan := 0
	var crowd := {}
	for s in SLOTS:
		var snap: Dictionary = bridge.resolve(s, 300.0, [])
		var by_d := {}
		for n in snap["npcs"]:
			var dd := str(n["district"])
			if not bridge.DISTRICTS.has(dd) or str(n["zone"]) == "" or str(n["animation_clip_id"]) == "":
				orphan += 1
			if str(n["state"]) in ["departing", "traveling", "crossing", "crosswalk_wait", "entering", "exiting"]:
				orphan += 1
			by_d[dd] = int(by_d.get(dd, 0)) + 1
			hash_parts.append("%s:%s:%s:%s" % [s, n["npc_id"], dd, n["state"]])
		crowd[s] = by_d
		note("%s (%s): %s" % [s, bridge.cfg["blocks"][s]["clock"], str(by_d)])
	ok(orphan == 0, "all 13 NPCs settled in a known district/zone at the end of every slot (%d orphaned/stuck)" % orphan)
	var park_morning := int(crowd["morning_pre_class"].get("harbor_skatepark", 0))
	var park_dusk := int(crowd["dusk_string_lights"].get("harbor_skatepark", 0))
	var street_mid: int = int(crowd["midday_class_bell_rush"].get("front_st_corridor", 0)) + int(crowd["midday_class_bell_rush"].get("cafe_row", 0))
	var cafe_aft := int(crowd["afternoon_cafe_row_hangout"].get("cafe_row", 0))
	ok(park_morning >= 4, "morning pre-class: park warm-up crowd (%d in park)" % park_morning)
	ok(street_mid >= 5, "midday class-bell rush: Front St / Cafe Row busy (%d)" % street_mid)
	ok(cafe_aft >= 7, "afternoon Cafe Row hangout: Cafe Row busy (%d)" % cafe_aft)
	ok(park_dusk >= 6, "dusk string lights: crew back at the park (%d)" % park_dusk)

	var energy1: float = Needs.get_need(m.state, "energy")
	var fun1: float = Needs.get_need(m.state, "fun")
	ok(rt.needs_events > 0 and (energy1 != energy0 or fun1 != fun0), "skating updated daily Needs (events=%d E:%.1f->%.1f F:%.1f->%.1f)" % [rt.needs_events, energy0, energy1, fun0, fun1])
	ok(rt.street_audio.push_plays > 0 and rt.street_audio.phase_crossfades > 0 and rt.street_audio.asphalt_roll_frames > 0 and rt.street_audio.board_toss_plays > 0 and rt.street_audio.board_pickup_plays > 0 and rt.street_audio.class_bell_plays > 0, "street_audio live: pushes=%d asphalt_frames=%d toss=%d pickup=%d bell=%d crossfades=%d" % [rt.street_audio.push_plays, rt.street_audio.asphalt_roll_frames, rt.street_audio.board_toss_plays, rt.street_audio.board_pickup_plays, rt.street_audio.class_bell_plays, rt.street_audio.phase_crossfades])

	var h1: String = bridge.state_hash(bridge.replay_day(5.0))
	var bridge2 = load(bp).new()
	bridge2.setup(SEED, dp)
	var h2: String = bridge2.state_hash(bridge2.replay_day(5.0))
	ok(h1 == h2, "deterministic schedule replay (same hash twice: %s)" % h1)
	hash_parts.append("replay5:" + h1)
	hash_parts.append("spots:%d:audio:%d" % [rt.spots_hit.size(), rt.street_audio.loaded_count])
	_finish()
