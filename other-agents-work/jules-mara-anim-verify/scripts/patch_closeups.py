p = "/workspace/jules-mara-anim-verify/godot_proj/verify_and_render.gd"
s = open(p).read()
start = s.index("func _render_hand_closeups()")
s = s[:start] + r'''func _render_hand_closeups() -> void:
	# Fixed, hand-framed cameras chosen so fingers, gaps and thumbs read clearly.
	var shots := [
		# name, who, clip, t, props, cam_pos, look_at
		["hands_01_jules_gesture", "jules", "talk_excited_explain", 0.28, "floor"],
		["hands_02_mara_wave",     "mara",  "wave_greet",           0.45, "floor"],
		["hands_03_jules_typing",  "jules", "type_laptop_desk",     0.35, "desk"],
		["hands_04_mara_phone",    "mara",  "check_phone_stand",    0.40, "floor"],
	]
	for sh in shots:
		_clear_props()
		await get_tree().process_frame
		_add_studio_floor()
		var who: String = sh[1]
		jules_node.visible = (who == "jules")
		mara_node.visible = (who == "mara")
		for n in [jules_node, mara_node]:
			n.position = Vector3.ZERO
			n.rotation_degrees = Vector3.ZERO
		if sh[4] == "desk":
			_add_chair(0.0, -0.05, 0.0)
			_add_desk_with_laptop(0.0, 0.56)
		var node: Node3D = jules_node if who == "jules" else mara_node
		var anim = jules_anim if who == "jules" else mara_anim
		anim.seek_pose(sh[2], sh[3])
		await get_tree().process_frame
		var target: Vector3
		var view_dir: Vector3
		var dist: float
		match String(sh[0]):
			"hands_01_jules_gesture":
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.5)
				view_dir = Vector3(-0.35, 0.85, 0.55).normalized()   # from above / outside, looking down on the back of the hand
				dist = 0.40
			"hands_02_mara_wave":
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.45)
				view_dir = Vector3(-0.25, 0.15, 1.0).normalized()    # from the front, palm side
				dist = 0.42
			"hands_03_jules_typing":
				target = (_bone_world(node, "middle_01_l") + _bone_world(node, "middle_01_r")) * 0.5
				view_dir = Vector3(0.75, 0.95, -0.55).normalized()   # from front-side above, over the laptop
				dist = 0.70
			_:
				target = _bone_world(node, "middle_01_r").lerp(_bone_world(node, "middle_03_r"), 0.4)
				view_dir = Vector3(-0.9, 0.45, 0.55).normalized()
				dist = 0.40
		cam.fov = 30.0
		cam.position = target + view_dir * dist
		cam.look_at(target, Vector3.UP)
		await _capture("/workspace/jules-mara-anim-verify/renders/%s.png" % sh[0])
	cam.fov = 38.0
'''
open(p, "w").write(s)
print("ok")
