class_name HomeBase
extends Node3D
## Jules's room above the laundry. Keepsakes reflect existing choices and save
## data. Looking at the Home tab never creates a visit, a reward or a new task.

var _main: Node
var _objects := {}
var _elapsed := 0.0
var _paint := StandardMaterial3D.new()

static func _keepsakes(st: GameState) -> Dictionary:
	var f := st.flags
	var placed := maxi(int(f.get("unpacked", 0)), (f.get("unpacked_ids", []) as Array).size())
	var moved := bool(f.get("moved_in", false)) or placed >= Unpacking.ITEMS.size()
	var memory: Dictionary = f.get("npc_memory", {})
	# A direct Day 1 start places the couch on the landing even before Jules
	# meets Theo. Count an actual hangout or conversation on either path.
	var neighbor: bool = int(st.rel.get("Theo* (3A)", {}).get("visits", 0)) > 0 \
			or int(memory.get("theo", {}).get("talks", 0)) > 0
	# First-day free time and regular cafe visits record the bet separately.
	var cafe: bool = f.get("latte_bet", "") == "settled" or "latte" in f.get("day1_finds", []) \
			or "latte_bet" in memory.get("mara", {}).get("tags", [])
	return {
		"postcard": moved or placed >= 2,
		"soda": neighbor,
		"coffee": cafe,
		"plant": moved,
		"note": f.get("id_choice", "") == "return" or "wren" in f.get("party_eligible", [])
	}

static func entries(st: GameState) -> Array:
	var seen := _keepsakes(st)
	var rows := [
		{"label": "First boxes", "detail": "Harbor postcard up by the bedroom door." if seen.postcard else "Put away two items from the bedroom boxes.", "done": seen.postcard},
		{"label": "Theo from 3A", "detail": "A cream soda on the kitchen table." if seen.soda else "Catch Theo on the landing before 9 AM or at 4 PM.", "done": seen.soda},
		{"label": "Mara’s latte", "detail": "A Cafe Row cup beside your seat." if seen.coffee else "Visit Mara at the cafe counter.", "done": seen.coffee},
		{"label": "Move-in", "detail": "Boxes empty. A plant for the table." if seen.plant else "Finish unpacking whenever you like.", "done": seen.plant}
	]
	# Reveal the invitation only after returning the ID. Other choices never
	# leave a permanent unchecked goal or spoil the day-two encounter.
	if seen.note:
		rows.append({"label": "Wren’s note", "detail": "Rig two, Dive Lab. Pinned by the bedroom door.", "done": true})
	return rows

func setup(main: Node) -> void:
	_main = main
	if _objects.is_empty():
		name = "DormKeepsakes"
		position.y = WorldBuilder.FLOOR_Y
		_paint.vertex_color_use_as_albedo = true
		_paint.roughness = 0.78
		_wall()
		_table()
	refresh()

func refresh() -> void:
	if not is_instance_valid(_main):
		return
	var seen := _keepsakes(_main.state)
	for key in _objects:
		_objects[key].visible = seen[key]

func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed >= 1.0:
		_elapsed = 0.0
		refresh()

# One small mesh per keepsake. No collision, lights, labels over the player's
# head, or changes to the camera and which objects Jules can interact with.
func _add(key: String, kit: ArtKit, at: Vector3) -> MeshInstance3D:
	var item := kit.commit(self, _paint, false)
	item.name = key
	item.position = at
	item.visibility_range_end = 15.0
	_objects[key] = item
	return item

func _wall() -> void:
	# Front of the bedroom partition is z = -9.425. Leave the doorway clear.
	var card := ArtKit.new()
	card.box(Vector3.ZERO, Vector3(0.66, 0.45, 0.016), Color("#F7EFD6"), true)
	card.box(Vector3(0, 0.015, 0.010), Vector3(0.60, 0.35, 0.002), Color("#EE9970"))
	card.blob(Vector3(0.125, 0.075, 0.013), Vector3(0.071, 0.071, 0.004), Color("#FFE5A1"), 14, 6)
	# A two-peak silhouette, the bay and its little reflection.
	card.quad(Vector3(-0.30,-0.033,0.018), Vector3(0.07,-0.033,0.018),
			Vector3(-0.115,0.122,0.018), Vector3(-0.30,0.025,0.018), Color("#394163"))
	card.quad(Vector3(-0.07,-0.033,0.019), Vector3(0.30,-0.033,0.019),
			Vector3(0.30,0.045,0.019), Vector3(0.235,0.095,0.019), Color("#505674"))
	card.box(Vector3(0, -0.095, 0.021), Vector3(0.60, 0.13, 0.002), Color("#267D87"))
	for i in 3:
		card.box(Vector3(0.125, -0.055 - i * 0.026, 0.024), Vector3(0.115 - i * 0.024, 0.009, 0.002), Color("#FFCA87"))
	card.blob(Vector3(0, 0.204, 0.019), Vector3.ONE * 0.014, Color("#B63B48"))
	_add("postcard", card, Vector3(-4.41, 1.66, -9.411)).rotation.z = 0.045

	var note := ArtKit.new()
	note.box(Vector3.ZERO, Vector3(0.285, 0.23, 0.006), Color("#FBE58F"), true)
	note.blob(Vector3(0, 0.096, 0.01), Vector3.ONE * 0.013, Color("#3A7B82"))
	var slip := _add("note", note, Vector3(-3.86, 1.54, -9.415))
	slip.rotation.z = -0.10
	var ink := Label3D.new()
	ink.text = "RIG 2\n— Wren"
	ink.font_size = 36
	ink.pixel_size = 0.00185
	ink.modulate = Color("#263555")
	ink.outline_size = 0
	ink.position = Vector3(0, -0.01, 0.005)
	ink.visibility_range_end = 7.0
	slip.add_child(ink)

func _table() -> void:
	# WorldBuilder._apartment_rooms places a half-meter radius table here.
	var table := Vector3(3.5, 0.775, -9.6)
	var silver := Color("#D5DAE2")
	var can := ArtKit.new()
	can.cyl(Vector3.ZERO, 0.041, 0.148, silver, 16)
	can.cyl(Vector3.UP * 0.007, 0.043, 0.132, Color("#37786E"), 16)
	can.cyl(Vector3.UP * 0.057, 0.044, 0.034, Color("#FFD792"), 16)
	can.box(Vector3(0, 0.149, -0.009), Vector3(0.014, 0.002, 0.028), Color("#596176"))
	_add("soda", can, table + Vector3(-0.27, 0, 0.10))

	var cup := ArtKit.new()
	cup.cyl(Vector3.ZERO, 0.045, 0.152, Color("#F5E8D0"), 16, 0.063)
	cup.cyl(Vector3.UP * 0.042, 0.052, 0.067, Color("#BD5648"), 16, 0.060)
	cup.cyl(Vector3.UP * 0.152, 0.068, 0.021, Color("#513739"), 16, 0.060)
	_add("coffee", cup, table + Vector3(0.27, 0, 0.08))

	var pot := ArtKit.new()
	pot.cyl(Vector3.ZERO, 0.076, 0.14, Color("#CA704C"), 12, 0.098)
	pot.cyl(Vector3.UP * 0.123, 0.106, 0.03, Color("#EB9B61"), 12)
	pot.cyl(Vector3.UP * 0.153, 0.093, 0.003, Color("#523A31"), 12)
	for i in 7:
		var angle := TAU * i / 7
		var offset := Vector3(cos(angle), 0, sin(angle)) * 0.055
		pot.blob(Vector3.UP * (0.217 + 0.025 * (i % 3)) + offset,
				Vector3(0.041, 0.079, 0.041), Color("#43805A").lightened(0.08 * (i % 3)))
	_add("plant", pot, table + Vector3(0, 0, -0.15))

# One seat for a guest. Borrow the actual scheduled NPC for the visit and
# release them when their break ends or Jules gets up. No duplicate actors.
const TABLE := Vector3(3.5, WorldBuilder.FLOOR_Y, -9.6)
const EXIT := TABLE + Vector3(0, 0.1, 1.85)
const FRIENDS := ["Theo* (3A)", "Mara"]
var guest: TownNPC
var _elapsed_visit := 0.0
var _remark := false
var _invites: Array = []

func _on_break(who: String) -> bool:
	var actor: TownNPC = _main.npc(who)
	var spot := actor.target_spot(_main.clock.minute)
	if who == "Mara":
		return spot == "cafe_steps" and not _main.state.withdrawn(who, _main.beats.abs_min())
	return spot == "landing"

func _available(who: String) -> bool:
	var st: GameState = _main.state
	var visits: Dictionary = st.flags.get("home_visits", {})
	if int(visits.get(who, -1)) == _main.clock.day or _main.npc(who).hold:
		return false
	var items := _keepsakes(st)
	return items.postcard and (items.coffee if who == "Mara" else items.soda) and _on_break(who)

func focus(p: Vector3) -> Array:
	if p.distance_to(TABLE) > 1.65 or _main.player.board_state == "ride":
		return []
	if FRIENDS.any(_available):
		return ["home_visit", "[E] invite a friend to the kitchen table"]
	return []

func invite() -> void:
	_invites = FRIENDS.filter(_available)
	if _invites.is_empty():
		return
	var choices := []
	for who in _invites:
		choices.append("Coffee with Mara" if who == "Mara" else "Split a soda with Theo")
	choices.append("Maybe later")
	_main.beats._ask("home_visit", "One empty chair. Who’s coming over?", choices)

func choose(index: int) -> void:
	if index < 0 or index >= _invites.size():
		return
	var who: String = _invites[index]
	if not _available(who):
		_main.toast("Break’s over. Try another time.")
		return
	var st: GameState = _main.state
	var visits: Dictionary = st.flags.get("home_visits", {})
	var first := not visits.has(who)
	visits[who] = _main.clock.day
	st.flags["home_visits"] = visits
	guest = _main.npc(who)
	_elapsed_visit = 0.0
	_remark = false
	_main.beats.mode = "home_visit"
	_main.fade_flash()
	_main.player.sit_at(TABLE + Vector3(-0.75, 0.04, 0), PI / 2)
	guest.scene_place(TABLE + Vector3(0.75, 0.04, 0), "landing", -PI / 2)
	guest.model.sitting = true
	st.qualify(who, "home_visit", _main.beats.shift_key(who))
	Meters.saw(st, who.split(" (")[0], "Coffee at home." if who == "Mara" else "Split a soda in the kitchen.")
	NpcMemory.tag(st, who, "home_visit")
	Needs.apply(st, {"fun": 6.0, "social": 8.0})
	guest.say_anim()
	if who == "Mara":
		_main.say("MARA", "You kept the cup? All right, show me where the mugs go." if first else "I brought a muffin. Don’t ask which one. That ruins it.")
	else:
		_main.say("THEO", "Two cups, one soda. I think that makes this a housewarming." if first else "You know, I can hear the washers change gears from here.")

func tick_visit(delta: float) -> void:
	_elapsed_visit += delta
	_main.hint("[E] see your guest out")
	if _elapsed_visit >= 5.0 and not _remark:
		_remark = true
		guest.say_anim()
		if guest.npc_name == "Mara":
			_main.say("MARA", "First quiet coffee I’ve had all day. Thanks, Jules.")
		elif _main.state.flags.get("moved_in", false):
			_main.say("THEO", "You got the last box. I still use mine for a nightstand.")
		else:
			_main.say("THEO", "Keep one box. Makes a decent nightstand.")
	if not _on_break(guest.npc_name) or (_elapsed_visit > 0.4 and Input.is_action_just_pressed("interact")):
		guest.release()
		guest.place_at(_main.clock.minute)
		guest = null
		_main.fade_flash()
		_main.player.stand_up(EXIT)
		_main.beats.mode = ""
		_main.hint("")

func reset_after_load() -> void:
	# Main has released and placed everyone from the loaded schedule.
	guest = null
	_invites.clear()
	refresh()
