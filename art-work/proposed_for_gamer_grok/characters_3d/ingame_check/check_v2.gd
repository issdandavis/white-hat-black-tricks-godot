extends SceneTree
# v2 check: tris, blend shapes, the 4 animations play and move bones, hair cards present; screenshots of face + walk/run/skate frames.
var j: Node3D
var ap: AnimationPlayer
var sk: Skeleton3D
var cam: Camera3D
var face
var frames := 0
var plan := []   # [name, anim or "", seek_time, cam_pos, cam_target, expression]
var pi := 0
func _initialize() -> void:
	j = (load("res://jules.glb") as PackedScene).instantiate()
	var r := Node3D.new(); get_root().add_child(r); r.add_child(j)
	var tris := 0
	for mi in _all(j, "MeshInstance3D"):
		for s in mi.mesh.get_surface_count():
			var arr = mi.mesh.surface_get_arrays(s)
			tris += (arr[Mesh.ARRAY_INDEX].size() / 3) if arr[Mesh.ARRAY_INDEX] else arr[Mesh.ARRAY_VERTEX].size() / 3
		if String(mi.name).begins_with("Jules_Body"): print("BODY_BLENDSHAPES ", mi.mesh.get_blend_shape_count())
		if String(mi.name).contains("Hair") or String(mi.name).contains("Brow"): print("HAIRMESH ", mi.name, " ", mi.mesh.surface_get_material(0).transparency if mi.mesh.surface_get_material(0) else -1)
	print("TOTAL_TRIS ", tris)
	sk = _all(j, "Skeleton3D")[0]; print("BONES ", sk.get_bone_count())
	ap = _all(j, "AnimationPlayer")[0]
	print("ANIMS ", ap.get_animation_list())
	for a in ap.get_animation_list():
		ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		print("ANIM ", a, " len=", ap.get_animation(a).length, " tracks=", ap.get_animation(a).get_track_count())
	for mi in _all(j, "MeshInstance3D"):
		var m: StandardMaterial3D = mi.mesh.surface_get_material(0)
		if m == null: continue
		m = m.duplicate(); mi.set_surface_override_material(0, m)
		if String(mi.name) == "Jules_Body":
			m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.subsurf_scatter_strength = 0.35; m.metallic_specular = 0.35; m.normal_scale = 1.6
		if String(mi.name).begins_with("Jules_Eye"):
			m.roughness = 0.08; m.clearcoat_enabled = true; m.clearcoat = 1.0; m.clearcoat_roughness = 0.02
		if String(mi.name) in ["Jules_Hoodie", "Jules_HoodRoll", "Jules_Jeans"]:
			m.roughness = 0.85; m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	face = load("res://jules_face.gd").new(); face.model_root = j; j.add_child(face)
	cam = Camera3D.new(); r.add_child(cam); cam.current = true
	var sun := DirectionalLight3D.new(); r.add_child(sun); sun.rotation_degrees = Vector3(-14, 35, 0); sun.light_color = Color(1, 0.72, 0.5); sun.light_energy = 2.2; sun.shadow_enabled = true
	var fill := OmniLight3D.new(); r.add_child(fill); fill.position = Vector3(-1.2, 1.9, 1.2); fill.light_color = Color(0.6, 0.72, 1.0); fill.light_energy = 1.2; fill.omni_range = 5
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; r.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.11, 0.12, 0.15)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.35, 0.36, 0.42); env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.ssao_enabled = true
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(8, 8); fl.mesh = pm; r.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.3, 0.3, 0.32); fl.material_override = fm
	var fc := [Vector3(0.35, 1.66, 1.15), Vector3(0, 1.62, 0)]
	var bd := [Vector3(2.6, 1.1, 2.6), Vector3(0, 0.9, 0)]
	plan = [["face_v2", "", 0.0, fc, "neutral"], ["face_smirk_v2", "", 0.0, fc, "smirk"],
		["idle", "jules_idle", 1.5, bd, ""], ["walk", "jules_walk", 0.4, bd, ""], ["run", "jules_run", 0.3, bd, ""], ["skate_push", "jules_skate_push", 0.9, bd, ""]]
	_setup(0)

func _setup(i: int) -> void:
	var p = plan[i]
	cam.fov = 22 if p[1] == "" else 32
	cam.look_at_from_position(p[3][0], p[3][1])
	if p[1] == "":
		ap.stop(); face.set_expression(p[4])
	else:
		face.set_expression("neutral")
		var b := sk.find_bone("thigh_l"); var before := sk.get_bone_pose_rotation(b)
		ap.play(p[1]); ap.seek(p[2], true)
		print("PLAY ", p[1], " thigh_l moved=", before.angle_to(sk.get_bone_pose_rotation(b)) > 0.01)

func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out

func _process(_d: float) -> bool:
	frames += 1
	if frames == 2: face.look_at_point(Vector3(2.0, 1.66, 1.0))
	if frames % 40 == 38:
		var p = plan[pi]
		if p[1] != "": ap.seek(p[2], true); ap.pause()
	if frames % 40 == 39:
		face._blink_wait = 99.0
		get_root().get_texture().get_image().save_png("res://v2_%s.png" % plan[pi][0])
		print("SHOT ", plan[pi][0])
		pi += 1
		if pi >= plan.size(): return true
		_setup(pi)
	return false
