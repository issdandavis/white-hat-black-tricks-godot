class_name DailyGigs
extends Node
## Dec 22: one paid gig every day, so a day in Harbor End always has something worth getting up for.
##   morning: a phone message (toast) + a card with a way line + a dot on the map -> the giver asks, yes or no ->
##   do the job -> paid once. Five kinds: Mara's till (TillTap), a loose cable found from the panel's clues,
##   "is this message real?", two boxes across town against a friendly clock, a lost thing found by description.
## When it runs: once the first free loop (free_loop.gd) is done, or with the start flag `-- --gigs`. Never during
## FIRST DAY / DAY TWO, never in scripted / bridge runs. Until then nothing is built and nothing is saved.
## The day's kind is drawn from the save's own seed: a shuffled bag of all kinds, never the same one twice running.
## A slip costs $2 of the bonus, never the pay, and never ends a gig. A gig day turns over at 06:00, not midnight.
## State lives in GameState.flags.daily_gigs (saves with the game). All words and numbers: data/daily_gigs.json.
## Everything is fictional: the "machines" and "messages" are props with menus.

const KEY := "daily_gigs"
const DATA := "res://data/daily_gigs.json"
const TURN_MIN := 360.0          # 06:00: yesterday's gig ends, today's can arrive
const POST_UNTIL := 1200.0       # 20:00: too late to start one, the next comes in the morning
const SLIP_COST := 2
const CLUES_AT_START := 2
const SKATE_MPS := 5.0           # an easy cruise, for the delivery's warm-box clock
const ROWS := ["Top", "Middle", "Bottom"]
const GOLD := WorldBuilder.NEON_GOLD

var main: Node
var state: GameState
var tap: TillTap                 # our own till, so the loop's one-off till job keeps its own
var job: Dictionary = {}         # today's puzzle, rebuilt from (seed, day, kind); never saved
var card: PanelContainer
var l_title: Label
var l_goal: Label
var l_way: Label
var log_events: Array = []
var _d: Dictionary = {}          # data/daily_gigs.json
var _props: Node3D
var _givers: Array[PersonModel] = []
var _marks: Array[MeshInstance3D] = []
var _dot: ColorRect
var _menu := ""
var _wrongs_seen := 0            # wrong taps already counted in the till's log
var _t := 0.0

func setup(m: Node) -> DailyGigs:
	main = m
	state = m.state
	name = "DailyGigs"
	var d = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	if typeof(d) == TYPE_DICTIONARY:
		_d = d
	return self

# ------------------------------------------------------------------ state
func data() -> Dictionary:
	return state.flags.get(KEY, {})

func cfg(kind: String) -> Dictionary:
	return _d["gigs"][kind]

func kinds() -> Array:
	return _d["gigs"].keys()

func ui(k: String, v := {}) -> String:
	return str(_d["ui"][k]).format(v)

func on() -> bool:
	if _d.is_empty() or ((main.automation_on() or main.agent_bridge_on()) and not "--gigs" in OS.get_cmdline_user_args()):
		return false
	return bool(main.free_loop.data().get("done", false)) and not main.day_one.active() and not main.day_two.active()

func live() -> bool:
	return str(data().get("status", "")) in ["new", "accepted"]

func accepted() -> bool:
	return str(data().get("status", "")) == "accepted"

func kind() -> String:
	return str(data().get("kind", ""))

func gig_day() -> int:
	return int(main.clock.day) - (1 if main.clock.minute < TURN_MIN else 0)

## -- --gigs: a free morning with the first loop behind Jules (Day 3, 08:00).
func start_gigs() -> void:
	main.free_loop.start_loop()
	main.free_loop.data().merge({"step": FreeLoop.STEPS.size(), "done": true, "gig": "paid", "till_done": true}, true)
	Inventory.add(state, "laptop")
	state.flags["fatigue"] = false
	Needs.set_need(state, "energy", 100.0)
	main.clock.minute = 480.0
	main.clock.apply()
	Needs.sync(state, main.clock)
	main.place_npcs()
	main.clear_toasts()

## The seed comes from what the save already holds, so an older save picks the same gigs every time it's loaded.
func _begin() -> void:
	var s := ""
	for e in state.flags.get("money_log", []):
		s += "%s%d|" % [e["label"], int(e["amount"])]
	state.flags[KEY] = {"seed": s.hash() % 1000003, "from": -1, "day": -1, "kind": "", "status": "", "done": 0}

## Which kind comes on day n (counted from the first gig)? Bags of every kind, shuffled; the last one is skipped.
func pick_kind(save_seed: int, n: int, last: String, till_ok: bool) -> String:
	var bag := kinds()
	var size := bag.size()
	var rng := RandomNumberGenerator.new()
	rng.seed = save_seed * 7919 + (n / size) * 104729 + 17
	_shuffle(bag, rng)
	for i in size:
		var k := str(bag[(n + i) % size])
		if k != last and (k != "till" or till_ok):
			return k
	return str(bag[0])

func _shuffle(a: Array, rng: RandomNumberGenerator) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = a[i]; a[i] = a[j]; a[j] = tmp

func _post() -> void:
	var d := data()
	var today := gig_day()
	if int(d["day"]) < 0:
		d["from"] = today
	var k := pick_kind(int(d["seed"]), maxi(0, today - int(d["from"])), kind(), bool(main.free_loop.data().get("till_done", false)))
	d.merge({"day": today, "kind": k, "status": "new", "later": false, "misses": 0, "stage": 0, "t": 0.0, "drops": [], "searched": []}, true)
	_make_job()
	log_events.append(["post", today, k])
	main._notice_chime.play()
	main.toast(ui("message", {"giver": giver_name(), "text": job["text"], "pay": int(cfg(k)["pay"])}))

## Today's puzzle: a pure function of the save's seed, the day and the kind.
func _make_job() -> void:
	var d := data()
	var c := cfg(kind())
	var rng := RandomNumberGenerator.new()
	rng.seed = int(d["seed"]) * 7919 + int(d["day"]) * 104729 + kinds().find(kind()) * 31
	job = {"day": int(d["day"]), "kind": kind()}
	var texts: Array = c.get("texts", [])
	match kind():
		"till":
			job["seed"] = 50000 + rng.randi_range(0, 9999)      # far from the loop's own till rolls (seeded by the day)
		"machine":
			job["site"] = _any(c["sites"], rng)
			texts = job["site"]["texts"]
			var cols: Array = c["colours"].keys()
			_shuffle(cols, rng)
			job["colours"] = cols                    # one per cable: row * 2 + (0 fat, 1 thin)
			job["loose"] = rng.randi_range(0, 5)
		"message":
			job["scam"] = _any(c["scams"], rng)
			var reals: Array = c["reals"].duplicate()
			_shuffle(reals, rng)
			job["messages"] = reals.slice(0, 2)
			job["scam_at"] = rng.randi_range(0, 2)
			job["messages"].insert(job["scam_at"], job["scam"])
			var bad: Array = c["bad_habits"].duplicate()
			_shuffle(bad, rng)
			job["habits"] = [{"text": job["scam"]["habit"], "ok": true}, bad[0], bad[1]]
			_shuffle(job["habits"], rng)
		"delivery":
			var ids: Array = c["drops"].keys()
			_shuffle(ids, rng)
			job["drops"] = ids.slice(0, 2)
			job["par"] = par_seconds()
		"lost":
			job["place"] = _any(c["places"], rng)
			job["item"] = _any(c["items"], rng)
	job["text"] = str(_any(texts, rng)).format(_words())
	_refresh()

func _any(a: Array, rng: RandomNumberGenerator) -> Variant:
	return a[rng.randi_range(0, a.size() - 1)]

## What the {curly} words in the data stand for today.
func _words() -> Dictionary:
	var w := {}
	if job.has("site"):
		w = {"place": job["site"]["place"]}
	if job.has("item"):
		w = {"item": job["item"][0], "thing": job["item"][1], "clues": " ".join(clues())}
	if job.has("drops"):
		var left := PackedStringArray()
		for i in _drops_left():
			left.append(str(cfg("delivery")["drops"][job["drops"][i]]["name"]))
		w = {"left": " and ".join(left)}
	return w

func _line(k: String) -> String:
	return str(cfg(kind())[k]).format(_words())

## The giver of this gig; the machine's giver depends on whose machine it is.
func _who() -> Dictionary:
	return job["site"] if kind() == "machine" else cfg(kind())

func giver_name() -> String:
	return str(_who()["giver"]).get_slice(" (", 0)

# ------------------------------------------------------------------ places
func _at(xz: Array) -> Vector3:
	return Vector3(float(xz[0]), TownData.ground_y(float(xz[0]), float(xz[1])), float(xz[1]))

func _giver_pos() -> Vector3:
	return _at(_who()["at"])

func _drop_pos(i: int) -> Vector3:
	return _at(TownData.SPOTS[job["drops"][i]])

func _drops_left() -> Array:
	var out: Array = []
	for i in job["drops"].size():
		if not str(i) in data()["drops"]:
			out.append(i)
	return out

func clues() -> Array:
	return job["place"]["clues"].slice(0, CLUES_AT_START + data()["searched"].size())

func _in_cafe() -> bool:
	return main.interiors.current == "cafe_row_coffee" and main.interiors.node != null

## Everything [E] can do for this gig right now: [key, where Jules stands, reach, hint, does the way line lead there].
func prompts() -> Array:
	if not live():
		return []
	var k := kind()
	if k == "till":
		return [["gig:till", Interiors.BASE + main.interiors.node.counter_front, 1.6, ui("hint_till"), true]] if _in_cafe() else []
	if not accepted():
		return [["gig:offer", _giver_pos(), 1.6, ui("hint_offer"), true]]
	var out: Array = []
	match k:
		"machine":
			out.append(["gig:panel", _giver_pos(), 1.6, ui("hint_panel"), true])
		"message":
			out.append(["gig:phone", _giver_pos(), 1.6, ui("hint_phone"), true])
		"delivery":
			for i in _drops_left():
				out.append(["gig:drop:%d" % i, _drop_pos(i), 2.2, str(cfg(k)["hint"]).format(cfg(k)["drops"][job["drops"][i]]), true])
		"lost":
			if int(data()["stage"]) > 0:
				out.append(["gig:return", _giver_pos(), 1.7, _line("hint_return"), true])
			else:
				out.append(["gig:clues", _giver_pos(), 1.7, _line("hint_clues"), false])
				for pl in cfg(k)["places"]:
					if not pl["id"] in data()["searched"]:
						out.append(["gig:look:" + str(pl["id"]), _at(pl["at"]), 1.4, str(cfg(k)["hint_look"]).format(pl), false])
	return out

## Where the way line points: the nearest thing to do, by way of the right door. [] when the clues are the way.
func _way() -> Array:
	var p: Vector3 = main.player.global_position
	var it: Interiors = main.interiors
	if kind() == "till" and not _in_cafe() and not it.inside():
		return [Interiors.DOORS["cafe_row_coffee"]["door"]]
	var best: Array = []
	for pr in prompts():
		if pr[4] and (best.is_empty() or p.distance_to(pr[1]) < p.distance_to(best[0])):
			best = [pr[1]]
	if it.inside() and it.node and (best.is_empty() or best[0].distance_to(p) > 100.0) and (kind() != "lost" or not best.is_empty()):
		return [Interiors.BASE + it.node.exit_door]
	return best

func target() -> Vector3:
	var w := _way()
	return main.player.global_position if w.is_empty() else w[0]

# ------------------------------------------------------------------ per frame
func tick(delta: float) -> void:
	if not on():
		if _props:
			_props.visible = false
			card.visible = false
			_dot.visible = false
		return
	if not state.flags.has(KEY):
		_begin()
	if _props == null:
		_build()
	tap.tick(delta)
	if gig_day() != int(data()["day"]) and main.clock.minute >= TURN_MIN and main.clock.minute < POST_UNTIL and not _occupied():
		_post()
	elif live() and job.is_empty():
		_make_job()                    # a loaded save: the same puzzle again
	if accepted() and kind() == "delivery":
		data()["t"] = float(data()["t"]) + delta
	_tick_props(delta)
	_update_card()

## Not in the middle of something: a new gig waits for a quiet moment.
func _occupied() -> bool:
	return main.beats.busy() or tap.is_open or main.day_summary.is_open or main.terminal.is_open or main.dive.active != ""

func sync_after_load() -> void:
	_menu = ""
	job = {}
	if tap and tap.is_open:
		_wrongs_seen = _wrongs()       # taps made after the save don't follow Jules back
		tap.close()
	if _props:
		_clear_props()

# ------------------------------------------------------------------ focus / interact (via Beats)
func focus(p: Vector3) -> Array:
	if _props == null or not on() or (live() and job.is_empty()):
		return []
	if tap.is_open:
		return ["gig:busy", ""]
	var best: Array = []
	var best_d := INF
	for pr in prompts():
		var at: Vector3 = pr[1]
		var dist := Vector2(p.x - at.x, p.z - at.z).length()
		if dist < float(pr[2]) and dist < best_d and absf(p.y - at.y) < 2.0:
			best_d = dist
			best = [pr[0], pr[3]]
	return best

func interact(key: String) -> void:
	match key.get_slice(":", 1):
		"till":
			_ask("till", "MARA · " + _line("ask_again" if accepted() else "ask"), [_yes(), ui("order"), ui("not_now") if accepted() else ui("no")])
		"offer":
			_ask("offer", "%s · %s" % [giver_name(), str(_who()["ask"]).format(_words())], [_yes(), ui("no")])
		"panel":
			_open_panel()
		"phone":
			if int(data()["stage"]) > 0:
				_ask_habit()
			else:
				_open_phone()
		"drop":
			_drop(key.get_slice(":", 2))
		"look":
			_look(key.get_slice(":", 2))
		"clues":
			_speak(" ".join(clues()))
		"return":
			_pay()

func _yes() -> String:
	return "%s ($%d)" % [cfg(kind())["yes"], int(cfg(kind())["pay"])]

func _ask(which: String, title: String, opts: Array) -> void:
	_menu = which
	main.beats._ask("gig", title, opts)

func on_choice(i: int) -> void:
	var which := _menu
	_menu = ""
	match which:
		"till":
			if i == 0:
				_accept()
				_open_till()
			elif i == 1:
				main.free_loop._open_menu()
			elif not accepted():
				_later()
		"offer":
			if i == 0:
				_accept()
				_speak(_line("start"))
			else:
				_later()
		"panel":
			_try_cable(i)
		"phone":
			_try_message(i)
		"habit":
			_try_habit(i)

func _accept() -> void:
	data()["status"] = "accepted"
	data()["later"] = false
	log_events.append(["accept", kind(), snappedf(main.clock.minute, 0.1)])
	_refresh()

## No is a fine answer: the card goes away, the giver stays until the day is over.
func _later() -> void:
	data()["later"] = true
	_speak(str(_d["ui"]["no_lines"][int(data()["day"]) % 2]))

func _slip() -> void:
	data()["misses"] = int(data()["misses"]) + 1

## The giver talks: in person when they're standing there, else by phone.
func _speak(line: String) -> void:
	var here := true
	if _who().has("npc"):
		here = false
		for n in main.npcs + main.town_npcs:
			if n.npc_name == _who()["npc"] and n.visible and n.global_position.distance_to(main.player.global_position) < 9.0:
				here = true
				n.say_anim(2.5)
	main.say(giver_name() + ("" if here else ui("phone_tag")), line)

# ------------------------------------------------------------------ 1 · Mara's till
func _open_till() -> void:
	tap.seed_base = int(job["seed"])
	_wrongs_seen = _wrongs()
	main.player.frozen = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	tap.open()

func _wrongs() -> int:
	return tap.log_events.filter(func(e: Array) -> bool: return e[0] == "wrong").size()

func _till_closed() -> void:
	main.player.frozen = false
	if live():
		data()["misses"] = int(data()["misses"]) + _wrongs() - _wrongs_seen
	_wrongs_seen = _wrongs()

# ------------------------------------------------------------------ 2 · the loose cable
## Row and size of the loose cable are both on the panel: a dark lamp, a word on the screen, a sticker.
func _open_panel() -> void:
	var c := cfg("machine")
	var site: Dictionary = job["site"]
	var lamps := PackedStringArray()
	for r in 3:
		lamps.append("%s %s" % [ROWS[r].to_lower(), "OFF" if r == int(job["loose"]) / 2 else "on"])
	var opts: Array = []
	for i in 6:
		opts.append(str(c["option"]).format({"row": ROWS[i / 2], "size": "FAT" if i % 2 == 0 else "THIN", "colour": job["colours"][i]}))
	opts.append(c["leave"])
	_ask("panel", str(c["panel"]).format({"machine": site["machine"], "symptom": _symptom(), "lamps": ", ".join(lamps), "fat": site["fat"], "thin": site["thin"]}), opts)

func _symptom() -> String:
	return str(job["site"]["fat" if int(job["loose"]) % 2 == 0 else "thin"]).to_upper()

func _try_cable(i: int) -> void:
	var loose := int(job["loose"])
	if i == loose:
		_pay()
	elif i < 6:
		_slip()
		main.say("JULES", str(cfg("machine")["wrong_size" if i / 2 == loose / 2 else "wrong_row"]))

# ------------------------------------------------------------------ 3 · is this message real?
func _open_phone() -> void:
	var opts: Array = []
	for msg in job["messages"]:
		opts.append("%s:\n\"%s\"" % [msg["from"], msg["text"]])
	opts.append(cfg("message")["leave"])
	_ask("phone", _line("title_pick"), opts)

func _try_message(i: int) -> void:
	if i == int(job["scam_at"]):
		data()["stage"] = 1
		_ask_habit()
	elif i < 3:
		_slip()
		main.say("JULES", str(job["messages"][i]["why"]))

## Being right is half of it: the other half is a habit she can use without Jules.
func _ask_habit() -> void:
	_ask("habit", str(cfg("message")["title_habit"]).format(job["scam"]), job["habits"].map(func(h: Dictionary) -> String: return h["text"]))

func _try_habit(i: int) -> void:
	var h: Dictionary = job["habits"][i]
	if h.has("ok"):
		_pay()
		main.toast(str(cfg("message")["habit_toast"]).format(job["scam"]))
	else:
		_slip()
		main.say("JULES", str(h["why"]))

# ------------------------------------------------------------------ 4 · two warm boxes
## How long the boxes stay warm: the shorter way round at an easy cruise, with room for corners and a wrong turn.
func par_seconds() -> float:
	var a := _giver_pos()
	var b := _drop_pos(0)
	var e := _drop_pos(1)
	return 25.0 + (b.distance_to(e) + minf(a.distance_to(b), a.distance_to(e))) * 1.35 / SKATE_MPS

func _drop(i: String) -> void:
	data()["drops"].append(i)
	main.amb.play("res://audio/ui_blip.wav")
	if _drops_left().is_empty():
		_pay()
	else:
		main.say(str(cfg("delivery")["note_from"]), str(cfg("delivery")["drops"][job["drops"][int(i)]]["line"]))
		_refresh()

# ------------------------------------------------------------------ 5 · lost on Cafe Row
func _look(id: String) -> void:
	if id == str(job["place"]["id"]):
		data()["stage"] = 1
		main.say("JULES", _line("found"))
		_refresh()
		return
	var had := clues().size()
	_slip()
	data()["searched"].append(id)
	for pl in cfg("lost")["places"]:
		if pl["id"] == id:
			main.say("JULES", str(pl["empty"]))
	if clues().size() > had:
		main.toast(str(cfg("lost")["more"]).format({"clue": clues()[-1]}))

# ------------------------------------------------------------------ paid
## What's left of the bonus: the delivery's depends on its clock, the others' on the slips.
func bonus() -> int:
	var full := int(cfg(kind())["bonus"])
	if kind() == "delivery":
		var t := float(data()["t"])
		return full if t <= float(job["par"]) else (full / 2 if t <= float(job["par"]) * 1.5 else 0)
	return maxi(0, full - SLIP_COST * int(data()["misses"]))

## The only place money comes from. The status flips in the same breath, so a save holds both or neither.
func _pay() -> void:
	if not accepted():
		return
	var c := cfg(kind())
	var extra := bonus()
	var words := {"giver": giver_name(), "amount": int(c["pay"]) + extra, "bonus": extra}
	data()["status"] = "paid"
	data()["done"] = int(data()["done"]) + 1
	Meters.money(state, ui("ledger", c), int(words["amount"]))
	var got := Needs.apply(state, c["needs"])
	var great := extra == int(c["bonus"])
	_speak(str((_who() if _who().has("thanks") else c)["thanks" if great else "thanks_ok"]))
	main.toast(ui("paid_bonus" if extra > 0 else "paid", words))
	Needs.toast_delta(main, got)
	log_events.append(["paid", kind(), words["amount"], snappedf(main.clock.minute, 0.1)])
	_refresh()

# ------------------------------------------------------------------ props, card, map dot (built on the first gig)
func _build() -> void:
	_props = Node3D.new()
	_props.name = "GigProps"
	add_child(_props)
	tap = TillTap.new().setup(main.free_loop.till.p, 1)
	tap.name = "GigTill"
	add_child(tap)
	tap.solved.connect(_pay)
	tap.closed.connect(_till_closed)
	# the same card as the loop's (it's never up at the same time)
	card = PanelContainer.new()
	card.name = "GigCard"
	card.position = main.free_loop.panel.position + Vector2(0, 58)     # below the phone message, which is up at the same time
	card.add_theme_stylebox_override("panel", main.free_loop.panel.get_theme_stylebox("panel"))
	var v := VBoxContainer.new()
	card.add_child(v)
	l_title = main.free_loop._lab(v, 18, GOLD)
	l_goal = main.free_loop._lab(v, 15, Color(0.95, 0.95, 0.95))
	l_way = main.free_loop._lab(v, 14, Color(0.6, 0.95, 1.0))
	main.hud_clock.get_parent().add_child(card)
	_dot = ColorRect.new()
	_dot.name = "GigDot"
	_dot.color = GOLD
	_dot.size = Vector2(12, 12)
	main.map_layer.add_child(_dot)

func _clear_props() -> void:
	for n in _props.get_children():
		n.queue_free()
	_givers.clear()
	_marks.clear()

## Put out what this moment of the gig needs: the giver, the panel, the boxes, the lost thing, the markers.
func _refresh() -> void:
	_clear_props()
	if not live() or job.is_empty():
		return
	var w: WorldBuilder = main.world
	var c := cfg(kind())
	match kind():
		"till":
			_mark(Interiors.DOORS["cafe_row_coffee"]["door"])
		"machine":
			_build_panel(w)
		"message", "lost":
			_person(w, c)
			if kind() == "lost" and accepted() and int(data()["stage"]) == 0:
				var it: Array = job["place"]["item"]
				w.box(_props, Vector3(0.26, 0.1, 0.16), Vector3(it[0], it[1], it[2]), GOLD, false, 0.6)
		"delivery":
			if not accepted():
				var b := _at(c["boxes_at"])
				w.box(_props, Vector3(0.6, 0.3, 0.45), b + Vector3(0, 0.15, 0), Color(0.85, 0.68, 0.45), false)
				w.box(_props, Vector3(0.5, 0.25, 0.4), b + Vector3(0.03, 0.425, 0), Color(0.95, 0.75, 0.55), false)
	for pr in prompts():
		if pr[4] and kind() != "till":
			_mark(pr[1])

func _mark(p: Vector3) -> void:
	_marks.append(main.world.sphere(_props, 0.13, p + Vector3(0, 2.7, 0), GOLD, 2.0))

func _person(w: WorldBuilder, c: Dictionary) -> void:
	var look: Dictionary = c["look"].duplicate()
	for k in look:
		if str(look[k]).begins_with("#"):
			look[k] = Color(str(look[k]))
	var pm := PersonModel.create(look)
	pm.build()
	pm.position = _at(c["stand"])
	pm.rotation.y = deg_to_rad(float(c["turn"]))
	_props.add_child(pm)
	_givers.append(pm)
	w.make_sign(_props, giver_name(), pm.position + Vector3(0, 2.05, 0), GOLD, 24, float(c["turn"]))

## The service panel: what the menu says is also there to see (screen, lamps, sticker, six cables).
func _build_panel(w: WorldBuilder) -> void:
	var site: Dictionary = job["site"]
	var n := Node3D.new()
	n.position = _at(site["panel_at"])
	n.rotation_degrees.y = float(site["turn"])
	_props.add_child(n)
	w.box(n, Vector3(1.4, 1.75, 0.1), Vector3(0, 1.22, 0), Color(0.15, 0.15, 0.2), false)
	for x in [-0.6, 0.6]:
		w.box(n, Vector3(0.08, 0.4, 0.08), Vector3(x, 0.2, 0), Color(0.25, 0.25, 0.3), false)
	w.make_sign(n, str(site["machine"]), Vector3(0, 2.25, 0.06), GOLD, 22)
	w.box(n, Vector3(1.0, 0.26, 0.02), Vector3(0, 1.9, 0.06), Color(0.05, 0.2, 0.15), false, 0.4)
	w.make_sign(n, "NO " + _symptom(), Vector3(0, 1.9, 0.08), Color(1.0, 0.45, 0.35), 16)
	w.box(n, Vector3(1.1, 0.2, 0.02), Vector3(0, 0.5, 0.06), Color(1.0, 0.95, 0.6), false)
	w.make_sign(n, "FAT = %s   THIN = %s" % [site["fat"], site["thin"]], Vector3(0, 0.5, 0.08), Color(0.1, 0.1, 0.15), 9, 0.0, Color(1.0, 0.95, 0.6))
	for r in 3:
		var y := 1.55 - r * 0.35
		var lit := r != int(job["loose"]) / 2
		w.box(n, Vector3(0.1, 0.1, 0.04), Vector3(-0.55, y, 0.07), Color(0.4, 1.0, 0.5) if lit else Color(0.12, 0.12, 0.12), false, 2.0 if lit else 0.0)
		for k in 2:
			var col := Color(str(cfg("machine")["colours"][job["colours"][r * 2 + k]]))
			w.box(n, Vector3(0.4, 0.13 if k == 0 else 0.045, 0.09), Vector3(-0.15 + k * 0.5, y, 0.09), col, false)

func _tick_props(delta: float) -> void:
	_t += delta
	_props.visible = live()
	for mk in _marks:
		mk.position.y += cos(_t * 3.0) * 0.25 * delta
	for g in _givers:
		if g.global_position.distance_to(main.player.global_position) < 40.0:
			g.animate(delta, 0.0)

func _update_card() -> void:
	card.visible = live() and not bool(data()["later"]) and main.dive.active == ""
	_dot.visible = live() and main.map_layer.visible and not _way().is_empty()
	if not card.visible and not _dot.visible:
		return
	var way := _way()
	if _dot.visible:
		var on_map: Vector3 = way[0] if not main.interiors.inside() else Interiors.DOORS[main.interiors.current]["door"]
		_dot.position = main._map_point(on_map) - Vector2(6, 6)
	l_title.text = ui("card", cfg(kind()))
	l_goal.text = _line("goal_new" if not accepted() else ("goal_found" if kind() == "lost" and int(data()["stage"]) > 0 else "goal"))
	if way.is_empty():
		l_way.text = str(cfg("lost")["no_way"])
		return
	var to: Vector3 = way[0] - main.player.global_position
	to.y = 0.0
	var dirs := ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
	l_way.text = "%s %d m · $%d" % [dirs[int(round(fposmod(atan2(to.x, -to.z), TAU) / (TAU / 8.0))) % 8], int(to.length()), int(cfg(kind())["pay"])]
	if accepted() and kind() == "delivery":
		var left := float(job["par"]) - float(data()["t"])
		l_way.text += " · " + (str(cfg("delivery")["clock"]).format({"s": int(ceil(left))}) if left > 0.0 else str(cfg("delivery")["clock_out"]))
