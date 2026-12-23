extends SceneTree
func _initialize() -> void:
	call_deferred("_run")
func _run() -> void:
	var demo = load("res://scenes/ml_locomotion_skate_demo.tscn").instantiate()
	root.add_child(demo)
	demo.auto_step = false
	for i in range(6):
		await process_frame
	demo.switch_course(2, 0.3)
	for h in demo.find_children("*", "CanvasLayer", true, false):
		h.visible = false
	var st = demo.get_world_3d().direct_space_state
	for z in [9.3, 8.6, 8.0, 7.7, -7.5, -7.9, -8.4, -8.9]:
		var q = PhysicsRayQueryParameters3D.create(Vector3(13.4, 3, z), Vector3(13.4, -2, z))
		var hh = st.intersect_ray(q)
		print("ray z", z, " y=", hh.get("position").y, " ", hh.get("collider").name)
	demo.camera.global_position = Vector3(8.2, 1.5, -8.0)
	demo.camera.look_at(Vector3(13.4, 0.3, -8.0), Vector3.UP)
	for i in range(8):
		await process_frame
	root.get_viewport().get_texture().get_image().save_png("/workspace/ml-locomotion-skate/renders/top_ramp.png")
	demo.camera.global_position = Vector3(14.0, 16.0, -13.0)
	demo.camera.look_at(Vector3(14.0, 0.0, -13.01), Vector3.FORWARD)
	for i in range(8):
		await process_frame
	root.get_viewport().get_texture().get_image().save_png("/workspace/ml-locomotion-skate/renders/top_wall.png")
	quit()
