extends SceneTree
# Assembly check: every part goes to its slot_* marker inside the case glb. MODE=built | ghost (planned parts as gold glowing outlines).
var cam: Camera3D
var frames := 0
var shots := []
var si := 0
var MODE := "built"
func _all(n: Node, cls: String) -> Array:
	var o := []
	if n.is_class(cls): o.append(n)
	for c in n.get_children(): o += _all(c, cls)
	return o
func _inst(n: String) -> Node3D: return (load("res://props/dorm/%s.glb" % n) as PackedScene).instantiate()
func _initialize() -> void:
	if OS.get_environment("MODE") != "": MODE = OS.get_environment("MODE")
	var r := Node3D.new(); get_root().add_child(r)
	var cs := _inst("case-fractal-north-xl"); r.add_child(cs)
	var slots := {}
	for n in _all(cs, "Node3D"):
		if String(n.name).begins_with("slot_"): slots[String(n.name).substr(5)] = n
	print("SLOTS ", slots.keys())
	var out := {"_note": "transform of each slot marker relative to the case glb root (origin = bottom centre of the case, +Z = front, +Y up, metres). Place a part by giving it this transform; the part's own origin is its bottom centre.", "slots": {}}
	for k in slots:
		var t: Transform3D = Transform3D.IDENTITY
		var nd: Node = slots[k]
		while nd != null and nd != cs:
			t = (nd as Node3D).transform * t; nd = nd.get_parent()
		out["slots"][k] = {"position_m": [snappedf(t.origin.x, 0.0001), snappedf(t.origin.y, 0.0001), snappedf(t.origin.z, 0.0001)],
			"basis_columns": [[snappedf(t.basis.x.x, 0.001), snappedf(t.basis.x.y, 0.001), snappedf(t.basis.x.z, 0.001)], [snappedf(t.basis.y.x, 0.001), snappedf(t.basis.y.y, 0.001), snappedf(t.basis.y.z, 0.001)], [snappedf(t.basis.z.x, 0.001), snappedf(t.basis.z.y, 0.001), snappedf(t.basis.z.z, 0.001)]]}
	var f := FileAccess.open("res://props_shots/rig_slots.json", FileAccess.WRITE); f.store_string(JSON.stringify(out, "  ")); f.close()
	var parts := {"board": "mobo-asus-proart-x870e", "cpu": "cpu-ryzen9-9950x", "ram_1": "ram-klevv-64gb-ddr5_module", "ram_2": "ram-klevv-64gb-ddr5_module", "gpu": "gpu-msi-rtx5080", "m2_1": "ssd-samsung-990pro-2tb", "psu": "psu-corsair-rm1000x-shift"}
	for k in parts:
		if not slots.has(k): continue
		var p := _inst(parts[k]); slots[k].add_child(p)   # child of the marker: marker transform places the part
		if MODE == "ghost" and k in ["board", "cpu", "ram_1", "ram_2", "gpu", "m2_1", "psu"]: _ghost(p)
	if MODE == "ghost" and slots.has("ram_2"):
		pass
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.rotation_degrees = Vector3(-35, -40, 0); sun.light_color = Color(1, 0.9, 0.78); sun.light_energy = 1.0; sun.shadow_enabled = true
	var fill := OmniLight3D.new(); r.add_child(fill); fill.position = Vector3(-1.0, 0.9, 1.0); fill.light_color = Color(0.65, 0.75, 1.0); fill.light_energy = 1.0; fill.omni_range = 5
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; r.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.12, 0.12, 0.15)
	var sky := Sky.new(); sky.sky_material = ProceduralSkyMaterial.new(); env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.7; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(4, 4); fl.mesh = pm; r.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.28, 0.27, 0.28); fl.material_override = fm
	cam = Camera3D.new(); r.add_child(cam); cam.current = true; cam.fov = 34
	shots = [["open_side", Vector3(-0.78, 0.55, 0.48), Vector3(0, 0.29, -0.03)], ["front34", Vector3(-0.8, 0.7, 1.1), Vector3(0, 0.26, 0)], ["gpu_close", Vector3(-0.55, 0.45, 0.2), Vector3(0.0, 0.3, -0.05)]]
	_cam(0)
func _ghost(n: Node3D) -> void:
	var sh := load("res://ghost_outline.gdshader") as Shader
	var m := ShaderMaterial.new(); m.shader = sh
	for mi in _all(n, "MeshInstance3D"):
		for s in mi.mesh.get_surface_count(): mi.set_surface_override_material(s, m)
func _cam(i: int) -> void: cam.look_at_from_position(shots[i][1], shots[i][2])
func _process(_d: float) -> bool:
	frames += 1
	if frames % 12 == 11:
		get_root().get_texture().get_image().save_png("res://props_shots/rig_%s_%s.png" % [MODE, shots[si][0]]); print("SHOT ", shots[si][0])
		si += 1
		if si >= shots.size(): return true
		_cam(si)
	return false
