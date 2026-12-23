extends SceneTree
func _initialize():
	var e := Environment.new()
	for n in ["tonemap_mode","tonemap_exposure","tonemap_white","tonemap_agx_white","tonemap_agx_contrast","ambient_light_sky_contribution","adjustment_contrast","adjustment_saturation","adjustment_brightness"]:
		print("ENVPROP ", n, " = ", e.get(n))
	quit()
