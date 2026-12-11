class_name Unpacking
extends Node
## v7 step 2: moving-day unpacking (first_playable_gameplay_brief.md section 1), Witch Beam
## style: no timers, no meters, no scores. Two cardboard boxes in Jules's bedroom hold the
## dorm props from Graphy 2 (art-work/props/dorm). Take one out, a gold outline shows
## where it fits, put it there, read what it says about him. Placed items are saved in
## state.flags["unpacked_ids"], so the room is the same after a reload.
## Statuses come from data/dorm_items.json (owned / ordered / planned), as in
## docs/research/dorm_purchase_props_spec.md.

const Y0 := WorldBuilder.FLOOR_Y
const DESK_TOP := Y0 + 0.84
const SHELF_TOP := Y0 + 1.475
const WEST := -5.76
const TOWER_POS := Vector3(-5.45, Y0, -10.5)

# box id -> label, position
const BOXES := {
	"A": ["STUFF (fragile)", Vector3(-5.0, Y0, -10.15)],
	"C": ["SOMEDAY", Vector3(-4.3, Y0, -10.15)],
}
# id, box, slot name, label, flavor
const ITEMS := [
	["crucial-ddr4-16gb", "A", "the desk", "Crucial 16GB laptop RAM",
		"Still in its anti-static bag. 'Waiting for a friend who knows computers.' Jules is that friend. Mostly."],
	["sandisk-portable-ssd-2tb", "A", "the shelf", "SanDisk 2TB backup drive",
		"The backup drive. Jules has a 3-2-1 backup plan, and one of the numbers is also 1."],
	["ruggard-case", "A", "the shelf", "Rugged zip case",
		"A case built to survive drops. Jules does not claim the same for himself."],
	["build_plan", "C", "the pegboard", "BUILD PLAN sheet",
		"Seven parts, $4,557.57, all PLANNED and none PAID. A pegboard with ambition."],
	["case-fractal-north-xl", "C", "the floor", "An empty tower, made of gold light",
		"SOMEDAY. An empty tower of light, with every part waiting in its slot. Hephaestus would nod politely."],
	["mailers", "C", "by the door", "Two mailers",
		"ARRIVING SOON. Two mailers beat the moving truck here. Signature required on one. Jules will hover at the door."],
]
const PLANNED_PARTS := [
	# slot node, prop file, tag text key (item id)
	["slot_board", "mobo-asus-proart-x870e"], ["slot_cpu", "cpu-ryzen9-9950x"],
	["slot_ram_1", "ram-klevv-64gb-ddr5_module"], ["slot_ram_2", "ram-klevv-64gb-ddr5_module"],
	["slot_gpu", "gpu-msi-rtx5080"], ["slot_m2_1", "ssd-samsung-990pro-2tb"], ["slot_psu", "psu-corsair-rm1000x-shift"],
]
const PLAN_IDS := ["case-fractal-north-xl", "mobo-asus-proart-x870e", "cpu-ryzen9-9950x", "ram-klevv-64gb-ddr5", "ssd-samsung-990pro-2tb", "gpu-msi-rtx5080", "psu-corsair-rm1000x-shift"]
const TAG_SHORT := {"case-fractal-north-xl": "CASE", "mobo-asus-proart-x870e": "BOARD", "cpu-ryzen9-9950x": "CPU",
	"ram-klevv-64gb-ddr5": "RAM", "ssd-samsung-990pro-2tb": "SSD", "gpu-msi-rtx5080": "GPU", "psu-corsair-rm1000x-shift": "PSU"}

var main: Node
var world: WorldBuilder
var state: GameState
var player: CharacterBody3D
var root: Node3D
var catalog := {}               # id -> dict from dorm_items.json
var held := ""                  # item id in Jules's hands
var held_node: Node3D
var placed_nodes := {}          # id -> Node3D
var box_nodes := {}             # box id -> Node3D
var slot_ghost: Node3D
var _open_box := ""
var _ghost_t := 0.0
var _intro_toast := false
var _built_ids: Array = []
var placed_log: Array = []      # (id, slot) in order, for tests and the clip
var sfx_log: Array = []

func setup(m: Node) -> Unpacking:
	main = m
	world = m.world
	state = m.state
	player = m.player
	_load_catalog()
	root = Node3D.new()
	root.name = "Unpacking"
	var apt: Node = world.root.find_child("JulesApartment", true, false)
	(apt if apt else world.root).add_child(root)
	_build_room_shell()
	_build_hobby()
	_build_boxes()
	sync()
	return self

var catalog_path := "res://data/dorm_items.json"   # Dec 9: a test catalog (e.g. Tamsin Rook's kit) can be pointed at instead

func _load_catalog() -> void:
	var p := catalog_path
	if FileAccess.file_exists(p):
		var d = JSON.parse_string(FileAccess.get_file_as_string(p))
		if typeof(d) == TYPE_ARRAY:
			for i in d:
				catalog[i["id"]] = i
	if catalog.is_empty():
		push_warning("dorm_items.json missing: unpacking uses plain names")

func status_of(id: String) -> String:
	return str(catalog.get(id, {}).get("status", "planned"))

func price_of(id: String) -> float:
	var v = catalog.get(id, {}).get("price_usd", null)
	return float(v) if v != null else 0.0

# ---------- the fixed room pieces: shelf, pegboard ----------
func _build_room_shell() -> void:
	world.box(root, Vector3(0.28, 0.05, 1.5), Vector3(WEST, Y0 + 1.45, -12.4), Color(0.6, 0.42, 0.3), false)
	for z in [-13.0, -11.8]:
		world.box(root, Vector3(0.22, 0.04, 0.04), Vector3(WEST + 0.0, Y0 + 1.4, z), Color(0.3, 0.3, 0.35), false)
	world.box(root, Vector3(0.04, 1.0, 1.3), Vector3(-5.88, Y0 + 1.5, -10.6), Color(0.78, 0.6, 0.4), false)
	for iy in 5:
		for iz in 8:
			world.box(root, Vector3(0.012, 0.02, 0.02), Vector3(-5.855, Y0 + 1.1 + iy * 0.2, -11.15 + iz * 0.15), Color(0.35, 0.25, 0.18), false)

## v7 follow-up (d): Graphy 2's nine hobby props (art-work/props/hobby) are Jules's stuff, always in the
## room, not part of the unpacking. Real glbs only (nothing on low/web, no stand-in boxes).
## Guitar cases + amp on the floor by the west wall, a stack of kits, the finished ship and the knight
## on the shelf, the work caps on the amp. Visible within 28 m.
func _build_hobby() -> void:
	if not PropKit.allowed():
		return
	var hobby := Node3D.new()
	hobby.name = "HobbyProps"
	root.add_child(hobby)
	# id, position, yaw degrees
	var layout := [
		["guitar_case_acoustic", Vector3(-5.45, Y0, -8.75), 90.0],
		["guitar_case_electric", Vector3(-4.85, Y0, -8.75), 84.0],
		["practice_amp", Vector3(-5.62, Y0, -7.75), 90.0],
		["work_caps_stack", Vector3(-5.6, Y0 + 0.385, -7.75), 25.0],
		["model_kit_starhawk", Vector3(-4.55, Y0, -7.9), 12.0],
		["model_kit_moonhop", Vector3(-4.55, Y0 + 0.065, -7.9), -8.0],
		["model_kit_iron_kestrel", Vector3(-4.55, Y0 + 0.13, -7.9), 20.0],
		["model_ship_built_starhawk", Vector3(WEST, SHELF_TOP, -12.52), 90.0],
		["knight_figurine", Vector3(WEST, SHELF_TOP, -11.82), 90.0],
	]
	for l in layout:
		var n := PropKit.make(l[0], Vector3(0.2, 0.1, 0.2), Color(0.5, 0.5, 0.55), 28.0)
		n.name = "Hobby_" + String(l[0])
		n.position = l[1]
		n.rotation.y = deg_to_rad(l[2])
		hobby.add_child(n)

func _build_boxes() -> void:
	for k in BOXES:
		var b := Node3D.new()
		b.name = "MoveBox_" + k
		b.position = BOXES[k][1]
		root.add_child(b)
		var body := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.55, 0.38, 0.42)
		body.mesh = bm
		body.position.y = 0.19
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.72, 0.55, 0.36)
		m.roughness = 0.9
		body.material_override = m
		b.add_child(body)
		var tape := MeshInstance3D.new()
		var tm := BoxMesh.new()
		tm.size = Vector3(0.1, 0.012, 0.43)
		tape.mesh = tm
		tape.position.y = 0.386
		var tmat := StandardMaterial3D.new()
		tmat.albedo_color = Color(0.85, 0.75, 0.5)
		tape.material_override = tmat
		b.add_child(tape)
		var lab := Label3D.new()
		lab.text = BOXES[k][0]
		lab.font_size = 28
		lab.pixel_size = 0.0028
		lab.position = Vector3(0, 0.2, 0.215)
		lab.modulate = Color(0.25, 0.12, 0.08)
		lab.outline_size = 0
		b.add_child(lab)
		var flap_l := _flap(-1.0)
		var flap_r := _flap(1.0)
		b.add_child(flap_l)
		b.add_child(flap_r)
		b.set_meta("flaps", [flap_l, flap_r])
		b.set_meta("body", body)
		box_nodes[k] = b

func _flap(side: float) -> MeshInstance3D:
	var f := MeshInstance3D.new()
	var fm := BoxMesh.new()
	fm.size = Vector3(0.27, 0.01, 0.42)
	f.mesh = fm
	f.position = Vector3(side * 0.27, 0.385, 0)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.66, 0.5, 0.32)
	f.material_override = m
	f.rotation.z = -side * deg_to_rad(8.0)
	return f

# ---------- state ----------
func placed_ids() -> Array:
	var a = state.flags.get("unpacked_ids", [])
	return a if typeof(a) == TYPE_ARRAY else []

func remaining_in(box: String) -> Array:
	var out := []
	for it in ITEMS:
		if it[1] == box and not (it[0] in placed_ids()) and it[0] != held:
			out.append(it)
	return out

func item_def(id: String) -> Array:
	for it in ITEMS:
		if it[0] == id:
			return it
	return []

func all_done() -> bool:
	return placed_ids().size() >= ITEMS.size()

## Bring the room in line with the saved flags (load, reload). No sound, no toast.
func sync() -> void:
	for id in placed_ids():
		if not placed_nodes.has(id):
			_make_placed(id)
	for id in placed_nodes.keys():
		if not (id in placed_ids()):
			(placed_nodes[id] as Node).queue_free()
			placed_nodes.erase(id)
	_refresh_boxes()
	if held != "" and held in placed_ids():
		_drop_held_visual()
		held = ""

func _refresh_boxes() -> void:
	for k in box_nodes:
		var b: Node3D = box_nodes[k]
		var n := remaining_in(k).size() + (1 if held != "" and item_def(held).size() > 0 and item_def(held)[1] == k else 0)
		b.visible = true
		var fl: Array = b.get_meta("flaps")
		for f in fl:
			(f as Node3D).rotation.z = (-(f as Node3D).position.x / 0.27) * deg_to_rad(8.0 if n == 0 else 70.0)
		# an empty box is flattened a little so it reads as done
		(b.get_meta("body") as Node3D).scale.y = 1.0 if n > 0 else 0.55

# ---------- props in their slots ----------
func slot_transform(id: String) -> Transform3D:
	match id:
		"crucial-ddr4-16gb": return Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(15), 0)), Vector3(-5.15, DESK_TOP, -13.05))
		"sandisk-portable-ssd-2tb": return Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(90), 0)), Vector3(WEST, SHELF_TOP, -12.85))
		"ruggard-case": return Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(90), 0)), Vector3(WEST, SHELF_TOP, -12.15))
		"build_plan": return Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(90), 0)), Vector3(-5.855, Y0 + 1.5, -10.6))
		"case-fractal-north-xl": return Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(90), 0)), TOWER_POS)
		"mailers": return Transform3D(Basis.IDENTITY, Vector3(-5.3, Y0, -11.45))
	return Transform3D(Basis.IDENTITY, Vector3(-5, Y0, -11))

func slot_point(id: String) -> Vector3:
	return slot_transform(id).origin

func make_item_node(id: String, ghost := false) -> Node3D:
	var n: Node3D
	match id:
		"build_plan":
			n = _plan_sheet()
		"mailers":
			n = Node3D.new()
			var a := PropKit.make("box_ifixit_M00IL8P50", Vector3(0.25, 0.095, 0.19), Color(0.75, 0.6, 0.4), 25.0)
			var b := PropKit.make("box_sonnet_GNZEZ75PF", Vector3(0.18, 0.055, 0.125), Color(0.7, 0.55, 0.38), 25.0)
			n.add_child(a)
			n.add_child(b)
			b.position = Vector3(0.1, 0.0, 0.42)
			b.rotation_degrees.y = -25.0
			a.rotation_degrees.y = 12.0
		"case-fractal-north-xl":
			n = PropKit.make(id, Vector3(0.24, 0.509, 0.504), Color(0.9, 0.9, 0.88), 40.0)
		_:
			var sz: Vector3 = {"crucial-ddr4-16gb": Vector3(0.068, 0.003, 0.03), "sandisk-portable-ssd-2tb": Vector3(0.1, 0.01, 0.047),
				"ruggard-case": Vector3(0.138, 0.041, 0.078)}.get(id, Vector3(0.1, 0.05, 0.05))
			n = PropKit.make(id, sz, Color(0.2, 0.22, 0.28), 25.0)
	if ghost:
		PropKit.ghostify(n)
	return n

func _plan_sheet() -> Node3D:
	var n := Node3D.new()
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(0.6, 0.78)
	q.mesh = qm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.97, 0.95, 0.88)
	m.roughness = 0.95
	q.material_override = m
	q.position = Vector3(0, 0, 0.012)
	n.add_child(q)
	var total := 0.0
	var lines := "BUILD PLAN\n(planned, NOT paid)\n"
	for id in PLAN_IDS:
		lines += "%s  $%s\n" % [TAG_SHORT[id], _money(price_of(id))]
		total += price_of(id)
	lines += "-----------\nTOTAL  $%s" % _money(total)
	var l := Label3D.new()
	l.text = lines
	l.font_size = 36
	l.pixel_size = 0.0021
	l.modulate = Color(0.16, 0.14, 0.2)
	l.outline_size = 0
	l.position = Vector3(0, 0.0, 0.016)
	n.add_child(l)
	var pin := MeshInstance3D.new()
	var pm := SphereMesh.new()
	pm.radius = 0.015
	pm.height = 0.03
	pin.mesh = pm
	pin.position = Vector3(0, 0.37, 0.02)
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(1.0, 0.24, 0.42)
	pin.material_override = pmat
	n.add_child(pin)
	return n

static func _money(v: float) -> String:
	var s := "%.2f" % v
	var parts := s.split(".")
	var ip := parts[0]
	var out := ""
	while ip.length() > 3:
		out = "," + ip.substr(ip.length() - 3) + out
		ip = ip.substr(0, ip.length() - 3)
	return ip + out + "." + parts[1]

func _make_placed(id: String) -> void:
	var n := make_item_node(id, id == "case-fractal-north-xl")
	root.add_child(n)
	n.transform = slot_transform(id)
	placed_nodes[id] = n
	if id == "case-fractal-north-xl":
		_add_ghost_parts(n)
		_add_tags()

func _add_ghost_parts(case_node: Node3D) -> void:
	if not bool(case_node.get_meta("real", false)):
		return
	for sp in PLANNED_PARTS:
		var marker: Node = case_node.find_child(sp[0], true, false)
		if marker == null:
			continue
		var part := PropKit.make(sp[1], Vector3(0.1, 0.05, 0.1), Color(1, 0.8, 0.25), 30.0)
		(marker as Node3D).add_child(part)
		PropKit.ghostify(part)

func _add_tags() -> void:
	var z := -11.18
	for id in PLAN_IDS:
		var holder := Node3D.new()
		holder.position = Vector3(-5.8, Y0 + 1.0, z)
		root.add_child(holder)
		var tag := PropKit.make("planned_price_tag", Vector3(0.06, 0.14, 0.004), Color(1.0, 0.24, 0.42), 20.0)
		holder.add_child(tag)
		tag.rotation_degrees = Vector3(0, 90, 0)
		tag.position = Vector3(0.01, -0.14, 0)
		var l := Label3D.new()
		l.text = "%s\n$%s\nplanned" % [TAG_SHORT[id], _money(price_of(id))]
		l.font_size = 22
		l.pixel_size = 0.0016
		l.modulate = Color(1, 1, 1)
		l.outline_size = 4
		l.outline_modulate = Color(0.55, 0.05, 0.2)
		l.position = Vector3(0.05, -0.09, 0)
		l.rotation_degrees.y = 90.0
		l.visibility_range_end = 14.0
		holder.add_child(l)
		z += 0.17

# ---------- interaction ----------
func _near(p: Vector3, q: Vector3, r: float) -> bool:
	return Vector2(p.x - q.x, p.z - q.z).length() < r and absf(p.y - q.y) < 2.0

func focus(p: Vector3) -> Array:
	if state.flags.get("couch_choice", "") == "":
		return []
	if absf(p.y - Y0) > 2.0 or p.x > -0.5:
		return []
	if held != "":
		var d := item_def(held)
		if _near(p, slot_point(held), 1.5):
			return ["unpack_place", "[E] put %s on %s" % [d[3], d[2]]]
	for k in box_nodes:
		var b: Node3D = box_nodes[k]
		if _near(p, b.global_position, 1.35):
			var n := remaining_in(k).size()
			if held != "" and item_def(held)[1] == k:
				return ["unpack_box:" + k, "[E] put %s back in the box" % item_def(held)[3]]
			if n > 0:
				return ["unpack_box:" + k, "[E] open the '%s' box (%d left)" % [BOXES[k][0], n]]
			return []
	if held != "":
		return ["unpack_hint", "Holding: %s. Carry it to the glowing spot (%s)." % [item_def(held)[3], item_def(held)[2]]] if false else []
	return []

func interact(key: String) -> void:
	if key == "unpack_place":
		place_held()
	elif key.begins_with("unpack_box:"):
		var k := key.substr(11)
		if held != "" and item_def(held)[1] == k:
			put_back()
			return
		open_box(k)

func open_box(k: String) -> void:
	var rem := remaining_in(k)
	if rem.is_empty():
		return
	_open_box = k
	_sfx("res://audio/sfx/unpack/box_open.ogg", -4.0)
	var opts := []
	for it in rem:
		opts.append("Take out: " + it[3])
	opts.append("Close the box")
	main.beats._ask("unpack", "The '%s' box. Nothing here is timed." % BOXES[k][0], opts)

func on_choice(i: int) -> void:
	var rem := remaining_in(_open_box)
	if i < rem.size():
		take(rem[i][0])
	main.beats.player.frozen = false

func take(id: String) -> void:
	if held != "":
		put_back()
	held = id
	_sfx("res://audio/sfx/unpack/pick_up.ogg", -4.0)
	var d := item_def(id)
	_show_held(id)
	_show_slot_ghost(id)
	_refresh_boxes()
	main.toast("You take out: %s. A gold outline shows where it goes (%s)." % [d[3], d[2]])

func put_back() -> void:
	_drop_held_visual()
	_hide_slot_ghost()
	held = ""
	_refresh_boxes()

func place_held() -> void:
	if held == "":
		return
	var id := held
	var d := item_def(id)
	_drop_held_visual()
	_hide_slot_ghost()
	held = ""
	var ids := placed_ids().duplicate()
	ids.append(id)
	state.flags["unpacked_ids"] = ids
	state.flags["unpacked"] = ids.size()
	_make_placed(id)
	placed_log.append([id, d[2]])
	_sfx("res://audio/sfx/unpack/place_%d.ogg" % randi_range(1, 2), -3.0)
	_refresh_boxes()
	if all_done():
		MacroSkills.record(state, "unpack", main.clock.day)
		state.flags["moved_in"] = true
		main.toast("%s  ·  All unpacked. Jules has moved in. (Nothing was timed.)" % d[4])
	else:
		main.toast(d[4])

func _sfx(path: String, db: float) -> void:
	sfx_log.append(path)
	if main and main.amb and ResourceLoader.exists(path):
		main.amb.play(path, db)

func _show_held(id: String) -> void:
	_drop_held_visual()
	held_node = make_item_node(id)
	player.add_child(held_node)
	# real-size parts are tiny, so the one in Jules's hands is shown 3x (the slot outline stays real size)
	held_node.scale = Vector3.ONE * (0.4 if id == "case-fractal-north-xl" else (1.0 if id == "build_plan" else 3.0))
	held_node.position = Vector3(0, 1.1, 0)
	held_node.set_meta("holding", true)

func _drop_held_visual() -> void:
	if held_node and is_instance_valid(held_node):
		held_node.queue_free()
	held_node = null

func _show_slot_ghost(id: String) -> void:
	_hide_slot_ghost()
	slot_ghost = make_item_node(id, true)
	root.add_child(slot_ghost)
	slot_ghost.transform = slot_transform(id)
	# a small label so the slot is easy to find
	var l := Label3D.new()
	l.text = "▼ " + item_def(id)[2]
	l.font_size = 30
	l.pixel_size = 0.0035
	l.modulate = Color(1.0, 0.8, 0.25)
	l.outline_size = 8
	l.outline_modulate = Color(0.1, 0.05, 0.2)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.position = Vector3(0, 0.45 if id == "case-fractal-north-xl" else 0.28, 0)
	slot_ghost.add_child(l)
	# a soft gold beam so a 7 cm RAM stick's spot is easy to find
	var beam := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.05
	cm.bottom_radius = 0.05
	cm.height = 0.5
	beam.mesh = cm
	var bm := StandardMaterial3D.new()
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.albedo_color = Color(1.0, 0.8, 0.25, 0.22)
	bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	beam.material_override = bm
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beam.position.y = 0.25
	if id in ["case-fractal-north-xl", "build_plan", "mailers"]:
		beam.visible = false
	slot_ghost.add_child(beam)

func _hide_slot_ghost() -> void:
	if slot_ghost and is_instance_valid(slot_ghost):
		slot_ghost.queue_free()
	slot_ghost = null

func tick(delta: float) -> void:
	if held_node and is_instance_valid(held_node):
		# floats in front of Jules's chest, turned to face the camera side
		held_node.global_position = player.global_position + Vector3(0, 1.15, 0)
		held_node.rotation = Vector3.ZERO
	if not _intro_toast and state.flags.get("couch_choice", "") != "" and placed_ids().is_empty() and held == "" \
			and _near(player.global_position, Vector3(-4.6, Y0, -11.0), 4.2):
		_intro_toast = true
		main.toast("Two boxes by the partition wall. Unpack whenever you like: nothing here is timed.")

# test / clip helper: do the whole sequence the way a player would
func debug_place(id: String) -> void:
	take(id)
	place_held()
