extends Node
class W extends CharacterBody3D:
	var hint := {}
	func get_camera_hint() -> Dictionary:
		return hint
func _ready() -> void:
	var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(200,1,200); cs.shape = bs; fl.add_child(cs); fl.position.y = -0.5; add_child(fl)
	var w := W.new(); var c2 := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); c2.shape = cap; c2.position.y = 0.9; w.add_child(c2); add_child(w)
	var rig := CameraRig.new(); rig.use_builtin_input = false; add_child(rig); rig.attach(w, {"yaw": 0.0, "pitch": -0.2})
	for i in 5:
		await get_tree().physics_frame
		print("f", i, " sh=", rig.cur["shoulder"], " clear=", rig._clear_side, " hit=", rig.arm.get_hit_length(), " arm=", rig.cur["arm"])
	w.hint = {"climbing": true, "wall_normal": Vector3(0, 0, -1)}
	for i in 60:
		await get_tree().physics_frame
		if i % 10 == 0: print("climb yaw=", rig.yaw, " idle=", rig._look_idle, " mode=", rig.mode)
	w.hint = {"climbing": false}
	await get_tree().physics_frame
	rig.set_mode("first_person"); rig.pitch = 1.2
	for i in 10: await get_tree().physics_frame
	rig.set_mode("ots")
	for i in 40:
		await get_tree().physics_frame
		if i % 8 == 0: print("pitch=", rig.pitch)
	var sb := StaticBody3D.new(); var c3 := CollisionShape3D.new(); var b3 := BoxShape3D.new(); b3.size = Vector3(8, 6, 0.3); c3.shape = b3; sb.add_child(c3); add_child(sb); sb.global_position = Vector3(0, 1.5, 5)
	rig.pose_orbit(Vector3(0, 1.4, 0), 0.0, -0.3, 9.0, 60.0)
	for i in 4:
		await get_tree().physics_frame
		print("pose cam=", rig.camera.global_position, " pivot=", rig.global_position, " arm=", rig.arm.spring_length, " hit=", rig.arm.get_hit_length(), " mask=", rig.arm.collision_mask, " cur=", rig.cur["arm"], " framing=", rig.framing.get("kind"))
	get_tree().quit()
