extends SceneTree
# Meter additive check (Forward+): base clip (+TimeSeek so every case is the same frame) -> Add2(Kind|Cold) -> Add2(Rule|Rebel).
var j: Node3D; var at: AnimationTree; var cam: Camera3D
var cases: Array = []; var ci := -1; var wait := 0
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize() -> void:
	var rt := Node3D.new(); get_root().add_child(rt)
	j = (load("res://jules.glb") as PackedScene).instantiate(); rt.add_child(j)
	var ap: AnimationPlayer = _all(j, "AnimationPlayer")[0]
	var bt := AnimationNodeBlendTree.new()
	var base := AnimationNodeAnimation.new(); base.animation = "jules_idle"; bt.add_node("base", base)
	bt.add_node("seek", AnimationNodeTimeSeek.new())
	var a1 := AnimationNodeAnimation.new(); a1.animation = "jules_meter_kind"; bt.add_node("kc", a1)
	var a2 := AnimationNodeAnimation.new(); a2.animation = "jules_meter_rule"; bt.add_node("rr", a2)
	bt.add_node("add_kc", AnimationNodeAdd2.new()); bt.add_node("add_rr", AnimationNodeAdd2.new())
	bt.connect_node("seek", 0, "base")
	bt.connect_node("add_kc", 0, "seek"); bt.connect_node("add_kc", 1, "kc")
	bt.connect_node("add_rr", 0, "add_kc"); bt.connect_node("add_rr", 1, "rr")
	bt.connect_node("output", 0, "add_rr")
	at = AnimationTree.new(); at.tree_root = bt; j.add_child(at); at.anim_player = at.get_path_to(ap); at.active = OS.get_environment("NOAT") == ""
	var sun := DirectionalLight3D.new(); rt.add_child(sun); sun.shadow_enabled = true; sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-35, 40, 0)
	var env := Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.36, 0.42, 0.44)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.8, 0.85, 0.9); env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(10, 10); fl.mesh = pm; rt.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.6, 0.58, 0.55); fl.material_override = fm
	# vertical reference line behind him (reads the lean)
	var rl := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.01, 2.0, 0.01); rl.mesh = bm; rt.add_child(rl); rl.position = Vector3(0, 1.0, -0.6)
	cam = Camera3D.new(); rt.add_child(cam); cam.fov = 26; cam.current = true
	var poses := [["neutral", 0, 0], ["kind3", 1, 0], ["cold3", -1, 0], ["rule3", 0, -1], ["rebel3", 0, 1], ["kind_rebel", 1, 1], ["cold_rule", -1, -1]]
	for b in ["idle", "walk"]:
		for yaw in ([90, 20] if b == "idle" else [90]):
			for p in poses: cases.append([b, yaw, p])

func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		if wait == 0:
			var c = cases[ci]
			var im := get_root().get_texture().get_image(); var w := im.get_width(); var h := im.get_height(); im.get_region(Rect2i(w / 2 - h * 2 / 6, 0, h * 2 / 3, h)).save_png("res://dive_shots/meter_%s_%d_%s.png" % [c[0], c[1], c[2][0]])
		return false
	ci += 1
	if ci >= cases.size() or (OS.get_environment("ONE") != "" and ci >= 1):
		var sk: Skeleton3D = _all(j, "Skeleton3D")[0]
		print("METER DONE head ", sk.get_bone_global_pose(sk.find_bone("head")).origin, " root ", sk.get_bone_global_pose(0).origin, " scale ", sk.get_bone_pose_scale(sk.find_bone("pelvis")))
		return true
	var c = cases[ci]; var bt: AnimationNodeBlendTree = at.tree_root
	(bt.get_node("base") as AnimationNodeAnimation).animation = "jules_" + c[0]
	var kc: float = c[2][1]; var rr: float = c[2][2]
	(bt.get_node("kc") as AnimationNodeAnimation).animation = "jules_meter_kind" if kc >= 0 else "jules_meter_cold"
	(bt.get_node("rr") as AnimationNodeAnimation).animation = "jules_meter_rebel" if rr >= 0 else "jules_meter_rule"
	at.set("parameters/add_kc/add_amount", absf(kc)); at.set("parameters/add_rr/add_amount", absf(rr))
	var yaw := deg_to_rad(float(c[1])); var d := 4.6
	cam.position = Vector3(sin(yaw) * d, 1.15, cos(yaw) * d); cam.look_at(Vector3(0, 1.1, 0))
	wait = 6
	return false
func _physics_process(_d: float) -> bool:
	at.set("parameters/seek/seek_request", 0.3)
	return false
