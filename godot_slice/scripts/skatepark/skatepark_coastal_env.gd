class_name SkateparkCoastalEnv
extends Node3D

## PNW Harbor End Coastal Skatepark environment & lighting kit (Graphy 2, Dec 17 2026)
## Integrated into Cafe Row Skatepark ("A Day at the Skatepark") without altering
## SkatePark's tested physics/collision geometry (rails_local, lips_local, bowl, ramps).

var time_ctrl: SkateparkTimeController
var sun_light: DirectionalLight3D
var moon_light: DirectionalLight3D
var world_env: WorldEnvironment
var sky_mat: ProceduralSkyMaterial
var water_mat: ShaderMaterial

var mat_concrete: StandardMaterial3D
var mat_asphalt: StandardMaterial3D
var mat_cedar: StandardMaterial3D
var mat_steel: StandardMaterial3D

var props_loaded: int = 0
var foliage_instances: int = 0

func build() -> void:
	_init_materials()
	_build_environment_and_lights()
	time_ctrl = SkateparkTimeController.new()
	time_ctrl.name = "SkateparkTimeController"
	add_child(time_ctrl)
	_build_props_and_lamps()
	_build_seawall()
	_build_foliage()
	_build_water_and_olympics()
	time_ctrl.setup(sun_light, moon_light, world_env, sky_mat, water_mat)

func apply_phase(phase: String) -> void:
	if time_ctrl == null:
		return
	match phase:
		"golden":
			time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.GOLDEN_HOUR)
		"dusk":
			time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.DUSK)
		_:
			time_ctrl.apply_time_of_day(SkateparkTimeController.TimeOfDay.MORNING)

func _load_tex(path: String) -> Texture2D:
	if not ResourceLoader.exists(path):
		return null
	return load(path) as Texture2D

func _init_materials() -> void:
	mat_concrete = StandardMaterial3D.new()
	mat_concrete.albedo_texture = _load_tex("res://assets/skatepark/textures/concrete_albedo.png")
	mat_concrete.normal_enabled = true
	mat_concrete.normal_texture = _load_tex("res://assets/skatepark/textures/concrete_normal.png")
	mat_concrete.normal_scale = 0.75
	mat_concrete.roughness_texture = _load_tex("res://assets/skatepark/textures/concrete_roughness.png")
	mat_concrete.roughness = 1.0
	mat_concrete.uv1_triplanar = true
	mat_concrete.uv1_scale = Vector3(0.095, 0.095, 0.095)

	mat_asphalt = StandardMaterial3D.new()
	mat_asphalt.albedo_texture = _load_tex("res://assets/skatepark/textures/asphalt_albedo.png")
	mat_asphalt.normal_enabled = true
	mat_asphalt.normal_texture = _load_tex("res://assets/skatepark/textures/asphalt_normal.png")
	mat_asphalt.normal_scale = 0.85
	mat_asphalt.roughness_texture = _load_tex("res://assets/skatepark/textures/asphalt_roughness.png")
	mat_asphalt.roughness = 1.0
	mat_asphalt.uv1_triplanar = true
	mat_asphalt.uv1_scale = Vector3(0.12, 0.12, 0.12)

	mat_cedar = StandardMaterial3D.new()
	mat_cedar.albedo_texture = _load_tex("res://assets/skatepark/textures/cedar_albedo.png")
	mat_cedar.normal_enabled = true
	mat_cedar.normal_texture = _load_tex("res://assets/skatepark/textures/cedar_normal.png")
	mat_cedar.roughness_texture = _load_tex("res://assets/skatepark/textures/cedar_roughness.png")
	mat_cedar.roughness = 1.0
	mat_cedar.uv1_triplanar = true
	mat_cedar.uv1_scale = Vector3(0.45, 0.45, 0.45)

	mat_steel = StandardMaterial3D.new()
	mat_steel.albedo_texture = _load_tex("res://assets/skatepark/textures/steel_albedo.png")
	mat_steel.normal_enabled = true
	mat_steel.normal_texture = _load_tex("res://assets/skatepark/textures/steel_normal.png")
	mat_steel.roughness_texture = _load_tex("res://assets/skatepark/textures/steel_roughness.png")
	mat_steel.metallic = 0.90
	mat_steel.roughness = 0.85
	mat_steel.uv1_triplanar = true
	mat_steel.uv1_scale = Vector3(0.6, 0.6, 0.6)

func _build_environment_and_lights() -> void:
	world_env = WorldEnvironment.new()
	world_env.name = "SkateparkEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	sky_mat = ProceduralSkyMaterial.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true
	env.ssao_radius = 1.15
	env.ssao_intensity = 1.35
	if RenderingServer.get_current_rendering_method() == "forward_plus":
		env.ssil_enabled = true
		env.ssil_intensity = 0.65
		env.ssr_enabled = true
		env.ssr_max_steps = 48
	env.glow_enabled = true
	env.glow_normalized = true
	world_env.environment = env
	add_child(world_env)

	sun_light = DirectionalLight3D.new()
	sun_light.name = "SkateparkSun"
	sun_light.shadow_enabled = true
	sun_light.shadow_blur = 1.5
	sun_light.directional_shadow_max_distance = 110.0
	add_child(sun_light)

	moon_light = DirectionalLight3D.new()
	moon_light.name = "SkateparkMoon"
	moon_light.shadow_enabled = false
	moon_light.light_color = Color(1.0, 0.94, 0.80)
	moon_light.light_energy = 0.0
	moon_light.visible = false
	add_child(moon_light)

func _add_glb(parent: Node, nm: String, path: String, pos: Vector3, rot_deg: Vector3, with_col: bool) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var sc := load(path) as PackedScene
	if sc == null:
		return null
	var inst := sc.instantiate() as Node3D
	inst.name = nm
	inst.position = pos
	inst.rotation_degrees = rot_deg
	parent.add_child(inst)
	props_loaded += 1
	if with_col:
		_attach_trimesh_recursive(inst)
	return inst

func _attach_trimesh_recursive(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var sb := StaticBody3D.new()
			sb.collision_layer = 1
			sb.collision_mask = 1
			var cs := CollisionShape3D.new()
			cs.shape = mi.mesh.create_trimesh_shape()
			sb.add_child(cs)
			mi.add_child(sb)
	for child in node.get_children():
		_attach_trimesh_recursive(child)

func _find_mesh_by_prefix(root: Node, prefix: String) -> MeshInstance3D:
	if root is MeshInstance3D and root.name.begins_with(prefix):
		return root as MeshInstance3D
	for c in root.get_children():
		var found := _find_mesh_by_prefix(c, prefix)
		if found != null:
			return found
	return null

func _build_props_and_lamps() -> void:
	var props := Node3D.new()
	props.name = "HarborEndProps"
	add_child(props)

	# 1. Harbor End Welcome Sign & Community Flyer Kiosk (west of south entrance, clear of kicker)
	var kiosk := _add_glb(props, "HarborEndSignKiosk", "res://assets/skatepark/props/harbor_end_sign_kiosk.glb",
		Vector3(-13.5, 0.0, 16.4), Vector3(0.0, 22.0, 0.0), true)
	if kiosk != null:
		var kb := _find_mesh_by_prefix(kiosk, "KioskLanternBulb")
		var kb_mat := StandardMaterial3D.new()
		kb_mat.albedo_color = Color(1.0, 0.92, 0.76)
		kb_mat.roughness = 0.2
		if kb != null:
			kb.material_override = kb_mat
		var kl := OmniLight3D.new()
		kl.name = "KioskLanternLight"
		kl.position = Vector3(0.0, 2.86, 0.58)
		kl.light_color = Color(1.0, 0.80, 0.50)
		kl.omni_range = 9.0
		kl.omni_attenuation = 1.4
		kl.shadow_enabled = false
		kiosk.add_child(kl)
		time_ctrl.register_lamp(kl, 2.8, kb_mat, Color(1.0, 0.78, 0.42))

	# 2. PNW Cedar & Cast-Iron Skatepark Benches (perimeter clear of skatepark_check lines)
	for b in [
		["BenchEntrance", Vector3(-18.5, 0.0, 16.8), Vector3(0.0, 26.0, 0.0)],
		["BenchSeawallW", Vector3( -5.8, 0.0,-18.6), Vector3(0.0,  0.0, 0.0)],
		["BenchSeawallE", Vector3(  6.8, 0.0,-18.6), Vector3(0.0,  0.0, 0.0)],
	]:
		_add_glb(props, b[0], "res://assets/skatepark/props/park_bench_cedar.glb", b[1], b[2], true)

	# 3. Resting Skateboard leaning against the entrance cedar bench
	_add_glb(props, "RestingSkateboard", "res://assets/skatepark/props/harbor_skateboard.glb",
		Vector3(-17.75, 0.34, 17.30), Vector3(72.0, 26.0, 4.0), false)

	# 4. Mixed-Temperature Coastal Streetlamps (warm amber-sodium & warm-white)
	var lamp_defs := [
		["Streetlamp_SW", Vector3(-21.6, 0.0,  15.4),  35.0, true,  true],
		["Streetlamp_SE", Vector3( 21.6, 0.0,  15.4), -35.0, false, false],
		["Streetlamp_W",  Vector3(-22.4, 0.0,  -2.5),  90.0, false, true],
		["Streetlamp_E",  Vector3( 22.6, 0.0,  -1.5), -90.0, true,  true],
		["Streetlamp_NW", Vector3(-13.5, 0.0, -19.2),   0.0, true,  false],
		["Streetlamp_NE", Vector3( 10.5, 0.0, -19.2),   0.0, false, false],
	]
	for ld in lamp_defs:
		var lamp := _add_glb(props, ld[0], "res://assets/skatepark/props/coastal_streetlamp.glb",
			ld[1], Vector3(0.0, ld[2], 0.0), false)
		if lamp == null:
			continue
		var is_amber: bool = ld[3]
		var col := Color(1.0, 0.64, 0.28) if is_amber else Color(1.0, 0.90, 0.74)
		var bulb_mesh := _find_mesh_by_prefix(lamp, "LampBulb")
		var bulb_mat := StandardMaterial3D.new()
		bulb_mat.albedo_color = col
		bulb_mat.roughness = 0.15
		if bulb_mesh != null:
			bulb_mesh.material_override = bulb_mat
		var ol := OmniLight3D.new()
		ol.name = "LampOmni"
		ol.position = Vector3(0.0, 4.78, 0.96)
		ol.light_color = col
		ol.omni_range = 19.0
		ol.omni_attenuation = 1.32
		ol.shadow_enabled = ld[4]
		lamp.add_child(ol)
		time_ctrl.register_lamp(ol, 5.4 if is_amber else 4.8, bulb_mat, col)

func _build_seawall() -> void:
	var peri := Node3D.new()
	peri.name = "TimberSeawall"
	add_child(peri)
	# Promenade asphalt apron outside the fence leading to the seawall & south parking
	var apron := MeshInstance3D.new()
	apron.name = "CoastalAsphaltApron"
	var bm := BoxMesh.new()
	bm.size = Vector3(96.0, 0.4, 62.0)
	apron.mesh = bm
	apron.material_override = mat_asphalt
	apron.position = Vector3(0.0, -0.26, 4.0)
	peri.add_child(apron)
	for i in range(-10, 11):
		_add_glb(peri, "Seawall_%d" % i, "res://assets/skatepark/props/timber_seawall_section.glb",
			Vector3(float(i) * 4.0, -0.04, -22.5), Vector3.ZERO, false)

func _collect_meshes(node: Node, parent_xf: Transform3D, out: Array[Dictionary]) -> void:
	var cur_xf := parent_xf
	if node is Node3D:
		cur_xf = parent_xf * (node as Node3D).transform
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			out.append({"mesh": mi.mesh, "xf": cur_xf})
	for c in node.get_children():
		_collect_meshes(c, cur_xf, out)

func _instance_glb_multimesh(parent: Node, n: String, glb_path: String, transforms: Array[Transform3D]) -> void:
	if not ResourceLoader.exists(glb_path) or transforms.is_empty():
		return
	var scene := load(glb_path) as PackedScene
	if scene == null:
		return
	var temp := scene.instantiate()
	var parts: Array[Dictionary] = []
	_collect_meshes(temp, Transform3D.IDENTITY, parts)
	temp.queue_free()

	var holder := Node3D.new()
	holder.name = n
	parent.add_child(holder)

	for p_idx in parts.size():
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "%s_Part%d" % [n, p_idx]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = parts[p_idx].mesh
		mm.instance_count = transforms.size()
		var local_xf: Transform3D = parts[p_idx].xf
		for i in transforms.size():
			mm.set_instance_transform(i, transforms[i] * local_xf)
		mmi.multimesh = mm
		holder.add_child(mmi)
	foliage_instances += transforms.size()

func _build_foliage() -> void:
	var fol := Node3D.new()
	fol.name = "PNWCoastalFoliage"
	add_child(fol)

	var rng := RandomNumberGenerator.new()
	rng.seed = 1998

	var fir_xfs: Array[Transform3D] = []
	var fir_spots := [
		Vector3(-29.0, -0.05,-18.0), Vector3(-33.5, -0.05,-11.5), Vector3(-28.5, -0.05, -4.0),
		Vector3(-34.0, -0.05,  3.5), Vector3(-29.5, -0.05, 11.5), Vector3(-35.5, -0.05, 19.0),
		Vector3(-26.0, -0.05, 24.0), Vector3(-38.0, -0.05,-16.0), Vector3(-40.0, -0.05, -5.0),
		Vector3( 29.0, -0.05,-18.5), Vector3( 34.0, -0.05,-12.0), Vector3( 29.5, -0.05, -3.5),
		Vector3( 35.0, -0.05,  4.5), Vector3( 30.0, -0.05, 12.0), Vector3( 36.0, -0.05, 19.5),
		Vector3( 27.0, -0.05, 24.5), Vector3( 38.5, -0.05,-15.5), Vector3( 41.0, -0.05, -4.0),
		Vector3( 33.0, -0.05, -7.5), Vector3( 38.0, -0.05,  9.0), Vector3(-37.0, -0.05,  9.5),
		Vector3(-19.0, -0.05, 27.5), Vector3( 19.0, -0.05, 27.5), Vector3(-10.0, -0.05, 31.0),
		Vector3( 11.0, -0.05, 31.5), Vector3(-32.0, -0.05, 28.0), Vector3( 32.0, -0.05, 28.0),
	]
	for p in fir_spots:
		var s := rng.randf_range(0.78, 1.38)
		var b := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s * rng.randf_range(0.90, 1.22), s))
		fir_xfs.append(Transform3D(b, p))
	_instance_glb_multimesh(fol, "DouglasFirs", "res://assets/skatepark/foliage/douglas_fir.glb", fir_xfs)

	var blossom_xfs: Array[Transform3D] = []
	for bs in [
		[Vector3(-25.8, -0.04, 18.2), 1.05, 0.4],
		[Vector3( 25.8, -0.04, 17.6), 0.96, 1.9],
		[Vector3(-25.8, -0.04,-17.5), 1.12, 3.1],
		[Vector3( 25.8, -0.04,-16.8), 1.08, 4.5],
	]:
		var s: float = bs[1]
		blossom_xfs.append(Transform3D(Basis(Vector3.UP, bs[2]).scaled(Vector3(s, s, s)), bs[0]))
	_instance_glb_multimesh(fol, "BlossomAlders", "res://assets/skatepark/foliage/blossom_alder.glb", blossom_xfs)

	var fern_xfs: Array[Transform3D] = []
	var fern_spots := [
		Vector3(-15.0, 0.0, 17.2), Vector3(-11.8, 0.0, 17.4), Vector3(-20.2, 0.0, 16.8),
		Vector3(-23.6, 0.0, 17.8), Vector3(-23.6, 0.0, 11.0), Vector3(-23.6, 0.0,  2.5),
		Vector3(-23.6, 0.0, -7.5), Vector3(-23.6, 0.0,-16.5), Vector3( 23.6, 0.0, 17.2),
		Vector3( 23.6, 0.0, 10.5), Vector3( 23.6, 0.0, -6.5), Vector3( 23.6, 0.0,-16.0),
	]
	for x_f in range(-32, 34, 4):
		fern_spots.append(Vector3(float(x_f) + rng.randf_range(-0.6, 0.6), -0.04, -21.6))
	for p in fern_spots:
		var s := rng.randf_range(0.75, 1.32)
		fern_xfs.append(Transform3D(Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s, s)), p))
	_instance_glb_multimesh(fol, "CoastalFerns", "res://assets/skatepark/foliage/coastal_fern_cluster.glb", fern_xfs)

func _build_water_and_olympics() -> void:
	var bg := Node3D.new()
	bg.name = "StraitAndOlympicsBackdrop"
	add_child(bg)

	var water_mi := MeshInstance3D.new()
	water_mi.name = "HarborStraitWater"
	var pm := PlaneMesh.new()
	pm.size = Vector2(1400.0, 900.0)
	pm.subdivide_width = 4
	pm.subdivide_depth = 4
	water_mi.mesh = pm
	if ResourceLoader.exists("res://shaders/coastal_water.gdshader"):
		water_mat = ShaderMaterial.new()
		water_mat.shader = load("res://shaders/coastal_water.gdshader") as Shader
		water_mi.material_override = water_mat
	water_mi.position = Vector3(0.0, -1.45, -472.0)
	bg.add_child(water_mi)

	var mtn_mi := MeshInstance3D.new()
	mtn_mi.name = "OlympicMountainRidge"
	mtn_mi.mesh = _make_olympic_ridge_mesh()
	var mtn_mat := StandardMaterial3D.new()
	mtn_mat.vertex_color_use_as_albedo = true
	mtn_mat.roughness = 0.90
	mtn_mi.material_override = mtn_mat
	mtn_mi.position = Vector3(0.0, -2.0, -370.0)
	bg.add_child(mtn_mi)

	var head_mi := MeshInstance3D.new()
	head_mi.name = "WoodedHeadland"
	head_mi.mesh = _make_headland_mesh()
	var head_mat := StandardMaterial3D.new()
	head_mat.vertex_color_use_as_albedo = true
	head_mat.roughness = 0.95
	head_mi.material_override = head_mat
	head_mi.position = Vector3(0.0, -1.8, -195.0)
	bg.add_child(head_mi)

func _make_olympic_ridge_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 96
	var nz := 14
	var span_x := 1150.0
	var span_z := 220.0
	var pts := PackedVector3Array()
	var cols := PackedColorArray()
	pts.resize((nx + 1) * (nz + 1))
	cols.resize((nx + 1) * (nz + 1))

	var c_forest := Color(0.08, 0.17, 0.13)
	var c_rock := Color(0.24, 0.27, 0.31)
	var c_snow := Color(0.86, 0.89, 0.93)

	for iz in range(nz + 1):
		var tz := float(iz) / float(nz)
		var z := lerpf(0.0, -span_z, tz)
		var ridge_env := pow(sin(tz * PI), 0.75)
		for ix in range(nx + 1):
			var tx := float(ix) / float(nx)
			var x := lerpf(-span_x * 0.5, span_x * 0.5, tx)
			var p1 := 56.0 * exp(-pow((tx - 0.26) * 5.2, 2.0))
			var p2 := 72.0 * exp(-pow((tx - 0.48) * 6.0, 2.0))
			var p3 := 60.0 * exp(-pow((tx - 0.72) * 5.5, 2.0))
			var detail := 10.0 * sin(tx * 34.0 + tz * 3.0) + 5.0 * cos(tx * 71.0 - tz * 5.0)
			var h := maxf(0.0, (14.0 + p1 + p2 + p3 + detail) * ridge_env)
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)
			var col: Color
			if h < 22.0:
				col = c_forest
			elif h < 38.0:
				col = c_forest.lerp(c_rock, (h - 22.0) / 16.0)
			else:
				col = c_rock.lerp(c_snow, clampf((h - 38.0) / 22.0, 0.0, 1.0))
			cols[iz * (nx + 1) + ix] = col

	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix
			var i10 := i00 + 1
			var i01 := i00 + (nx + 1)
			var i11 := i01 + 1
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
			st.set_color(cols[i10]); st.add_vertex(pts[i10])
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i01]); st.add_vertex(pts[i01])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
	st.generate_normals()
	return st.commit()

func _make_headland_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 48
	var nz := 6
	var span_x := 820.0
	var span_z := 85.0
	var pts := PackedVector3Array()
	var cols := PackedColorArray()
	pts.resize((nx + 1) * (nz + 1))
	cols.resize((nx + 1) * (nz + 1))
	for iz in range(nz + 1):
		var tz := float(iz) / float(nz)
		var z := lerpf(0.0, -span_z, tz)
		var env := sin(tz * PI)
		for ix in range(nx + 1):
			var tx := float(ix) / float(nx)
			var x := lerpf(-span_x * 0.5, span_x * 0.5, tx)
			var bay_dip := 1.0 - 0.80 * exp(-pow((tx - 0.46) * 3.4, 2.0))
			var h := (15.0 + 8.0 * sin(tx * 18.0) + 4.0 * cos(tx * 33.0)) * env * bay_dip
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)
			cols[iz * (nx + 1) + ix] = Color(0.07, 0.16, 0.11).lerp(Color(0.13, 0.23, 0.16), clampf(h / 24.0, 0.0, 1.0))
	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix
			var i10 := i00 + 1
			var i01 := i00 + (nx + 1)
			var i11 := i01 + 1
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
			st.set_color(cols[i10]); st.add_vertex(pts[i10])
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i01]); st.add_vertex(pts[i01])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
	st.generate_normals()
	return st.commit()
