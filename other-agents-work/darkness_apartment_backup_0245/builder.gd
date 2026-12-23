class_name Builder
extends RefCounted
## Small helpers for building the apartment out of primitive meshes and the project's CC0 PBR textures.

static func mat(color: Color, rough := 0.8, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	return m

static func tex_mat(folder: String, tint := Color.WHITE, uv_scale := 1.0, rough := 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var base := "res://assets/textures/%s/%s_" % [folder, folder]
	if ResourceLoader.exists(base + "diff_1k.jpg"):
		m.albedo_texture = load(base + "diff_1k.jpg")
	if ResourceLoader.exists(base + "nor_1k.jpg"):
		m.normal_enabled = true
		m.normal_texture = load(base + "nor_1k.jpg")
	if ResourceLoader.exists(base + "rough_1k.jpg"):
		m.roughness_texture = load(base + "rough_1k.jpg")
	m.albedo_color = tint
	m.roughness = rough
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * uv_scale
	return m

static func box(parent: Node, name: String, center: Vector3, size: Vector3, m: Material, collide := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = m
	parent.add_child(mi)
	mi.position = center
	if collide:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		sb.add_child(cs)
		mi.add_child(sb)
	return mi

static func cyl(parent: Node, name: String, center: Vector3, r_top: float, r_bot: float, h: float, m: Material, collide := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var cm := CylinderMesh.new()
	cm.top_radius = r_top
	cm.bottom_radius = r_bot
	cm.height = h
	cm.radial_segments = 24
	mi.mesh = cm
	mi.material_override = m
	parent.add_child(mi)
	mi.position = center
	if collide:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var c := CylinderShape3D.new()
		c.radius = max(r_top, r_bot)
		c.height = h
		cs.shape = c
		sb.add_child(cs)
		mi.add_child(sb)
	return mi

static func sphere(parent: Node, name: String, center: Vector3, r: float, m: Material, scale := Vector3.ONE) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var sm := SphereMesh.new()
	sm.radius = r
	sm.height = r * 2.0
	mi.mesh = sm
	mi.material_override = m
	parent.add_child(mi)
	mi.position = center
	mi.scale = scale
	return mi

static func omni(parent: Node, pos: Vector3, color: Color, energy: float, rng: float, shadows := true) -> OmniLight3D:
	var l := OmniLight3D.new()
	parent.add_child(l)
	l.position = pos
	l.light_color = color
	l.light_energy = energy
	l.omni_range = rng
	l.shadow_enabled = shadows
	return l
