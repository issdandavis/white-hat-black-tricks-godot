extends SceneTree
# Scratch: render one face under neutral light with different skin settings, to find what shifts the colour pink.
var frames := 0; var C := "theo"; var j: Node; var cam: Camera3D; var variants := []; var step := 0
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _apply(v: String) -> void:
	var P := C.capitalize(); var sss: Texture2D = load("res://%s_face_sss.png" % C)
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name) != P + "_Body": continue
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.mesh.surface_get_material(s).duplicate(); mi.set_surface_override_material(s, m)
			var face := String(m.resource_name).contains("Face")
			m.metallic = 0.0; m.metallic_specular = 0.35
			m.subsurf_scatter_enabled = false; m.rim_enabled = false; m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
			match v:
				"unshaded": m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				"plain": pass
				"game":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
					if face and sss: m.subsurf_scatter_texture = sss
					m.rim_enabled = true; m.rim = 0.15; m.rim_tint = 0.5
				"game_norim":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
					if face and sss: m.subsurf_scatter_texture = sss
				"sss_only_notex":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.5 if face else 0.35
				"sss_noskin":
					m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = false; m.subsurf_scatter_strength = 0.25
				"rim_only":
					m.rim_enabled = true; m.rim = 0.15; m.rim_tint = 0.5
func _initialize() -> void:
	if OS.get_environment("CHAR") != "": C = OS.get_environment("CHAR")
	var P := C.capitalize()
	j = (load("res://%s.glb" % C) as PackedScene).instantiate(); var r := Node3D.new(); get_root().add_child(r); r.add_child(j)
	var eye := Vector3(0, 1.7, 0)
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).begins_with(P + "_Eye_L"): eye = mi.global_transform * mi.get_aabb().get_center()
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.mesh.surface_get_material(s)
			if m and String(mi.name).begins_with(P + "_Brow") and not String(mi.name).contains("Strands"):
				m = m.duplicate(); mi.set_surface_override_material(s, m); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold = 0.35; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	cam = Camera3D.new(); r.add_child(cam); cam.current = true; cam.fov = 22; cam.look_at_from_position(Vector3(0, eye.y - 0.02, 1.15), Vector3(0, eye.y - 0.06, 0))
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.rotation_degrees = Vector3(-25, 20, 0); sun.light_energy = 1.1; sun.shadow_enabled = false
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; r.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.5, 0.5, 0.5); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	variants = (OS.get_environment("VARS") if OS.get_environment("VARS") != "" else "unshaded,plain,game,game_norim,sss_noskin,rim_only").split(",")
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).contains("HairCards") or String(mi.name).contains("Lashes"): pass
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]; ap.stop()
func _process(_d: float) -> bool:
	frames += 1
	if frames % 6 == 1 and step < variants.size(): _apply(variants[step])
	if frames % 6 == 5 and step < variants.size():
		get_root().get_texture().get_image().save_png("res://skin_%s_%s.png" % [C, variants[step]]); step += 1
	return step >= variants.size()
