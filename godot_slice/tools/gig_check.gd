extends SceneTree
## Dec 22: plays the daily gigs (scripts/daily_gigs.gd) headlessly on the real main.tscn, through the same
## prompts a player gets (main._update_focus -> _focus -> main._interact, the ChoiceMenu picks, the till buttons).
## Five days in a row: one gig a day, no kind twice running, saying no is free, the same gig after a save + load
## in the middle, paid once. Then the day's edges, every place a gig can send Jules, and the choice over 60 days.
## Run:   godot --headless --fixed-fps 60 --path godot_slice -s res://tools/gig_check.gd -- --gigs
## Guard: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/gig_check.gd -- --day1
##        (FIRST DAY, DAY TWO and the unfinished loop: no gigs at all; they start by themselves after the loop)
## Saves go to their own file, never the player's.
const MAIN_SCENE := "res://scenes/main.tscn"
const SAVE := "user://gig_check_save.json"
var m: Node
var dg                                # DailyGigs; untyped, so this also loads on a game without it
var passes := 0
var fails: Array = []

func _initialize() -> void:
	_run.call_deferred()

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("GIG_OK   ", label)
	else:
		fails.append(label)
		print("GIG_FAIL ", label)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _finish() -> void:
	GameState.delete_save()
	if fails.is_empty():
		print("GIG_CHECK PASS %d/%d" % [passes, passes])
		quit(0)
	else:
		print("GIG_CHECK FAIL %d/%d: %s" % [fails.size(), passes + fails.size(), "; ".join(fails)])
		quit(1)

func _run() -> void:
	var guard := "--day1" in OS.get_cmdline_user_args()
	GameState.save_path = SAVE
	GameState.delete_save()
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 1500:
		await process_frame
		if current_scene and current_scene.scene_file_path == MAIN_SCENE and current_scene.get("free_loop") != null:
			m = current_scene
			if not guard or m.day_one.active():
				break
	if m == null:
		print("GIG_CHECK FAIL main scene didn't start")
		quit(1)
		return
	dg = m.get("daily_gigs")
	if dg == null:
		print("GIG_CHECK FAIL this game has no daily gigs (main.daily_gigs is missing)")
		quit(1)
		return
	await _frames(20)
	if guard:
		await _guard()
	else:
		await _five_days()
		await _edges()
		await _slips()
		await _places()
		await _fits()
		_many_days()
	_finish()

# ------------------------------------------------------------------ helpers
func _go(p: Vector3) -> void:
	m.player.stand_up(p + Vector3(0, 0.1, 0))
	m.player.velocity = Vector3.ZERO
	await _frames(12)

func _focus() -> String:
	m._update_focus()
	return str(m._focus)

func _press(expect: String) -> bool:
	var f := _focus()
	if not f.begins_with(expect):
		print("GIG_NOTE focus was '%s' (hint '%s'), wanted '%s'" % [f, m.hud_hint.text, expect])
		return false
	m._interact()
	await _frames(1)
	return true

func _pick(i: int) -> bool:
	if not m.beats.menu.is_open:
		return false
	m.beats.menu.pick(i)
	await _frames(2)
	return true

## Pick the one option that contains all of these words.
func _pick_text(bits: Array) -> bool:
	var hits: Array = []
	for i in m.beats.menu.options.size():
		var o := str(m.beats.menu.options[i]).to_lower()
		var all := true
		for b in bits:
			all = all and o.contains(str(b).to_lower())
		if all:
			hits.append(i)
	if hits.size() != 1:
		print("GIG_NOTE %d options match %s in %s" % [hits.size(), bits, m.beats.menu.options])
		return false
	return await _pick(hits[0])

## Go where the way line points, through the cafe door like a player would.
func _to_giver() -> void:
	if str(dg.data()["kind"]) == "till" and m.interiors.current == "":
		await _go(Interiors.DOORS["cafe_row_coffee"]["door"])
		await _press("beat:interior:enter:cafe_row_coffee")
		await _frames(5)
	await _go(dg.target())

func _money_rows() -> int:
	return m.state.flags.get("money_log", []).size()

func _status() -> String:
	return str(dg.data().get("status", ""))

func _posts() -> int:
	var n := 0
	for e in dg.log_events:
		n += 1 if e[0] == "post" else 0
	return n

func _sleep() -> void:
	if m.interiors.current != "":
		m.interiors.exit_interior()
	await _go(m.world.refs["bed"])
	m.beats._sleep_choice(0)
	await _frames(3)
	if m.day_summary.is_open:
		m.day_summary.wake_up()
	await _frames(5)

# ------------------------------------------------------------------ five days
func _five_days() -> void:
	ok(dg.on(), "-- --gigs starts with the loop done and the gigs on")
	var prev := ""
	var seen: Array = []
	for n in 5:
		var day: int = m.clock.day
		var posts0 := _posts()
		if n > 0:
			await _sleep()
			ok(m.clock.day == day + 1 and _posts() == posts0 + 1, "slept: day %d brings one new gig" % m.clock.day)
		var d: Dictionary = dg.data()
		var kind := str(d["kind"])
		ok(_status() == "new" and int(d["day"]) == m.clock.day, "day %d: one gig waiting (%s)" % [m.clock.day, kind])
		ok(kind != prev, "day %d: not yesterday's kind ('%s', then '%s')" % [m.clock.day, prev, kind])
		var told := false
		for e in m.state.flags["notice_log"]:
			told = told or str(e["text"]).begins_with("📱 " + dg.giver_name())
		ok(told, "a phone message from %s says so" % dg.giver_name())
		ok(dg.card.visible and dg.l_way.text.contains(" m"), "the card points the way ('%s')" % dg.l_way.text)
		prev = kind
		seen.append(kind)
		m.clock.paused = true
		# saying no
		await _to_giver()
		var money0: int = m.state.money
		var needs0 := str(Needs.values(m.state))
		ok(await _press("beat:gig:") and m.beats.menu.is_open, "[E] at the giver asks first")
		ok(await _pick(m.beats.menu.options.size() - 1), "say no")
		ok(m.state.money == money0 and str(Needs.values(m.state)) == needs0 and _status() == "new" and not m.player.frozen, "no costs nothing and the gig stays")
		ok(not dg.card.visible, "after a no the card gets out of the way")
		# saying yes, then a save + load in the middle
		ok(await _press("beat:gig:") and await _pick(0) and _status() == "accepted", "say yes")
		if kind == "till":
			ok(dg.tap.is_open and _focus() == "beat:gig:busy", "the till opens, and [E] does nothing behind it")
		await _frames(5)
		await _save_load(kind)
		# play it: a clean run first, then with a wrong try on every second day
		var slip := n % 2 == 1
		var before: int = m.state.money
		var rows := _money_rows()
		await _play(kind, slip)
		var cfg: Dictionary = dg.cfg(kind)
		var paid: int = m.state.money - before
		var full := int(cfg["pay"]) + int(cfg["bonus"])
		ok(_status() == "paid" and _money_rows() == rows + 1, "%s: done and paid in one go" % kind)
		ok(paid >= 12 and paid <= 30 and paid >= int(cfg["pay"]) and (paid < full if slip else paid == full), "%s: $%d (%s run, full pay $%d)" % [kind, paid, "slipped" if slip else "clean", full])
		ok(not m.player.frozen and not m.beats.menu.is_open and not dg.tap.is_open, "control is back")
		# only once
		dg._pay()
		dg.on_choice(0)
		ok(not _focus().begins_with("beat:gig:"), "no gig prompt left at the spot")
		m.save_game()
		m.load_game()
		await _frames(10)
		dg._pay()
		ok(m.state.money == before + paid and _status() == "paid" and str(dg.data()["kind"]) == kind, "after a load: still paid, still $%d" % m.state.money)
		m.clock.paused = false
		var posts := _posts()
		for h in [13.0, 19.0, 22.0]:
			m.clock.minute = maxf(m.clock.minute, h * 60.0)
			await _frames(5)
		ok(_posts() == posts and _status() == "paid", "no second gig the same day")
	var uniq := {}
	for k in seen:
		uniq[k] = true
	ok(uniq.size() == 5, "five days, five kinds (%s)" % ", ".join(seen))

func _save_load(kind: String) -> void:
	var job := str(dg.job)
	var money: int = m.state.money
	m.save_game()
	m.state.money = 999
	dg.data()["kind"] = "nonsense"
	dg.data()["status"] = "new"
	m.load_game()
	await _frames(10)
	ok(str(dg.data()["kind"]) == kind and _status() == "accepted" and str(dg.job) == job and m.state.money == money, "save + load mid-gig: same gig, same puzzle, still accepted")
	ok(not dg.tap.is_open and not m.player.frozen, "the load leaves Jules free to move")

func _play(kind: String, slip: bool) -> void:
	match kind:
		"till":
			await _to_giver()
			ok(await _press("beat:gig:till") and await _pick(0) and dg.tap.is_open, "back to the till")
			if slip:
				for i in dg.tap.tiles.size():
					if int(dg.tap.tiles[i]["pair"]) < 0:
						dg.tap.press(i)
						break
				ok(_status() == "accepted" and dg.tap.is_open, "a wrong tap is not the end")
			for i in dg.tap.answer():
				dg.tap.press(i)
			ok(dg.tap.refund(), "refund the doubles")
		"machine":
			await _go(dg.target())
			ok(await _press("beat:gig:panel"), "[E] open the panel")
			# the answer is read off the words on screen, never from the code
			var t: String = m.beats.menu.title_l.text
			var row := ""
			for r in ["Top", "Middle", "Bottom"]:
				if t.contains(r.to_lower() + " OFF"):
					row = r
			var size := ""
			for s in ["FAT", "THIN"]:
				var word: String = t.get_slice(s + " = ", 1).get_slice(",", 0).get_slice(".", 0)
				if t.contains("NO " + word.to_upper()):
					size = s
			ok(row != "" and size != "", "the clues name one cable (%s row, %s)" % [row, size])
			if slip:
				ok(await _pick_text([row, "THIN" if size == "FAT" else "FAT"]) and _status() == "accepted", "the wrong cable is not the end")
				ok(await _press("beat:gig:panel"), "[E] try again")
			ok(await _pick_text([row, size]), "plug in the loose one")
		"message":
			await _go(dg.target())
			ok(await _press("beat:gig:phone") and m.beats.menu.options.size() == 4, "[E] three messages on her phone")
			if slip:
				ok(await _pick((int(dg.job["scam_at"]) + 1) % 3) and _status() == "accepted", "a wrong guess is not the end")
				ok(await _press("beat:gig:phone"), "[E] look again")
			ok(await _pick(int(dg.job["scam_at"])), "point at the fake one")
			ok(m.beats.menu.is_open and m.beats.menu.title_l.text.contains(str(dg.job["scam"]["explain"])), "it says why, then asks for a habit")
			if slip:
				for i in 3:
					if m.beats.menu.is_open and m.beats.menu.options[i] != dg.job["scam"]["habit"]:
						await _pick(i)
				ok(_status() == "accepted" and await _press("beat:gig:phone") and m.beats.menu.options.size() == 3, "a bad habit gets a line and another try")
			ok(await _pick_text([dg.job["scam"]["habit"]]), "teach the habit")
		"delivery":
			var t0 := float(dg.data()["t"])
			await _frames(30)
			ok(float(dg.data()["t"]) > t0 + 0.3, "the bonus clock runs")
			if slip:
				dg.data()["t"] = float(dg.job["par"]) * 3.0
			await _go(dg.target())
			ok(await _press("beat:gig:drop") and _status() == "accepted", "first box handed over, one to go")
			await _go(dg.target())
			ok(await _press("beat:gig:drop"), "second box handed over")
		"lost":
			var spot: Dictionary = dg.job["place"]
			var looks := 0
			var clues0: int = dg.clues().size()
			for pl in dg.cfg("lost")["places"]:
				if pl["id"] == spot["id"]:
					continue
				await _go(Vector3(pl["at"][0], 0, pl["at"][1]))
				if _focus() == "beat:gig:look:" + str(pl["id"]):
					looks += 1
				if slip and dg.clues().size() == clues0:
					await _press("beat:gig:look")
					ok(_status() == "accepted" and dg.clues().size() == clues0 + 1, "a wrong place gives one more clue")
			ok(looks == dg.cfg("lost")["places"].size() - 1, "every other place can be searched too (%d)" % looks)
			await _go(Vector3(spot["at"][0], 0, spot["at"][1]))
			ok(await _press("beat:gig:look:" + str(spot["id"])) and _status() == "accepted", "found it: %s" % spot["name"])
			await _go(dg.target())
			ok(await _press("beat:gig:return"), "bring it back")

# ------------------------------------------------------------------ the edges of a day
func _edges() -> void:
	await _sleep()
	m.clock.paused = true
	var kind := str(dg.data()["kind"])
	await _to_giver()
	await _press("beat:gig:")
	await _pick(0)
	if dg.tap.is_open:
		dg.tap.close()
	ok(_status() == "accepted", "edges: a gig accepted (%s)" % kind)
	m.clock.day += 1
	m.clock.minute = 90.0
	await _frames(5)
	ok(_status() == "accepted" and str(dg.data()["kind"]) == kind, "01:30 at night: the accepted gig is still on")
	var money: int = m.state.money
	m.save_game()
	m.clock.minute = 361.0
	await _frames(5)
	var next := str(dg.data()["kind"])
	ok(next != kind and _status() == "new" and m.state.money == money, "06:00: a new gig, and the old one costs nothing")
	m.load_game()
	await _frames(5)
	ok(_status() == "accepted" and str(dg.data()["kind"]) == kind, "loading last night's save brings the accepted gig back")
	m.clock.minute = 361.0
	await _frames(5)
	ok(str(dg.data()["kind"]) == next, "and the same new gig comes in the morning (%s)" % next)
	if m.interiors.current != "":
		m.interiors.exit_interior()

# ------------------------------------------------------------------ every place is real, reachable ground
func _places() -> void:
	m.clock.paused = true
	for id in dg.cfg("delivery")["drops"]:
		dg.data().merge({"kind": "delivery", "status": "accepted", "drops": []}, true)
		dg._make_job()
		dg.job["drops"] = [id]
		await _go(dg.target())
		ok(_focus() == "beat:gig:drop:0" and m.player.global_position.distance_to(dg.target()) < 1.2, "delivery door works: %s" % id)
	for k in ["machine", "message", "delivery", "lost"]:
		var rounds: int = dg.cfg("machine")["sites"].size() if k == "machine" else 1
		for i in rounds:
			dg.data().merge({"kind": k, "status": "new", "drops": []}, true)
			dg._make_job()
			if k == "machine":
				dg.job["site"] = dg.cfg("machine")["sites"][i]
			await _go(dg.target())
			ok(_focus() == "beat:gig:offer" and m.player.global_position.distance_to(dg.target()) < 1.2, "the %s giver can be reached (%d)" % [k, i])

## Put a chosen gig on the table (the five days above only slip on two of the kinds).
func _force(kind: String, status: String) -> void:
	dg.data().merge({"kind": kind, "status": status, "later": false, "misses": 0, "stage": 0, "t": 0.0, "drops": [], "searched": []}, true)
	dg._make_job()

## Every kind with a wrong try first: never a dead end, still paid, a smaller bonus. Then every cable there is.
func _slips() -> void:
	m.clock.paused = true
	m.clock.minute = 600.0
	for kind in dg.kinds():
		_force(kind, "accepted")
		var before: int = m.state.money
		await _play(kind, true)
		var paid: int = m.state.money - before
		var c: Dictionary = dg.cfg(kind)
		ok(_status() == "paid" and paid >= int(c["pay"]) and paid < int(c["pay"]) + int(c["bonus"]) and not m.player.frozen, "%s after a wrong try: paid $%d, not the full $%d" % [kind, paid, int(c["pay"]) + int(c["bonus"])])
		if m.interiors.current != "":
			m.interiors.exit_interior()
	for site in dg.cfg("machine")["sites"]:
		for loose in 6:
			_force("machine", "accepted")
			dg.job["site"] = site
			dg.job["loose"] = loose
			await _play("machine", false)
			ok(_status() == "paid" and int(dg.data()["misses"]) == 0, "%s, cable %d: the clues alone find it" % [site["id"], loose])

func _solid_at(p: Vector3) -> bool:
	var q := PhysicsPointQueryParameters3D.new()
	q.position = p
	q.collision_mask = 1
	return not m.get_world_3d().direct_space_state.intersect_point(q).is_empty()

## What a player sees fits the screen, nothing hides inside a wall, and the warm-box clock can be beaten.
func _fits() -> void:
	var view: Vector2 = m.get_viewport().get_visible_rect().size
	var c: Dictionary = dg.cfg("message")
	var worst := 0.0
	for scam in c["scams"]:
		for i in c["reals"].size():
			_force("message", "accepted")
			dg.job["scam"] = scam
			dg.job["messages"] = [scam, c["reals"][i], c["reals"][(i + 1) % c["reals"].size()]]
			dg._open_phone()
			await _frames(2)
			worst = maxf(worst, m.beats.menu.panel.get_global_rect().end.y)
			await _pick(3)
	ok(worst > 100.0 and worst <= view.y - 40.0, "the longest three messages fit the screen with room to spare (%d of %d)" % [worst, view.y])
	worst = 0.0
	for pl in dg.cfg("lost")["places"]:
		_force("lost", "accepted")
		dg.job["place"] = pl
		dg.data()["searched"] = ["x"]
		await _frames(3)
		worst = maxf(worst, dg.card.get_global_rect().end.y)
		var it: Array = pl["item"]
		ok(not _solid_at(Vector3(it[0], it[1], it[2])), "the lost thing lies in the open at %s" % pl["name"])
	ok(worst > 100.0 and worst < view.y * 0.6, "the longest card stays in its corner (%d of %d)" % [worst, view.y])
	for k in ["message", "lost"]:
		var st: Array = dg.cfg(k)["stand"]
		ok(not _solid_at(Vector3(st[0], 1.0, st[1])), "the %s giver doesn't stand in a wall" % k)
	for site in dg.cfg("machine")["sites"]:
		for x in [-0.6, 0.0, 0.6]:
			ok(not _solid_at(Vector3(site["panel_at"][0] + x, 1.2, site["panel_at"][1])), "the %s panel is not in a wall (%.1f)" % [site["id"], x])
	var ids: Array = dg.cfg("delivery")["drops"].keys()
	var late := PackedStringArray()
	var pars: Array = []
	for i in ids.size():
		for j in range(i + 1, ids.size()):
			_force("delivery", "accepted")
			dg.job["drops"] = [ids[i], ids[j]]
			var a: Vector3 = dg._giver_pos()
			var b: Vector3 = dg._drop_pos(0)
			var e: Vector3 = dg._drop_pos(1)
			var par: float = dg.par_seconds()
			var secs := minf(_route_m(a, b) + _route_m(b, e), _route_m(a, e) + _route_m(e, b)) / LivingTownRoutine.SKATE_AVG_SPEED_MPS
			pars.append(int(par))
			if secs > par:
				late.append("%s+%s %d s of %d" % [ids[i], ids[j], secs, par])
	pars.sort()
	ok(late.is_empty(), "the warm-box clock (%d to %d s) can be beaten on the sidewalks %s" % [pars[0], pars[-1], ", ".join(late)])

func _route_m(a: Vector3, b: Vector3) -> float:
	var len_m := 0.0
	var at := a
	for s in m.traffic.ped.route(a, b):
		len_m += Vector2(s["p"].x - at.x, s["p"].z - at.z).length()
		at = s["p"]
	return len_m + Vector2(b.x - at.x, b.z - at.z).length()

## The choice on its own: sixty days, twenty saves.
func _many_days() -> void:
	var repeats := 0
	var bad_first := 0
	var same := true
	for s in 20:
		var prev := ""
		var first := {}
		for day in 60:
			var k: String = dg.pick_kind(s * 977 + 5, day, prev, true)
			same = same and k == dg.pick_kind(s * 977 + 5, day, prev, true)
			if k == prev:
				repeats += 1
			if day < 5:
				first[k] = true
			prev = k
		if first.size() != 5:
			bad_first += 1
	ok(repeats == 0 and same, "20 saves x 60 days: never the same kind twice running, always the same choice")
	ok(bad_first == 0, "every save meets all five kinds in its first five days")
	var tillless := true
	for day in 60:
		tillless = tillless and dg.pick_kind(5, day, "lost", false) != "till"
	ok(tillless, "Mara's daily till waits until her first till job is done")
	var pays := true
	for k in dg.kinds():
		pays = pays and int(dg.cfg(k)["pay"]) >= 12 and int(dg.cfg(k)["pay"]) + int(dg.cfg(k)["bonus"]) <= 30
	ok(pays, "every kind pays $12 to $30")

# ------------------------------------------------------------------ guard: the story days
func _nothing(when: String) -> void:
	await _frames(30)
	ok(not dg.on() and not m.state.flags.has("daily_gigs") and dg.get_child_count() == 0 and dg.focus(m.player.global_position).is_empty(), when + ": no gigs, nothing saved, nothing built")

func _guard() -> void:
	ok(m.day_one.active(), "FIRST DAY is on")
	await _nothing("FIRST DAY")
	m.state.flags["day1_done"] = true
	m.day_two.begin()
	ok(m.day_two.active(), "DAY TWO is on")
	await _nothing("DAY TWO")
	m.free_loop.data().merge({"on": true, "done": true}, true)
	await _nothing("DAY TWO, even with a finished loop in the save")
	m.state.flags["loop"] = {"on": true, "step": 0}
	m.state.flags["day2_done"] = true
	m.state.flags["story_day"] = 3
	m.clock.day = 4
	m.clock.minute = 600.0
	ok(m.free_loop.active(), "free time: the first loop is on")
	await _nothing("the first loop")
	m.free_loop.data().merge({"done": true}, true)
	await _frames(10)
	ok(dg.on() and _status() == "new", "loop done: the first gig arrives by itself (%s)" % str(dg.data().get("kind", "")))
	ok(str(dg.data()["kind"]) != "till", "not the till while Mara's first till job is still open")
