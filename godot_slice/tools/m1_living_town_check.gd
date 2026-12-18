extends SceneTree
## Milestone 1 Unified Cross-System Integration Gate: "Park-to-Cafe-Row Living Town"
## Tests in ONE continuous session on res://scenes/main.tscn (-- --loop):
##   1. Park <-> Street skate flow (Harbor End Skatepark door -> Front St -> Cafe Row), preset persistence
##   2. HUSKY lean-to-turn, Stiff/Soft [U], MoldableTrickAnim [Y], HeroSkaterPivot, 6 StreetSkateSpots
##   3. Smooth toss-down / mount / dismount (Q/G) on Front St with PersonModel <-> HeroSkaterPivot swap
##   4. Live ambient traffic + PedNet pedestrians running simultaneously with skating (0 ped-car contacts)
##   5. Interiors (Cafe Row Coffee + Harbor Pawn) enter/exit with outdoor sim continuing
##   6. 4 Class/NPC schedule slots (morning_preclass, midday_rush, afternoon_hangout, dusk_session) + Needs
##   7. Street SkateparkAudio (31 clips, 0 errors, push/land/phase telemetry)
## Run: godot --headless --fixed-fps 60 --path . -s res://tools/m1_living_town_check.gd -- --loop

const MAIN_SCENE := "res://scenes/main.tscn"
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

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	var m: Node = null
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
	var pl = m.player
	var it: Interiors = m.interiors
	var tr: Traffic = m.traffic
	var spots: StreetSkateSpots = m.street_spots
	var rt: LivingTownRoutine = m.living_routine

	ok(spots != null and spots.spots.size() >= 6, "StreetSkateSpots built (%d spots)" % (spots.spots.size() if spots else 0))
	ok(rt != null and rt.street_audio != null, "LivingTownRoutine + street_audio attached")
	ok(rt.street_audio.loaded_count == 31, "street_audio loaded all 31 clips (%d)" % rt.street_audio.loaded_count)

	# Baseline needs before skating
	var energy0: float = Needs.get_need(m.state, "energy")
	var fun0: float = Needs.get_need(m.state, "fun")

	# ---------- 1. Park <-> Street transition & preset persistence ----------
	m.clock.paused = false
	m._set_time(8.5 * 60.0) # 08:30 Morning Pre-Class
	pl.stand_up(Vector3(40.0, 0.1, -2.3))
	await _frames(4)
	if pl.board_state != "ride":
		pl.board_action()
	await _frames(4)
	ok(pl.board_state == "ride" and pl.hero_pivot != null and pl.hero_pivot.visible, "mounted on Front St with 23-bone HeroSkaterPivot visible")

	var f_park: Array = it.focus(pl.global_position)
	ok(f_park.size() == 2 and str(f_park[0]) == "interior:enter:skatepark", "Skatepark street gate focus prompt (%s)" % str(f_park))
	it.interact("interior:enter:skatepark")
	await _frames(15)
	ok(it.current == "skatepark" and pl.park_mode and pl.board_state == "ride", "entered Harbor End Skatepark keeping board")

	var p_truck: String = pl.toggle_truck_preset()
	var p_mold: String = pl.cycle_trick_mold_preset()
	ok(p_truck == "soft" and p_mold == "steezy", "toggled truck=%s and mold=%s inside skatepark" % [p_truck, p_mold])

	# Brief carve inside park
	pl.speed = 6.0
	Input.action_press("move_right")
	await _frames(20)
	Input.action_release("move_right")
	ok(absf(pl.husky_skate.deck_lean) > 0.02 and absf(pl.husky_skate.yaw_rate) > 0.05, "HUSKY lean-to-turn active in park (lean=%.3f yaw=%.3f)" % [pl.husky_skate.deck_lean, pl.husky_skate.yaw_rate])

	# Exit back to Front St
	pl.global_position = Interiors.BASE + Vector3(0, 0.1, 17.0)
	pl.speed = 0.0
	await _frames(2)
	it.interact("interior:exit")
	await _frames(10)
	ok(it.current == "" and not pl.park_mode and pl.board_state == "ride", "exited skatepark back to Front St on board")
	ok(pl.get_truck_preset() == "soft" and pl.get_trick_mold_preset() == "steezy", "truck (%s) & mold (%s) presets persisted onto Front St" % [pl.get_truck_preset(), pl.get_trick_mold_preset()])

	# ---------- 2. Street skating on Front St & Cafe Row + Live Traffic & Pedestrians ----------
	tr.set_density("medium")
	await _frames(10)
	ok(tr.cars.size() >= 10, "ambient traffic active along town (%d cars)" % tr.cars.size())
	var car_pos0: Array[Vector3] = []
	for c in tr.cars:
		car_pos0.append(c.global_position)
	ok(tr.ped != null and tr.ped.pts.size() > 40 and m.town_npcs.size() > 0, "PedNet (%d nodes) + town walkers (%d) active" % [tr.ped.pts.size(), m.town_npcs.size()])

	# Skate west along north sidewalk apron from Skatepark gate (x=38) -> Front St Planter Ledge (x=23.5)
	pl.stand_up(Vector3(38.0, 0.1, -1.8))
	pl.heading = -PI * 0.5
	pl.speed = 5.5
	Input.action_press("move_forward")
	Input.action_press("move_left")
	await _frames(35)
	var street_lean: float = absf(pl.husky_skate.deck_lean)
	var street_yaw: float = absf(pl.husky_skate.truck_yaw)
	var street_spin: float = absf(pl.husky_skate.wheel_spin)
	Input.action_release("move_left")
	Input.action_release("move_forward")
	ok(street_lean > 0.02 and street_yaw > 0.01 and street_spin > 0.5, "HUSKY articulation live on Front St (lean=%.3f truck=%.3f spin=%.2f)" % [street_lean, street_yaw, street_spin])

	# Toggle presets on the street
	var st_truck: String = pl.toggle_truck_preset()
	var st_mold: String = pl.cycle_trick_mold_preset()
	ok(st_truck == "stiff" and st_mold == "boned", "street toggles work (truck=%s mold=%s)" % [st_truck, st_mold])

	# Hit street spot #1: Front St Planter Ledge (pop + land near x=23.5, z=-0.45)
	pl.stand_up(Vector3(25.0, 0.1, -1.2))
	pl.heading = -PI * 0.5
	pl.speed = 6.5
	Input.action_press("jump")
	await _frames(2)
	Input.action_release("jump")
	await _frames(18)
	ok(pl.trick_mold.active_trick == "ollie" or rt.spots_hit.has("front_st_ledge"), "Front St Planter Ledge ollie/spot registered")
	await _frames(25)

	# Hit street spot #2: Pixel Arcade Flatbar (x=-11.0, z=9.45) - snap grind + ride
	pl.stand_up(Vector3(-9.2, 0.45, 9.45))
	pl.heading = -PI * 0.5
	pl.speed = 6.5
	pl.velocity = Vector3(-6.5, -0.1, 0.0)
	pl._airborne = true
	await _frames(20)
	ok(rt.spots_hit.size() >= 2, "at least 2 street skate spots hit (%s)" % str(rt.spots_hit.keys()))
	ok(rt.street_distance_m > 5.0 and rt.commute_saved_min > 0.0, "street skate distance (%.1fm) & commute savings (%.2f min) tracked" % [rt.street_distance_m, rt.commute_saved_min])

	# Check traffic moved & 0 ped-car contacts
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

	# ---------- 3. Toss-down / mount / dismount (Q/G) on Front St ----------
	pl.stand_up(Vector3(10.0, 0.1, -2.0))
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

	# ---------- 4. Interiors (Cafe Row Coffee + Harbor Pawn) & Outdoor Sim Persistence ----------
	m._set_time(12.25 * 60.0) # 12:15 Midday (both Cafe & Pawn open)
	await _frames(4)
	var clock_before_cafe: float = m.clock.minute
	pl.stand_up(Vector3(15.0, 0.1, -2.3))
	await _frames(3)
	var f_cafe: Array = it.focus(pl.global_position)
	ok(f_cafe.size() == 2 and str(f_cafe[0]) == "interior:enter:cafe_row_coffee", "Cafe Row Coffee street door prompt (%s)" % str(f_cafe))
	it.interact("interior:enter:cafe_row_coffee")
	await _frames(25)
	ok(it.current == "cafe_row_coffee" and pl.board_state == "carry", "entered Cafe Row Coffee carrying board")
	ok(m.clock.minute > clock_before_cafe, "outdoor clock kept advancing while inside Cafe Row Coffee")
	it.interact("interior:exit")
	await _frames(8)
	ok(it.current == "" and pl.global_position.distance_to(Vector3(15.0, 0.1, -2.3)) < 1.2, "exited Cafe Row Coffee back to Front St")

	pl.stand_up(Vector3(30.0, 0.1, -2.4))
	await _frames(3)
	var f_pawn: Array = it.focus(pl.global_position)
	ok(f_pawn.size() == 2 and str(f_pawn[0]) == "interior:enter:harbor_pawn", "Harbor Pawn street door prompt (%s)" % str(f_pawn))
	it.interact("interior:enter:harbor_pawn")
	await _frames(10)
	ok(it.current == "harbor_pawn", "entered Harbor Pawn cleanly")
	it.interact("interior:exit")
	await _frames(8)
	ok(it.current == "" and pl.global_position.distance_to(Vector3(30.0, 0.1, -2.4)) < 1.2, "exited Harbor Pawn back to Front St")

	# ---------- 5. 4 Class / NPC Schedule Slots & Daily Needs ----------
	var seen_slots: Array[String] = []
	var mara_spots: Array[String] = []
	var mara_node = null
	for n in m.npcs:
		if n.npc_name == "Mara":
			mara_node = n
			break
	for t_hr in [8.5, 12.25, 16.0, 20.0]:
		m._set_time(t_hr * 60.0)
		m.place_npcs()
		await _frames(5)
		var sid := str(rt.active_slot_id)
		if not seen_slots.has(sid):
			seen_slots.append(sid)
		if mara_node != null:
			mara_spots.append(str(mara_node.target_spot(t_hr * 60.0)))
		hash_parts.append("%s:%.1f" % [sid, t_hr])
	ok(seen_slots.size() == 4, "all 4 class/NPC schedule slots active (%s)" % str(seen_slots))
	ok(m.hud_where.text.contains("Next:"), "HUD displays schedule slot & next-class cue ('%s')" % m.hud_where.text)
	ok(mara_node != null and mara_spots.size() == 4, "NPC schedule shifts cleanly across 4 slots (Mara=%s)" % str(mara_spots))

	# Needs & Audio telemetry
	var energy1: float = Needs.get_need(m.state, "energy")
	var fun1: float = Needs.get_need(m.state, "fun")
	ok(rt.needs_events > 0 and (energy1 != energy0 or fun1 != fun0), "skating updated daily Needs (events=%d E:%.1f->%.1f F:%.1f->%.1f)" % [rt.needs_events, energy0, energy1, fun0, fun1])
	ok(rt.street_audio.push_plays > 0 and rt.street_audio.phase_crossfades > 0, "street_audio played pushes (%d) & phase crossfades (%d)" % [rt.street_audio.push_plays, rt.street_audio.phase_crossfades])

	hash_parts.append("spots:%d" % rt.spots_hit.size())
	hash_parts.append("slots:%s" % ",".join(seen_slots))
	hash_parts.append("audio:%d:%d" % [rt.street_audio.loaded_count, rt.street_audio.phase_crossfades])
	var h := str("|".join(hash_parts).hash())
	print("M1_LIVING_TOWN_HASH ", h)

	if fails.is_empty():
		print("M1_LIVING_TOWN_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("M1_LIVING_TOWN_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)
