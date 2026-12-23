extends SceneTree
# Scratch check: the 3 mountain layers + rim masks load in Godot 4.7.2, wrap (shown twice side by side) and tint for golden hour.
var frames := 0
func _initialize() -> void:
	
	var r := Control.new(); r.size = Vector2(1152, 648); get_root().add_child(r)
	for pass_i in 2:
		var y0 := 10 + pass_i * 322
		var sky := TextureRect.new(); var g := Gradient.new(); var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_from = Vector2(0, 0); gt.fill_to = Vector2(0, 1)
		if pass_i == 0: g.colors = PackedColorArray([Color(0.35, 0.58, 0.88), Color(0.85, 0.9, 0.95)])
		else: g.colors = PackedColorArray([Color(0.27, 0.35, 0.6), Color(1.0, 0.72, 0.42)])
		sky.texture = gt; sky.position = Vector2(0, y0); sky.size = Vector2(1152, 310); sky.stretch_mode = TextureRect.STRETCH_SCALE; r.add_child(sky)
		var tints := [Color(1, 1, 1)] if pass_i == 0 else [Color(1.0, 0.8, 0.7), Color(1.0, 0.78, 0.65), Color(0.85, 0.62, 0.6)]
		for i in ["far", "mid", "near"]:
			var tr := TextureRect.new(); tr.texture = load("res://backdrops/mountains_%s_4096x512.png" % i); tr.position = Vector2(0, y0); tr.size = Vector2(1152, 310)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_SCALE
			tr.modulate = Color(1, 1, 1) if pass_i == 0 else tints[["far", "mid", "near"].find(i) % tints.size()]
			r.add_child(tr)
			if pass_i == 1:
				var rm := TextureRect.new(); rm.texture = load("res://backdrops/mountains_%s_rim_4096x512.png" % i); rm.position = Vector2(0, y0); rm.size = Vector2(1152, 310)
				rm.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; rm.stretch_mode = TextureRect.STRETCH_SCALE; rm.modulate = Color(1.0, 0.82, 0.45, 0.9)
				var mat := CanvasItemMaterial.new(); mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; rm.material = mat; r.add_child(rm)
func _process(_d: float) -> bool:
	frames += 1
	if frames == 5:
		get_root().get_texture().get_image().save_png("res://props_shots/mountains_check.png"); print("SHOT mountains")
		return true
	return false
