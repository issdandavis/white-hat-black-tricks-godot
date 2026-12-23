## Headless verification of a world_build export + Graphy 2's World Graphics Kit (shared-tools/world_build).
## Run as a scene (see run_verify.py): godot --path <scratch project> res://wbv/verify.tscn -- [res://world_build]
## Needs a real renderer (xvfb + software Vulkan): the --headless dummy renderer does not store MultiMesh data.
## Prints `WBV_RESULT {json}` and exits 0 (all checks pass) or 1. Never edits anything.
## Needs res://world_kit (the kit, for WKHeightmap ground truth) and res://world_build (the export) mounted.
extends Node

const KIT_HM := "res://world_kit/scripts/wk_heightmap.gd"
var pkg := "res://world_build"
var fails: Array = []
var info := {}
var checks := 0
var hm: Object = null
var tol_pos := 0.002      # text/float32 round trip
var tol_y := 0.03         # terrain: pad tolerance 0.02 + float noise

func _ready() -> void:
	_run.call_deferred()

func _fail(msg: String) -> void:
	if fails.size() < 60:
		fails.append(msg)
	print("WBV_FAIL ", msg)

func _ok(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		_fail(msg)

func _json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(path))

func _expected_xf(e: Dictionary) -> Transform3D:
	var p: Array = e["pos"]
	var b := Basis(Vector3.UP, deg_to_rad(float(e["rot_y"]))).scaled(Vector3.ONE * float(e["scale"]))
	return Transform3D(b, Vector3(float(p[0]), float(p[1]), float(p[2])))

func _xf_close(a: Transform3D, b: Transform3D, tol: float) -> bool:
	return a.origin.distance_to(b.origin) <= tol and a.basis.x.distance_to(b.basis.x) <= tol \
		and a.basis.y.distance_to(b.basis.y) <= tol and a.basis.z.distance_to(b.basis.z) <= tol

func _geoms(n: Node, out: Array) -> void:
	if n is GeometryInstance3D:
		out.append(n)
	for c in n.get_children():
		_geoms(c, out)

func _ground(x: float, z: float) -> float:
	return float(hm.call("height_at", x, z))

func _run() -> void:
	if OS.get_cmdline_user_args().size() > 0:
		pkg = OS.get_cmdline_user_args()[0].rstrip("/")
	var t0 := Time.get_ticks_msec()
	var man: Variant = _json(pkg + "/EXPORT_MANIFEST.json")
	if typeof(man) != TYPE_DICTIONARY:
		_fail("cannot read %s/EXPORT_MANIFEST.json" % pkg)
		return _finish()
	var has_kit := FileAccess.file_exists(KIT_HM)
	if has_kit and man.get("heightmap") != null:
		hm = (load(KIT_HM) as GDScript).call("load_default")
	var loader_json: Variant = null
	for f in man.get("files", []):
		if String(f).ends_with(".world.json"):
			loader_json = _json("res://" + String(f))
	var ents_by_id := {}
	var npcs_by_id := {}
	if typeof(loader_json) == TYPE_DICTIONARY:
		for e in loader_json["entities"]:
			ents_by_id[e["id"]] = e
		for n in loader_json["npcs"]:
			npcs_by_id[n["id"]] = n
	info["chunks"] = man["chunks"].size()
	info["entities_expected"] = int(man["counts"]["entities"])
	info["has_terrain_truth"] = hm != null
	info["has_loader_json"] = ents_by_id.size() > 0

	# --- 1. load every chunk; MultiMesh buffers are checked before _ready() rewrites them -------------
	var holder := Node3D.new()
	holder.name = "WBVChunks"
	var chunk_nodes := {}
	var buf_checked := 0
	var buf_bad := 0
	for c in man["chunks"]:
		var scene_path: String = "res://" + String(c["scene"])
		var ps := load(scene_path) as PackedScene
		_ok(ps != null, "chunk scene failed to load: " + scene_path)
		if ps == null:
			continue
		var inst := ps.instantiate()
		_ok(inst != null, "chunk scene failed to instantiate: " + scene_path)
		if inst == null:
			continue
		chunk_nodes[c["region"]] = inst
		if ents_by_id.size() > 0:
			var mmroot := inst.get_node_or_null("MultiMeshes")
			for mmd in c["multimeshes"]:
				var mmi := mmroot.get_node_or_null(String(mmd["node"])) as MultiMeshInstance3D
				if mmi == null or mmi.multimesh == null:
					continue
				var ids: Array = mmd["entity_ids"]
				_ok(mmi.multimesh.instance_count == ids.size(), "%s: scene buffer holds %d instances, manifest says %d" % [mmd["node"], mmi.multimesh.instance_count, ids.size()])
				for i in mini(ids.size(), mmi.multimesh.instance_count):
					var exp := _expected_xf(ents_by_id[ids[i]])
					buf_checked += 1
					if not _xf_close(mmi.multimesh.get_instance_transform(i), exp, 0.01):
						buf_bad += 1
		holder.add_child(inst)
	info["multimesh_buffer_instances_checked"] = buf_checked
	info["multimesh_buffer_instances_wrong"] = buf_bad
	_ok(buf_bad == 0, "MultiMesh sub-resource buffer disagrees with the entity transforms for %d of %d instances" % [buf_bad, buf_checked])
	get_tree().root.add_child(holder)
	await get_tree().process_frame

	# --- 2. counts, transforms, ground snapping, visibility, lights ---------------------------------
	var n_individual := 0
	var n_multi := 0
	var n_npc := 0
	var n_paths := 0
	var n_lights := 0
	var n_part_nodes := 0
	var max_ground_err := 0.0
	var y_min := 1e9
	var y_max := -1e9
	var catalog_nodes := 0
	var vis_checked := 0
	var tf_checked := 0
	var lamp_ids := {}
	for c in man["chunks"]:
		var cn: Node = chunk_nodes.get(c["region"])
		if cn == null:
			continue
		var ents := cn.get_node("Entities")
		var mm_ids := {}
		for mmd in c["multimeshes"]:
			for id in mmd["entity_ids"]:
				mm_ids[id] = mmd
		for ch in ents.get_children():
			if ch.has_meta("wb_id"):
				n_individual += 1
				var id: String = ch.get_meta("wb_id")
				var e: Variant = ents_by_id.get(id)
				if e != null:
					tf_checked += 1
					_ok(_xf_close((ch as Node3D).global_transform, _expected_xf(e), tol_pos), "%s: transform differs from the export data" % id)
					if hm != null:
						var p: Array = e["pos"]
						var g := _ground(float(p[0]), float(p[2]))
						var want := (float(p[1]) if "abs_y" in str(e["tags"]) else g + float(e.get("y_offset", 0.0)))
						var err := absf((ch as Node3D).global_position.y - want)
						max_ground_err = maxf(max_ground_err, err)
						_ok(err <= tol_y, "%s: y %.3f is %.3f m off the terrain truth %.3f" % [id, (ch as Node3D).global_position.y, err, want])
					if e.get("catalog_id", "") != "":
						catalog_nodes += 1
						var gl: Array = []
						_geoms(ch, gl)
						_ok(gl.size() > 0, "%s: instanced glb has no geometry" % id)
						for gi in gl:
							vis_checked += 1
							var vr: Dictionary = e["vis"]
							_ok(absf((gi as GeometryInstance3D).visibility_range_end - float(vr["end"])) < 0.01, "%s: visibility_range_end %.1f != catalog %.1f" % [id, (gi as GeometryInstance3D).visibility_range_end, float(vr["end"])])
						if e.get("light") != null:
							lamp_ids[id] = true
				y_min = minf(y_min, (ch as Node3D).global_position.y)
				y_max = maxf(y_max, (ch as Node3D).global_position.y)
		for mmd in c["multimeshes"]:
			var mmi := cn.get_node("MultiMeshes").get_node_or_null(String(mmd["node"])) as MultiMeshInstance3D
			_ok(mmi != null, "multimesh node %s missing" % mmd["node"])
			if mmi == null:
				continue
			var ids: Array = mmd["entity_ids"]
			n_multi += ids.size()
			_ok(mmi.multimesh.mesh != null, "%s: MultiMesh has no mesh after _ready" % mmd["node"])
			_ok(mmi.multimesh.instance_count == ids.size(), "%s: instance_count %d != %d" % [mmd["node"], mmi.multimesh.instance_count, ids.size()])
			_ok(absf(mmi.visibility_range_end - float(mmd["visibility_range"][1])) < 0.01, "%s: visibility_range_end %.1f != %.1f" % [mmd["node"], mmi.visibility_range_end, float(mmd["visibility_range"][1])])
			vis_checked += 1
			var parts: Array = [mmi]
			for k in mmi.get_children():
				if k is MultiMeshInstance3D:
					parts.append(k)
					n_part_nodes += 1
					_ok(absf((k as MultiMeshInstance3D).visibility_range_end - float(mmd["visibility_range"][1])) < 0.01, "%s/%s: part visibility_range_end differs" % [mmd["node"], k.name])
			if ents_by_id.size() > 0:
				for part in parts:
					var pm: MultiMesh = (part as MultiMeshInstance3D).multimesh
					_ok(pm.mesh != null and pm.instance_count == ids.size(), "%s/%s: part has no mesh / wrong count" % [mmd["node"], part.name])
					var rel0 := Transform3D.IDENTITY
					for i in mini(ids.size(), pm.instance_count):
						var e2: Dictionary = ents_by_id[ids[i]]
						var rel := _expected_xf(e2).affine_inverse() * pm.get_instance_transform(i)
						if i == 0:
							rel0 = rel
						tf_checked += 1
						_ok(_xf_close(rel, rel0, 0.005), "%s/%s instance %d (%s): transform is not the expected transform times a constant part offset" % [mmd["node"], part.name, i, ids[i]])
						if hm != null and part == mmi:
							var p2: Array = e2["pos"]
							var g2 := _ground(float(p2[0]), float(p2[2]))
							var want2 := (float(p2[1]) if "abs_y" in str(e2["tags"]) else g2 + float(e2.get("y_offset", 0.0)))
							var err2 := absf(float(p2[1]) - want2)
							max_ground_err = maxf(max_ground_err, err2)
							_ok(err2 <= tol_y, "%s: y %.3f is %.3f m off the terrain truth %.3f" % [ids[i], float(p2[1]), err2, want2])
							y_min = minf(y_min, float(p2[1]))
							y_max = maxf(y_max, float(p2[1]))
					if part == mmi:
						info["multimesh_part_offset_" + String(mmd["asset"])] = [snappedf(rel0.origin.x, 0.001), snappedf(rel0.origin.y, 0.001), snappedf(rel0.origin.z, 0.001)]
			if String(mmd["asset"]).begins_with("kit:"):
				catalog_nodes += ids.size()
		# NPC markers
		for m in cn.get_node("NPCSpawns").get_children():
			n_npc += 1
			if hm != null:
				var gy := _ground((m as Node3D).global_position.x, (m as Node3D).global_position.z)
				var nd: Variant = npcs_by_id.get(String(m.name))
				var off := 0.0
				if nd != null:
					off = float(nd.get("y_offset", 0.0))
				var er := absf((m as Node3D).global_position.y - (gy + off))
				max_ground_err = maxf(max_ground_err, er)
				_ok(er <= tol_y, "npc %s: y %.3f is %.3f m off terrain truth %.3f" % [m.name, (m as Node3D).global_position.y, er, gy + off])
				y_min = minf(y_min, (m as Node3D).global_position.y)
				y_max = maxf(y_max, (m as Node3D).global_position.y)
		# paths: Curve3D points sit on the ground (+0.05)
		for p3 in cn.get_node("Paths").get_children():
			n_paths += 1
			var curve: Curve3D = (p3 as Path3D).curve
			for i in curve.point_count:
				var pt := curve.get_point_position(i)
				if hm != null:
					var gp := _ground(pt.x, pt.z)
					var ep := absf(pt.y - (gp + 0.05))
					max_ground_err = maxf(max_ground_err, ep)
					_ok(ep <= tol_y, "path %s point %d: y %.3f vs terrain %.3f + 0.05" % [p3.name, i, pt.y, gp])
	for l in get_tree().get_nodes_in_group("wk_sodium_light"):
		n_lights += 1
		_ok(l is SpotLight3D, "wk_sodium_light member %s is not a SpotLight3D" % l.name)
		_ok(l.has_meta("base_energy"), "%s: missing base_energy meta" % l.name)
	info["entities_individual"] = n_individual
	info["entities_multimesh"] = n_multi
	info["multimesh_part_nodes"] = n_part_nodes
	info["npc_markers"] = n_npc
	info["paths"] = n_paths
	info["catalog_entities"] = catalog_nodes
	info["visibility_checks"] = vis_checked
	info["transform_checks"] = tf_checked
	info["sodium_lights"] = n_lights
	info["lamps_expected"] = lamp_ids.size()
	info["max_ground_error_m"] = snappedf(max_ground_err, 0.0001)
	info["y_range"] = [snappedf(y_min, 0.001), snappedf(y_max, 0.001)]
	_ok(n_individual + n_multi == int(man["counts"]["entities"]), "entity count: %d instanced + %d multimesh != manifest %d" % [n_individual, n_multi, int(man["counts"]["entities"])])
	_ok(n_npc == int(man["counts"]["npcs"]), "npc markers %d != manifest %d" % [n_npc, int(man["counts"]["npcs"])])
	_ok(n_paths == int(man["counts"]["paths"]), "paths %d != manifest %d" % [n_paths, int(man["counts"]["paths"])])
	if ents_by_id.size() > 0:
		_ok(n_lights == lamp_ids.size(), "SpotLight3D count %d != catalog lamps %d" % [n_lights, lamp_ids.size()])
	_ok(float(info["y_range"][1]) - float(info["y_range"][0]) > 0.5 or hm == null, "terrain snapping produced no height variation")

	# --- 3. the optional runtime loader builds the same world ---------------------------------------------
	holder.queue_free()
	await get_tree().process_frame
	if loader_json != null and FileAccess.file_exists(pkg + "/world_build_loader.gd"):
		var ld := Node3D.new()
		ld.set_script(load(pkg + "/world_build_loader.gd"))
		ld.set("data_path", "res://" + String(man["files"].filter(func(f): return String(f).ends_with(".world.json"))[0]))
		ld.set("build_on_ready", false)
		get_tree().root.add_child(ld)
		var made: int = ld.call("build")
		var want := int(man["counts"]["entities"]) + int(man["counts"]["zones"]) + int(man["counts"]["paths"]) + int(man["counts"]["npcs"])
		info["loader_nodes"] = made
		_ok(made == want, "loader built %d nodes, expected %d" % [made, want])
		await get_tree().process_frame
		var ll := 0
		for l in get_tree().get_nodes_in_group("wk_sodium_light"):
			if ld.is_ancestor_of(l):
				ll += 1
		info["loader_lights"] = ll
		_ok(ll == lamp_ids.size(), "loader added %d lamp lights, expected %d" % [ll, lamp_ids.size()])
		ld.queue_free()
	info["ms"] = Time.get_ticks_msec() - t0
	_finish()

func _finish() -> void:
	info["checks"] = checks
	info["fail_count"] = fails.size()
	info["failures"] = fails
	print("WBV_RESULT ", JSON.stringify(info))
	get_tree().quit(1 if fails.size() > 0 else 0)
