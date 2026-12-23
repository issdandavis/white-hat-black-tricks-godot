extends SceneTree
## Dec 12: plays the free-play loop headlessly on the real main.tscn, through the same prompts a player
## gets (main._update_focus -> _focus -> main._interact, the ChoiceMenu picks):
##   3A -> stairs -> Front St (PedNet sidewalk route) -> Cafe Row Coffee door (interior scene loads) ->
##   counter: latte (Energy up, fatigue cleared, seated) -> Rook*'s gig offer (accept) -> exit to the same
##   street spot (clock + traffic kept running) -> Pixel Arcade router (wrong cable, then the right one,
##   +$20) -> Harbor Pawn & Loan (second interior scene): buy the used laptop (-$30, inventory) -> home:
##   Theo* + pizza (home event) -> slice -> [L] laptop -> HarborNet (offline in-game sites) -> loop done. Prints LOOP_HASH (run twice: same).
## Run:   godot --headless --fixed-fps 60 --path godot_slice -s res://tools/loop_check.gd -- --loop
## Guard: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/loop_check.gd -- --day1
##        (FIRST DAY: the loop stays off, the cafe door stays the old walk-in, no door panel)
## Stills (rendered, + --stills): renders/loop/*.png
const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
var fl: FreeLoop
var it: Interiors
var passes := 0
var fails: Array = []
var stills := false
var shot_dir := ""

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("LOOP_OK   ", label)
	else:
		fails.append(label)
		print("LOOP_FAIL ", label)

func note(s: String) -> void:
	print("LOOP_NOTE ", s)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _finish() -> void:
	if fails.is_empty():
		print("LOOP_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("LOOP_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	stills = "--stills" in args
	shot_dir = ProjectSettings.globalize_path("res://renders/loop")
	DirAccess.make_dir_recursive_absolute(shot_dir)
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	var day1 := "--day1" in args
	for i in 4000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("free_loop") != null:
			if day1 and cs.day_one.active():
				m = cs
				break
			if not day1 and cs.free_loop.active():
				m = cs
				break
	if m == null:
		print("LOOP_CHECK FAIL main scene didn't reach the start state")
		quit(1)
		return
	fl = m.free_loop
	it = m.interiors
	await _frames(10)
	if day1:
		await _guard_day1()
	else:
		await _play()
	_finish()

func _guard_day1() -> void:
	ok(not fl.active(), "FIRST DAY: the free-play loop is off")
	ok(not it.gated("cafe_row_coffee"), "FIRST DAY: the cafe door is the old walk-in (no loaded interior)")
	var pnl: Node3D = m.get_node_or_null("Door_cafe_row_coffee")
	ok(pnl != null and not pnl.visible, "FIRST DAY: no door panel in the cafe opening")
	m.player.stand_up(Vector3(15.0, 0.1, -3.3))
	await _frames(3)
	m._update_focus()
	ok(not str(m._focus).begins_with("beat:interior"), "FIRST DAY: no interior prompt at the cafe door (focus '%s')" % m._focus)

# ------------------------------------------------------------------ helpers
func _walk(points: Array, speed := 3.5) -> void:
	# a scripted walk (the harness tests the loop's logic + the sidewalk route, not collision): ghost through furniture
	m.player.frozen = true
	m.player.collision_mask = 0
	for q in points:
		var target: Vector3 = q
		for f in 2000:
			var p: Vector3 = m.player.global_position
			var to := target - p
			if to.length() < 0.05:
				break

			var step := speed / 60.0
			var np := p + to.normalized() * minf(step, to.length())
			m.player.global_position = np
			m.player.velocity = Vector3.ZERO
			var flat := Vector2(to.x, to.z)
			if flat.length() > 0.01:
				m.player.yaw = atan2(-to.x, -to.z)
			await physics_frame
	m.player.frozen = false
	m.player.collision_mask = 1 | Vehicle.LAYER
	await _frames(2)
	note("walked to %s (last target %s)" % [str(m.player.global_position), str(points[-1]) if not points.is_empty() else "-"])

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

func _press(expect: String) -> bool:
	m._update_focus()
	var f := str(m._focus)
	if f != expect:
		note("focus was '%s' (hint '%s'), wanted '%s'" % [f, m.hud_hint.text, expect])
		return false
	m._interact()
	return true

func _pick(i: int) -> bool:
	for f in 30:
		if m.beats.menu.is_open:
			break
		await physics_frame
	if not m.beats.menu.is_open:
		return false
	m.beats.menu.pick(i)
	await _frames(2)
	return true

func _cam_at(pos: Vector3, look: Vector3, fov := 55.0) -> void:
	var cam: Camera3D = m.get_node_or_null("LoopShotCam")
	if cam == null:
		cam = Camera3D.new()
		cam.name = "LoopShotCam"
		m.add_child(cam)
	cam.fov = fov
	cam.global_position = pos
	cam.look_at(look, Vector3.UP)
	cam.current = true

func _player_cam() -> void:
	m.player.camera.current = true

func _shot(name: String) -> void:
	if not stills:
		return
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var p := shot_dir.path_join(name)
	img.save_png(p)
	print("LOOP_STILL saved ", p)

# ------------------------------------------------------------------ the loop
func _play() -> void:
	var st: GameState = m.state
	ok(fl.step_id() == "leave", "-- --loop starts the loop in 3A (step '%s')" % fl.step_id())
	ok(Needs.fatigued(st) and Needs.get_need(st, "energy") <= 31.0, "Jules starts tired + fatigued (Energy %d)" % int(Needs.get_need(st, "energy")))
	ok(not m.clock.paused, "the sim clock runs in free play")
	if m.traffic.density == "off":
		m.traffic.set_density("low")
	var t_start: float = m.clock.minute
	# 1. leave the apartment: bed -> 3A door -> landing -> stairs -> Front St
	var fy := WorldBuilder.FLOOR_Y + 0.1
	await _walk([Vector3(3.5, fy, -11.6), Vector3(6.4, fy, -11.6), Vector3(7.2, fy, -11.0), m.world.refs["stairs_top"] + Vector3(0, 0.1, 0), m.world.refs["stairs_bottom"] + Vector3(0, 0.1, 0), Vector3(7.2, 0.1, -0.6)])
	await _frames(3)
	ok(fl.step_id() == "cafe", "left 3A -> 'coffee run' (step '%s')" % fl.step_id())
	# 2. sidewalks to the cafe door
	var door: Vector3 = Interiors.DOORS["cafe_row_coffee"]["door"]
	var path := _street_route(m.player.global_position, door)
	var off := _road_pts(path)
	ok(off == 0, "the street route to the cafe stays on sidewalks / crosswalks (%d waypoints, %d in the road)" % [path.size(), off])
	await _walk(path)
	ok(it.gated("cafe_row_coffee") and m.get_node("Door_cafe_row_coffee").visible, "free play: the cafe opening is a door (panel up)")
	var outside: Vector3 = m.player.global_position
	var sim_t0: float = m.traffic.sim_t
	var min0: float = m.clock.minute
	ok(_press("beat:interior:enter:cafe_row_coffee"), "[E] go into Cafe Row Coffee")
	await _frames(5)
	ok(it.current == "cafe_row_coffee" and it.node != null and it.node.scene_file_path == "res://scenes/interiors/cafe_row_coffee.tscn", "the interior is its own loaded scene (%s)" % (it.node.scene_file_path if it.node else "none"))
	ok(m.player.global_position.distance_to(Interiors.BASE) < 20.0, "Jules is inside (far from town)")
	ok(typeof(st.flags.get("interior")) == TYPE_DICTIONARY, "save state knows he's inside (flags.interior)")
	ok(fl.step_id() == "coffee", "inside -> 'order a coffee'")
	# 3. counter -> latte -> seat
	await _walk([Interiors.BASE + it.node.counter_front + Vector3(0, 0.1, 0)], 2.0)
	var e0 := Needs.get_need(st, "energy")
	var money0: int = st.money
	ok(_press("beat:loop:order"), "[E] at the counter opens the menu")
	ok(m.beats.menu.is_open and m.beats.menu.options.size() >= 4, "menu lists latte / drip / muffin / combo (%d rows)" % m.beats.menu.options.size())
	ok(await _pick(0), "order the latte")
	var e1 := Needs.get_need(st, "energy")
	ok(e1 - e0 >= 30.0 and not Needs.fatigued(st), "coffee: Energy %d -> %d, fatigue cleared" % [int(e0), int(e1)])
	ok(st.money == money0 - 4, "latte costs $4 ($%d -> $%d)" % [money0, st.money])
	ok(m.player.seated and it.node.cup.visible, "Jules sits at the window table with his cup")
	m.player.camera.current = true
	await _frames(20)
	await _shot("loop_01_cafe_seated.png")
	# 4. Rook's offer (pops up after a beat)
	var opened := false
	for f in 240:
		await physics_frame
		if m.beats.menu.is_open:
			opened = true
			break
	ok(opened, "Rook* offers the gig (choice menu)")
	await _shot("loop_02_gig_offer.png")
	ok(await _pick(0), "accept the gig")
	ok(fl.step_id() == "router" and str(fl.data().get("gig")) == "accepted", "gig accepted -> objective: the arcade router (step '%s')" % fl.step_id())
	ok(fl.l_title.text.find("router") >= 0, "the goal card tracks the gig ('%s')" % fl.l_title.text)
	ok(_press("beat:loop:stand"), "[E] get up")
	await _walk([Interiors.BASE + it.node.exit_door + Vector3(0, 0.1, -0.6)], 2.5)
	ok(_press("beat:interior:exit"), "[E] step back out")
	await _frames(5)
	ok(it.current == "" and it.node == null, "interior unloaded")
	var back: Vector3 = m.player.global_position
	ok(Vector2(back.x - outside.x, back.z - outside.z).length() < 1.6, "back on the same street spot (%.2f m from where he went in)" % Vector2(back.x - outside.x, back.z - outside.z).length())
	ok(m.traffic.sim_t > sim_t0 and m.clock.minute > min0, "the street kept living while inside (traffic +%.1f s, clock +%.1f min)" % [m.traffic.sim_t - sim_t0, m.clock.minute - min0])
	ok(not st.flags.has("interior"), "flags.interior cleared on exit")
	# 5. the router across Front St
	var rp := _street_route(m.player.global_position, FreeLoop.ROUTER)
	ok(_road_pts(rp) == 0, "the route to the arcade crosses Front St on a crosswalk (%d waypoints)" % rp.size())
	await _walk(rp)
	ok(fl.router_node.visible, "the router box is out for the gig")
	ok(_press("beat:loop:router"), "[E] open the router box")
	ok(await _pick(1), "pick the DO NOT TOUCH cable")
	ok(fl.step_id() == "router", "wrong cable: still on the gig")
	ok(_press("beat:loop:router"), "[E] open the router box again")
	var money1: int = st.money
	ok(await _pick(0), "pick the amber uplink cable")
	ok(st.money == money1 + 20 and str(fl.data().get("gig")) == "paid", "gig done: +$20 ($%d)" % st.money)
	ok(fl.step_id() == "pawn", "-> Harbor Pawn for the laptop (step '%s')" % fl.step_id())
	# 5b. Harbor Pawn & Loan: second loaded interior on the same system
	var pdoor: Vector3 = Interiors.DOORS["harbor_pawn"]["door"]
	var pr := _street_route(m.player.global_position, pdoor)
	ok(_road_pts(pr) == 0, "the route to the pawnshop keeps to sidewalks / crosswalks (%d waypoints)" % pr.size())
	await _walk(pr)
	var pout: Vector3 = m.player.global_position
	ok(_press("beat:interior:enter:harbor_pawn"), "[E] go into Harbor Pawn & Loan")
	await _frames(5)
	ok(it.current == "harbor_pawn" and it.node != null and it.node.scene_file_path == "res://scenes/interiors/harbor_pawn.tscn", "the pawnshop is its own loaded scene")
	await _walk([Interiors.BASE + it.node.counter_front + Vector3(0, 0.1, 0)], 2.0)
	var money2: int = st.money
	if stills:
		m.player.camera.current = true
		await _frames(20)
		await _shot("loop_05_pawnshop.png")
	ok(_press("beat:loop:buy_laptop"), "[E] buy the used laptop")
	ok(Inventory.has(st, "laptop") and st.money == money2 - FreeLoop.LAPTOP_PRICE, "laptop in the inventory, -$%d ($%d -> $%d)" % [FreeLoop.LAPTOP_PRICE, money2, st.money])
	ok(fl.step_id() == "home", "-> head home (step '%s')" % fl.step_id())
	await _walk([Interiors.BASE + it.node.exit_door + Vector3(0, 0.1, -0.6)], 2.5)
	ok(_press("beat:interior:exit"), "[E] back out of the pawnshop")
	await _frames(5)
	var pb: Vector3 = m.player.global_position
	ok(it.current == "" and Vector2(pb.x - pout.x, pb.z - pout.z).length() < 1.6, "back on Cafe Row at the pawnshop door")
	# 6. home
	await _walk(_street_route(m.player.global_position, m.world.refs["stairs_bottom"]))
	await _walk([m.world.refs["stairs_top"] + Vector3(0, 0.1, 0), Vector3(7.2, fy, -11.0), Vector3(6.4, fy, -11.6), Vector3(2.6, fy, -10.0)])
	await _frames(3)
	ok(bool(fl.data().get("home_event", false)) and fl.step_id() == "pizza", "home event fired: Theo* + pizza (step '%s')" % fl.step_id())
	ok(fl.pizza_node.visible, "pizza box on the floor")
	var th: TownNPC = m.npc(FreeLoop.THEO)
	ok(th != null and th.global_position.distance_to(Vector3(4.4, WorldBuilder.FLOOR_Y, -10.6)) < 0.5, "Theo* is in 3A")
	if stills:
		_cam_at(Vector3(-1.5, WorldBuilder.FLOOR_Y + 2.6, -5.0), Vector3(3.4, WorldBuilder.FLOOR_Y + 0.9, -10.2), 60.0)
		await _frames(10)
		await _shot("loop_03_home_event.png")
		_player_cam()
	var h0 := Needs.get_need(st, "hunger")
	ok(_press("beat:loop:pizza"), "[E] grab a slice")
	ok(Needs.get_need(st, "hunger") > h0 and fl.step_id() == "surf", "slice eaten (Hunger %d -> %d) -> get online" % [int(h0), int(Needs.get_need(st, "hunger"))])
	# 7. the laptop: HarborNet (in-game sites only)
	ok(fl.open_laptop(), "[L] opens the laptop")
	await _frames(3)
	var term = m.terminal
	ok(term.is_open and term.output.get_parsed_text().find("HarborNet") >= 0, "the CampusOS terminal opens straight onto HarborNet")
	term.run_command("web 2")
	await _frames(2)
	ok(term.output.get_parsed_text().find("NEON JOUST") >= 0, "surfing: pixelarcade.gg loads (fictional, offline)")
	ok(bool(fl.data().get("done", false)) and not fl.active(), "loop done after surfing")
	if stills:
		m.player.camera.current = true
		await _frames(10)
		await _shot("loop_06_harbornet_laptop.png")
	term.close()
	await _frames(2)
	ok(not m.player.frozen, "closing the laptop hands control back")
	# 8. back to the cafe: Peyton's menu + Mara's till Tap ("The double-charge")
	await _walk([Vector3(3.5, fy, -11.6), Vector3(6.4, fy, -11.6), Vector3(7.2, fy, -11.0), m.world.refs["stairs_top"] + Vector3(0, 0.1, 0), m.world.refs["stairs_bottom"] + Vector3(0, 0.1, 0), Vector3(7.2, 0.1, -0.6)])
	await _walk(_street_route(m.player.global_position, door))
	ok(_press("beat:interior:enter:cafe_row_coffee"), "after the loop: back into Cafe Row Coffee")
	await _frames(5)
	await _walk([Interiors.BASE + it.node.counter_front + Vector3(0, 0.1, 0)], 2.0)
	st.flags["fatigue"] = true
	var mm0: int = st.money
	var hh0 := Needs.get_need(st, "hunger")
	ok(_press("beat:loop:till_ask"), "Mara flags the till once Rook's gig is paid")
	ok(await _pick(1), "'Order something' from Mara's prompt")
	ok(await _pick(2), "order Mara's mystery muffin")
	ok(st.money == mm0 - 2 and Needs.get_need(st, "hunger") > hh0 and Needs.fatigued(st), "muffin: -$2, Hunger %d -> %d, fatigue NOT cleared (food isn't coffee)" % [int(hh0), int(Needs.get_need(st, "hunger"))])
	st.money += 10   # pocket money from the test, so the drip is affordable whatever the run
	var mm1: int = st.money
	ok(fl.order_item("drip") and st.money == mm1 - 3 and not Needs.fatigued(st), "drip coffee: -$3, fatigue cleared")
	ok(_press("beat:loop:till_ask"), "[E] Mara: the till")
	ok(await _pick(0), "take a look at the till (Tap)")
	var tap: TillTap = fl.till
	ok(tap.is_open and tap.tiles.size() == 16 and tap.answer().size() == 3 and m.player.frozen, "Tap opens: 4x4 receipts, 3 doubles, player frozen")
	var wrong_i := -1
	for i in tap.tiles.size():
		if int(tap.tiles[i]["pair"]) < 0:
			wrong_i = i
			break
	var tl0: float = tap.time_left
	tap.press(wrong_i)
	ok(tap.wrong == 1 and tap.time_left <= tl0 - 1.9, "a wrong tap costs 2 s (%.1f -> %.1f)" % [tl0, tap.time_left])
	var a0: int = tap.attempt
	var w2 := wrong_i
	for k in 2:
		for i in tap.tiles.size():
			if int(tap.tiles[i]["pair"]) < 0:
				w2 = i
				break
		tap.press(w2)
	ok(tap.attempt == a0 + 1 and tap.wrong == 0 and tap.found.is_empty(), "three wrong taps reshuffle the roll (no fail)")
	for f in 60 * 46:
		await physics_frame
		if tap.attempt > a0 + 1:
			break
	ok(tap.attempt == a0 + 2 and tap.is_open, "the 45 s soft timer resets the grid, Tap stays open")
	ok(not tap.refund(), "REFUND is locked until all 3 doubles are found")
	for i in tap.answer():
		tap.press(i)
	if stills:
		m.player.camera.current = true
		await _frames(10)
		await _shot("loop_07_till_tap.png")
	var mm2: int = st.money
	ok(tap.refund(), "REFUND the three doubles")
	await _frames(2)
	ok(not tap.is_open and not m.player.frozen and st.money == mm2 + 15 and bool(fl.data().get("free_latte")) and bool(fl.data().get("till_done")), "till gig: +$15, free latte banked, control back")
	var mm3: int = st.money
	ok(_press("beat:loop:menu") and await _pick(0) and st.money == mm3 and not bool(fl.data().get("free_latte")), "the free latte is free (and used up)")
	ok(m.clock.minute > t_start, "the loop took game time (%.0f -> %.0f)" % [t_start, m.clock.minute])
	var sig := str(fl.log_events) + "|" + str(fl.till.log_events) + "|" + str(it.log_events) + "|%d|%d|%d|%d|%d" % [st.money, int(Needs.get_need(st, "energy") * 10), int(Needs.get_need(st, "hunger") * 10), int(Needs.get_need(st, "social") * 10), int(m.clock.minute * 10)]
	note("log " + str(fl.log_events))
	print("LOOP_HASH ", sig.md5_text())
	if stills:
		await _peds_still()

func _peds_still() -> void:
	m.traffic.set_density("medium")
	m.hud_clock.get_parent().visible = false
	for ch in m.find_children("*", "CanvasLayer", true, false):
		(ch as CanvasLayer).visible = false
	# two townsfolk sent across the Cafe Row mid-block crosswalk (x -0.5), one each way, through the real kerb gate
	var pn: PedNet = m.traffic.ped
	var cw := pn.crosswalk_at(Vector2(-0.5, 4.5))
	var sent: Array = []
	for i in 2:
		var w: TownWalker = m.town_npcs[i]
		w.release()
		w.far = false
		w.visible = true
		var z0 := -1.5 if i == 0 else 10.5
		var z1 := 10.5 if i == 0 else -1.5
		w.position = Vector3(-6.0 + i * 11.0, 0.0, z0)
		w._base_ok = false
		w._path.clear()
		w._path_cw.clear()
		for q in [[Vector3(-0.5 - 0.6 * (1 - 2 * i), 0, z0), -1], [Vector3(-0.5 - 0.6 * (1 - 2 * i), 0, z1), cw], [Vector3(6.0 - i * 11.0, 0, z1), -1]]:
			w._path.append(q[0])
			w._path_cw.append(q[1])
		sent.append(w)
	var best: TownWalker = null
	for f in 60 * 40:
		await physics_frame
		for w in sent:
			if w._on_cw >= 0 and absf(w.position.z - 4.5) < 2.5:
				best = w
		if best:
			break
	if best == null:
		note("nobody got onto the Cafe Row crosswalk in 40 s; skipping the crossing still")
		return
	var p := best.global_position
	_cam_at(Vector3(-14.0, 3.6, 6.5), Vector3(-0.5, 0.8, 4.5), 55.0)
	await _frames(20)
	note("crossing still: %s at %s" % [best.npc_name, str(p)])
	await _shot("loop_04_cafe_row_crossing.png")
