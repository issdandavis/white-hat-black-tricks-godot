class_name SkateparkCoastalEnv
extends Node3D

## PNW Harbor End Coastal Skatepark environment & lighting kit (Graphy 2 Pass 2, Dec 17 2026)
## Integrated into Cafe Row Skatepark ("A Day at the Skatepark") without altering
## SkatePark's tested physics/collision geometry (rails_local, lips_local, bowl, ramps).

var time_ctrl: SkateparkTimeController
var sun_light: DirectionalLight3D
var moon_light: DirectionalLight3D
var world_env: WorldEnvironment
var sky_mat: ProceduralSkyMaterial
var water_mat: ShaderMaterial

var mat_concrete: StandardMaterial3D
var mat_concrete_scuffed: StandardMaterial3D
var mat_plywood: StandardMaterial3D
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
	_build_festoon_lights()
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

	mat_concrete_scuffed = StandardMaterial3D.new()
	mat_concrete_scuffed.albedo_texture = _load_tex("res://assets/skatepark/textures/concrete_scuffed_albedo.png")
	mat_concrete_scuffed.normal_enabled = true
	mat_concrete_scuffed.normal_texture = _load_tex("res://assets/skatepark/textures/concrete_scuffed_normal.png")
	mat_concrete_scuffed.normal_scale = 0.80
	mat_concrete_scuffed.roughness_texture = _load_tex("res://assets/skatepark/textures/concrete_scuffed_roughness.png")
	mat_concrete_scuffed.roughness = 1.0
	mat_concrete_scuffed.uv1_triplanar = true
	mat_concrete_scuffed.uv1_scale = Vector3(0.11, 0.11, 0.11)

	mat_plywood = StandardMaterial3D.new()
	mat_plywood.albedo_texture = _load_tex("res://assets/skatepark/textures/plywood_ramp_albedo.png")
	mat_plywood.normal_enabled = true
	mat_plywood.normal_texture = _load_tex("res://assets/skatepark/textures/plywood_ramp_normal.png")
	mat_plywood.normal_scale = 0.75
	mat_plywood.roughness_texture = _load_tex("res://assets/skatepark/textures/plywood_ramp_roughness.png")
	mat_plywood.roughness = 1.0
	mat_plywood.uv1_triplanar = true
	mat_plywood.uv1_scale = Vector3(0.28, 0.28, 0.28)
	mat_plywood.cull_mode = BaseMaterial3D.CULL_DISABLED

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

func _find_all_meshes_by_prefix(root: Node, prefix: String, out: Array[MeshInstance3D]) -> void:
	if root is MeshInstance3D and root.name.begins_with(prefix):
		out.append(root as MeshInstance3D)
	for c in root.get_children():
		_find_all_meshes_by_prefix(c, prefix, out)

func _build_props_and_lamps() -> void:
	var props := Node3D.new()
	props.name = "HarborEndProps"
	add_child(props)

	# 1. Fable-Style PNW Timber-Frame Harbor End Skate Shack & Coffee Window (SW living-town edge)
	var shack := _add_glb(props, "HarborSkateShack", "res://assets/skatepark/props/harbor_skate_shack.glb",
		Vector3(-26.6, 0.0, 10.2), Vector3(0.0, -78.0, 0.0), true)
	if shack != null:
		var win_meshes: Array[MeshInstance3D] = []
		_find_all_meshes_by_prefix(shack, "ShackWindowGlass", win_meshes)
		var win_mat := StandardMaterial3D.new()
		win_mat.albedo_color = Color(0.98, 0.80, 0.48)
		win_mat.roughness = 0.16
		win_mat.metallic = 0.08
		for wm in win_meshes:
			wm.material_override = win_mat
		time_ctrl.register_emissive_accent(win_mat, Color(1.0, 0.66, 0.22), 5.0)

		var lb := _find_mesh_by_prefix(shack, "ShackLanternBulb")
		var lb_mat := StandardMaterial3D.new()
		lb_mat.albedo_color = Color(1.0, 0.90, 0.72)
		lb_mat.roughness = 0.15
		if lb != null:
			lb.material_override = lb_mat
		var sl := OmniLight3D.new()
		sl.name = "ShackPorchLight"
		sl.position = Vector3(1.25, 2.35, -1.85)
		sl.light_color = Color(1.0, 0.70, 0.30)
		sl.omni_range = 13.5
		sl.omni_attenuation = 1.25
		sl.shadow_enabled = false
		shack.add_child(sl)
		time_ctrl.register_lamp(sl, 5.2, lb_mat, Color(1.0, 0.72, 0.32))

		var wl := OmniLight3D.new()
		wl.name = "ShackWindowSpill"
		wl.position = Vector3(-0.35, 1.85, -1.95)
		wl.light_color = Color(1.0, 0.66, 0.26)
		wl.omni_range = 11.5
		wl.omni_attenuation = 1.35
		wl.shadow_enabled = false
		shack.add_child(wl)
		time_ctrl.register_lamp(wl, 4.0, null, Color(1.0, 0.66, 0.26))

	# 2. Coastal Wave Bike Rack & PNW Cedar Park Trash Bins
	_add_glb(props, "BikeRackEntrance", "res://assets/skatepark/props/bike_rack_coastal.glb",
		Vector3(-19.5, 0.0, 15.8), Vector3(0.0, 12.0, 0.0), true)
	_add_glb(props, "TrashBinEntrance", "res://assets/skatepark/props/cedar_trash_bin.glb",
		Vector3(-14.6, 0.0, 15.3), Vector3(0.0, 18.0, 0.0), true)
	_add_glb(props, "TrashBinSeawall", "res://assets/skatepark/props/cedar_trash_bin.glb",
		Vector3(19.2, 0.0, -17.8), Vector3(0.0, -25.0, 0.0), true)

	# 3. Harbor End Welcome Sign & Community Flyer Kiosk (west of south entrance, clear of kicker)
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
		kl.light_color = Color(1.0, 0.76, 0.42)
		kl.omni_range = 10.5
		kl.omni_attenuation = 1.32
		kl.shadow_enabled = false
		kiosk.add_child(kl)
		time_ctrl.register_lamp(kl, 3.8, kb_mat, Color(1.0, 0.74, 0.38))

	# 4. PNW Cedar & Cast-Iron Skatepark Benches (perimeter clear of skatepark_check lines)
	for b in [
		["BenchEntrance", Vector3(-18.5, 0.0, 16.8), Vector3(0.0, 26.0, 0.0)],
		["BenchSeawallW", Vector3( -5.8, 0.0,-18.6), Vector3(0.0,  0.0, 0.0)],
		["BenchSeawallE", Vector3(  6.8, 0.0,-18.6), Vector3(0.0,  0.0, 0.0)],
	]:
		_add_glb(props, b[0], "res://assets/skatepark/props/park_bench_cedar.glb", b[1], b[2], true)

	# 5. Resting Skateboard leaning against the entrance cedar bench
	_add_glb(props, "RestingSkateboard", "res://assets/skatepark/props/harbor_skateboard.glb",
		Vector3(-17.75, 0.34, 17.30), Vector3(72.0, 26.0, 4.0), false)

	# 6. Mixed-Temperature Coastal Streetlamps (deeper 2650K warm amber-sodium & warm-white)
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
		var col := Color(1.0, 0.58, 0.22) if is_amber else Color(1.0, 0.88, 0.70)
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
		ol.omni_range = 21.0 if is_amber else 19.0
		ol.omni_attenuation = 1.28
		ol.shadow_enabled = ld[4]
		lamp.add_child(ol)
		time_ctrl.register_lamp(ol, 6.4 if is_amber else 5.2, bulb_mat, col)

func _build_festoon_lights() -> void:
	## Overhead catenary festoon string lights creating a warm 2700K dusk focal island
	## across the Skate Shack, SW Streetlamp, and Harbor End Sign Kiosk.
	var fest := Node3D.new()
	fest.name = "FestoonStringLights"
	add_child(fest)

	var mat_cord := StandardMaterial3D.new()
	mat_cord.albedo_color = Color(0.08, 0.08, 0.09)
	mat_cord.roughness = 0.75

	var mat_bulb := StandardMaterial3D.new()
	mat_bulb.albedo_color = Color(1.0, 0.86, 0.60)
	mat_bulb.roughness = 0.15
	time_ctrl.register_emissive_accent(mat_bulb, Color(1.0, 0.72, 0.30), 7.5)

	var spans := [
		[Vector3(-24.4, 3.10,  8.6), Vector3(-13.5, 3.05, 16.0), 0.55, 9],
		[Vector3(-24.4, 3.10, 11.8), Vector3(-21.6, 4.25, 15.4), 0.45, 7],
		[Vector3(-21.6, 4.25, 15.4), Vector3(-13.5, 3.05, 16.4), 0.65, 9],
	]

	var bulb_sphere := SphereMesh.new()
	bulb_sphere.radius = 0.055
	bulb_sphere.height = 0.11
	bulb_sphere.radial_segments = 8
	bulb_sphere.rings = 6

	for si in spans.size():
		var p0: Vector3 = spans[si][0]
		var p1: Vector3 = spans[si][1]
		var sag: float = spans[si][2]
		var n_bulbs: int = spans[si][3]

		var segs := 14
		var prev := p0
		for k in range(1, segs + 1):
			var t := float(k) / float(segs)
			var cur := p0.lerp(p1, t) - Vector3(0.0, sag * 4.0 * t * (1.0 - t), 0.0)
			var seg_len := prev.distance_to(cur)
			var cord_mi := MeshInstance3D.new()
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.012; cyl.bottom_radius = 0.012
			cyl.height = seg_len; cyl.radial_segments = 6
			cord_mi.mesh = cyl; cord_mi.material_override = mat_cord
			var mid := (prev + cur) * 0.5
			var up_dir := (cur - prev).normalized()
			var basis := Basis.looking_at(up_dir, Vector3.RIGHT if absf(up_dir.y) > 0.9 else Vector3.UP)
			cord_mi.transform = Transform3D(basis * Basis(Vector3.RIGHT, PI * 0.5), mid)
			fest.add_child(cord_mi)
			prev = cur

		for bi in range(1, n_bulbs + 1):
			var t := float(bi) / float(n_bulbs + 1)
			var bpos := p0.lerp(p1, t) - Vector3(0.0, sag * 4.0 * t * (1.0 - t) + 0.08, 0.0)
			var bmi := MeshInstance3D.new()
			bmi.name = "FestoonBulb_%d_%d" % [si, bi]
			bmi.mesh = bulb_sphere
			bmi.material_override = mat_bulb
			bmi.position = bpos
			fest.add_child(bmi)

		var mid_pool := p0.lerp(p1, 0.5) - Vector3(0.0, sag + 0.25, 0.0)
		var fl := OmniLight3D.new()
		fl.name = "FestoonPool_%d" % si
		fl.position = mid_pool
		fl.light_color = Color(1.0, 0.72, 0.34)
		fl.omni_range = 10.5
		fl.omni_attenuation = 1.35
		fl.shadow_enabled = false
		fest.add_child(fl)
		time_ctrl.register_lamp(fl, 3.2, null, Color(1.0, 0.72, 0.34))

func _build_seawall() -> void:
	var peri := Node3D.new()
	peri.name = "TimberSeawall"
	add_child(peri)
	# 4-strip coastal asphalt apron OUTSIDE the inner skatepark footprint (x in [-24, 24], z in [-20, 18.5])
	# so nothing ever slices through the sunken bowl cutaway (BOWL_CUTOUT_BOUNDS = Rect2(-17, -13, 14, 10)).
	var apron_strips := [
		["CoastalAsphaltApronW", Vector3(24.0, 0.4, 62.0), Vector3(-36.0, -0.26,  4.0)],
		["CoastalAsphaltApronE", Vector3(24.0, 0.4, 62.0), Vector3( 36.0, -0.26,  4.0)],
		["CoastalAsphaltApronN", Vector3(48.0, 0.4,  7.0), Vector3(  0.0, -0.26,-23.5)],
		["CoastalAsphaltApronS", Vector3(48.0, 0.4, 16.5), Vector3(  0.0, -0.26, 26.75)],
	]
	for st in apron_strips:
		var apron := MeshInstance3D.new()
		apron.name = str(st[0])
		var bm := BoxMesh.new()
		bm.size = st[1]
		apron.mesh = bm
		apron.material_override = mat_asphalt
		apron.position = st[2]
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
		var msh: Mesh = parts[p_idx].mesh
		for s_idx in msh.get_surface_count():
			var smat := msh.surface_get_material(s_idx) as BaseMaterial3D
			if smat != null:
				var rn := smat.resource_name.to_lower()
				if rn.contains("needle") or rn.contains("leav") or rn.contains("foliage") or rn.contains("fern") or rn.contains("blossom"):
					smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
					smat.alpha_scissor_threshold = 0.45
					smat.cull_mode = BaseMaterial3D.CULL_DISABLED
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "%s_Part%d" % [n, p_idx]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = msh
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

	var maple_xfs: Array[Transform3D] = []
	for ms in [
		[Vector3(-27.2, -0.05, 6.2), 0.92, 0.8],
		[Vector3( 27.6, -0.05, 5.4), 0.88, 2.3],
		[Vector3(-28.4, -0.05,-9.5), 0.95, 3.8],
		[Vector3( 28.2, -0.05,-9.2), 0.90, 5.1],
	]:
		var s_m: float = ms[1]
		maple_xfs.append(Transform3D(Basis(Vector3.UP, ms[2]).scaled(Vector3(s_m, s_m, s_m)), ms[0]))
	_instance_glb_multimesh(fol, "CoastalMaples", "res://assets/skatepark/foliage/coastal_maple.glb", maple_xfs)

	var fern_xfs: Array[Transform3D] = []
	var fern_spots := [
		Vector3(-15.0, 0.0, 17.2), Vector3(-11.8, 0.0, 17.4), Vector3(-20.2, 0.0, 16.8),
		Vector3(-23.6, 0.0, 17.8), Vector3(-23.6, 0.0, 11.0), Vector3(-23.6, 0.0,  2.5),
		Vector3(-23.6, 0.0, -7.5), Vector3(-23.6, 0.0,-16.5), Vector3( 23.6, 0.0, 17.2),
		Vector3( 23.6, 0.0, 10.5), Vector3( 23.6, 0.0, -6.5), Vector3( 23.6, 0.0,-16.0),
		Vector3(-22.8, 0.0,  6.5), Vector3(-22.8, 0.0, 12.2), Vector3(-18.2, 0.0, 18.0),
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

	# 26 distant harbor & ferry shoreline lights glowing across the Strait at Golden Hour & Dusk
	var h_mat := StandardMaterial3D.new()
	h_mat.albedo_color = Color(0.08, 0.11, 0.14)
	h_mat.roughness = 0.2
	time_ctrl.register_emissive_accent(h_mat, Color(1.0, 0.72, 0.34), 6.5)

	var rng := RandomNumberGenerator.new()
	rng.seed = 404
	var dot_mesh := SphereMesh.new()
	dot_mesh.radius = 0.55; dot_mesh.height = 1.1; dot_mesh.radial_segments = 6; dot_mesh.rings = 4
	for i in range(26):
		var lx := rng.randf_range(-240.0, 240.0)
		var lz := rng.randf_range(-196.0, -182.0)
		var ly := rng.randf_range(0.6, 4.2)
		var mi := MeshInstance3D.new()
		mi.name = "HarborShoreLight_%d" % i
		mi.mesh = dot_mesh
		mi.material_override = h_mat
		mi.position = Vector3(lx, ly, lz)
		bg.add_child(mi)

func _ridge2d(x: float, z: float) -> float:
	var n1 := 1.0 - absf(sin(x * 1.0 + z * 0.65) * cos(x * 0.42 - z * 0.85))
	var n2 := 1.0 - absf(sin(x * 2.3 - z * 1.45 + 1.1) * cos(x * 1.65 + z * 1.90))
	var n3 := 1.0 - absf(sin(x * 5.1 + z * 3.70 + 2.4))
	return pow(n1, 1.9) * 0.56 + pow(n2, 2.1) * 0.30 + pow(n3, 1.6) * 0.14

func _make_olympic_ridge_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 120
	var nz := 22
	var span_x := 1180.0
	var span_z := 240.0
	var pts := PackedVector3Array()
	pts.resize((nx + 1) * (nz + 1))

	for iz in range(nz + 1):
		var tz := float(iz) / float(nz)
		var z := lerpf(0.0, -span_z, tz)
		var ridge_env := pow(sin(tz * PI), 0.70)
		for ix in range(nx + 1):
			var tx := float(ix) / float(nx)
			var x := lerpf(-span_x * 0.5, span_x * 0.5, tx)
			var crag := _ridge2d(tx * 14.5, tz * 5.2)
			var s1 := 48.0 * exp(-pow((tx - 0.37) * 11.5, 2.0)) * (0.72 + 0.45 * _ridge2d(tx * 28.0, tz * 9.0))
			var s2 := 38.0 * exp(-pow((tx - 0.53) * 14.0, 2.0)) * (0.70 + 0.45 * _ridge2d(tx * 32.0, tz * 8.0))
			var s3 := 34.0 * exp(-pow((tx - 0.21) * 12.5, 2.0)) * (0.75 + 0.40 * _ridge2d(tx * 24.0, tz * 7.0))
			var s4 := 28.0 * exp(-pow((tx - 0.72) * 12.0, 2.0)) * (0.72 + 0.42 * _ridge2d(tx * 26.0, tz * 7.5))
			var h := (crag * 92.0 + s1 + s2 + s3 + s4) * ridge_env * (0.22 + 0.78 * sin(tx * PI))
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)

	var c_treeline := Color(0.07, 0.16, 0.11)
	var c_granite  := Color(0.22, 0.25, 0.30)
	var c_crag_dk  := Color(0.14, 0.17, 0.22)
	var c_snow     := Color(0.92, 0.94, 0.97)

	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix
			var i10 := i00 + 1
			var i01 := i00 + (nx + 1)
			var i11 := i01 + 1
			var tris := [
				[pts[i00], pts[i11], pts[i10]],
				[pts[i00], pts[i01], pts[i11]],
			]
			for t in tris:
				var v0: Vector3 = t[0]; var v1: Vector3 = t[1]; var v2: Vector3 = t[2]
				var nrm := (v1 - v0).cross(v2 - v0).normalized()
				var slope := 1.0 - clampf(nrm.y, 0.0, 1.0)
				for v in [v0, v1, v2]:
					var col: Color
					if v.y < 24.0:
						col = c_treeline.lerp(c_granite, clampf((v.y - 10.0) / 14.0, 0.0, 1.0))
					else:
						var rock_col := c_granite.lerp(c_crag_dk, clampf(slope * 1.4, 0.0, 1.0))
						var snow_t := clampf((v.y - 34.0) / 28.0 - slope * 0.65, 0.0, 1.0)
						col = rock_col.lerp(c_snow, snow_t)
					st.set_normal(nrm)
					st.set_color(col)
					st.add_vertex(v)
	return st.commit()

func _make_headland_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 56; var nz := 8
	var span_x := 840.0; var span_z := 90.0
	var pts := PackedVector3Array(); var cols := PackedColorArray()
	pts.resize((nx + 1) * (nz + 1)); cols.resize((nx + 1) * (nz + 1))
	for iz in range(nz + 1):
		var tz := float(iz) / float(nz)
		var z := lerpf(0.0, -span_z, tz)
		var env := sin(tz * PI)
		for ix in range(nx + 1):
			var tx := float(ix) / float(nx)
			var x := lerpf(-span_x * 0.5, span_x * 0.5, tx)
			var bay_dip := 1.0 - 0.80 * exp(-pow((tx - 0.46) * 3.4, 2.0))
			var h := (14.0 + 7.5 * sin(tx * 19.0) + 4.5 * cos(tx * 37.0)) * env * bay_dip
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)
			cols[iz * (nx + 1) + ix] = Color(0.06, 0.14, 0.10).lerp(Color(0.12, 0.22, 0.14), clampf(h / 24.0, 0.0, 1.0))
	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix; var i10 := i00 + 1
			var i01 := i00 + (nx + 1); var i11 := i01 + 1
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
			st.set_color(cols[i10]); st.add_vertex(pts[i10])
			st.set_color(cols[i00]); st.add_vertex(pts[i00])
			st.set_color(cols[i01]); st.add_vertex(pts[i01])
			st.set_color(cols[i11]); st.add_vertex(pts[i11])
	st.generate_normals()
	return st.commit()
