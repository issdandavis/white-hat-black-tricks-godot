extends SceneTree
# Face lineup: Jules, Mara, Theo, front + 3/4 + profile, neutral light, same camera distance. OUT env = file tag. Also writes black-silhouette shots.
var chars := ["jules", "mara", "theo"]; var views := [0.0, 40.0, 90.0]; var ci := 0; var vi := 0; var frames := 0
var rt: Node3D; var cur: Node3D; var cam: Camera3D; var eye := Vector3.ZERO; var SIL := false
func _all(n: Node, cls: String) -> Array:
	var out := []
	if n.is_class(cls): out.append(n)
	for c in n.get_children(): out += _all(c, cls)
	return out
func _initialize() -> void:
	SIL = OS.get_environment("SIL") == "1"
	rt = Node3D.new(); get_root().add_child(rt)
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.fov = 14
	var sun := DirectionalLight3D.new(); rt.add_child(sun); sun.rotation_degrees = Vector3(-25, 20, 0); sun.light_energy = 1.2
	var we := WorldEnvironment.new(); var env := Environment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.82, 0.84, 0.88) if SIL else Color(0.45, 0.47, 0.52)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_load()
func _load() -> void:
	if cur: cur.queue_free()
	var C: String = chars[ci]; var P := C.capitalize()
	cur = (load("res://%s.glb" % C) as PackedScene).instantiate(); rt.add_child(cur)
	var ap: AnimationPlayer = _all(cur, "AnimationPlayer")[0]; ap.stop()
	frames = 0
func _process(_d: float) -> bool:
	frames += 1
	var C: String = chars[ci]; var P := C.capitalize()
	if frames == 2:
		for mi in _all(cur, "MeshInstance3D"):
			if String(mi.name).begins_with(P + "_Eye_L"): eye = mi.global_transform * mi.get_aabb().get_center()
			if SIL:
				var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(0.03, 0.03, 0.04); m.cull_mode = BaseMaterial3D.CULL_DISABLED
				mi.material_override = m
		var a := deg_to_rad(views[vi]); var c := Vector3(0, eye.y - 0.05, 0)
		cam.position = c + Vector3(sin(a) * 1.6, 0, cos(a) * 1.6); cam.look_at(c)
	if frames == 5:
		get_root().get_texture().get_image().save_png("res://lineup_%s_%s_%s_%d.png" % [OS.get_environment("OUT"), "sil" if SIL else "col", C, vi])
		vi += 1; frames = 1
		if vi >= views.size():
			vi = 0; ci += 1
			if ci >= chars.size(): return true
			_load()
	return false
