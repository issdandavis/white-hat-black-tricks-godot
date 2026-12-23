# Prototype scene: loads a wrinkle-baked character, applies the bend-driven wrinkle shader,
# and renders the right hand straight / half / bent.
# Run: godot --path . --script main.gd -- --char jules --out /abs/dir [--mode wrinkle|flex|slot|depth|palm|strain]
extends SceneTree

var out_dir := "/workspace/gra50_bend_wrinkles_growth/wrinkle/godot/renders"
var char_name := "jules"
var mode := "wrinkle"

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		if args[i] == "--char": char_name = args[i + 1]
		if args[i] == "--out": out_dir = args[i + 1]
		if args[i] == "--mode": mode = args[i + 1]
	call_deferred("run")

func find_node_of(n: Node, type_name: String) -> Node:
	if n.is_class(type_name): return n
	for c in n.get_children():
		var r := find_node_of(c, type_name)
		if r: return r
	return null

func find_body(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D and n.name.ends_with("_Body"): return n
	for c in n.get_children():
		var r := find_body(c)
		if r: return r
	return null

func twist_x(q: Quaternion) -> float:
	var t := atan2(q.x, q.w) * 2.0
	if t > PI: t -= TAU
	if t < -PI: t += TAU
	return t

const POSES := {
	"straight": {"f": [0.0, 0.0, 0.0], "thumb": [0.0, 0.0, 0.0]},
	"half": {"f": [25.0, 35.0, 15.0], "thumb": [10.0, 15.0, 8.0]},
	"bent": {"f": [45.0, 70.0, 35.0], "thumb": [15.0, 30.0, 20.0]},
}

func set_pose(skel: Skeleton3D, pose: String) -> void:
	skel.reset_bone_poses()
	var p: Dictionary = POSES[pose]
	for s in ["l", "r"]:
		for f in ["index", "middle", "ring", "pinky"]:
			for j in [1, 2, 3]:
				var bi := skel.find_bone("%s_0%d_%s" % [f, j, s])
				var q0 := skel.get_bone_pose_rotation(bi)
				skel.set_bone_pose_rotation(bi, q0 * Quaternion(Vector3(1, 0, 0), deg_to_rad(p.f[j - 1])))
		for j in [1, 2, 3]:
			var bi := skel.find_bone("thumb_0%d_%s" % [j, s])
			var q0 := skel.get_bone_pose_rotation(bi)
			skel.set_bone_pose_rotation(bi, q0 * Quaternion(Vector3(1, 0, 0), deg_to_rad(p.thumb[j - 1])))

func bw(skel: Skeleton3D, bone: String) -> Vector3:
	return (skel.global_transform * skel.get_bone_global_pose(skel.find_bone(bone))).origin

func run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	var root3 := Node3D.new()
	root.add_child(root3)
	var packed: PackedScene = load("res://%s_v10_wrinkle.glb" % char_name)
	var ch := packed.instantiate()
	root3.add_child(ch)
	var skel: Skeleton3D = find_node_of(ch, "Skeleton3D")
	# stop any autoplaying imported animation so it doesn't overwrite the test poses
	var st := [ch]
	while st.size() > 0:
		var nn: Node = st.pop_back()
		for cc in nn.get_children(): st.append(cc)
		if nn is AnimationPlayer:
			nn.autoplay = ""
			nn.stop()
			nn.active = false
	var body := find_body(ch)
	var stack := [ch]
	while stack.size() > 0:
		var n: Node = stack.pop_back()
		for c in n.get_children(): stack.append(c)
		if n is MeshInstance3D and n != body and not String(n.name).to_lower().contains("nail"):
			n.visible = false
	var skin_idx := 0
	for i in body.mesh.get_surface_count():
		var m := body.mesh.surface_get_material(i)
		if m and String(m.resource_name).contains("Skin") and not String(m.resource_name).contains("Face"):
			skin_idx = i
	var base = body.mesh.surface_get_material(skin_idx)
	var sm := ShaderMaterial.new()
	sm.shader = load("res://skin_wrinkle.gdshader")
	if base is BaseMaterial3D:
		if base.albedo_texture: sm.set_shader_parameter("albedo_tex", base.albedo_texture)
		sm.set_shader_parameter("base_tint", base.albedo_color)
	var img := Image.create(32, 1, false, Image.FORMAT_RF)
	var tex := ImageTexture.create_from_image(img)
	sm.set_shader_parameter("joint_flex", tex)
	if OS.get_cmdline_user_args().has("--off"): sm.set_shader_parameter("wrinkles_enabled", false)
	sm.set_shader_parameter("debug_mode", {"wrinkle": 0, "flex": 1, "slot": 2, "depth": 3, "palm": 4, "strain": 5}.get(mode, 0))
	body.set_surface_override_material(skin_idx, sm)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.3, 0.3, 0.32)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.55, 0.55, 0.58)
	e.ambient_light_energy = 0.7
	env.environment = e
	root3.add_child(env)
	var key := DirectionalLight3D.new()
	key.light_energy = 1.3
	root3.add_child(key)
	var cam := Camera3D.new()
	cam.fov = 24
	root3.add_child(cam)
	cam.current = true
	root.get_viewport().size = Vector2i(900, 700)

	var report := {}
	for pose in ["straight", "half", "bent"]:
		set_pose(skel, pose)
		var flex := {}
		var slot := 0
		for s in ["l", "r"]:
			for f in ["thumb", "index", "middle", "ring", "pinky"]:
				for j in [1, 2, 3]:
					slot += 1
					var bi := skel.find_bone("%s_0%d_%s" % [f, j, s])
					var fl := twist_x(skel.get_bone_rest(bi).basis.get_rotation_quaternion().inverse() * skel.get_bone_pose_rotation(bi))
					img.set_pixel(slot, 0, Color(fl, 0, 0))
					if s == "r": flex["%s_0%d_%s" % [f, j, s]] = snappedf(rad_to_deg(fl), 0.1)
		tex.update(img)
		report[pose] = flex
		var bi0 := skel.find_bone("index_01_r")
		print("POSEDBG ", pose, " pose_rot=", skel.get_bone_pose_rotation(bi0), " rest_rot=", skel.get_bone_rest(bi0).basis.get_rotation_quaternion(), " global=", skel.get_bone_global_pose(bi0).basis.get_rotation_quaternion())
		for view in ["palm", "palm34", "inner"]:
			var hw := bw(skel, "hand_r")
			var mcp := bw(skel, "middle_01_r")
			var fwd := (mcp - hw).normalized()
			var across := (bw(skel, "index_01_r") - bw(skel, "pinky_01_r")).normalized()
			var nrm := fwd.cross(across).normalized()
			var pc := (hw + mcp) * 0.5
			if (bw(skel, "thumb_03_r") - pc).dot(nrm) < 0: nrm = -nrm
			var palm := nrm
			var c := Vector3.ZERO
			var cnt := 0
			for f in ["index", "middle", "ring", "pinky"]:
				for j in [1, 2, 3]:
					c += bw(skel, "%s_0%d_r" % [f, j])
					cnt += 1
			c /= cnt
			var pos := c + palm * 0.32
			if view == "palm34": pos = c + palm * 0.24 + across * 0.18 - fwd * 0.05
			if view == "inner": pos = c + palm * 0.22 - fwd * 0.22 + across * 0.10
			cam.global_position = pos
			cam.look_at(c, Vector3.UP if abs(palm.dot(Vector3.UP)) < 0.9 else fwd)
			var kl := c + (pos - c).normalized() * 0.3 + Vector3(0, 0.35, 0) + across * 0.25
			key.global_position = kl
			key.look_at(c, Vector3.UP if abs((c - kl).normalized().dot(Vector3.UP)) < 0.9 else Vector3.FORWARD)
			for k in 4: await process_frame
			await RenderingServer.frame_post_draw
			var im := root.get_viewport().get_texture().get_image()
			var path := "%s/%s_%s_%s_%s.png" % [out_dir, char_name, mode, pose, view]
			im.save_png(path)
			print("RENDERED ", path)
	var f := FileAccess.open("%s/%s_%s_report.json" % [out_dir, char_name, mode], FileAccess.WRITE)
	f.store_string(JSON.stringify(report, " "))
	f.close()
	quit()
