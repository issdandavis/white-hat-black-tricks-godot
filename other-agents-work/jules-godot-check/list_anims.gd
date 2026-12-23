extends SceneTree
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize():
	var j = (load("res://jules.glb") as PackedScene).instantiate()
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]
	print("ANIMS ", ap.get_animation_list())
	quit()
