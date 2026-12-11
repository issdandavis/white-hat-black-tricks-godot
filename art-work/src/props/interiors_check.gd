extends SceneTree
# Scratch check: the 4 interior cards behind glass on dark shopfronts at night, straight on and from a 35 degree angle (parallax on).
var frames := 0
func names_n() -> int: return ((OS.get_environment("CARDS") if OS.get_environment("CARDS") != "" else "a,b,c,d").split(",")).size()
var OUT_PREFIX := OS.get_environment("PREFIX")
var cams := []
func _quad(w: float, h: float) -> QuadMesh:
	var q := QuadMesh.new(); q.size = Vector2(w, h); return q
func _initialize() -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.05, 0.07, 0.14)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.25, 0.3, 0.5); env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new(); we.environment = env; get_root().add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-35, -25, 0); sun.light_energy = 0.35; sun.light_color = Color(0.6, 0.7, 1.0); get_root().add_child(sun)
	var names: Array = (OS.get_environment("CARDS") if OS.get_environment("CARDS") != "" else "laundromat,cafe,arcade,noodle").split(",")
	var N := names.size(); var lights := [Color(0.85, 1.0, 0.95), Color(1.0, 0.75, 0.45), Color(0.7, 0.55, 1.0), Color(1.0, 0.55, 0.3), Color(1.0, 0.7, 0.4), Color(1.0, 0.6, 0.8)]
	var sh := load("res://city/interior_card.gdshader") as Shader
	for i in N:
		var x0 := (i - (N - 1) / 2.0) * 4.4
		var brick := StandardMaterial3D.new(); brick.albedo_color = Color(0.18, 0.13, 0.12).lerp(Color(0.12, 0.14, 0.2), 0.5 * (i % 2)); brick.roughness = 0.9
		for part in [[Vector3(4.2, 1.1, 0.4), Vector3(x0, 0.55, 0)], [Vector3(4.2, 1.2, 0.4), Vector3(x0, 3.4, 0)], [Vector3(0.9, 1.7, 0.4), Vector3(x0 - 1.65, 1.95, 0)], [Vector3(0.9, 1.7, 0.4), Vector3(x0 + 1.65, 1.95, 0)]]:
			var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = part[0]; mi.mesh = bm; mi.position = part[1]; mi.material_override = brick; get_root().add_child(mi)
		# window frame
		var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.1, 0.1, 0.11); fm.metallic = 0.5; fm.roughness = 0.4
		for part in [[Vector3(2.5, 0.07, 0.12), Vector3(x0, 1.15, 0.12)], [Vector3(2.5, 0.07, 0.12), Vector3(x0, 2.8, 0.12)], [Vector3(0.07, 1.7, 0.12), Vector3(x0 - 1.2, 1.97, 0.12)], [Vector3(0.07, 1.7, 0.12), Vector3(x0 + 1.2, 1.97, 0.12)]]:
			var mf := MeshInstance3D.new(); var bm2 := BoxMesh.new(); bm2.size = part[0]; mf.mesh = bm2; mf.position = part[1]; mf.material_override = fm; get_root().add_child(mf)
		# the card, 0.8 m behind the pane, sized to fill the opening with a little margin
		var card := MeshInstance3D.new(); card.mesh = _quad(3.1, 1.55); card.position = Vector3(x0, 1.97, -0.8)
		var sm := ShaderMaterial.new(); sm.shader = sh; sm.set_shader_parameter("card", load("res://city/interiors/interior_%s_1024x512.png" % names[i])); sm.set_shader_parameter("parallax", 0.08)
		card.material_override = sm; get_root().add_child(card)
		# glass pane: a faint reflective sheet in front of the card
		var glass := MeshInstance3D.new(); glass.mesh = _quad(2.4, 1.65); glass.position = Vector3(x0, 1.95, 0.1)
		var gm := StandardMaterial3D.new(); gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; gm.albedo_color = Color(0.55, 0.7, 0.9, 0.10); gm.roughness = 0.05; gm.metallic = 0.0; gm.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
		glass.material_override = gm; get_root().add_child(glass)
		# spill of window light on the pavement
		var spill := OmniLight3D.new(); spill.position = Vector3(x0, 1.8, 1.6); spill.light_energy = 1.2; spill.omni_range = 5.0
		spill.light_color = lights[i % lights.size()]; get_root().add_child(spill)
	var floor_mi := MeshInstance3D.new(); floor_mi.mesh = _quad(40, 12); floor_mi.rotation_degrees = Vector3(-90, 0, 0); floor_mi.position = Vector3(0, 0, 4)
	var fl := StandardMaterial3D.new(); fl.albedo_color = Color(0.16, 0.16, 0.18); fl.roughness = 0.8; floor_mi.material_override = fl; get_root().add_child(floor_mi)
	var cam := Camera3D.new(); cam.fov = 52; get_root().add_child(cam); cam.current = true
	cams = [cam]
func _process(_d: float) -> bool:
	frames += 1
	var cam: Camera3D = cams[0]
	if frames == 1: cam.position = Vector3(0, 1.8, 13.5 + 2.2 * max(0, names_n() - 4)); cam.look_at(Vector3(0, 1.9, 0))
	if frames == 4:
		get_root().get_texture().get_image().save_png("res://props_shots/interiors_%sstraight.png" % OUT_PREFIX + ""); print("SHOT straight")
		cam.position = Vector3(-6.0, 1.7, 6.2); cam.look_at(Vector3(-2.2, 1.9, 0))
	if frames == 8:
		get_root().get_texture().get_image().save_png("res://props_shots/interiors_%sangled.png" % OUT_PREFIX + ""); print("SHOT angled")
		return true
	return false
