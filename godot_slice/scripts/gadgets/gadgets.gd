class_name Gadgets
extends Node
## Dec 16-17: unlockable concept devices, Bully chemistry-set style. Data: res://data/gadgets.json.
## Gadgets on Jules's dorm workbench:
##   1. book_scanner — Auto Page-Turning Book Scanner (collect 6 parts, build, scan books -> CampusOS notes).
##   2. chem_set     — Dorm Chemistry Set (collect 4 lab parts, build, timing minigame to brew harmless fun items).
##   State: GameState.flags.gadgets (additive, saves with the game). HarborNet stays fictional/sandboxed.

const DATA := "res://data/gadgets.json"
const Y0 := WorldBuilder.FLOOR_Y
const BENCH := Vector3(-5.52, Y0, -11.8)      # bedroom, west wall between the desk and the pegboard (clear of the bed + unpacking spots)
const CRATE := Vector3(-5.62, Y0, -10.92)     # parts crate on the floor south of the bench (clear of legs & unpacking boxes)
const REACH := 1.25
const CHEM_REACH := 1.05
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
var fan_blades: Node3D
var page: Node3D
var cradle: Node3D
var led_mat: StandardMaterial3D
var blower_puffs: Array = []

# chemistry set visuals
var chem_rig: Node3D
var flame: Node3D
var bubbles: Array = []
var brew_liq_mat: StandardMaterial3D

# shared minigame state (mode = "scan" | "brew")
var is_open := false
var mode := "scan"
var book := {}
var recipe := {}
var rng := RandomNumberGenerator.new()
var seed_used := 0
var page_i := 0
var t := 0.0
var phase := ""              # scan: flip | stuck | wiggle | done ; brew: timing | fizzle | done
var stuck_plan: Array = []
var tapped: Array = []
var wiggled: Array = []
var log_events: Array = []
var anim_t := 0.0
var result := {}

# chemistry timing state
var brew_step := 0
var brew_pos := 0.0
var brew_dir := 1.0
var brew_zone_a := 0.38
var brew_zone_b := 0.62
var brew_hits := 0
var brew_misses := 0
var brew_zones: Array = []

var layer: CanvasLayer
var ui: Control
var ui_title: Label
var ui_counter: Label
var ui_status: Label
var ui_bar: ColorRect
var ui_bar_fill: ColorRect
var ui_zone: ColorRect
var ui_cursor: ColorRect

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
		g = {"parts": {}, "built": [], "scans": [], "brews": []}
		st.flags["gadgets"] = g
	for k in ["parts", "built", "scans", "brews"]:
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
	var label := "Chem part: " if id == "chem_set" else "Scanner part: "
	Meters.money(main.state, label + str(p["name"]), -price)
	var g := state_of(main.state)
	var have: Array = parts_have(id).duplicate()
	have.append(str(p["id"]))
	g["parts"][id] = have
	var total: int = def(id).get("parts", []).size()
	var gname := "Chem kit" if id == "chem_set" else "Scanner parts"
	main.toast("Got the %s (-$%d). %s %d/%d." % [p["name"], price, gname, have.size(), total])
	sync()
	return {"ok": true, "part": p["id"], "have": have.size()}

func build(id := "book_scanner") -> Dictionary:
	if is_built(id):
		return {"ok": false, "why": "built"}
	if not next_part(id).is_empty():
		main.toast("Missing parts: get them at the workbench.")
		return {"ok": false, "why": "parts"}
	state_of(main.state)["built"].append(id)
	var xp_act := str(def(id).get("xp", {}).get("build", "build"))
	var raised: Array = MacroSkills.record(main.state, xp_act, main.clock.day, id)
	if id == "chem_set":
		main.toast("Built the %s! Glassware, burner, condenser and reagents ready. [E] to brew." % def(id).get("name", id)
			+ ("  Skill up: " + ", ".join(raised) if not raised.is_empty() else ""))
	else:
		main.toast("Built the %s! Blower, friction wheel, V-cradle, camera and LEDs: all wired. [E] to scan a book." % def(id).get("name", id)
			+ ("  Skill up: " + ", ".join(raised) if not raised.is_empty() else ""))
	main.amb.play("res://audio/ui_blip.wav")
	sync()
	return {"ok": true, "raised": raised}

func scans() -> Array:
	return state_of(main.state)["scans"]

func brews() -> Array:
	return state_of(main.state)["brews"]

# ---------- interaction ----------
func focus(p: Vector3) -> Array:
	if is_open or absf(p.y - Y0) > 2.0:
		return []
	if main.interiors and main.interiors.current != "":
		return []
	var bench_spot := BENCH + Vector3(0.7, 0.3, 0.0)
	var d_bench := p.distance_to(bench_spot)
	if d_bench >= REACH:
		return []
	if p.z > BENCH.z + 0.16:
		if is_built("chem_set"):
			return ["gadget:chem_brew", "[E] brew at the Chemistry Set"]
		var have_c := parts_have("chem_set").size()
		var tot_c: int = def("chem_set").get("parts", []).size()
		if tot_c > 0 and have_c >= tot_c:
			return ["gadget:chem_build", "[E] set up the Chemistry Set at the bench"]
		var npc := next_part("chem_set")
		if not npc.is_empty():
			return ["gadget:chem_part", "[E] buy %s ($%d)  ·  chem kit %d/%d" % [npc["name"], int(npc["price"]), have_c, tot_c]]
	if d_bench < REACH:
		if is_built("book_scanner"):
			return ["gadget:scan", "[E] scan a book with the Book Scanner"]
		var have := parts_have("book_scanner").size()
		var total: int = def("book_scanner").get("parts", []).size()
		if have >= total:
			return ["gadget:build", "[E] build the Book Scanner at the workbench"]
		var np := next_part("book_scanner")
		return ["gadget:part", "[E] take the %s from the parts crate ($%d)  ·  scanner kit %d/%d" % [np["name"], int(np["price"]), have, total]]
	return []

func interact(key: String) -> void:
	match key:
		"gadget:crate", "gadget:part":
			var r := take_part("book_scanner")
			if not bool(r["ok"]) and r.get("why", "") == "all_parts":
				main.toast("Every part is here. Build it at the bench.")
		"gadget:build":
			build("book_scanner")
		"gadget:bench":
			main.say("JULES", "A page-turning scanner and a dorm chem bench. Blower, glassware, and a Bunsen burner.")
		"gadget:scan":
			start_scan()
		"gadget:chem_part":
			var rc := take_part("chem_set")
			if not bool(rc["ok"]) and rc.get("why", "") == "all_parts":
				main.toast("All lab parts ready. Set up the Chemistry Set at the bench.")
		"gadget:chem_build":
			build("chem_set")
		"gadget:chem_brew":
			start_brew()

func sync_after_load() -> void:
	if is_open:
		close()
	sync()

func sync() -> void:
	if scanner:
		scanner.visible = is_built("book_scanner")
	if parts_on_bench:
		parts_on_bench.visible = not is_built("book_scanner")
		var n := parts_have("book_scanner").size()
		var kids := parts_on_bench.get_children()
		for i in kids.size():
			(kids[i] as Node3D).visible = i < n
	if crate:
		crate.visible = not is_built("book_scanner")
	if flame:
		flame.visible = is_built("chem_set")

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
	if is_open or not is_built("book_scanner"):
		return false
	book = b if not b.is_empty() else next_book()
	if book.is_empty():
		return false
	mode = "scan"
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

# ---------- chemistry brew minigame ----------
func next_recipe(id := "chem_set") -> Dictionary:
	var recs: Array = def(id).get("recipes", [])
	if recs.is_empty():
		return {}
	var done := []
	for br in brews():
		done.append(str(br.get("recipe", "")))
	for r in recs:
		if not str(r["id"]) in done:
			return r
	return recs[brews().size() % recs.size()]

func start_brew(seed_ := -1, r := {}) -> bool:
	if is_open or not is_built("chem_set"):
		return false
	recipe = r if not r.is_empty() else next_recipe()
	if recipe.is_empty():
		return false
	mode = "brew"
	seed_used = seed_ if seed_ >= 0 else int(main.clock.day) * 1000 + int(main.clock.minute) * 11 + brews().size() * 29 + 1217
	rng.seed = seed_used
	var steps: Array = recipe.get("steps", [])
	var zw := float(recipe.get("zone", 0.22))
	brew_zones = []
	for i in steps.size():
		var c := rng.randf_range(0.24, 0.76)
		brew_zones.append([clampf(c - zw * 0.5, 0.08, 0.88), clampf(c + zw * 0.5, 0.12, 0.92)])
	brew_step = 0
	brew_pos = 0.15
	brew_dir = 1.0
	brew_hits = 0
	brew_misses = 0
	_load_brew_zone()
	if brew_liq_mat:
		var rc := Color(str(recipe.get("color", "#48D8A8")))
		brew_liq_mat.albedo_color = Color(rc.r, rc.g, rc.b, 0.78)
		brew_liq_mat.emission = rc
		brew_liq_mat.emission_energy_multiplier = 0.9
	log_events = [["brew_start", recipe["id"], seed_used]]
	t = 0.0
	phase = "timing"
	result = {}
	is_open = true
	main.player.frozen = true
	ui.visible = true
	_ui_refresh()
	return true

func _load_brew_zone() -> void:
	if brew_step < brew_zones.size():
		brew_zone_a = float(brew_zones[brew_step][0])
		brew_zone_b = float(brew_zones[brew_step][1])

## Advance active minigame by dt seconds (physics). Deterministic for a given seed and tap times.
func step(dt: float) -> void:
	if not is_open:
		return
	anim_t += dt
	_animate()
	if mode == "brew":
		_step_brew(dt)
		return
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

func _step_brew(dt: float) -> void:
	if phase == "done":
		t += dt
		if t > 2.5 and not automation_scripted():
			close()
		return
	t += dt
	if phase == "fizzle":
		if t >= 0.45:
			phase = "timing"
			t = 0.0
	else:
		var spd := float(recipe.get("speed", 0.95))
		brew_pos += brew_dir * spd * dt
		if brew_pos >= 1.0:
			brew_pos = 1.0 - (brew_pos - 1.0)
			brew_dir = -1.0
		elif brew_pos <= 0.0:
			brew_pos = -brew_pos
			brew_dir = 1.0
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
	if mode == "brew":
		_tap_brew()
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

func _tap_brew() -> void:
	if phase != "timing":
		return
	var steps: Array = recipe.get("steps", [])
	if brew_pos >= brew_zone_a and brew_pos <= brew_zone_b:
		brew_hits += 1
		log_events.append(["hit", brew_step + 1, int(round(brew_pos * 100.0))])
		brew_step += 1
		t = 0.0
		if brew_step >= steps.size():
			_finish_brew()
		else:
			_load_brew_zone()
	else:
		brew_misses += 1
		log_events.append(["miss", brew_step + 1, int(round(brew_pos * 100.0))])
		phase = "fizzle"
		t = 0.0
	_ui_refresh()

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

func _finish_brew() -> void:
	phase = "done"
	t = 0.0
	var rid := str(recipe["id"])
	var already := false
	for b in brews():
		if str(b.get("recipe", "")) == rid:
			already = true
	var raised: Array = []
	if not already:
		brews().append({"recipe": rid, "title": str(recipe["title"]), "day": main.clock.day,
			"hits": brew_hits, "misses": brew_misses})
		var xp_act := str(recipe.get("xp", def("chem_set").get("xp", {}).get("brew", "workshop")))
		raised = MacroSkills.record(main.state, xp_act, main.clock.day, "brew_" + rid)
	result = {"recipe": rid, "title": str(recipe["title"]), "hits": brew_hits, "misses": brew_misses,
		"new": not already, "raised": raised, "hash": brew_hash()}
	main.toast("Brewed '%s'! %s%s" % [recipe["title"], str(recipe.get("flavor", "")),
		("  Skill up: " + ", ".join(raised) if not raised.is_empty() else "")])
	main.amb.play("res://audio/ui_blip.wav")
	_ui_refresh()

func scan_hash() -> String:
	return JSON.stringify(log_events).md5_text()

func brew_hash() -> String:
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
	if brew_liq_mat:
		brew_liq_mat.emission_energy_multiplier = 0.25

func _physics_process(delta: float) -> void:
	if not is_open:
		anim_t += delta
		if scanner and scanner.visible and led_mat:
			led_mat.emission_energy_multiplier = 1.5 + 0.35 * sin(anim_t * 2.0)
		if flame and flame.visible:
			flame.scale = Vector3(0.85, 0.78 + 0.12 * sin(anim_t * 14.0), 0.85)
		return
	if Input.is_action_just_pressed("interact"):
		tap()
	elif Input.is_action_just_pressed("pause_game"):
		close()
		get_viewport().set_input_as_handled()
	step(delta)

# ---------- CampusOS ----------
static func markdown(b: Dictionary, s: Dictionary) -> String:
	var out := "# %s

_Scanned with the Auto Page-Turning Book Scanner · %d pages · day %d_
" % [b.get("title", "?"), int(s.get("pages", 0)), int(s.get("day", 0))]
	out += "_Local OCR → Markdown · indexed by chapter for the CampusOS agent (sandbox)_

## Contents
"
	var chs: Array = b.get("chapters", [])
	for c in chs:
		out += "- %s
" % c[0]
	out += "
"
	for c in chs:
		out += "## %s

%s

" % [c[0], c[1]]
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
	for l in markdown(b, s).split("
"):
		lines.append("  " + l)
	return lines

func brews_text() -> Array:
	var list := brews()
	if list.is_empty():
		return ["  No lab brews yet. Build the Chemistry Set on your workbench and brew something."]
	var lines: Array = ["  [color=#48d8a8]DORM CHEMISTRY BREWS[/color]"]
	for i in list.size():
		lines.append("  %d. %s  [color=#888](day %d · %d hits, %d fizzles)[/color]" % [
			i + 1, list[i].get("title", "?"), int(list[i].get("day", 0)),
			int(list[i].get("hits", 0)), int(list[i].get("misses", 0))])
	return lines

# ---------- bench & props ----------
func _label(parent: Node3D, text: String, pos: Vector3, c: Color) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 26
	l.pixel_size = 0.0038
	l.modulate = c
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position = pos
	l.outline_size = 6
	parent.add_child(l)

func _build_bench() -> void:
	bench = Node3D.new()
	bench.name = "GadgetBench"
	bench.position = BENCH
	bench.rotation.y = PI / 2   # long side along the west wall; local +Z faces +X into the room
	root.add_child(bench)

	var built := BenchMeshes.build_bench(bench)
	scanner = built["scanner"]
	cradle = built["cradle"]
	page = built["page"]
	arm = built["arm"]
	wheel = built["wheel"]
	fan_blades = built["fan_blades"]
	blower_puffs = built["blower_puffs"]
	led_mat = built["led_mat"]
	chem_rig = built["chem_rig"]
	flame = built["flame"]
	bubbles = built["bubbles"]
	brew_liq_mat = built["brew_liq_mat"]
	_label(bench, "WORKBENCH", Vector3(0, 1.62, 0), Color(1.0, 0.88, 0.45))

	# Parts crate on the floor south of the bench (clear of legs)
	crate = Node3D.new()
	crate.name = "GadgetPartsCrate"
	crate.position = CRATE
	crate.rotation.y = PI / 2
	root.add_child(crate)
	var cw := BenchMeshes.wood_mat(Color("#8A653C"), 1.0)
	var cw2 := BenchMeshes.wood_mat(Color("#6E4E2B"), 1.0)
	BenchMeshes._box(crate, Vector3(0.48, 0.36, 0.40), Vector3(0, 0.18, 0), cw)
	BenchMeshes._box(crate, Vector3(0.50, 0.03, 0.42), Vector3(0, 0.37, 0), cw2)
	_label(crate, "SCANNER KIT", Vector3(0, 0.62, 0), Color(0.82, 1.0, 0.55))

	# Loose scanner parts laid out on the right side of the bench before the build
	parts_on_bench = Node3D.new()
	bench.add_child(parts_on_bench)
	var pc := [Color("#30343C"), Color("#2256A8"), Color("#E86A74"), Color("#181A20"), Color("#FFF0C0"), Color("#186438")]
	for i in 6:
		var m := BenchMeshes.metal_mat(pc[i], 0.35, 0.45)
		BenchMeshes._box(parts_on_bench, Vector3(0.08, 0.045, 0.075), Vector3(0.05 + float(i % 3) * 0.13, 0.905, -0.02 + float(i / 3) * 0.11), m)

func _animate() -> void:
	if mode == "brew":
		if flame:
			flame.visible = true
			flame.scale = Vector3(1.15, 1.25 + 0.25 * sin(anim_t * 22.0), 1.15)
		for bi in bubbles.size():
			var bb := bubbles[bi] as Node3D
			var cyc := fmod(anim_t * 1.4 + float(bi) * 0.27, 1.0)
			bb.position.y = 0.88 + 0.205 + cyc * 0.055
			bb.scale = Vector3.ONE * (0.6 + 0.6 * sin(cyc * PI))
		return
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
		cradle.rotation.z = deg_to_rad(2.0) * sin(float(page_i) * 0.7)
	page.rotation.z = deg_to_rad(ang)
	wheel.rotate_x(0.35 if phase != "stuck" else 0.05)
	if fan_blades:
		fan_blades.rotate_y(0.55)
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
	panel.color = Color(0.02, 0.05, 0.08, 0.76)
	panel.position = Vector2(320, 540)
	panel.size = Vector2(640, 160)
	ui.add_child(panel)
	ui_title = _mk_label(Vector2(320, 546), 22, Color(0.6, 1.0, 0.9))
	ui_counter = _mk_label(Vector2(320, 578), 26, Color(1, 1, 1))
	ui_status = _mk_label(Vector2(320, 650), 22, Color(1.0, 0.85, 0.3))
	ui_bar = ColorRect.new()
	ui_bar.color = Color(0.18, 0.20, 0.25)
	ui_bar.position = Vector2(420, 620)
	ui_bar.size = Vector2(440, 20)
	ui.add_child(ui_bar)
	ui_bar_fill = ColorRect.new()
	ui_bar_fill.color = Color(0.4, 0.9, 1.0)
	ui_bar_fill.position = Vector2(420, 620)
	ui_bar_fill.size = Vector2(0, 20)
	ui.add_child(ui_bar_fill)
	ui_zone = ColorRect.new()
	ui_zone.color = Color(0.22, 0.88, 0.56, 0.85)
	ui_zone.position = Vector2(420, 620)
	ui_zone.size = Vector2(88, 20)
	ui_zone.visible = false
	ui.add_child(ui_zone)
	ui_cursor = ColorRect.new()
	ui_cursor.color = Color(1.0, 0.96, 0.72)
	ui_cursor.position = Vector2(420, 615)
	ui_cursor.size = Vector2(8, 30)
	ui_cursor.visible = false
	ui.add_child(ui_cursor)

func _ui_refresh() -> void:
	if ui_title == null:
		return
	if mode == "brew":
		var steps: Array = recipe.get("steps", [])
		var n := steps.size()
		ui_title.text = "CHEMISTRY SET  ·  " + str(recipe.get("title", ""))
		var step_name := str(steps[mini(brew_step, maxi(0, n - 1))]) if n > 0 else ""
		ui_counter.text = "Step %d / %d: %s     hits %d     fizzles %d" % [mini(brew_step + 1, n), n, step_name, brew_hits, brew_misses]
		ui_bar_fill.visible = false
		ui_zone.visible = phase != "done"
		ui_cursor.visible = phase != "done"
		ui_zone.position.x = 420.0 + 440.0 * brew_zone_a
		ui_zone.size.x = 440.0 * (brew_zone_b - brew_zone_a)
		ui_cursor.position.x = 420.0 + 440.0 * brew_pos - 4.0
		match phase:
			"fizzle":
				ui_status.text = "FIZZLE! Missed the sweet spot — steady the flask..."
				ui_status.add_theme_color_override("font_color", Color(1.0, 0.55, 0.35))
			"done":
				ui_bar_fill.visible = true
				ui_bar_fill.size.x = 440.0
				ui_bar_fill.color = Color(0.28, 0.92, 0.62)
				ui_status.text = "Brew complete · %s   [E] close" % str(recipe.get("title", ""))
				ui_status.add_theme_color_override("font_color", Color(0.55, 1.0, 0.72))
			_:
				ui_status.text = "Tap [E] when the marker hits the green zone!"
				ui_status.add_theme_color_override("font_color", Color(0.75, 0.98, 0.88))
		return

	ui_bar_fill.visible = true
	ui_bar_fill.color = Color(0.4, 0.9, 1.0)
	ui_zone.visible = false
	ui_cursor.visible = false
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
