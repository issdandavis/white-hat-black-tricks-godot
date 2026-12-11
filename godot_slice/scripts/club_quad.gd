extends Node3D
## College Hill student fair. Keep the center path and the doors clear.
const NAVY := Color("#142a49")
const GOLD := Color("#ffc54d")
const MINT := Color("#73f5d0")

var line: Label3D
var rank_line: Label3D

func setup(m: Node) -> void:
	var w: WorldBuilder = m.world
	m.town.chunks.college.add_child(self)
	name = "StudentFair"
	position = Vector3(40, 6, -174)
	var paving := w.box(self, Vector3(32, 0.02, 26), Vector3(0, 0.013, 0), NAVY, false)
	var stone := TexGen.make("sidewalk", Color("#b3ac9f"), false, 3)
	PbrLib.apply_to_shader(stone, "concrete_pavement", Color("#ada79c"), 2.4)
	paving.get_child(0).material_override = stone
	var shade := TownArt.tree_mesh(0)
	for side in [-1, 1]:
		var x: float = 6.8 * side
		w.box(self, Vector3(0.27, 0.012, 25.9), Vector3(x, 0.03, 0), NAVY, false)
		w.box(self, Vector3(0.1, 0.012, 25.9), Vector3(x + 0.25, 0.03, 0), GOLD, false)
		for z in [-8, 1, 9]:
			var tree := MeshInstance3D.new()
			tree.mesh = shade
			tree.material_override = ArtKit.vc_mat()
			tree.position = Vector3(10.5 * side, 0.04, z)
			tree.rotation.y = float(z)
			tree.scale = Vector3.ONE * (1.0 if z == 1 else 0.83)
			add_child(tree)
			w.cyl(self, 0.16, 3, tree.position + Vector3.UP * 1.5, Color("#593b29"), true)
		for z in [-7, 5]:
			var p := Vector3(x, 0, z)
			w.cyl(self, 0.058, 5.75, p + Vector3.UP * 2.88, NAVY, true)
			w.box(self, Vector3(1.48, 0.06, 0.08), p + Vector3(0.67 * side, 5.55, 0), GOLD, false)
			var flag := p + Vector3(0.75 * side, 4.03, 0)
			w.box(self, Vector3(1.25, 2.98, 0.052), flag, NAVY, false)
			w.box(self, Vector3(1.25, 0.18, 0.06), flag - Vector3.UP * 1.18, GOLD, false)
			w.make_sign(self, "H\nS", flag + Vector3(0, 0.15, 0.04), GOLD, 78)
	# The scoreboard is on the east side of the walk, above pedestrian traffic.
	var board := Vector3(4.1, 3.5, -1.5)
	for side in [-1, 1]:
		w.cyl(self, 0.09, 3.6, board + Vector3(side * 2.2, -1.7, 0), NAVY, true)
	w.box(self, Vector3(5.8, 2.45, 0.18), board, NAVY, false)
	w.box(self, Vector3(5.8, 0.1, 0.2), board + Vector3.UP * 1.15, GOLD, false, 0.8)
	w.make_sign(self, "HSU    /    MOTOR CLUB", board + Vector3(0, 0.67, 0.12), GOLD, 37)
	line = w.make_sign(self, "", board + Vector3(0, 0, 0.12), MINT, 55)
	rank_line = w.make_sign(self, "", board + Vector3(0, -0.72, 0.12), Color.WHITE, 30)
	refresh(m.state)

func refresh(st: GameState) -> void:
	var connected := bool(st.flags.get("club_relay", false))
	var best := float(st.flags.get("club_best", 0))
	line.text = "GATES ONLINE" if connected else "NO SIGNAL"
	line.modulate = MINT if connected else Color("#ff8968")
	rank_line.text = "HARBORNET   /   RELAY LAB" if not connected else "FRONT STREET    /    TRYOUTS"
	if best > 0:
		line.text = "JULES    %.2f s" % best
		rank_line.text = "CLUB LEADER    /    THEO   12.00 s" if best >= 12 else "1ST PLACE    /    JULES"
