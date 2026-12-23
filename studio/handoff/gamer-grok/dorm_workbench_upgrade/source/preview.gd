extends Node3D
## Standalone Vulkan Forward+ preview of the Dec 16 dorm workbench kit. Room numbers come from godot_slice
## (world_builder.gd, interior_dress.gd, unpacking.gd, gadgets/gadgets.gd) with FLOOR_Y = 3.5 subtracted.
const KIT := "res://assets/props/dorm_workbench/"
var cam: Camera3D
var bench: Node3D
var badge
var hud
var errors := 0

func _mi(mesh: Mesh, pos: Vector3, mat: Material, parent: Node = self) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.position = pos
	m.material_override = mat
	parent.add_child(m)
	return m

func _boxm(size: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = size
	return b

func _flat(c: Color, rough := 0.6, emit := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emit
	return m

func _glb(name: String, pos: Vector3, yaw_deg := 0.0) -> Node3D:
	var ps := load(KIT + name) as PackedScene
	if ps == null:
		push_error("missing " + name)
		errors += 1
		return Node3D.new()
	var n := ps.instantiate() as Node3D
	n.position = pos
	n.rotation.y = deg_to_rad(yaw_deg)
	add_child(n)
	return n

func _ready() -> void:
	var we := WorldEnvironment.new()
	we.environment = load(KIT + "dorm_lighting_env.tres")
	add_child(we)
	# --- room shell (apartment: west wall inner face x=-5.9, north wall inner face z=-13.9) ---
	var plaster: Material = load(KIT + "materials/plaster_warm.tres")
	var floor_m: Material = load(KIT + "materials/floor_dark_oak.tres")
	var base_m: Material = load(KIT + "materials/baseboard_white.tres")
	_mi(_boxm(Vector3(12, 0.02, 10)), Vector3(-1, -0.01, -9), floor_m)
	_mi(_boxm(Vector3(0.2, 2.8, 10)), Vector3(-6, 1.4, -9), plaster)
	_mi(_boxm(Vector3(12.2, 2.8, 0.2)), Vector3(0, 1.4, -14), plaster)
	_mi(_boxm(Vector3(12, 0.1, 10)), Vector3(-1, 2.85, -9), plaster)
	_mi(_boxm(Vector3(4.4, 0.1, 0.018)), Vector3(-3.75, 0.05, -13.89), base_m)
	_mi(_boxm(Vector3(0.018, 0.1, 4.4)), Vector3(-5.89, 0.05, -11.75), base_m)
	_mi(_boxm(Vector3(0.018, 0.1, 5.4)), Vector3(-5.89, 0.05, -6.8), base_m)
	# Gamer Grok's PC greybox (not part of this kit), kept for composition
	var blk := _flat(Color(0.03, 0.03, 0.035), 0.35)
	_mi(_boxm(Vector3(1.0, 0.65, 0.06)), Vector3(-4.6, 1.3, -13.45), blk)
	_mi(_boxm(Vector3(0.9, 0.55, 0.02)), Vector3(-4.6, 1.3, -13.41), _flat(Color(0.92, 0.95, 0.97), 0.3, 0.9))
	_mi(_boxm(Vector3(0.45, 0.6, 0.6)), Vector3(-3.4, 1.14, -13.2), blk)
	var sign := Label3D.new()
	sign.text = "CampusOS"
	sign.font_size = 28
	sign.pixel_size = 0.012
	sign.modulate = Color(0.45, 0.95, 1.0)
	sign.outline_size = 8
	sign.outline_modulate = Color(0.05, 0.1, 0.3)
	sign.position = Vector3(-4.6, 1.75, -13.38)
	add_child(sign)
	# --- the kit, at the slice's exact spots ---
	bench = (load(KIT + "workbench_book_scanner.tscn") as PackedScene).instantiate()
	bench.position = Vector3(-5.52, 0, -11.8)
	bench.rotation.y = PI / 2
	add_child(bench)
	bench.get_node("Model/PartsOnBench").visible = false
	_glb("pegboard_framed.glb", Vector3(-5.89, 1.5, -10.6), 90)
	_glb("wall_shelf_figurines.glb", Vector3(-5.76, 1.45, -12.4), 90)
	var desk := (load(KIT + "dorm_props_desk.tscn") as PackedScene).instantiate() as Node3D
	desk.position = Vector3(-4.6, 0, -13.2)
	add_child(desk)
	_glb("dorm_props_chair.glb", Vector3(-4.6, 0, -12.3), 180)
	_glb("dorm_props_bed.glb", Vector3(-2.7, 0, -12.45))
	_glb("dorm_props_rug.glb", Vector3(-3.9, 0, -11.35))
	_glb("dorm_props_ottoman.glb", Vector3(-5.5, 0, -10.25), 8)
	for k in [["A", Vector3(-5.0, 0, -10.15)], ["C", Vector3(-4.3, 0, -10.15)]]:
		var b := _glb("dorm_props_boxes.glb", k[1], 4.0 if k[0] == "A" else -6.0)
		b.get_node("BoxStack").visible = false
		var proto := b.get_node("MoveBox_Flap") as Node3D
		for side in [-1.0, 1.0]:
			var f := proto.duplicate() as Node3D
			f.position = Vector3(side * 0.27, 0.385, 0)
			f.rotation.z = -side * deg_to_rad(70.0)
			b.add_child(f)
		proto.visible = false
	var st := _glb("dorm_props_boxes.glb", Vector3(-5.35, 0, -8.95), 20)
	st.get_node("MoveBox_Body").visible = false
	st.get_node("MoveBox_Flap").visible = false
	# soft warm fill (the slice has ambient + a window spot by day; this is the evening look)
	var fill := OmniLight3D.new()
	fill.light_color = Color(1.0, 0.8, 0.62)
	fill.light_energy = 0.55
	fill.omni_range = 7.0
	fill.position = Vector3(-3.2, 2.5, -10.6)
	add_child(fill)
	cam = Camera3D.new()
	add_child(cam)
	cam.current = true
	var layer := CanvasLayer.new()
	add_child(layer)
	badge = (load(KIT + "ui/workbench_badge.tscn") as PackedScene).instantiate()
	layer.add_child(badge)
	badge.anchor_node = bench.get_node("BadgeAnchor")
	badge.camera = cam
	hud = ScannerHud.new()
	layer.add_child(hud)
	hud.visible = false
	_report()
	_shots.call_deferred()

func _report() -> void:
	var tris := 0
	for mi in find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = (mi as MeshInstance3D).mesh
		if m == null:
			continue
		for s in m.get_surface_count():
			var arr := m.surface_get_arrays(s)
			var idx = arr[Mesh.ARRAY_INDEX]
			tris += (idx.size() if idx != null else (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3
	print("SCENE_TRIS ", tris)
	var sc := bench.get_node("Model/BookScanner")
	for p in ["Cradle", "Cradle/Page", "Arm", "Arm/Wheel", "LED_L", "LED_R", "ScanLight", "BlowerPuffs/Puff0"]:
		print("NODE ", p, " ", sc.get_node_or_null(p) != null)
	var aabb := AABB()
	for mi in bench.find_children("*", "MeshInstance3D", true, false):
		var g := (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		aabb = g if aabb.size == Vector3.ZERO else aabb.merge(g)
	print("BENCH_AABB ", aabb)

func _pose(stuck: bool) -> void:
	var sc := bench.get_node("Model/BookScanner")
	(sc.get_node("Cradle/Page") as Node3D).rotation.z = deg_to_rad(37.0) if stuck else 0.0
	(sc.get_node("Arm") as Node3D).rotation.z = -deg_to_rad(10.0) if stuck else 0.0

func _shot(path: String, pos: Vector3, look: Vector3, fov: float) -> void:
	cam.fov = fov
	cam.look_at_from_position(pos, look, Vector3.UP)
	for i in 45:
		await get_tree().process_frame
	var img := get_viewport().get_texture().get_image()
	img.save_png(path)
	print("SHOT_OK ", path)

func _shots() -> void:
	var out := OS.get_environment("OUTDIR")
	if out == "":
		out = "res://shots"
	var only := OS.get_environment("SHOTS")
	if only == "" or "1" in only:
		_pose(false)
		await _shot(out + "/dorm_wide_pbr.png", Vector3(-2.5, 2.05, -12.2), Vector3(-5.4, 1.05, -11.45), 60.0)
	if only == "" or "2" in only:
		_pose(false)
		await _shot(out + "/workbench_closeup_pbr.png", Vector3(-4.3, 1.6, -11.78), Vector3(-5.62, 1.17, -11.86), 50.0)
	if only == "" or "3" in only:
		_pose(true)
		hud.visible = true
		hud.set_state("BOOK SCANNER  ·  Harbor Gulls: A Field Guide", "Page 0 / 12     freed by hand 0     wiggles 0", 0.0, "PAGE STUCK!  Tap [E] to free it  (0.9s)")
		hud.position = Vector2(320, 540)
		await _shot(out + "/workbench_hud_pbr.png", Vector3(-4.3, 1.6, -11.78), Vector3(-5.62, 1.17, -11.86), 50.0)
		hud.visible = false
	print("ERRORS ", errors)
	get_tree().quit()
