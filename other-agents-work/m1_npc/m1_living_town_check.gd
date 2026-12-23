extends SceneTree
## Milestone 1 "Park-to-Cafe-Row Living Town" cross-system check (canonical name from
## studio/handoff/gamer-grok/MILESTONE1_ROADMAP_GATE.md #18). One continuous headless session on the
## real main.tscn, modelled on tools/skatepark_check.gd / loop_check.gd / skatepark_door_check.gd:
##   A. schedule data: Milestone1NpcScheduleBridge loads, 13 NPCs, 4 canonical slots, Python parity hash
##   B. skate Harbor End Skatepark -> Front St / Cafe Row (door exit keeping the board, ride west, no fall-through)
##   C. traffic & pedestrian lanes: scheduled NPCs stay off the carriageway outside the crosswalk, yield
##      when a vehicle is within min_vehicle_gap_m, resume once it passes; live traffic sampled if on
##   D. interiors: Cafe Row Coffee + Harbor Pawn & Loan enter/exit from the skate route, street state kept
##   E. schedules: all 4 slots (morning pre-class, midday class-bell rush, afternoon Cafe Row hangout,
##      dusk string lights) resolve with no orphaned NPCs, crowds shift per slot, deterministic hash
## Prints M1_OK / M1_FAIL lines, M1_HASH (two runs must match), M1_LIVING_TOWN_CHECK PASS n/n or FAIL.
##   godot --headless --fixed-fps 60 --path . -s res://tools/m1_living_town_check.gd -- --loop --traffic
const MAIN_SCENE := "res://scenes/main.tscn"
const BRIDGE_PATHS := ["res://scripts/skatepark/milestone1_npc_schedule_bridge.gd", "res://tools/milestone1_npc_schedule_bridge.gd", "res://milestone1_npc_schedule_bridge.gd"]
const DATA_PATHS := ["res://data/skatepark/milestone1_town_schedules.json", "res://milestone1_town_schedules.json"]
const SLOTS := ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
const SLOT_MINUTES := {"morning_pre_class": 450.0, "midday_class_bell_rush": 720.0,
	"afternoon_cafe_row_hangout": 990.0, "dusk_string_lights": 1170.0}
const SEED := 7
## Python reference: TownSchedules(7).state_hash(replay_day(10.0)) with no traffic (shared-tools/skatepark_npcs).
const PY_REPLAY_HASH := "ce33d74d73a55034bfc367186846f2eb"

var m: Node
var it: Interiors
var pl
var bridge
var passes := 0
var fails: Array = []
var hash_parts: Array = []

func _initialize() -> void:
	_run.call_deferred()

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
	# scripted move along sidewalk waypoints (same ghost-walk as loop_check._walk)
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

func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("free_loop") != null:
			m = cs
			break
	if m == null:
		print("M1_LIVING_TOWN_CHECK FAIL main scene didn't load")
		quit(1)
		return
	it = m.interiors
	pl = m.player
	await _frames(10)

	# ---------------- A. schedule data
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
	var alias_ok: bool = bridge.canonical_block("morning") == "morning_pre_class" and bridge.canonical_block("golden_hour") == "afternoon_cafe_row_hangout" \
		and bridge.slot_for_minute(450.0) == "morning_pre_class" and bridge.slot_for_minute(720.0) == "midday_class_bell_rush" \
		and bridge.slot_for_minute(990.0) == "afternoon_cafe_row_hangout" and bridge.slot_for_minute(1170.0) == "dusk_string_lights"
	ok(alias_ok, "director phases + town clock map onto the 4 slots")
	var py_h: String = bridge.state_hash(bridge.replay_day(10.0))
	ok(py_h == PY_REPLAY_HASH, "Godot replay hash == Python reference (%s)" % py_h)
	hash_parts.append("replay:" + py_h)

	# ---------------- B. skate park -> Front St / Cafe Row
	pl.global_position = Vector3(40.0, 0.1, -2.3)
	await physics_frame
	if pl.board_state != "ride":
		pl.board_action()
	ok(_prompt_interact("interior:enter:skatepark"), "street gate prompt at the skatepark door (x 40)")
	for i in 30:
		await physics_frame
	ok(it.current == "skatepark" and pl.board_state == "ride", "entered the park, still on the board")
	pl.global_position = Interiors.BASE + Vector3(0, 0.1, 17.0)
	pl.speed = 0.0
	await physics_frame
	ok(_prompt_interact("interior:exit"), "park exit prompt")
	for i in 15:
		await physics_frame
	var back: Vector3 = pl.global_position
	ok(it.current == "" and back.distance_to(Vector3(40.0, 0.1, -2.3)) < 1.0, "back out on Front St at the gate (%s)" % str(back))
	ok(pl.board_state == "ride", "board kept on the street transition")
	var cafe_door: Vector3 = Interiors.DOORS["cafe_row_coffee"]["door"]
	# ride the south sidewalk line (z -1.5) west from the gate, then step to the cafe door
	var route: Array = [Vector3(38.0, 0.1, -1.5), Vector3(30.0, 0.1, -1.5), Vector3(22.0, 0.1, -1.5), Vector3(15.0, 0.1, -1.6)]
	var ped_route := _street_route(pl.global_position, cafe_door)
	ok(route.size() >= 2 and _road_pts(route) == 0 and _road_pts(ped_route) == 0, "park gate -> Cafe Row Coffee route stays on sidewalks / crosswalks (%d ride pts, PedNet route %d pts)" % [route.size(), ped_route.size()])
	route.append(cafe_door + Vector3(0, 0.1, 0))
	var y_bad := 0
	var oob := 0
	# physics-driven ride (not frozen): hold push, steer the heading toward each route waypoint
	var was_frozen: bool = pl.frozen
	pl.frozen = false
	var ride_frames := 0
	var ride_events: Array = []
	if pl.has_signal("skate_event"):
		pl.skate_event.connect(func(k, e): ride_events.append(str(e.get("kind", k)) + ":" + str(e.get("cause", ""))))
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
	pl.frozen = was_frozen
	pl.velocity = Vector3.ZERO
	await _frames(5)
	var endp: Vector3 = pl.global_position
	note("ride events %s frames %d" % [str(ride_events), ride_frames])
	note("ride end %s, route %s, board %s, speed %.2f" % [str(endp), str(route), str(pl.board_state), float(pl.speed)])
	ok(Vector2(endp.x - cafe_door.x, endp.z - cafe_door.z).length() < 2.5, "rode from the park gate to Cafe Row Coffee (%.2f m away)" % Vector2(endp.x - cafe_door.x, endp.z - cafe_door.z).length())
	ok(y_bad == 0 and oob == 0, "continuous traversal: no fall-through (%d) / out-of-bounds (%d) frames" % [y_bad, oob])
	hash_parts.append("ride:%d:%d" % [y_bad, oob])

	# ---------------- C. traffic & pedestrian lanes
	var viol := 0
	var samples := 0
	var waited := {}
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
	var w: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, car), "ada_commuter")
	var f0: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, []), "ada_commuter")
	var r0: Dictionary = _npc(bridge.resolve("midday_class_bell_rush", 12.0, passed), "ada_commuter")
	ok(str(w["state"]) == "crosswalk_wait" and str(w["yield_vehicle"]) == "c1", "crosswalk yield while a car is within min_vehicle_gap_m (%s)" % str(w["state"]))
	ok(str(f0["state"]) == "crossing", "no traffic: crosses on the crosswalk (%s)" % str(f0["state"]))
	ok(str(r0["state"]) != "crosswalk_wait", "resumes once the car has passed (%s)" % str(r0["state"]))
	var live: Array = bridge.vehicles_from_traffic(m.traffic)
	note("live traffic vehicles sampled: %d (traffic is off in scripted runs unless --traffic)" % live.size())
	var live_viol := 0
	for s in SLOTS:
		for n in bridge.resolve(s, 20.0, live)["npcs"]:
			if bridge.on_carriageway_outside_crosswalk(str(n["frame"]), float(n["pos"][0]), float(n["pos"][1])):
				live_viol += 1
	ok(live_viol == 0, "with live traffic snapshot, NPCs still keep to sidewalks / crosswalks")
	# player near-miss / collision bounds against scheduled NPCs while riding the Cafe Row sidewalk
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

	# ---------------- D. interiors from the skate route
	for door_id in ["cafe_row_coffee", "harbor_pawn"]:
		var d: Dictionary = Interiors.DOORS[door_id]
		await _walk(_street_route(pl.global_position, d["door"]))
		if pl.board_state == "ride":
			pl.board_action()
		await _frames(3)
		var outside: Vector3 = pl.global_position
		var sim_t0: float = m.traffic.sim_t
		var entered := _prompt_interact("interior:enter:" + door_id)
		for i in 30:
			await physics_frame
		ok(entered and it.current == door_id and it.node != null, "%s: door trigger enters the interior" % door_id)
		ok(pl.global_position.distance_to(Interiors.BASE) < 30.0, "%s: player is inside (interior state)" % door_id)
		if it.node != null:
			await _walk([Interiors.BASE + it.node.exit_door + Vector3(0, 0.1, -0.6)], 2.5)
		var exited := _prompt_interact("interior:exit")
		for i in 15:
			await physics_frame
		var b2: Vector3 = pl.global_position
		ok(exited and it.current == "" and Vector2(b2.x - outside.x, b2.z - outside.z).length() < 1.6, "%s: clean return to the same street spot" % door_id)
		ok(m.traffic.sim_t >= sim_t0, "%s: outdoor sim kept running while inside" % door_id)
	var occ_mid: Dictionary = bridge.resolve("midday_class_bell_rush", 300.0, [])["interior_occupancy"]
	var occ_aft: Dictionary = bridge.resolve("afternoon_cafe_row_hangout", 300.0, [])["interior_occupancy"]
	ok(occ_mid.has("cafe_row_coffee") and occ_mid.has("harbor_pawn"), "NPC interior occupancy: cafe + pawn populated at midday (%s)" % str(occ_mid))
	note("afternoon interior occupancy: %s" % str(occ_aft))

	# ---------------- E. schedule transitions across the 4 slots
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
				orphan += 1   # still mid-route at the end of the slot = stuck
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
	var h1: String = bridge.state_hash(bridge.replay_day(5.0))
	var bridge2 = load(bp).new()
	bridge2.setup(SEED, dp)
	var h2: String = bridge2.state_hash(bridge2.replay_day(5.0))
	ok(h1 == h2, "deterministic schedule replay (same hash twice: %s)" % h1)
	hash_parts.append("replay5:" + h1)
	_finish()
