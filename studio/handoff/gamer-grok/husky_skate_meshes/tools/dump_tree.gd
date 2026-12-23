extends SceneTree
func _initialize() -> void:
	var ps: PackedScene = load("res://godot_assets/harbor_board_stiff.glb")
	var n := ps.instantiate()
	root.add_child(n)
	_walk(n, 0)
	quit()
func _walk(n: Node, d: int) -> void:
	var s := "  ".repeat(d) + String(n.name) + " <" + n.get_class() + ">"
	if n is Node3D:
		var t: Transform3D = n.transform
		s += " pos=%s basisX=%s basisY=%s basisZ=%s" % [t.origin, t.basis.x, t.basis.y, t.basis.z]
	if n is MeshInstance3D:
		s += " aabb=%s" % [n.mesh.get_aabb()]
	print(s)
	for c in n.get_children():
		_walk(c, d + 1)
