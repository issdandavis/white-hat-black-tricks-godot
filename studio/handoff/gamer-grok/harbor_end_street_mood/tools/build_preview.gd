extends SceneTree
## Harbor End rain-cleared street preview: builds materials, environment and harbor_end_street_preview.tscn,
## then reloads the saved scene and renders the three 1280x720 stills from its cameras.
## usage: xvfb-run -a godot --path . --rendering-driver vulkan --script tools/build_preview.gd -- [--norender] [--shot=hero]

const GRADE_DEG := 4.0          # downhill grade toward -Z
const ROAD_W := 10.0
const STREET_LEN := 230.0
var _shots := {"Cam_Hero": "render_hero_street.png", "Cam_PuddlesCloseup": "render_wet_puddles_closeup.png", "Cam_CherryPorchOlympics": "render_cherry_porch_olympics.png"}

func _init() -> void:
	call_deferred("_run")

func _args() -> Dictionary:
	var d := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			var kv := a.substr(2).split("=")
			d[kv[0]] = kv[1] if kv.size() > 1 else "1"
	return d

func _run() -> void:
	var a := _args()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://materials"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://env"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://renders"))
	var mats := make_materials()
	var env := make_environment()
	var scene := build_scene(mats, env)
	_own(scene, scene)
	var ps := PackedScene.new()
	print("PACK err=", ps.pack(scene))
	print("SAVE tscn err=", ResourceSaver.save(ps, "res://harbor_end_street_preview.tscn"))
	scene.free()
	if a.has("norender"):
		quit()
		return
	var loaded: PackedScene = load("res://harbor_end_street_preview.tscn")
	var inst := loaded.instantiate()
	get_root().add_child(inst)
	var only: String = a.get("shot", "")
	for cam_name in _shots:
		if only != "" and not cam_name.to_lower().contains(only):
			continue
		var cam := inst.find_child(cam_name, true, false) as Camera3D
		cam.current = true
		for i in 90:
			await process_frame
		await RenderingServer.frame_post_draw
		var img := get_root().get_texture().get_image()
		var p := ProjectSettings.globalize_path("res://renders/" + _shots[cam_name])
		print("RENDER ", cam_name, " ", img.get_size(), " -> ", p, " err=", img.save_png(p))
	quit()

func _own(n: Node, owner: Node) -> void:
	for c in n.get_children():
		c.owner = owner
		if c.scene_file_path == "":
			_own(c, owner)

func _save(res: Resource, path: String) -> Resource:
	var err := ResourceSaver.save(res, path)
	if err != OK:
		push_error("save failed " + path)
	return load(path)

func _smat(shader: String, params: Dictionary, path: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/" + shader)
	for k in params:
		m.set_shader_parameter(k, params[k])
	return _save(m, "res://materials/" + path) as ShaderMaterial

func make_materials() -> Dictionary:
	var d := {}
	d.asphalt = _smat("wet_asphalt.gdshader", {"road_width_m": ROAD_W, "puddle_coverage": 0.17, "puddle_scale_m": 4.0, "rough_damp": 0.26, "aggregate_normal": 0.6}, "harbor_wet_asphalt.tres")
	d.sidewalk = _smat("wet_sidewalk.gdshader", {"procedural_joints": true, "slab_width_m": 4.0, "drain_side_x": 2.0}, "harbor_wet_sidewalk.tres")
	d.slabs = _smat("wet_sidewalk.gdshader", {"procedural_joints": false, "slab_width_m": 3.0, "drain_side_x": 0.0}, "harbor_wet_sidewalk_kit_slabs.tres")
	d.blossom = _smat("cherry_blossom_foliage.gdshader", {"inner_shadow": 0.12, "up_bias": 0.45, "tint": Color(1.12, 1.06, 1.1), "backlight_strength": 0.5, "backlight_color": Color(1.0, 0.8, 0.86)}, "harbor_cherry_blossom.tres")
	d.shrub = _smat("cherry_blossom_foliage.gdshader", {"spherical_normals": 0.0, "up_bias": 0.5, "backlight_strength": 0.35, "inner_shadow": 0.15, "wind_strength": 0.015, "backlight_color": Color(0.8, 0.5, 0.8)}, "harbor_rhodo_shrub.tres")
	d.petals = _smat("cherry_blossom_foliage.gdshader", {"spherical_normals": 0.0, "up_bias": 1.0, "wind_strength": 0.0, "inner_shadow": 0.0, "backlight_strength": 0.0, "roughness_val": 0.3}, "harbor_fallen_petals.tres")
	var ground := StandardMaterial3D.new()
	ground.albedo_color = Color("#3E4A30"); ground.roughness = 0.95
	d.ground = _save(ground, "res://materials/harbor_ground_grass.tres")
	var far := StandardMaterial3D.new()
	far.albedo_color = Color("#2A3628"); far.roughness = 1.0
	d.far = _save(far, "res://materials/harbor_far_terrain.tres")
	var wire := StandardMaterial3D.new()
	wire.albedo_color = Color("#141516"); wire.roughness = 0.45
	d.wire = _save(wire, "res://materials/harbor_power_wire.tres")
	var town := StandardMaterial3D.new()
	town.vertex_color_use_as_albedo = true; town.vertex_color_is_srgb = true; town.roughness = 0.85
	d.town = _save(town, "res://materials/harbor_distant_town.tres")
	return d

func make_environment() -> Environment:
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/harbor_overcast_sky.gdshader")
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 1.0
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.0
	# wet streets need SSR; tuned for a GTX 1660 Ti (half-res-ish step count)
	e.ssr_enabled = true
	e.ssr_max_steps = 56
	e.ssr_fade_in = 0.12
	e.ssr_fade_out = 2.0
	e.ssr_depth_tolerance = 0.25
	e.ssao_enabled = true
	e.ssao_radius = 1.2
	e.ssao_intensity = 1.6
	e.ssao_detail = 0.6
	e.sdfgi_enabled = true
	e.sdfgi_cascades = 4
	e.sdfgi_min_cell_size = 0.25
	e.sdfgi_use_occlusion = true
	e.sdfgi_energy = 0.8
	e.sdfgi_y_scale = Environment.SDFGI_Y_SCALE_75_PERCENT
	e.glow_enabled = true
	e.glow_intensity = 0.45
	e.glow_bloom = 0.03
	e.glow_hdr_threshold = 1.1
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	e.fog_light_color = Color(0.72, 0.77, 0.84)
	e.fog_light_energy = 1.0
	e.fog_sun_scatter = 0.12
	e.fog_density = 0.00006
	e.fog_aerial_perspective = 0.35
	e.fog_sky_affect = 0.08
	e.fog_height = -22.0
	e.fog_height_density = 0.02
	e.volumetric_fog_enabled = true
	e.volumetric_fog_density = 0.0016
	e.volumetric_fog_albedo = Color(0.88, 0.9, 0.93)
	e.volumetric_fog_anisotropy = 0.35
	e.volumetric_fog_length = 80.0
	e.volumetric_fog_ambient_inject = 0.2
	e.volumetric_fog_sky_affect = 0.0
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.12
	e.adjustment_contrast = 1.04
	return _save(e, "res://env/harbor_rain_cleared_env.tres") as Environment

func glb(name: String) -> Node3D:
	var ps: PackedScene = load("res://models/" + name + ".glb")
	var n := ps.instantiate() as Node3D
	return n

func mesh_node(name: String, mesh: Mesh, mat: Material, pos: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name; mi.mesh = mesh; mi.material_override = mat; mi.position = pos
	return mi

func rock_h(x: float) -> float:
	var t := clampf((x - 3.45) / 4.6, 0.0, 1.0)
	return 0.78 + 0.55 * pow(minf(1.0, t * 2.0), 0.8) + 0.65 * pow(maxf(0.0, (t - 0.5) * 2.0), 0.7)

func set_cam(cam: Camera3D, pos: Vector3, target: Vector3, fov: float) -> void:
	cam.transform = Transform3D(Basis.looking_at(target - pos, Vector3.UP), pos)
	cam.fov = fov
	cam.far = 6000.0
	cam.near = 0.08

func build_scene(mats: Dictionary, env: Environment) -> Node3D:
	var root := Node3D.new()
	root.name = "HarborEndStreetPreview"
	root.set_script(load("res://scripts/harbor_street_dresser.gd"))
	root.set("blossom_material", mats.blossom)
	root.set("shrub_material", mats.shrub)
	root.set("petal_material", mats.petals)
	root.set("slab_sidewalk_material", mats.slabs)
	var we := WorldEnvironment.new(); we.name = "WorldEnvironment"; we.environment = env
	root.add_child(we)
	var sun := DirectionalLight3D.new(); sun.name = "SunThroughCloudBreak"
	sun.light_color = Color("#FFE9CC"); sun.light_energy = 2.1
	sun.rotation_degrees = Vector3(-17.0, -135.0, 0.0)
	sun.shadow_enabled = true; sun.directional_shadow_max_distance = 140.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.shadow_blur = 1.5
	root.add_child(sun)
	# ---------------- street (tilted downhill toward -Z) ----------------
	var st := Node3D.new(); st.name = "Street"; st.rotation_degrees.x = -GRADE_DEG
	root.add_child(st)
	var road := PlaneMesh.new(); road.size = Vector2(ROAD_W, STREET_LEN)
	st.add_child(mesh_node("WetAsphaltRoad", road, mats.asphalt, Vector3(-ROAD_W * 0.5, 0.0, 25.0 - STREET_LEN * 0.5)))
	var fsw := BoxMesh.new(); fsw.size = Vector3(4.2, 0.3, STREET_LEN)
	st.add_child(mesh_node("FarSidewalk", fsw, mats.sidewalk, Vector3(-ROAD_W - 2.1, 0.0, 25.0 - STREET_LEN * 0.5)))
	var g := PlaneMesh.new(); g.size = Vector2(160.0, STREET_LEN + 20.0)
	st.add_child(mesh_node("BaseGround", g, mats.ground, Vector3(-20.0, -0.05, 25.0 - STREET_LEN * 0.5)))
	var bank := PlaneMesh.new(); bank.size = Vector2(80.0, STREET_LEN)
	st.add_child(mesh_node("BankTopLawn", bank, mats.ground, Vector3(10.4 + 40.0, rock_h(8.3) - 0.04, 25.0 - STREET_LEN * 0.5)))
	var kit := Node3D.new(); kit.name = "Kit"; st.add_child(kit)
	var z := 24.0
	var k := 0
	while z > 25.0 - STREET_LEN + 1.0:
		var r := glb("mossy_rockery_curb"); r.name = "Rockery_%02d" % k; r.position = Vector3(0, 0, z); kit.add_child(r)
		z -= 24.0; k += 1
	for i in 4:
		var b := glb("pnw_porch_storefront"); b.name = "StreetBlock_%d" % i; b.position = Vector3(0, 0, 46.0 - i * 48.0); kit.add_child(b)
	var trees := [[Vector3(5.7, rock_h(5.7) - 0.12, -6.0), 0.0, 1.15], [Vector3(6.3, rock_h(6.3) - 0.12, -63.0), 0.5, 0.92], [Vector3(5.9, rock_h(5.9) - 0.12, -121.0), -0.4, 1.05]]
	for i in trees.size():
		var t := glb("cherry_blossom_tree"); t.name = "CherryTree_%d" % i
		t.position = trees[i][0]; t.rotation.y = trees[i][1]; t.scale = Vector3.ONE * trees[i][2]; kit.add_child(t)
	# utility poles + streetlamps + catenary wires
	var poles := []
	var pz := 20.0
	while pz > 25.0 - STREET_LEN:
		poles.append(Vector3(2.7, 0.15, pz)); pz -= 30.0
	for i in poles.size():
		var p := glb("harbor_streetlamp"); p.name = "UtilityPole_%02d" % i; p.position = poles[i]; kit.add_child(p)
		var sl := SpotLight3D.new(); sl.name = "LampPool_%02d" % i
		sl.position = poles[i] + Vector3(-2.57, 7.8, 0.0); sl.rotation_degrees = Vector3(-90, 0, 0)
		sl.light_color = Color("#FFC27A"); sl.light_energy = 3.0; sl.spot_range = 14.0; sl.spot_angle = 62.0
		sl.shadow_enabled = false
		kit.add_child(sl)
	kit.add_child(_wires(poles, mats.wire))
	# ---------------- cameras (children of the tilted street) ----------------
	var c1 := Camera3D.new(); c1.name = "Cam_Hero"; st.add_child(c1)
	set_cam(c1, Vector3(1.5, 1.75, 6.5), Vector3(-1.8, 0.9, -60.0), 54.0)
	var c2 := Camera3D.new(); c2.name = "Cam_PuddlesCloseup"; st.add_child(c2)
	set_cam(c2, Vector3(-0.9, 0.42, 3.0), Vector3(1.2, 0.35, -9.0), 55.0)
	var c3 := Camera3D.new(); c3.name = "Cam_CherryPorchOlympics"; st.add_child(c3)
	set_cam(c3, Vector3(-8.0, 1.7, 16.0), Vector3(3.5, 4.6, -20.0), 58.0)
	# ---------------- beyond the street: valley, distant town, foothills, Olympics ----------------
	var far := PlaneMesh.new(); far.size = Vector2(2600.0, 1500.0)
	root.add_child(mesh_node("ValleyFloor", far, mats.far, Vector3(0, -14.5, -200.0 - 750.0)))
	root.add_child(_town(mats.town))
	var bd := glb("olympic_ridge_backdrop"); bd.name = "OlympicRidgeBackdrop"; root.add_child(bd)
	return root

func _wires(poles: Array, mat: Material) -> MeshInstance3D:
	var offs := [Vector3(-1.05, 10.6, 0), Vector3(-0.45, 10.6, 0), Vector3(0.45, 10.6, 0), Vector3(1.05, 10.6, 0), Vector3(0, 11.78, 0), Vector3(0.28, 8.4, 0), Vector3(0.28, 8.9, 0)]
	var stt := SurfaceTool.new()
	stt.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in poles.size() - 1:
		for o in offs:
			var a: Vector3 = poles[i] + o
			var b: Vector3 = poles[i + 1] + o
			var seg := 20
			var r := 0.012
			for s in seg:
				var p0 := _cat(a, b, float(s) / seg)
				var p1 := _cat(a, b, float(s + 1) / seg)
				var d := (p1 - p0).normalized()
				var n1 := d.cross(Vector3.UP).normalized() * r
				var n2 := d.cross(n1).normalized() * r
				var ring := [n1, n2, -n1, -n2]
				for j in 4:
					var q0: Vector3 = ring[j]; var q1: Vector3 = ring[(j + 1) % 4]
					stt.set_normal(q0.normalized()); stt.add_vertex(p0 + q0)
					stt.set_normal(q1.normalized()); stt.add_vertex(p0 + q1)
					stt.set_normal(q1.normalized()); stt.add_vertex(p1 + q1)
					stt.set_normal(q0.normalized()); stt.add_vertex(p0 + q0)
					stt.set_normal(q1.normalized()); stt.add_vertex(p1 + q1)
					stt.set_normal(q0.normalized()); stt.add_vertex(p1 + q0)
	var mi := MeshInstance3D.new(); mi.name = "PowerWires"; mi.mesh = stt.commit(); mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

func _cat(a: Vector3, b: Vector3, t: float) -> Vector3:
	var p := a.lerp(b, t)
	p.y -= 0.45 * 4.0 * t * (1.0 - t)
	return p

func _town(mat: Material) -> Node3D:
	var n := Node3D.new(); n.name = "DistantTownAndForest"
	var rng := RandomNumberGenerator.new(); rng.seed = 1977
	var house := BoxMesh.new(); house.size = Vector3(7, 5, 9)
	var roof := PrismMesh.new(); roof.size = Vector3(7.6, 2.4, 9.6)
	var tree := _fir_mesh()
	var mh := _mm("TownHouses", house, 260, mat)
	var mr := _mm("TownRoofs", roof, 260, mat)
	var cols := [Color("#C9C1B0"), Color("#9AA3A6"), Color("#E0DACB"), Color("#8E5B48"), Color("#6F7F86"), Color("#B8A889")]
	for i in 260:
		var x := rng.randf_range(-420, 420); var z := rng.randf_range(-215, -720)
		if absf(x + 5.0) < 14.0 and z > -260.0: x += 40.0
		var basis := Basis(Vector3.UP, rng.randf_range(-0.3, 0.3) + (PI * 0.5 if rng.randf() < 0.5 else 0.0))
		var s := rng.randf_range(0.8, 1.5)
		mh.multimesh.set_instance_transform(i, Transform3D(basis.scaled(Vector3(s, s, s)), Vector3(x, -14.5 + 2.5 * s, z)))
		mh.multimesh.set_instance_color(i, cols[rng.randi() % cols.size()])
		mr.multimesh.set_instance_transform(i, Transform3D(basis.scaled(Vector3(s, s, s)), Vector3(x, -14.5 + 6.2 * s, z)))
		mr.multimesh.set_instance_color(i, Color("#3B3D40") if rng.randf() < 0.7 else Color("#6E2E26"))
	var ntree := 1400
	var mt := _mm("Conifers", tree, ntree, mat)
	for i in ntree:
		var x: float; var z: float; var y: float
		if i < 140:     # firs on the hillside bank and behind the storefronts
			var right := rng.randf() < 0.6
			x = rng.randf_range(48, 120) if right else rng.randf_range(-120, -40)
			z = rng.randf_range(10, -200)
			y = -z * tan(deg_to_rad(GRADE_DEG)) * -1.0 + (2.0 if right else 0.0)
			y = z * tan(deg_to_rad(GRADE_DEG)) + (2.0 if right else 0.0)
		else:
			x = rng.randf_range(-700, 700); z = rng.randf_range(-260, -920); y = -14.5
		var s := rng.randf_range(0.7, 1.35)
		mt.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3(s, s * rng.randf_range(0.9, 1.4), s)), Vector3(x, y, z)))
		mt.multimesh.set_instance_color(i, Color("#0F1A12").lerp(Color("#1F2D1D"), rng.randf()))
	n.add_child(mh); n.add_child(mr); n.add_child(mt)
	return n

func _mm(name: String, mesh: Mesh, count: int, mat: Material) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true
	mm.mesh = mesh; mm.instance_count = count
	var mi := MultiMeshInstance3D.new(); mi.name = name; mi.multimesh = mm; mi.material_override = mat
	return mi

func _fir_mesh() -> ArrayMesh:
	# stacked drooping tiers read as a Douglas fir / hemlock silhouette at distance (origin at ground)
	var stt := SurfaceTool.new()
	stt.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := CylinderMesh.new(); trunk.top_radius = 0.22; trunk.bottom_radius = 0.35; trunk.height = 4.0; trunk.radial_segments = 6; trunk.rings = 1
	stt.append_from(trunk, 0, Transform3D(Basis.IDENTITY, Vector3(0, 2.0, 0)))
	var n := 9
	for i in n:
		var f := float(i) / float(n - 1)
		var c := CylinderMesh.new(); c.top_radius = 0.05; c.bottom_radius = lerpf(2.5, 0.45, f); c.height = lerpf(3.2, 1.8, f)
		c.radial_segments = 12; c.rings = 2
		var rot := Basis(Vector3.UP, f * 2.3)
		stt.append_from(c, 0, Transform3D(rot, Vector3(0, 2.6 + f * 14.0 + c.height * 0.5, 0)))
	return stt.commit()
