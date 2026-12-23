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
var spots := {}        # name -> {"pos": Vector3, "exits": Array[Vector3], "hidden": bool}
var refs := {}         # important nodes: pc, couch, landing_couch_spot, bus, etc.

func _init(r: Node3D) -> void:
	root = r

# ---------- helpers ----------
func mat(c: Color, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	m.specular_mode = BaseMaterial3D.SPECULAR_TOON
	m.roughness = 0.85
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
	parent.add_child(l)
	return l

func lamp(parent: Node, pos: Vector3, c: Color) -> void:
	cyl(parent, 0.07, 4.0, pos + Vector3(0, 2.0, 0), C_TRIM, true)
	sphere(parent, 0.25, pos + Vector3(0, 4.1, 0), c, 2.0)
	var l := OmniLight3D.new()
	l.light_color = c
	l.omni_range = 9.0
	l.light_energy = 0.0
	l.position = pos + Vector3(0, 3.8, 0)
	parent.add_child(l)
	lamps.append(l)

func tree(parent: Node, pos: Vector3) -> void:
	cyl(parent, 0.15, 1.6, pos + Vector3(0, 0.8, 0), Color(0.45, 0.3, 0.25), true)
	sphere(parent, 1.0, pos + Vector3(0, 2.2, 0), Color(0.35, 0.85, 0.55))
	sphere(parent, 0.7, pos + Vector3(0.5, 2.8, 0.2), Color(0.45, 0.92, 0.6))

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
	box(b, Vector3(2.2, h, 0.2), Vector3(-5, h / 2, -4), C_LAUNDRY)         # front left
	box(b, Vector3(2.2, h, 0.2), Vector3(5, h / 2, -4), C_LAUNDRY)          # front right
	box(b, Vector3(7.8, 0.7, 0.25), Vector3(0, h - 0.35, -4), C_TRIM)       # header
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
	box(b, Vector3(2, 0.2, hyp), Vector3(7.2, FLOOR_Y / 2 - 0.1, -6), Color(0.95, 0.75, 0.3), true, 0.0, Vector3(ang, 0, 0))
	for i in range(12):   # painted step stripes
		var t := (i + 0.5) / 12.0
		box(b, Vector3(2.02, 0.03, 0.12), Vector3(7.2, FLOOR_Y * t + 0.01, -2 - 8.0 * t), C_TRIM, false, 0.0, Vector3(ang, 0, 0))
	box(b, Vector3(0.1, 1.0, hyp), Vector3(8.25, FLOOR_Y / 2 + 0.5, -6), NEON_PINK, true, 1.2, Vector3(ang, 0, 0))  # rail
	box(b, Vector3(2.2, 0.2, 4), Vector3(7.2, FLOOR_Y - 0.1, -12), Color(0.95, 0.75, 0.3))   # landing
	box(b, Vector3(0.1, 1.0, 4), Vector3(8.25, FLOOR_Y + 0.5, -12), NEON_PINK, true, 1.2)
	# stairwell door up to the third-floor unit (the upstairs neighbor)
	box(b, Vector3(2.2, 2.6, 0.15), Vector3(7.2, FLOOR_Y + 1.3, -14.05), Color(0.35, 0.3, 0.6), true)
	box(b, Vector3(1.1, 2.1, 0.05), Vector3(7.2, FLOOR_Y + 1.05, -13.95), Color(0.95, 0.75, 0.3), false)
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
	box(a, Vector3(3, 1.4, 0.05), Vector3(-2, y0 + 1.6, -13.88), Color(0.5, 0.8, 1.0), false, 0.5)  # window
	box(a, Vector3(5.8, 0.02, 4), Vector3(-1, y0 + 0.01, -9), Color(0.6, 0.35, 0.85), false)       # rug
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
	# bed, shelf, posters
	box(a, Vector3(2.0, 0.5, 3.0), Vector3(4.4, y0 + 0.25, -12.3), Color(0.25, 0.3, 0.6))
	box(a, Vector3(2.0, 0.2, 2.2), Vector3(4.4, y0 + 0.6, -11.9), Color(0.95, 0.5, 0.65))
	box(a, Vector3(1.0, 0.2, 0.6), Vector3(4.4, y0 + 0.65, -13.4), Color(1, 1, 1))
	box(a, Vector3(1.2, 1.6, 0.05), Vector3(1.5, y0 + 1.6, -13.88), NEON_LIME, false, 0.8)
	make_sign(a, "HACK THE\nPLANET\n(legally)", Vector3(1.5, y0 + 1.6, -13.84), Color(0.1, 0.1, 0.2), 22, 0.0, Color(0.8, 1, 0.4))
	# the couch that made it upstairs (free-roam state)
	refs["couch"] = make_couch(a, Vector3(-1, y0, -6.0), 180.0)
	refs["couch_seat"] = Vector3(-1, y0, -6.3)

func make_couch(parent: Node, pos: Vector3, rot_y := 0.0) -> Node3D:
	var c := Node3D.new()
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
	box(c, Vector3(3, h, 0.2), Vector3(11.5, h / 2, -4), C_CAFE)
	box(c, Vector3(3, h, 0.2), Vector3(18.5, h / 2, -4), C_CAFE)
	box(c, Vector3(4, 1.0, 0.2), Vector3(15, h - 0.5, -4), C_CAFE)
	box(c, Vector3(10.4, 0.3, 8.4), Vector3(15, h + 0.15, -8), C_TRIM)
	box(c, Vector3(10.4, 0.15, 1.8), Vector3(15, 2.9, -3.2), Color(1.0, 0.85, 0.35), false, 0.0, Vector3(-15, 0, 0))  # awning
	for i in range(6):
		box(c, Vector3(0.8, 0.16, 1.8), Vector3(10.8 + i * 1.7, 2.92, -3.2), Color(1, 1, 1), false, 0.0, Vector3(-15, 0, 0))
	make_sign(c, "CAFE ROW COFFEE", Vector3(15, h + 0.9, -4.1), NEON_PINK, 72)
	make_sign(c, "open late · closers ride the last bus", Vector3(15, h + 0.35, -4.1), NEON_GOLD, 26)
	box(c, Vector3(5.5, 0.08, 0.08), Vector3(15, h + 0.55, -4.12), NEON_CYAN, false, 2.0)
	# windows in front segments
	for x in [11.5, 18.5]:
		box(c, Vector3(2.2, 1.4, 0.05), Vector3(x, 1.6, -3.88), Color(1.0, 0.9, 0.6), false, 0.7)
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
	box(bus, Vector3(9, 2.6, 2.5), Vector3(0, 1.6, 0), Color(0.98, 0.82, 0.2), false)
	box(bus, Vector3(9.02, 0.7, 2.52), Vector3(0, 2.0, 0), Color(0.3, 0.8, 1.0), false, 0.8)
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
	for f in fronts:
		var pos: Vector3 = f[0]
		var size: Vector3 = f[1]
		box(a, size, pos + Vector3(0, size.y / 2, 0), f[2])
		var front_z: float = pos.z - size.z / 2 - 0.05 if pos.z > 0 else pos.z + size.z / 2 + 0.05
		var face_rot := 180.0 if pos.z > 0 else 0.0
		make_sign(a, f[3], Vector3(pos.x, size.y - 0.8, front_z), f[4], 64, face_rot)
		for i in range(3):
			box(a, Vector3(1.2, 1.0, 0.05), Vector3(pos.x - size.x / 3 + i * size.x / 3, size.y * 0.45, front_z), Color(1, 0.9, 0.6), false, 0.8)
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
	add_spot("landing", Vector3(7.4, FLOOR_Y, -12.8), [Vector3(7.2, 0, walk), Vector3(7.2, 0, -2), Vector3(7.2, FLOOR_Y, -10)])
	add_spot("noodle_bar", Vector3(-6, 0, 12.2), [Vector3(-6, 0, 10.5)])
	add_spot("arcade", Vector3(-16, 0, 12.2), [Vector3(-16, 0, 10.5)])
	add_spot("east_edge", Vector3(34, 0, walk), [Vector3(34, 0, walk)], true)
	add_spot("west_edge", Vector3(-34, 0, walk), [Vector3(-34, 0, walk)], true)
