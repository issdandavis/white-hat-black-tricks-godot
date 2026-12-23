class_name Gadgets
extends Node
## Dec 16: unlockable concept devices, Bully chemistry-set style. Data: res://data/gadgets.json.
## First gadget: the Auto Page-Turning Book Scanner (Issac's open-hardware scanner concept).
##   Unlock: a parts crate + workbench in Jules's bedroom. [E] at the crate takes the next part for its
##   price (pawn-shop prices, paid from money). With all 6 parts, [E] at the bench builds it: the greybox
##   scanner appears on the bench and Handiness/Creativity ("build") is credited.
##   Use: [E] at the built scanner runs a short scan. Pages flip on their own; sometimes a page sticks and
##   the player taps [E] in time, or the camera check auto-retries with a "wiggle". Finishing a book adds a
##   Markdown note (read on CampusOS with "scans" / "scan N") and credits study XP once per book.
##   State: GameState.flags.gadgets (additive, saves with the game). HarborNet stays fictional/sandboxed.

const DATA := "res://data/gadgets.json"
const Y0 := WorldBuilder.FLOOR_Y
const BENCH := Vector3(-5.52, Y0, -12.35)     # bedroom, west wall between the desk and the pegboard (clear of the bed + unpacking spots)
const CRATE := Vector3(-5.52, Y0, -10.75)
const REACH := 1.25
const PAGE_S := 0.75          # seconds per normal page
const STUCK_WINDOW := 1.3    # seconds to tap before the camera auto-wiggles
const WIGGLE_S := 0.6

var main: Node
var defs: Array = []
var root: Node3D
var bench: Node3D
var crate: Node3D
var scanner: Node3D
var parts_on_bench: Node3D
var arm: Node3D
var wheel: Node3D
var page: Node3D
var cradle: Node3D
var led_mat: StandardMaterial3D
var blower_puffs: Array = []

# scan minigame
var is_open := false
var book := {}
var rng := RandomNumberGenerator.new()
var seed_used := 0
var page_i := 0
var t := 0.0
var phase := ""              # flip | stuck | wiggle | done
var stuck_plan: Array = []   # per page: will it stick?
var tapped: Array = []       # player freed it in time
var wiggled: Array = []
var log_events: Array = []
var anim_t := 0.0
var result := {}

var layer: CanvasLayer
var ui: Control
var ui_title: Label
var ui_counter: Label
var ui_status: Label
var ui_bar: ColorRect
var ui_bar_fill: ColorRect

func setup(m: Node) -> Gadgets:
	main = m
	name = "Gadgets"
	var d = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	defs = d.get("gadgets", []) if d is Dictionary else []
	root = Node3D.new()
	root.name = "Gadgets"
	var apt: Node = main.world.root.find_child("JulesApartment", true, false)
	(apt if apt else main.world.root).add_child(root)
	_build_bench()
	_build_ui()
	sync()
	return self

func def(id: String) -> Dictionary:
	for g in defs:
		if str(g.get("id", "")) == id:
			return g
	return {}

# ---------- saved state ----------
static func state_of(st: GameState) -> Dictionary:
	var g = st.flags.get("gadgets", null)
	if typeof(g) != TYPE_DICTIONARY:
		g = {"parts": {}, "built": [], "scans": []}
		st.flags["gadgets"] = g
	for k in ["parts", "built", "scans"]:
		if not g.has(k):
			g[k] = {} if k == "parts" else []
	return g

func parts_have(id := "book_scanner") -> Array:
	var p: Dictionary = state_of(main.state)["parts"]
	var a = p.get(id, [])
	return a if typeof(a) == TYPE_ARRAY else []

func is_built(id := "book_scanner") -> bool:
	return id in state_of(main.state)["built"]

func next_part(id := "book_scanner") -> Dictionary:
	var have := parts_have(id)
	for p in def(id).get("parts", []):
		if not str(p["id"]) in have:
			return p
	return {}

## Buy/collect the next missing part. Returns a result dict.
func take_part(id := "book_scanner") -> Dictionary:
	if is_built(id):
		return {"ok": false, "why": "built"}
	var p := next_part(id)
	if p.is_empty():
		return {"ok": false, "why": "all_parts"}
	var price := int(p.get("price", 0))
	if main.state.money < price:
		main.toast("Need $%d for the %s (you have $%d)." % [price, p["name"], main.state.money])
		return {"ok": false, "why": "money", "part": p["id"]}
	Meters.money(main.state, "Scanner part: " + str(p["name"]), -price)
	var g := state_of(main.state)
	var have: Array = parts_have(id).duplicate()
	have.append(str(p["id"]))
	g["parts"][id] = have
	var total: int = def(id).get("parts", []).size()
	main.toast("Got the %s (-$%d). Scanner parts %d/%d." % [p["name"], price, have.size(), total])
	sync()
	return {"ok": true, "part": p["id"], "have": have.size()}

func build(id := "book_scanner") -> Dictionary:
	if is_built(id):
		return {"ok": false, "why": "built"}
	if not next_part(id).is_empty():
		main.toast("Missing parts: get them from the crate.")
		return {"ok": false, "why": "parts"}
	state_of(main.state)["built"].append(id)
	var raised: Array = MacroSkills.record(main.state, "build", main.clock.day, id)
	main.toast("Built the %s! Blower, friction wheel, V-cradle, camera and LEDs: all wired. [E] to scan a book." % def(id).get("name", id)
		+ ("  Skill up: " + ", ".join(raised) if not raised.is_empty() else ""))
	main.amb.play("res://audio/ui_blip.wav")
	sync()
	return {"ok": true, "raised": raised}

func scans() -> Array:
	return state_of(main.state)["scans"]

# ---------- interaction ----------
func focus(p: Vector3) -> Array:
	if is_open or absf(p.y - Y0) > 2.0:
		return []
	if main.interiors and main.interiors.current != "":
		return []
	if p.distance_to(CRATE + Vector3(0, 0.3, 0)) < REACH and not is_built():
		var np := next_part()
		if np.is_empty():
			return ["gadget:crate", "All scanner parts collected. Build it at the bench."]
		return ["gadget:crate", "[E] take the %s from the parts crate ($%d)  ·  parts %d/%d" % [np["name"], int(np["price"]), parts_have().size(), def("book_scanner").get("parts", []).size()]]
	if p.distance_to(BENCH + Vector3(0.7, 0.3, 0)) < REACH:
		if is_built():
			return ["gadget:scan", "[E] scan a book with the Book Scanner"]
		var have := parts_have().size()
		var total: int = def("book_scanner").get("parts", []).size()
		if have >= total:
			return ["gadget:build", "[E] build the Book Scanner at the workbench"]
		return ["gadget:bench", "Workbench: Book Scanner kit (%d/%d parts). Parts are in the crate." % [have, total]]
	return []

func interact(key: String) -> void:
	match key:
		"gadget:crate":
			var r := take_part()
			if not bool(r["ok"]) and r.get("why", "") == "all_parts":
				main.toast("Every part is here. Build it at the bench.")
		"gadget:build":
			build()
		"gadget:bench":
			main.say("JULES", "A page-turning scanner. Blower to flutter the edges, a silicone wheel to turn one page at a time.")
		"gadget:scan":
			start_scan()

func sync_after_load() -> void:
	if is_open:
		close()
	sync()

func sync() -> void:
	if scanner:
		scanner.visible = is_built()
	if parts_on_bench:
		parts_on_bench.visible = not is_built()
		var n := parts_have().size()
		var kids := parts_on_bench.get_children()
		for i in kids.size():
			(kids[i] as Node3D).visible = i < n
	if crate:
		crate.visible = not is_built()

# ---------- scan minigame ----------
func next_book(id := "book_scanner") -> Dictionary:
	var books: Array = def(id).get("books", [])
	if books.is_empty():
		return {}
	var done := []
	for s in scans():
		done.append(str(s.get("book", "")))
	for b in books:
		if not str(b["id"]) in done:
			return b
	return books[scans().size() % books.size()]

func start_scan(seed_ := -1, b := {}) -> bool:
	if is_open or not is_built():
		return false
	book = b if not b.is_empty() else next_book()
	if book.is_empty():
		return false
	seed_used = seed_ if seed_ >= 0 else int(main.clock.day) * 1000 + int(main.clock.minute) * 7 + scans().size() * 31 + 1216
	rng.seed = seed_used
	var n := int(book.get("pages", 10))
	var chance := float(def("book_scanner").get("stick_chance", 0.3))
	stuck_plan = []
	for i in n:
		stuck_plan.append(rng.randf() < chance)
	tapped = []
	wiggled = []
	log_events = [["start", book["id"], seed_used]]
	page_i = 0
	t = 0.0
	phase = "flip"
	result = {}
	is_open = true
	main.player.frozen = true
	ui.visible = true
	_ui_refresh()
	return true

## Advance the scan by dt seconds (physics). Deterministic for a given seed and tap times.
func step(dt: float) -> void:
	if not is_open:
		return
	anim_t += dt
	_animate()
	if phase == "done":
		t += dt
		if t > 2.5 and not automation_scripted():
			close()
		return
	t += dt
	match phase:
		"flip":
			if t >= PAGE_S:
				t -= PAGE_S
				if bool(stuck_plan[page_i]):
					phase = "stuck"
					log_events.append(["stuck", page_i + 1])
				else:
					_turn_page("ok")
		"stuck":
			if t >= STUCK_WINDOW:
				phase = "wiggle"
				t = 0.0
				wiggled.append(page_i + 1)
				log_events.append(["auto_wiggle", page_i + 1])
		"wiggle":
			if t >= WIGGLE_S:
				t = 0.0
				_turn_page("wiggle")
	_ui_refresh()

func automation_scripted() -> bool:
	return main.automation_on() or main.agent_bridge_on() or bool(main.get_meta("gadgets_test", false))

## The action tap ([E] / pad X / touch Interact).
func tap() -> void:
	if not is_open:
		return
	if phase == "done":
		close()
		return
	if phase == "stuck":
		tapped.append(page_i + 1)
		log_events.append(["tap_freed", page_i + 1])
		t = 0.0
		_turn_page("tap")
	elif phase == "wiggle":
		pass
	else:
		log_events.append(["tap_early", page_i + 1])

func _turn_page(how: String) -> void:
	page_i += 1
	log_events.append(["page", page_i, how])
	phase = "flip"
	if page_i >= int(book.get("pages", 10)):
		_finish()

func _finish() -> void:
	phase = "done"
	t = 0.0
	var bid := str(book["id"])
	var already := false
	for s in scans():
		if str(s.get("book", "")) == bid:
			already = true
	var raised: Array = []
	if not already:
		scans().append({"book": bid, "title": str(book["title"]), "pages": page_i, "day": main.clock.day,
			"taps": tapped.size(), "wiggles": wiggled.size()})
		raised = MacroSkills.record(main.state, "study", main.clock.day, "scan_" + bid)
	result = {"book": bid, "pages": page_i, "taps": tapped.size(), "wiggles": wiggled.size(), "new": not already,
		"raised": raised, "hash": scan_hash()}
	main.toast("Scanned '%s': %d pages, %d freed by hand, %d camera wiggles.%s" % [book["title"], page_i, tapped.size(), wiggled.size(),
		("  Note saved on CampusOS (type: scans)." if not already else "  (already in your scans)")])
	_ui_refresh()

func scan_hash() -> String:
	return JSON.stringify(log_events).md5_text()

func close() -> void:
	if not is_open:
		return
	is_open = false
	ui.visible = false
	main.player.frozen = false
	if page:
		page.rotation.z = 0.0
	if arm:
		arm.rotation.z = 0.0

func _physics_process(delta: float) -> void:
	if not is_open:
		# idle life: LEDs breathe when built
		if scanner and scanner.visible and led_mat:
			anim_t += delta
			led_mat.emission_energy_multiplier = 1.4 + 0.4 * sin(anim_t * 2.0)
		return
	if Input.is_action_just_pressed("interact"):
		tap()
	elif Input.is_action_just_pressed("pause_game"):
		close()
		get_viewport().set_input_as_handled()
	step(delta)

# ---------- CampusOS ----------
static func markdown(b: Dictionary, s: Dictionary) -> String:
	var out := "# %s\n\n_Scanned with the Auto Page-Turning Book Scanner · %d pages · day %d_\n" % [b.get("title", "?"), int(s.get("pages", 0)), int(s.get("day", 0))]
	out += "_Local OCR → Markdown · indexed by chapter for the CampusOS agent (sandbox)_\n\n## Contents\n"
	var chs: Array = b.get("chapters", [])
	for c in chs:
		out += "- %s\n" % c[0]
	out += "\n"
	for c in chs:
		out += "## %s\n\n%s\n\n" % [c[0], c[1]]
	return out

func scans_text(which := "") -> Array:
	var lines: Array = []
	var list := scans()
	if list.is_empty():
		return ["  No scanned books yet. Build the Book Scanner in your room and scan one."]
	if which == "":
		lines.append("  [color=#ffd84a]SCANNED BOOKS[/color]  (scan N opens one, scan N 2 opens chapter 2)")
		for i in list.size():
			lines.append("  %d. %s  [color=#888](%d pages)[/color]" % [i + 1, list[i].get("title", "?"), int(list[i].get("pages", 0))])
		return lines
	var idx := int(which) - 1
	if idx < 0 or idx >= list.size():
		return ["  no scan %s" % which]
	var s: Dictionary = list[idx]
	var b := {}
	for bb in def("book_scanner").get("books", []):
		if str(bb["id"]) == str(s.get("book", "")):
			b = bb
	for l in markdown(b, s).split("\n"):
		lines.append("  " + l)
	return lines

# ---------- greybox ----------
func _mat(c: Color, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

func _box(parent: Node3D, size: Vector3, pos: Vector3, c: Color, emit := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = _mat(c, emit)
	mi.position = pos
	parent.add_child(mi)
	return mi

func _cyl(parent: Node3D, r: float, h: float, pos: Vector3, c: Color, axis := "y", emit := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	mi.mesh = cm
	mi.material_override = _mat(c, emit)
	mi.position = pos
	if axis == "x":
		mi.rotation.z = PI / 2
	elif axis == "z":
		mi.rotation.x = PI / 2
	parent.add_child(mi)
	return mi

func _label(parent: Node3D, text: String, pos: Vector3, c: Color) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 28
	l.pixel_size = 0.004
	l.modulate = c
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position = pos
	l.outline_size = 6
	parent.add_child(l)

func _build_bench() -> void:
	var wood := Color(0.5, 0.36, 0.22)
	bench = Node3D.new()
	bench.name = "GadgetBench"
	bench.position = BENCH
	root.add_child(bench)
	_box(bench, Vector3(1.1, 0.06, 0.6), Vector3(0, 0.86, 0), wood)
	for dx in [-0.48, 0.48]:
		for dz in [-0.24, 0.24]:
			_box(bench, Vector3(0.06, 0.84, 0.06), Vector3(dx, 0.42, dz), wood.darkened(0.2))
	_box(bench, Vector3(1.0, 0.03, 0.5), Vector3(0, 0.25, 0), wood.darkened(0.1))
	_label(bench, "WORKBENCH", Vector3(0, 1.75, 0), Color(1.0, 0.85, 0.4))
	# pegboard on the partition wall side
	_box(bench, Vector3(0.03, 0.7, 0.9), Vector3(-0.27, 1.45, 0), Color(0.75, 0.62, 0.42))
	bench.rotation.y = PI / 2   # long side along the west wall; the open side faces +X into the room

	crate = Node3D.new()
	crate.name = "GadgetPartsCrate"
	crate.position = CRATE
	crate.rotation.y = PI / 2
	root.add_child(crate)
	_box(crate, Vector3(0.55, 0.4, 0.45), Vector3(0, 0.2, 0), Color(0.72, 0.55, 0.32))
	_box(crate, Vector3(0.57, 0.03, 0.47), Vector3(0, 0.41, 0), Color(0.6, 0.44, 0.25))
	_label(crate, "PARTS CRATE\nscanner kit", Vector3(0, 0.75, 0), Color(0.8, 1.0, 0.5))

	# loose parts laid out on the bench before the build
	parts_on_bench = Node3D.new()
	bench.add_child(parts_on_bench)
	var pc := [Color(0.3, 0.3, 0.35), Color(0.2, 0.4, 0.8), Color(0.85, 0.85, 0.9), Color(0.1, 0.1, 0.12), Color(1.0, 0.95, 0.7), Color(0.1, 0.5, 0.25)]
	for i in 6:
		_box(parts_on_bench, Vector3(0.12, 0.06, 0.1), Vector3(-0.42 + i * 0.17, 0.92, 0.05), pc[i])

	_build_scanner()

func _build_scanner() -> void:
	scanner = Node3D.new()
	scanner.name = "BookScanner"
	scanner.position = Vector3(0, 0.89, 0)
	bench.add_child(scanner)
	var frame := Color(0.85, 0.85, 0.88)
	var dark := Color(0.12, 0.12, 0.14)
	# base plate + microcontroller
	_box(scanner, Vector3(0.8, 0.03, 0.5), Vector3(0, 0.015, 0), dark)
	_box(scanner, Vector3(0.12, 0.015, 0.08), Vector3(0.3, 0.037, 0.19), Color(0.1, 0.5, 0.25))
	# self-leveling counterweighted V-cradle: pivot under the spine, two tilted plates, counterweight below
	cradle = Node3D.new()
	cradle.position = Vector3(0, 0.2, 0)
	scanner.add_child(cradle)
	_cyl(scanner, 0.015, 0.44, Vector3(0, 0.2, 0), Color(0.6, 0.6, 0.65), "z")
	for s in [-1.0, 1.0]:
		var pl := _box(cradle, Vector3(0.3, 0.015, 0.4), Vector3(s * 0.12, 0.04, 0), Color(0.35, 0.3, 0.28))
		pl.rotation.z = -s * deg_to_rad(28.0)
	_box(cradle, Vector3(0.05, 0.12, 0.05), Vector3(0, -0.1, 0), Color(0.45, 0.45, 0.5))
	_cyl(cradle, 0.045, 0.04, Vector3(0, -0.15, 0), Color(0.3, 0.3, 0.34))
	# the open book: left + right page stacks
	var lb := _box(cradle, Vector3(0.24, 0.03, 0.34), Vector3(-0.11, 0.075, 0), Color(0.95, 0.93, 0.86))
	lb.rotation.z = deg_to_rad(28.0)
	var rb := _box(cradle, Vector3(0.24, 0.03, 0.34), Vector3(0.11, 0.075, 0), Color(0.95, 0.93, 0.86))
	rb.rotation.z = -deg_to_rad(28.0)
	# turning page, hinged at the spine
	page = Node3D.new()
	page.position = Vector3(0, 0.1, 0)
	cradle.add_child(page)
	var pm := _box(page, Vector3(0.23, 0.004, 0.33), Vector3(0.115, 0, 0), Color(1, 0.98, 0.92))
	pm.rotation.z = -deg_to_rad(28.0)
	# wiper arm + silicone friction wheel (pivot at the back)
	arm = Node3D.new()
	arm.position = Vector3(0.3, 0.3, -0.2)
	scanner.add_child(arm)
	_box(arm, Vector3(0.025, 0.025, 0.3), Vector3(0, 0, 0.15), frame)
	wheel = _cyl(arm, 0.035, 0.05, Vector3(-0.02, -0.03, 0.28), Color(0.95, 0.55, 0.6), "x")
	_cyl(scanner, 0.03, 0.06, Vector3(0.3, 0.3, -0.22), Color(0.2, 0.4, 0.8), "z")   # servo
	# air-jet blower at the right edge with puffs
	_box(scanner, Vector3(0.1, 0.08, 0.1), Vector3(0.33, 0.1, 0.12), Color(0.25, 0.25, 0.3))
	_cyl(scanner, 0.012, 0.1, Vector3(0.27, 0.14, 0.08), Color(0.7, 0.7, 0.75), "x")
	for i in 3:
		var pf := _cyl(scanner, 0.012 + i * 0.006, 0.01, Vector3(0.2 - i * 0.03, 0.15, 0.06), Color(0.8, 0.95, 1.0), "x", 0.6)
		blower_puffs.append(pf)
	# camera mast over the book + USB camera
	_box(scanner, Vector3(0.03, 0.62, 0.03), Vector3(-0.36, 0.31, -0.2), frame)
	_box(scanner, Vector3(0.4, 0.03, 0.03), Vector3(-0.17, 0.61, -0.2), frame)
	_box(scanner, Vector3(0.07, 0.05, 0.06), Vector3(0.0, 0.58, -0.17), dark)
	_cyl(scanner, 0.018, 0.02, Vector3(0.0, 0.55, -0.17), Color(0.2, 0.3, 0.5))
	# LED strips on both sides of the mast arm, glowing down
	led_mat = _mat(Color(1.0, 0.97, 0.85), 1.6)
	for z in [-0.1, 0.1]:
		var led := _box(scanner, Vector3(0.34, 0.012, 0.02), Vector3(-0.02, 0.6, -0.2 + z * 1.6), Color(1, 1, 1))
		led.material_override = led_mat
	var light := SpotLight3D.new()
	light.position = Vector3(0, 0.58, -0.05)
	light.rotation_degrees = Vector3(-90, 0, 0)
	light.light_color = Color(1.0, 0.96, 0.85)
	light.light_energy = 2.0
	light.spot_range = 0.8
	light.spot_angle = 45.0
	scanner.add_child(light)
	scanner.visible = false

func _animate() -> void:
	if page == null:
		return
	var prog := clampf(t / PAGE_S, 0.0, 1.0) if phase == "flip" else 1.0
	var ang := 0.0
	match phase:
		"flip":
			ang = lerpf(0.0, 180.0 - 28.0, smoothstep(0.15, 0.95, prog)) if prog > 0.15 else 0.0
			arm.rotation.z = -deg_to_rad(18.0) * sin(prog * PI)
		"stuck":
			ang = 35.0 + 4.0 * sin(anim_t * 18.0)
			arm.rotation.z = -deg_to_rad(10.0)
		"wiggle":
			ang = 35.0 + 12.0 * sin(anim_t * 30.0)
			arm.rotation.z = deg_to_rad(8.0) * sin(anim_t * 30.0)
			cradle.rotation.z = deg_to_rad(3.0) * sin(anim_t * 30.0)
		"done":
			ang = 0.0
	if phase != "wiggle":
		cradle.rotation.z = deg_to_rad(2.0) * sin(float(page_i) * 0.7)   # self-leveling tilt as weight shifts
	page.rotation.z = deg_to_rad(ang)
	wheel.rotate_x(0.35 if phase != "stuck" else 0.05)
	for i in blower_puffs.size():
		(blower_puffs[i] as Node3D).visible = fmod(anim_t * 3.0 + i * 0.33, 1.0) < 0.6

# ---------- UI ----------
func _mk_label(pos: Vector2, size: int, c: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = Vector2(640, 40)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	l.add_theme_constant_override("outline_size", 6)
	ui.add_child(l)
	return l

func _build_ui() -> void:
	layer = CanvasLayer.new()
	layer.layer = 35
	main.add_child(layer)
	ui = Control.new()
	ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.visible = false
	layer.add_child(ui)
	var panel := ColorRect.new()
	panel.color = Color(0.02, 0.05, 0.08, 0.72)
	panel.position = Vector2(320, 540)
	panel.size = Vector2(640, 160)
	ui.add_child(panel)
	ui_title = _mk_label(Vector2(320, 546), 22, Color(0.6, 1.0, 0.9))
	ui_counter = _mk_label(Vector2(320, 578), 26, Color(1, 1, 1))
	ui_status = _mk_label(Vector2(320, 650), 22, Color(1.0, 0.85, 0.3))
	ui_bar = ColorRect.new()
	ui_bar.color = Color(0.2, 0.2, 0.25)
	ui_bar.position = Vector2(420, 622)
	ui_bar.size = Vector2(440, 16)
	ui.add_child(ui_bar)
	ui_bar_fill = ColorRect.new()
	ui_bar_fill.color = Color(0.4, 0.9, 1.0)
	ui_bar_fill.position = Vector2(420, 622)
	ui_bar_fill.size = Vector2(0, 16)
	ui.add_child(ui_bar_fill)

func _ui_refresh() -> void:
	if ui_title == null:
		return
	var n := int(book.get("pages", 10))
	ui_title.text = "BOOK SCANNER  ·  " + str(book.get("title", ""))
	ui_counter.text = "Page %d / %d     freed by hand %d     wiggles %d" % [page_i, n, tapped.size(), wiggled.size()]
	ui_bar_fill.size.x = 440.0 * float(page_i) / maxf(1.0, float(n))
	match phase:
		"stuck":
			ui_status.text = "PAGE STUCK!  Tap [E] to free it  (%.1fs)" % maxf(0.0, STUCK_WINDOW - t)
			ui_status.add_theme_color_override("font_color", Color(1.0, 0.45, 0.4))
		"wiggle":
			ui_status.text = "Camera check: page didn't turn. Auto-retry with a wiggle..."
			ui_status.add_theme_color_override("font_color", Color(1.0, 0.8, 0.3))
		"done":
			ui_status.text = "Scan complete · OCR → Markdown · saved on CampusOS (scans)   [E] close"
			ui_status.add_theme_color_override("font_color", Color(0.6, 1.0, 0.7))
		_:
			ui_status.text = "Blower fluttering edges · wheel turning pages · camera watching"
			ui_status.add_theme_color_override("font_color", Color(0.8, 0.9, 1.0))
