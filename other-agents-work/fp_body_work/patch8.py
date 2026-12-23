p='/workspace/college-hacker-game/godot_slice/tools/fp_body_edit_stills.gd'
s=open(p).read()
a='''	fp.set_fp(false)
	await _frames(10)
	await _save("05_back_to_third_person.png")'''
assert s.count(a)==1
s=s.replace(a,'''	# 5. VR player / full dive creative view: first person, edit HUD, makeup selected, mirror live on the right
	fp.fp_pitch = -0.35
	for i in fp.parts.size():
		if fp.parts[i]["id"] == "lips":
			fp.select_part(i)
	fp.adjust(8.0)
	fp.set_mirror(true)
	await _frames(20)
	await _save("06_vr_creative_first_person.png")
	# 6. mirror view framed on the face and upper body, with makeup applied
	fp.set_edit(false)
	fp.set_fp(false)
	await _frames(10)
	await _save("07_mirror_face.png")
	var mimg := fp.mirror_vp.get_texture().get_image()
	mimg.flip_x()
	print("FP_STILL mirror viewport err=%d" % mimg.save_png(ProjectSettings.globalize_path(OUT + "07b_mirror_viewport.png")))
	fp.set_mirror(false)
	# 7. out-of-body fly-around while editing: whole body with head, seen from outside
	fp.set_edit(true)
	fp.set_oob(true)
	await _frames(10)
	await _save("08_out_of_body_flyaround.png")
	fp.set_oob(false)
	fp.set_edit(false)
	fp.set_fp(false)
	await _frames(10)
	await _save("05_back_to_third_person.png")''')
open(p,'w').write(s)
print('ok')
