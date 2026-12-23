class_name DemoSceneBuilder
extends Node3D

## Playable 3-Zone Harbor End Showcase Scene:
##   Course 1 (X = -12): Flat Wet Asphalt Curved Walk
##   Course 2 (X =   0): Bumpy Cobblestone/Hillside Sloped Curved Walk
##   Course 3 (X = +13): Sweeping S-Curve Path-Bent Skating + Wooden Ramp + Concrete Ledge
## Controls: [1/2/3] Course | [M] Toggle ML Residual Overlay | [C] Cycle Camera

var controller: LocomotionSkateController
var courses: Array[Path3D] = []
var camera: Camera3D
var camera_mode: int = 0  # 0 = hero 3/4 chase, 1 = low side profile, 2 = elevated overview
var active_course_idx: int = 0
var hud_label: Label
var auto_step: bool = true

var _closeup_board: Node3D
var log_course: CurvedLogCourse
var log_ribbon: PathOverlayRibbon

func _ready() -> void:
	_setup_environment_and_lights()
	_build_three_zone_terrain()
	_build_harbor_end_framing()
	_build_courses_and_ribbons()
	_spawn_controller()
	_setup_camera_and_hud()
	switch_course(0, 4.5)

func _setup_environment_and_lights() -> void:
	var env := Environment.new()
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.08
	env.background_mode = Environment.BG_SKY

	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.24, 0.37, 0.56)
	sky_mat.sky_horizon_color = Color(0.68, 0.76, 0.84)
	sky_mat.ground_bottom_color = Color(0.14, 0.16, 0.19)
	sky_mat.ground_horizon_color = Color(0.46, 0.52, 0.58)
	sky_mat.sun_angle_max = 28.0
	sky_mat.sun_curve = 0.08
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.72
	env.glow_enabled = true
	env.glow_intensity = 0.65
	env.glow_bloom = 0.25
	env.glow_hdr_threshold = 1.05
	env.fog_enabled = true
	env.fog_light_color = Color(0.62, 0.71, 0.80)
	env.fog_density = 0.0045

	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	# Warm PNW sunbreak key light
	var sun := DirectionalLight3D.new()
	sun.name = "KeySun"
	sun.light_color = Color(1.0, 0.94, 0.85)
	sun.light_energy = 2.35
	sun.shadow_enabled = true
	sun.shadow_bias = 0.04
	sun.rotation_degrees = Vector3(-36.0, 32.0, 0.0)
	add_child(sun)

	# Cool sky fill rim light so dark jacket/beanie stay crisp & readable
	var fill := DirectionalLight3D.new()
	fill.name = "CoolFill"
	fill.light_color = Color(0.72, 0.86, 1.0)
	fill.light_energy = 0.75
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-22.0, -142.0, 0.0)
	add_child(fill)

## Analytical height function used by both terrain mesh generation & PathOverlayRibbon
func sample_world_height(x: float, z: float) -> float:
	# Zone 1: Flat Wet Asphalt Walk (x < -6.0)
	if x < -6.0:
		return 0.0
	# Zone 2: Bumpy Cobblestone & Hillside Walk (-6.0 <= x <= 6.5)
	elif x <= 6.5:
		var edge_blend: float = clampf(minf((x - (-6.0)) / 1.5, (6.5 - x) / 1.5), 0.0, 1.0)
		var h: float = 0.24 * sin(z * 0.62 + 0.3) + 0.14 * cos(z * 1.25 + x * 0.75) + 0.08 * sin(x * 1.45 - z * 0.95)
		# Gentle cross-camber + rolling ridges
		h += 0.09 * sin(z * 0.38) * (x * 0.22)
		return maxf(0.0, (h + 0.26) * edge_blend)
	# Zone 3: Path-Bent Skating Course (x > 6.5) — smooth bumps + wooden roller ramp
	else:
		var edge_blend: float = clampf((x - 6.5) / 1.5, 0.0, 1.0)
		# Low rolling bumps; the plain orange roller mound was replaced by the curved cedar-log
		# roller ramps + banked log wall (CurvedLogCourse) which carry their own trimesh collision.
		# Flat asphalt so the curved cedar-log roller entries sit proud of the ground.
		return 0.0 * edge_blend

func _build_three_zone_terrain() -> void:
	var asp_tex: Texture2D = load("res://assets/textures/wet_asphalt_albedo.png")
	var asp_nrm: Texture2D = load("res://assets/textures/wet_asphalt_normal.png")
	var cob_tex: Texture2D = load("res://assets/textures/bumpy_cobble_albedo.png")
	var cob_nrm: Texture2D = load("res://assets/textures/bumpy_cobble_normal.png")

	# 1. Course 1: Flat rain-slicked asphalt (X = -18..-6, Z = -16..16)
	var flat_mat := StandardMaterial3D.new()
	flat_mat.albedo_texture = asp_tex
	flat_mat.normal_enabled = true
	flat_mat.normal_texture = asp_nrm
	flat_mat.normal_scale = 0.65
	flat_mat.roughness = 0.26
	flat_mat.uv1_scale = Vector3(2.2, 2.2, 1.0)
	_add_heightfield_zone("Zone1_FlatAsphalt", -18.0, -6.0, -16.0, 16.0, 20, 48, flat_mat)

	# 2. Course 2: Bumpy cobblestone / mossy park ridge (X = -6..6.5, Z = -16..16)
	var bumpy_mat := StandardMaterial3D.new()
	bumpy_mat.albedo_texture = cob_tex
	bumpy_mat.normal_enabled = true
	bumpy_mat.normal_texture = cob_nrm
	bumpy_mat.normal_scale = 1.15
	bumpy_mat.roughness = 0.72
	bumpy_mat.uv1_scale = Vector3(2.6, 2.6, 1.0)
	_add_heightfield_zone("Zone2_BumpyTerrain", -6.0, 6.5, -16.0, 16.0, 36, 72, bumpy_mat)

	# 3. Course 3: Skatepark / wet street S-curve + ramp (X = 6.5..21.0, Z = -16..16)
	var skate_mat := StandardMaterial3D.new()
	skate_mat.albedo_texture = asp_tex
	skate_mat.normal_enabled = true
	skate_mat.normal_texture = asp_nrm
	skate_mat.normal_scale = 0.55
	skate_mat.albedo_color = Color(1.12, 1.14, 1.18)
	skate_mat.roughness = 0.30
	skate_mat.uv1_scale = Vector3(2.2, 2.2, 1.0)
	# extended so the banked-wall runout (to x~22.5, z~-18.5) stays on solid asphalt
	_add_heightfield_zone("Zone3_SkateTerrain", 6.5, 26.0, -22.0, 16.0, 46, 90, skate_mat)

	# Curved cedar-log roller ramps + banked curved-log wall with counter-push buttresses
	log_course = CurvedLogCourse.new()
	log_course.name = "CurvedLogCourse"
	add_child(log_course)
	log_course.build()

	# Concrete skate grind ledge with steel coping along right side of skate course
	var conc_mat := StandardMaterial3D.new()
	conc_mat.albedo_color = Color(0.58, 0.59, 0.60)
	conc_mat.roughness = 0.72
	var ledge := MeshInstance3D.new()
	var lb := BoxMesh.new()
	lb.size = Vector3(1.1, 0.55, 6.5)
	ledge.mesh = lb
	ledge.material_override = conc_mat
	ledge.position = Vector3(17.2, 0.38, 3.2)
	add_child(ledge)

	var rail_mat := StandardMaterial3D.new()
	rail_mat.albedo_color = Color(0.82, 0.85, 0.88)
	rail_mat.metallic = 0.9
	rail_mat.roughness = 0.25
	var coping := MeshInstance3D.new()
	var cb := CylinderMesh.new()
	cb.top_radius = 0.045
	cb.bottom_radius = 0.045
	cb.height = 6.55
	coping.mesh = cb
	coping.material_override = rail_mat
	coping.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	coping.position = Vector3(16.65, 0.66, 3.2)
	add_child(coping)

func _add_heightfield_zone(zname: String, x0: float, x1: float, z0: float, z1: float,
		nx: int, nz: int, mat: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

	var pts: Array = []
	for iz in range(nz + 1):
		var row: Array = []
		var tz: float = float(iz) / float(nz)
		var z: float = lerpf(z0, z1, tz)
		for ix in range(nx + 1):
			var tx: float = float(ix) / float(nx)
			var x: float = lerpf(x0, x1, tx)
			var y: float = sample_world_height(x, z)
			row.append(Vector3(x, y, z))
		pts.append(row)

	for iz in range(nz):
		for ix in range(nx):
			var a: Vector3 = pts[iz][ix]
			var b: Vector3 = pts[iz][ix + 1]
			var c: Vector3 = pts[iz + 1][ix + 1]
			var d: Vector3 = pts[iz + 1][ix]
			# Subtle vertex tinting on ridges & valleys for depth readability
			var ca := Color(0.85 + a.y * 0.45, 0.86 + a.y * 0.4, 0.88 + a.y * 0.35)
			var cb := Color(0.85 + b.y * 0.45, 0.86 + b.y * 0.4, 0.88 + b.y * 0.35)
			var cc := Color(0.85 + c.y * 0.45, 0.86 + c.y * 0.4, 0.88 + c.y * 0.35)
			var cd := Color(0.85 + d.y * 0.45, 0.86 + d.y * 0.4, 0.88 + d.y * 0.35)

			st.set_color(ca); st.set_uv(Vector2(a.x * 0.25, a.z * 0.25)); st.add_vertex(a)
			st.set_color(cb); st.set_uv(Vector2(b.x * 0.25, b.z * 0.25)); st.add_vertex(b)
			st.set_color(cc); st.set_uv(Vector2(c.x * 0.25, c.z * 0.25)); st.add_vertex(c)

			st.set_color(ca); st.set_uv(Vector2(a.x * 0.25, a.z * 0.25)); st.add_vertex(a)
			st.set_color(cc); st.set_uv(Vector2(c.x * 0.25, c.z * 0.25)); st.add_vertex(c)
			st.set_color(cd); st.set_uv(Vector2(d.x * 0.25, d.z * 0.25)); st.add_vertex(d)

	st.generate_normals()
	var mesh: ArrayMesh = st.commit()
	if mat is StandardMaterial3D:
		(mat as StandardMaterial3D).vertex_color_use_as_albedo = true

	var mi := MeshInstance3D.new()
	mi.name = zname
	mi.mesh = mesh
	mi.material_override = mat
	add_child(mi)

	# Real physics collider so TerrainFootIK raycasts hit the exact bumps & ramps
	var body := StaticBody3D.new()
	body.name = zname + "_Body"
	body.collision_layer = 1
	var col := CollisionShape3D.new()
	col.shape = mesh.create_trimesh_shape()
	body.add_child(col)
	add_child(body)

func _add_ramp_deck_visual(rname: String, x0: float, x1: float, z0: float, z1: float,
		nx: int, nz: int, mat: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pts: Array = []
	for iz in range(nz + 1):
		var row: Array = []
		var z: float = lerpf(z0, z1, float(iz) / float(nz))
		for ix in range(nx + 1):
			var x: float = lerpf(x0, x1, float(ix) / float(nx))
			var y: float = sample_world_height(x, z) + 0.014
			row.append(Vector3(x, y, z))
		pts.append(row)
	for iz in range(nz):
		for ix in range(nx):
			var a: Vector3 = pts[iz][ix]
			var b: Vector3 = pts[iz][ix + 1]
			var c: Vector3 = pts[iz + 1][ix + 1]
			var d: Vector3 = pts[iz + 1][ix]
			st.add_vertex(a); st.add_vertex(b); st.add_vertex(c)
			st.add_vertex(a); st.add_vertex(c); st.add_vertex(d)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = rname
	mi.mesh = st.commit()
	mi.material_override = mat
	add_child(mi)

func _build_harbor_end_framing() -> void:
	# Clean street curbs separating zones + Harbor End warm streetlamps + PNW evergreens
	var curb_mat := StandardMaterial3D.new()
	curb_mat.albedo_color = Color(0.46, 0.48, 0.50)
	curb_mat.roughness = 0.78

	for cx in [-6.0, 6.5]:
		var curb := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.32, 0.22, 31.0)
		curb.mesh = bm
		curb.material_override = curb_mat
		curb.position = Vector3(cx, 0.10, 0.0)
		add_child(curb)

	# Warm Harbor End streetlamps along the back & dividers
	var pole_mat := StandardMaterial3D.new()
	pole_mat.albedo_color = Color(0.14, 0.17, 0.19)
	pole_mat.metallic = 0.7
	pole_mat.roughness = 0.4
	var bulb_mat := StandardMaterial3D.new()
	bulb_mat.albedo_color = Color(1.0, 0.88, 0.65)
	bulb_mat.emission_enabled = true
	bulb_mat.emission = Color(1.0, 0.82, 0.52)
	bulb_mat.emission_energy_multiplier = 3.5

	for lp in [Vector3(-17.0, 0, -6), Vector3(-17.0, 0, 6), Vector3(-6.0, 0, -9),
			Vector3(6.5, 0, -9), Vector3(19.5, 0, -6), Vector3(19.5, 0, 6)]:
		var pole := MeshInstance3D.new()
		var pm := CylinderMesh.new()
		pm.top_radius = 0.07; pm.bottom_radius = 0.11; pm.height = 4.8
		pole.mesh = pm; pole.material_override = pole_mat
		pole.position = Vector3(lp.x, 2.4, lp.z)
		add_child(pole)

		var globe := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.22; sm.height = 0.44
		globe.mesh = sm; globe.material_override = bulb_mat
		globe.position = Vector3(lp.x, 4.9, lp.z)
		add_child(globe)

	# Distant PNW conifer silhouettes & Harbor End brick/timber facades along far Z = -18
	var trunk_mat := StandardMaterial3D.new()
	trunk_mat.albedo_color = Color(0.24, 0.17, 0.12)
	var pine_mat := StandardMaterial3D.new()
	pine_mat.albedo_color = Color(0.11, 0.23, 0.16)
	pine_mat.roughness = 0.85

	for i in range(14):
		var tx: float = -22.0 + float(i) * 3.5
		var tz: float = -18.5 - (float(i % 3) * 1.4)
		var trunk := MeshInstance3D.new()
		var tm := CylinderMesh.new()
		tm.top_radius = 0.14; tm.bottom_radius = 0.24; tm.height = 2.4
		trunk.mesh = tm; trunk.material_override = trunk_mat
		trunk.position = Vector3(tx, 1.2, tz)
		add_child(trunk)
		for tier in range(3):
			var cone := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.02
			cm.bottom_radius = 1.8 - float(tier) * 0.35
			cm.height = 2.8
			cone.mesh = cm; cone.material_override = pine_mat
			cone.position = Vector3(tx, 3.0 + float(tier) * 1.5, tz)
			add_child(cone)

func _build_courses_and_ribbons() -> void:
	# Course 1: Flat Wet Asphalt Curved Walk (X ~ -12)
	var p1 := _make_path("Path_FlatWalk", [
		Vector3(-12.8, 0, 12.5), Vector3(-11.0, 0, 6.0), Vector3(-13.2, 0, 0.0),
		Vector3(-10.8, 0, -6.5), Vector3(-12.5, 0, -12.5)
	])
	# Course 2: Bumpy Terrain Sloped Curved Walk (X ~ 0)
	var p2 := _make_path("Path_BumpyWalk", [
		Vector3(-0.8, 0, 12.5), Vector3(1.6, 0, 6.0), Vector3(-1.4, 0, 0.0),
		Vector3(1.5, 0, -6.5), Vector3(-0.5, 0, -12.5)
	])
	# Course 3: Sweeping S-Curve Skate Path over bumps & wooden roller ramp (X ~ +13)
	var p3 := _make_path("Path_Skate", [
		Vector3(11.8, 0, 13.0), Vector3(14.8, 0, 6.5), Vector3(12.2, 0, 1.0),
		Vector3(13.3, 0, -3.0), Vector3(15.2, 0, -8.5), Vector3(12.0, 0, -13.5)
	])
	p3.queue_free()
	# Course 3: counter-push tapered trajectory over the curved-log roller + along the banked log wall
	p3 = log_course.make_path3d()
	add_child(p3)
	courses = [p1, p2, p3]

	for i in range(courses.size()):
		var p: Path3D = courses[i]
		var rib := PathOverlayRibbon.new()
		rib.name = p.name + "_Ribbon"
		add_child(rib)
		if i == 2:
			rib.ribbon_width = 0.62
			rib.build_from_samples(log_course.path_pts, log_course.path_nrms)
			log_ribbon = rib
		else:
			rib.build_from_path(p, Callable(self, "sample_world_height"))

func _make_path(pname: String, pts: Array[Vector3]) -> Path3D:
	var p := Path3D.new()
	p.name = pname
	var c := Curve3D.new()
	c.bake_interval = 0.2
	for i in range(pts.size()):
		var pt: Vector3 = pts[i]
		pt.y = sample_world_height(pt.x, pt.z)
		var vin := Vector3.ZERO
		var vout := Vector3.ZERO
		if i > 0 and i < pts.size() - 1:
			var tan_v: Vector3 = (pts[i + 1] - pts[i - 1]) * 0.22
			tan_v.y = 0.0
			vin = -tan_v
			vout = tan_v
		c.add_point(pt, vin, vout)
	p.curve = c
	add_child(p)
	return p

func _spawn_controller() -> void:
	var hero_scn: PackedScene = load("res://assets/harbor_skater_hero.glb")
	var board_scn: PackedScene = load("res://assets/harbor_skateboard.glb")
	controller = LocomotionSkateController.new()
	controller.name = "HeroLocomotionController"
	add_child(controller)
	controller.setup(hero_scn, board_scn)

	# Extra display board for hero close-up portrait (hidden during courses)
	_closeup_board = Node3D.new()
	_closeup_board.name = "CloseupDisplayBoard"
	_closeup_board.add_child(board_scn.instantiate())
	_closeup_board.visible = false
	add_child(_closeup_board)

func _setup_camera_and_hud() -> void:
	camera = Camera3D.new()
	camera.name = "MainCamera"
	camera.fov = 44.0
	camera.near = 0.08
	camera.far = 200.0
	add_child(camera)
	camera.make_current()

	var cl := CanvasLayer.new()
	var panel := PanelContainer.new()
	panel.position = Vector2(18, 18)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.06, 0.09, 0.14, 0.78)
	sb.border_color = Color(0.20, 0.80, 1.0, 0.65)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(8)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	panel.add_theme_stylebox_override("panel", sb)

	hud_label = Label.new()
	hud_label.add_theme_color_override("font_color", Color(0.92, 0.96, 1.0))
	hud_label.add_theme_font_size_override("font_size", 15)
	panel.add_child(hud_label)
	cl.add_child(panel)
	add_child(cl)

func switch_course(idx: int, start_prog: float = 2.0) -> void:
	active_course_idx = clampi(idx, 0, courses.size() - 1)
	if _closeup_board != null:
		_closeup_board.visible = false
	controller.log_course = log_course
	controller.set_course(active_course_idx as LocomotionSkateController.CourseMode, courses[active_course_idx], start_prog)
	_update_camera_and_hud()

func set_closeup_portrait_mode() -> void:
	auto_step = false
	controller.set_course(LocomotionSkateController.CourseMode.FLAT_WALK, courses[0], 6.5)
	if controller.anim_player != null:
		controller.anim_player.stop()
	if controller.skeleton != null:
		controller.skeleton.reset_bone_poses()
	controller.global_position = Vector3(-12.2, 0.0, 1.0)
	controller.global_basis = Basis(Vector3.UP, deg_to_rad(18.0))
	if controller.board_root != null:
		controller.board_root.visible = false

	# Prop skateboard leaning stylishly right beside the hero showing graphic underside & wheels
	_closeup_board.visible = true
	_closeup_board.global_position = Vector3(-11.42, 0.36, 0.85)
	_closeup_board.global_basis = Basis.from_euler(Vector3(deg_to_rad(72.0), deg_to_rad(-28.0), deg_to_rad(16.0)))

	# Crisp 3/4 full-body + skateboard portrait camera
	camera.fov = 36.0
	camera.global_position = Vector3(-11.15, 1.12, -1.55)
	camera.look_at(Vector3(-11.95, 0.95, 0.95), Vector3.UP)
	if hud_label != null:
		hud_label.text = "HARBOR END HERO SKATER & BOARD\nUpgraded Rig (23 bones, PBR Fabrics, Concave Deck)"

func _physics_process(delta: float) -> void:
	if auto_step and controller != null:
		controller.step_simulation(delta)
		_update_camera_and_hud()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1:
				auto_step = true
				switch_course(0, 2.5)
			KEY_2:
				auto_step = true
				switch_course(1, 2.5)
			KEY_3:
				auto_step = true
				switch_course(2, 2.5)
			KEY_M:
				controller.set_ml_enabled(not controller.ml_enabled)
				_update_camera_and_hud()
			KEY_C:
				camera_mode = (camera_mode + 1) % 3
				_update_camera_and_hud()

func _update_camera_and_hud() -> void:
	if controller == null or camera == null:
		return
	var pos: Vector3 = controller.global_position
	var fwd: Vector3 = -controller.global_basis.z
	fwd.y = 0.0
	fwd = fwd.normalized() if fwd.length_squared() > 1e-6 else Vector3.FORWARD
	var right: Vector3 = fwd.cross(Vector3.UP).normalized()

	camera.fov = 44.0
	if camera_mode == 0:
		# Dynamic 3/4 front-side action angle showing hero, feet/board, and glowing cyan path ahead
		var cam_pos: Vector3 = pos + fwd * 3.2 + right * 2.4 + Vector3(0.0, 1.55, 0.0)
		cam_pos.y = maxf(cam_pos.y, sample_world_height(cam_pos.x, cam_pos.z) + 1.35)
		camera.global_position = cam_pos
		camera.look_at(pos + Vector3(0.0, 0.92, 0.0) - fwd * 0.25, Vector3.UP)
	elif camera_mode == 1:
		# Low side-angle emphasizing knee/foot terrain IK & bumps
		var cam_pos: Vector3 = pos + right * 3.2 + fwd * 0.9 + Vector3(0.0, 0.95, 0.0)
		camera.global_position = cam_pos
		camera.look_at(pos + Vector3(0.0, 0.72, 0.0), Vector3.UP)
	else:
		# Elevated 3/4 chase behind showing full glowing cyan ribbon & chevrons
		var cam_pos: Vector3 = pos - fwd * 4.2 + right * 2.4 + Vector3(0.0, 2.6, 0.0)
		camera.global_position = cam_pos
		camera.look_at(pos + fwd * 2.0 + Vector3(0.0, 0.8, 0.0), Vector3.UP)

	var names := ["1: Flat Asphalt Walk", "2: Bumpy Terrain Walk", "3: Curved-Log Path-Bent Skating"]
	var m: Dictionary = controller.last_metrics
	var ml_str: String = "ON (11->32->32->10 MLP)" if controller.ml_enabled else "OFF (Base Anim Only)"
	if hud_label != null:
		hud_label.text = "COURSE %s  |  ML OVERLAY: %s\nPath Err: %.3f m  |  Hdg Err: %.1f deg  |  Foot Ground Err: %.2f cm\n[1/2/3] Course   [M] Toggle ML   [C] Camera" % [
			names[active_course_idx],
			ml_str,
			float(m.get("lateral_err_m", 0.0)),
			float(m.get("heading_err_deg", 0.0)),
			float(m.get("foot_err_m", 0.0)) * 100.0,
		]
		if active_course_idx == 2:
			var zones := ["flat asphalt", "curved-log roller ramp", "banked curved-log wall"]
			var zi: int = clampi(int(round(float(m.get("log_zone", 0.0)))), 0, 2)
			hud_label.text += "\nCounter-Push Taper: %.0f%%  |  k raw %.3f -> tapered %.3f 1/m  |  Lean %.1f deg\nZone: %s  |  Counter-Push: %s" % [
				float(m.get("counter_push", 0.0)) * 100.0,
				float(m.get("k_raw", 0.0)),
				float(m.get("k_tapered", 0.0)),
				float(m.get("visual_lean_deg", 0.0)),
				zones[zi],
				"ON" if controller.ml_enabled else "OFF",
			]
