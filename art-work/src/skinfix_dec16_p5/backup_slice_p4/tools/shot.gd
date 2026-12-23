extends SceneTree
## Graphy 2 skin/mesh audit (Dec 11). Renders one lead through the game's own HeroModel (materials, face rig)
## in a small studio lit with ArtDirection moods; several shots per run.
## env: CHAR, OUTDIR, SHOTS="mood:shot:anim:t:yaw,..."  mood golden|night|day, shot face|mid|back|bend|eyes
var C := "jules"
var hm: Node3D
var cam: Camera3D
var env: Environment
var sm: ProceduralSkyMaterial
var sun: DirectionalLight3D
var sodium: SpotLight3D
var porch: OmniLight3D
## Pass 2 night-lighting proposal (Issac Dec 11: lamps yellow by bulb, moon yellow-white, no cinematic blue)
const NIGHT_P2 := {"moon": Color(1.0, 0.93, 0.82), "moon_e": 0.14, "ambient": Color(0.33, 0.33, 0.37), "amb_e": 0.55, "sat": 1.0,
	"hps": Color("#FFA552"), "led": Color("#FFDDB4"), "porch": Color("#FFB86E")}
var shots: PackedStringArray
var i := 0
var f := 0
var ready_done := false

func _e(k: String, d: String) -> String:
	var v := OS.get_environment(k)
	return v if v != "" else d

func _initialize() -> void:
	C = _e("CHAR", "jules")
	shots = _e("SHOTS", "golden:face:idle_relaxed:0.5:0,golden:mid:idle_relaxed:0.5:0,night:face:idle_relaxed:0.5:0,night:mid:idle_relaxed:0.5:0").split(",")
	var root := Node3D.new()
	get_root().add_child(root)
	var we := WorldEnvironment.new()
	env = Environment.new()
	we.environment = env
	root.add_child(we)
	var sky := Sky.new()
	sm = ProceduralSkyMaterial.new()
	sky.sky_material = sm
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_agx_white = 8.0
	env.tonemap_agx_contrast = 1.15
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 1.8
	env.ssao_power = 1.4
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.adjustment_enabled = true
	sun = DirectionalLight3D.new()
	root.add_child(sun)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 20.0
	sodium = SpotLight3D.new()
	root.add_child(sodium)
	sodium.light_color = Color("#FF9A3C")
	sodium.light_energy = 9.0
	sodium.spot_range = 12.0
	sodium.spot_angle = 55.0
	sodium.shadow_enabled = true
	get_root().positional_shadow_atlas_size = 4096
	sodium.position = Vector3(1.6, 4.6, 1.8)
	sodium.look_at_from_position(sodium.position, Vector3(0, 0.8, 0))
	porch = OmniLight3D.new()
	root.add_child(porch)
	porch.light_color = NIGHT_P2["porch"]
	porch.light_energy = 0.0
	porch.omni_range = 7.0
	porch.shadow_enabled = true
	porch.position = Vector3(-1.4, 2.3, 1.2)
	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30, 30)
	floor_mi.mesh = pm
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.32, 0.31, 0.3)
	fm.roughness = 0.9
	floor_mi.material_override = fm
	root.add_child(floor_mi)
	var wall := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(16, 6, 0.3)
	wall.mesh = bm
	var wm := StandardMaterial3D.new()
	wm.albedo_color = Color(0.36, 0.33, 0.3)
	wm.roughness = 0.85
	wall.material_override = wm
	wall.position = Vector3(0, 3, -6.0)
	root.add_child(wall)
	hm = HeroModel.new()
	hm.set("hero", C)
	root.add_child(hm)
	hm.call("build")
	cam = Camera3D.new()
	root.add_child(cam)
	cam.current = true
	var face = hm.get("face")
	if face:
		face.set_process(false)
	for h in _e("HIDE", "").split(",", false):     # diagnostics: hide meshes whose name contains h
		for n in hm.find_children("*" + h + "*", "MeshInstance3D", true, false):
			n.visible = false

func _setup(spec: String) -> void:
	var p := spec.split(":")
	var mood_name := p[0]
	var p2 := mood_name in ["nhps", "nled", "nmoon", "nporch"]
	var md: Dictionary = ArtDirection.mood(19.4 if mood_name == "golden" else (0.0 if (mood_name == "night" or p2) else 13.0))
	sm.sky_top_color = md["top"]
	sm.sky_horizon_color = md["horizon"]
	sm.ground_horizon_color = md["horizon"]
	sm.ground_bottom_color = (md["top"] as Color).darkened(0.5)
	env.ambient_light_color = md["ambient"]
	env.ambient_light_energy = maxf(md["amb_e"], 0.5)
	env.tonemap_exposure = 1.05 * float(md["exposure"])
	env.adjustment_saturation = md["sat"]
	sun.light_color = md["sun"]
	sun.light_energy = md["sun_e"]
	sodium.light_energy = 9.0 if mood_name in ["night", "nhps", "nled"] else 0.0   # keep the light registered; toggling visibility was flaky on llvmpipe
	sodium.light_color = Color("#FF9A3C") if mood_name == "night" else (NIGHT_P2["led"] if mood_name == "nled" else NIGHT_P2["hps"])
	porch.light_energy = 2.2 if mood_name == "nporch" else 0.0
	if p2:
		sun.light_color = NIGHT_P2["moon"]
		sun.light_energy = NIGHT_P2["moon_e"] * (3.5 if mood_name == "nmoon" else 1.0)
		env.ambient_light_color = NIGHT_P2["ambient"]
		env.ambient_light_energy = NIGHT_P2["amb_e"]
		env.adjustment_saturation = NIGHT_P2["sat"]
	if mood_name == "golden":
		sun.rotation_degrees = Vector3(-13, 35, 0)
	elif mood_name == "nmoon":
		sun.rotation_degrees = Vector3(-35, 40, 0)   # moon-only check: moon in front-side so the face tone is judged, not a silhouette
	elif mood_name == "night" or p2:
		sun.rotation_degrees = Vector3(-25, -140, 0)
	else:
		sun.rotation_degrees = Vector3(-50, 30, 0)
	var ap: AnimationPlayer = hm.get("_ap")
	var anim := "%s_%s" % [C, p[2]]
	if not ap.has_animation(anim):
		anim = "%s_idle_relaxed" % C if ap.has_animation("%s_idle_relaxed" % C) else "%s_idle" % C
	ap.play(anim, 0.0)
	ap.seek(float(p[3]), true)
	ap.advance(0.0)
	hm.rotation.y = deg_to_rad(float(p[4]))
	# pass 4: optional 6th field = face shapes, e.g. "fx_smile=1;blink_L=1" (all others reset to 0)
	var fc = hm.get("face")
	if fc:
		for sn in fc.shape_names():
			fc.set_shape(sn, 0.0)
		if p.size() > 5:
			for kv in p[5].split(";", false):
				var q := kv.split("=")
				fc.set_shape(q[0], float(q[1]))
	var skel: Skeleton3D = hm.get("_skel")
	var head := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("head")).origin
	head.y += 0.07
	match p[1]:
		"face":
			cam.fov = 18.0
			cam.look_at_from_position(head + Vector3(0.42, 0.02, 1.35), head)
		"hair":
			cam.fov = 16.0
			cam.look_at_from_position(head + Vector3(0.95, 0.25, -0.9), head + Vector3(0, 0.04, -0.02))
		"eyes":
			cam.fov = 7.0
			cam.look_at_from_position(head + Vector3(0.1, 0.02, 1.35), head + Vector3(0, 0.02, 0))
		"eyes2":   # pass 3: both eyes + brows, framed on the eye line
			cam.fov = 8.5
			cam.look_at_from_position(head + Vector3(0.12, -0.03, 1.1), head + Vector3(0, -0.03, 0))
		"q34":   # pass 4: stronger 3/4 head view
			cam.fov = 12.0
			cam.look_at_from_position(head + Vector3(0.0, -0.01, 1.35), head + Vector3(0, -0.035, 0))   # idle_relaxed turns the head ~45 deg, so this reads 3/4
		"front":   # pass 4: straight-on head view (idle_relaxed head faces ~+X+Z)
			cam.fov = 12.0
			cam.look_at_from_position(head + Vector3(0.95, 0.0, 0.95), head + Vector3(0, -0.03, 0))
		"face3":   # pass 3: dialogue close-up, 3/4 view
			cam.fov = 13.0
			cam.look_at_from_position(head + Vector3(0.55, -0.01, 1.25), head + Vector3(0, -0.035, 0))
		"mid":
			cam.fov = 40.0
			cam.look_at_from_position(Vector3(1.4, 1.55, 2.9), Vector3(0, 1.0, 0))
		"back":
			cam.fov = 60.0
			cam.look_at_from_position(Vector3(0.6, 2.6, -3.9), Vector3(0, 1.2, 0.8))
		"gnew", "gold":
			# the in-game follow camera: Dec 11 v2 (3.8 m arm, pivot 1.38 m, pitch -0.12, fov 58) vs the old
			# on-foot walk camera (4.2 m, 1.55 m, pitch -0.35, fov 60). Jules faces +Z, camera behind.
			var Lh: Array = [3.8, 1.38, -0.12, 58.0] if p[1] == "gnew" else [4.2, 1.55, -0.35, 60.0]
			var pivot := Vector3(0, Lh[1], 0)
			var back := Vector3(0, sin(-Lh[2]), -cos(Lh[2])) * float(Lh[0])
			cam.fov = Lh[3]
			cam.look_at_from_position(pivot + back, pivot + Vector3(0, 0, 0.6))
		"bend":
			cam.fov = 30.0
			cam.look_at_from_position(Vector3(2.4, 1.3, 2.2), Vector3(0, 1.05, 0))

func _process(_d: float) -> bool:
	f += 1
	if i >= shots.size():
		return true
	if f == 3:
		_setup(shots[i])
	if f == (40 if i == 0 else 12):   # first shot: let positional lights/shadow atlas settle (llvmpipe)
		var p := shots[i].split(":")
		var ex := ("_" + p[5].replace("=", "").replace(";", "_").replace(".", "")) if p.size() > 5 else ""
		var out := _e("OUTDIR", "/tmp") + "/%s_%s_%s_%s%s%s.png" % [C, p[0], p[1], p[2], ex, _e("TAG", "")]
		get_root().get_texture().get_image().save_png(out)
		print("SHOT_OK ", out)
		i += 1
		f = 0
	return false
