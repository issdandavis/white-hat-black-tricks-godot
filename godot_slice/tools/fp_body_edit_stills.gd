extends SceneTree
## Dec 20 first-person self view + self edit proof stills -> renders/fp_body_edit/*.png
## Run (software Vulkan): VK_ICD_FILENAMES=... timeout 1500 xvfb-run -a godot --path . --rendering-driver vulkan \
##     --resolution 1280x720 -s res://tools/fp_body_edit_stills.gd -- --loop
const MAIN_SCENE := "res://scenes/main.tscn"
const OUT := "res://renders/fp_body_edit/"
var m: Node
var fp

func _initialize() -> void:
	_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await process_frame

func _save(fname: String) -> void:
	await RenderingServer.frame_post_draw
	await _frames(2)
	await RenderingServer.frame_post_draw
	print("FP_STILL dbg ", fname, " head_scale ", fp._head_scale(), " hidden_draws ", fp.stats.get("head_hidden_draws", 0), " fp_on ", fp.fp_on, " cam ", fp.fp_cam.global_position, " eye ", fp.eye_position(), " yaw ", m.player.yaw, " model fwd ", fp.model.global_transform.basis.z, " look ", -fp.fp_cam.global_transform.basis.z)
	var img := root.get_viewport().get_texture().get_image()
	var err := img.save_png(ProjectSettings.globalize_path(OUT + fname))
	print("FP_STILL %s err=%d %dx%d" % [fname, err, img.get_width(), img.get_height()])

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("player") != null and cs.get("fp_body") != null:
			m = cs
			break
	if m == null:
		print("FP_STILLS no main")
		quit(1)
		return
	await _frames(90)
	fp = m.fp_body
	fp._find_model()
	var p: CharacterBody3D = m.player
	# stand on open street (Front St) so looking down shows the body, not the bed
	p.global_position = Vector3(140.0, 2.5, 9.5)
	p.velocity = Vector3.ZERO
	await _frames(60)
	# 1. first person, looking ahead
	fp.set_fp(true)
	fp.fp_pitch = -0.1
	await _frames(10)
	await _save("01_fp_ahead.png")
	# 2. looking at own hands: raise both arms forward
	var bones: Dictionary = fp.edits["bones"]
	bones["upperarm_l"] = {"rot": [-75.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones["upperarm_r"] = {"rot": [-75.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones["lowerarm_l"] = {"rot": [-35.0, 0.0, 35.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones["lowerarm_r"] = {"rot": [-35.0, 0.0, -35.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	fp.edits["hands"]["l"]["pose"] = "ml_open_palm"
	fp.edits["hands"]["r"]["curl"] = [0.6, 0.6, 0.6, 0.6]
	fp._commit()
	fp.fp_pitch = -0.45
	await _frames(10)
	await _save("02_fp_own_hands.png")
	# 3. looking straight down: chest, stomach, legs and feet from above (Fallout-style), no chin band
	fp.reset_edits()
	fp.fp_pitch = fp.down_limit()
	await _frames(12)
	print("FP_STILL look_down pitch ", fp.fp_pitch, " cam ", fp.fp_cam.global_position, " eye ", fp.eye_position(), " chest ", fp._bone_pos("spine_03"), " foot ", fp._bone_pos("foot_l"))
	await _save("03_fp_look_down_body.png")
	# 4. edit HUD with a part selected, while walking — touch buttons on the left, clear of the body
	fp.set_edit(true)
	for i in fp.parts.size():
		if fp.parts[i]["id"] == "index_r":
			fp.select_part(i)
	fp.adjust(4.0)
	fp.cycle_channel(0)
	fp.fp_pitch = fp.down_limit()  # same straight-down pitch as 03 so chest, legs, feet and board are in frame
	Input.action_press("move_forward")
	await _frames(40)
	var p0 := p.global_position
	await _frames(30)
	print("FP_STILL moved while editing: %.2f m" % p0.distance_to(p.global_position))
	Input.action_release("move_forward")
	await _save("04_edit_hud_finger_selected.png")
	# 5. VR player / creative: first person with own hands raised into view + live mirror + makeup
	var bones2: Dictionary = fp.edits["bones"]
	bones2["upperarm_l"] = {"rot": [-70.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones2["upperarm_r"] = {"rot": [-70.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones2["lowerarm_l"] = {"rot": [-30.0, 0.0, 30.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	bones2["lowerarm_r"] = {"rot": [-30.0, 0.0, -30.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
	fp.edits["hands"]["l"]["pose"] = "ml_open_palm"
	fp.edits["hands"]["r"]["curl"] = [0.5, 0.5, 0.5, 0.5]
	fp._commit()
	fp.fp_pitch = -0.5
	for i in fp.parts.size():
		if fp.parts[i]["id"] == "lips":
			fp.select_part(i)
	fp.adjust(8.0)
	fp.set_mirror(true)
	await _frames(20)
	await _save("06_vr_creative_first_person.png")
	# 6. mirror while STILL in first-person / VR view (makeup live) — do not drop to third person
	# keep arms raised so the main view stays embodied (hands visible) beside the live mirror
	fp.fp_pitch = -0.35
	fp.set_edit(true)
	for i in fp.parts.size():
		if fp.parts[i]["id"] == "lips":
			fp.select_part(i)
	fp.adjust(8.0)
	await _frames(16)
	await _save("07_mirror_face.png")
	var mimg: Image = fp.mirror_vp.get_texture().get_image()
	mimg.flip_x()
	print("FP_STILL mirror viewport err=%d fp_on=%s" % [mimg.save_png(ProjectSettings.globalize_path(OUT + "07b_mirror_viewport.png")), str(fp.fp_on)])
	fp.set_mirror(false)
	# 7. out-of-body fly-around while editing: headless viewpoint (no head/body attached to the cam)
	fp.set_edit(true)
	fp.set_oob(true)
	await _frames(10)
	print("FP_STILL oob cam ", fp.oob_cam.global_position, " body ", p.global_position, " children_on_cam ", fp.oob_cam.get_child_count())
	await _save("08_out_of_body_flyaround.png")
	fp.set_oob(false)
	fp.set_edit(false)
	fp.set_fp(false)
	await _frames(10)
	await _save("05_back_to_third_person.png")
	print("FP_STILLS done")
	quit(0)
