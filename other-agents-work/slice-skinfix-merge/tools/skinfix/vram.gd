extends SceneTree
## VRAM probe: all four leads side by side under a sun, report video/texture/buffer memory after 30 frames.
var f := 0
func _process(_d: float) -> bool:
	f += 1
	if f == 2:
		var sun := DirectionalLight3D.new()
		get_root().add_child(sun)
		sun.rotation_degrees = Vector3(-50, 30, 0)
		var cam := Camera3D.new()
		get_root().add_child(cam)
		cam.look_at_from_position(Vector3(0, 1.2, 6), Vector3(0, 1, 0))
		var x := -2.4
		for h in ["jules", "mara", "theo", "gus"]:
			var hm := HeroModel.new()
			hm.set("hero", h)
			get_root().add_child(hm)
			hm.call("build")
			hm.position.x = x
			x += 1.6
	if f == 40:
		var rs := RenderingServer
		print("VRAM video_mb=%.1f texture_mb=%.1f buffer_mb=%.1f draw_calls=%d prims=%d" % [rs.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0, rs.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0, rs.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0, rs.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), rs.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		return true
	return false
