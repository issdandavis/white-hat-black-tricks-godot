extends SceneTree
func _initialize():
	for id in ["fir_a","fir_b","alder","fern_cluster","boulder_a","boulder_b","trailhead_sign","footbridge","sodium_streetlamp"]:
		var n: Node3D = (load("res://world_kit/props/%s.glb" % id) as PackedScene).instantiate()
		var bb := AABB(); var first := true; var cols := 0
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var a: AABB = mi.global_transform * mi.mesh.get_aabb() if mi.is_inside_tree() else mi.transform * mi.mesh.get_aabb()
			bb = a if first else bb.merge(a); first = false
		cols = n.find_children("*", "CollisionShape3D", true, false).size()
		var anchor = n.find_child("*light_anchor*", true, false)
		print(id, " min=", bb.position.snapped(Vector3.ONE*0.01), " max=", bb.end.snapped(Vector3.ONE*0.01), " colliders=", cols, (" anchor=" + str(anchor.position)) if anchor else "")
		n.free()
	quit()
