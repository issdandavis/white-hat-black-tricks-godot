extends Node3D
## Dec 22: the Pixel Arcade from the inside (scenes/interiors/pixel_arcade.tscn), on the same Interiors system as the
## cafe and the pawn shop. It matches the painted shop window (assets/interiors/interior_arcade_1024x512.png): dark
## indigo, a row of colourful machines, confetti on the floor, PLAYER ONE in neon.
## Room-local: floor y = 0, street door on +Z, machines along -Z, the counter and the Lyceum Wall on -X.
##   Every word is in data/pixel_arcade.json. A machine with a "game" works: $1 a go, like the machine in the street
##   (Needs.use_station), then ArcadeHost opens the cabinet. The other machines carry a note.
##   The machines only take three letters; the Lyceum Wall takes whole names. After a new high score Marlow* chalks it
##   up (or Jules does, when nobody is at the counter): flags.arcade.wall = {cabinet: score}, beside hi and plays.

const DATA := "res://data/pixel_arcade.json"
const W := 12.0
const D := 9.0
const H := 3.3
const ROW_Z := -3.8                        # the middle of the machines
const REACH := 1.15
const WALL := Color(0.17, 0.14, 0.34)
const WALL_LOW := Color(0.3, 0.16, 0.46)
const DARK := Color(0.05, 0.04, 0.09)
const CREAM := Color(0.98, 0.94, 0.84)
const GOLD := Color(1.0, 0.8, 0.25)
const PINK := Color(1.0, 0.35, 0.75)
const CYAN := Color(0.3, 0.9, 1.0)
const CHALK := Color(0.9, 0.91, 0.86)

## Room-local anchors the interior system and the loop read.
var spawn := Vector3(0, 0.1, 3.0)
var exit_door := Vector3(0, 0, 4.1)
var counter_front := Vector3(-3.35, 0, 1.9)
var title := "Pixel Arcade"

var main: Node
var words := {}
var spots: Array = []                      # [[key, room-local place]]
var keeper: PersonModel
var regular: PersonModel
var _shifts: Array = []                    # [[from minute, to minute]] behind the counter
var _keeper_lines: Array = []
var _next := {}                            # who -> the next line
var _hi := {}                              # cabinet -> the label with its best score
var _demos: Array = []                     # the working machines' own screens: {vp, view, session, id}
var _board: Node3D
var _away: Node3D
var _away_label: Label3D
var _claw: Node3D
var _t := 0.0
var _frame := 0
var _was_open := false

func setup(m: Node) -> void:
	main = m
	words = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	var w: WorldBuilder = main.world
	_shell(w)
	for d in words["machines"]:
		if d.get("claw", false):
			_claw_machine(w, d)
		else:
			_machine(w, d)
	_counter(w)
	_lyceum_wall(w)
	_corner(w)
	for l in [[Vector3(-2.6, 2.6, -1.3), Color(1.0, 0.55, 0.88), 2.3, 6.5], [Vector3(2.4, 2.6, -1.3), Color(0.55, 0.84, 1.0), 2.2, 6.5],
			[Vector3(-3.4, 2.6, 2.0), Color(1.0, 0.86, 0.66), 2.2, 5.0], [Vector3(3.9, 2.6, 2.4), Color(0.85, 0.7, 1.0), 2.2, 5.5]]:
		w.cyl(self, 0.2, 0.05, Vector3(l[0].x, H - 0.03, l[0].z), l[1], false, 2.0)
		var o := OmniLight3D.new()         # four small lights, no shadows
		o.position = l[0]
		o.light_color = l[1]
		o.light_energy = l[2]
		o.omni_range = l[3]
		add_child(o)
	_refresh()

# ------------------------------------------------------------------ the room
func _shell(w: WorldBuilder) -> void:
	w.box(self, Vector3(W + 0.4, 0.3, D + 0.4), Vector3(0, -0.15, 0), DARK)
	for s in [[Vector3(W + 0.4, H, 0.2), Vector3(0, H / 2, -D / 2 - 0.1)], [Vector3(0.2, H, D), Vector3(-W / 2 - 0.1, H / 2, 0)],
			[Vector3(0.2, H, D), Vector3(W / 2 + 0.1, H / 2, 0)], [Vector3((W - 1.6) / 2, H, 0.2), Vector3(-(W + 1.6) / 4, H / 2, D / 2 + 0.1)],
			[Vector3((W - 1.6) / 2, H, 0.2), Vector3((W + 1.6) / 4, H / 2, D / 2 + 0.1)], [Vector3(1.6, 0.9, 0.2), Vector3(0, H - 0.45, D / 2 + 0.1)]]:
		w.box(self, s[0], s[1], WALL)
	w.box(self, Vector3(1.2, 2.4, 0.06), Vector3(0, 1.2, D / 2 + 0.02), Color(0.42, 0.3, 0.62), true, 0.15)     # street door (closed)
	w.box(self, Vector3(W, 0.1, D), Vector3(0, H + 0.05, 0), DARK, false)
	for sx in [-1.0, 1.0]:                 # a band along the walls, a neon tube above it
		w.box(self, Vector3(0.04, 0.95, D), Vector3(sx * (W / 2 - 0.02), 0.475, 0), WALL_LOW, false)
		w.box(self, Vector3(0.05, 0.05, D - 0.3), Vector3(sx * (W / 2 - 0.04), 2.98, 0), PINK if sx < 0 else CYAN, false, 1.8)
	w.box(self, Vector3(W - 0.3, 0.05, 0.05), Vector3(0, 2.98, -D / 2 + 0.04), PINK.lerp(CYAN, 0.5), false, 1.6)
	var carpet := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(W, D)
	carpet.mesh = pm
	carpet.material_override = _carpet()
	carpet.position.y = 0.004
	add_child(carpet)
	_label(self, str(words["signs"]["neon"]), Vector3(-1.1, 2.68, -D / 2 + 0.06), Color(1.0, 0.93, 1.0), 0.34, 0.0, 14, PINK)
	_label(self, str(words["signs"]["exit"]), Vector3(0, 2.62, D / 2 - 0.04), GOLD, 0.16, 180.0, 8)

## Dark indigo with confetti, drawn once.
static func _carpet() -> StandardMaterial3D:
	var im := Image.create(128, 128, false, Image.FORMAT_RGB8)
	im.fill(Color(0.1, 0.08, 0.2))
	var rng := RandomNumberGenerator.new()
	rng.seed = 86
	var cols := [PINK, CYAN, GOLD, Color(0.4, 0.9, 0.6), Color(0.98, 0.5, 0.3)]
	for i in 110:
		var c: Color = cols[rng.randi() % cols.size()]
		var p := Vector2i(rng.randi_range(2, 120), rng.randi_range(2, 120))
		c = c.darkened(rng.randf_range(0.05, 0.4))
		if i % 3 == 0:
			im.fill_rect(Rect2i(p, Vector2i(2, 2)), c)
		elif i % 3 == 1:
			im.fill_rect(Rect2i(p, Vector2i(5, 1)), c)
		else:
			im.fill_rect(Rect2i(p, Vector2i(1, 4)), c)
			im.fill_rect(Rect2i(p, Vector2i(4, 1)), c)
	im.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(im)
	m.uv1_scale = Vector3(5, 4, 1)
	m.roughness = 1.0
	return m

## Text with a height in metres (sharp at any size, unlike a sign with a tiny font).
func _label(parent: Node3D, text: String, pos: Vector3, c: Color, height: float, rot_y := 0.0, outline := 0, out_c := DARK) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = 72
	l.pixel_size = height / 72.0
	l.modulate = c
	l.outline_size = outline
	l.outline_modulate = out_c
	l.position = pos
	l.rotation_degrees.y = rot_y
	l.double_sided = false
	l.line_spacing = -6.0
	parent.add_child(l)
	return l

## Make a label no wider than this (metres).
func _fit(l: Label3D, width: float) -> Label3D:
	var px := 1.0
	for line in l.text.split("\n"):
		px = maxf(px, ThemeDB.fallback_font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, l.font_size).x)
	l.pixel_size = minf(l.pixel_size, width / px)
	return l

# ------------------------------------------------------------------ the machines
func _machine(w: WorldBuilder, d: Dictionary) -> void:
	var n := Node3D.new()
	n.name = "Machine_" + str(d["name"]).validate_node_name()
	n.position = Vector3(float(d["x"]), 0, ROW_Z)
	add_child(n)
	var k := 1.17 if d.get("big", false) else 1.0
	var col := Color(str(d["color"]))
	var id := str(d.get("game", ""))
	var screen: Texture2D = _demo(id) if id != "" else null
	var works := screen != null
	var b := func(size: Vector3, pos: Vector3, c: Color, solid := false, emit := 0.0, rot := Vector3.ZERO) -> void:
		w.box(n, size * k, pos * k, c, solid, emit, rot)
	b.call(Vector3(0.74, 0.92, 0.7), Vector3(0, 0.46, 0), col, true)
	b.call(Vector3(0.74, 1.12, 0.46), Vector3(0, 1.48, -0.12), col, true)
	for sx in [-1.0, 1.0]:                 # cheeks beside the screen
		b.call(Vector3(0.05, 1.1, 0.3), Vector3(sx * 0.345, 1.47, 0.24), col.darkened(0.25))
	b.call(Vector3(0.68, 0.1, 0.02), Vector3(0, 0.07, 0.352), DARK)
	b.call(Vector3(0.24, 0.3, 0.02), Vector3(0, 0.46, 0.352), DARK)
	for sx in [-0.05, 0.05]:
		b.call(Vector3(0.03, 0.05, 0.01), Vector3(sx, 0.5, 0.366), Color(1.0, 0.55, 0.2), false, 2.0 if works else 0.0)
	b.call(Vector3(0.74, 0.08, 0.34), Vector3(0, 0.98, 0.26), DARK, false, 0.0, Vector3(14, 0, 0))
	w.cyl(n, 0.011 * k, 0.1 * k, Vector3(-0.2, 1.06, 0.27) * k, Color(0.8, 0.8, 0.85))
	w.sphere(n, 0.028 * k, Vector3(-0.2, 1.12, 0.27) * k, Color(0.95, 0.25, 0.3), 0.2)
	for bt in [[0.02, Color(1.0, 0.65, 0.2)], [0.11, Color(0.3, 0.85, 0.95)], [0.2, Color(0.95, 0.35, 0.35)]]:
		w.cyl(n, 0.026 * k, 0.03 * k, Vector3(float(bt[0]), 1.03, 0.28) * k, bt[1], false, 0.7 if works else 0.0, Vector3(14, 0, 0))
	b.call(Vector3(0.64, 0.5, 0.03), Vector3(0, 1.4, 0.13), DARK)
	var glass := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.6, 0.3375) * k
	glass.mesh = q
	glass.position = Vector3(0, 1.4, 0.148) * k
	var gm := StandardMaterial3D.new()
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.albedo_color = Color(1, 1, 1) if works else Color(0.045, 0.045, 0.07)
	gm.albedo_texture = screen
	glass.material_override = gm
	n.add_child(glass)
	b.call(Vector3(0.74, 0.2, 0.36), Vector3(0, 1.94, 0.1), col.darkened(0.15))
	b.call(Vector3(0.7, 0.165, 0.02), Vector3(0, 1.94, 0.285), CREAM, false, 1.1 if works else 0.12)
	_fit(_label(n, str(d["name"]), Vector3(0, 1.94, 0.3) * k, Color(0.12, 0.06, 0.2), 0.115 * k), 0.62 * k)
	if works:
		_hi[id] = _label(n, "", Vector3(0, 1.17, 0.15), GOLD, 0.05)
		spots.append(["play:" + id, Vector3(n.position.x, 0, ROW_Z + 1.0)])
		return
	# a sheet of paper on the dark screen, taped on not quite straight
	var paper := Node3D.new()
	paper.position = Vector3(0, 1.41, 0.156) * k
	paper.rotation_degrees.z = 3.0 if int(float(d["x"]) * 10.0) % 2 == 0 else -4.0
	n.add_child(paper)
	w.box(paper, Vector3(0.55, 0.3, 0.004), Vector3.ZERO, CREAM, false, 0.35)
	for sx in [-1.0, 1.0]:
		w.box(paper, Vector3(0.08, 0.025, 0.003), Vector3(sx * 0.245, 0.145, 0.003), Color(0.95, 0.85, 0.5), false, 0.1, Vector3(0, 0, sx * -30.0))
	_fit(_label(paper, str(d.get("note", "OUT OF ORDER")), Vector3(0, 0, 0.004), Color(0.12, 0.08, 0.2), 0.055), 0.5)
	spots.append(["note:" + str(d["name"]), Vector3(n.position.x, 0, ROW_Z + 1.0)])

func _claw_machine(w: WorldBuilder, d: Dictionary) -> void:
	var n := Node3D.new()
	n.name = "ClawMachine"
	n.position = Vector3(float(d["x"]), 0, ROW_Z)
	add_child(n)
	var col := Color(str(d["color"]))
	w.box(n, Vector3(0.96, 0.86, 0.84), Vector3(0, 0.43, 0), col)
	w.box(n, Vector3(0.96, 0.22, 0.86), Vector3(0, 1.93, 0), col)
	w.box(n, Vector3(0.88, 0.165, 0.02), Vector3(0, 1.93, 0.44), CREAM, false, 1.0)
	_label(n, str(d["name"]), Vector3(0, 1.93, 0.455), Color(0.12, 0.06, 0.2), 0.12)
	w.box(n, Vector3(0.9, 0.96, 0.02), Vector3(0, 1.34, -0.4), Color(0.55, 0.92, 1.0), false, 0.7)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			w.box(n, Vector3(0.035, 0.96, 0.035), Vector3(sx * 0.455, 1.34, sz * 0.395), CREAM, false)
	var pane: Node3D = w.box(n, Vector3(0.88, 0.96, 0.78), Vector3(0, 1.34, 0), CYAN)
	var gm := StandardMaterial3D.new()
	gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gm.albedo_color = Color(0.7, 0.95, 1.0, 0.13)
	gm.roughness = 0.05
	gm.metallic_specular = 0.8
	(pane.get_child(pane.get_child_count() - 1) as MeshInstance3D).material_override = gm
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var cols := [Color(1.0, 0.6, 0.75), Color(0.4, 0.7, 0.95), Color(1.0, 0.82, 0.35), Color(0.5, 0.85, 0.6), Color(0.75, 0.6, 0.95)]
	for i in 22:                           # the ones nobody comes for
		var r := rng.randf_range(0.07, 0.1)
		w.sphere(n, r, Vector3(rng.randf_range(-0.34, 0.34), 0.92 + 0.05 * float(i % 3), rng.randf_range(-0.28, 0.28)), cols[i % cols.size()], 0.12)
	var crab := Node3D.new()               # THE crab
	crab.name = "TheCrab"
	crab.position = Vector3(0.05, 1.14, 0.1)
	n.add_child(crab)
	var red := Color(0.95, 0.25, 0.2)
	w.sphere(crab, 0.105, Vector3.ZERO, red, 0.25).scale = Vector3(1.25, 0.75, 0.95)
	for sx in [-1.0, 1.0]:
		w.cyl(crab, 0.008, 0.06, Vector3(sx * 0.045, 0.09, 0.05), red)
		w.sphere(crab, 0.026, Vector3(sx * 0.045, 0.125, 0.05), Color(1, 1, 1), 0.3)
		w.sphere(crab, 0.012, Vector3(sx * 0.045, 0.127, 0.073), DARK)
		w.sphere(crab, 0.045, Vector3(sx * 0.165, 0.045, 0.06), red, 0.25)
		w.sphere(crab, 0.024, Vector3(sx * 0.18, 0.092, 0.075), red, 0.25)
		for i in 3:
			w.box(crab, Vector3(0.07, 0.014, 0.014), Vector3(sx * 0.135, -0.045, -0.05 + i * 0.045), red, false, 0.2, Vector3(0, 0, sx * -28.0))
	_claw = Node3D.new()
	_claw.position = Vector3(0, 1.8, 0.05)
	n.add_child(_claw)
	w.cyl(_claw, 0.006, 0.22, Vector3(0, -0.11, 0), Color(0.75, 0.75, 0.8))
	w.sphere(_claw, 0.035, Vector3(0, -0.23, 0), Color(0.8, 0.8, 0.86), 0.1)
	for i in 3:
		var a := TAU * i / 3.0
		w.box(_claw, Vector3(0.012, 0.12, 0.012), Vector3(sin(a) * 0.05, -0.3, cos(a) * 0.05), Color(0.8, 0.8, 0.86), false, 0.1, Vector3(-22.0 * cos(a), 0, 22.0 * sin(a)))
	w.box(n, Vector3(0.6, 0.07, 0.2), Vector3(0, 0.88, 0.5), DARK, false, 0.0, Vector3(14, 0, 0))
	w.cyl(n, 0.01, 0.1, Vector3(-0.12, 0.96, 0.5), Color(0.8, 0.8, 0.85))
	w.sphere(n, 0.028, Vector3(-0.12, 1.02, 0.5), GOLD, 0.3)
	spots.append(["claw", Vector3(n.position.x - 0.1, 0, ROW_Z + 1.05)])
	regular = _person(words["regular"]["look"])
	regular.position = Vector3(n.position.x + 0.8, 0, ROW_Z + 1.1)
	regular.rotation.y = atan2(-0.8, -1.0)
	spots.append(["regular", regular.position + Vector3(0.2, 0, 0.75)])

# ------------------------------------------------------------------ counter, wall, corner
func _counter(w: WorldBuilder) -> void:
	w.box(self, Vector3(0.62, 1.02, 3.9), Vector3(-4.2, 0.51, 2.55), WALL_LOW)
	w.box(self, Vector3(0.74, 0.05, 3.9), Vector3(-4.2, 1.045, 2.55), Color(0.55, 0.38, 0.28), false)
	w.box(self, Vector3(0.02, 0.04, 3.8), Vector3(-3.87, 0.93, 2.55), PINK, false, 1.6)
	w.box(self, Vector3(1.5, 0.9, 0.05), Vector3(-5.25, 0.45, 0.62), WALL_LOW)                                  # the little gate
	_label(self, str(words["signs"]["tokens"]), Vector3(-3.86, 0.6, 1.9), GOLD, 0.13, 90.0, 6)
	w.cyl(self, 0.13, 0.07, Vector3(-4.1, 1.105, 1.3), Color(0.6, 0.85, 1.0), false, 0.15)
	for i in 14:
		w.cyl(self, 0.022, 0.006, Vector3(-4.1 + 0.07 * sin(i * 2.4), 1.145 + 0.004 * (i % 3), 1.3 + 0.07 * cos(i * 2.4)), GOLD, false, 0.35)
	w.box(self, Vector3(0.3, 0.2, 0.36), Vector3(-4.25, 1.17, 3.1), Color(0.2, 0.2, 0.26), false)
	w.box(self, Vector3(0.02, 0.1, 0.24), Vector3(-4.41, 1.33, 3.1), Color(0.5, 1.0, 0.6), false, 1.2)
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/npcs/%s.json" % str(words["keeper"]["npc"])))
	if typeof(d) == TYPE_DICTIONARY:
		for s in d.get("schedule", []):
			if str(s.get("place", "")) == "arcade":
				_shifts.append([_minute(str(s["from"])), _minute(str(s["to"]))])
		_keeper_lines = d.get("dialogue", {}).get("lines", {}).get("mind_counter", [])
		var look: Dictionary = d.get("meta", {}).get("look_proposal", {}).duplicate()
		look.erase("source")
		keeper = _person(look)
	else:
		keeper = _person({"outfit": "hoodie"})
	keeper.position = Vector3(-5.0, 0, 1.9)
	keeper.rotation.y = PI / 2
	_away = Node3D.new()                   # a paper tent on the counter when nobody is there
	_away.position = Vector3(-3.98, 1.17, 1.95)
	add_child(_away)
	w.box(_away, Vector3(0.01, 0.2, 0.5), Vector3.ZERO, CREAM, false, 0.25)
	_away_label = _label(_away, "", Vector3(0.008, 0, 0), Color(0.12, 0.08, 0.2), 0.05, 90.0)
	spots.append(["keeper", counter_front])

## Whole names in chalk. The empty square in the corner is Marlow's business (data/npcs/marlow_quince.json).
func _lyceum_wall(w: WorldBuilder) -> void:
	var x := -W / 2 + 0.03
	var wd: Dictionary = words["wall"]
	w.box(self, Vector3(0.05, 1.66, 4.5), Vector3(x, 1.98, 1.95), Color(0.5, 0.34, 0.22), false)
	w.box(self, Vector3(0.05, 1.54, 4.38), Vector3(x + 0.01, 1.98, 1.95), Color(0.07, 0.13, 0.11), false)
	_label(self, str(wd["title"]), Vector3(x + 0.045, 2.6, 1.95), CHALK, 0.17, 90.0)
	_label(self, str(wd["under"]), Vector3(x + 0.045, 2.46, 1.95), Color(CHALK, 0.7), 0.08, 90.0)
	var y := 2.3
	for t in wd["names"]:
		var l := _label(self, str(t), Vector3(x + 0.045, y, 4.02), Color(CHALK, 0.88), 0.098, 90.0)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		l.rotation_degrees.x = [0.8, -0.6, 0.4, -0.9][int(y * 10.0) % 4]
		y -= 0.2
	_board = Node3D.new()                  # Jules's own lines go here
	_board.position = Vector3(x + 0.045, 2.3, 1.45)
	add_child(_board)
	for s in [[Vector3(0.004, 0.006, 0.62), Vector3(0, 0.15, 0)], [Vector3(0.004, 0.006, 0.62), Vector3(0, -0.15, 0)],
			[Vector3(0.004, 0.3, 0.006), Vector3(0, 0, 0.31)], [Vector3(0.004, 0.3, 0.006), Vector3(0, 0, -0.31)]]:
		w.box(self, s[0], Vector3(x + 0.04, 1.42, 0.2) + s[1], Color(CHALK.darkened(0.3)), false)

func _corner(w: WorldBuilder) -> void:
	w.box(self, Vector3(0.62, 1.55, 0.46), Vector3(4.35, 0.775, -4.22), Color(0.62, 0.65, 0.72))
	w.box(self, Vector3(0.54, 0.42, 0.02), Vector3(4.35, 1.22, -3.98), Color(0.1, 0.12, 0.2), false)
	_label(self, str(words["signs"]["change"]), Vector3(4.35, 1.22, -3.965), GOLD, 0.055)
	w.box(self, Vector3(0.24, 0.1, 0.02), Vector3(4.35, 0.62, -3.98), DARK, false)
	w.box(self, Vector3(0.62, 0.06, 0.03), Vector3(4.35, 1.5, -3.98), CYAN, false, 1.4)
	for p in [["poster_joust_night_1024x1408.png", 0.15], ["poster_knights_of_the_keyboard_1024x1408.png", 1.5]]:
		var path := "res://assets/posters/" + str(p[0])
		if ResourceLoader.exists(path):
			var mi := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(0.95, 1.306)
			mi.mesh = q
			var m := StandardMaterial3D.new()
			m.albedo_texture = load(path)
			m.roughness = 0.9
			mi.material_override = m
			mi.position = Vector3(W / 2 - 0.03, 1.8, float(p[1]))
			mi.rotation_degrees.y = -90.0
			add_child(mi)
	# the back table: Thursday is game night, and the dice are on the floor again
	w.cyl(self, 0.55, 0.05, Vector3(4.3, 0.74, 2.7), Color(0.45, 0.3, 0.22), true)
	w.cyl(self, 0.05, 0.72, Vector3(4.3, 0.36, 2.7), DARK)
	w.box(self, Vector3(0.22, 0.004, 0.3), Vector3(4.15, 0.77, 2.6), CREAM, false, 0.05, Vector3(0, 24, 0))
	w.box(self, Vector3(0.22, 0.004, 0.3), Vector3(4.48, 0.77, 2.85), CREAM, false, 0.05, Vector3(0, -40, 0))
	for s in [Vector3(3.5, 0, 2.95), Vector3(4.9, 0, 2.2), Vector3(4.6, 0, 3.55)]:
		w.cyl(self, 0.19, 0.05, s + Vector3(0, 0.46, 0), WALL_LOW.lightened(0.2), false)
		w.cyl(self, 0.03, 0.44, s + Vector3(0, 0.22, 0), Color(0.6, 0.6, 0.66), false)
	var i := 0
	for s in [Vector3(3.55, 0.03, 1.95), Vector3(3.8, 0.03, 1.7), Vector3(3.3, 0.03, 2.25), Vector3(4.15, 0.03, 1.85)]:
		w.box(self, Vector3(0.055, 0.055, 0.055), s, [GOLD, CYAN, PINK, CREAM][i], false, 0.35, Vector3(0, 27.0 * i, 0))
		i += 1

func _person(look: Dictionary) -> PersonModel:
	var l := {}
	for k in look:
		l[k] = Color(str(look[k])) if str(look[k]).begins_with("#") else look[k]
	var p := PersonModel.create(l)
	p.build()
	add_child(p)
	return p

# ------------------------------------------------------------------ what Jules can do here (via Interiors)
## [key, hint] for the nearest thing within reach, or []. p is room-local.
func focus(p: Vector3) -> Array:
	var best: Array = []
	var near := REACH
	for s in spots:
		var r := Vector2(p.x - s[1].x, p.z - s[1].z).length()
		if r < near:
			near = r
			best = s
	if best.is_empty():
		return []
	var pr: Dictionary = words["prompts"]
	var key := str(best[0])
	var arg := key.get_slice(":", 1)
	match key.get_slice(":", 0):
		"play":
			var hi := best_score(arg)
			return [key, str(pr["play"]).format({"game": game_name(arg), "best": str(pr["best"]).format({"score": num(hi)}) if hi > 0 else ""})]
		"note":
			return [key, str(pr["note"]).format({"game": arg})]
		"claw":
			return [key, str(pr["claw"])]
		"regular":
			return [key, str(pr["talk"]).format({"name": words["regular"]["name"]})]
	var fresh := unwritten() != ""
	if keeper_here():
		return [key, str(pr["chalk" if fresh else "talk"]).format({"name": words["keeper"]["name"]})]
	return [key, str(pr["chalk_self"])] if fresh else []

func interact(key: String) -> void:
	var arg := key.get_slice(":", 1)
	match key.get_slice(":", 0):
		"play":
			play(arg)
		"note":
			for d in words["machines"]:
				if str(d["name"]) == arg:      # first the note, then what Jules thinks of it
					var i := int(_next.get(key, 0))
					_next[key] = i + 1
					if i % 2 == 0:
						main.say(arg, str(d.get("note", "OUT OF ORDER")).replace("\n", " "))
					else:
						main.say("JULES", str(d.get("look", "...")))
		"claw":
			main.say("JULES", _say_next("claw", words["claw"]))
		"regular":
			main.say(str(words["regular"]["name"]), _say_next("regular", words["regular"]["lines"]))
		"keeper":
			if unwritten() != "":
				_chalk_up()
			elif keeper_here():
				main.say(str(words["keeper"]["name"]), _say_next("keeper", _keeper_lines))

## The same price and pay-off as the machine in the street; scripted runs and the agent bridge stop there.
func play(id: String) -> bool:
	var used := Needs.use_station(main, "arcade")
	if not bool(used.get("ok", false)):
		return false
	if main.automation_on() or main.agent_bridge_on():
		return true
	return main.arcade().open_modal(id, int(Needs.abs_min(main.clock)) * 7 + int(ArcadeHost.save_block(main.state)["plays"]))

func _say_next(who: String, lines: Array) -> String:
	if lines.is_empty():
		return "..."
	var i := int(_next.get(who, 0))
	_next[who] = i + 1
	return str(lines[i % lines.size()])

# ------------------------------------------------------------------ scores and names
func best_score(id: String) -> int:
	return int(ArcadeHost.save_block(main.state)["hi"].get(id, 0))

func game_name(id: String) -> String:
	for d in words["machines"]:
		if str(d.get("game", "")) == id:
			return str(d["name"])
	return id

func chalked() -> Dictionary:
	var a = main.state.flags.get("arcade", {})
	var c = a.get("wall", {}) if typeof(a) == TYPE_DICTIONARY else {}
	return c if typeof(c) == TYPE_DICTIONARY else {}

## A cabinet whose best score is not on the wall yet, or "".
func unwritten() -> String:
	for id in _hi:
		if best_score(id) > int(chalked().get(id, 0)):
			return id
	return ""

func _chalk_up() -> void:
	var id := unwritten()
	var a: Dictionary = main.state.flags["arcade"]
	var c := chalked().duplicate()
	c[id] = best_score(id)
	a["wall"] = c
	if keeper_here():
		main.say(str(words["keeper"]["name"]), str(words["keeper"]["chalked"]).format({"score": num(c[id]), "game": game_name(id)}))
	else:
		main.say("JULES", str(words["keeper"]["self_chalked"]))
	main.amb.play("res://audio/ui_blip.wav")
	_refresh()

## Scores on the machines, Jules's lines on the wall.
func _refresh() -> void:
	for id in _hi:
		_hi[id].text = "HI %s  JUL" % num(best_score(id)) if best_score(id) > 0 else "HI ---"
	for n in _board.get_children():
		n.queue_free()
	var y := 0.0
	for id in _hi:
		if int(chalked().get(id, 0)) > 0:
			var l := _label(_board, str(words["wall"]["jules"]).format({"game": game_name(id), "score": num(int(chalked()[id]))}), Vector3(0, y, 0), GOLD.lerp(CHALK, 0.35), 0.098, 90.0)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			y -= 0.34

static func num(n: int) -> String:
	var s := str(n)
	var i := s.length() - 3
	while i > 0:
		s = s.insert(i, ",")
		i -= 3
	return s

# ------------------------------------------------------------------ who is at the counter
static func _minute(t: String) -> int:
	return int(t.get_slice(":", 0)) * 60 + int(t.get_slice(":", 1))

func keeper_here() -> bool:
	for s in _shifts:
		if main.clock.minute >= s[0] and main.clock.minute < s[1]:
			return true
	return _shifts.is_empty()

func _back_at() -> String:
	for s in _shifts:
		if main.clock.minute < s[0]:
			return "%02d:%02d" % [int(s[0]) / 60, int(s[0]) % 60]
	return "13:15" if _shifts.is_empty() else "%02d:%02d" % [int(_shifts[0][0]) / 60, int(_shifts[0][0]) % 60]

# ------------------------------------------------------------------ per frame
func _process(delta: float) -> void:
	if main == null:
		return
	_t += delta
	_frame += 1
	var here := keeper_here()
	keeper.visible = here
	if _away.visible == here or _away_label.text == "":
		_away.visible = not here
		_away_label.text = str(words["keeper"]["away_sign"]).format({"time": _back_at()})
		_fit(_away_label, 0.46)
	if here:
		keeper.animate(delta, 0.0)
	regular.animate(delta, 0.0)
	_claw.position.x = 0.2 * sin(_t * 0.7)
	var open: bool = main.arcade_host != null and is_instance_valid(main.arcade_host) and main.arcade_host.is_open
	if _was_open and not open:
		_refresh()
		if unwritten() != "" and here:
			main.say(str(words["keeper"]["name"]), str(words["keeper"]["new_score"]))
	_was_open = open
	if not open and _frame % 4 == 0:
		_tick_demos()

# ------------------------------------------------------------------ the machines play by themselves
func _demo(id: String) -> Texture2D:
	var s := ArcadeSession.new(ArcadeHost.ROOT, ArcadeHost.INDEX)
	if not id in s.ids():
		return null
	s.start(id, 7, {})
	var path := "%s/%s/%s" % [ArcadeHost.ROOT, id, str(s.manifest.get("view", "view.tscn"))]
	if not ResourceLoader.exists(path):
		return null
	var vp := SubViewport.new()
	vp.size = Vector2i(480, 270)
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var v: Node = (load(path) as PackedScene).instantiate()
	vp.add_child(v)
	v.set("sim", s.sim)
	v.set("prompts", "")
	add_child(vp)
	_demos.append({"vp": vp, "view": v, "session": s, "id": id, "rest": 0})
	return vp.get_texture()

func _tick_demos() -> void:
	for d in _demos:
		var s: ArcadeSession = d["session"]
		if s.sim.is_done():
			d["rest"] = int(d["rest"]) + 1
			if int(d["rest"]) > 30:        # two seconds of the end picture, then again
				d["rest"] = 0
				s.start(d["id"], _frame % 1000, {})
				d["view"].set("sim", s.sim)
		else:
			var r := s.step(_demo_hands(d["id"], s.sim.observe()), 4)
			if d["view"].has_method("show_events"):
				d["view"].show_events(r.get("events", []))
		d["vp"].render_target_update_mode = SubViewport.UPDATE_ONCE

## A player who is not very good, so the screens look alive.
func _demo_hands(id: String, o: Dictionary) -> Dictionary:
	if id == "parry_pulse":
		var soon: bool = o.get("phase", "") == "tell" and float(o.get("time_to_strike", 9.0)) < 0.13
		var asleep: bool = int(o.get("index", 0)) % 6 == 5
		return {"parry": soon and o.get("kind", "") == "pulse" and not asleep, "dodge": soon and o.get("kind", "") == "ring" and not asleep,
			"attack": float(o.get("stun_left", 0.0)) > 0.1 and _frame % 16 < 8}
	if id == "fry_guard" and _frame % 900 > 120:      # (now and then he only looks at the sea)
		var look := int(o.get("look", 1))
		var side := look
		var near := 99
		for g in o.get("gulls", []):
			if int(g["dist"]) < near:
				near = int(g["dist"])
				side = int(g["side"])
		return {"left": side < 0 and look > 0, "right": side > 0 and look < 0,
			"stomp": side == look and near <= int(o.get("reach", 2)) and _frame % 8 < 4}
	return {}
