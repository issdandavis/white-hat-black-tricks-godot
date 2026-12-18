extends SceneTree
## Dec 12: scripted runs of the Cafe Row Skatepark around the real player.gd (no town, no story):
##   1. ride the bowl (up the wall and back, board stays on the surface normal, no bail)
##   2. quarter pipe: air off the lip, clean landing back on the deck
##   3. ollie on the flat, clean land
##   4. combo: ollie + kickflip + grab (+ 180) lands clean, banks after a roll
##   5. forced bad landing (nose 80 deg off) bails: cause landing
##   6. flip still running at touchdown bails: cause unfinished_trick
##   7. wall hit at speed bails: cause wall; stairs hit bails
##   8. rail: grind with the balance meter countered holds to the end; with no input loses balance (cause balance)
##   9. every bail ends with the rider up and back on the board (~2 s) and the combo cleared
## Prints SKATEPARK_CHECK PASS n/n and SKATEPARK_HASH (the event stream; two runs must match).
##   godot --headless --fixed-fps 60 --path . -s res://tools/skatepark_check.gd
var world: Node3D
var pl
var route: RouteNet
var park: SkatePark
var events: Array = []
var fails: Array = []
var passes := 0

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("PARK_OK   ", label)
	else:
		fails.append(label)
		print("PARK_FAIL ", label)

func tap(action: String, frames := 2) -> void:
	Input.action_press(action)
	await _frames(frames)
	Input.action_release(action)

func place(pos: Vector3, hd: float, spd: float, seed_ := 1212) -> void:
	pl._end_grind("reset")
	pl._grind_cd = 0.0
	if pl.board_state == "ground":
		pl.pick_up_board()
	pl.bail_t = 0.0
	pl.global_position = pos
	pl.velocity = Vector3.ZERO
	pl.model.rotation = Vector3(0, hd, 0)
	if pl.board_state != "ride":
		pl.board_action()
	pl.set_park_mode(true, seed_)
	pl.heading = hd
	pl.speed = spd
	pl.velocity = Vector3(sin(hd), 0, cos(hd)) * spd
	pl._airborne = false
	pl._flip_t = 0.0
	pl.flip_roll = 0.0
	pl._pitch_off = 0.0
	pl._jump_buf = 0.0
	pl._buf_fire = false
	pl._charge_lock = false
	pl._charging = false
	pl._charge = 0.0
	await _frames(2)
	for i in 20:
		if pl.is_on_floor():
			break
		await physics_frame
	pl._jump_buf = 0.0
	pl._buf_fire = false
	pl._charge_lock = false
	pl.heading = hd
	pl.speed = spd

## Hold Space for frames, release (the pop fires on release).
func pop(frames: int) -> void:
	Input.action_press("jump")
	await _frames(frames)
	Input.action_release("jump")
	await _frames(1)

## Put the rider in the air (mid-fall) at pos with a velocity; heading hd. For landing-on-a-transition cases.
func place_air(pos: Vector3, hd: float, vel: Vector3, pitch: float) -> void:
	await place(Vector3(0, 0.05, 16.0), hd, 0.0)
	pl.global_position = pos
	pl.heading = hd
	pl.model.rotation = Vector3(0, hd, 0)
	pl.velocity = vel
	pl.speed = Vector2(vel.x, vel.z).length()
	pl._airborne = true
	pl._takeoff_y = pos.y + 0.4
	pl._air_t = 0.3
	pl._air_spin = 0.0
	pl.air_pitch = pitch
	pl.move_and_slide()          # refresh is_on_floor() for the new spot (a stale true would "land" at once)
	await _frames(1)

func counter_manual() -> void:
	Input.action_release("move_forward")
	Input.action_release("move_back")
	if pl.manual_bal > 0.1:
		Input.action_press("move_forward", 0.8)
	elif pl.manual_bal < -0.1:
		Input.action_press("move_back", 0.8)

func counter_lip() -> void:
	Input.action_release("move_forward")
	Input.action_release("move_back")
	if pl.lip_bal > 0.1:
		Input.action_press("move_forward", 0.8)
	elif pl.lip_bal < -0.1:
		Input.action_press("move_back", 0.8)

## Ride at the coping with X (grab) held until the stall catches. Returns true once a lip stall is live.
func lip_catch(pos: Vector3, hd: float, spd: float, seed_: int) -> bool:
	await place(pos, hd, spd, seed_)
	Input.action_press("grab")
	for i in 260:
		await physics_frame
		if not pl.lip.is_empty():
			return true
		if pl.bail_t > 0.0:
			break
	Input.action_release("grab")
	return false

## Hold the stall for frames (countering the meter if asked), then let go of X.
func lip_hold(frames: int, counter: bool) -> void:
	for i in frames:
		await physics_frame
		if pl.lip.is_empty():
			break
		if counter:
			counter_lip()
	Input.action_release("grab")
	Input.action_release("move_forward")
	Input.action_release("move_back")

func cam_inside() -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var sph := SphereShape3D.new()
	sph.radius = 0.12
	q.shape = sph
	q.transform = Transform3D(Basis(), pl.camera.global_position)
	q.collision_mask = 1
	q.exclude = [pl.get_rid()]
	return world.get_world_3d().direct_space_state.intersect_shape(q, 1).size() > 0

## Ride a run and report [camera-inside-geometry frames, mean camera height over the rider while in the pit, frames in pit].
func cam_run(pos: Vector3, hd: float, spd: float, frames: int) -> Array:
	await place(pos, hd, spd, 9)
	var inside := 0
	var pit_h := 0.0
	var pit_n := 0
	for i in frames:
		await physics_frame
		if i < 20:
			continue
		if cam_inside():
			inside += 1
		if pl.global_position.y < -0.5:
			pit_n += 1
			pit_h += pl.camera.global_position.y - pl.global_position.y
	return [inside, pit_h / maxf(pit_n, 1), pit_n]

func kinds(from: int) -> Array:
	var out: Array = []
	for e in events.slice(from):
		out.append(e["kind"] + ("(" + str(e["cause"]) + ")" if e.has("cause") else ""))
	return out

func has_ev(from: int, kind: String, cause := "") -> bool:
	for e in events.slice(from):
		if e["kind"] == kind and (cause == "" or str(e.get("cause", "")) == cause):
			return true
	return false

func wait_until(cond: Callable, max_frames: int) -> int:
	for i in max_frames:
		await physics_frame
		if cond.call():
			return i
	return -1

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	load("res://scripts/main.gd").setup_input()
	world = Node3D.new()
	world.name = "ParkLab"
	root.add_child(world)
	route = RouteNet.new()
	world.add_child(route)
	pl = load("res://scripts/player.gd").new()
	pl.name = "Player"
	pl.position = Vector3(0, 0.1, 15.5)
	world.add_child(pl)
	pl.route = route
	pl.skate_event.connect(func(k, e): events.append(e))
	park = SkatePark.new()
	world.add_child(park)
	park.build(route, pl)
	await _frames(10)
	print("PARK physics=", ProjectSettings.get_setting("physics/3d/physics_engine"), " rails=", route.edges.size(), " park_mode=", pl.park_mode)
	ok(pl.park_mode and route.edges.size() == 9, "park builds: park_mode on, 2 rails + 7 coping lips registered")

	# ---- 1. bowl: up the east wall (2 m) and back down, board on the surface normal ----
	var n0 := events.size()
	await place(Vector3(-10.0, -1.95, -8.0), PI / 2, 6.4)
	var max_y := -9.0
	var min_y := 9.0
	var worst_dot := 1.0
	var grounded := 0
	for i in 330:
		await physics_frame
		max_y = maxf(max_y, pl.global_position.y)
		min_y = minf(min_y, pl.global_position.y)
		if pl.is_on_floor() and pl.bail_t <= 0.0:
			grounded += 1
			worst_dot = minf(worst_dot, pl.board.global_transform.basis.y.dot(pl.get_floor_normal()))
	print("PARK bowl: max_y=%.2f min_y=%.2f worst board-vs-normal dot=%.3f grounded=%d events=%s" % [max_y, min_y, worst_dot, grounded, kinds(n0)])
	ok(max_y > -0.6, "bowl: rode up the wall (peak %.2f m)" % max_y)
	ok(min_y > -2.3 and min_y < -1.0, "bowl: stayed in the pit (low %.2f m)" % min_y)
	ok(worst_dot > 0.93, "bowl: board stays on the surface normal (worst dot %.3f)" % worst_dot)
	ok(not has_ev(n0, "bail"), "bowl: no bail")
	ok(has_ev(n0, "revert"), "bowl: rolls back in (revert)")

	# ---- 2. quarter pipe: air off the lip ----
	n0 = events.size()
	await place(Vector3(0.0, 0.05, 3.0), PI, 8.6)
	var top := 0.0
	var flew := false
	for i in 300:
		await physics_frame
		top = maxf(top, pl.global_position.y)
		if not pl.is_on_floor() and pl.global_position.y > 2.0:
			flew = true
	print("PARK quarter: top=%.2f flew=%s events=%s" % [top, flew, kinds(n0)])
	ok(top > 2.6 and flew, "quarter pipe: airs off the lip (peak %.2f m)" % top)
	ok(has_ev(n0, "land") and not has_ev(n0, "bail"), "quarter pipe: lands clean, no bail")

	# ---- 3. ollie on the flat ----
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.0), PI, 5.0)
	await tap("jump", 2)
	var apex := 0.0
	for i in 90:
		await physics_frame
		apex = maxf(apex, pl.global_position.y)
	print("PARK ollie: apex=%.2f events=%s" % [apex, kinds(n0)])
	ok(apex > 0.4 and apex < 1.0, "ollie: apex %.2f m in 0.4-1.0" % apex)
	ok(has_ev(n0, "pop") and has_ev(n0, "land") and not has_ev(n0, "bail"), "ollie: pop + clean land")

	# ---- 3b. ollie charge: hold = crouch, pop fires on release, height scales with the charge ----
	var apexes: Array = []
	var charges: Array = []
	var fired_early := false
	for fr in [2, 12, 30]:
		n0 = events.size()
		await place(Vector3(-1.0, 0.05, 15.0), PI, 5.0)
		Input.action_press("jump")
		await _frames(fr)
		fired_early = fired_early or has_ev(n0, "pop")
		Input.action_release("jump")
		await _frames(1)
		var pk := 0.0
		for i in 80:
			await physics_frame
			pk = maxf(pk, pl.global_position.y)
		apexes.append(pk)
		var ch := -1.0
		for e in events.slice(n0):
			if e["kind"] == "pop":
				ch = float(e.get("charge", -1.0))
		charges.append(ch)
	print("PARK charge: apexes=", apexes, " charges=", charges)
	ok(not fired_early, "charge: nothing pops while the button is held")
	ok(apexes[0] < apexes[1] and apexes[1] < apexes[2], "charge: apex grows with the hold (%.2f < %.2f < %.2f)" % [apexes[0], apexes[1], apexes[2]])
	ok(apexes[0] > 0.35 and apexes[0] < 0.6 and apexes[2] > 0.75 and apexes[2] < 1.0, "charge: tap %.2f m, full %.2f m" % [apexes[0], apexes[2]])
	ok(charges[2] >= 0.399 and charges[2] <= 0.401 and charges[1] > 0.15 and charges[1] < 0.25 and charges[0] < 0.06, "charge: pop events carry the charge %s" % str(charges))
	# landing buffer: press up to 120 ms before touchdown -> the pop fires on touchdown
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.0), PI, 5.0)
	await pop(2)
	await wait_until(func(): return pl.velocity.y < -1.0 and pl.global_position.y < 0.2, 90)
	await tap("jump", 2)
	await _frames(14)
	var pops := 0
	for e in events.slice(n0):
		if e["kind"] == "pop":
			pops += 1
	print("PARK buffer: ", kinds(n0))
	ok(pops == 2 and has_ev(n0, "land"), "landing buffer: a pop pressed just before touchdown fires on touchdown")

	# ---- 4. combo: ollie + kickflip + grab ----
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.5), PI, 5.0)
	await pop(24)
	await _frames(4)
	await tap("trick_flip", 2)
	Input.action_press("grab")
	await _frames(24)
	Input.action_release("grab")
	await wait_until(func(): return pl.is_on_floor() and pl.bail_t <= 0.0, 120)
	await _frames(3)
	var names: Array = pl.combo_names.duplicate()
	print("PARK combo: ", names, " pts=", pl.combo_pts, " events=", kinds(n0), " ", events.slice(n0))
	ok(names.has("Kickflip") and names.has("Indy Grab"), "combo: Kickflip + Indy Grab landed (%s)" % str(names))
	ok(not has_ev(n0, "bail"), "combo: clean landing")
	await _frames(130)
	ok(has_ev(n0, "combo_bank") and pl.score_total > 0 and pl.combo_names.is_empty(), "combo: banks after rolling (score %d)" % pl.score_total)

	# ---- 4b. 180 ----
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.5), PI, 5.0)
	await tap("jump", 2)
	Input.action_press("move_right")
	await _frames(44)
	Input.action_release("move_right")
	await wait_until(func(): return pl.is_on_floor() and pl.bail_t <= 0.0, 120)
	await _frames(3)
	print("PARK 180: ", pl.combo_names, " events=", kinds(n0))
	ok(pl.combo_names.has("180") and not has_ev(n0, "bail"), "180: spun and landed (%s)" % str(pl.combo_names))

	# ---- 5a. manual keeps the combo alive (own balance meter) ----
	n0 = events.size()
	await place(Vector3(-12.0, 0.05, 6.5), PI / 2, 5.0, 31)
	await pop(24)
	await wait_until(func(): return pl.is_on_floor() and pl.combo_names.size() > 0, 150)
	Input.action_press("manual")
	var mt := 0
	var mmax := 0.0
	var banked_in_manual := false
	for i in 140:
		await physics_frame
		if pl.manual:
			mt += 1
			mmax = maxf(mmax, absf(pl.manual_bal))
			counter_manual()
		if has_ev(n0, "combo_bank"):
			banked_in_manual = true
	Input.action_release("manual")
	Input.action_release("move_forward")
	Input.action_release("move_back")
	await _frames(3)
	print("PARK manual: ticks=%d max|bal|=%.2f names=%s events=%s" % [mt, mmax, str(pl.combo_names), kinds(n0)])
	ok(mt > 110 and mmax > 0.02 and mmax < 1.0 and not has_ev(n0, "bail"), "manual: held %d ticks with the meter countered (max |b| %.2f)" % [mt, mmax])
	ok(not banked_in_manual and pl.combo_names.has("Ollie") and pl.combo_names.has("Manual"), "manual: keeps the combo alive past the bank window (%s)" % str(pl.combo_names))
	await _frames(130)
	ok(has_ev(n0, "combo_bank") and pl.score_total > 0, "manual: combo with the manual banks after (score %d)" % pl.score_total)
	# no input -> loses the manual
	n0 = events.size()
	await place(Vector3(-12.0, 0.05, 6.5), PI / 2, 5.0, 31)
	Input.action_press("manual")
	await wait_until(func(): return pl.bail_t > 0.0, 300)
	Input.action_release("manual")
	print("PARK manual(no input): ", kinds(n0))
	ok(has_ev(n0, "manual_start") and has_ev(n0, "bail", "balance"), "manual: no input loses the balance (cause balance)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0, 200)

	# ---- 5b. revert: land on a transition, tap Ctrl within 150 ms ----
	n0 = events.size()
	await place_air(Vector3(-3.9, -0.95, -8.0), -PI / 2, Vector3(-0.6, -2.0, 0.0), -0.55)
	await wait_until(func(): return pl.is_on_floor(), 60)
	var h_land: float = pl.heading
	await tap("manual", 3)
	await _frames(4)
	print("PARK revert: ", kinds(n0), " names=", pl.combo_names, " heading %.2f -> %.2f" % [h_land, pl.heading], " ", events.slice(n0))
	var rv := false
	for e in events.slice(n0):
		if e["kind"] == "revert" and str(e.get("why", "")) == "landing":
			rv = true
	ok(rv and not has_ev(n0, "bail"), "revert: Ctrl tap just after landing on a transition (no bail)")
	ok(pl.combo_names.has("Revert"), "revert: joins the combo (%s)" % str(pl.combo_names))
	await _frames(100)
	ok(not pl.combo_names.is_empty() or has_ev(n0, "combo_bank"), "revert: combo survives the transition")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0 and pl.is_on_floor(), 300)

	# ---- 5c. lip stalls on quarter, half-pipe and bowl coping ----
	var lip_cases := [
		["quarter pipe", Vector3(0.0, 0.05, 3.0), PI, 8.2, 2.58],
		["half-pipe", Vector3(13.5, 0.05, -8.0), -PI / 2, 7.8, 2.58],
		["bowl coping", Vector3(-10.0, -1.95, -8.0), PI / 2, 7.4, 0.0],
	]
	for lc in lip_cases:
		n0 = events.size()
		var caught: bool = await lip_catch(lc[1], lc[2], lc[3], 41)
		var ly: float = pl.global_position.y
		await lip_hold(50, true)
		await wait_until(func(): return pl.is_on_floor() and pl.bail_t <= 0.0 and pl.lip.is_empty(), 200)
		await _frames(3)
		print("PARK lip(%s): caught=%s y=%.2f names=%s events=%s %s" % [lc[0], caught, ly, str(pl.combo_names), kinds(n0), str(events.slice(n0))])
		ok(caught and absf(ly - float(lc[4])) < 0.15, "lip stall: %s caught at the coping (y %.2f)" % [lc[0], ly])
		ok(has_ev(n0, "lip_start") and has_ev(n0, "lip_end") and has_ev(n0, "land") and not has_ev(n0, "bail"), "lip stall: %s hold, drop in, clean land" % lc[0])
		ok(pl.combo_names.has("Lip stall") or has_ev(n0, "combo_bank"), "lip stall: %s scores into the combo" % lc[0])
		await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0 and pl.is_on_floor(), 300)
	# too long on the lip (balance countered the whole way) -> lip_overhold
	n0 = events.size()
	var c2: bool = await lip_catch(Vector3(0.0, 0.05, 3.0), PI, 8.2, 41)
	await lip_hold(150, true)
	await wait_until(func(): return pl.bail_t > 0.0, 60)
	print("PARK lip(overhold): ", kinds(n0))
	ok(c2 and has_ev(n0, "bail", "lip_overhold"), "lip stall: held past 1.5 s bails (lip_overhold)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0 and pl.is_on_floor(), 300)
	# no balance input -> loses the stall
	n0 = events.size()
	var c3: bool = await lip_catch(Vector3(-10.0, -1.95, -8.0), PI / 2, 7.4, 41)
	await lip_hold(150, false)
	await wait_until(func(): return pl.bail_t > 0.0, 60)
	print("PARK lip(no input): ", kinds(n0))
	ok(c3 and has_ev(n0, "bail", "balance"), "lip stall: no balance input loses it (balance)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0 and pl.is_on_floor(), 300)

	# ---- 5. forced bad landing ----
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.5), PI, 5.0)
	await tap("jump", 2)
	await _frames(18)
	pl._pitch_off = 1.4
	pl.air_pitch = 1.4
	await wait_until(func(): return pl.bail_t > 0.0, 120)
	print("PARK badland: ", kinds(n0))
	ok(has_ev(n0, "bail", "landing"), "forced bad landing bails (cause landing)")
	var t_bail := 0
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0, 200)
	await _frames(2)
	ok(pl.board_state == "ride" and absf(pl.model.rotation.x) < 0.01 and pl.combo_names.is_empty(), "bail: rider up and back on the board, combo cleared")

	# ---- 6. unfinished flip ----
	n0 = events.size()
	await place(Vector3(-1.0, 0.05, 15.5), PI, 5.0)
	await tap("jump", 2)
	await _frames(26)
	await tap("trick_flip", 2)
	await wait_until(func(): return pl.bail_t > 0.0, 120)
	print("PARK unfinished: ", kinds(n0))
	ok(has_ev(n0, "bail", "unfinished_trick"), "flip still running at touchdown bails (unfinished_trick)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0, 200)

	# ---- 7. wall hit ----
	n0 = events.size()
	await place(Vector3(-18.0, 0.05, 14.0), -PI / 2, 9.0)
	await wait_until(func(): return pl.bail_t > 0.0, 200)
	print("PARK wall: ", kinds(n0))
	ok(has_ev(n0, "bail", "wall"), "wall hit at speed bails (cause wall)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0, 200)
	n0 = events.size()
	await place(Vector3(-18.0, 0.05, 14.0), -PI / 2, 2.5)
	await _frames(150)
	ok(not has_ev(n0, "bail"), "slow wall bump does not bail")

	# ---- 8. rail grind: balance countered ----
	n0 = events.size()
	await place(Vector3(8.0, 0.05, 17.6), PI, 6.5, 77)
	await tap("jump", 2)
	var held := 0
	var max_bal := 0.0
	for i in 400:
		await physics_frame
		if not pl.grinding.is_empty():
			held += 1
			max_bal = maxf(max_bal, absf(pl.grind_bal))
			Input.action_release("move_left")
			Input.action_release("move_right")
			if pl.grind_bal > 0.1:
				Input.action_press("move_left", 0.8)
			elif pl.grind_bal < -0.1:
				Input.action_press("move_right", 0.8)
		elif held > 0:
			break
	Input.action_release("move_left")
	Input.action_release("move_right")
	print("PARK rail(balanced): grind ticks=%d max|bal|=%.2f events=%s" % [held, max_bal, kinds(n0)])
	ok(has_ev(n0, "grind_start") and held > 90 and not has_ev(n0, "bail"), "rail: grind held to the end with balance countered (%d ticks, max |b| %.2f)" % [held, max_bal])
	ok(max_bal > 0.02 and max_bal < 1.0, "rail: balance meter moved but stayed under 1")
	await _frames(60)
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0 and pl.is_on_floor(), 200)
	# no input -> falls off
	n0 = events.size()
	await place(Vector3(8.0, 0.05, 17.6), PI, 6.5, 77)
	await tap("jump", 2)
	await wait_until(func(): return pl.bail_t > 0.0, 400)
	print("PARK rail(no input): ", kinds(n0))
	ok(has_ev(n0, "grind_start") and has_ev(n0, "bail", "balance"), "rail: no input loses balance (cause balance)")
	await wait_until(func(): return pl.board_state == "ride" and pl.bail_t <= 0.0, 200)
	await _frames(2)
	ok(pl.board_state == "ride", "rail bail: back on the board")

	# ---- 8b. skate camera: speed follow, air lean-back, readable in the pit, never inside geometry ----
	await place(Vector3(-1.0, 0.05, 15.0), PI, 0.0, 12)
	await _frames(100)
	var fov0: float = pl.camera.fov
	var len0: float = pl.spring.spring_length
	await place(Vector3(-1.0, 0.05, 17.5), PI, 9.0, 12)
	await _frames(70)
	var fov9: float = pl.camera.fov
	var len9: float = pl.spring.spring_length
	print("PARK camera: standing fov=%.1f len=%.2f  at 9 m/s fov=%.1f len=%.2f" % [fov0, len0, fov9, len9])
	ok(fov9 - fov0 > 5.0 and len9 - len0 > 0.5, "camera: wider and longer with speed (fov %.1f -> %.1f, arm %.2f -> %.2f)" % [fov0, fov9, len0, len9])
	await place(Vector3(-1.0, 0.05, 15.0), PI, 5.0, 12)
	await _frames(60)
	var len_g: float = pl.spring.spring_length
	await pop(24)
	await wait_until(func(): return pl._air_t > 0.45, 90)
	var len_air: float = pl.spring.spring_length
	var tilt_air: float = pl._cam_tilt
	print("PARK camera air: arm %.2f -> %.2f tilt %.3f" % [len_g, len_air, tilt_air])
	ok(len_air - len_g > 0.5 and tilt_air > 0.08, "camera: leans back and looks up in the air (arm +%.2f, tilt %.2f rad)" % [len_air - len_g, tilt_air])
	var cb: Array = await cam_run(Vector3(-10.0, -1.95, -8.0), PI / 2, 6.4, 330)
	var ch: Array = await cam_run(Vector3(13.5, 0.05, -8.0), -PI / 2, 8.2, 300)
	var cq: Array = await cam_run(Vector3(0.0, 0.05, 3.0), PI, 8.6, 300)
	print("PARK camera runs: bowl=%s half=%s quarter=%s" % [str(cb), str(ch), str(cq)])
	ok(cb[0] == 0 and ch[0] == 0 and cq[0] == 0, "camera: never inside geometry (bowl %d, half-pipe %d, quarter pipe %d frames)" % [cb[0], ch[0], cq[0]])
	ok(cb[2] > 200 and cb[1] > 1.3, "camera: stays above the rider in the pit (%.2f m over %d frames)" % [cb[1], cb[2]])

	# ---- 9. door area data ----
	ok(Interiors.DOORS.has("skatepark") and bool(Interiors.DOORS["skatepark"].get("keep_board", false)), "Interiors: skatepark door registered, keeps the board")

	# ---- 10. Dec 17: curved cedar-log kit, MLPathBender, 9-pack/146-clip MotionPackBank, and Day-Cycle lighting ----
	ok(park.cedar_nodes.size() >= 4, "cedar kit: %d GLB showcase nodes mounted" % park.cedar_nodes.size())
	var ml_out: Dictionary = park.ml_bend_preview(6.0, 0.25)
	ok(park.ml_bender != null and park.ml_bender.loaded and ml_out.has("board_carve_roll") and is_finite(float(ml_out["board_carve_roll"])), "MLPathBender: policy loaded & 60Hz inference finite")
	var rg_pack: Dictionary = park.motion_bank.get_pack("recovery_getup")
	var rg_cid: String = str((rg_pack.get("clips", [{}])[0] as Dictionary).get("clip_id", ""))
	var q20: PackedFloat32Array = park.motion_bank.sample_q("recovery_getup", rg_cid, 0.35, false)
	ok(park.motion_bank.pack_count() == 9 and park.motion_bank.total_clip_count() == 146 and q20.size() == 20, "MotionPackBank: %d packs / %d clips / %d DOFs" % [park.motion_bank.pack_count(), park.motion_bank.total_clip_count(), q20.size()])
	park.set_day_phase("morning")
	var e_morn: float = float((park._flood_spots[0] as SpotLight3D).light_energy)
	park.set_day_phase("golden")
	var e_gold: float = float((park._flood_spots[0] as SpotLight3D).light_energy)
	park.set_day_phase("dusk")
	var e_dusk: float = float((park._flood_spots[0] as SpotLight3D).light_energy)
	ok(e_morn == 0.0 and e_gold > 0.0 and e_dusk > 15.0, "day-cycle floodlights: morning %.1f -> golden %.1f -> dusk %.1f" % [e_morn, e_gold, e_dusk])

	# ---- 11. Dec 17 Studio Handoffs: Skatepark ML Policy A/B, Blend Bridge (10 states / 32 transitions), 8-Skater NPC Cast ----
	ok(park.coastal_env != null and park.coastal_env.props_loaded >= 10 and park.coastal_env.foliage_instances >= 50, "coastal env: %d props & %d instanced foliage" % [park.coastal_env.props_loaded if park.coastal_env else 0, park.coastal_env.foliage_instances if park.coastal_env else 0])
	var ml_sk_out: Dictionary = park.ml_bend_preview(6.0, 0.25)
	var ab_swapped: bool = park.set_ml_policy("baseline")
	var ml_base_out: Dictionary = park.ml_bend_preview(6.0, 0.25)
	park.set_ml_policy("skatepark")
	ok(park.ml_policy_mode == "skatepark" and ab_swapped and ml_sk_out.has("board_carve_roll") and ml_base_out.has("board_carve_roll"), "MLPathBender A/B: skatepark & baseline policies load and switch cleanly")
	var bb := SkateparkBlendBridge.new()
	var bb_ok: bool = bb.load_table("res://data/skatepark/skatepark_mocap_blends.json")
	var tr_ok: bool = bb.request_state("push") and bb.request_state("cruise") and bb.request_state("ollie_pop")
	var pose20: Dictionary = bb.advance(0.05)
	ok(bb_ok and bb.states.size() == 10 and bb.transitions.size() == 32 and tr_ok and pose20.size() == 20, "SkateparkBlendBridge: %d states / %d transitions / %d DOFs" % [bb.states.size(), bb.transitions.size(), pose20.size()])
	var dir: SkateparkNpcDirector = park.npc_cast.director if park.npc_cast != null else null
	var cast_ok: bool = dir != null and dir.cast_order.size() == 8
	park.set_day_phase("morning")
	var n_morn: int = dir.present_npcs().size() if dir != null else 0
	park.set_day_phase("golden")
	var n_gold: int = dir.present_npcs().size() if dir != null else 0
	park.set_day_phase("dusk")
	var n_dusk: int = dir.present_npcs().size() if dir != null else 0
	var r_pre: int = park.npc_cast.reaction_count if park.npc_cast != null else 0
	if dir != null:
		dir.on_trick_landed("kickflip", 3, 0.8, 0.9, "bowl_lip", 999.0)
	var r_post: int = park.npc_cast.reaction_count if park.npc_cast != null else 0
	ok(cast_ok and n_morn > 0 and n_gold > 0 and n_dusk > 0 and r_post > r_pre, "SkateparkNpcDirector: 8-skater cast (present %d/%d/%d, reactions +%d)" % [n_morn, n_gold, n_dusk, r_post - r_pre])

	ok(park.audio_ctrl != null and park.audio_ctrl.loaded_count == 31, "SkateparkAudio: %d/31 Ogg Vorbis streams loaded (headless-safe)" % [park.audio_ctrl.loaded_count if park.audio_ctrl != null else 0])

	var h := ""
	var parts: Array = []
	for e in events:
		parts.append("%s:%s:%s:%d" % [e["kind"], str(e.get("cause", e.get("from", e.get("name", "")))), str(e.get("why", "")), int(e.get("speed", 0.0) * 10.0)])
	h = "|".join(parts).md5_text()
	print("SKATEPARK_EVENTS ", events.size())
	print("SKATEPARK_HASH ", h)
	if fails.is_empty():
		print("SKATEPARK_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("SKATEPARK_CHECK FAIL %d/%d: %s" % [passes, passes + fails.size(), "; ".join(fails)])
		quit(1)
