extends SceneTree
## scene_budget runtime capture (Godot 4). Loads each scene, waits for it to settle, walks the
## tree and writes node / light / shadow / mesh counts plus RenderingServer draw calls to JSON.
##
## Usage (run on a COPY of the project if you must not touch its .godot cache):
##   godot --path <project> --rendering-driver vulkan --script res://capture_counts.gd -- \
##       --out=/abs/path/counts.json --frames=240 res://scenes/main.tscn res://scenes/intro.tscn
## Scenes may also carry user args after the scene list; they are passed through unchanged.
## Output format: {"scenes": [{"scene", "nodes", "lights", "shadow_lights", ...}], "godot": ..., ...}

var scenes: Array = []
var out_path := "counts.json"
var settle_frames := 240
var results: Array = []
var passthrough: Array = []


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var seen_sep := false
	for a in args:
		if a.begins_with("--out="):
			out_path = a.substr(6)
		elif a.begins_with("--frames="):
			settle_frames = int(a.substr(9))
		elif a.begins_with("res://") and a.ends_with(".tscn") and not seen_sep:
			scenes.append(a)
		else:
			passthrough.append(a)
	if scenes.is_empty():
		scenes.append(ProjectSettings.get_setting("application/run/main_scene", ""))
	call_deferred("_run")


func _run() -> void:
	for s in scenes:
		var packed = load(s)
		if packed == null:
			results.append({"scene": s, "error": "cannot load"})
			continue
		var inst = packed.instantiate()
		root.add_child(inst)
		for i in settle_frames:
			await process_frame
		# make sure rendering stats include the last drawn frame
		await RenderingServer.frame_post_draw
		var r := _count(root)
		r["scene"] = s
		r["draw_calls"] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		r["objects_in_frame"] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)
		r["primitives"] = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		r["video_mem_mb"] = snappedf(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0, 0.1)
		r["texture_mem_mb"] = snappedf(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0, 0.1)
		results.append(r)
		print("SCENE_BUDGET ", JSON.stringify(r))
		root.remove_child(inst)
		inst.free()
		for i in 5:
			await process_frame
	var doc := {
		"scenes": results,
		"godot": Engine.get_version_info().get("string", ""),
		"renderer": RenderingServer.get_current_rendering_method(),
		"video_adapter": RenderingServer.get_video_adapter_name(),
		"settle_frames": settle_frames,
	}
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	if f == null:
		push_error("cannot write " + out_path)
		quit(3)
		return
	f.store_string(JSON.stringify(doc, "  ", true))
	f.close()
	print("SCENE_BUDGET_DONE ", out_path)
	quit(0)


func _count(n: Node) -> Dictionary:
	var c := {"nodes": 0, "lights": 0, "shadow_lights": 0, "mesh_instances": 0, "shadow_casters": 0,
		"multimesh_instances": 0, "multimesh_instances_total": 0, "visible_mesh_instances": 0,
		"surfaces": 0, "particles": 0, "decals": 0, "world_environments": 0}
	var stack: Array = [n]
	while not stack.is_empty():
		var x: Node = stack.pop_back()
		c["nodes"] += 1
		if x is Light3D:
			c["lights"] += 1
			if (x as Light3D).shadow_enabled:
				c["shadow_lights"] += 1
		if x is MeshInstance3D:
			var mi := x as MeshInstance3D
			c["mesh_instances"] += 1
			if mi.is_visible_in_tree():
				c["visible_mesh_instances"] += 1
			if mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				c["shadow_casters"] += 1
			if mi.mesh:
				c["surfaces"] += mi.mesh.get_surface_count()
		if x is MultiMeshInstance3D:
			var mm := x as MultiMeshInstance3D
			c["multimesh_instances"] += 1
			if mm.multimesh:
				c["multimesh_instances_total"] += mm.multimesh.instance_count
			if mm.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				c["shadow_casters"] += 1
		if x is GPUParticles3D or x is CPUParticles3D:
			c["particles"] += 1
		if x is Decal:
			c["decals"] += 1
		if x is WorldEnvironment:
			c["world_environments"] += 1
		for ch in x.get_children():
			stack.append(ch)
	return c
