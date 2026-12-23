extends Node3D
## Tiny standalone preview for the Harbor End vehicle pack. Usage:
##   xvfb-run -a godot --path /workspace/vehicle-preview --rendering-driver vulkan --resolution 1600x900 -- --shot=day
##   shots: day | bus | night
const ORDER := ["bus_harbor_loop", "car_pnw_wagon", "car_compact_sedan", "car_harbor_pickup", "car_trade_van"]
const VARIANTS := {"bus_harbor_loop": 0, "car_pnw_wagon": 1, "car_compact_sedan": 2, "car_harbor_pickup": 0, "car_trade_van": 1}
var shot := "day"

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot = a.substr(7)
	_build()
	for i in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute("/workspace/college-hacker-game/art-work/vehicles/previews")
	var names := {"day": "vehicles_lineup_day", "bus": "bus_harbor_loop_closeup", "night": "vehicles_night_lights"}
	var p: String = "/workspace/college-hacker-game/art-work/vehicles/previews/%s.png" % names.get(shot, shot)
	img.save_png(p)
	print("SAVED ", p)
	get_tree().quit()

func _spawn(id: String, variant: int, pos: Vector3, yaw_deg: float, night: bool) -> Node3D:
	var ps: PackedScene = load("res://vehicles/prefabs/%s.tscn" % id)
	var n: Node3D = ps.instantiate()
	add_child(n)
	n.position = pos
	n.rotation.y = deg_to_rad(yaw_deg)
	if n.has_method("set_variant"):
		n.set_variant(variant)
	if n.has_method("set_night"):
		n.set_night(night)
	return n

func _build() -> void:
	var night := shot == "night"
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	if night:
		sm.sky_top_color = Color(0.02, 0.025, 0.05)
		sm.sky_horizon_color = Color(0.08, 0.08, 0.11)
		sm.ground_bottom_color = Color(0.02, 0.02, 0.025)
		sm.ground_horizon_color = Color(0.07, 0.07, 0.09)
	else:
		sm.sky_top_color = Color(0.36, 0.55, 0.80)
		sm.sky_horizon_color = Color(0.74, 0.80, 0.84)
		sm.ground_bottom_color = Color(0.25, 0.26, 0.25)
		sm.ground_horizon_color = Color(0.74, 0.80, 0.84)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.35 if night else 1.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.6 if night else 0.25
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.0
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	if night:
		# moon: yellow-to-white, never blue
		sun.light_color = Color(1.0, 0.96, 0.86)
		sun.light_energy = 0.18
		sun.rotation_degrees = Vector3(-40, 140, 0)
	else:
		sun.light_color = Color(1.0, 0.96, 0.90)
		sun.light_energy = 1.3
		sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(120, 120)
	ground.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.16, 0.16, 0.17) if night else Color(0.30, 0.30, 0.30)
	gm.roughness = 0.55 if night else 0.9
	ground.material_override = gm
	add_child(ground)
	if night:
		# a sodium street lamp pool + warm porch spill, per the night lighting rule
		var lamp := OmniLight3D.new()
		lamp.light_color = Color(1.0, 0.72, 0.36)
		lamp.light_energy = 6.0
		lamp.omni_range = 18.0
		lamp.position = Vector3(-2, 7, -6)
		lamp.shadow_enabled = true
		add_child(lamp)
		var porch := OmniLight3D.new()
		porch.light_color = Color(1.0, 0.80, 0.55)
		porch.light_energy = 2.5
		porch.omni_range = 12.0
		porch.position = Vector3(9, 3, 5)
		add_child(porch)
	var cam := Camera3D.new()
	cam.fov = 40
	add_child(cam)
	cam.current = true
	match shot:
		"bus":
			_spawn("bus_harbor_loop", 0, Vector3.ZERO, 0, false)
			cam.position = Vector3(8.2, 2.6, 6.2)
			cam.look_at(Vector3(0.6, 1.5, 0))
		"night":
			# fronts face the camera: bus faces +X so yaw -60 turns its nose toward +Z-ish
			var xs := [-8.6, -2.6, 1.6, 5.6, 10.0]
			for i in ORDER.size():
				var id: String = ORDER[i]
				var yaw := -55.0 if id == "bus_harbor_loop" else 35.0
				_spawn(id, VARIANTS[id], Vector3(xs[i], 0, 0), yaw, true)
			cam.fov = 46
			cam.position = Vector3(0.6, 4.0, 21.0)
			cam.look_at(Vector3(0.6, 1.1, 0))
		_:
			var xs := [-7.6, -1.6, 2.4, 6.3, 10.6]
			for i in ORDER.size():
				var id: String = ORDER[i]
				var yaw := -55.0 if id == "bus_harbor_loop" else -35.0
				_spawn(id, VARIANTS[id], Vector3(xs[i], 0, 0), yaw, false)
			cam.fov = 46
			cam.position = Vector3(1.6, 4.6, 21.5)
			cam.look_at(Vector3(1.6, 1.1, 0))
