extends "res://vr_diag.gd"

func _flat() -> void:
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode cull_disabled; void fragment(){ vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX))); float d = 0.35 + 0.65 * max(dot(n, normalize(vec3(-0.4, 0.6, 0.7))), 0.0); ALBEDO = vec3(0.8, 0.55, 0.4) * d; }"
	var sm := ShaderMaterial.new()
	sm.shader = sh
	for e in _mats(jules_root) + _mats(mara_root):
		e[0].set_surface_override_material(e[1], sm)

func _run_renders() -> void:
	_flat()
	await _hand1()
	await _snap("flat_hand1.png")
	# smooth normal shading, same diffuse, no textures
	var sh2 := Shader.new()
	sh2.code = "shader_type spatial; render_mode cull_disabled; void fragment(){ vec3 n = normalize(NORMAL); float d = 0.35 + 0.65 * max(dot(n, normalize(vec3(-0.4, 0.6, 0.7))), 0.0); ALBEDO = vec3(0.8, 0.55, 0.4) * d; }"
	var sm2 := ShaderMaterial.new()
	sm2.shader = sh2
	for e in _mats(jules_root) + _mats(mara_root):
		e[0].set_surface_override_material(e[1], sm2)
	await _hand1()
	await _snap("smooth_clay_hand1.png")
	get_tree().quit()
