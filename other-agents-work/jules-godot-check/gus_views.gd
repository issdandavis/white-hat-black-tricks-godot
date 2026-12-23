extends SceneTree
# Gus* three-view check (Forward+), same camera rules as tools_inbox/three_views_ref/three_views.gd:
#   first  = the player's eyes (1.68 m) looking at Gus 2.2 m ahead, FOV 90
#   second = Gus's own eyes (+0.12 m forward) looking back at the player, FOV 65: checks that his cap visor / mustache don't fill the view
#   third  = a chase camera 4.5 m behind and 1.4 m above the player's head, player 3 m from Gus, FOV 65
# Also a night sodium-lamp portrait. env: OUT prefix. A grey capsule stands in for the player.
var j: Node3D; var skel: Skeleton3D; var ap: AnimationPlayer; var cam: Camera3D; var idx := -1; var wait := 0
var shots := ["first", "second", "third", "night"]
var sun: DirectionalLight3D; var env: Environment; var lamp: OmniLight3D
func _all(n: Node, t: String) -> Array:
	var r := []
	if n.is_class(t): r.append(n)
	for c in n.get_children(): r += _all(c, t)
	return r
func _initialize() -> void:
	var rt := Node3D.new(); get_root().add_child(rt)
	j = (load("res://gus.glb") as PackedScene).instantiate(); rt.add_child(j)
	skel = _all(j, "Skeleton3D")[0]; ap = _all(j, "AnimationPlayer")[0]
	ap.play("gus_idle_relaxed"); ap.seek(2.5, true); ap.pause()
	j.rotation_degrees.y = 0.0   # Gus faces +Z
	var pl := MeshInstance3D.new(); var cm := CapsuleMesh.new(); cm.radius = 0.25; cm.height = 1.75; pl.mesh = cm; rt.add_child(pl)
	pl.position = Vector3(0, 0.875, 3.0); var pm := StandardMaterial3D.new(); pm.albedo_color = Color(0.35, 0.36, 0.4); pl.material_override = pm
	sun = DirectionalLight3D.new(); rt.add_child(sun); sun.shadow_enabled = true; sun.light_energy = 1.6; sun.rotation_degrees = Vector3(-40, 30, 0)
	sun.light_color = Color(1.0, 0.97, 0.9)
	env = Environment.new(); var we := WorldEnvironment.new(); we.environment = env; rt.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.55, 0.75, 0.98); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.8, 0.87, 1.0); env.ambient_light_energy = 0.5
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.05; env.ssao_enabled = true
	var fl := MeshInstance3D.new(); var plm := PlaneMesh.new(); plm.size = Vector2(30, 30); fl.mesh = plm; rt.add_child(fl)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.45, 0.44, 0.42); fl.material_override = fm
	lamp = OmniLight3D.new(); rt.add_child(lamp); lamp.position = Vector3(1.2, 3.6, 1.2); lamp.omni_range = 9.0; lamp.light_color = Color(1.0, 0.72, 0.38); lamp.light_energy = 0.0; lamp.shadow_enabled = true
	cam = Camera3D.new(); rt.add_child(cam); cam.current = true; cam.near = 0.05
func _eye() -> Vector3:
	var a := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("eye.L")).origin
	var b := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("eye.R")).origin
	return (a + b) * 0.5
func _setv(n: String) -> void:
	var head := _eye()
	var p_eye := Vector3(0, 1.68, 2.2)
	if n == "first":
		cam.fov = 90.0; cam.look_at_from_position(p_eye, head + Vector3(0, -0.25, 0))
	elif n == "second":
		cam.fov = 65.0; cam.look_at_from_position(head + Vector3(0, 0, 0.12), Vector3(0, 1.5, 3.0))
	elif n == "third":
		var ph := Vector3(0, 1.6, 3.0); cam.fov = 65.0
		cam.look_at_from_position(ph + Vector3(0, 1.4, 4.5), ph + Vector3(0, 0, -1.0))
	else:
		sun.light_energy = 0.05; env.background_color = Color(0.03, 0.04, 0.07); env.ambient_light_energy = 0.12; lamp.light_energy = 3.0
		cam.fov = 35.0; cam.look_at_from_position(head + Vector3(0.35, 0.05, 1.3), head + Vector3(0, -0.05, 0))
func _process(_d: float) -> bool:
	if wait > 0:
		wait -= 1
		if wait == 0: get_root().get_texture().get_image().save_png("res://out_gusview_%s.png" % shots[idx])
		return false
	idx += 1
	if idx >= shots.size(): return true
	_setv(shots[idx]); wait = 6
	return false
