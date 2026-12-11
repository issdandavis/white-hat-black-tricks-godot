extends Control
var sim: ArcadeSim
func _process(_d: float) -> void:
	queue_redraw()
func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color("#120A1E"))
	if sim == null:
		return
	var o: Dictionary = sim.observe()
	draw_circle(Vector2(240, 135), 40, Color("#FFCC40") if o["lit"] else Color("#4B3B62"))
	draw_string(ThemeDB.fallback_font, Vector2(0, 30), "SCORE %d" % int(o["score"]), HORIZONTAL_ALIGNMENT_CENTER, 480, 16, Color("#FF3D6B"))
