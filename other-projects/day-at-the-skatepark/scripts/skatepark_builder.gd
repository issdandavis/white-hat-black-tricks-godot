class_name SkateparkBuilder
extends Node3D

## Builds the complete PNW Harbor End "A Day at the Skatepark" coastal environment:
## - Cafe Row Skatepark bounds: HALF_X=24.0, Z_N=-20.0, Z_S=18.5, SPAWN=(0, 0.1, 15.5)
## - Clean 4-slab cutaway sunken concrete bowl (zero z-fighting) + glazed teal tile stripe
## - Weathered PBR concrete & Baltic-birch plywood ramps, funbox/hubba, manual pad, stairs
## - Integrated curved_log_ramp.glb & curved_log_wall.glb
## - Fable-style Harbor End Skate Shack & Coffee Window + overhead festoon string lights
## - Bike rack, cedar trash bins, sign kiosk, cedar benches, mixed amber-sodium & warm-white lamps
## - Sculpted PNW Douglas firs & blossom alders, craggy Olympic Mountain ridge + distant harbor lights
## - 4 rigged 23-bone Unreal-named Harbor End crowd NPCs (Codet mocap-bank compatible)

const HALF_X := 24.0
const Z_N := -20.0
const Z_S := 18.5
const SPAWN := Vector3(0.0, 0.1, 15.5)
const BOWL_CUTOUT_BOUNDS := Rect2(-17.0, -13.0, 14.0, 10.0)

var sun_light: DirectionalLight3D
var moon_light: DirectionalLight3D
var world_env: WorldEnvironment
var sky_mat: Material
var water_mat: ShaderMaterial

var _mat_concrete: Material
var _mat_forest_ground: StandardMaterial3D
var _mat_concrete_scuffed: StandardMaterial3D
var _mat_plywood_ramp: StandardMaterial3D
var _mat_asphalt: StandardMaterial3D
var _mat_cedar: StandardMaterial3D
var _mat_steel: StandardMaterial3D
var _mat_bowl_stripe: StandardMaterial3D
var _mat_curb: StandardMaterial3D

var rails_local: Array[Dictionary] = []
var lips_local: Array[Dictionary] = []

func build_park(time_ctrl: SkateparkTimeController) -> void:
	_init_materials()
	_build_environment_and_lights()
	_build_ground_and_bowl()
	_build_concrete_features()
	_build_curved_log_features()
	_build_props_and_lamps(time_ctrl)
	_build_festoon_lights(time_ctrl)
	_build_seawall_and_fence()
	_build_foliage()
	_build_crowd_npcs()
	_build_parked_vehicles()
	_build_water_and_olympics(time_ctrl)
	time_ctrl.setup(sun_light, moon_light, world_env, sky_mat, water_mat)

func _load_tex(path: String) -> Texture2D:
	return load(path) as Texture2D

func _make_cc0_pbr(slot: String, uv_scale: float, normal_scale := 0.90, roughness_mult := 1.0, metallic := 0.0, tint := Color.WHITE, ao_affect := 0.65) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var base := "res://assets/cc0/textures/%s/%s_" % [slot, slot]
	m.albedo_texture = _load_tex(base + "albedo.jpg")
	m.albedo_color = tint
	m.normal_enabled = true
	m.normal_texture = _load_tex(base + "normal_gl.png")
	m.normal_scale = normal_scale
	m.roughness_texture = _load_tex(base + "roughness.jpg")
	m.roughness = roughness_mult
	m.metallic = metallic
	var ao_t := _load_tex(base + "ao.jpg")
	if ao_t != null:
		m.ao_enabled = true
		m.ao_texture = ao_t
		m.ao_light_affect = ao_affect
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(uv_scale, uv_scale, uv_scale)
	return m

func _init_materials() -> void:
	# 1. Main skatepark concrete plaza: AAA world-space CC0 2K concrete PBR shader with damp rain puddles (SSR!), expansion joints & edge moss
	var c_shader := load("res://shaders/coastal_concrete_pbr.gdshader") as Shader
	if c_shader != null:
		var sm := ShaderMaterial.new()
		sm.shader = c_shader
		sm.set_shader_parameter("albedo_tex", _load_tex("res://assets/cc0/textures/concrete/concrete_albedo.jpg"))
		sm.set_shader_parameter("normal_tex", _load_tex("res://assets/cc0/textures/concrete/concrete_normal_gl.png"))
		sm.set_shader_parameter("roughness_tex", _load_tex("res://assets/cc0/textures/concrete/concrete_roughness.jpg"))
		sm.set_shader_parameter("ao_tex", _load_tex("res://assets/cc0/textures/concrete/concrete_ao.jpg"))
		sm.set_shader_parameter("uv_scale", 0.22)
		sm.set_shader_parameter("normal_strength", 0.92)
		sm.set_shader_parameter("puddle_coverage", 0.46)
		sm.set_shader_parameter("puddle_roughness", 0.032)
		sm.set_shader_parameter("concrete_tint", Color(0.95, 0.94, 0.91))
		_mat_concrete = sm
	else:
		_mat_concrete = _make_cc0_pbr("concrete", 0.20, 0.92, 0.92, 0.0, Color(0.95, 0.94, 0.91))

	# 2. Scuffed concrete (sunken bowl walls, stairs, ledges) — 2K CC0 concrete_floor_worn_001
	_mat_concrete_scuffed = _make_cc0_pbr("concrete", 0.26, 0.98, 0.88, 0.0, Color(0.90, 0.89, 0.86), 0.72)

	# 3. Weathered birch plywood ramps & funbox — 2K CC0 plywood
	_mat_plywood_ramp = _make_cc0_pbr("plywood", 0.32, 0.88, 0.92, 0.0, Color(0.93, 0.85, 0.73), 0.65)

	# 4. Worn coastal asphalt apron — 2K CC0 asphalt_02 (damp coastal sheen)
	_mat_asphalt = _make_cc0_pbr("asphalt", 0.14, 0.95, 0.80, 0.0, Color(0.86, 0.88, 0.90), 0.70)

	# 5. Aged PNW cedar planks (fences, benches, timber) — 2K CC0 brown_planks_03
	_mat_cedar = _make_cc0_pbr("cedar_planks", 0.42, 0.92, 0.94, 0.0, Color(0.96, 0.90, 0.84), 0.68)

	# 6. Galvanized weathered steel (bowl coping, grind rails, hardware) — 2K CC0 metal_plate
	_mat_steel = _make_cc0_pbr("metal_steel", 0.55, 0.80, 0.44, 0.92, Color(0.92, 0.95, 0.97), 0.55)

	# 7. Teal ceramic tile stripe inside sunken bowl
	_mat_bowl_stripe = StandardMaterial3D.new()
	_mat_bowl_stripe.albedo_color = Color(0.09, 0.43, 0.47)
	_mat_bowl_stripe.roughness = 0.18
	_mat_bowl_stripe.metallic = 0.12
	_mat_bowl_stripe.clearcoat_enabled = true
	_mat_bowl_stripe.clearcoat = 0.78

	# 8. Mossy coastal stone masonry curbs & bowl collar — 2K CC0 rustic_stone_wall_02
	_mat_curb = _make_cc0_pbr("mossy_stone", 0.34, 1.05, 0.90, 0.0, Color(0.92, 0.91, 0.88), 0.72)

	# 9. Pine-needle forest floor planting beds under Douglas firs — 2K CC0 forest_ground_04
	_mat_forest_ground = _make_cc0_pbr("forest_ground", 0.18, 1.0, 0.96, 0.0, Color(0.88, 0.90, 0.84), 0.75)

func _build_environment_and_lights() -> void:
	world_env = WorldEnvironment.new()
	world_env.name = "WorldEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var psky := PanoramaSkyMaterial.new()
	var init_hdr := load(SkateparkTimeController.HDRI_MORNING) as Texture2D
	if init_hdr != null:
		psky.panorama = init_hdr
		psky.filter = true
		sky.sky_material = psky
		sky_mat = psky
	else:
		var fallback := ProceduralSkyMaterial.new()
		sky.sky_material = fallback
		sky_mat = fallback
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_white = 6.0

	# AAA Forward+ GI & contact grounding: SSAO + SSIL + SSR + selective HDR Bloom
	env.ssao_enabled = true
	env.ssao_radius = 0.85
	env.ssao_intensity = 1.75
	env.ssao_power = 1.50
	env.ssao_detail = 0.60
	env.ssao_horizon = 0.06

	env.ssil_enabled = true
	env.ssil_radius = 4.5
	env.ssil_intensity = 0.88
	env.ssil_sharpness = 0.92

	env.ssr_enabled = true
	env.ssr_max_steps = 64
	env.ssr_fade_in = 0.15
	env.ssr_fade_out = 2.0
	env.ssr_depth_tolerance = 0.25

	env.glow_enabled = true
	env.glow_normalized = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.glow_hdr_threshold = 1.08
	env.glow_hdr_scale = 1.65
	world_env.environment = env
	add_child(world_env)

	sun_light = DirectionalLight3D.new()
	sun_light.name = "SunLight"
	sun_light.shadow_enabled = true
	sun_light.shadow_blur = 1.35
	sun_light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun_light.directional_shadow_blend_splits = true
	sun_light.directional_shadow_max_distance = 130.0
	add_child(sun_light)

	moon_light = DirectionalLight3D.new()
	moon_light.name = "MoonLight"
	moon_light.shadow_enabled = false
	moon_light.light_color = Color(1.0, 0.94, 0.80)
	moon_light.light_energy = 0.0
	moon_light.visible = false
	add_child(moon_light)

func _add_box_body(parent: Node, n: String, size: Vector3, pos: Vector3, mat: Material, rot_deg := Vector3.ZERO) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.name = n
	sb.position = pos
	sb.rotation_degrees = rot_deg
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	sb.add_child(mi)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	parent.add_child(sb)
	return sb

func _add_trimesh_body(parent: Node, n: String, mesh: Mesh, pos: Vector3, mat: Material, rot_y := 0.0) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.name = n
	sb.position = pos
	sb.rotation_degrees = Vector3(0.0, rot_y, 0.0)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	sb.add_child(mi)
	var cs := CollisionShape3D.new()
	cs.shape = mesh.create_trimesh_shape()
	sb.add_child(cs)
	parent.add_child(sb)
	return sb

func _build_ground_and_bowl() -> void:
	var g := Node3D.new()
	g.name = "GroundAndBowl"
	add_child(g)

	# Rain-damp coastal asphalt surround (outside skatepark bounds)
	_add_box_body(g, "AsphaltWest",  Vector3(26.0, 0.4, 72.0), Vector3(-37.0, -0.24, 14.0), _mat_asphalt)
	_add_box_body(g, "AsphaltEast",  Vector3(26.0, 0.4, 72.0), Vector3( 37.0, -0.24, 14.0), _mat_asphalt)
	_add_box_body(g, "AsphaltSouth", Vector3(48.0, 0.4, 32.0), Vector3(  0.0, -0.24, 34.5), _mat_asphalt)
	_add_box_body(g, "AsphaltNorthPromenade", Vector3(100.0, 0.4, 3.0), Vector3(0.0, -0.24, -21.5), _mat_asphalt)

	# Clean 4-slab cutaway plaza around the sunken bowl pit (BOWL_CUTOUT_BOUNDS: x in [-17, -3], z in [-13, -3])
	# Using 4 surrounding slabs guarantees ZERO z-fighting or deck clipping across the bowl opening!
	_add_box_body(g, "PlazaWest",      Vector3( 7.0, 0.4, 38.5), Vector3(-20.5, -0.2, -0.75), _mat_concrete)
	_add_box_body(g, "PlazaEast",      Vector3(27.0, 0.4, 38.5), Vector3( 10.5, -0.2, -0.75), _mat_concrete)
	_add_box_body(g, "PlazaNorthBowl", Vector3(14.0, 0.4,  7.0), Vector3(-10.0, -0.2,-16.50), _mat_concrete)
	_add_box_body(g, "PlazaSouthBowl", Vector3(14.0, 0.4, 21.5), Vector3(-10.0, -0.2,  7.75), _mat_concrete)

	# Raised coastal concrete border curb around plaza edges
	_add_box_body(g, "CurbWest",  Vector3(0.35, 0.14, 38.8), Vector3(-24.15, 0.05, -0.75), _mat_curb)
	_add_box_body(g, "CurbEast",  Vector3(0.35, 0.14, 38.8), Vector3( 24.15, 0.05, -0.75), _mat_curb)
	_add_box_body(g, "CurbNorth", Vector3(48.6, 0.14, 0.35), Vector3(  0.0,  0.05,-20.15), _mat_curb)

	# Sunken Concrete Skate Bowl: center (-10, -8), 14m x 10m, 1.8m deep, weathered scuffed concrete PBR
	var bowl_mesh := _make_bowl_mesh(14.0, 10.0, 1.8, 1.65, 28, 20)
	_add_trimesh_body(g, "SunkenBowl", bowl_mesh, Vector3(-10.0, 0.0, -8.0), _mat_concrete_scuffed)

	# Concrete coping collar border framing the cutaway deck lip cleanly
	for c_lip in [
		[Vector3(-17.16, 0.012, -8.0),  Vector3(0.32, 0.025, 10.64)],
		[Vector3( -2.84, 0.012, -8.0),  Vector3(0.32, 0.025, 10.64)],
		[Vector3(-10.0,  0.012,-13.16), Vector3(14.00, 0.025, 0.32)],
		[Vector3(-10.0,  0.012, -2.84), Vector3(14.00, 0.025, 0.32)],
	]:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new(); bm.size = c_lip[1]
		mi.mesh = bm; mi.material_override = _mat_curb
		mi.position = c_lip[0]
		g.add_child(mi)

	# Galvanized steel coping rim around bowl lip
	var coping_r := 0.052
	var rims := [
		[Vector3(-17.0, 0.025, -8.0), 10.08, 0.0],
		[Vector3( -3.0, 0.025, -8.0), 10.08, 0.0],
		[Vector3(-10.0, 0.025,-13.0), 14.08, PI * 0.5],
		[Vector3(-10.0, 0.025, -3.0), 14.08, PI * 0.5],
	]
	for i in rims.size():
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = coping_r; cm.bottom_radius = coping_r
		cm.height = rims[i][1]; cm.radial_segments = 14
		mi.mesh = cm; mi.material_override = _mat_steel
		mi.position = rims[i][0]
		mi.rotation = Vector3(PI * 0.5, rims[i][2], 0.0)
		g.add_child(mi)

	# Glazed coastal teal tile stripe inside bowl rim
	for s in [
		[Vector3(-16.92, -0.20, -8.0), Vector3(0.06, 0.18, 9.85)],
		[Vector3( -3.08, -0.20, -8.0), Vector3(0.06, 0.18, 9.85)],
		[Vector3(-10.0,  -0.20,-12.92), Vector3(13.85, 0.18, 0.06)],
		[Vector3(-10.0,  -0.20, -3.08), Vector3(13.85, 0.18, 0.06)],
	]:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new(); bm.size = s[1]
		mi.mesh = bm; mi.material_override = _mat_bowl_stripe
		mi.position = s[0]
		g.add_child(mi)

func _make_bowl_mesh(w: float, d: float, depth: float, trans_r: float, nx: int, nz: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hw := w * 0.5; var hd := d * 0.5
	var r := minf(trans_r, minf(hw - 0.5, hd - 0.5))
	var pts := PackedVector3Array()
	pts.resize((nx + 1) * (nz + 1))

	for iz in range(nz + 1):
		var z := lerpf(-hd, hd, float(iz) / float(nz))
		for ix in range(nx + 1):
			var x := lerpf(-hw, hw, float(ix) / float(nx))
			var dx := maxf(0.0, absf(x) - (hw - r))
			var dz := maxf(0.0, absf(z) - (hd - r))
			var dist := minf(sqrt(dx * dx + dz * dz), r)
			var u := dist / r
			var y := -depth + depth * (1.0 - sqrt(maxf(0.0, 1.0 - u * u)))
			pts[iz * (nx + 1) + ix] = Vector3(x, y, z)

	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix
			var i10 := i00 + 1
			var i01 := i00 + (nx + 1)
			var i11 := i01 + 1
			st.add_vertex(pts[i00]); st.add_vertex(pts[i10]); st.add_vertex(pts[i11])
			st.add_vertex(pts[i00]); st.add_vertex(pts[i11]); st.add_vertex(pts[i01])
	st.generate_normals()
	return st.commit()

func _make_prism_ramp(profile: Array[Vector2], width: float) -> ArrayMesh:
	var poly := PackedVector2Array()
	for p in profile:
		poly.append(p)
	poly.append(Vector2(profile[profile.size() - 1].x, -0.05))
	poly.append(Vector2(profile[0].x, -0.05))

	var area2 := 0.0
	var n := poly.size()
	for i in n:
		var a := poly[i]
		var b := poly[(i + 1) % n]
		area2 += (a.x * b.y - b.x * a.y)
	if area2 < 0.0:
		var rev := PackedVector2Array()
		for i in range(n - 1, -1, -1):
			rev.append(poly[i])
		poly = rev

	var tri := Geometry2D.triangulate_polygon(poly)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hw := width * 0.5
	for side in [-1.0, 1.0]:
		for i in range(0, tri.size(), 3):
			var a := tri[i]; var b := tri[i + 1]; var c := tri[i + 2]
			if side > 0.0:
				st.add_vertex(Vector3(hw * side, poly[a].y, poly[a].x))
				st.add_vertex(Vector3(hw * side, poly[b].y, poly[b].x))
				st.add_vertex(Vector3(hw * side, poly[c].y, poly[c].x))
			else:
				st.add_vertex(Vector3(hw * side, poly[a].y, poly[a].x))
				st.add_vertex(Vector3(hw * side, poly[c].y, poly[c].x))
				st.add_vertex(Vector3(hw * side, poly[b].y, poly[b].x))
	for i in n:
		var p0 := poly[i]
		var p1 := poly[(i + 1) % n]
		var v0 := Vector3(-hw, p0.y, p0.x)
		var v1 := Vector3( hw, p0.y, p0.x)
		var v2 := Vector3( hw, p1.y, p1.x)
		var v3 := Vector3(-hw, p1.y, p1.x)
		st.add_vertex(v0); st.add_vertex(v2); st.add_vertex(v1)
		st.add_vertex(v0); st.add_vertex(v3); st.add_vertex(v2)
	st.generate_normals()
	return st.commit()

func _build_concrete_features() -> void:
	var f := Node3D.new()
	f.name = "ConcreteFeatures"
	add_child(f)

	# 1. Center-North Baltic-Birch & Cedar-Framed Quarter-Pipe (width 6.8m, height 1.85m, facing +Z)
	var qp_prof: Array[Vector2] = []
	var r := 1.85
	var steps := 14
	for i in range(steps + 1):
		var a := lerpf(0.0, PI * 0.48, float(i) / float(steps))
		qp_prof.append(Vector2(2.4 - sin(a) * r, r * (1.0 - cos(a))))
	qp_prof.append(Vector2(-0.85, r))
	var qp_mesh := _make_prism_ramp(qp_prof, 6.8)
	_add_trimesh_body(f, "QuarterPipe", qp_mesh, Vector3(0.5, 0.0, -15.6), _mat_plywood_ramp)

	# Cedar timber side cheek trim framing the birch quarter-pipe
	for side_x in [-2.94, 3.94]:
		_add_box_body(f, "QPTrim_%s" % str(side_x), Vector3(0.10, 1.86, 1.45), Vector3(side_x, 0.93, -15.72), _mat_cedar)
	# Steel bottom transition toe-plate
	_add_box_body(f, "QPToePlate", Vector3(6.82, 0.015, 0.24), Vector3(0.5, 0.008, -13.20), _mat_steel)

	var qp_cop := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.052; cm.bottom_radius = 0.052; cm.height = 6.88
	qp_cop.mesh = cm; qp_cop.material_override = _mat_steel
	qp_cop.position = Vector3(0.5, 1.86, -15.6 + (2.4 - sin(PI * 0.48) * r))
	qp_cop.rotation = Vector3(0.0, 0.0, PI * 0.5)
	f.add_child(qp_cop)
	lips_local.append({"a": Vector3(-2.9, 1.86, -15.05), "b": Vector3(3.9, 1.86, -15.05), "down": Vector3(0, 0, 1)})

	for px in [-2.8, 0.5, 3.8]:
		_add_box_body(f, "QPRailPost_%s" % str(px), Vector3(0.06, 0.95, 0.06), Vector3(px, 2.32, -16.35), _mat_steel)
	_add_box_body(f, "QPRailTop", Vector3(6.8, 0.055, 0.055), Vector3(0.5, 2.78, -16.35), _mat_steel)

	# 2. Central Weathered Birch-Plywood Funbox & Concrete Hubba Ledge at (-4.8, 0, 6.2)
	var fb_prof: Array[Vector2] = [
		Vector2(-3.2, 0.0), Vector2(-1.4, 0.78), Vector2(1.4, 0.78), Vector2(3.2, 0.0),
	]
	_add_trimesh_body(f, "Funbox", _make_prism_ramp(fb_prof, 4.4), Vector3(-4.8, 0.0, 6.2), _mat_plywood_ramp)
	_add_box_body(f, "FunboxToeN", Vector3(4.42, 0.015, 0.22), Vector3(-4.8, 0.008, 3.00), _mat_steel)
	_add_box_body(f, "FunboxToeS", Vector3(4.42, 0.015, 0.22), Vector3(-4.8, 0.008, 9.40), _mat_steel)

	var hub_prof: Array[Vector2] = [
		Vector2(-3.2, 0.34), Vector2(-1.4, 1.12), Vector2(1.4, 1.12), Vector2(3.2, 0.34),
	]
	_add_trimesh_body(f, "FunboxHubba", _make_prism_ramp(hub_prof, 0.58), Vector3(-2.35, 0.0, 6.2), _mat_concrete_scuffed)
	_add_box_body(f, "HubbaCoping", Vector3(0.075, 0.05, 2.86), Vector3(-2.62, 1.13, 6.2), _mat_steel)

	# 3. Waxed Weathered Concrete Manual Pad & Steel Grind Ledge at (3.2, 0, 7.0)
	_add_box_body(f, "ManualPad", Vector3(2.8, 0.36, 4.8), Vector3(3.2, 0.18, 7.0), _mat_concrete_scuffed)
	_add_box_body(f, "ManualPadCopingL", Vector3(0.065, 0.05, 4.82), Vector3(1.81, 0.355, 7.0), _mat_steel)
	_add_box_body(f, "ManualPadCopingR", Vector3(0.065, 0.05, 4.82), Vector3(4.59, 0.355, 7.0), _mat_steel)

	# 4. Concrete Stair Set & Upper Deck at (16.5, 0, 6.8)
	_add_box_body(f, "StairUpperDeck", Vector3(4.4, 0.90, 2.4), Vector3(16.5, 0.45, 4.2), _mat_concrete_scuffed)
	for s in range(5):
		var h := 0.90 - float(s + 1) * 0.15
		var z_step := 5.4 + float(s) * 0.44 + 0.22
		_add_box_body(f, "StairStep_%d" % s, Vector3(4.4, h, 0.44), Vector3(16.5, h * 0.5, z_step), _mat_concrete_scuffed)
	var bank_prof: Array[Vector2] = [Vector2(-2.2, 0.0), Vector2(0.0, 0.90)]
	_add_trimesh_body(f, "StairBackBank", _make_prism_ramp(bank_prof, 4.4), Vector3(16.5, 0.0, 3.0), _mat_plywood_ramp)

func _add_glb_with_trimesh(parent: Node, n: String, path: String, pos: Vector3, rot_deg := Vector3.ZERO, add_collision := true) -> Node3D:
	var scene := load(path) as PackedScene
	if scene == null:
		return null
	var inst := scene.instantiate() as Node3D
	inst.name = n
	inst.position = pos
	inst.rotation_degrees = rot_deg
	parent.add_child(inst)
	if add_collision:
		_attach_trimesh_recursive(inst)
	return inst

func _attach_trimesh_recursive(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			cs.shape = mi.mesh.create_trimesh_shape()
			sb.add_child(cs)
			mi.add_child(sb)
	for c in node.get_children():
		_attach_trimesh_recursive(c)

func _build_curved_log_features() -> void:
	var logs := Node3D.new()
	logs.name = "CurvedLogFeatures"
	add_child(logs)

	_add_glb_with_trimesh(logs, "CurvedLogRamp", "res://assets/logs/curved_log_ramp.glb",
		Vector3(11.8, 0.0, -7.2), Vector3(0.0, 12.0, 0.0), true)

	_add_glb_with_trimesh(logs, "CurvedLogWall", "res://assets/logs/curved_log_wall.glb",
		Vector3(14.5, 0.0, -14.8), Vector3(0.0, -24.0, 0.0), true)

	var wedge_prof: Array[Vector2] = [Vector2(-1.1, 0.0), Vector2(0.0, 0.40)]
	_add_trimesh_body(logs, "LogRampEntryWedge", _make_prism_ramp(wedge_prof, 2.3),
		Vector3(11.0, 0.0, -2.5), _mat_cedar, 12.0)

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

func _build_props_and_lamps(time_ctrl: SkateparkTimeController) -> void:
	var props := Node3D.new()
	props.name = "ModularProps"
	add_child(props)

	# 1. Flat Grind Rails
	_add_glb_with_trimesh(props, "FlatRailMain", "res://assets/props/grind_rail_flat.glb",
		Vector3(8.5, 0.0, 8.8), Vector3(0.0, 0.0, 0.0), true)
	rails_local.append({"a": Vector3(8.5, 0.48, 6.5), "b": Vector3(8.5, 0.48, 11.1), "kind": "flat"})

	_add_glb_with_trimesh(props, "FlatRailEntrance", "res://assets/props/grind_rail_flat.glb",
		Vector3(-9.2, 0.0, 14.2), Vector3(0.0, 24.0, 0.0), true)
	rails_local.append({"a": Vector3(-10.1, 0.48, 12.1), "b": Vector3(-8.3, 0.48, 16.3), "kind": "flat"})

	# 2. Kinked Down-Rail aligned with Concrete Stair Set
	_add_glb_with_trimesh(props, "KinkedDownRail", "res://assets/props/grind_rail_kinked.glb",
		Vector3(16.5, 0.0, 6.5), Vector3(0.0, 0.0, 0.0), true)
	rails_local.append({"a": Vector3(16.5, 1.30, 4.3), "b": Vector3(16.5, 0.46, 8.8), "kind": "kinked"})

	# 3. Fable-Style PNW Timber-Frame Harbor End Skate Shack & Coffee Window (SW living-town edge)
	var shack := _add_glb_with_trimesh(props, "HarborSkateShack", "res://assets/props/harbor_skate_shack.glb",
		Vector3(-21.0, 0.0, 9.2), Vector3(0.0, -72.0, 0.0), true)
	if shack != null:
		# Warm 2700K emissive interior window panes (glow richly at Golden Hour & Dusk!)
		var win_meshes: Array[MeshInstance3D] = []
		_find_all_meshes_by_prefix(shack, "ShackWindowGlass", win_meshes)
		var win_mat := StandardMaterial3D.new()
		win_mat.albedo_color = Color(0.98, 0.80, 0.48)
		win_mat.roughness = 0.16
		win_mat.metallic = 0.08
		for wm in win_meshes:
			wm.material_override = win_mat
		time_ctrl.register_emissive_accent(win_mat, Color(1.0, 0.66, 0.22), 5.0)

		# Brass porch sconce lantern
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

		# Cozy warm window spill light onto the coffee counter & waiting skaters
		var wl := OmniLight3D.new()
		wl.name = "ShackWindowSpill"
		wl.position = Vector3(-0.35, 1.85, -1.95)
		wl.light_color = Color(1.0, 0.66, 0.26)
		wl.omni_range = 11.5
		wl.omni_attenuation = 1.35
		wl.shadow_enabled = false
		shack.add_child(wl)
		time_ctrl.register_lamp(wl, 4.0, null, Color(1.0, 0.66, 0.26))

	# 4. Coastal Wave Bike Rack & PNW Cedar Park Trash Bins
	_add_glb_with_trimesh(props, "BikeRackEntrance", "res://assets/props/bike_rack_coastal.glb",
		Vector3(-19.5, 0.0, 15.8), Vector3(0.0, 12.0, 0.0), true)
	_add_glb_with_trimesh(props, "TrashBinEntrance", "res://assets/props/cedar_trash_bin.glb",
		Vector3(-14.6, 0.0, 15.3), Vector3(0.0, 18.0, 0.0), true)
	_add_glb_with_trimesh(props, "TrashBinSeawall", "res://assets/props/cedar_trash_bin.glb",
		Vector3(19.2, 0.0, -17.8), Vector3(0.0, -25.0, 0.0), true)

	# 5. Harbor End Welcome Sign & Community Flyer Kiosk
	var kiosk := _add_glb_with_trimesh(props, "HarborEndSignKiosk", "res://assets/props/harbor_end_sign_kiosk.glb",
		Vector3(-12.8, 0.0, 14.4), Vector3(0.0, 28.0, 0.0), true)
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

	# 6. PNW Cedar & Cast-Iron Skatepark Benches
	for b in [
		["BenchEntrance", Vector3(-16.2, 0.0, 13.6), Vector3(0.0, 32.0, 0.0)],
		["BenchSeawallW", Vector3( -6.0, 0.0,-18.5), Vector3(0.0,  0.0, 0.0)],
		["BenchSeawallE", Vector3(  7.2, 0.0,-18.5), Vector3(0.0,  0.0, 0.0)],
		["BenchEastDeck", Vector3( 21.5, 0.0,  1.2), Vector3(0.0,-90.0, 0.0)],
	]:
		_add_glb_with_trimesh(props, b[0], "res://assets/props/park_bench_cedar.glb", b[1], b[2], true)

	# 7. Resting Skateboard leaning cleanly against the front of the entrance cedar bench
	_add_glb_with_trimesh(props, "RestingSkateboard", "res://assets/props/harbor_skateboard.glb",
		Vector3(-15.45, 0.34, 14.15), Vector3(72.0, 32.0, 4.0), false)

	# 8. Mixed-Temperature Coastal Streetlamps (rich 2650K warm amber-sodium & warm-white accents)
	var lamp_defs := [
		["Streetlamp_SW", Vector3(-21.2, 0.0,  15.2),  35.0, true,  true],
		["Streetlamp_SE", Vector3( 21.2, 0.0,  15.2), -35.0, false, false],
		["Streetlamp_W",  Vector3(-22.2, 0.0,  -2.5),  90.0, false, false],
		["Streetlamp_E",  Vector3( 22.6, 0.0,  -1.5), -90.0, true,  true],
		["Streetlamp_NW", Vector3(-13.5, 0.0, -19.2),   0.0, true,  false],
		["Streetlamp_NE", Vector3( 10.5, 0.0, -19.2),   0.0, false, false],
	]
	for ld in lamp_defs:
		var lamp := _add_glb_with_trimesh(props, ld[0], "res://assets/props/coastal_streetlamp.glb",
			ld[1], Vector3(0.0, ld[2], 0.0), true)
		if lamp == null:
			continue
		var is_amber: bool = ld[3]
		var col := Color(1.0, 0.58, 0.22) if is_amber else Color(1.0, 0.88, 0.70)
		var bulb_mesh := _find_mesh_by_prefix(lamp, "LampBulb")
		var bulb_mat := StandardMaterial3D.new()
		bulb_mat.albedo_color = col; bulb_mat.roughness = 0.15
		if bulb_mesh != null:
			bulb_mesh.material_override = bulb_mat
		var ol := OmniLight3D.new()
		ol.name = "LampOmni"
		ol.position = Vector3(0.0, 4.78, 0.96)
		ol.light_color = col
		ol.omni_range = 21.0 if is_amber else 19.0
		ol.omni_attenuation = 1.26
		ol.shadow_enabled = ld[4]
		lamp.add_child(ol)
		time_ctrl.register_lamp(ol, 6.4 if is_amber else 5.2, bulb_mat, col)

func _build_festoon_lights(time_ctrl: SkateparkTimeController) -> void:
	## Overhead catenary festoon string lights creating a cozy Fable-style warm dusk focal island
	## across the Skate Shack, Entrance Bench, and Harbor End Sign Kiosk.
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

	# Three cozy catenary spans draping over the SW skate-shack / kiosk hangout corner
	var spans := [
		[Vector3(-19.5, 3.05,  7.5), Vector3(-13.4, 3.05, 13.8), 0.55, 9],
		[Vector3(-19.5, 3.05, 10.9), Vector3(-20.8, 4.25, 15.0), 0.45, 7],
		[Vector3(-20.8, 4.25, 15.0), Vector3(-12.6, 3.05, 14.6), 0.65, 9],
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

		# Build catenary cable segments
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

		# Hang warm 2700K Edison bulbs along the catenary
		for bi in range(1, n_bulbs + 1):
			var t := float(bi) / float(n_bulbs + 1)
			var bpos := p0.lerp(p1, t) - Vector3(0.0, sag * 4.0 * t * (1.0 - t) + 0.08, 0.0)
			var bmi := MeshInstance3D.new()
			bmi.name = "FestoonBulb_%d_%d" % [si, bi]
			bmi.mesh = bulb_sphere
			bmi.material_override = mat_bulb
			bmi.position = bpos
			fest.add_child(bmi)

		# Soft warm OmniLight pool at midpoint of each festoon span
		var mid_pool := p0.lerp(p1, 0.5) - Vector3(0.0, sag + 0.25, 0.0)
		var fl := OmniLight3D.new()
		fl.name = "FestoonPool_%d" % si
		fl.position = mid_pool
		fl.light_color = Color(1.0, 0.72, 0.34)
		fl.omni_range = 10.5
		fl.omni_attenuation = 1.35
		fl.shadow_enabled = false
		fest.add_child(fl)
		time_ctrl.register_lamp(fl, 2.8, null, Color(1.0, 0.72, 0.34))

func _build_seawall_and_fence() -> void:
	var peri := Node3D.new()
	peri.name = "SeawallAndFence"
	add_child(peri)

	for i in range(-10, 11):
		_add_glb_with_trimesh(peri, "Seawall_%d" % i, "res://assets/props/timber_seawall_section.glb",
			Vector3(float(i) * 4.0, -0.04, -22.5), Vector3.ZERO, true)

	for z_p in range(-18, 20, 4):
		_add_box_body(peri, "FencePostW_%d" % z_p, Vector3(0.14, 1.05, 0.14), Vector3(-24.4, 0.50, float(z_p)), _mat_cedar)
		_add_box_body(peri, "FencePostE_%d" % z_p, Vector3(0.14, 1.05, 0.14), Vector3( 24.4, 0.50, float(z_p)), _mat_cedar)
	_add_box_body(peri, "FenceRailWTop", Vector3(0.08, 0.10, 38.0), Vector3(-24.4, 0.88, -0.5), _mat_cedar)
	_add_box_body(peri, "FenceRailWMid", Vector3(0.08, 0.08, 38.0), Vector3(-24.4, 0.48, -0.5), _mat_cedar)
	_add_box_body(peri, "FenceRailETop", Vector3(0.08, 0.10, 38.0), Vector3( 24.4, 0.88, -0.5), _mat_cedar)
	_add_box_body(peri, "FenceRailEMid", Vector3(0.08, 0.08, 38.0), Vector3( 24.4, 0.48, -0.5), _mat_cedar)

	_add_box_body(peri, "FenceRailSLTop", Vector3(19.0, 0.10, 0.08), Vector3(-14.9, 0.88, 18.6), _mat_cedar)
	_add_box_body(peri, "FenceRailSLMid", Vector3(19.0, 0.08, 0.08), Vector3(-14.9, 0.48, 18.6), _mat_cedar)
	_add_box_body(peri, "FenceRailSRTop", Vector3(19.0, 0.10, 0.08), Vector3( 14.9, 0.88, 18.6), _mat_cedar)
	_add_box_body(peri, "FenceRailSRMid", Vector3(19.0, 0.08, 0.08), Vector3( 14.9, 0.48, 18.6), _mat_cedar)
	for x_p in [-24, -20, -16, -12, -8, -5, 5, 8, 12, 16, 20, 24]:
		_add_box_body(peri, "FencePostS_%d" % x_p, Vector3(0.14, 1.05, 0.14), Vector3(float(x_p), 0.50, 18.6), _mat_cedar)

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

func _tune_foliage_materials(mesh: Mesh) -> void:
	if mesh == null:
		return
	for si in range(mesh.get_surface_count()):
		var mat := mesh.surface_get_material(si)
		if mat is StandardMaterial3D:
			var sm := mat as StandardMaterial3D
			var rn := sm.resource_name.to_lower()
			if "needle" in rn or "leaves" in rn or "leaf" in rn or "blossom" in rn or "foliage" in rn or "fern" in rn:
				sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				sm.alpha_scissor_threshold = 0.45
				sm.cull_mode = BaseMaterial3D.CULL_DISABLED
				sm.backlight_enabled = true
				if "blossom" in rn:
					sm.backlight = Color(0.42, 0.30, 0.34)
				else:
					sm.backlight = Color(0.24, 0.34, 0.18)

func _instance_glb_multimesh(parent: Node, n: String, glb_path: String, transforms: Array[Transform3D]) -> void:
	var scene := load(glb_path) as PackedScene
	if scene == null or transforms.is_empty():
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
		_tune_foliage_materials(parts[p_idx].mesh)
		mm.mesh = parts[p_idx].mesh
		mm.instance_count = transforms.size()
		var local_xf: Transform3D = parts[p_idx].xf
		for i in transforms.size():
			mm.set_instance_transform(i, transforms[i] * local_xf)
		mmi.multimesh = mm
		holder.add_child(mmi)

func _build_foliage() -> void:
	var fol := Node3D.new()
	fol.name = "PNWCoastalFoliage"
	add_child(fol)

	# Pine-needle forest floor planting verges under the west & east Douglas fir groves (2K CC0 forest_ground_04)
	_add_box_body(fol, "ForestVergeWest", Vector3(18.0, 0.12, 48.0), Vector3(-34.2, -0.04, 4.0), _mat_forest_ground)
	_add_box_body(fol, "ForestVergeEast", Vector3(18.0, 0.12, 48.0), Vector3( 34.2, -0.04, 4.0), _mat_forest_ground)
	_add_box_body(fol, "ForestVergeSouthW", Vector3(16.0, 0.12, 12.0), Vector3(-16.0, -0.04, 25.0), _mat_forest_ground)
	_add_box_body(fol, "ForestVergeSouthE", Vector3(16.0, 0.12, 12.0), Vector3( 16.0, -0.04, 25.0), _mat_forest_ground)

	var rng := RandomNumberGenerator.new()
	rng.seed = 1998

	var fir_xfs: Array[Transform3D] = []
	var fir_spots := [
		Vector3(-29.0, -0.02,-18.0), Vector3(-33.5, -0.02,-11.5), Vector3(-28.5, -0.02, -4.0),
		Vector3(-34.0, -0.02,  3.5), Vector3(-29.5, -0.02, 11.5), Vector3(-35.5, -0.02, 19.0),
		Vector3(-26.0, -0.02, 24.0), Vector3(-38.0, -0.02,-16.0), Vector3(-40.0, -0.02, -5.0),
		Vector3( 29.0, -0.02,-18.5), Vector3( 34.0, -0.02,-12.0), Vector3( 29.5, -0.02, -3.5),
		Vector3( 35.0, -0.02,  4.5), Vector3( 30.0, -0.02, 12.0), Vector3( 36.0, -0.02, 19.5),
		Vector3( 27.0, -0.02, 24.5), Vector3( 38.5, -0.02,-15.5), Vector3( 41.0, -0.02, -4.0),
		Vector3( 33.0, -0.02, -7.5), Vector3( 38.0, -0.02,  9.0), Vector3(-37.0, -0.02,  9.5),
		Vector3(-19.0, -0.02, 27.5), Vector3( 19.0, -0.02, 27.5), Vector3(-10.0, -0.02, 31.0),
		Vector3( 11.0, -0.02, 31.5), Vector3(-32.0, -0.02, 28.0), Vector3( 32.0, -0.02, 28.0),
	]
	for p in fir_spots:
		var s := rng.randf_range(0.82, 1.38)
		var b := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s * rng.randf_range(0.92, 1.24), s))
		fir_xfs.append(Transform3D(b, p))
	_instance_glb_multimesh(fol, "DouglasFirs", "res://assets/foliage/douglas_fir.glb", fir_xfs)

	var blossom_xfs: Array[Transform3D] = []
	for bs in [
		[Vector3(-23.2, -0.02, 18.2), 1.05, 0.4],
		[Vector3( 22.8, -0.02, 17.6), 0.96, 1.9],
		[Vector3(-25.8, -0.02,-17.5), 1.12, 3.1],
		[Vector3( 25.8, -0.02,-16.8), 1.08, 4.5],
	]:
		var s: float = bs[1]
		blossom_xfs.append(Transform3D(Basis(Vector3.UP, bs[2]).scaled(Vector3(s, s, s)), bs[0]))
	_instance_glb_multimesh(fol, "BlossomAlders", "res://assets/foliage/blossom_alder.glb", blossom_xfs)

	var maple_xfs: Array[Transform3D] = []
	for mp in [
		[Vector3(-27.8, -0.02,  2.5), 1.04, 0.8],
		[Vector3( 28.2, -0.02,  7.5), 0.98, 2.5],
		[Vector3(-26.5, -0.02, 23.5), 1.08, 4.1],
		[Vector3( 26.5, -0.02, 24.0), 1.02, 1.3],
	]:
		var ms: float = mp[1]
		maple_xfs.append(Transform3D(Basis(Vector3.UP, mp[2]).scaled(Vector3(ms, ms, ms)), mp[0]))
	_instance_glb_multimesh(fol, "CoastalMaples", "res://assets/foliage/coastal_maple.glb", maple_xfs)

	# CC0 Poly Haven photogrammetry coastal sword-ferns (fern_02_1k.gltf) tucked tightly against Shack, kiosk footings & seawall verges
	var fern_xfs: Array[Transform3D] = []
	var fern_spots := [
		Vector3(-13.9, 0.01, 14.9), Vector3(-11.6, 0.01, 13.8), Vector3(-19.5, 0.01,  6.5),
		Vector3(-20.4, 0.01,  7.2), Vector3(-19.3, 0.01, 11.7), Vector3(-22.2, 0.01, 12.6),
		Vector3(-23.8, 0.01, 17.5), Vector3(-23.9, 0.01,  3.2), Vector3(-23.9, 0.01, -8.0),
		Vector3(-23.8, 0.01,-16.8), Vector3( 23.8, 0.01, 17.0), Vector3( 23.9, 0.01,  8.5),
		Vector3( 23.9, 0.01, -6.5), Vector3( 23.8, 0.01,-16.5), Vector3(-18.0, 0.01,-19.8),
		Vector3(  4.0, 0.01,-19.8), Vector3( 15.5, 0.01,-19.8),
	]
	for p in fern_spots:
		var s := rng.randf_range(0.95, 1.48)
		fern_xfs.append(Transform3D(Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3(s, s * 1.15, s)), p))
	_instance_glb_multimesh(fol, "CC0CoastalFerns", "res://assets/cc0/models/coastal_fern/fern_02_1k.gltf", fern_xfs)

	# CC0 Poly Haven photogrammetry lichen coastal boulders (boulder_01_1k.gltf) — perimeter & seawall framing
	var boulder_xfs: Array[Transform3D] = []
	for bd in [
		[Vector3(-25.4, -0.02, -19.2), 1.35, 0.6],
		[Vector3( 25.6, -0.02, -18.8), 1.45, 2.3],
		[Vector3(-25.8, -0.02,  14.8), 1.18, 4.1],
	]:
		var s: float = bd[1]
		boulder_xfs.append(Transform3D(Basis(Vector3.UP, bd[2]).scaled(Vector3(s, s * 0.85, s)), bd[0]))
	_instance_glb_multimesh(fol, "CC0CoastalBoulders", "res://assets/cc0/models/coastal_boulder/boulder_01_1k.gltf", boulder_xfs)

	# CC0 Poly Haven photogrammetry mossy rock clusters (rock_moss_set_02_1k.gltf)
	var moss_rock_xfs: Array[Transform3D] = []
	for mr in [
		[Vector3(-25.1, 0.06,  6.2), 0.74, 0.5],
		[Vector3( 25.2, 0.06, -4.5), 0.78, 4.4],
	]:
		var s: float = mr[1]
		moss_rock_xfs.append(Transform3D(Basis(Vector3.UP, mr[2]).scaled(Vector3(s, s * 0.78, s)), mr[0]))
	_instance_glb_multimesh(fol, "CC0MossyRocks", "res://assets/cc0/models/moss_rocks/rock_moss_set_02_1k.gltf", moss_rock_xfs)

	# CC0 Poly Haven weathered wooden barrels & crates tucked cleanly beside the Harbor End Skate Shack & kiosk
	# (All skateable lanes, ramps, bowl & SPAWN=(0,0.1,15.5) remain 100% unobstructed!)
	var barrel_xfs: Array[Transform3D] = [
		Transform3D(Basis(Vector3.UP, 0.45).scaled(Vector3(0.95, 0.95, 0.95)), Vector3(-19.1, 0.0,  6.9)),
		Transform3D(Basis(Vector3.UP, 2.10).scaled(Vector3(0.92, 0.92, 0.92)), Vector3(-19.4, 0.0, 12.1)),
	]
	_instance_glb_multimesh(fol, "CC0ShackBarrels", "res://assets/cc0/models/wooden_barrel/wine_barrel_01_1k.gltf", barrel_xfs)

	var crate_xfs: Array[Transform3D] = [
		Transform3D(Basis(Vector3.UP, -0.35).scaled(Vector3(1.10, 1.10, 1.10)), Vector3(-18.6, 0.0, 11.4)),
		Transform3D(Basis(Vector3.UP,  0.22).scaled(Vector3(1.02, 1.02, 1.02)), Vector3(-18.65, 0.38, 11.42)),
		Transform3D(Basis(Vector3.UP,  0.55).scaled(Vector3(1.05, 1.05, 1.05)), Vector3(-13.8, 0.0, 14.9)),
	]
	_instance_glb_multimesh(fol, "CC0ShackCrates", "res://assets/cc0/models/wooden_crate/wooden_crate_01_1k.gltf", crate_xfs)

func _find_anim_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for c in node.get_children():
		var ap := _find_anim_player(c)
		if ap != null:
			return ap
	return null

func _build_crowd_npcs() -> void:
	## 4 stylized PBR Harbor End crowd NPCs (exact 23-bone Unreal-named rig, Codet mocap-compatible)
	var crowd := Node3D.new()
	crowd.name = "HarborEndCrowdNPCs"
	add_child(crowd)

	var npc_defs := [
		["NpcSkaterFlannel",       "res://assets/npcs/npc_skater_flannel.glb",       Vector3(-14.6, 0.0, 13.8),  -38.0],
		["NpcSkaterHoodie",        "res://assets/npcs/npc_skater_hoodie.glb",        Vector3(-18.2, 0.0, 10.2),   95.0],
		["NpcSpectatorRainjacket", "res://assets/npcs/npc_spectator_rainjacket.glb", Vector3(-11.4, 0.0, 13.2),  -22.0],
		["NpcSpectatorBeanie",     "res://assets/npcs/npc_spectator_beanie.glb",     Vector3( -6.4, 0.0,-16.8),  165.0],
	]
	for nd in npc_defs:
		var inst := _add_glb_with_trimesh(crowd, nd[0], nd[1], nd[2], Vector3(0.0, nd[3], 0.0), false)
		if inst == null:
			continue
		var ap := _find_anim_player(inst)
		if ap != null:
			var anims := ap.get_animation_list()
			if anims.size() > 0:
				var anim := ap.get_animation(anims[0])
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
				ap.play(anims[0])


func _build_parked_vehicles() -> void:
	## Realistic everyday PNW coastal cars parked neatly along the South asphalt street edge
	var veh := Node3D.new()
	veh.name = "ParkedCoastalVehicles"
	add_child(veh)

	var car_defs := [
		["CompactSedanBlack",   "res://assets/vehicles/car_compact_sedan_black.glb",  Vector3(-7.8, -0.04, 21.8),  86.0],
		["CoastalPickupTan",    "res://assets/vehicles/truck_coastal_pickup_tan.glb", Vector3( 8.2, -0.04, 22.0), -94.0],
		["SportCoupeSilver",    "res://assets/vehicles/car_sport_coupe_silver.glb",   Vector3(17.5, -0.04, 21.7),  88.0],
	]
	for cd in car_defs:
		_add_glb_with_trimesh(veh, cd[0], cd[1], cd[2], Vector3(0.0, cd[3], 0.0), true)

func _build_water_and_olympics(time_ctrl: SkateparkTimeController) -> void:
	var bg := Node3D.new()
	bg.name = "StraitAndOlympicsBackdrop"
	add_child(bg)

	var water_mi := MeshInstance3D.new()
	water_mi.name = "HarborStraitWater"
	var pm := PlaneMesh.new()
	pm.size = Vector2(1400.0, 900.0)
	pm.subdivide_width = 4; pm.subdivide_depth = 4
	water_mi.mesh = pm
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
	mtn_mat.roughness = 0.88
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

	# Subtle distant harbor & ferry shoreline lights glowing across the Strait at dusk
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
	## Smooth-shaded, craggy snow-capped Olympic Mountain Range (Mount Olympus / Hurricane Ridge)
	## with indexed smooth normals (zero low-poly faceting), alpine snowcaps & deep conifer treeline.
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 160
	var nz := 28
	var span_x := 1180.0
	var span_z := 240.0
	var pts := PackedVector3Array()
	pts.resize((nx + 1) * (nz + 1))

	for iz in range(nz + 1):
		var tz := float(iz) / float(nz)
		var z := lerpf(0.0, -span_z, tz)
		var ridge_env := pow(sin(tz * PI), 0.68)
		for ix in range(nx + 1):
			var tx := float(ix) / float(nx)
			var x := lerpf(-span_x * 0.5, span_x * 0.5, tx)
			var crag := _ridge2d(tx * 14.5, tz * 5.2)
			var s1 := 52.0 * exp(-pow((tx - 0.37) * 11.5, 2.0)) * (0.72 + 0.45 * _ridge2d(tx * 28.0, tz * 9.0))
			var s2 := 42.0 * exp(-pow((tx - 0.53) * 14.0, 2.0)) * (0.70 + 0.45 * _ridge2d(tx * 32.0, tz * 8.0))
			var s3 := 38.0 * exp(-pow((tx - 0.21) * 12.5, 2.0)) * (0.75 + 0.40 * _ridge2d(tx * 24.0, tz * 7.0))
			var s4 := 30.0 * exp(-pow((tx - 0.72) * 12.0, 2.0)) * (0.72 + 0.42 * _ridge2d(tx * 26.0, tz * 7.5))
			var h := (crag * 92.0 + s1 + s2 + s3 + s4) * ridge_env * (0.22 + 0.78 * sin(tx * PI))
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)

	var c_treeline := Color(0.045, 0.11, 0.085)
	var c_granite  := Color(0.18, 0.22, 0.28)
	var c_snow     := Color(0.94, 0.96, 0.99)

	for iz in range(nz + 1):
		for ix in range(nx + 1):
			var idx := iz * (nx + 1) + ix
			var v := pts[idx]
			# Estimate local slope from neighbors for snow-in-crevices shading
			var ix0 := maxi(ix - 1, 0); var ix1 := mini(ix + 1, nx)
			var iz0 := maxi(iz - 1, 0); var iz1 := mini(iz + 1, nz)
			var dx := pts[iz * (nx + 1) + ix1] - pts[iz * (nx + 1) + ix0]
			var dz := pts[iz1 * (nx + 1) + ix] - pts[iz0 * (nx + 1) + ix]
			var nrm := dz.cross(dx).normalized()
			var slope := 1.0 - clampf(absf(nrm.y), 0.0, 1.0)
			var col: Color
			if v.y < 22.0:
				col = c_treeline.lerp(c_granite, clampf((v.y - 8.0) / 14.0, 0.0, 1.0))
			else:
				var snow_t := clampf((v.y - 52.0) / 34.0 - slope * 0.68, 0.0, 1.0)
				col = c_granite.lerp(c_snow, snow_t)
			st.set_color(col)
			st.add_vertex(v)

	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix
			var i10 := i00 + 1
			var i01 := i00 + (nx + 1)
			var i11 := i01 + 1
			st.add_index(i00); st.add_index(i11); st.add_index(i10)
			st.add_index(i00); st.add_index(i01); st.add_index(i11)
	st.generate_normals()
	return st.commit()

func _make_headland_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 64; var nz := 10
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
			var h := (14.5 + 7.5 * sin(tx * 19.0) + 4.5 * cos(tx * 37.0)) * env * bay_dip
			pts[iz * (nx + 1) + ix] = Vector3(x, h, z)
			# Rich dark PNW coastal evergreen conifer ridge
			cols[iz * (nx + 1) + ix] = Color(0.032, 0.082, 0.055).lerp(Color(0.068, 0.135, 0.082), clampf(h / 24.0, 0.0, 1.0))
	for iz in range(nz + 1):
		for ix in range(nx + 1):
			var idx := iz * (nx + 1) + ix
			st.set_color(cols[idx]); st.add_vertex(pts[idx])
	for iz in range(nz):
		for ix in range(nx):
			var i00 := iz * (nx + 1) + ix; var i10 := i00 + 1
			var i01 := i00 + (nx + 1); var i11 := i01 + 1
			st.add_index(i00); st.add_index(i11); st.add_index(i10)
			st.add_index(i00); st.add_index(i01); st.add_index(i11)
	st.generate_normals()
	return st.commit()
