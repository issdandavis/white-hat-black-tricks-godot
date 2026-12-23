extends SceneTree
var f := 0; var cam: Camera3D
func _initialize():
	var rt := Node3D.new(); get_root().add_child(rt)
	var b := MeshInstance3D.new(); b.mesh = BoxMesh.new(); rt.add_child(b); b.position = Vector3(0, 1, 0)
	var j = (load("res://jules.glb") as PackedScene).instantiate(); rt.add_child(j); j.position = Vector3(0, 0, 1.2)
	var l := DirectionalLight3D.new(); rt.add_child(l)
	cam = Camera3D.new(); rt.add_child(cam); cam.fov = 26; cam.current = true
	if OS.get_environment("SZ") != "": get_root().size = Vector2i(360, 540)
func _process(_d):
	f += 1
	if f == 2: cam.look_at_from_position(Vector3(4.6, 1.15, 0), Vector3(0, 1.1, 0))
	if f == 8:
		get_root().get_texture().get_image().save_png("res://dive_shots/camdbg%s.png" % OS.get_environment("SZ")); return true
	return false
