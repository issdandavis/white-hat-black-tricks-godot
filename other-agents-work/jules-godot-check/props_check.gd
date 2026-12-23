extends SceneTree
# Graphy 2 prop check (scratch Godot project, not godot_slice). SET env = cafe|dorm|... : loads every res://props/<SET>/*.glb,
# prints measured size in mm vs the json written by Blender, takes one 3/4 shot per prop into res://props_shots/<SET>/.
var cam: Camera3D
var items := []
var idx := 0
var frames := 0
var cur: Node3D
var S := "cafe"
var world: Node3D
func _mesh_aabb(n: Node, xf: Transform3D) -> AABB:
	var out := AABB(); var first := true
	for c in _all(n, "MeshInstance3D"):
		var t: Transform3D = (n as Node3D).global_transform.affine_inverse() * (c as Node3D).global_transform
		var a: AABB = t * (c as MeshInstance3D).get_aabb()
		if first: out = a; first = false
		else: out = out.merge(a)
	return out
func _all(n: Node, cls: String) -> Array:
	var o := []
	if n.is_class(cls): o.append(n)
	for c in n.get_children(): o += _all(c, cls)
	return o
func _initialize() -> void:
	if OS.get_environment("SET") != "": S = OS.get_environment("SET")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://props_shots/" + S))
	var d := DirAccess.open("res://props/" + S)
	for f in d.get_files():
		if f.ends_with(".glb"): items.append(f.get_basename())
	items.sort()
	world = Node3D.new(); get_root().add_child(world)
	cam = Camera3D.new(); world.add_child(cam); cam.current = true; cam.fov = 28
	var sun := DirectionalLight3D.new(); world.add_child(sun); sun.rotation_degrees = Vector3(-38, 32, 0); sun.light_color = Color(1, 0.9, 0.78); sun.light_energy = 1.3; sun.shadow_enabled = true
	var fill := OmniLight3D.new(); world.add_child(fill); fill.position = Vector3(-1.2, 1.4, 1.4); fill.light_color = Color(0.65, 0.75, 1.0); fill.light_energy = 0.8; fill.omni_range = 6
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; world.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.17, 0.18, 0.21)
	var sky := Sky.new(); var psm := ProceduralSkyMaterial.new(); psm.sky_top_color = Color(0.45, 0.55, 0.72); psm.sky_horizon_color = Color(0.85, 0.8, 0.74); psm.ground_horizon_color = Color(0.5, 0.46, 0.42); psm.ground_bottom_color = Color(0.2, 0.19, 0.2); sky.sky_material = psm; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.9; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(4, 4); fl.mesh = pm; world.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.30, 0.30, 0.32); fm.roughness = 0.9; fl.material_override = fm
	_load(0)
func _load(i: int) -> void:
	if cur: cur.queue_free()
	cur = (load("res://props/%s/%s.glb" % [S, items[i]]) as PackedScene).instantiate(); world.add_child(cur)
	await process_frame
	var a := _mesh_aabb(cur, Transform3D.IDENTITY)
	var mm := a.size * 1000.0
	var js := FileAccess.get_file_as_string("res://props/%s/%s.json" % [S, items[i]])
	var info = JSON.parse_string(js)
	var exp = info["size_mm_xyz_blender"]
	# glTF axes: x=x, y(up)=blender z, z=-blender y
	print("SIZE ", items[i], " godot_mm=(%.1f, %.1f, %.1f)" % [mm.x, mm.y, mm.z], " expected_blender_xyz=", exp, " tris=", info["tris"], " bottom_y_mm=%.2f" % (a.position.y * 1000.0))
	var c := a.get_center(); var r := a.size.length() * 0.5
	cam.position = c + Vector3(0.62, 0.62, 0.9).normalized() * (r / sin(deg_to_rad(cam.fov * 0.5)) * (float(OS.get_environment("ZOOM")) if OS.get_environment("ZOOM") != "" else 0.75))
	cam.look_at(c)
func _process(_d: float) -> bool:
	frames += 1
	if frames % 8 == 7:
		get_root().get_texture().get_image().save_png("res://props_shots/%s/%s.png" % [S, items[idx]])
		print("SHOT ", items[idx])
		idx += 1
		if idx >= items.size(): return true
		_load(idx)
	return false
