extends SceneTree
func _init():
	for i in XRServer.get_interface_count():
		print("XR iface ", XRServer.get_interface(i).get_name())
	print("classes ", ClassDB.class_exists("OpenXRInterface"), ClassDB.class_exists("XROrigin3D"), ClassDB.class_exists("XRCamera3D"), ClassDB.class_exists("XRController3D"), ClassDB.class_exists("XRHandModifier3D"), ClassDB.class_exists("XRNode3D"))
	quit()
