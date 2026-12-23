extends SceneTree
# v3 check (generic): CHAR env = jules|mara. Tris, blend shapes, 5 clips play, face material (2 surfaces on Body),
# hair anisotropy flowmap, skateboard for the skate clip; screenshots.
var C := "jules"
var j: Node3D
var board: Node3D
var ap: AnimationPlayer
var sk: Skeleton3D
var cam: Camera3D
var face
var frames := 0
var plan := []
var pi := 0
var eye := Vector3(0, 1.69, 0.13)
func _initialize() -> void:
	if OS.get_environment("CHAR") != "": C = OS.get_environment("CHAR")
	var P := C.capitalize()
	j = (load("res://%s.glb" % C) as PackedScene).instantiate()
	var r := Node3D.new(); get_root().add_child(r); r.add_child(j)
	if ResourceLoader.exists("res://%s_skateboard.glb" % C):
		board = (load("res://%s_skateboard.glb" % C) as PackedScene).instantiate(); r.add_child(board); board.visible = false
	if OS.get_environment("HIDE") != "":
		for mi in _all(j, "MeshInstance3D"):
			if String(mi.name).contains(OS.get_environment("HIDE")): mi.visible = false
	for mi in _all(j, "MeshInstance3D"):
		if String(mi.name).ends_with("_Mouth"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var tris := 0
	for mi in _all(j, "MeshInstance3D"):
		for s in mi.mesh.get_surface_count():
			var arr = mi.mesh.surface_get_arrays(s)
			tris += (arr[Mesh.ARRAY_INDEX].size() / 3) if arr[Mesh.ARRAY_INDEX] else arr[Mesh.ARRAY_VERTEX].size() / 3
		if String(mi.name) == P + "_Body": print("BODY_BLENDSHAPES ", mi.mesh.get_blend_shape_count(), " SURFACES ", mi.mesh.get_surface_count())
	print("TOTAL_TRIS ", tris)
	sk = _all(j, "Skeleton3D")[0]; print("BONES ", sk.get_bone_count())
	ap = _all(j, "AnimationPlayer")[0]
	print("ANIMS ", ap.get_animation_list())
	for a in ap.get_animation_list():
		ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		print("ANIM ", a, " len=", ap.get_animation(a).length)
	var flow: Texture2D = load("res://%s_hair_cards_flow.png" % C) if ResourceLoader.exists("res://%s_hair_cards_flow.png" % C) else null
	var sss: Texture2D = load("res://%s_face_sss.png" % C) if ResourceLoader.exists("res://%s_face_sss.png" % C) else null
	for mi in _all(j, "MeshInstance3D"):
		var nm := String(mi.name)
		if nm.begins_with(P + "_Eye_L"): eye = mi.global_transform * mi.get_aabb().get_center()
		for s in mi.mesh.get_surface_count():
			var m: StandardMaterial3D = mi.mesh.surface_get_material(s)
			if m == null: continue
			m = m.duplicate(); mi.set_surface_override_material(s, m)
			var mn := String(m.resource_name)
			if nm == P + "_Body":
				m.subsurf_scatter_enabled = true; m.subsurf_scatter_skin_mode = true; m.metallic_specular = 0.35
				m.subsurf_scatter_strength = 0.35
				if mn.contains("Face"):
					m.subsurf_scatter_strength = 0.5
					if sss: m.subsurf_scatter_texture = sss
					print("FACE_MAT ", mn, " sss=", sss != null)
			if nm.begins_with(P + "_Eye"):
				m.roughness = 0.08; m.clearcoat_enabled = true; m.clearcoat = 1.0; m.clearcoat_roughness = 0.02
			if nm.contains("HairCards") and flow:
				m.anisotropy_enabled = true; m.anisotropy = 0.6; m.anisotropy_flowmap = flow
				print("HAIR_ANISO on ", nm)
			if nm.contains("Hoodie") or nm.contains("Jeans") or nm.contains("Top") or nm.contains("Pants") or nm.contains("Apron"):
				m.roughness = 0.85; m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	print("EYE ", eye)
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
	var ey := eye.y
	var fc := [Vector3(0.35, ey - 0.02, 1.15), Vector3(0, ey - 0.06, 0)]
	var bd := [Vector3(2.6, 1.1, 2.6), Vector3(0, 0.9, 0)]
	var bk := [Vector3(-2.2, 1.0, -2.4), Vector3(0, 0.75, 0)]
	plan = [["face", "", 0.0, fc, "neutral"], ["face_smirk", "", 0.0, fc, "smirk"],
		["idle_relaxed", C + "_idle_relaxed", 2.0, bd, ""], ["idle", C + "_idle", 1.5, bd, ""], ["walk", C + "_walk", 0.4, bd, ""],
		["run", C + "_run", 0.3, bd, ""]]
	# skate is optional for Mara (Peyton: nothing says she skates). Jules keeps the board shots.
	if C == "jules":
		plan += [["skate_push", C + "_skate_push", 0.9, bd, ""], ["skate_push_back", C + "_skate_push", 0.3, bk, ""]]
	_setup(0)

func _setup(i: int) -> void:
	var p = plan[i]
	cam.fov = 22 if p[1] == "" else 32
	cam.look_at_from_position(p[3][0], p[3][1])
	if board: board.visible = String(p[1]).ends_with("skate_push")
	if p[1] == "":
		ap.stop(); face.set_expression("neutral")
		if p[4] == "smirk":
			for mi in _all(j, "MeshInstance3D"):
				var onlyl = OS.get_environment("ONLY").split(",")
				var ok := false
				for o in onlyl:
					if o != "" and String(mi.name).contains(o): ok = true
				var idx := mi.find_blend_shape_by_name("exp_smirk")
				if ok and idx >= 0: mi.set_blend_shape_value(idx, 1.0)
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
	if frames == 2: face.look_at_point(Vector3(2.0, eye.y, 1.0))
	if frames % 40 == 38:
		var p = plan[pi]
		if p[1] != "": ap.seek(p[2], true); ap.pause()
	if frames % 40 == 39:
		face._blink_wait = 99.0
		get_root().get_texture().get_image().save_png("res://v3_%s_%s%s.png" % [C, plan[pi][0], "O"+OS.get_environment("ONLY").replace(",","")])
		print("SHOT ", plan[pi][0])
		pi += 1
		if pi >= plan.size(): return true
		_setup(pi)
	return false
