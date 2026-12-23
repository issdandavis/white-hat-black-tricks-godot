extends SceneTree
# Headless check of jules.glb: meshes, blend shapes, bones, face driver, and an in-engine screenshot.
var root3d: Node3D
var face
var frames := 0
var shots := []
func _initialize() -> void:
	var ps: PackedScene = load("res://jules.glb")
	var j: Node3D = ps.instantiate()
	root3d = Node3D.new(); get_root().add_child(root3d); root3d.add_child(j)
	var tris := 0
	for mi in _all(j, "MeshInstance3D"):
		var t := 0
		for s in mi.mesh.get_surface_count():
			var arr = mi.mesh.surface_get_arrays(s)
			t += (arr[Mesh.ARRAY_INDEX].size() / 3) if arr[Mesh.ARRAY_INDEX] else arr[Mesh.ARRAY_VERTEX].size() / 3
		tris += t
		print("MESH ", mi.name, " tris=", t, " blendshapes=", mi.mesh.get_blend_shape_count(), " mat=", mi.mesh.surface_get_material(0).resource_name if mi.mesh.surface_get_material(0) else "none")
	print("TOTAL_TRIS ", tris)
	var sk: Skeleton3D = _all(j, "Skeleton3D")[0]
	print("BONES ", sk.get_bone_count(), " eye.L=", sk.find_bone("eye.L"), " head=", sk.find_bone("head"))
	_apply_readme_materials(j)
	face = load("res://jules_face.gd").new(); face.model_root = j; j.add_child(face)
	var sh = load("res://wet_road.gdshader"); var sm := ShaderMaterial.new(); sm.shader = sh
	print("SHADER_UNIFORMS ", sh.get_shader_uniform_list().size())
	# scene for screenshot
	var cam := Camera3D.new(); root3d.add_child(cam); cam.fov = 22
	cam.look_at_from_position(Vector3(0.35, 1.66, 1.15), Vector3(0, 1.62, 0)); cam.current = true
	var sun := DirectionalLight3D.new(); root3d.add_child(sun); sun.rotation_degrees = Vector3(-14, 35, 0); sun.light_color = Color(1, 0.72, 0.5); sun.light_energy = 2.2; sun.shadow_enabled = true
	var fill := OmniLight3D.new(); root3d.add_child(fill); fill.position = Vector3(-1.2, 1.9, 1.2); fill.light_color = Color(0.6, 0.72, 1.0); fill.light_energy = 1.2; fill.omni_range = 5
	var key := OmniLight3D.new(); root3d.add_child(key); key.position = Vector3(0.9, 1.8, 1.0); key.light_energy = 1.6; key.omni_range = 5; key.light_color = Color(1, 0.9, 0.8)
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; root3d.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.11, 0.12, 0.15)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.35, 0.36, 0.42); env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.ssao_enabled = true
	shots = [["neutral", Vector3(0.35, 1.66, 1.15)], ["smirk", Vector3(0.35, 1.66, 1.15)], ["laugh", Vector3(0.35, 1.66, 1.15)], ["worried", Vector3(0.35, 1.66, 1.15)]]
	face.set_expression("neutral")

func _apply_readme_materials(j: Node) -> void:
	# the settings from characters_3d/README.md section 2
	for mi in _all(j, "MeshInstance3D"):
		var m: StandardMaterial3D = mi.mesh.surface_get_material(0)
		if m == null: continue
		m = m.duplicate(); mi.set_surface_override_material(0, m)
		match String(mi.name):
			"Jules_Body":
				m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.35
				m.subsurf_scatter_transmittance_enabled = true; m.subsurf_scatter_transmittance_color = Color("#C2483A")
				m.subsurf_scatter_transmittance_depth = 0.08; m.subsurf_scatter_transmittance_boost = 0.1
				m.metallic_specular = 0.35; m.normal_scale = 0.6
			"Jules_Eye_L", "Jules_Eye_R":
				m.roughness = 0.08; m.clearcoat_enabled = true; m.clearcoat = 1.0; m.clearcoat_roughness = 0.02; m.metallic_specular = 0.6
			"Jules_Brow_L", "Jules_Brow_R", "Jules_Lashes":
				m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_HASH; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.roughness = 0.7
			"Jules_Hair":
				m.roughness = 0.7; m.metallic_specular = 0.1
			"Jules_Hoodie", "Jules_HoodRoll", "Jules_Jeans":
				m.roughness = 0.85; m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
			"Jules_ZipPull_Coral":
				m.emission_enabled = true; m.emission = Color("#FF3D6B"); m.emission_energy_multiplier = 0.15

func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out

var shot_i := 0
func _process(_d: float) -> bool:
	frames += 1
	if frames == 2:
		face.look_at_point(Vector3(2.0, 1.66, 1.0))
	if frames % 40 == 1 and frames > 1:
		face.set_expression(shots[shot_i][0])
	if frames % 40 == 39:
		face._blink_wait = 99.0
		var img := get_root().get_texture().get_image()
		img.save_png("res://shot_%s.png" % shots[shot_i][0])
		var sk2: Skeleton3D = _all(root3d, "Skeleton3D")[0]
		var e := sk2.find_bone("eye.L"); var eg := sk2.get_bone_global_pose(e); var er := sk2.get_bone_global_rest(e)
		print("GAZE rest_fwd=", (er.basis * er.basis.inverse() * Vector3(0,0,1)), " now_fwd=", (eg.basis * er.basis.inverse() * Vector3(0,0,1)).normalized())
		print("SHOT ", shots[shot_i][0], " body exp_smirk=", _all(root3d, "MeshInstance3D").filter(func(m): return m.name.contains("Body"))[0].get_blend_shape_value(_all(root3d, "MeshInstance3D").filter(func(m): return m.name.contains("Body"))[0].find_blend_shape_by_name("exp_smirk")))
		shot_i += 1
		if shot_i >= shots.size():
			return true
	return false
