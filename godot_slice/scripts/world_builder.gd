class_name WorldBuilder
extends RefCounted
## Builds the Harbor State one-block slice out of simple stylized shapes:
## the laundromat (ground floor) with Jules's apartment upstairs, Mara's cafe
## (Cafe Row Coffee), and the Cafe Row last-bus stop. Everything is fictional.

const FLOOR_Y := 3.5          # apartment floor height
const C_SIDEWALK := Color(0.80, 0.78, 0.86)
const C_ROAD := Color(0.22, 0.20, 0.30)
const C_LAUNDRY := Color(0.38, 0.78, 0.86)   # teal laundromat
const C_APT := Color(0.98, 0.86, 0.62)       # warm apartment walls
const C_CAFE := Color(0.96, 0.52, 0.42)      # coral cafe
const C_TRIM := Color(0.28, 0.22, 0.45)
const C_COUCH := Color(0.36, 0.62, 0.22)     # the ugly green couch
const NEON_PINK := Color(1.0, 0.25, 0.75)
const NEON_CYAN := Color(0.2, 0.95, 1.0)
const NEON_LIME := Color(0.7, 1.0, 0.2)
const NEON_GOLD := Color(1.0, 0.8, 0.25)

var root: Node3D
var neon_mats: Array[StandardMaterial3D] = []
var lamps: Array[OmniLight3D] = []
var lamp_heads: PackedVector3Array = []    # looks pass: street-lamp head positions for the sodium spot pool
var spots := {}        # name -> {"pos": Vector3, "exits": Array[Vector3], "hidden": bool}
var refs := {}         # important nodes: pc, couch, landing_couch_spot, bus, etc.
var spinners: Array[Node3D] = []         # dryer drums that tumble
var blinkers: Array[StandardMaterial3D] = []   # neon that flickers
var interior_lights: Array[OmniLight3D] = []
var sound_spots := {}  # name -> Vector3

func _init(r: Node3D) -> void:
	root = r

# ---------- helpers ----------
var _mat_cache := {}
func mat(c: Color, emit := 0.0) -> StandardMaterial3D:
	# Clean, softly shaded surfaces (Mirror's Edge-style "white with colour
	# blocks", in our palette). Plain colours share one material each;
	# glowing ones stay unique because scripts animate them.
	if emit <= 0.0 and _mat_cache.has(c):
		return _mat_cache[c]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.72
	if emit <= 0.0:
		_mat_cache[c] = m
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
		neon_mats.append(m)
	return m

func box(parent: Node, size: Vector3, pos: Vector3, c: Color, collide := true, emit := 0.0, rot := Vector3.ZERO) -> Node3D:
	var holder: Node3D
	if collide:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = size
		cs.shape = sh
		sb.add_child(cs)
		holder = sb
	else:
		holder = Node3D.new()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat(c, emit)
	holder.add_child(mi)
	holder.position = pos
	holder.rotation_degrees = rot
	parent.add_child(holder)
	return holder

func cyl(parent: Node, r: float, h: float, pos: Vector3, c: Color, collide := false, emit := 0.0, rot := Vector3.ZERO) -> Node3D:
	var holder: Node3D = StaticBody3D.new() if collide else Node3D.new()
	if collide:
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = r
		sh.height = h
		cs.shape = sh
		holder.add_child(cs)
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	mi.mesh = cm
	mi.material_override = mat(c, emit)
	holder.add_child(mi)
	holder.position = pos
	holder.rotation_degrees = rot
	parent.add_child(holder)
	return holder

func sphere(parent: Node, r: float, pos: Vector3, c: Color, emit := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = r
	sm.height = r * 2.0
	mi.mesh = sm
	mi.material_override = mat(c, emit)
	mi.position = pos
	parent.add_child(mi)
	return mi

func make_sign(parent: Node, text: String, pos: Vector3, c: Color, px := 64, rot_y := 0.0, outline := Color(0.1, 0.05, 0.2)) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = px
	l.pixel_size = 0.01
	l.modulate = c
	l.outline_modulate = outline
	l.outline_size = 12
	l.position = pos
	l.rotation_degrees.y = rot_y
	l.double_sided = false
	l.visibility_range_end = 190.0          # v5 perf: far signs are unreadable anyway
	l.visibility_range_end_margin = 15.0
	l.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	parent.add_child(l)
	return l

func lamp(parent: Node, pos: Vector3, c: Color) -> void:
	cyl(parent, 0.07, 4.0, pos + Vector3(0, 2.0, 0), C_TRIM, true)
	sphere(parent, 0.25, pos + Vector3(0, 4.1, 0), c, 2.0)
	lamp_heads.append((parent as Node3D).to_global(pos + Vector3(0, 3.95, 0)) if parent is Node3D and parent.is_inside_tree() else pos + Vector3(0, 3.95, 0))
	var l := OmniLight3D.new()
	l.light_color = c
	l.omni_range = 9.0
	l.light_energy = 0.0
	l.position = pos + Vector3(0, 3.8, 0)
	parent.add_child(l)
	lamps.append(l)

func tree(parent: Node, pos: Vector3) -> void:
	# v4 art pass: keep the trunk collider here; TownArt draws the low-poly tree
	_hide_mesh(cyl(parent, 0.15, 1.6, pos + Vector3(0, 0.8, 0), Color(0.45, 0.3, 0.25), true))
	if not refs.has("block_trees"):
		refs["block_trees"] = []
	refs["block_trees"].append(pos)

func _hide_mesh(n: Node) -> void:
	for ch in n.get_children():
		if ch is MeshInstance3D:
			ch.visible = false

func add_spot(name: String, pos: Vector3, exits: Array, hidden := false) -> void:
	spots[name] = {"pos": pos, "exits": exits, "hidden": hidden}

# ---------- the block ----------
func build() -> void:
	var w := Node3D.new()
	w.name = "Block"
	root.add_child(w)
	_ground(w)
	_laundromat_and_apartment(w)
	_cafe(w)
	_bus_stop(w)
	_across_street(w)
	_props(w)
	_bounds(w)
	_spots()
	zone_details()

func _ground(w: Node3D) -> void:
	box(w, Vector3(140, 1, 90), Vector3(0, -0.5, 0), Color(0.55, 0.85, 0.55))   # grass base
	box(w, Vector3(80, 0.02, 5), Vector3(0, 0.01, -1.5), C_SIDEWALK, false)        # near sidewalk
	box(w, Vector3(140, 0.02, 9), Vector3(0, 0.012, 4.5), C_ROAD, false)          # road
	box(w, Vector3(80, 0.02, 4), Vector3(0, 0.01, 11), C_SIDEWALK, false)          # far sidewalk
	box(w, Vector3(40, 0.02, 14), Vector3(5, 0.011, -11), Color(0.62, 0.6, 0.7), false)  # lot behind
	for i in range(-14, 15):
		box(w, Vector3(1.6, 0.03, 0.18), Vector3(i * 4.0, 0.02, 4.5), NEON_GOLD, false, 0.4)
	# crosswalk
	for i in range(6):
		box(w, Vector3(0.5, 0.03, 8), Vector3(-3.5 + i * 1.2, 0.02, 4.5), Color(0.95, 0.95, 1.0), false)

func _laundromat_and_apartment(w: Node3D) -> void:
	var b := Node3D.new()
	b.name = "LaundromatBuilding"
	w.add_child(b)
	var h := 3.2
	# ground floor: Harbor Coin Laundry
	box(b, Vector3(12.2, h, 0.2), Vector3(0, h / 2, -14), C_LAUNDRY)        # back
	box(b, Vector3(0.2, h, 10), Vector3(-6, h / 2, -9), C_LAUNDRY)          # left
	box(b, Vector3(0.2, h, 10), Vector3(6, h / 2, -9), C_LAUNDRY)           # right
	refs["cut_laundry"] = [
		box(b, Vector3(2.2, h, 0.2), Vector3(-5, h / 2, -4), C_LAUNDRY),         # front left
		box(b, Vector3(2.2, h, 0.2), Vector3(5, h / 2, -4), C_LAUNDRY),          # front right
		box(b, Vector3(7.8, 0.7, 0.25), Vector3(0, h - 0.35, -4), C_TRIM)]       # header
	box(b, Vector3(12.4, 0.3, 10.2), Vector3(0.1, FLOOR_Y - 0.15, -9), C_TRIM)  # slab = apt floor
	make_sign(b, "HARBOR COIN LAUNDRY", Vector3(0, h - 0.35, -3.85), NEON_CYAN, 48)
	box(b, Vector3(7.8, 0.08, 0.08), Vector3(0, h - 0.75, -3.86), NEON_PINK, false, 2.0)
	for i in range(7):   # washers / dryers
		var x := -5.0 + i * 1.3
		box(b, Vector3(1.0, 1.0, 0.9), Vector3(x, 0.5, -13.3), Color(0.97, 0.97, 1.0))
		cyl(b, 0.32, 0.05, Vector3(x, 0.55, -12.83), Color(0.2, 0.5, 0.9), false, 0.6, Vector3(90, 0, 0))
		box(b, Vector3(1.0, 1.0, 0.9), Vector3(x, 1.5, -13.3), Color(0.9, 0.92, 1.0))
		cyl(b, 0.32, 0.05, Vector3(x, 1.55, -12.83), Color(0.9, 0.35, 0.8), false, 0.6, Vector3(90, 0, 0))
	box(b, Vector3(3, 1.0, 0.8), Vector3(-3, 0.5, -7.5), C_TRIM)            # folding counter
	box(b, Vector3(3, 0.06, 0.8), Vector3(-3, 1.03, -7.5), NEON_LIME, false, 0.6)

	# exterior stairs up the right side + landing
	var ang := rad_to_deg(atan2(FLOOR_Y, 8.0))
	var hyp := sqrt(FLOOR_Y * FLOOR_Y + 64.0)
	# v9: route colours (Graphy 2 materials/route): calm slab, gold nosing, coral rail, gold door in a coral frame
	var RM := "res://assets/materials/route/"
	var slab := box(b, Vector3(2, 0.2, hyp), Vector3(7.2, FLOOR_Y / 2 - 0.1, -6), Color(0.85, 0.84, 0.81), true, 0.0, Vector3(ang, 0, 0))
	_route_mat(slab, RM + "laundromat_stair_slab_calm.tres")
	for i in range(12):   # gold nosing strips on each tread edge
		var t := (i + 0.5) / 12.0
		var nose := box(b, Vector3(2.02, 0.03, 0.16), Vector3(7.2, FLOOR_Y * t + 0.01, -2 - 8.0 * t), NEON_GOLD, false, 0.0, Vector3(ang, 0, 0))
		_route_mat(nose, RM + "route_stair_nosing_gold.tres")
	var rail1 := box(b, Vector3(0.1, 1.0, hyp), Vector3(8.25, FLOOR_Y / 2 + 0.5, -6), Color("#FF3D6B"), true, 0.35, Vector3(ang, 0, 0))  # rail
	_route_mat(rail1, RM + "route_rail_coral.tres")
	var land := box(b, Vector3(2.2, 0.2, 4), Vector3(7.2, FLOOR_Y - 0.1, -12), Color(0.85, 0.84, 0.81))   # landing
	_route_mat(land, RM + "laundromat_stair_slab_calm.tres")
	var rail2 := box(b, Vector3(0.1, 1.0, 4), Vector3(8.25, FLOOR_Y + 0.5, -12), Color("#FF3D6B"), true, 0.35)
	_route_mat(rail2, RM + "route_rail_coral.tres")
	# stairwell door up to the third-floor unit (the upstairs neighbor)
	var frame := box(b, Vector3(2.2, 2.6, 0.15), Vector3(7.2, FLOOR_Y + 1.3, -14.05), Color("#FF3D6B"), true)
	_route_mat(frame, RM + "route_door_frame_coral.tres")
	var door := box(b, Vector3(1.1, 2.1, 0.05), Vector3(7.2, FLOOR_Y + 1.05, -13.95), NEON_GOLD, false)
	_route_mat(door, RM + "route_door_gold.tres")
	make_sign(b, "3A ↑", Vector3(7.2, FLOOR_Y + 2.35, -13.92), NEON_LIME, 40)
	refs["landing"] = Vector3(7.2, FLOOR_Y, -11.5)
	refs["stairs_bottom"] = Vector3(7.2, 0, -1.5)
	refs["stairs_top"] = Vector3(7.2, FLOOR_Y, -10.2)

	# apartment (dollhouse: no roof, low front wall so the camera can see in)
	var a := Node3D.new()
	a.name = "JulesApartment"
	b.add_child(a)
	var ah := 2.8
	var y0 := FLOOR_Y
	box(a, Vector3(12.2, ah, 0.2), Vector3(0, y0 + ah / 2, -14), C_APT)
	box(a, Vector3(0.2, ah, 10), Vector3(-6, y0 + ah / 2, -9), C_APT)
	box(a, Vector3(0.2, ah, 6.6), Vector3(6, y0 + ah / 2, -7.3), C_APT)          # right wall front part
	box(a, Vector3(0.2, ah, 1.2), Vector3(6, y0 + ah / 2, -13.4), C_APT)         # right wall back part
	box(a, Vector3(0.2, 0.6, 2.2), Vector3(6, y0 + ah - 0.3, -11.7), C_APT)      # over the door
	box(a, Vector3(12.2, 1.0, 0.2), Vector3(0, y0 + 0.5, -4), C_APT)             # low front wall
	box(a, Vector3(12.2, 0.12, 0.3), Vector3(0, y0 + 1.06, -4), NEON_CYAN, false, 1.0)
	box(a, Vector3(1.6, 0.9, 0.05), Vector3(-4.6, y0 + 2.2, -13.88), Color(0.5, 0.8, 1.0), false, 0.5)  # bedroom window
	# looks pass: living-room placeholder (5.0 x 3.2 purple) replaced by the 2.4 x 1.7 m rug #6F7F92 at the couch spot
	box(a, Vector3(2.4, 0.012, 1.7), Vector3(-1, y0 + 0.012, -6.6), Color("#6F7F92"), false)
	# bedroom rug (under the bed foot / desk chair) is added by InteriorDress.apartment
	# desk + PC
	box(a, Vector3(2.0, 0.08, 0.9), Vector3(-4.6, y0 + 0.8, -13.2), Color(0.55, 0.38, 0.25))
	for dx in [-0.9, 0.9]:
		box(a, Vector3(0.08, 0.8, 0.8), Vector3(-4.6 + dx, y0 + 0.4, -13.2), Color(0.45, 0.3, 0.2))
	box(a, Vector3(1.0, 0.65, 0.06), Vector3(-4.6, y0 + 1.3, -13.45), Color(0.1, 0.1, 0.15))
	var screen := box(a, Vector3(0.9, 0.55, 0.02), Vector3(-4.6, y0 + 1.3, -13.41), NEON_CYAN, false, 1.5)
	box(a, Vector3(0.45, 0.6, 0.6), Vector3(-3.4, y0 + 1.14, -13.2), Color(0.15, 0.15, 0.2))
	box(a, Vector3(0.06, 0.5, 0.02), Vector3(-3.4, y0 + 1.14, -12.89), NEON_PINK, false, 2.0)
	box(a, Vector3(0.5, 0.06, 0.5), Vector3(-4.6, y0 + 0.5, -12.3), Color(0.2, 0.2, 0.3))  # chair
	make_sign(a, "CampusOS", Vector3(-4.6, y0 + 1.75, -13.4), NEON_CYAN, 28)
	refs["pc"] = Vector3(-4.6, y0, -12.3)
	refs["pc_screen"] = screen
	# bed (bedroom, back-left), posters
	box(a, Vector3(2.0, 0.5, 3.0), Vector3(-2.7, y0 + 0.25, -12.45), Color(0.25, 0.3, 0.6))
	box(a, Vector3(2.0, 0.2, 2.2), Vector3(-2.7, y0 + 0.6, -12.05), Color(0.95, 0.5, 0.65))
	box(a, Vector3(1.0, 0.2, 0.6), Vector3(-2.7, y0 + 0.65, -13.55), Color(1, 1, 1))
	refs["bed"] = Vector3(-2.7, y0, -11.0)
	box(a, Vector3(0.05, 1.6, 1.2), Vector3(-5.88, y0 + 1.6, -7.0), NEON_LIME, false, 0.8)
	var poster := make_sign(a, "HACK THE\nPLANET\n(legally)", Vector3(-5.84, y0 + 1.6, -7.0), Color(0.1, 0.1, 0.2), 22, 90.0, Color(0.8, 1, 0.4))
	poster.rotation_degrees.y = 90.0
	_apartment_rooms(a, y0, ah)
	InteriorDress.apartment(self, a, y0)     # looks pass §4: floor, rug, trim, lamp, window light, clutter
	# the couch that made it upstairs (free-roam state)
	refs["couch"] = make_couch(a, Vector3(-1, y0, -6.0), 180.0, true)
	# the other possible couch: still jammed on the landing (if Jules sat down instead)
	var jam := make_couch(b, Vector3(7.72, FLOOR_Y + 0.05, -12.3), 90.0, true)
	jam.rotation_degrees = Vector3(0, 90, 9)
	jam.name = "JammedCouch"
	refs["landing_couch"] = jam
	refs["landing_seat"] = Vector3(7.0, FLOOR_Y, -12.3)
	refs["landing_sit_pos"] = Vector3(7.85, FLOOR_Y + 0.1, -12.65)
	refs["couch_seat"] = Vector3(-1, y0, -6.3)
	refs["couch_sit_pos"] = Vector3(-1, y0 + 0.05, -6.05)

func make_couch(parent: Node, pos: Vector3, rot_y := 0.0, collide := false) -> Node3D:
	var c: Node3D = StaticBody3D.new() if collide else Node3D.new()
	if collide:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = Vector3(2.6, 0.55, 0.95)
		cs.shape = sh
		cs.position.y = 0.28
		c.add_child(cs)
	c.name = "GreenCouch"
	c.position = pos
	c.rotation_degrees.y = rot_y
	parent.add_child(c)
	box(c, Vector3(2.4, 0.45, 0.9), Vector3(0, 0.3, 0), C_COUCH, false)
	box(c, Vector3(2.4, 0.7, 0.25), Vector3(0, 0.75, -0.35), C_COUCH.darkened(0.15), false)
	box(c, Vector3(0.25, 0.65, 0.9), Vector3(-1.2, 0.5, 0), C_COUCH.darkened(0.1), false)
	box(c, Vector3(0.25, 0.65, 0.9), Vector3(1.2, 0.5, 0), C_COUCH.darkened(0.1), false)
	for dx in [-1.0, 1.0]:
		cyl(c, 0.05, 0.1, Vector3(dx, 0.05, 0.3), Color(0.2, 0.15, 0.1))
	var stamp := make_sign(c, "PROPERTY OF\nHARBOR COMMUNITY COLLEGE", Vector3(0, 0.78, -0.21), Color(1, 1, 0.85), 18, 0.0, Color(0.15, 0.25, 0.1))
	var stamp2 := make_sign(c, "PROPERTY OF HARBOR COMMUNITY COLLEGE", Vector3(0, 0.75, -0.49), Color(1, 1, 0.85), 14, 180.0, Color(0.15, 0.25, 0.1))
	stamp2.rotation_degrees.y = 180.0
	return c

func _cafe(w: Node3D) -> void:
	var c := Node3D.new()
	c.name = "CafeRowCoffee"
	w.add_child(c)
	var h := 3.6
	box(c, Vector3(10, h, 0.2), Vector3(15, h / 2, -12), C_CAFE)
	box(c, Vector3(0.2, h, 8), Vector3(10, h / 2, -8), C_CAFE)
	box(c, Vector3(0.2, h, 8), Vector3(20, h / 2, -8), C_CAFE)
	refs["cut_cafe"] = [
		box(c, Vector3(3, h, 0.2), Vector3(11.5, h / 2, -4), C_CAFE),
		box(c, Vector3(3, h, 0.2), Vector3(18.5, h / 2, -4), C_CAFE),
		box(c, Vector3(4, 1.0, 0.2), Vector3(15, h - 0.5, -4), C_CAFE)]
	box(c, Vector3(10.4, 0.3, 8.4), Vector3(15, h + 0.15, -8), C_TRIM)
	box(c, Vector3(10.4, 0.15, 1.8), Vector3(15, 2.9, -3.2), Color(1.0, 0.85, 0.35), false, 0.0, Vector3(-15, 0, 0))  # awning
	for i in range(6):
		box(c, Vector3(0.8, 0.16, 1.8), Vector3(10.8 + i * 1.7, 2.92, -3.2), Color(1, 1, 1), false, 0.0, Vector3(-15, 0, 0))
	make_sign(c, "CAFE ROW COFFEE", Vector3(15, h + 0.9, -4.1), NEON_PINK, 72)
	make_sign(c, "open late · closers ride the last bus", Vector3(15, h + 0.35, -4.1), NEON_GOLD, 26)
	box(c, Vector3(5.5, 0.08, 0.08), Vector3(15, h + 0.55, -4.12), NEON_CYAN, false, 2.0)
	# windows in front segments
	for x in [11.5, 18.5]:
		refs["cut_cafe"].append(box(c, Vector3(2.2, 1.4, 0.05), Vector3(x, 1.6, -3.88), Color(1.0, 0.9, 0.6), false, 0.7))
	# counter + espresso machine
	box(c, Vector3(6, 1.05, 0.8), Vector3(15, 0.52, -10.2), Color(0.45, 0.3, 0.45))
	box(c, Vector3(6, 0.06, 0.85), Vector3(15, 1.07, -10.2), NEON_CYAN, false, 0.7)
	box(c, Vector3(0.9, 0.6, 0.5), Vector3(13.5, 1.4, -10.3), Color(0.8, 0.8, 0.85))
	box(c, Vector3(0.5, 0.35, 0.45), Vector3(16.5, 1.28, -10.3), Color(0.95, 0.55, 0.2))
	make_sign(c, "MENU\nlatte ... 4\ntea ..... 3\nbagel ... 3\nmara's mystery muffin ... ?", Vector3(15, 2.4, -11.85), Color(1, 1, 1), 26)
	# tables
	for p in [Vector3(12.3, 0, -6.4), Vector3(17.7, 0, -6.4), Vector3(15, 0, -7.6)]:
		cyl(c, 0.55, 0.06, p + Vector3(0, 0.75, 0), Color(1, 1, 1), false)
		cyl(c, 0.08, 0.75, p + Vector3(0, 0.37, 0), C_TRIM, true)
		for dx in [-0.8, 0.8]:
			cyl(c, 0.22, 0.45, p + Vector3(dx, 0.22, 0), Color(0.3, 0.85, 0.9), true)
	# outside table on the steps (punch-up spot later in the slice)
	box(c, Vector3(4, 0.12, 0.8), Vector3(15, 0.06, -3.5), Color(0.7, 0.6, 0.75), false)

func _bus_stop(w: Node3D) -> void:
	var s := Node3D.new()
	s.name = "CafeRowBusStop"
	w.add_child(s)
	var p := Vector3(-13, 0, -2.2)
	box(s, Vector3(3.6, 2.4, 0.08), p + Vector3(0, 1.3, -0.9), Color(0.5, 0.95, 1.0, 1.0), true, 0.3)
	box(s, Vector3(0.08, 2.4, 1.6), p + Vector3(-1.8, 1.3, -0.1), Color(0.5, 0.95, 1.0), true, 0.3)
	box(s, Vector3(3.9, 0.12, 2.0), p + Vector3(0, 2.55, -0.1), C_TRIM)
	box(s, Vector3(3.9, 0.06, 0.06), p + Vector3(0, 2.48, 0.9), NEON_PINK, false, 2.0)
	box(s, Vector3(2.8, 0.1, 0.5), p + Vector3(0, 0.5, -0.55), Color(0.95, 0.75, 0.3), true)
	cyl(s, 0.06, 3.2, p + Vector3(2.4, 1.6, 0.8), C_TRIM, true)
	box(s, Vector3(1.2, 0.8, 0.06), p + Vector3(2.4, 3.0, 0.8), Color(0.15, 0.5, 0.95), false, 0.6)
	make_sign(s, "CAFE ROW\nlast bus 23:45", p + Vector3(2.4, 3.0, 0.84), Color(1, 1, 1), 26)
	make_sign(s, "HARBOR TRANSIT", p + Vector3(0, 2.8, 0.95), NEON_CYAN, 40)
	refs["bus_stop"] = p
	# the bus (moved by main.gd on a schedule)
	var bus := Node3D.new()
	bus.name = "Bus"
	w.add_child(bus)
	box(bus, Vector3(9, 1.35, 2.5), Vector3(0, 0.975, 0), Color(0.98, 0.82, 0.2), false)
	box(bus, Vector3(9.02, 0.7, 2.52), Vector3(0, 2.0, 0), Color(0.3, 0.8, 1.0), false, 0.8)
	box(bus, Vector3(9, 0.55, 2.5), Vector3(0, 2.625, 0), Color(0.98, 0.82, 0.2), false)
	box(bus, Vector3(8.6, 0.05, 2.3), Vector3(0, 0.62, 0), Color(0.3, 0.3, 0.4), false)   # floor inside
	for sx in [-3.0, -1.9, -0.8, 0.3, 1.4]:
		box(bus, Vector3(0.5, 0.45, 0.9), Vector3(sx, 0.85, -0.55), Color(0.2, 0.5, 0.95), false)
	box(bus, Vector3(9.04, 0.12, 2.54), Vector3(0, 0.9, 0), NEON_PINK, false, 1.5)
	for x in [-3.0, 3.0]:
		for z in [-1.25, 1.25]:
			cyl(bus, 0.45, 0.3, Vector3(x, 0.45, z), Color(0.1, 0.1, 0.12), false, 0.0, Vector3(90, 0, 0))
	make_sign(bus, "LAST BUS · HARBOR END", Vector3(0, 3.1, 1.27), NEON_LIME, 36)
	make_sign(bus, "LAST BUS · HARBOR END", Vector3(0, 3.1, -1.27), NEON_LIME, 36, 180.0)
	bus.position = Vector3(-80, 0, 2.6)
	refs["bus"] = bus

func _across_street(w: Node3D) -> void:
	var a := Node3D.new()
	a.name = "AcrossStreet"
	w.add_child(a)
	var fronts := [
		[Vector3(-16, 0, 17), Vector3(8, 6, 8), Color(0.55, 0.45, 0.9), "PIXEL ARCADE", NEON_CYAN],
		[Vector3(-6, 0, 17), Vector3(7, 4.5, 8), Color(0.95, 0.65, 0.35), "NOODLE BAR", NEON_PINK],
		[Vector3(18, 0, 17), Vector3(9, 7, 8), Color(0.35, 0.7, 0.65), "COPY + PRINT 24H", NEON_LIME],
		[Vector3(28, 0, -8), Vector3(7, 5, 10), Color(0.9, 0.5, 0.7), "THRIFT", NEON_GOLD],
		[Vector3(-24, 0, -8), Vector3(7, 4, 10), Color(0.6, 0.75, 0.95), "BIKE FIX", NEON_PINK],
	]
	refs["across_fronts"] = fronts      # TownArt builds the detailed facades (v4 art pass)
	for f in fronts:
		var pos: Vector3 = f[0]
		var size: Vector3 = f[1]
		_hide_mesh(box(a, size, pos + Vector3(0, size.y / 2, 0), f[2]))
		var front_z: float = pos.z - size.z / 2 - 0.05 if pos.z > 0 else pos.z + size.z / 2 + 0.05
		var face_rot := 180.0 if pos.z > 0 else 0.0
		make_sign(a, f[3], Vector3(pos.x, size.y - 0.8, front_z), f[4], 64, face_rot)
	# the polished new university sign... that everyone ignores
	box(a, Vector3(7, 1.2, 0.6), Vector3(4, 0.6, 12.2), Color(0.25, 0.2, 0.35))
	make_sign(a, "HARBOR STATE UNIVERSITY", Vector3(4, 0.75, 11.85), NEON_GOLD, 56, 180.0)
	make_sign(a, "est. this year (4-year degrees now!)", Vector3(4, 0.25, 11.85), Color(1, 1, 1), 22, 180.0)
	var sticker := make_sign(a, "(it's still the community college)", Vector3(6.6, 1.35, 11.85), Color(0.1, 0.1, 0.1), 18, 180.0, Color(1, 1, 0.6))
	sticker.rotation_degrees.z = -8.0
	refs["uni_sign"] = Vector3(4, 0.8, 12)

func _props(w: Node3D) -> void:
	for x in [-20.0, -6.0, 9.0, 24.0]:
		lamp(w, Vector3(x, 0, -0.4), Color(1.0, 0.6, 0.9) if int(x) % 2 == 0 else Color(0.5, 0.9, 1.0))
	for x in [-30.0, -2.0, 30.0]:
		tree(w, Vector3(x, 0, 10.5))
	tree(w, Vector3(-9, 0, -6))
	tree(w, Vector3(23, 0, -2.5))
	# sidewalk bench
	box(w, Vector3(2.2, 0.1, 0.6), Vector3(3.5, 0.5, -0.9), Color(0.3, 0.85, 0.9), true)
	box(w, Vector3(2.2, 0.6, 0.1), Vector3(3.5, 0.85, -1.2), Color(0.3, 0.85, 0.9), false)
	# laundry carts and a bike rack
	box(w, Vector3(0.8, 0.6, 0.6), Vector3(-2.5, 0.5, -3.2), Color(0.95, 0.4, 0.5), true)
	for i in range(4):
		cyl(w, 0.04, 0.8, Vector3(21 + i * 0.6, 0.4, -1.0), NEON_CYAN, false, 0.5)

func _bounds(w: Node3D) -> void:
	# Open world: the old invisible walls around the block are gone; the town
	# (TownBuilder) has its own outer bounds now.
	if true:
		return
	var inv := Color(0, 0, 0, 0)
	for b in [[Vector3(90, 6, 1), Vector3(0, 3, -21)], [Vector3(90, 6, 1), Vector3(0, 3, 14.5)],
			[Vector3(1, 6, 40), Vector3(-36, 3, -3)], [Vector3(1, 6, 40), Vector3(40, 3, -3)]]:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = b[0]
		cs.shape = sh
		sb.add_child(cs)
		sb.position = b[1]
		w.add_child(sb)

func _spots() -> void:
	var walk := -1.6   # sidewalk lane
	add_spot("cafe_counter", Vector3(15, 0, -11.2), [Vector3(15, 0, walk), Vector3(15, 0, -6)])
	add_spot("cafe_table", Vector3(13.1, 0, -6.4), [Vector3(15, 0, walk), Vector3(15, 0, -5)])
	add_spot("cafe_steps", Vector3(16.5, 0, -3.0), [Vector3(16.5, 0, walk)])
	add_spot("bus_stop", Vector3(-13.5, 0, -2.5), [Vector3(-13.5, 0, walk)])
	add_spot("bench", Vector3(3.5, 0, -0.6), [Vector3(3.5, 0, walk)])
	add_spot("laundry_counter", Vector3(-3, 0, -8.4), [Vector3(0, 0, walk), Vector3(0, 0, -6)])
	add_spot("washers", Vector3(1.5, 0, -12.2), [Vector3(0, 0, walk), Vector3(0, 0, -6)])
	add_spot("landing", Vector3(6.75, FLOOR_Y, -13.3), [Vector3(7.2, 0, walk), Vector3(7.2, 0, -2), Vector3(7.2, FLOOR_Y, -10)])
	add_spot("noodle_bar", Vector3(-6, 0, 12.2), [Vector3(-6, 0, 10.5)])
	add_spot("arcade", Vector3(-16, 0, 12.2), [Vector3(-16, 0, 10.5)])
	add_spot("on_bus", Vector3(-12.2, 0, 1.2), [Vector3(-12.2, 0, -1.6)], true)
	add_spot("east_edge", Vector3(34, 0, walk), [Vector3(34, 0, walk)], true)
	add_spot("west_edge", Vector3(-34, 0, walk), [Vector3(-34, 0, walk)], true)


# ---------- v2: rooms, interiors, street life ----------
func light(parent: Node, pos: Vector3, c: Color, rng := 6.0, interior := true) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = c
	l.omni_range = rng
	l.light_energy = 0.6
	l.position = pos
	parent.add_child(l)
	if interior:
		interior_lights.append(l)
	return l

func _apartment_rooms(a: Node3D, y0: float, ah: float) -> void:
	var wall := C_APT.darkened(0.06)
	# bedroom (back-left): partition x=-1.5 and z=-9.5 with a doorway
	box(a, Vector3(0.15, ah, 4.5), Vector3(-1.5, y0 + ah / 2, -11.75), wall)
	box(a, Vector3(2.7, ah, 0.15), Vector3(-4.65, y0 + ah / 2, -9.5), wall)
	box(a, Vector3(0.5, ah, 0.15), Vector3(-1.75, y0 + ah / 2, -9.5), wall)
	make_sign(a, "JULES", Vector3(-2.6, y0 + 2.45, -9.42), NEON_CYAN, 24)
	# bathroom (back-middle)
	box(a, Vector3(0.15, ah, 3.0), Vector3(1.5, y0 + ah / 2, -12.5), wall)
	box(a, Vector3(1.0, ah, 0.15), Vector3(-1.0, y0 + ah / 2, -11.0), wall)
	box(a, Vector3(1.0, ah, 0.15), Vector3(1.0, y0 + ah / 2, -11.0), wall)
	box(a, Vector3(3.0, 0.02, 3.0), Vector3(0, y0 + 0.012, -12.5), Color(0.85, 0.95, 1.0), false)  # tiles
	box(a, Vector3(0.45, 0.45, 0.6), Vector3(-1.0, y0 + 0.23, -13.5), Color(1, 1, 1))     # toilet
	box(a, Vector3(0.45, 0.5, 0.15), Vector3(-1.0, y0 + 0.6, -13.85), Color(1, 1, 1))
	box(a, Vector3(0.6, 0.15, 0.45), Vector3(0.4, y0 + 0.85, -13.7), Color(1, 1, 1))      # sink
	box(a, Vector3(0.5, 0.6, 0.03), Vector3(0.4, y0 + 1.5, -13.9), Color(0.7, 0.9, 1.0), false, 0.3)  # mirror
	box(a, Vector3(1.0, 0.08, 1.0), Vector3(1.0, y0 + 0.04, -11.7), Color(0.4, 0.8, 0.95))   # shower tray
	box(a, Vector3(0.03, 1.9, 1.0), Vector3(0.48, y0 + 1.0, -11.7), Color(0.6, 0.9, 1.0), false, 0.2)
	make_sign(a, "BATH", Vector3(0, y0 + 2.45, -10.92), NEON_PINK, 22)
	# kitchenette (back-right, by the front door)
	box(a, Vector3(3.0, 0.9, 0.7), Vector3(3.5, y0 + 0.45, -13.5), Color(0.95, 0.95, 0.98))
	box(a, Vector3(3.0, 0.06, 0.75), Vector3(3.5, y0 + 0.93, -13.5), Color(0.3, 0.3, 0.4))
	box(a, Vector3(0.5, 0.02, 0.4), Vector3(2.6, y0 + 0.97, -13.5), Color(0.15, 0.15, 0.2))   # stove
	cyl(a, 0.12, 0.02, Vector3(2.5, y0 + 0.98, -13.4), NEON_PINK, false, 1.0)
	box(a, Vector3(0.5, 0.15, 0.4), Vector3(4.2, y0 + 0.9, -13.5), Color(0.75, 0.8, 0.85))  # sink
	box(a, Vector3(0.8, 1.9, 0.7), Vector3(5.45, y0 + 0.95, -13.5), Color(0.45, 0.85, 0.9))  # fridge
	box(a, Vector3(0.05, 0.6, 0.05), Vector3(5.1, y0 + 1.3, -13.13), Color(0.9, 0.9, 0.95))
	make_sign(a, "milk\n(Mara's?)", Vector3(5.45, y0 + 1.5, -13.13), Color(0.1, 0.1, 0.1), 14, 0.0, Color(1, 1, 0.7))
	box(a, Vector3(3.0, 0.5, 0.4), Vector3(3.5, y0 + 1.9, -13.75), Color(0.75, 0.55, 0.35))  # shelf
	for i in 4:
		cyl(a, 0.08, 0.22, Vector3(2.4 + i * 0.6, y0 + 2.25, -13.7), [NEON_PINK, NEON_CYAN, NEON_GOLD, NEON_LIME][i])
	# small dining table
	cyl(a, 0.5, 0.05, Vector3(3.5, y0 + 0.75, -9.6), Color(1, 1, 1))
	cyl(a, 0.06, 0.75, Vector3(3.5, y0 + 0.37, -9.6), C_TRIM, true)
	for dx in [-0.75, 0.75]:
		cyl(a, 0.2, 0.45, Vector3(3.5 + dx, y0 + 0.22, -9.6), NEON_GOLD.darkened(0.2), true)
	# living room: TV, radio, plants, sticky note for the couch spot
	box(a, Vector3(1.8, 0.45, 0.5), Vector3(-1, y0 + 0.22, -8.7), C_TRIM, true)
	box(a, Vector3(1.6, 0.9, 0.08), Vector3(-1, y0 + 0.95, -8.7), Color(0.05, 0.05, 0.08))
	refs["tv_screen"] = box(a, Vector3(1.45, 0.78, 0.02), Vector3(-1, y0 + 0.95, -8.65), Color(0.3, 0.6, 1.0), false, 1.2)
	refs["radio"] = Vector3(0.4, y0, -8.7)
	box(a, Vector3(0.45, 0.28, 0.2), Vector3(0.4, y0 + 0.6, -8.7), Color(0.95, 0.45, 0.3), true)
	cyl(a, 0.07, 0.02, Vector3(0.3, y0 + 0.6, -8.59), Color(0.1, 0.1, 0.1), false, 0.0, Vector3(90, 0, 0))
	sound_spots["radio"] = Vector3(0.4, y0 + 0.6, -8.7)
	for pp in [Vector3(-5.5, y0, -4.6), Vector3(5.4, y0, -4.6), Vector3(1.9, y0, -9.0)]:
		cyl(a, 0.2, 0.4, pp + Vector3(0, 0.2, 0), Color(0.9, 0.5, 0.3), true)
		sphere(a, 0.35, pp + Vector3(0, 0.65, 0), Color(0.35, 0.85, 0.5))
	refs["couch_note"] = make_sign(a, "couch goes here\n(someday)", Vector3(-1, y0 + 0.4, -5.9), Color(0.1, 0.1, 0.1), 20, 0.0, Color(1, 1, 0.5))
	refs["couch_note"].billboard = BaseMaterial3D.BILLBOARD_ENABLED
	refs["couch_note"].add_to_group("debug_label")   # looks pass: hide the placeholder except in F1 debug
	refs["couch_note"].set_meta("wanted", true)
	refs["couch_note"].visible = false
	light(a, Vector3(-1, y0 + 2.5, -6.5), Color(1.0, 0.85, 0.7), 7.0)
	light(a, Vector3(-3.7, y0 + 2.5, -11.7), Color(0.7, 0.85, 1.0), 5.0)
	light(a, Vector3(3.5, y0 + 2.5, -11.5), Color(1.0, 0.9, 0.75), 5.0)

func zone_details() -> void:
	var w := Node3D.new()
	w.name = "ZoneDetails"
	root.add_child(w)
	_laundromat_details(w)
	_cafe_details(w)
	_street_details(w)

func _laundromat_details(w: Node3D) -> void:
	# tumbling drums (overlay discs on the existing machines)
	for i in range(7):
		var x := -5.0 + i * 1.3
		for yy in [0.55, 1.55]:
			var d := Node3D.new()
			d.position = Vector3(x, yy, -12.8)
			w.add_child(d)
			var cols := [Color(1.0, 0.4, 0.6), Color(0.3, 0.7, 1.0), Color(1.0, 0.9, 0.3)]
			for k in 3:
				var ang := k * TAU / 3.0
				box(d, Vector3(0.13, 0.1, 0.02), Vector3(cos(ang), sin(ang), 0) * 0.14, cols[(i + k) % 3], false)
			d.set_meta("speed", 2.0 + float((i * 7 + int(yy * 10)) % 5))
			spinners.append(d)
	# waiting chairs, change machine, vending machine, bulletin board, ceiling lights
	for i in 4:
		box(w, Vector3(0.6, 0.08, 0.6), Vector3(-5.5, 0.45, -5.2 - i * 0.75), [NEON_PINK, NEON_CYAN, NEON_GOLD, NEON_LIME][i].darkened(0.2), true)
		box(w, Vector3(0.08, 0.6, 0.6), Vector3(-5.82, 0.75, -5.2 - i * 0.75), C_TRIM, false)
	box(w, Vector3(0.7, 1.7, 0.6), Vector3(5.4, 0.85, -12.8), Color(0.2, 0.25, 0.4), true)   # vending
	box(w, Vector3(0.5, 1.2, 0.02), Vector3(5.3, 1.0, -12.49), NEON_CYAN, false, 1.0)
	make_sign(w, "SNAX", Vector3(5.4, 1.85, -12.49), NEON_PINK, 26)
	box(w, Vector3(0.5, 0.9, 0.4), Vector3(5.6, 0.95, -6.2), Color(0.7, 0.72, 0.78), true)    # change machine
	make_sign(w, "CHANGE", Vector3(5.32, 1.1, -6.2), NEON_GOLD, 20, -90.0)
	box(w, Vector3(0.05, 1.1, 1.8), Vector3(-5.88, 1.9, -10.5), Color(0.7, 0.5, 0.3), false)  # cork board
	var flyers := [["LOST: red hoodie\n(it's pink now)", Color(1, 0.85, 0.85)], ["Python tutoring\n$10 / ask Dot*", Color(0.85, 1, 0.9)],
		["SAVE THE LAST BUS\npetition at the cafe", Color(1, 1, 0.7)], ["Band needs drummer\n(no drums pls)", Color(0.85, 0.9, 1)]]
	for i in flyers.size():
		var fy := 2.15 - float(i / 2) * 0.5
		var fz := -11.0 + (i % 2) * 0.9
		box(w, Vector3(0.02, 0.42, 0.75), Vector3(-5.85, fy, fz), flyers[i][1], false)
		make_sign(w, flyers[i][0], Vector3(-5.83, fy, fz), Color(0.1, 0.1, 0.15), 11, 90.0, Color(1, 1, 1))
	for x in [-3.0, 1.5]:
		box(w, Vector3(2.2, 0.06, 0.25), Vector3(x, 3.1, -9.0), Color(1, 1, 1), false, 1.0)
		light(w, Vector3(x, 2.7, -9.0), Color(0.85, 0.95, 1.0), 6.0)
	box(w, Vector3(1.0, 0.5, 0.6), Vector3(-1.2, 0.25, -8.2), Color(0.95, 0.4, 0.5), true)     # laundry basket cart
	box(w, Vector3(0.8, 0.35, 0.5), Vector3(-1.2, 0.68, -8.2), Color(0.9, 0.9, 1.0), false)
	refs["laundry_table"] = Vector3(-3, 0, -6.9)
	sound_spots["laundromat"] = Vector3(0, 1.4, -10)

func _cafe_details(w: Node3D) -> void:
	# pastry case, window bar, sofa nook, pendant lights, chalkboard, plants
	box(w, Vector3(1.6, 0.5, 0.6), Vector3(17.2, 1.35, -10.0), Color(0.75, 0.95, 1.0), false, 0.25)
	for i in 4:
		sphere(w, 0.1, Vector3(16.65 + i * 0.36, 1.22, -10.0), [Color(0.9, 0.6, 0.3), Color(0.95, 0.4, 0.6), Color(0.6, 0.35, 0.2), Color(1, 0.85, 0.4)][i])
	for x in [11.0, 12.0, 18.0, 19.0]:
		cyl(w, 0.2, 0.75, Vector3(x, 0.37, -4.6), NEON_CYAN.darkened(0.3), true)
	box(w, Vector3(2.6, 0.06, 0.4), Vector3(11.5, 1.05, -4.35), Color(0.55, 0.35, 0.25), false)
	box(w, Vector3(2.6, 0.06, 0.4), Vector3(18.5, 1.05, -4.35), Color(0.55, 0.35, 0.25), false)
	box(w, Vector3(0.9, 0.45, 2.4), Vector3(19.4, 0.25, -8.0), Color(0.55, 0.3, 0.7), true)  # sofa nook
	box(w, Vector3(0.25, 0.6, 2.4), Vector3(19.8, 0.7, -8.0), Color(0.5, 0.25, 0.65), false)
	for x in [12.5, 15.0, 17.5]:
		cyl(w, 0.01, 0.9, Vector3(x, 3.15, -7.0), Color(0.1, 0.1, 0.1))
		sphere(w, 0.18, Vector3(x, 2.65, -7.0), NEON_GOLD, 1.5)
	light(w, Vector3(15, 2.6, -7.0), Color(1.0, 0.8, 0.55), 9.0)
	light(w, Vector3(15, 2.6, -10.5), Color(1.0, 0.75, 0.6), 5.0)
	box(w, Vector3(0.05, 1.2, 1.6), Vector3(10.12, 1.8, -7.5), Color(0.12, 0.15, 0.15), false)
	make_sign(w, "TODAY\nlunch w/ a regular\n= 10% happier", Vector3(10.16, 1.8, -7.5), Color(1, 1, 1), 16, 90.0)
	for pp in [Vector3(10.6, 0, -11.5), Vector3(19.4, 0, -11.5)]:
		cyl(w, 0.25, 0.5, pp + Vector3(0, 0.25, 0), Color(0.95, 0.85, 0.7), true)
		sphere(w, 0.45, pp + Vector3(0, 0.85, 0), Color(0.3, 0.8, 0.45))
	var open_sign := box(w, Vector3(0.9, 0.35, 0.03), Vector3(18.5, 2.3, -3.87), NEON_PINK, false, 2.5)
	var om: StandardMaterial3D = (open_sign.get_child(0) as MeshInstance3D).material_override
	blinkers.append(om)
	make_sign(w, "OPEN", Vector3(18.5, 2.3, -3.84), Color(1, 1, 1), 26)
	# string lights along the awning
	for i in 14:
		sphere(w, 0.06, Vector3(10.3 + i * 0.72, 2.55 - 0.12 * sin(i * 0.9), -2.4), [NEON_PINK, NEON_GOLD, NEON_CYAN][i % 3], 2.0)
	# cafe steps railing (for the bag-on-the-railing beat)
	for x in [17.4, 18.4, 19.4]:
		cyl(w, 0.04, 0.95, Vector3(x, 0.47, -3.05), Color(0.75, 0.78, 0.85), true)
	cyl(w, 0.045, 2.1, Vector3(18.4, 0.95, -3.05), Color(0.75, 0.78, 0.85), false, 0.0, Vector3(0, 0, 90))
	refs["railing"] = Vector3(18.4, 0, -3.05)
	refs["cafe_counter_front"] = Vector3(15, 0, -9.2)
	refs["lunch_seat"] = Vector3(11.5, 0.0, -6.4)
	sound_spots["cafe"] = Vector3(15, 1.4, -8)
	sound_spots["neon"] = Vector3(15, 4.2, -4.1)

func _street_details(w: Node3D) -> void:
	# parked cars on the far side (the bus lane stays clear)
	# Dec 11: 0.3 m closer to the kerb so the eastbound traffic lane (z 5.6) clears them
	var cars := [[Vector3(-22, 0, 7.9), Color(0.95, 0.35, 0.45)], [Vector3(-2, 0, 7.9), Color(0.3, 0.75, 0.95)], [Vector3(24, 0, 7.9), Color(0.95, 0.85, 0.3)]]
	for c in cars:
		var car := Node3D.new()
		car.add_to_group("cafe_row_parked")
		car.position = c[0]
		w.add_child(car)
		box(car, Vector3(4.0, 0.8, 1.8), Vector3(0, 0.65, 0), c[1])
		box(car, Vector3(2.2, 0.6, 1.6), Vector3(-0.2, 1.35, 0), c[1].lightened(0.2), false)
		box(car, Vector3(2.0, 0.45, 1.62), Vector3(-0.2, 1.35, 0), Color(0.5, 0.8, 1.0), false, 0.3)
		for x in [-1.3, 1.3]:
			for z in [-0.9, 0.9]:
				cyl(car, 0.33, 0.25, Vector3(x, 0.33, z), Color(0.1, 0.1, 0.12), false, 0.0, Vector3(90, 0, 0))
		box(car, Vector3(0.05, 0.18, 1.4), Vector3(2.01, 0.75, 0), Color(1, 0.95, 0.7), false, 1.5)
	# hydrant, mailbox, trash + recycling, newspaper box, planters
	cyl(w, 0.16, 0.7, Vector3(-8.5, 0.35, -0.5), Color(0.95, 0.25, 0.3), true)
	sphere(w, 0.17, Vector3(-8.5, 0.72, -0.5), Color(0.95, 0.25, 0.3))
	box(w, Vector3(0.5, 1.0, 0.45), Vector3(-17.5, 0.5, -0.6), Color(0.2, 0.4, 0.9), true)
	make_sign(w, "MAIL", Vector3(-17.5, 0.8, -0.37), Color(1, 1, 1), 18)
	for i in 2:
		cyl(w, 0.28, 0.85, Vector3(9.4 + i * 0.65, 0.42, -3.4), [Color(0.3, 0.3, 0.35), Color(0.2, 0.6, 0.95)][i], true)
	box(w, Vector3(0.5, 0.9, 0.45), Vector3(-10.5, 0.45, -0.6), Color(0.95, 0.75, 0.2), true)
	make_sign(w, "HARBOR\nHERALD", Vector3(-10.5, 0.65, -0.37), Color(0.1, 0.1, 0.1), 14)
	for x in [-26.0, 13.0, 30.0]:
		box(w, Vector3(1.4, 0.45, 0.7), Vector3(x, 0.22, -0.4), Color(0.75, 0.55, 0.45), true)
		for k in 3:
			sphere(w, 0.25, Vector3(x - 0.45 + k * 0.45, 0.6, -0.4), [NEON_PINK, NEON_GOLD, Color(0.4, 0.9, 0.5)][k].lightened(0.2))
	# crosswalk signal
	cyl(w, 0.06, 3.0, Vector3(-4.4, 1.5, -0.3), C_TRIM, true)
	refs["walk_signal"] = box(w, Vector3(0.35, 0.35, 0.15), Vector3(-4.4, 2.8, -0.2), NEON_LIME, false, 2.0)
	# string lights across the street + overhead banner
	for i in 20:
		var tx := i / 19.0
		sphere(w, 0.07, Vector3(1.0 + tx * 0.0, 5.2 - 0.8 * sin(tx * PI), -0.2 + tx * 11.0), [NEON_PINK, NEON_CYAN, NEON_GOLD][i % 3], 2.0)
	box(w, Vector3(6.0, 0.9, 0.05), Vector3(4.0, 5.0, 4.5), Color(0.2, 0.1, 0.4), false)
	make_sign(w, "SUMMER ON CAFE ROW · late nights · last bus 23:45", Vector3(4.0, 5.0, 4.53), NEON_GOLD, 22)
	make_sign(w, "SUMMER ON CAFE ROW · late nights · last bus 23:45", Vector3(4.0, 5.0, 4.47), NEON_GOLD, 22, 180.0)
	# a little noodle cart across the street
	box(w, Vector3(1.6, 1.0, 0.9), Vector3(-9.5, 0.5, 11.6), Color(0.95, 0.4, 0.35), true)
	box(w, Vector3(1.9, 0.08, 1.2), Vector3(-9.5, 1.9, 11.6), Color(1, 0.9, 0.4), false)
	for x in [-10.3, -8.7]:
		cyl(w, 0.03, 0.9, Vector3(x, 1.45, 11.6), C_TRIM)
	make_sign(w, "DUMPLINGS", Vector3(-9.5, 0.7, 11.14), Color(1, 1, 1), 20, 180.0)
	sound_spots["street"] = Vector3(0, 1.5, 3)


## v9: apply one of Graphy 2's route materials if it's there (falls back to the plain colour).
func _route_mat(n: Node, path: String) -> void:
	if not ResourceLoader.exists(path):
		return
	for c in n.get_children():
		if c is MeshInstance3D:
			(c as MeshInstance3D).material_override = load(path)
