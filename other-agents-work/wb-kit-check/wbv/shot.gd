## Verification screenshot: Graphy 2's valley (terrain, sky, scatter) + every world_build chunk, one camera.
## Scene script; args after `--`: <out.png> <mood 0|1|2> <cam x> <cam above ground> <cam z> <look x> <look above ground> <look z>
## Needs a real renderer (xvfb + software Vulkan). Never edits anything.
extends Node

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var out := a[0] if a.size() > 0 else "/tmp/wb_kit_verify.png"
	var mood := int(a[1]) if a.size() > 1 else 1
	var cam_p := Vector3(float(a[2]), float(a[3]), float(a[4])) if a.size() > 4 else Vector3(-140, 6, 190)
	var look_p := Vector3(float(a[5]), float(a[6]), float(a[7])) if a.size() > 7 else Vector3(-185, 1, 140)
	var t0 := Time.get_ticks_msec()
	var world: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	world.set("spawn_props", false)        # the world_build chunks place the sign, bridge and lamps
	world.set("placeholder_town", false)   # and the town blocks come from world_build too
	get_tree().root.add_child(world)
	var man: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world_build/EXPORT_MANIFEST.json"))
	var holder := Node3D.new()
	holder.name = "WorldBuildChunks"
	world.add_child(holder)
	var errs := 0
	for c in man["chunks"]:
		var ps := load("res://" + String(c["scene"])) as PackedScene
		if ps == null:
			errs += 1
			continue
		holder.add_child(ps.instantiate())
	var hm: Object = world.get("heightmap")
	var cam: Camera3D = world.get_node("Camera")
	cam.set_process(false)
	var light: Node = world.get_node("WorldLighting")
	light.set("mood", mood)
	cam.fov = 64
	cam.global_position = Vector3(cam_p.x, float(hm.call("height_at", cam_p.x, cam_p.z)) + cam_p.y, cam_p.z)
	cam.look_at(Vector3(look_p.x, float(hm.call("height_at", look_p.x, look_p.z)) + look_p.y, look_p.z), Vector3.UP)
	for k in 14:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out)
	print("WBV_SHOT ", JSON.stringify({"out": out, "chunks": man["chunks"].size(), "chunk_load_errors": errs, "mood": mood,
		"prims": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		"draws": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"ms": Time.get_ticks_msec() - t0}))
	get_tree().quit(1 if errs > 0 else 0)
