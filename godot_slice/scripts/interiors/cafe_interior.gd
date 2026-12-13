extends Node3D
## Dec 12 loop: Cafe Row Coffee as its own interior scene (scenes/interiors/cafe_row_coffee.tscn).
## Greybox from primitives (graphics come later). Interiors.enter() instances it far from town at
## Interiors.BASE and calls setup(main); everything here is in room-local space:
## floor y = 0, the street door on the +Z wall, the counter at -Z.

const WALL := Color(0.96, 0.52, 0.42)      # the outside coral, inside
const FLOOR := Color(0.42, 0.3, 0.22)
const WOOD := Color(0.55, 0.38, 0.25)
const WOOD_DK := Color(0.36, 0.24, 0.16)
const PINK := Color(1.0, 0.3, 0.75)
const GOLD := Color(1.0, 0.8, 0.25)

## Room-local anchors the interior system and the loop read.
var spawn := Vector3(0, 0.1, 3.4)          # where Jules appears coming in
var exit_door := Vector3(0, 0, 4.6)        # [E] here steps back out
var counter_front := Vector3(0, 0, -2.2)   # [E] here orders
var seat := Vector3(2.6, 0.05, 0.9)        # Jules's chair (faces the regular, -X)
var seat_face := -PI / 2
var regular_pos := Vector3(1.1, 0.05, 0.9)
var barista: PersonModel
var regular: PersonModel
var cup: Node3D
var title := "Cafe Row Coffee"

func setup(main: Node) -> void:
	var w: WorldBuilder = main.world
	var W := 12.0
	var H := 3.4
	var D := 10.0
	w.box(self, Vector3(W + 0.4, 0.3, D + 0.4), Vector3(0, -0.15, 0), FLOOR)
	w.box(self, Vector3(W + 0.4, H, 0.2), Vector3(0, H / 2, -D / 2 - 0.1), WALL)
	w.box(self, Vector3(0.2, H, D), Vector3(-W / 2 - 0.1, H / 2, 0), WALL)
	w.box(self, Vector3(0.2, H, D), Vector3(W / 2 + 0.1, H / 2, 0), WALL)
	w.box(self, Vector3((W - 1.6) / 2, H, 0.2), Vector3(-(W + 1.6) / 4, H / 2, D / 2 + 0.1), WALL)
	w.box(self, Vector3((W - 1.6) / 2, H, 0.2), Vector3((W + 1.6) / 4, H / 2, D / 2 + 0.1), WALL)
	w.box(self, Vector3(1.6, 0.9, 0.2), Vector3(0, H - 0.45, D / 2 + 0.1), WALL)
	w.box(self, Vector3(1.2, 2.4, 0.06), Vector3(0, 1.2, D / 2 + 0.02), Color(0.85, 0.75, 0.5), true, 0.25)   # street door (closed)
	w.make_sign(self, "EXIT · Cafe Row", Vector3(0, 2.75, D / 2 - 0.05), GOLD, 30, 180.0)
	w.box(self, Vector3(W, 0.1, D), Vector3(0, H + 0.05, 0), WALL.darkened(0.3), false)
	# counter + espresso machine + menu
	w.box(self, Vector3(5.0, 1.05, 0.8), Vector3(0, 0.525, -3.2), WOOD)
	w.box(self, Vector3(5.1, 0.06, 0.9), Vector3(0, 1.08, -3.2), WOOD_DK)
	w.box(self, Vector3(0.7, 0.55, 0.45), Vector3(-1.3, 1.38, -3.3), Color(0.75, 0.75, 0.78), false, 0.1)
	w.box(self, Vector3(0.12, 0.12, 0.12), Vector3(1.2, 1.17, -3.0), Color(0.95, 0.95, 0.95), false)
	w.make_sign(self, "MENU\nlatte ... 4\ndrip ..... 3\nmara's mystery muffin ... ?", Vector3(-3.4, 2.0, -4.85), Color(1, 1, 1), 26)
	w.make_sign(self, "CAFE ROW COFFEE", Vector3(0.8, 2.8, -4.85), PINK, 48)
	# window tables (the regular's on the right), two more by the left wall
	for t in [[Vector3(1.85, 0, 0.9), true], [Vector3(-3.6, 0, 0.6), false], [Vector3(-3.6, 0, 2.8), false]]:
		var tp: Vector3 = t[0]
		w.box(self, Vector3(0.9, 0.06, 0.9), tp + Vector3(0, 0.74, 0), WOOD)
		w.box(self, Vector3(0.1, 0.72, 0.1), tp + Vector3(0, 0.36, 0), WOOD_DK)
		for sx in [-0.75, 0.75]:
			w.box(self, Vector3(0.45, 0.06, 0.45), tp + Vector3(sx, 0.45, 0), WOOD_DK, false)
	w.box(self, Vector3(0.1, 1.6, 6.0), Vector3(W / 2 - 0.02, 1.7, 0.5), Color(0.6, 0.85, 1.0), false, 0.6)   # big window
	cup = w.box(self, Vector3(0.1, 0.12, 0.1), seat + Vector3(-0.55, 0.78, 0), Color(0.98, 0.95, 0.9), false)
	cup.visible = false
	for lp in [Vector3(-2.5, 3.0, 0), Vector3(2.5, 3.0, 0), Vector3(0, 3.0, -3.0)]:
		var l := OmniLight3D.new()
		l.position = lp
		l.light_color = Color(1.0, 0.85, 0.65)
		l.light_energy = 1.4
		l.omni_range = 7.0
		add_child(l)
	barista = _person(main, "Mara")
	barista.position = Vector3(0.3, 0, -4.1)
	regular = PersonModel.new()
	regular.body_color = Color(0.25, 0.45, 0.35); regular.accent = GOLD; regular.skin = Color(0.55, 0.38, 0.28)
	regular.hair = Color(0.1, 0.08, 0.08); regular.outfit = "jacket"; regular.hair_style = "buzz"; regular.accessory = "glasses"
	regular.build()
	regular.position = regular_pos
	regular.rotation.y = PI / 2
	regular.sitting = true
	add_child(regular)
	w.make_sign(self, "Rook*", regular_pos + Vector3(0, 1.75, 0), GOLD, 24)

func _person(main: Node, npc_name: String) -> PersonModel:
	var p := PersonModel.new()
	var src: TownNPC = main.npc(npc_name)
	if src and src.model:
		for k in ["body_color", "accent", "skin", "hair", "pants", "hat", "hair_style", "outfit", "backpack", "eye_color", "brow", "bottom", "shoes"]:
			p.set(k, src.model.get(k))
	else:
		p.outfit = "apron"
	p.build()
	add_child(p)
	return p

func _process(delta: float) -> void:
	if barista:
		barista.animate(delta, 0.0)
	if regular:
		regular.animate(delta, 0.0)
