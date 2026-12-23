extends SceneTree
## Fry Guard (arcade cabinet #2) check: the pure sim, every rule on a hand-made situation, the balance with three
## small bots over 40 seeds, and the real modal in the real main.tscn (Parry Pulse too: the host serves both).
##   godot --headless --fixed-fps 60 --path godot_slice -s res://tools/fry_guard_check.gd
const ID := "fry_guard"
const DIR := "res://arcade/approved/fry_guard"
const SEEDS := 40
const REACT_TICKS := 18        # 0.3 s
const WRONG_WAY := 0.15        # how often the human-ish bot turns to the wrong side

var main: Node
var session := ArcadeSession.new(ArcadeHost.ROOT, ArcadeHost.INDEX)
var passes := 0
var fails: Array = []
var got_closed: Array = []

func ok(cond: bool, label: String) -> void:
	if cond:
		passes += 1
		print("FRY_OK   ", label)
	else:
		fails.append(label)
		print("FRY_FAIL ", label)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	if session.make_sim(ID) == null:
		ok(false, "cabinet %s is approved and loads (ids %s)" % [ID, session.ids()])
	else:
		_pure()
		_rules()
		_balance()
	if not "--sim" in OS.get_cmdline_user_args():      # -- --sim: only the parts without the town (seconds)
		await _in_game()
	if fails.is_empty():
		print("FRY_GUARD_CHECK PASS %d/%d" % [passes, passes])
	else:
		print("FRY_GUARD_CHECK %d/%d FAIL" % [passes, passes + fails.size()])
	quit(0 if fails.is_empty() else 1)

# ------------------------------------------------------------------ 1. pure and repeatable
func _new(s: int):
	var sim = session.make_sim(ID)
	sim.reset(s, session.default_tuning(ID))
	return sim

func _scripted_hash(s: int) -> String:
	var sim = _new(s)
	var r := RandomNumberGenerator.new()
	r.seed = 99                    # the same presses for every seed
	for i in 1500:
		sim.step({"left": r.randf() < 0.05, "right": r.randf() < 0.05, "stomp": r.randf() < 0.05})
	return sim.state_hash()

func _pure() -> void:
	ok(_scripted_hash(7) == _scripted_hash(7), "same seed and inputs: same state_hash")
	ok(_scripted_hash(7) != _scripted_hash(8), "another seed: another state_hash")
	var src := FileAccess.get_file_as_string(DIR + "/sim.gd")
	var re := RegEx.create_from_string("\\bNode\\b|\\bTime\\.|\\bOS\\.|\\bEngine\\.|FileAccess|DirAccess|\\b(pre)?load\\(|HTTP|Socket|TCP|UDP")
	var hit := re.search(src)
	ok(src != "" and hit == null, "sim.gd is pure logic (%s)" % ("clean" if hit == null else hit.get_string()))
	var sim = session.make_sim(ID)
	var d: Dictionary = sim.defaults()
	var tn := session.default_tuning(ID)
	ok(not tn.is_empty() and ArcadeSim.canon(_floats(d)) == ArcadeSim.canon(_floats(tn)), "tuning.json and the sim's defaults say the same")

func _floats(d: Dictionary) -> Dictionary:
	var o := {}
	for k in d:
		o[k] = d[k].map(func(x): return float(x)) if d[k] is Array else (float(d[k]) if d[k] is int else d[k])
	return o

# ------------------------------------------------------------------ 2. the rules
## An empty pier: nothing lands by itself, Jules looks right.
func _empty(at_s := 0.0):
	var sim = _new(1)
	sim.spawn_t = 9999.0
	sim.pigeon_t = 9999.0
	sim.tick = int(at_s * 60.0)
	sim.step({})
	return sim

func _press(sim, what: String) -> Array:
	sim.events()
	sim.step({what: true})
	sim.step({})
	return sim.events()

func _wait(sim, s: float) -> Array:
	sim.events()
	for i in int(round(s * 60.0)):
		sim.step({})
	return sim.events()

func _types(evs: Array) -> Array:
	return evs.map(func(e): return e["type"])

func _rules() -> void:
	var sim = _empty()
	var seen = sim.add_gull(1, 5, "gull")
	var behind = sim.add_gull(-1, 5, "gull")
	_wait(sim, 3.5)
	ok(int(seen["dist"]) == 5 and int(behind["dist"]) < 5, "looked at: frozen; behind the back: hops (%d / %d)" % [seen["dist"], behind["dist"]])

	sim = _empty()
	_press(sim, "left")
	var l1 = sim.observe()["look"]
	_wait(sim, 1.0)
	var l2 = sim.observe()["look"]
	_press(sim, "right")
	ok(l1 == -1 and l2 == -1 and sim.observe()["look"] == 1, "one press turns, and you stay turned")

	sim = _empty()
	sim.add_gull(1, 1, "gull")
	_press(sim, "stomp")
	var p1: int = sim.score()
	sim = _empty()
	sim.add_gull(1, 2, "gull")
	_press(sim, "stomp")
	ok(p1 == 50 and sim.score() == 20 and sim.gulls.is_empty(), "stomp: 50 points one hop away, 20 points two hops away")

	sim = _empty()
	sim.add_gull(1, 2, "gull")
	var near = sim.add_gull(1, 1, "gull")
	_press(sim, "stomp")
	ok(sim.gulls.size() == 1 and int(sim.gulls[0]["dist"]) == 2 and not near in sim.gulls, "stomp shoos the nearest one only")

	sim = _empty()
	sim.add_gull(1, 3, "gull")
	var b1 = sim.add_gull(-1, 5, "gull")
	var b2 = sim.add_gull(-1, 3, "gull")
	var evs := _press(sim, "stomp")
	ok(sim.gulls.size() == 3 and sim.score() == 0 and int(b1["dist"]) == 4 and int(b2["dist"]) == 2 and "miss" in _types(evs), "stomp at nothing (three hops is too far): every gull behind the back hops at once")

	var pts := []
	for st in [4, 5, 11, 12]:
		sim = _empty()
		sim.streak = st
		sim.add_gull(1, 1, "gull")
		_press(sim, "stomp")
		pts.append(sim.score())
	ok(pts == [50, 100, 100, 150], "streak: x1, x2 after 5 shoos, x3 after 12 (%s)" % [pts])

	sim = _empty()
	sim.streak = 7
	sim.add_gull(-1, 1, "gull")
	evs = _wait(sim, 3.0)
	ok(sim.fries == 4 and sim.streak == 0 and sim.gulls.is_empty() and "fry" in _types(evs), "a gull that arrives takes one fry and leaves, the streak is gone")

	sim = _empty()
	sim.fries = 1
	sim.add_gull(-1, 1, "gull")
	evs = _wait(sim, 3.0)
	ok(sim.is_done() and sim.fries == 0 and sim.observe()["ended"] == "fries" and "out_of_fries" in _types(evs), "no fries left ends the run")

	sim = _empty(74.5)
	sim.fries = 3
	sim.points = 40
	evs = _wait(sim, 1.0)
	ok(sim.is_done() and absf(sim.t() - 75.0) < 0.02 and sim.score() == 340 and sim.observe()["ended"] == "bus" and "bus" in _types(evs), "the bus comes at 75 s, every fry left is worth 100 (%.2f s, %d)" % [sim.t(), sim.score()])

	var stages := []
	var harder := true
	for i in 5:
		sim = _empty(15.0 * i + 1.0)
		stages.append(sim.stage())
		if i > 0:
			harder = harder and float(sim.tuning["spawn_s"][i]) < float(sim.tuning["spawn_s"][i - 1]) and float(sim.tuning["hop_s"][i]) < float(sim.tuning["hop_s"][i - 1])
	ok(stages == [1, 2, 3, 4, 5] and harder, "five steps of 15 s, each with more gulls and faster hops")

	sim = _empty(31.0)
	var cap = sim.add_gull(1, 1, "captain")
	evs = _press(sim, "stomp")
	var pushed: bool = cap in sim.gulls and int(cap["dist"]) == 3 and "captain_back" in _types(evs)
	cap["dist"] = 2
	_wait(sim, 0.5)
	_press(sim, "stomp")
	ok(pushed and sim.gulls.is_empty(), "the Captain: the first stomp pushes him back two hops, the second shoos him")

	sim = _empty(46.0)
	sim.points = 100
	sim.start_pigeon(1)
	var x0: float = absf(sim.pigeon["x"])
	_wait(sim, 1.0)
	var walks: bool = absf(sim.pigeon["x"]) < x0
	while absf(sim.pigeon["x"]) > 1.5:
		sim.step({})
	evs = _press(sim, "stomp")
	var lost: int = sim.score()
	_wait(sim, 20.0)
	ok(walks and lost == 70 and "pigeon_hit" in _types(evs) and sim.fries == 5 and sim.pigeon.is_empty(), "the pigeon walks while you look, costs 30 if you stomp at him, takes nothing and goes home")

	# who lands, when and where: whole runs with nobody at the buttons (fries refilled, so they last)
	var min_start := 99
	var cap_at := 999.0
	var pig_at := 999.0
	var takes := []
	var gap := 99.0
	for s in SEEDS:
		sim = _new(s)
		var last := -99.0
		while not sim.is_done():
			sim.fries = 5
			sim.step({"left": sim.tick % 90 == 40, "right": sim.tick % 90 == 85})
			for e in sim.events():
				match e["type"]:
					"land":
						min_start = mini(min_start, int(e["dist"]))
						if e["kind"] == "captain":
							cap_at = minf(cap_at, sim.t())
					"pigeon":
						pig_at = minf(pig_at, sim.t())
					"near":
						gap = minf(gap, sim.t() - last)
						last = sim.t()
	ok(min_start >= 5, "fair: a new gull starts at least five hops away (%d)" % min_start)
	ok(gap >= 0.75, "fair: two gulls never step up to the tray within 0.75 s of each other (%.2f s)" % gap)
	sim = _new(3)
	for i in 1800:
		sim.step({})
		sim.fries = 5
	ok(sim.stats["fries_lost"] >= 5, "staring at one side is no way out: they keep coming behind the back (%d fries in 30 s)" % sim.stats["fries_lost"])
	ok(cap_at >= 30.0 and cap_at < 75.0 and pig_at >= 45.0 and pig_at < 75.0, "the Captain from step 3, the pigeon from step 4 (first at %.1f s / %.1f s)" % [cap_at, pig_at])

	sim = _empty()
	var early: String = sim.tier()
	var tiers := []
	for k in [1.0, 0.75, 0.5, 0.25, 0.1]:
		sim = _empty(74.99)
		sim.fries = 0
		sim.points = int(ceil(float(sim.tuning["par"]) * k))
		sim.ended = "bus"
		tiers.append(sim.tier())
	sim.points = 999999
	sim.ended = "fries"
	ok(early == "-" and tiers == ["S", "A", "B", "C", "D"] and sim.tier() == "C", "tier from the score against par; out of fries caps at C (%s)" % [tiers])

# ------------------------------------------------------------------ 3. the balance
func _side_of_danger(o: Dictionary) -> int:
	var best := 999.0
	var side := 0
	for g in o["gulls"]:
		var eta := float(g["hop_in"]) + (int(g["dist"]) - 1) * float(o["hop_s"])
		if eta < best:
			best = eta
			side = int(g["side"])
	return side

func _toward(side: int, look: int) -> String:
	return "" if side == 0 or side == look else ("left" if side < 0 else "right")

## The perfect bot: lets them come to one hop (50 points) behind its back, then turns and stomps.
func _think_perfect(o: Dictionary) -> String:
	var look := int(o["look"])
	var next := {-1: false, 1: false}
	for g in o["gulls"]:
		if int(g["dist"]) == 1:
			next[int(g["side"])] = true
	if next[look]:
		return "stomp" if float(o["stomp_cd"]) <= 0.0 else ""
	return _toward(-look if next[-look] else -_side_of_danger(o), look)

## A careful player: watches the side with the nearest danger, stomps as soon as something is in reach.
func _think(o: Dictionary) -> String:
	var look := int(o["look"])
	var near := 99
	for g in o["gulls"]:
		if int(g["side"]) == look:
			near = mini(near, int(g["dist"]))
	var pg: Dictionary = o["pigeon"]
	var pigeon_first: bool = not pg.is_empty() and not pg["cross"] and int(pg["side"]) == look and int(pg["dist"]) < near
	if near <= 2 and not pigeon_first:
		return "stomp" if float(o["stomp_cd"]) <= 0.0 else ""
	return _toward(_side_of_danger(o), look)

func _play(bot: String, s: int) -> Dictionary:
	var sim = _new(s)
	var r := RandomNumberGenerator.new()
	r.seed = 1000 + s
	var past: Array = []
	var rest := 0
	var down := false
	while not sim.is_done():
		var act := ""
		if not down:
			match bot:
				"perfect":
					act = _think_perfect(sim.observe())
				"human":
					past.append(sim.observe())
					if past.size() > REACT_TICKS:
						past.pop_front()
						if rest <= 0:
							act = _think(past[0])
							if r.randf() < WRONG_WAY:
								act = _toward(-_side_of_danger(past[0]), sim.look)
							rest = REACT_TICKS + 2          # look again at what that did
				"random":
					if rest <= 0:
						act = ["left", "right", "stomp"][r.randi() % 3]
						rest = 15
		rest -= 1
		down = act != ""
		sim.step({act: true} if down else {})
	return sim.result()

func _balance() -> void:
	var fries := {}
	var score := {}
	var kept3 := 0
	var early := 0
	for bot in ["perfect", "human", "random"]:
		fries[bot] = 0.0
		score[bot] = 0.0
		var tiers := {}
		var lo := 999999
		var hi := 0
		var secs := 0.0
		for s in SEEDS:
			var r := _play(bot, s + 1)
			fries[bot] += float(r["fries"]) / SEEDS
			score[bot] += float(r["score"]) / SEEDS
			lo = mini(lo, int(r["score"]))
			hi = maxi(hi, int(r["score"]))
			secs += float(r["seconds"]) / SEEDS
			tiers[r["tier"]] = int(tiers.get(r["tier"], 0)) + 1
			if bot == "perfect" and int(r["fries"]) >= 3:
				kept3 += 1
			if bot == "random" and int(r["fries"]) == 0 and float(r["seconds"]) < 45.0:
				early += 1
		print("FRY_NOTE %s: fries %.2f, score %.0f (%d-%d), %.1f s, tiers %s" % [bot, fries[bot], score[bot], lo, hi, secs, tiers])
	ok(kept3 >= int(ceil(SEEDS * 0.9)), "the perfect bot keeps 3 fries or more in %d of %d runs (90 %% needed)" % [kept3, SEEDS])
	ok(fries["perfect"] > fries["human"] + 0.5 and fries["human"] > fries["random"] + 0.5 and score["perfect"] > score["human"] and score["human"] > score["random"], "the bot with 0.3 s of reaction ends between the two others (fries and score)")
	ok(early > SEEDS / 2, "random buttons lose all fries before 45 s in %d of %d runs" % [early, SEEDS])

# ------------------------------------------------------------------ 4. the real game
func _tap(action: String) -> void:
	Input.action_press(action)
	await _frames(3)
	Input.action_release(action)
	await _frames(2)

func _in_game() -> void:
	GameState.save_path = "user://fry_guard_check_save.json"
	GameState.delete_save()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await _frames(10)
	main.player.stand_up(Vector3(14, 0.1, 8))          # a new game starts seated; this is the street by Cafe Row
	main.player.frozen = false
	await _frames(20)
	await _can_move("before the first game (so the two checks below mean something)")
	var h: ArcadeHost = main.arcade()
	if h.has_signal("closed"):
		h.connect("closed", func(cab, res): got_closed.append([cab, res]))
	ok(h.has_signal("closed") and h.has_method("hi"), "the host has `closed` and `hi`")

	# Parry Pulse exactly as before
	ok(h.open_modal("parry_pulse", 7) and h.is_open, "Parry Pulse opens")
	ok(str(h.view.get("prompts")).contains("PARRY") and str(h.view.get("prompts")).contains("ATTACK"), "Parry Pulse keeps its help line")
	await _frames(3)
	var got := []
	for pair in [["dive_parry", "parry"], ["dive_dodge", "dodge"], ["dive_attack", "attack"]]:
		Input.action_press(pair[0])
		await _frames(3)
		if h.session.sim.prev[pair[1]]:
			got.append(pair[1])
		Input.action_release(pair[0])
		await _frames(3)
	ok(got == ["parry", "dodge", "attack"], "Parry Pulse gets its three inputs (%s)" % [got])
	ok(_touch_ids(h) == ["a_parry", "a_dodge", "a_attack", "a_exit"], "Parry Pulse keeps its touch buttons")
	await _tap("ui_cancel")
	ok(not h.is_open and not main.player.frozen, "Esc leaves Parry Pulse")

	# Fry Guard: a round to the end
	var opened: bool = h.open_modal(ID, 7)
	ok(opened and h.is_open and main.player.frozen and h.view != null and h.session.cabinet == ID, "Fry Guard opens, Jules stands still")
	if not opened:
		return
	ok(str(h.view.get("prompts")).contains("STOMP") and not str(h.view.get("prompts")).contains("PARRY"), "Fry Guard shows its own help line: %s" % h.view.get("prompts"))
	var ids := _touch_ids(h)
	ok(ids.has("a_left") and ids.has("a_right") and ids.has("a_stomp") and ids.has("a_exit") and not ids.has("a_parry"), "touch: LEFT, RIGHT, STOMP and Exit (%s)" % [ids])
	await _frames(3)
	await _tap("move_left")
	var left: int = h.session.sim.look
	await _tap("cam_right")
	ok(left == -1 and h.session.sim.look == 1, "move_left and cam_right turn the player")
	h.session.sim.gulls.clear()
	h.session.sim.add_gull(1, 1, "gull")
	await _tap("dive_attack")
	var s1: int = h.session.sim.score()
	h.session.sim.add_gull(1, 1, "gull")
	await _frames(20)
	await _tap("jump")
	ok(s1 == 50 and h.session.sim.score() == 100, "dive_attack and jump stomp")
	var drawn := [0]
	h.view.draw.connect(func(): drawn[0] += 1)
	h.session.sim.add_gull(1, 2, "captain")            # everybody in the picture once (a drawing mistake is a SCRIPT ERROR)
	h.session.sim.start_pigeon(1)
	await _frames(20)
	ok(drawn[0] > 5, "the picture is drawn, Captain and pigeon too (%d times)" % drawn[0])
	var n := 0
	while h.session.active and n < 5400:
		await physics_frame
		n += 1
	ok(h.session.sim.is_done() and not h.session.active and h.is_open, "the round ends and the result stays up (%d frames)" % n)
	var best := int(h.call("hi", main.state, ID)) if h.has_method("hi") else -1
	ok(best >= 100 and best == h.session.sim.score(), "the high score is stored (%d)" % best)
	await _tap("interact")
	ok(h.is_open and got_closed.size() == 1, "a button in the first moment does not close the result")
	await _frames(45)
	ok(h.hint.text.contains("step back from the machine"), "the way out reads: %s" % h.hint.text)
	await _tap("interact")
	ok(not h.is_open and got_closed.size() == 2 and got_closed.back()[0] == ID and int(got_closed.back()[1].get("score", -1)) == best, "[E] steps back, `closed` is sent once with the result")
	await _can_move("after a round")

	# walking away in the middle, and a second round starts clean
	ok(h.open_modal(ID, 8) and h.session.sim.tick == 0, "a second round starts fresh")
	await _frames(60)
	await _tap("ui_cancel")
	ok(not h.is_open and got_closed.size() == 3 and got_closed.back()[0] == ID and got_closed.back()[1].get("done", true) == false and int(h.call("hi", main.state, ID)) == best, "walking away in the middle works, `closed` is sent, the high score stays")
	await _can_move("after walking away")

func _touch_ids(h: ArcadeHost) -> Array:
	var tc := TouchControls.instance
	if tc == null or not h.is_open:
		return []
	var was := tc.context
	tc.context = "arcade"
	tc._layout()
	var out: Array = tc.buttons.map(func(b): return b["id"]).filter(func(x): return str(x).begins_with("a_"))
	tc.context = was
	tc._layout()
	return out

func _can_move(when: String) -> void:
	var p0: Vector3 = main.player.global_position
	var moved := 0.0
	for a in ["move_forward", "move_back", "move_left", "move_right"]:     # one of them is not a wall
		Input.action_press(a)
		await _frames(90)                              # the turn on the spot comes first (0.55 s)
		Input.action_release(a)
		moved = maxf(moved, Vector2(main.player.global_position.x - p0.x, main.player.global_position.z - p0.z).length())
	ok(not main.player.frozen and moved > 0.3, "Jules can walk %s (%.2f m)" % [when, moved])
