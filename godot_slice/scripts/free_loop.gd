class_name FreeLoop
extends Node
## Dec 12: the first free-play loop (Issac: "a town you want to wander and a home base where things happen").
##   leave 3A -> walk/skate to Cafe Row -> into Cafe Row Coffee (a separate interior scene, Interiors) ->
##   order + sit (coffee: Energy up, the fatigue debuff cleared) -> Rook*, a regular, offers a small gig ->
##   fix the Pixel Arcade router across Front St (pick the bad cable) -> $20 -> home: Theo* from 3A drops by
##   with leftover pizza (the home event).
## When it runs: start flag `-- --loop` (a fresh free-play morning, Day 3), or by itself in a normal game
## once DAY TWO is done (never during FIRST DAY / DAY TWO, never in scripted/bridge runs, so the Day 1 /
## Day 2 replays are untouched). State lives in GameState.flags.loop (saves with the game).
## Everything is fictional and sandboxed: the "router" is a prop with a menu.

const STEPS := [
	{"id": "leave", "title": "Get some air", "goal": "Head down the 3A stairs to Front St. Walk or [Q] skate."},
	{"id": "cafe", "title": "Coffee run", "goal": "Cafe Row Coffee, east end of the block. [E] at its door."},
	{"id": "coffee", "title": "Order a coffee", "goal": "Counter, $4. Then grab a seat by the window."},
	{"id": "gig", "title": "Rook's offer", "goal": "Rook*, the window-table regular, wants a word."},
	{"id": "router", "title": "Gig: the arcade router", "goal": "Pixel Arcade's router box, across Front St. Find the bad cable."},
	{"id": "pawn", "title": "Treat yourself", "goal": "Harbor Pawn & Loan, a few doors east of the cafe. A used laptop, $30."},
	{"id": "home", "title": "Head home", "goal": "Back up to 3A. Something's going on at home."},
	{"id": "pizza", "title": "Home", "goal": "Theo* brought pizza. [E] grab a slice."},
	{"id": "surf", "title": "Get online", "goal": "Open the laptop with [L] and surf HarborNet."},
]
const LAPTOP_PRICE := 30
const ROUTER := Vector3(-18.6, 0.0, 11.3)        # where Jules stands; the box sits just south of it
const PIZZA := Vector3(2.0, WorldBuilder.FLOOR_Y, -9.0)
const THEO := "Theo* (3A)"
const OFFER_DELAY_S := 1.5
const COFFEE := {"energy": 35.0, "fun": 2.0}

var main: Node
var state: GameState
var log_events: Array = []
var _menu := ""
var _offer_t := -1.0
var _theo_t := -1.0
var router_node: Node3D
var _router_led: StandardMaterial3D
var pizza_node: Node3D
var panel: PanelContainer
var l_title: Label
var l_goal: Label
var l_way: Label
var _blink := 0.0
var cafe: Dictionary = {}      # data/cafe_loop.json (Peyton's CAFE_LOOP_SPEC_DEC12): menu + the till Tap params
var till: TillTap
const CAFE_DATA := "res://data/cafe_loop.json"

func setup(m: Node) -> FreeLoop:
	main = m
	state = m.state
	name = "FreeLoop"
	main.interiors.gate = func(_id: String) -> bool: return bool(data().get("on", false))
	main.interiors.entered.connect(_on_entered)
	_build_props()
	_build_card()
	var f := FileAccess.open(CAFE_DATA, FileAccess.READ)
	if f:
		var d = JSON.parse_string(f.get_as_text())
		if typeof(d) == TYPE_DICTIONARY:
			cafe = d
	var tp := {}
	for g in cafe.get("gigs", []):
		if str(g.get("id", "")) == "cafe_pos_double_charge":
			tp = g.get("tap_params", {})
	till = TillTap.new().setup(tp, 1)
	till.name = "TillTap"
	main.add_child(till)
	till.solved.connect(_till_solved)
	till.closed.connect(_till_closed)
	return self

# ------------------------------------------------------------------ state
func data() -> Dictionary:
	var d = state.flags.get("loop", null)
	if typeof(d) != TYPE_DICTIONARY:
		d = {}
		state.flags["loop"] = d
	return d

func active() -> bool:
	return bool(data().get("on", false)) and not bool(data().get("done", false))

func step() -> int:
	return int(data().get("step", 0))

func step_id() -> String:
	return STEPS[step()]["id"] if active() and step() < STEPS.size() else ""

func _set_step(i: int) -> void:
	data()["step"] = i
	log_events.append(["step", STEPS[i]["id"] if i < STEPS.size() else "done", snappedf(main.clock.minute, 0.1)])
	if i < STEPS.size():
		main.toast("%s · %s" % [STEPS[i]["title"], STEPS[i]["goal"]])

func _advance_from(id: String) -> void:
	if step_id() == id:
		_set_step(step() + 1)

## -- --loop: a fresh free-play morning (Day 3, 10:00, the stories done). Jules slept badly: tired + fatigued.
func start_loop() -> void:
	state.flags["day1_done"] = true
	state.flags["day1_step"] = 99
	state.flags["day2_done"] = true
	state.flags["day2_step"] = 99
	state.flags["story_day"] = 3
	state.flags["has_phone"] = true
	if state.flags.get("couch_choice", "") == "":
		state.flags["couch_choice"] = "sit"
	main.beats.apply_couch_state()
	main.clock.day = maxi(main.clock.day, 3)
	main.clock.minute = 600.0
	main.clock.paused = false
	main.clock.apply()
	Needs.sync(state, main.clock)
	Needs.set_need(state, "energy", 30.0)
	state.flags["fatigue"] = true
	main.place_npcs()
	main.player.stand_up(main.world.refs["bed"] + Vector3(0.3, 0.2, 0.9))
	state.flags["loop"] = {"on": true, "step": 0, "runs": int(data().get("runs", 0)) + 1}
	log_events.append(["start", main.clock.day, 600.0])
	main.fade_flash()
	main.toast("FREE TIME · Day %d, 10:00. Running on four hours of sleep. Coffee. Now." % main.clock.day)

## A normal game: once DAY TWO is done the loop switches itself on (not in scripted / bridge runs).
func _auto_on() -> void:
	if bool(data().get("on", false)) or main.automation_on() or main.agent_bridge_on():
		return
	if not bool(state.flags.get("day2_done", false)) or int(state.flags.get("story_day", 0)) < 3:
		return
	if main.day_one.active() or main.day_two.active():
		return
	data()["on"] = true
	data()["step"] = 0 if _in_apartment(main.player.global_position) else 1
	log_events.append(["auto_on", main.clock.day, snappedf(main.clock.minute, 0.1)])

# ------------------------------------------------------------------ per frame
func tick(delta: float) -> void:
	till.tick(delta)
	if not bool(data().get("on", false)):
		_auto_on()
	if Inventory.has(state, "laptop"):
		_laptop_key()
	var on := active()
	panel.visible = on
	router_node.visible = on and step_id() == "router"
	if not on:
		pizza_node.visible = bool(data().get("done", false)) and bool(data().get("pizza_left", false))
		_theo_tick(delta)
		return
	var p: Vector3 = main.player.global_position
	if step_id() == "pawn" and Inventory.has(state, "laptop"):
		_advance_from("pawn")
	match step_id():
		"leave":
			if p.y < 1.0 and p.z > -3.6:
				_advance_from("leave")
		"home":
			if _in_apartment(p):
				_home_event()
	if _offer_t >= 0.0:
		_offer_t -= delta
		if _offer_t < 0.0 and step_id() == "gig" and not main.beats.busy():
			_offer()
	_theo_tick(delta)
	_blink += delta
	if _router_led:
		_router_led.emission_energy_multiplier = 3.0 if fmod(_blink, 0.8) < 0.4 else 0.3
	_update_card()

func _theo_tick(delta: float) -> void:
	if _theo_t >= 0.0:
		_theo_t -= delta
		if _theo_t < 0.0:
			var th: TownNPC = main.npc(THEO)
			if th:
				th.release()
				main.place_npcs()

func _in_apartment(p: Vector3) -> bool:
	return p.x > -6.0 and p.x < 6.0 and p.z > -14.0 and p.z < -4.0 and p.y > WorldBuilder.FLOOR_Y - 0.6

# ------------------------------------------------------------------ focus / interact (via Beats)
func focus(p: Vector3) -> Array:
	var cf := _cafe_counter_focus(p)
	if not cf.is_empty():
		return cf
	if not active():
		var it0: Interiors = main.interiors
		if it0.current == "harbor_pawn" and it0.node and it0.local(p).distance_to(it0.node.counter_front) < 1.6:
			return ["loop:buy_laptop", "[E] buy the used laptop ($%d)" % LAPTOP_PRICE] if not Inventory.has(state, "laptop") else ["loop:vic", "[E] talk to Vic*"]
		if bool(data().get("pizza_left", false)) and p.distance_to(PIZZA) < 1.5:
			return ["loop:pizza", "[E] grab a slice of Theo's pizza"]
		return []
	var it: Interiors = main.interiors
	if it.current == "cafe_row_coffee" and it.node:
		var lp := it.local(p)
		if step_id() == "gig" and lp.distance_to(it.node.regular_pos) < 2.0:
			return ["loop:rook", "[E] talk to Rook*"]
	if it.current == "harbor_pawn" and it.node and it.local(p).distance_to(it.node.counter_front) < 1.6:
		if not Inventory.has(state, "laptop"):
			return ["loop:buy_laptop", "[E] buy the used laptop ($%d)" % LAPTOP_PRICE]
		return ["loop:vic", "[E] talk to Vic*"]
	if step_id() == "router" and p.distance_to(ROUTER) < 1.4:
		return ["loop:router", "[E] open the router box"]
	if step_id() == "pizza" and p.distance_to(PIZZA) < 1.5:
		return ["loop:pizza", "[E] grab a slice"]
	return []

## While seated in the cafe (main asks before its couch "[E] get up").
func seated_focus() -> Array:
	var it: Interiors = main.interiors
	if it.current != "cafe_row_coffee":
		return []
	if active() and step_id() == "gig":
		return ["loop:rook", "[E] talk to Rook*"]
	return ["loop:stand", "[E] get up"]

## Cafe counter: the menu (coffee step = the loop's order), Mara's till gig once Rook's gig is paid.
func _cafe_counter_focus(p: Vector3) -> Array:
	var it: Interiors = main.interiors
	if not bool(data().get("on", false)) or it.current != "cafe_row_coffee" or it.node == null or main.player.seated:
		return []
	if it.local(p).distance_to(it.node.counter_front) >= 1.6:
		return []
	if step_id() == "coffee":
		return ["loop:order", "[E] order (latte $4 · drip $3 · muffin $2)"]
	if str(data().get("gig", "")) == "paid" and not bool(data().get("till_done", false)):
		return ["loop:till_ask", "[E] Mara: \"the till's acting up\""]
	return ["loop:menu", "[E] order something"]

func menu_items() -> Array:
	return cafe.get("menu", [{"id": "latte", "name": "Latte", "price": 4, "minutes": 5, "needs": COFFEE, "clears_fatigue": true}])

func _open_menu() -> void:
	_menu = "order"
	var opts: Array = []
	for m in menu_items():
		var free: bool = str(m["id"]) == "latte" and bool(data().get("free_latte", false))
		opts.append("%s  ·  %s" % [m["name"], "FREE (Mara owes you)" if free else "$%d" % int(m["price"])])
	opts.append("Nothing, thanks")
	main.beats._ask("loop", "CAFE ROW COFFEE · MENU", opts)

func interact(key: String) -> void:
	match key:
		"loop:order", "loop:menu":
			_open_menu()
		"loop:till_ask":
			_menu = "till_ask"
			main.beats._ask("loop", "MARA · \"The till's been charging twice. People are being very polite about it, which is worse.\"", ["Let me look at it (Tap)", "Order something", "Not now"])
		"loop:rook":
			_offer()
		"loop:stand":
			var it: Interiors = main.interiors
			if it.node:
				main.player.stand_up(Interiors.BASE + it.node.seat + Vector3(-0.2, 0.05, 1.0))
		"loop:router":
			_menu = "router"
			main.beats._ask("loop", "PIXEL ARCADE ROUTER · three cables, one's the problem", ["The blinking amber uplink cable", "The one taped \"DO NOT TOUCH\"", "Unplug everything and hope"])
		"loop:pizza":
			eat_pizza()
		"loop:buy_laptop":
			buy_laptop()
		"loop:vic":
			main.say("VIC*", ["No refunds, no questions, no ferrets.", "That laptop treating you right? Don't tell me if it isn't."][int(main.clock.minute) % 2])

func on_choice(i: int) -> void:
	var which := _menu
	_menu = ""
	match which:
		"order":
			var items := menu_items()
			if i < items.size():
				order_item(str(items[i]["id"]))
		"till_ask":
			if i == 0:
				start_till()
			elif i == 1:
				_open_menu()
		"offer":
			if i == 0:
				data()["gig"] = "accepted"
				main.say("ROOK*", "Legend. Pixel Arcade, across the street. Router box by the door. It's always the cable. Always.")
				log_events.append(["gig_accepted", snappedf(main.clock.minute, 0.1)])
				_advance_from("gig")
			else:
				main.say("ROOK*", "No stress. I'll be here. I'm always here. That's kind of the problem.")
		"router":
			if i == 0:
				_gig_done()
			elif i == 1:
				main.say("JULES", "(It's taped for a reason. The reason is probably 'the whole block's Wi-Fi'.)")
			else:
				main.say("JULES", "(Blinking amber. It's the amber one. It's always the amber one.)")

func order_coffee() -> void:
	order_item("latte")

const MARA_LINES := {"latte": "Latte. Extra shot, because I can see your face. Sit.",
	"drip": "Drip coffee. For people who like their coffee honest and a little sad.",
	"mystery_muffin": "Mystery muffin. Don't ask. It's good. Probably.",
	"combo": "Latte and a muffin. Look at you, eating like an adult."}

## Any menu item (data/cafe_loop.json). Coffee clears fatigue; the muffin alone doesn't ("coffee or sleep").
## During the loop's coffee step, a coffee also seats Jules at the window and sets up Rook's offer.
func order_item(id: String) -> bool:
	var it: Interiors = main.interiors
	if it.current != "cafe_row_coffee" or it.node == null:
		return false
	var item: Dictionary = {}
	for m in menu_items():
		if str(m["id"]) == id:
			item = m
	if item.is_empty():
		return false
	var price := int(item["price"])
	var free := false
	if id == "latte" and bool(data().get("free_latte", false)):
		free = true
		data()["free_latte"] = false
	elif id == "latte" and state.money < price:
		free = true                       # Mara covers a broke Jules (built behaviour)
	elif state.money < price:
		main.say("MARA", "That's $%d. I hear gigs are a thing." % price)
		return false
	if not free:
		Meters.money(state, "Cafe Row Coffee: " + str(item["name"]), -price)
	var got := Needs.apply(state, item.get("needs", {}))
	var coffee := bool(item.get("clears_fatigue", false))
	if coffee:
		state.flags["fatigue"] = false
	if not main.clock.paused:
		main.clock.advance(float(item.get("minutes", 5)))
	Needs.sync(state, main.clock)
	log_events.append(["order", id, price if not free else 0])
	if not (coffee and step_id() == "coffee"):
		main.say("MARA", "On the house. I pay my debts." if free else str(MARA_LINES.get(id, "Here.")))
		Needs.toast_delta(main, got, str(item["name"]) + ": ")
		return true
	main.player.sit_at(Interiors.BASE + it.node.seat, it.node.seat_face)
	main.player.model.sitting = true
	it.node.cup.visible = true
	main.say("MARA", "On the house. You look like a phone at 2%." if free else str(MARA_LINES.get(id, "Sit.")))
	Needs.toast_delta(main, got, "Coffee: ")
	data()["coffee"] = true
	log_events.append(["coffee", snappedf(main.clock.minute, 0.1), got])
	_advance_from("coffee")
	_offer_t = OFFER_DELAY_S
	return true

# ------------------------------------------------------------------ Mara's till gig: "The double-charge" Tap
func start_till() -> bool:
	if till.is_open or bool(data().get("till_done", false)):
		return false
	till.seed_base = main.clock.day
	main.player.frozen = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	till.open()
	main.say("ROOK*", "Told you. It's always the machine. Machines are petty.")
	log_events.append(["till_open", snappedf(main.clock.minute, 0.1)])
	return true

func _till_solved() -> void:
	data()["till_done"] = true
	data()["free_latte"] = true
	data()["favor_mara"] = int(data().get("favor_mara", 0)) + 1
	Meters.money(state, "Mara's gig: till double-charge", 15)
	var got := Needs.apply(state, {"social": 4.0})
	main.say("MARA", "Refunded. The till says sorry. It doesn't, but I do. Next latte's on me.")
	main.toast("Gig done: the till · +$15 · free latte banked · Mara owes you one")
	Needs.toast_delta(main, got)
	log_events.append(["till_paid", snappedf(main.clock.minute, 0.1), till.attempt])

func _till_closed() -> void:
	main.player.frozen = false

## Coffee: Energy +35 and the fatigue debuff cleared. Static so other doors (Phase 3) can reuse it.
static func drink(st: GameState) -> Dictionary:
	var got := Needs.apply(st, COFFEE)
	st.flags["fatigue"] = false
	return got

func _offer() -> void:
	if step_id() != "gig" or main.beats.busy():
		return
	_menu = "offer"
	main.beats._ask("loop", "ROOK* · \"You're the CampusOS kid, right? Pixel Arcade's router keeps dropping. Twenty bucks if you fix it.\"", ["Yeah, I got you ($20)", "Not right now"])

func _gig_done() -> void:
	Meters.money(state, "Rook's gig: arcade router", 20)
	var got := Needs.apply(state, {"social": 4.0, "fun": 6.0})
	data()["gig"] = "paid"
	main.say("JULES", "(Amber cable out, spare in. Green across the board. Somewhere, twelve kids yell \"FINALLY\".)")
	main.toast("📱 ROOK*: arcade's back up. sent you $20. you're hired forever (unpaid)  ·  +$20")
	Needs.toast_delta(main, got)
	log_events.append(["gig_paid", snappedf(main.clock.minute, 0.1)])
	_advance_from("router")

func _home_event() -> void:
	if bool(data().get("home_event", false)):
		return
	data()["home_event"] = true
	var th: TownNPC = main.npc(THEO)
	if th:
		th.scene_place(Vector3(4.4, WorldBuilder.FLOOR_Y, -10.6), "landing", -PI / 2)
		th.say_anim(4.0)
		_theo_t = 10.0
	pizza_node.visible = true
	data()["pizza_left"] = true
	main.say("THEO*", "Yo. Pizza night ran long and I ordered like it was for twelve people. It was for three. Take some.")
	Needs.apply(state, {"social": 6.0})
	log_events.append(["home_event", snappedf(main.clock.minute, 0.1)])
	_advance_from("home")

func eat_pizza() -> void:
	if not bool(data().get("pizza_left", false)):
		return
	var got := Needs.apply(state, {"hunger": 25.0, "fun": 3.0})
	data()["pizza_left"] = false
	pizza_node.visible = false
	main.say("JULES", "Cold pizza at noon. Peak college. No notes.")
	Needs.toast_delta(main, got)
	log_events.append(["pizza", snappedf(main.clock.minute, 0.1)])
	_advance_from("pizza")

func buy_laptop() -> bool:
	if Inventory.has(state, "laptop"):
		return false
	if state.money < LAPTOP_PRICE:
		main.say("VIC*", "Thirty. Not twenty-nine, not 'I'll owe you'. Thirty. Come back with a gig in your pocket.")
		return false
	Meters.money(state, "Harbor Pawn: used laptop", -LAPTOP_PRICE)
	Inventory.add(state, "laptop")
	var it: Interiors = main.interiors
	if it.node and it.node.get("laptop"):
		it.node.laptop.visible = false
	main.say("VIC*", "Previous owner was a philosophy major. It runs. It's got opinions. Battery's honest for about three hours.")
	main.toast("Got: used laptop  ·  -$%d  ·  [L] opens HarborNet anywhere" % LAPTOP_PRICE)
	log_events.append(["laptop", snappedf(main.clock.minute, 0.1), state.money])
	_advance_from("pawn")
	return true

## [L] with the laptop: the sandboxed CampusOS terminal opens straight onto HarborNet (in-game sites only).
func open_laptop() -> bool:
	if not Inventory.has(state, "laptop") or main.terminal.is_open or main.beats.busy():
		return false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	main.player.frozen = true
	main.terminal.open_web()
	data()["laptop_opens"] = int(data().get("laptop_opens", 0)) + 1
	log_events.append(["laptop_open", snappedf(main.clock.minute, 0.1)])
	return true

func on_surf(site: String) -> void:
	data()["surfed"] = int(data().get("surfed", 0)) + 1
	log_events.append(["surf", site])
	if step_id() == "surf" and site != "harbornet.home":
		data()["done"] = true
		data()["step"] = STEPS.size()
		log_events.append(["done", snappedf(main.clock.minute, 0.1)])
		main.toast("Loop done: coffee, a gig, a laptop, pizza, HarborNet. The town's yours. [L] laptop anytime.")

var _l_down := false
func _laptop_key() -> void:
	var down := Input.is_physical_key_pressed(KEY_L)
	if down and not _l_down and not main.automation_on():
		open_laptop()
	_l_down = down

func _on_entered(id: String) -> void:
	if id == "harbor_pawn":
		main.say("VIC*", "Harbor Pawn. Look with your eyes. The laptop's on the counter, the guitar's got three strings, the trophy's cursed.")
		return
	if id == "cafe_row_coffee":
		_advance_from("cafe")
		if step_id() == "coffee":
			main.say("MARA", "Look who's alive. Barely. Counter's this way.")

# ------------------------------------------------------------------ props + card
func _build_props() -> void:
	var w: WorldBuilder = main.world
	router_node = Node3D.new()
	router_node.name = "LoopRouter"
	main.add_child(router_node)
	w.box(router_node, Vector3(0.12, 1.0, 0.12), ROUTER + Vector3(0, 0.5, 0.75), Color(0.25, 0.25, 0.3), false)
	w.box(router_node, Vector3(0.6, 0.4, 0.22), ROUTER + Vector3(0, 1.15, 0.75), Color(0.15, 0.15, 0.2), false)
	var led := w.box(router_node, Vector3(0.1, 0.06, 0.02), ROUTER + Vector3(0.18, 1.2, 0.63), Color(1.0, 0.6, 0.1), false, 3.0)
	var mi: MeshInstance3D = led as MeshInstance3D if led is MeshInstance3D else (led.get_child(0) as MeshInstance3D if led.get_child_count() > 0 else null)
	if mi and mi.material_override is StandardMaterial3D:
		_router_led = mi.material_override
	w.make_sign(router_node, "ROUTER", ROUTER + Vector3(0, 1.55, 0.63), Color(1.0, 0.8, 0.3), 24, 180.0)
	router_node.visible = false
	pizza_node = Node3D.new()
	pizza_node.name = "LoopPizza"
	main.add_child(pizza_node)
	w.box(pizza_node, Vector3(0.9, 0.45, 0.6), PIZZA + Vector3(0, 0.225, 0), Color(0.45, 0.32, 0.22), false)
	w.box(pizza_node, Vector3(0.5, 0.06, 0.5), PIZZA + Vector3(0, 0.48, 0), Color(0.85, 0.75, 0.6), false)
	w.box(pizza_node, Vector3(0.36, 0.02, 0.36), PIZZA + Vector3(0, 0.52, 0), Color(0.9, 0.45, 0.2), false)
	pizza_node.visible = false

func _build_card() -> void:
	var c: Node = main.hud_clock.get_parent()
	panel = PanelContainer.new()
	panel.name = "LoopCard"
	panel.position = Vector2(16, 140)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.05, 0.1, 0.72)
	sb.border_color = Color(1.0, 0.8, 0.25)
	sb.border_width_left = 3
	sb.content_margin_left = 10; sb.content_margin_right = 10; sb.content_margin_top = 6; sb.content_margin_bottom = 6
	panel.add_theme_stylebox_override("panel", sb)
	var v := VBoxContainer.new()
	panel.add_child(v)
	l_title = _lab(v, 18, Color(1.0, 0.8, 0.25))
	l_goal = _lab(v, 15, Color(0.95, 0.95, 0.95))
	l_way = _lab(v, 14, Color(0.6, 0.95, 1.0))
	panel.visible = false
	c.add_child(panel)

func _lab(v: VBoxContainer, size: int, col: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(340, 0)
	v.add_child(l)
	return l

## World target of the current step (for the card's way line and the tests). In a room that has nothing to do with
## the step the way leads out first.
func target() -> Vector3:
	var it: Interiors = main.interiors
	var here: bool = it.inside() and it.node != null
	if here and it.current != {"coffee": "cafe_row_coffee", "gig": "cafe_row_coffee", "pawn": "harbor_pawn"}.get(step_id(), ""):
		return main.player.global_position if step_id() == "surf" else Interiors.BASE + it.node.exit_door
	return _step_target()

func _step_target() -> Vector3:
	if step_id() == "pawn" and Inventory.has(state, "laptop"):
		_advance_from("pawn")
	match step_id():
		"leave":
			return main.world.refs["stairs_bottom"]
		"cafe":
			return Interiors.DOORS["cafe_row_coffee"]["door"]
		"coffee":
			return Interiors.BASE + main.interiors.node.counter_front if main.interiors.node else Interiors.DOORS["cafe_row_coffee"]["door"]
		"gig":
			return Interiors.BASE + main.interiors.node.regular_pos if main.interiors.node else Interiors.DOORS["cafe_row_coffee"]["door"]
		"router":
			return ROUTER if not main.interiors.inside() else Interiors.BASE + main.interiors.node.exit_door
		"surf":
			return main.player.global_position
		"pawn":
			return Interiors.DOORS["harbor_pawn"]["door"] if main.interiors.current != "harbor_pawn" else Interiors.BASE + main.interiors.node.counter_front
		"home":
			return main.world.refs["stairs_bottom"] if main.player.global_position.y < 1.5 else main.world.refs["landing"]
		"pizza":
			return PIZZA
	return main.player.global_position

func _update_card() -> void:
	var s: Dictionary = STEPS[step()]
	l_title.text = "FREE TIME · " + str(s["title"])
	l_goal.text = str(s["goal"])
	var pp: Vector3 = main.player.global_position
	var t: Vector3 = target() - pp
	t.y = 0.0
	var dirs := ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
	var ang := fposmod(atan2(t.x, -t.z), TAU)
	l_way.text = "%s %d m · money $%d · Energy %d%s" % [dirs[int(round(ang / (TAU / 8.0))) % 8], int(t.length()), state.money, int(Needs.get_need(state, "energy")), "  · fatigued" if bool(state.flags.get("fatigue", false)) else ""]

func obs() -> Dictionary:
	return {"on": bool(data().get("on", false)), "done": bool(data().get("done", false)), "step": step_id(), "gig": str(data().get("gig", "")),
		"interior": main.interiors.current, "fatigue": bool(state.flags.get("fatigue", false)), "inventory": Inventory.items(state).duplicate(),
		"till_done": bool(data().get("till_done", false)), "free_latte": bool(data().get("free_latte", false)), "till_open": till.is_open}
