extends SceneTree
# Scale check: all cafe props on a 0.95 m counter next to Mara (1.66 m). Scratch Godot project only.
var cam: Camera3D
var frames := 0
var shots := []
var si := 0
var mara: Node3D
func _g(n: String) -> Node3D: return (load("res://props/cafe/%s.glb" % n) as PackedScene).instantiate()
func _put(r: Node3D, n: String, p: Vector3, yaw := 0.0) -> Node3D:
	var o := _g(n); r.add_child(o); o.position = p; o.rotation_degrees.y = yaw; return o
func _initialize() -> void:
	var r := Node3D.new(); get_root().add_child(r)
	var H := 0.95
	var top := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(2.0, 0.04, 0.62); top.mesh = bm; r.add_child(top); top.position = Vector3(0, H - 0.02, 0)
	var tm := StandardMaterial3D.new(); tm.albedo_color = Color(0.42, 0.30, 0.20); tm.roughness = 0.5; top.material_override = tm
	var body := MeshInstance3D.new(); var bb := BoxMesh.new(); bb.size = Vector3(2.0, H - 0.04, 0.56); body.mesh = bb; r.add_child(body); body.position = Vector3(0, (H - 0.04) / 2, 0.02)
	var bmm := StandardMaterial3D.new(); bmm.albedo_color = Color(0.2, 0.24, 0.27); body.material_override = bmm
	var tr := _put(r, "cafe_serving_tray", Vector3(-0.55, H, 0.0))
	_put(r, "cafe_cup_saucer", Vector3(-0.62, H + 0.0052, 0.02), 20)
	_put(r, "cafe_togo_cup", Vector3(-0.45, H + 0.0052, -0.02))
	_put(r, "cafe_bar_towel", Vector3(0.0, H, -0.12), 8)
	_put(r, "cafe_wipe_cloths", Vector3(0.32, H, -0.18), -10)
	_put(r, "cafe_sugar_jar", Vector3(0.22, H, 0.12))
	_put(r, "cafe_napkin_holder", Vector3(0.45, H, 0.10), -8)
	_put(r, "cafe_milk_pitcher", Vector3(0.68, H, 0.08), 200)
	_put(r, "cafe_stir_sticks", Vector3(0.85, H, 0.12))
	_put(r, "cafe_tip_jar", Vector3(0.95, H, -0.12))
	_put(r, "cafe_menu_card", Vector3(0.08, H, 0.17), 5)
	mara = (load("res://mara.glb") as PackedScene).instantiate(); r.add_child(mara); mara.position = Vector3(0.0, 0, -0.62); mara.rotation_degrees.y = 0
	var ap: AnimationPlayer = _find(mara, "AnimationPlayer")
	ap.get_animation("mara_idle_relaxed").loop_mode = Animation.LOOP_LINEAR; ap.play("mara_idle_relaxed"); ap.seek(2.0, true)
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.rotation_degrees = Vector3(-40, 25, 0); sun.light_color = Color(1, 0.88, 0.72); sun.light_energy = 1.5; sun.shadow_enabled = true
	var fill := OmniLight3D.new(); r.add_child(fill); fill.position = Vector3(-1.4, 1.8, 1.6); fill.light_color = Color(0.7, 0.78, 1.0); fill.light_energy = 1.0; fill.omni_range = 7
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; r.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.2, 0.19, 0.2)
	var sky := Sky.new(); var psm := ProceduralSkyMaterial.new(); sky.sky_material = psm; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.8; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(8, 8); fl.mesh = pm; r.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.35, 0.33, 0.32); fl.material_override = fm
	cam = Camera3D.new(); r.add_child(cam); cam.current = true; cam.fov = 40
	shots = [["scale_wide", Vector3(0.9, 1.35, 2.5), Vector3(0.1, 1.0, -0.2), 40], ["scale_counter", Vector3(0.2, 1.25, 1.15), Vector3(0.1, 0.97, 0.0), 40], ["scale_mara", Vector3(-0.9, 1.45, 1.7), Vector3(-0.3, 1.1, -0.3), 40]]
	_cam(0)
func _cam(i: int) -> void:
	cam.fov = shots[i][3]; cam.look_at_from_position(shots[i][1], shots[i][2])
func _find(n: Node, cls: String) -> Node:
	if n.is_class(cls): return n
	for c in n.get_children():
		var f := _find(c, cls)
		if f: return f
	return null
func _process(_d: float) -> bool:
	frames += 1
	if frames % 10 == 9:
		get_root().get_texture().get_image().save_png("res://props_shots/%s.png" % shots[si][0]); print("SHOT ", shots[si][0])
		si += 1
		if si >= shots.size(): return true
		_cam(si)
	return false
