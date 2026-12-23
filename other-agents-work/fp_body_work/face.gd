extends SceneTree
func _initialize():
	_run.call_deferred()
func _run():
	var s: Node = load("res://assets/characters/jules/jules.glb").instantiate()
	root.add_child(s)
	await process_frame
	var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
	for b in ["head","eye.L","neck_01","spine_03","clavicle_l"]:
		print(b, " ", sk.get_bone_global_rest(sk.find_bone(b)).origin)
	var body: MeshInstance3D = sk.find_child("Jules_Body", true, false)
	var arr := body.mesh.surface_get_arrays(0)
	var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var J = arr[Mesh.ARRAY_BONES]; var W = arr[Mesh.ARRAY_WEIGHTS]
	var eye := sk.get_bone_global_rest(sk.find_bone("eye.L")).origin
	var maxz := -99.0
	var headmax := -99.0
	var per := 4
	if J.size() / V.size() == 8: per = 8
	for i in V.size():
		var v := V[i]
		if absf(v.x) < 0.06 and v.y > eye.y - 0.12 and v.y < eye.y + 0.05:
			maxz = maxf(maxz, v.z)
	print("eye ", eye, " front-most face z near eyes ", maxz)
	# front of chest
	var cz := -99.0
	for i in V.size():
		var v := V[i]
		if absf(v.x) < 0.1 and v.y > 1.2 and v.y < 1.45:
			cz = maxf(cz, v.z)
	var hood: MeshInstance3D = sk.find_child("Jules_Hoodie", true, false)
	var HV: PackedVector3Array = hood.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var hz := -99.0
	for v in HV:
		if absf(v.x) < 0.1 and v.y > 1.2 and v.y < 1.45:
			hz = maxf(hz, v.z)
	print("chest skin front z ", cz, " hoodie front z ", hz)
	quit()
