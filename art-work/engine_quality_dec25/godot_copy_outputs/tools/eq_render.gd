extends SceneTree
## engine_quality_dec25: before/after character renders. Usage:
##   godot --path . --script tools/eq_render.gd -- --tag=before [--hour=15] [--rig=0] [--chars=jules,mara]
var tag := "before"
var hour := 15.0
var rig_on := false
var out_dir := "/workspace/college-hacker-game/art-work/engine_quality_dec25/renders"
var chars := ["jules", "mara"]

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tag="): tag = a.trim_prefix("--tag=")
		if a.begins_with("--hour="): hour = float(a.trim_prefix("--hour="))
		if a == "--rig=1": rig_on = true
		if a.begins_with("--chars="): chars = Array(a.trim_prefix("--chars=").split(","))
	call_deferred("_run")

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _snap(name: String) -> void:
	await _frames(24)
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var p := "%s/%s_%s.png" % [out_dir, tag, name]
	img.save_png(p)
	print("SAVED ", p)

func _bone(sk: Skeleton3D, b: String) -> Vector3:
	var i := sk.find_bone(b)
	return sk.global_transform * sk.get_bone_global_pose(i).origin

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	root.size = Vector2i(1280, 720)
	print("ADAPTER ", RenderingServer.get_video_adapter_name(), " method ", RenderingServer.get_current_rendering_method())
	var main: Node = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await _frames(10)
	var clock = main.get("clock")
	clock.paused = true
	clock.minute = hour * 60.0
	clock.apply()
	clock.set_quality("high")
	var vp := root
	print("VP msaa=", vp.msaa_3d, " taa=", vp.use_taa, " fxaa=", vp.screen_space_aa, " scale3d=", vp.scaling_3d_scale, " ssao=", clock.env.ssao_enabled, " sdfgi=", clock.env.sdfgi_enabled, " ssil=", clock.env.ssil_enabled, " tonemap=", clock.env.tonemap_mode)
	var player = main.get("player")
	var pm = player.get("model")
	print("PLAYER MODEL ", pm, " hero=", pm.get("hero") if pm else null)
	var rig = null
	if ResourceLoader.exists("res://scripts/character_light_rig.gd"):
		rig = load("res://scripts/character_light_rig.gd").new()
		main.add_child(rig)
	var models := {}
	models["jules"] = pm
	var mara = load("res://scripts/person.gd").create({"hero": "mara"})
	main.add_child(mara)
	mara.build()
	models["mara"] = mara
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.current = true
	var base_pos: Vector3 = player.global_position
	print("PLAYER POS ", base_pos)
	for c in chars:
		var m = models[c]
		if c == "mara":
			mara.global_position = base_pos
			pm.visible = false
		else:
			pm.visible = true
			mara.visible = false
		m.visible = true
		await _frames(5)
		m.animate(0.0, 0.0)
		await _frames(3)
		var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]
		var head := _bone(sk, "head")
		# facing: from head bone to the eye midpoint, flattened
		var eyes := []
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			if String(mi.name).begins_with(c.capitalize() + "_Eye"):
				eyes.append((mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb().get_center())
		var fwd := Vector3.FORWARD
		if eyes.size() > 0:
			var ec := Vector3.ZERO
			for e in eyes: ec += e
			ec /= eyes.size()
			fwd = ec - head
			fwd.y = 0
			fwd = fwd.normalized()
			head = ec
		print(c, " head/eye ", head, " fwd ", fwd, " eyes ", eyes.size())
		var side := fwd.cross(Vector3.UP).normalized()
		if rig:
			rig.call("setup_for", m, cam)
			rig.call("set_enabled", rig_on)
		# face close-up, 3/4 view, 50 mm-ish
		cam.fov = 28.0
		var fdir := (fwd * 0.86 + side * 0.5).normalized()
		cam.look_at_from_position(head + fdir * 0.85 + Vector3(0, 0.03, 0), head + Vector3(0, -0.03, 0), Vector3.UP)
		if rig and rig_on: rig.call("update_rig")
		await _snap(c + "_face")
		# medium shot, front 3/4
		cam.fov = 35.0
		var target := head + Vector3(0, -0.38, 0)
		var mdir := (fwd * 0.9 + side * 0.35).normalized()
		cam.look_at_from_position(target + mdir * 2.3 + Vector3(0, 0.1, 0), target, Vector3.UP)
		if rig and rig_on: rig.call("update_rig")
		await _snap(c + "_medium")
		if c == "mara":
			mara.visible = false
	print("DONE")
	quit()
