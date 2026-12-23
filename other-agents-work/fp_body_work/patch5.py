p='/workspace/college-hacker-game/godot_slice/scripts/fp_body_edit.gd'
s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
rep('''	var pos := eye
	var chest := _bone_pos("spine_03")
	var neck := _bone_pos("neck_01")
	var anchor := neck.lerp(chest, 0.35)
	var hit := _sphere_cast(anchor, pos, CAM_RADIUS)
	if float(hit["safe"]) < 1.0:
		pos = anchor.lerp(pos, float(hit["safe"]))
		stats["cam_pullbacks"] += 1
''','''	# Look out of the eyes: start just past the front of the face (eye bones sit inside the eyeballs, and the
	# collapsed head / neck opening would otherwise show the inside of the chest and shoulders when looking
	# down). Pull back toward the eyes only if a wall is in front.
	var want := eye + fwd * EYE_FORWARD + Vector3.UP * EYE_UP
	var pos := want
	var hit := _sphere_cast(eye, want, CAM_RADIUS)
	if float(hit["safe"]) < 1.0:
		pos = eye.lerp(want, float(hit["safe"]))
		stats["cam_pullbacks"] += 1
	# world geometry the head is inside of (e.g. pushed into a wall): fall back toward the neck/chest column
	var chest := _bone_pos("spine_03")
	var neck := _bone_pos("neck_01")
	var anchor := neck.lerp(chest, 0.35)
	var hit2 := _sphere_cast(anchor, pos, CAM_RADIUS)
	if float(hit2["safe"]) < 1.0:
		pos = anchor.lerp(pos, float(hit2["safe"]))
		stats["cam_pullbacks"] += 1
''')
rep('''const CAM_RADIUS := 0.045
''','''const CAM_RADIUS := 0.045
const EYE_FORWARD := 0.13     # metres in front of the eye bones: past the nose / face plane
const EYE_UP := 0.015
''')
rep('''func down_limit() -> float:
	var eye := eye_position()
	var chest := _bone_pos("spine_03")
	var fwd := model.global_transform.basis.z.normalized()
	var ahead := (chest - eye).dot(fwd)
	var drop := eye.y - chest.y
	if ahead <= 0.02:
		return -PITCH_DOWN_MAX
	# angle from straight down to the line eye -> chest front
	var a := atan2(ahead + 0.08, maxf(drop, 0.05))
	return -clampf(PI * 0.5 - a + 0.9, 0.6, PITCH_DOWN_MAX)
''','''func down_limit() -> float:
	# the camera sits in front of the face, so looking straight down shows chest, stomach, legs and feet
	# from above and outside; only stop short of straight down so the view never flips
	return -PITCH_DOWN_MAX
''')
rep('''		b.position = Vector2(x, vs.y - 60.0)''','''		b.position = Vector2(x, vs.y - 150.0)   # above the bottom-centre interaction prompt ("[E] sleep")''')
open(p,'w').write(s)
print('ok')
