extends Node3D
## Dec 12 loop: Harbor Pawn & Loan (scenes/interiors/harbor_pawn.tscn), a separate interior scene on the
## same Interiors system as the cafe. Greybox from primitives. Room-local: floor y = 0, street door on +Z.

const WALL := Color(0.42, 0.45, 0.5)
const FLOOR := Color(0.3, 0.28, 0.26)
const WOOD := Color(0.45, 0.3, 0.2)
const GLASS := Color(0.6, 0.85, 1.0)
const GOLD := Color(1.0, 0.8, 0.25)
const LIME := Color(0.7, 1.0, 0.3)

var spawn := Vector3(0, 0.1, 3.0)
var exit_door := Vector3(0, 0, 4.1)
var counter_front := Vector3(0, 0, -1.4)
var title := "Harbor Pawn & Loan"
var broker: PersonModel
var laptop: Node3D

func setup(main: Node) -> void:
	var w: WorldBuilder = main.world
	var W := 9.0
	var H := 3.2
	var D := 9.0
	w.box(self, Vector3(W + 0.4, 0.3, D + 0.4), Vector3(0, -0.15, 0), FLOOR)
	w.box(self, Vector3(W + 0.4, H, 0.2), Vector3(0, H / 2, -D / 2 - 0.1), WALL)
	w.box(self, Vector3(0.2, H, D), Vector3(-W / 2 - 0.1, H / 2, 0), WALL)
	w.box(self, Vector3(0.2, H, D), Vector3(W / 2 + 0.1, H / 2, 0), WALL)
	w.box(self, Vector3((W - 1.6) / 2, H, 0.2), Vector3(-(W + 1.6) / 4, H / 2, D / 2 + 0.1), WALL)
	w.box(self, Vector3((W - 1.6) / 2, H, 0.2), Vector3((W + 1.6) / 4, H / 2, D / 2 + 0.1), WALL)
	w.box(self, Vector3(1.6, 0.8, 0.2), Vector3(0, H - 0.4, D / 2 + 0.1), WALL)
	w.box(self, Vector3(1.2, 2.4, 0.06), Vector3(0, 1.2, D / 2 + 0.02), Color(0.5, 0.35, 0.25), true)
	w.make_sign(self, "EXIT · Cafe Row", Vector3(0, 2.6, D / 2 - 0.05), GOLD, 30, 180.0)
	w.box(self, Vector3(W, 0.1, D), Vector3(0, H + 0.05, 0), WALL.darkened(0.35), false)
	# glass counter with the laptop on top
	w.box(self, Vector3(4.2, 0.95, 0.7), Vector3(0, 0.475, -2.4), WOOD)
	w.box(self, Vector3(4.0, 0.25, 0.6), Vector3(0, 1.08, -2.4), GLASS, false, 0.35)
	laptop = Node3D.new()
	add_child(laptop)
	w.box(laptop, Vector3(0.42, 0.03, 0.3), Vector3(0.6, 1.23, -2.35), Color(0.15, 0.15, 0.18), false)
	w.box(laptop, Vector3(0.42, 0.28, 0.02), Vector3(0.6, 1.37, -2.5), Color(0.15, 0.15, 0.18), false)
	w.box(laptop, Vector3(0.38, 0.24, 0.01), Vector3(0.6, 1.37, -2.488), Color(0.3, 0.9, 1.0), false, 1.2)
	w.make_sign(laptop, "LAPTOP · $30\n(used, works, mostly)", Vector3(0.6, 1.75, -2.4), LIME, 20)
	# shelves of stuff: guitars, TVs, a bike wheel, a trophy nobody wanted
	for i in 4:
		var x := -3.2 + i * 2.1
		w.box(self, Vector3(1.8, 0.06, 0.5), Vector3(x, 1.2, -4.2), WOOD, false)
		w.box(self, Vector3(1.8, 0.06, 0.5), Vector3(x, 2.0, -4.2), WOOD, false)
		w.box(self, Vector3(0.5, 0.4, 0.3), Vector3(x - 0.4, 1.43, -4.2), Color(0.12, 0.12, 0.15), false)
		w.box(self, Vector3(0.25, 0.35, 0.25), Vector3(x + 0.4, 2.2, -4.2), [GOLD, Color(0.8, 0.3, 0.3), LIME, Color(0.6, 0.6, 0.9)][i], false, 0.2)
	for gx in [-4.1, 4.1]:
		w.box(self, Vector3(0.12, 1.1, 0.35), Vector3(gx, 1.3, 1.0), Color(0.75, 0.45, 0.2), false)
	w.make_sign(self, "HARBOR PAWN & LOAN\nwe buy · we sell · we don't ask (much)", Vector3(0, 2.75, -4.38), GOLD, 30)
	var l := OmniLight3D.new()
	l.position = Vector3(0, 2.9, -1.0)
	l.light_color = Color(1.0, 0.92, 0.75)
	l.light_energy = 1.5
	l.omni_range = 8.0
	add_child(l)
	broker = PersonModel.new()
	broker.body_color = Color(0.35, 0.3, 0.25); broker.accent = GOLD; broker.skin = Color(0.75, 0.55, 0.4)
	broker.hair = Color(0.6, 0.6, 0.6); broker.outfit = "tee"; broker.hair_style = "buzz"; broker.accessory = "glasses"
	broker.build()
	broker.position = Vector3(-0.3, 0, -3.2)
	add_child(broker)
	w.make_sign(self, "Vic* (owner)", Vector3(-0.3, 2.0, -3.2), GOLD, 22)

func _process(delta: float) -> void:
	if broker:
		broker.animate(delta, 0.0)
