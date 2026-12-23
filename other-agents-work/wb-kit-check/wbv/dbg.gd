extends Node
func _ready():
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.instance_count = 1
	var rot := Basis(Vector3.UP, deg_to_rad(30.0)).scaled(Vector3.ONE * 2.0)
	var t := Transform3D(rot, Vector3(1, 2, 3))
	print("want ", t)
	print("tscn floats rows: ", rot.x, rot.y, rot.z)
	var a := PackedFloat32Array([rot.x.x, rot.y.x, rot.z.x, 1.0, rot.x.y, rot.y.y, rot.z.y, 2.0, rot.x.z, rot.y.z, rot.z.z, 3.0])  # matrix rows
	mm.buffer = a
	print("rows layout -> ", mm.get_instance_transform(0))
	var b := PackedFloat32Array([rot.x.x, rot.x.y, rot.x.z, 1.0, rot.y.x, rot.y.y, rot.y.z, 2.0, rot.z.x, rot.z.y, rot.z.z, 3.0])  # basis columns
	mm.buffer = b
	print("cols layout -> ", mm.get_instance_transform(0))
	get_tree().quit()
