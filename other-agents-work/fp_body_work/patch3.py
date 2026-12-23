p='/workspace/college-hacker-game/godot_slice/scripts/fp_body_edit.gd'
s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
rep('''	if fp_on:
		_guard_hands()
		stats["frames"] += 1
''','''	_ai_avoid_tick(delta)
	if fp_on:
		_guard_hands()
		stats["frames"] += 1
''')
rep('''	_update_second_device()
	if fp_on and owned_elsewhere():
		set_fp(false)
	if fp_on:
''','''	_update_second_device()
	if fp_on and owned_elsewhere():
		set_fp(false)
	_pad_capture(edit_on and second_device == "pad" and not Input.get_connected_joypads().is_empty())
	if fp_on and xr_active:
		_xr_align()
		_xr_edit(delta)
	if fp_on:
		# gamepad look in first person when the gamepad moves and the mouse edits
		var pads := Input.get_connected_joypads()
		if not pads.is_empty() and not (edit_on and second_device == "pad"):
			var rx := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_X)
			var ry := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_Y)
			if absf(rx) > 0.2:
				player.yaw -= rx * 2.2 * delta
			if absf(ry) > 0.2:
				fp_pitch = clampf(fp_pitch - ry * 1.5 * delta, down_limit(), PITCH_UP)
''')
rep('''	fp_on = on
	if on:
		_third_cam = player.camera''','''	fp_on = on
	if on:
		try_xr()
		_third_cam = player.camera''')
rep('''		fp_cam.current = true
		_set_head_layer(true)''','''		fp_cam.current = true
		if xr_active and xr_cam:
			fp_cam.current = false
			xr_cam.current = true
		_set_head_layer(true)''')
rep('''	if fp_on and modifier and is_instance_valid(modifier) and fp_cam and fp_cam.current:''','''	if fp_on and modifier and is_instance_valid(modifier) and fp_cam and (fp_cam.current or (xr_active and xr_cam and xr_cam.current)):''')
rep('''		player.pitch = clampf(fp_pitch, -1.2, 0.25)
		_place_camera()
''','''		player.pitch = clampf(fp_pitch, -1.2, 0.25)
		if not xr_active:
			_place_camera()
''')
open(p,'w').write(s)
print('ok')
