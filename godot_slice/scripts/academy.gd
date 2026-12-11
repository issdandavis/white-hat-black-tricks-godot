class_name Academy
extends Node
## v8: Harbor State as a school you actually attend (Issac, Dec 4, 9:55 PM: "Focus on the
## school itself, first years have to earn full dives").
## - A class timetable on the game clock. Walk to the room, take your seat, play a short class
##   activity; the class ends at its end time whatever you do (the design doc's fixed-clock rule).
## - Doors on the campus buildings: Lecture Hall + Library (Learning Commons), Computer Lab +
##   Counseling (Annex B), Dive Lab (Maker Lab). Rooms are built far away (academy_rooms.gd).
## - Credits from classes, the writing workshop, the Python lab and the hearing. They earn the
##   Dive license: TRAINEE -> CADET (3) -> FULL DIVER (6). The Dive rigs read it (dive.gd).

signal picked(i: int)

const ROOM_BASE := Vector3(5000, 0, 5000)
const CADET_AT := 3
const FULL_AT := 6

# id, title, room, start, end, professor, look, intro lines, kind
const CLASSES := [
	{"id": "python", "title": "Intro to Python: Oracles & Off-by-Ones", "room": "lab", "start": 510, "end": 560,
		"prof": "PROF. ADA*", "kind": "python",
		"intro": ["Morning, first-years. Today the oracle lies to us, and we find out why.", "Rule one: the sandbox is the only place we break things. Rule two: see rule one."]},
	# v11 Step C: MATH 98, the Day 2 morning class (docs/design/core_loop.md v2, Step C)
	{"id": "math98", "title": "MATH 98: Rise over Run (Lesson 2)", "room": "lecture", "start": 600, "end": 650,
		"prof": "PROF. IZACK THORNE", "kind": "math98",
		"intro": ["Morning. Lesson two: slope. Rise over run, divide and you're done. Say it with me. Or don't, the minotaur says it for you.", "Two points, one number. Get it right and the Dive Lab gives you the quick Rise-Step. Get it wrong and you keep your laurel. Mostly."]},
	{"id": "workshop_demo", "title": "Code Workshop Demo: Hephaestus Builds a Loop", "room": "lecture", "start": 840, "end": 890,
		"prof": "PROF. OKAFOR*", "kind": "machines",
		"intro": ["Welcome to the Code Workshop demo. The room is the runtime. Please keep your fingers out of the carousel.", "Every machine on this floor compiles to Python you can read. Let's see if you can read it back."]},
	{"id": "comp", "title": "Composition: Claims, Evidence & One Minotaur", "room": "library", "start": 960, "end": 1010,
		"prof": "PROF. VALE*", "kind": "essay",
		"intro": ["Sit, sit. The minotaur plush will now ask 'so what?' after every claim. He is very good at his job.", "A claim without evidence is a vibe. We do not grade vibes. We grade receipts."]},
]

const DOOR_DEFS := {
	"lecture": {"title": "Lecture Hall 101", "door": Vector3(28.0, 0, -187.4), "sign": "LECTURE HALL 101", "open": [420, 1320]},
	"library": {"title": "Library + Study Commons", "door": Vector3(52.0, 0, -187.4), "sign": "LIBRARY", "open": [420, 1320]},
	"lab": {"title": "Computer Lab (Annex B)", "door": Vector3(107.0, 0, -168.4), "sign": "COMPUTER LAB", "open": [420, 1320]},
	"counselor": {"title": "Counseling (Annex B)", "door": Vector3(117.5, 0, -168.4), "sign": "COUNSELING", "open": [480, 1080]},
	"dive": {"title": "Dive Lab", "door": Vector3(-4.0, 0, -266.4), "sign": "DIVE LAB", "open": [480, 1380]},
}
static var DOORS: Dictionary = DOOR_DEFS.duplicate(true)

# Python class: question, options (first is right; shuffled when shown), right line, wrong line
const PY_Q := [
	["The oracle should print every stop from 1 to 5. It prints 1 to 4:\n    for n in range(1, 5):\n        print(n)\nWhich fix makes the oracle whole?", ["range(1, 6)", "range(0, 5)", "range(1, 5, 2)"], "Off-by-one, slain. The minotaur lives at len(maze), not inside it.", "Close! range() stops BEFORE its end. The oracle needs range(1, 6)."],
	["Hermes' Ledger adds up fares:\n    total = 0\n    for f in fares:\n        total = f\nWhy is the total always the LAST fare?", ["It should be total += f", "fares is cursed", "Python hates money"], "Yes. = replaces, += adds. Hermes thanks you.", "It's not a curse (this time). = replaces the total; += adds to it."],
	["riders = [3, 0, 7]\nprint(riders[3])\nWhat does the sandbox say?", ["IndexError: list index out of range", "7", "0 (the bus is empty)"], "Right. Three items live at 0, 1 and 2. Index 3 is the void.", "Lists count from 0. Index 3 isn't there: IndexError."],
	["if riders > 0:\n    print('keep the bus')\nelse\n    print('cut it')\nWhat breaks?", ["The else needs a colon: else:", "There aren't enough buses", "print needs CAPITALS"], "Colon restored. The bus survives another day.", "Python wants a colon after else. It is very particular about punctuation, like a knight about his sword."],
	["On CampusOS:\n    import numpy\nWhat happens?", ["A policy error: numpy isn't on the allowlist", "It runs, obviously", "The lab catches fire"], "Right. math, statistics, collections, itertools, csv. That's the whole menu.", "Not on this image! The allowlist is math, statistics, collections, itertools and csv."],
	["len('ZEUS')", ["4", "5 (one extra for the thunder)", "3"], "Four. Zeus would like you to know he is worth at least five.", "Four letters. Zeus would like a recount."],
]
# Code Workshop machines: Python line, options (first right)
const MACHINE_Q := [
	["count = 0", ["A mechanical counter dial", "A rail-track switch", "A carousel"]],
	["for rider in riders:", ["A carousel that spins items through, one at a time", "A heavy module crate", "A counter dial"]],
	["if fare > 2:", ["A rail-track switch that reads the tag", "A glowing floor grid", "A crafting machine"]],
	["def fare_for(stop):\n    return 2", ["A crafting machine: hoppers in, chute out", "A carousel", "A rail-track switch"]],
	["stops = ['Cafe Row', 'Mill Sq', 'Hill']", ["A glowing floor grid, one tile per item", "A counter dial", "A blown fuse"]],
	["import statistics", ["A module crate with a lit (legal) power cable", "A crate with a dark cable", "A carousel"]],
]
const ESSAY_Q := [
	["Claim: 'Nobody rides the last bus.' Which one is evidence, not vibes?", ["Gus*'s clipboard: 6 riders that night", "The dean feels strongly", "Buses are loud"]],
	["Your paragraph says closers ride home. How do you know?", ["Mara and two closers said so, and agreed to be quoted", "Everyone knows", "A vibe at the bus stop"]],
	["The door sensor read 0 on a night with 6 riders. Best sentence?", ["The sensor undercounted; the clipboard shows 6.", "Sensors are evil.", "Numbers lie, so ignore all of them."]],
	["Who did the dean's count leave out?", ["People who board after the sensor drops", "Pigeons", "The dean"]],
	["Strongest topic sentence?", ["Cutting the 23:45 strands the people who close Cafe Row.", "Buses are a thing that exists.", "In this essay I will write an essay."]],
	["The minotaur plush asks 'so what?' Best answer:", ["If it's cut, closers walk home 40 minutes at midnight.", "So nothing.", "Minotaurs can't read."]],
]

var main: Node
var world: WorldBuilder
var state: GameState
var clock: DayNight
var player: CharacterBody3D
var root: Node3D
var rooms := {}            # id -> info dict from AcademyRooms
var current := ""          # room id Jules is in ("" = outside)
var people := {}           # room id -> Array of [PersonModel, seat index or -1 for prof, class id or ""]
var door_marks := {}       # id -> Node3D on campus
var in_class := ""         # class id while seated in one
var _menu_kind := ""
var _return_pos := Vector3.ZERO
var log_events: Array = []     # for tests and the clip
var _anim_t := 0.0

func setup(m: Node) -> Academy:
	main = m
	world = m.world
	state = m.state
	clock = m.clock
	player = m.player
	math_ui = MathClass.new()
	add_child(math_ui)
	root = Node3D.new()
	root.name = "AcademyRooms"
	world.root.add_child(root)
	var i := 0
	for id in ["lecture", "lab", "library", "counselor", "dive"]:
		var o := ROOM_BASE + Vector3(i * 80.0, 0, 0)
		match id:
			"lecture": rooms[id] = AcademyRooms.lecture(world, root, o)
			"lab": rooms[id] = AcademyRooms.lab(world, root, o)
			"library": rooms[id] = AcademyRooms.library(world, root, o)
			"counselor": rooms[id] = AcademyRooms.counselor(world, root, o)
			"dive": rooms[id] = AcademyRooms.dive_lab(world, root, o)
		rooms[id]["origin"] = o
		people[id] = []
		i += 1
	_build_doors()
	_build_people()
	refresh_dive_board()
	return self

# ------------------------------------------------------------------ doors on campus
func _build_doors() -> void:
	var ch: Node3D = main.town.chunks.get("college", world.root)
	for id in DOORS:
		var d: Dictionary = DOORS[id]
		var p: Vector3 = d["door"]
		p.y = TownData.ground_y(p.x, p.z)
		d["door"] = p
		var n := Node3D.new()
		n.name = "AcademyDoor_" + id
		n.position = p
		ch.add_child(n)
		world.box(n, Vector3(1.5, 2.4, 0.08), Vector3(0, 1.2, 0.0), Color(0.18, 0.14, 0.28), false)
		world.box(n, Vector3(1.3, 2.2, 0.04), Vector3(0, 1.1, 0.05), Color(1.0, 0.85, 0.5), false, 0.35)
		world.box(n, Vector3(1.9, 0.12, 0.2), Vector3(0, 2.5, 0.06), AcademyRooms.GOLD, false, 0.8)
		var s := world.make_sign(n, d["sign"], Vector3(0, 2.85, 0.1), AcademyRooms.GOLD if id != "dive" else Color(1.0, 0.92, 0.6), 34, 0.0)
		s.visibility_range_end = 90.0
		var hrs := world.make_sign(n, "open %02d:00-%02d:00" % [int(d["open"][0]) / 60, int(d["open"][1]) / 60], Vector3(0, 0.55, 0.1), Color(1, 1, 1), 16, 0.0)
		hrs.visibility_range_end = 30.0
		door_marks[id] = n

func door_open(id: String) -> bool:
	var o: Array = DOORS[id]["open"]
	return clock.minute >= float(o[0]) and clock.minute < float(o[1])

# ------------------------------------------------------------------ people in rooms
const LOOKS := [
	{"body_color": Color(0.85, 0.35, 0.3), "hair_style": "bun", "skin": Color(0.62, 0.42, 0.3), "hair": Color(0.1, 0.07, 0.06)},
	{"body_color": Color(0.25, 0.55, 0.85), "hair_style": "short", "skin": Color(0.9, 0.72, 0.58), "hair": Color(0.55, 0.35, 0.15), "accessory": "glasses"},
	{"body_color": Color(0.4, 0.75, 0.45), "hair_style": "spiky", "skin": Color(0.45, 0.3, 0.22), "hair": Color(0.05, 0.05, 0.05)},
	{"body_color": Color(0.95, 0.75, 0.3), "hair_style": "long", "skin": Color(0.8, 0.6, 0.45), "hair": Color(0.2, 0.1, 0.08), "accessory": "headphones"},
	{"body_color": Color(0.6, 0.4, 0.8), "hair_style": "buzz", "skin": Color(0.7, 0.5, 0.38), "hair": Color(0.1, 0.08, 0.06), "outfit": "jacket"},
	{"body_color": Color(0.3, 0.3, 0.35), "hair_style": "long", "skin": Color(0.95, 0.8, 0.68), "hair": Color(0.9, 0.75, 0.4), "outfit": "tee"},
]
const PROF_LOOKS := {
	"PROF. ADA*": {"body_color": Color(0.2, 0.45, 0.5), "outfit": "jacket", "hair_style": "bun", "skin": Color(0.55, 0.38, 0.28), "hair": Color(0.85, 0.85, 0.88), "accessory": "glasses", "accent": Color(0.2, 0.95, 1.0)},
	"PROF. OKAFOR*": {"body_color": Color(0.85, 0.5, 0.2), "outfit": "jacket", "hair_style": "buzz", "skin": Color(0.4, 0.27, 0.2), "hair": Color(0.1, 0.1, 0.1), "accent": Color(1.0, 0.8, 0.25)},
	"PROF. VALE*": {"body_color": Color(0.55, 0.2, 0.35), "outfit": "jacket", "hair_style": "long", "skin": Color(0.92, 0.76, 0.64), "hair": Color(0.45, 0.2, 0.12), "accent": Color(1.0, 0.3, 0.75)},
	"DR. SANDFORSON": {"body_color": Color(0.45, 0.55, 0.45), "outfit": "jacket", "hair_style": "short", "skin": Color(0.85, 0.66, 0.52), "hair": Color(0.35, 0.25, 0.2), "accessory": "glasses", "accent": Color(1.0, 0.85, 0.5)},
	"PROF. IZACK THORNE": {"body_color": Color(0.3, 0.36, 0.3), "outfit": "jacket", "hair_style": "short", "skin": Color(0.5, 0.34, 0.25), "hair": Color(0.2, 0.18, 0.16), "accessory": "glasses", "accent": Color(1.0, 0.8, 0.25)},
	"BRAM": {"body_color": Color(0.45, 0.4, 0.35), "outfit": "apron", "hair_style": "spiky", "skin": Color(0.75, 0.55, 0.4), "hair": Color(0.6, 0.3, 0.1), "accent": Color(1.0, 0.92, 0.6)},
}

func _person(look: Dictionary, label := "") -> PersonModel:
	var m := PersonModel.new()
	for k in look:
		m.set(k, look[k])
	m.display_name = label
	m.build()
	return m

func _build_people() -> void:
	for c in CLASSES:
		var info: Dictionary = rooms[c["room"]]
		var r: Node3D = info["node"]
		var prof := _person(PROF_LOOKS[c["prof"]], c["prof"])
		r.add_child(prof)
		prof.position = info["prof"]
		people[c["room"]].append([prof, -1, c["id"]])
		var seats: Array = info["seats"]
		var n := mini(seats.size() - 1, 9)
		var placed := 0
		for si in seats.size():
			if si == int(info["player_seat"]) or placed >= n:
				continue
			if (si * 7 + c["start"]) % 3 == 0 and seats.size() > 12:
				continue   # leave some empty desks
			var look: Dictionary = LOOKS[(si + placed) % LOOKS.size()].duplicate()
			var m := _person(look)
			r.add_child(m)
			m.position = seats[si]
			m.rotation.y = PI if c["room"] != "library" or si % 2 == 0 else 0.0
			m.sitting = true
			people[c["room"]].append([m, si, c["id"]])
			placed += 1
	# counselor + Bram are there in their hours
	var co: Dictionary = rooms["counselor"]
	var sand := _person(PROF_LOOKS["DR. SANDFORSON"], "DR. SANDFORSON")
	co["node"].add_child(sand)
	sand.position = co["prof"]
	sand.rotation.y = -PI / 2 - 0.4
	sand.sitting = true
	people["counselor"].append([sand, -1, "_counselor"])
	var dv: Dictionary = rooms["dive"]
	var bram := _person(PROF_LOOKS["BRAM"], "BRAM")
	dv["node"].add_child(bram)
	bram.position = dv["prof"]
	bram.rotation.y = PI + 0.5
	people["dive"].append([bram, -1, "_bram"])
	# library regulars studying all day
	var lb: Dictionary = rooms["library"]
	for k in 2:
		var m := _person(LOOKS[(k + 3) % LOOKS.size()])
		lb["node"].add_child(m)
		m.position = Vector3(5.5 - 0.55, 0.05, 1.5 + k * 3.2)
		m.rotation.y = PI / 2
		m.sitting = true
		people["library"].append([m, -2, "_study"])

func class_by_id(id: String) -> Dictionary:
	for c in CLASSES:
		if c["id"] == id:
			return c
	return {}

## Is this class in session (or about to start) at this minute?
func class_window(c: Dictionary, m: float) -> bool:
	return m >= float(c["start"]) - 15.0 and m < float(c["end"])

func _who_present(entry: Array, m: float) -> bool:
	var cid: String = entry[2]
	match cid:
		"_counselor": return m >= 600.0 and m < 1020.0
		"_bram": return m >= 480.0 and m < 1380.0
		"_study": return m >= 480.0 and m < 1290.0
	var c := class_by_id(cid)
	return class_window(c, m)

func tick(delta: float) -> void:
	_anim_t += delta
	var m := clock.minute
	if current != "":
		for e in people[current]:
			var pm: PersonModel = e[0]
			pm.visible = _who_present(e, m)
			if pm.visible:
				pm.animate(delta, 0.0)
				if int(e[1]) == -1 and fmod(_anim_t + pm.position.x, 7.0) < delta * 1.5:
					pm.gesture(0.8)
	_door_hint_glow()

func _door_hint_glow() -> void:
	pass

# ------------------------------------------------------------------ timetable text
func next_class(m: float) -> Dictionary:
	for c in CLASSES:
		if m < float(c["end"]):
			return c
	return CLASSES[0]

func done_today(cid: String) -> bool:
	return ("%d:%s" % [clock.day, cid]) in state.flags["classes_done"]

func schedule_text() -> String:
	var lines := ["TODAY AT HARBOR STATE (summer term, first-years)"]
	for c in CLASSES:
		var mark := "✔" if done_today(c["id"]) else ("NOW" if class_window(c, clock.minute) and clock.minute >= float(c["start"]) else "")
		lines.append("%02d:%02d-%02d:%02d  %s  ·  %s  %s" % [int(c["start"]) / 60, int(c["start"]) % 60, int(c["end"]) / 60, int(c["end"]) % 60, c["title"], DOORS[c["room"]]["title"], mark])
	lines.append("10:00-11:00  Summer Writing Workshop  ·  online, from your PC")
	lines.append("13:00-18:00  Student Union hearing (Learning Commons)  ·  when it's posted")
	return "\n".join(lines)

func hud_text() -> String:
	var m := clock.minute
	var c := next_class(m)
	var s := "Credits %d · Dive license: %s" % [credits(), license_name()]
	if m < float(CLASSES[CLASSES.size() - 1]["end"]):
		if class_window(c, m) and m >= float(c["start"]):
			s += " · IN SESSION: %s (%s)" % [c["title"].split(":")[0], DOORS[c["room"]]["title"]]
		else:
			s += " · next class %02d:%02d %s" % [int(c["start"]) / 60, int(c["start"]) % 60, c["title"].split(":")[0]]
	return s

# ------------------------------------------------------------------ credits + license
func credits() -> int:
	return int(state.flags.get("credits", 0))

func license_tier() -> int:
	var c := credits()
	return 2 if c >= FULL_AT else (1 if c >= CADET_AT else 0)

func license_name() -> String:
	return ["TRAINEE", "CADET", "FULL DIVER"][license_tier()]

## Add credits once per key. Returns true if it counted. Announces license upgrades.
func award(n: int, reason: String, key: String) -> bool:
	var keys: Array = state.flags["credit_keys"]
	if key in keys:
		return false
	keys.append(key)
	var before := license_tier()
	state.flags["credits"] = credits() + n
	log_events.append(["credit", n, reason, credits()])
	if license_tier() > before:
		_license_up()
	else:
		main.toast("Credit earned · " + reason)
	refresh_dive_board()
	return true

func _license_up() -> void:
	log_events.append(["license", license_name()])
	if ResourceLoader.exists("res://audio/sfx/hearing/bus_saved.ogg"):
		main.amb.play("res://audio/sfx/hearing/bus_saved.ogg")
	if license_tier() == 1:
		main.say("DIVE LAB", "LICENSE UPGRADE: CADET. Pixel Arcade's Neon Joust is open to you. Bram has already scuffed your name tag.")
	else:
		main.say("DIVE LAB", "LICENSE UPGRADE: FULL DIVER. Aethermoor is open. Polly says bring a wrist clock and better jokes.")

func refresh_dive_board() -> void:
	if not rooms.has("dive"):
		return
	var b: Label3D = rooms["dive"].get("board")
	if b == null:
		return
	var t := "DIVE LICENSE · %s\ncredits %d\n\n" % [license_name(), credits()]
	t += "TRAINEE  · Training Room (sim)  ✔\n"
	t += "CADET (%d)  · Pixel Arcade: Neon Joust  %s\n" % [CADET_AT, "✔" if license_tier() >= 1 else "locked"]
	t += "FULL DIVER (%d)  · Aethermoor  %s\n" % [FULL_AT, "✔" if license_tier() >= 2 else "locked"]
	t += "SOPHOMORE  · Spirewater League  (next year!)"
	b.text = t

# ------------------------------------------------------------------ enter / exit
func enter(id: String) -> void:
	var info: Dictionary = rooms[id]
	var d: Vector3 = DOORS[id]["door"]
	_return_pos = d + Vector3(0, 0.15, 1.6)
	main.fade_flash()
	for k in rooms:
		rooms[k]["node"].visible = (k == id)
	current = id
	var o: Vector3 = info["origin"]
	player.stand_up(o + info["spawn"])
	player.yaw = 0.0
	player.model.rotation.y = PI
	log_events.append(["enter", id, clock.minute])
	main.amb.play("res://audio/ui_blip.wav")
	match id:
		"dive":
			main.say("BRAM", ["Welcome to the Dive Lab. Rigs on the left, regrets on the right.", "License first, then headset. Them's the rules. I didn't make them. I did laminate them."][clock.day % 2])
		"library":
			main.say("LIBRARIAN", "Shh. (Welcome.) The Six Tongues shelf is at the back. The carrels are for studying, allegedly.")
		"counselor":
			if door_open("counselor") and clock.minute >= 600.0 and clock.minute < 1020.0:
				main.say("DR. SANDFORSON", "Come in. The couch is less judgmental than it looks.")
			else:
				main.say("NOTE ON THE DESK", "Back at 10:00. The cactus is in charge. Please do not tell the cactus your secrets.")
		_:
			var c := _class_in(id)
			if not c.is_empty() and class_window(c, clock.minute):
				main.toast("%s · %02d:%02d-%02d:%02d · your seat is the one with the gold square" % [c["title"], int(c["start"]) / 60, int(c["start"]) % 60, int(c["end"]) / 60, int(c["end"]) % 60])

func exit_room() -> void:
	if current == "":
		return
	log_events.append(["exit", current, clock.minute])
	rooms[current]["node"].visible = false
	current = ""
	main.fade_flash()
	player.stand_up(_return_pos)
	player.yaw = PI
	player.model.rotation.y = 0.0

## After loading a save made inside a room.
func sync_after_load() -> void:
	var p := player.global_position
	current = ""
	for k in rooms:
		var o: Vector3 = rooms[k]["origin"]
		var inside := absf(p.x - o.x) < 30.0 and absf(p.z - o.z) < 30.0
		rooms[k]["node"].visible = inside
		if inside:
			current = k
			_return_pos = DOORS[k]["door"] + Vector3(0, 0.15, 1.6)

func _class_in(room: String) -> Dictionary:
	var best := {}
	for c in CLASSES:
		if c["room"] == room:
			if class_window(c, clock.minute):
				return c
			if best.is_empty() or float(c["start"]) > clock.minute:
				best = c
	return best

# ------------------------------------------------------------------ focus / interact
func focus(p: Vector3) -> Array:
	if in_class != "":
		return []
	if current == "":
		for id in DOORS:
			var d: Vector3 = DOORS[id]["door"]
			if Vector2(p.x - d.x, p.z - (d.z + 0.6)).length() < 1.6 and absf(p.y - d.y) < 2.5:
				if door_open(id):
					return ["academy:enter:" + id, "[E] go into the %s" % DOORS[id]["title"]]
				var o: Array = DOORS[id]["open"]
				return ["academy:locked:" + id, "%s · closed (opens %02d:00)" % [DOORS[id]["title"], int(o[0]) / 60]]
		return []
	var info: Dictionary = rooms[current]
	var o: Vector3 = info["origin"]
	var lp := p - o
	if Vector2(lp.x - info["exit"].x, lp.z - info["exit"].z).length() < 1.4:
		return ["academy:exit", "[E] leave the %s" % DOORS[current]["title"]]
	var seat: Vector3 = info["seats"][int(info["player_seat"])]
	if current == "dive":
		for ri in info["rigs"].size():
			var rp: Vector3 = info["rigs"][ri]
			if Vector2(lp.x - rp.x, lp.z - rp.z).length() < 1.2:
				return ["academy:rig", "[E] lie back in Rig %d (Dive license: %s)" % [ri + 1, license_name()]]
		if Vector2(lp.x - info["prof"].x, lp.z - info["prof"].z).length() < 2.0:
			return ["academy:bram", "[E] talk to Bram"]
		if lp.z < -4.6 and absf(lp.x) < 3.0:
			return ["academy:board", "[E] read the license board"]
		return []
	if current == "counselor":
		if Vector2(lp.x - seat.x, lp.z - seat.z).length() < 1.5:
			var here := clock.minute >= 600.0 and clock.minute < 1020.0
			return ["academy:counsel", "[E] sit and talk with Dr. Sandforson" if here else "[E] sit on the couch (she's out)"]
		return []
	if current == "library":
		var cr: Vector3 = info["carrel"]
		if Vector2(lp.x - cr.x, lp.z - cr.z).length() < 1.6:
			return ["academy:study", "[E] study at a carrel (20 min)"]
		var ts: Vector3 = info["tongues_shelf"]
		if Vector2(lp.x - ts.x, lp.z - ts.z).length() < 1.6:
			return ["academy:tongues", "[E] browse the Six Tongues shelf"]
	if Vector2(lp.x - seat.x, lp.z - seat.z).length() < 1.3:
		var c := _class_in(current)
		if not c.is_empty() and class_window(c, clock.minute) and clock.minute < float(c["end"]) - 10.0:
			if done_today(c["id"]):
				return ["academy:seat_done", "You've had today's %s. Same time tomorrow." % c["title"].split(":")[0]]
			return ["academy:seat", "[E] take your seat · %s" % c["title"]]
		if not c.is_empty():
			return ["academy:seat_idle", "[E] sit (no class now · next here: %02d:%02d)" % [int(c["start"]) / 60, int(c["start"]) % 60]]
	return []

func interact(key: String) -> void:
	var parts := key.split(":")
	match parts[1]:
		"enter":
			enter(parts[2])
		"locked":
			main.say("DOOR", ["Locked. A sticky note says: 'Even Hermes takes nights off.'", "Locked. Through the glass, a mop leans on a chair like it owns the place."][clock.day % 2])
		"exit":
			exit_room()
		"seat":
			attend(_class_in(current)["id"])
		"seat_idle":
			main.say("JULES", "Empty room, front-row seat. This is the most academic I've ever felt.")
		"seat_done":
			pass
		"study":
			study()
		"tongues":
			main.say("SHELF", "The Six Tongues Protocol, Book One. A raven in a graduation cap on the spine. Someone left a bookmark at 'cold coffee'. Relatable.")
		"counsel":
			counsel()
		"bram":
			bram_talk()
		"board":
			main.say("LICENSE BOARD", "%s · %d credits. CADET at %d, FULL DIVER at %d. Credits come from classes, the workshop, the Python lab and the hearing." % [license_name(), credits(), CADET_AT, FULL_AT])
		"rig":
			if main.dive:
				main.dive.open_menu()
			else:
				main.say("BRAM", "Rigs are calibrating. Give me a minute. Or a week.")

func _ask(kind: String, title: String, opts: Array) -> void:
	_menu_kind = kind
	main.beats._ask("academy", title, opts)

func on_choice(i: int) -> void:
	match _menu_kind:
		"class":
			picked.emit(i)
		"counsel":
			_counsel_choice(i)
		"bram":
			_bram_choice(i)
		"dive":
			main.dive.on_choice(i)

# ------------------------------------------------------------------ a class
var auto_answers: Array = []   # tests/clip: list of option indexes (in shown order) to pick
var _shown_right := 0

func attend(cid: String) -> void:
	var c := class_by_id(cid)
	if c.is_empty() or in_class != "":
		return
	in_class = cid
	var info: Dictionary = rooms[c["room"]]
	var seat: Vector3 = info["origin"] + info["seats"][int(info["player_seat"])]
	player.sit_at(seat, PI)
	if clock.minute < float(c["start"]):
		main.toast("You're early. %s starts on the dot: %02d:%02d." % [c["prof"], int(c["start"]) / 60, int(c["start"]) % 60])
		clock.minute = float(c["start"])
		clock.apply()
	var late := clock.minute > float(c["start"]) + 10.0
	clock.paused = true
	main.beats.mode = "class"
	log_events.append(["class_start", cid, clock.minute])
	var board: Label3D = info.get("board")
	if board:
		board.text = c["title"].replace(": ", ":\n")
	if late:
		await _say(c["prof"], "Ah, %s. Fashionably late. The minotaur noticed." % "Jules")
	for l in c["intro"]:
		await _say(c["prof"], l)
	var is_math: bool = c["kind"] == "math98"
	var bank: Array = MathClass.bank() if is_math else (PY_Q if c["kind"] == "python" else (MACHINE_Q if c["kind"] == "machines" else ESSAY_Q))
	var right := 0
	var second_try := int(state.flags.get("studied_day", 0)) == clock.day
	var nq := 2 if is_math else 3       # MATH 98: two items, one right is a pass (never gates the evening)
	var sat_at := clock.minute
	for r in nq:
		var q: Array = bank[(clock.day * 3 + r) % bank.size()] if not is_math else bank[r % bank.size()]
		if is_math:
			math_ui.show_item(q[4])
		var opts: Array = q[1]
		var order := [0, 1, 2]
		var rot := (clock.day + r) % 3
		order = order.slice(rot) + order.slice(0, rot)
		var shown := []
		for o in order:
			shown.append(opts[o])
		var title: String = q[0] if c["kind"] != "machines" else "Which machine compiles to this Python?\n    " + str(q[0]).replace("\n", "\n    ")
		if board:
			board.text = str(q[0]) if c["kind"] != "essay" else str(q[0]).left(60)
		var got := await _ask_q("Q%d/%d · %s" % [r + 1, nq, title], shown)
		var ok: bool = order[got] == 0
		if not ok and second_try:
			second_try = false
			await _say(c["prof"], "Mm. You studied, didn't you? I can tell. One more go.")
			got = await _ask_q("Q%d/%d (second try) · %s" % [r + 1, nq, title], shown)
			ok = order[got] == 0
		if is_math:
			math_ui.mark(ok)
		if ok:
			right += 1
			main.amb.play("res://audio/sfx/lab/lab_check_pass_soft.ogg")
			await _say(c["prof"], q[2] if q.size() > 2 else ["Correct. The class claps politely.", "Right. Even the minotaur nods.", "Yes. Write that down. Or don't, I'm not your mom."][r])
		else:
			await _say(c["prof"], q[3] if q.size() > 3 else "Not quite: it's \"%s\". Good guess, though. Bold. Wrong, but bold." % opts[0])
	var passed := right >= (1 if is_math else 2)
	# The latest marked paper is available in Pause, even after a failed attempt.
	var scores: Dictionary = state.flags.get("class_scores", {})
	scores[cid] = {"right": right, "total": nq, "day": clock.day, "passed": passed}
	state.flags["class_scores"] = scores
	state.flags["classes_done"].append("%d:%s" % [clock.day, cid])
	log_events.append(["class_end", cid, right])
	var prof_name := "Prof. Izack Thorne" if is_math else Meters.nice_name(str(c["prof"]))
	if is_math:
		math_ui.hide_panel()
		Meters.saw(state, "Prof. Izack Thorne", "MATH 98. Rise over run, %d of 2." % right)
	else:
		Meters.saw(state, Meters.nice_name(str(c["prof"])), "%s, %d of 3." % [str(c["title"]).split(":")[0], right])
	# Phase 1: a class costs Energy (core_loop.md: morning class -10) and the prof remembers how it went
	Needs.add(state, "energy", -10.0)
	NpcMemory.tag(state, prof_name, ("class_pass:" if passed else "class_fail:") + cid)
	if passed:
		await _say(c["prof"], ("%d out of %d. That's a pass. Credit's on your record. Go, be insufferable about it." % [right, nq]) if not is_math else ("%d of 2. Rise over run, done. Credit's on your record, and Bram gets a note: quick Rise-Step." % right))
		if award(1, c["title"].split(":")[0], "class:%d:%s" % [clock.day, cid]):
			MacroSkills.record(state, "class_pass", clock.day, cid)
	else:
		await _say(c["prof"], "%d out of %d. Not today, but you showed up, and showing up is most of a degree. Same time tomorrow." % [right, nq])
	if is_math:
		_math_result(passed)
	Meters.add_time(state, "Class", maxf(0.0, float(c["end"]) - sat_at))
	# fixed clock: the class ends on time, however long it took
	clock.minute = float(c["end"])
	clock.apply()
	clock.paused = false
	main.place_npcs()
	main.beats.mode = ""
	in_class = ""
	player.stand_up(seat + Vector3(0, 0.1, 0.9))
	main.toast("Class over at %02d:%02d sharp (fixed clock). %s" % [int(c["end"]) / 60, int(c["end"]) % 60, "Next: " + next_class(clock.minute)["title"].split(":")[0] if clock.minute < 1010.0 else "That's the day's last class."])

var time_scale := 1.0
var math_ui: MathClass

## MATH 98 outcome: pass = quick Rise-Step + Rule-keeper +1; fail = the long Rise-Step. Never gates.
func _math_result(passed: bool) -> void:
	var sk: Array = state.flags.get("dive_skills", [])
	sk.erase("rise_step")
	sk.erase("rise_step_long")
	sk.append("rise_step" if passed else "rise_step_long")
	state.flags["dive_skills"] = sk
	state.flags["math98_day"] = Meters.day(state)
	state.flags["math98_passed"] = passed
	if passed:
		Meters.deed(state, "math_pass", 0, -1, "You showed up and did the math.")
	log_events.append(["math98", passed])

func _say(who: String, line: String) -> void:
	main.say(who, line)
	var t := 0.0
	var dur := clampf(1.2 + line.length() * 0.035, 1.6, 4.5) * time_scale
	while t < dur:
		await get_tree().process_frame
		t += get_process_delta_time()

func _ask_q(title: String, opts: Array) -> int:
	_ask("class", title, opts)
	if not auto_answers.is_empty():
		var a: int = auto_answers.pop_front()
		get_tree().create_timer(0.6 * time_scale + 0.05).timeout.connect(func(): main.beats.menu.pick(a))
	var i: int = await picked
	return i

# ------------------------------------------------------------------ library, counselor, Bram
func study() -> void:
	main.fade_flash()
	clock.advance(20.0)
	main.place_npcs()
	state.flags["studied_day"] = clock.day
	MacroSkills.record(state, "study", clock.day)
	main.toast("Studied for 20 minutes. Next class today, your first wrong answer gets a second try.")
	main.say("JULES", ["Okay. Loops. Loops are just carousels with opinions.", "Claim, evidence, so what. Claim, evidence, so what."][clock.day % 2])

func counsel() -> void:
	var info: Dictionary = rooms["counselor"]
	player.sit_at(info["origin"] + info["seats"][0], 0.0)
	if not (clock.minute >= 600.0 and clock.minute < 1020.0):
		main.say("JULES", "Nice couch. The cactus and I are having a moment.")
		get_tree().create_timer(2.5).timeout.connect(func(): player.stand_up(info["origin"] + info["spawn"]))
		return
	_ask("counsel", "DR. SANDFORSON: \"So. What brings you in?\"", [
		"Classes are a lot. Credits, licenses, everyone's faster than me.",
		"I used to break into things. Now I'm supposed to be the good guy.",
		"Honestly? Just saying hi.",
		"Never mind (get up)"])

func _counsel_choice(i: int) -> void:
	var info: Dictionary = rooms["counselor"]
	state.flags["counselor_visits"] = int(state.flags["counselor_visits"]) + 1
	match i:
		0:
			main.say("DR. SANDFORSON", "Credits aren't a race. They're a ladder, and you're allowed to stand on a rung and look around. Also: eat something with a peel today.")
		1:
			main.say("DR. SANDFORSON", "Knowing how locks work isn't the problem. Who you open doors for is the whole question. Sounds like you already know which side you're on.")
		2:
			main.say("DR. SANDFORSON", "Hi. That counts. People think you need a crisis to come in. You just need a door. This one's open.")
		_:
			pass
	if i != 3 and int(state.flags["counselor_visits"]) == 1:
		main.toast("Dr. Sandforson's door is open 10:00-17:00. No credits, no grades. Just a couch.")
	get_tree().create_timer(3.0 if i != 3 else 0.2).timeout.connect(func(): player.stand_up(info["origin"] + info["spawn"]))

func bram_talk() -> void:
	_ask("bram", "BRAM: \"What do you need, Trainee?\"" if license_tier() == 0 else "BRAM: \"%s! What can I break for you?\"" % license_name().capitalize(), [
		"How do I unlock full Dives?",
		"What's a Dive, exactly?",
		"Nothing, just admiring the rigs"])

func _bram_choice(i: int) -> void:
	match i:
		0:
			main.say("BRAM", "Credits. Pass classes, do the workshop, the Python lab, the hearing. %d for CADET, %d for FULL DIVER. You've got %d. No, I can't 'just flip a switch'. I tried. The switch filed a complaint." % [CADET_AT, FULL_AT, credits()])
		1:
			main.say("BRAM", "You lie back, the halo hums, and you're in a made-up world in first person. Pulse tags, pixel avatars, nobody gets hurt. Log out's one tap away, always.")
		_:
			main.say("BRAM", "They're beautiful, aren't they. Rig 3 squeaks. Rig 3 has a personality.")
