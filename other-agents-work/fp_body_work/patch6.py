p='/workspace/college-hacker-game/godot_slice/scripts/fp_body_edit.gd'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt, (s.count(a), a)
    s=s.replace(a,b)

# camera orientation: look where the player looks (third-person camera look / movement direction)
rep('''	var yaw: float = player.yaw
	var basis := Basis.from_euler(Vector3(fp_pitch, yaw + PI, 0.0))
	# the player faces -Z of the camera; player.yaw is the third-person pivot yaw, camera looks along -Z of pivot
''','''	# player.yaw is the third-person camera yaw: that camera looks along -Z of Basis(UP, yaw), and move_forward
	# walks that way, so the body turns to face it. Using yaw + PI looked backwards once the body had walked.
	var basis := Basis.from_euler(Vector3(fp_pitch, player.yaw, 0.0))
''')

# parts: makeup
rep('''		{"id": "head", "label": "Head", "kind": "bone", "bone": "head"},
	])''','''		{"id": "head", "label": "Head", "kind": "bone", "bone": "head"},
		{"id": "lips", "label": "Lips (makeup)", "kind": "makeup", "bone": "head"},
		{"id": "cheeks", "label": "Cheeks (makeup)", "kind": "makeup", "bone": "head"},
	])''')
rep('''	match String(p["kind"]):
		"hand":''','''	match String(p["kind"]):
		"makeup":
			return ["tint", "colour"]
		"hand":''')
rep('''	var p: Dictionary = parts[sel]
	var ch: String = channels()[chan]
	var kind := String(p["kind"])
	match ch:
		"curl all":
			var h: Dictionary = edits["hands"][p["side"]]''','''	var p: Dictionary = parts[sel]
	var ch: String = channels()[chan]
	var kind := String(p["kind"])
	if kind == "makeup":
		var mk := _makeup()
		var pid := String(p["id"])
		if ch == "tint":
			mk[pid] = clampf(float(mk.get(pid, 0.0)) + amount * 0.1, 0.0, 1.0)
		else:
			var n := LIP_COLORS.size() if pid == "lips" else CHEEK_COLORS.size()
			mk[pid + "_color"] = posmod(int(mk.get(pid + "_color", 0)) + (1 if amount > 0.0 else -1), n)
			if float(mk.get(pid, 0.0)) <= 0.0:
				mk[pid] = 0.6
		_commit()
		return
	match ch:
		"curl all":''')
rep('''func value_text() -> String:
	if parts.is_empty():
		return ""
	var p: Dictionary = parts[sel]
''','''func value_text() -> String:
	if parts.is_empty():
		return ""
	var p: Dictionary = parts[sel]
	if String(p["kind"]) == "makeup":
		var mk := _makeup()
		var pid := String(p["id"])
		return "tint %.2f · colour %d" % [float(mk.get(pid, 0.0)), int(mk.get(pid + "_color", 0)) + 1]
''')
rep('''func _commit() -> void:
	modifier.edits = edits
	_refresh_hud()''','''func _commit() -> void:
	modifier.edits = edits
	_apply_makeup()
	_refresh_hud()''')
rep('''	if e.get("fingers") is Dictionary:
		for b in e["fingers"]:
			var t: Dictionary = e["fingers"][b]
			out["fingers"][b] = {"curl": float(t.get("curl", 0.0)), "spread": float(t.get("spread", 0.0))}
	return out''','''	if e.get("fingers") is Dictionary:
		for b in e["fingers"]:
			var t: Dictionary = e["fingers"][b]
			out["fingers"][b] = {"curl": float(t.get("curl", 0.0)), "spread": float(t.get("spread", 0.0))}
	if e.get("makeup") is Dictionary:
		var mk: Dictionary = e["makeup"]
		out["makeup"] = {"lips": clampf(float(mk.get("lips", 0.0)), 0.0, 1.0), "lips_color": int(mk.get("lips_color", 0)),
			"cheeks": clampf(float(mk.get("cheeks", 0.0)), 0.0, 1.0), "cheeks_color": int(mk.get("cheeks_color", 0))}
	return out''')

# head hiding: also when the XR camera draws
# pre_draw: skip hiding while a mirror update is being rendered? mirror renders in its own viewport in the same
# frame; handled by rendering the mirror with head restored at post_draw (see _post_draw).

# set_fp leaving: nothing
rep('''		if k == FP_KEY and not owned_elsewhere():
			set_fp(not fp_on)
			get_viewport().set_input_as_handled()''','''		if k == FP_KEY and not owned_elsewhere():
			if oob_on:
				set_mode("vr_player")
			else:
				set_fp(not fp_on)
			get_viewport().set_input_as_handled()
		elif k == OOB_KEY and not owned_elsewhere():
			set_oob(not oob_on)
			get_viewport().set_input_as_handled()
		elif k == MIRROR_KEY and not owned_elsewhere():
			set_mirror(not mirror_on)
			get_viewport().set_input_as_handled()''')
rep('''	if not fp_on:
		return
	if event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion''','''	if oob_on and event is InputEventMouseMotion:
		var mo := event as InputEventMouseMotion
		if not (edit_on and second_device == "mouse"):
			if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
				oob_yaw -= mo.relative.x * 0.005
				oob_pitch = clampf(oob_pitch - mo.relative.y * 0.004, -1.5, 1.5)
		return
	if not fp_on:
		return
	if event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion''')
# edit keyboard fallback also while OOB editing
rep('''		elif edit_on and second_device == "pad" and Input.get_connected_joypads().is_empty()''','''		elif edit_on and (fp_on or oob_on) and second_device == "pad" and Input.get_connected_joypads().is_empty()''')

# set_edit: allow in OOB too
rep('''	if on and not fp_on:
		set_fp(true)
	edit_on = on''','''	if on and not fp_on and not oob_on:
		set_fp(true)
	edit_on = on''')
rep('''	else:
		if edit_on:
			set_edit(false)
		fp_cam.current = false''','''	else:
		if edit_on and not oob_on:
			set_edit(false)
		fp_cam.current = false''')

# process
rep('''	_pad_capture(edit_on and second_device == "pad" and not Input.get_connected_joypads().is_empty())''','''	_pad_capture(edit_on and second_device == "pad" and not Input.get_connected_joypads().is_empty())
	_oob_freeze_body(oob_on)
	_oob_tick(delta)
	if edit_on and oob_on:
		if second_device == "pad":
			_pad_edit(delta)
		elif second_device == "mouse":
			_mouse_edit(delta)
	if mirror_on:
		_aim_mirror()''')
rep('''	if hud:
		hud.visible = fp_on
		if fp_on:
			_refresh_hud()''','''	if hud:
		hud.visible = fp_on or oob_on or mirror_on
		if hud.visible:
			_refresh_hud()
	if touch_layer:
		touch_layer.visible = edit_on and (fp_on or oob_on)''')

# post draw: render the mirror after the head is restored, so it shows the real head
rep('''		_head_hidden_now = false

# ------------------------------------------------------------------ camera''','''		_head_hidden_now = false
	if mirror_on and mirror_vp:
		_aim_mirror()
		mirror_head_scale_at_update = _head_scale()
		mirror_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		mirror_updates += 1

# ------------------------------------------------------------------ camera''')

# HUD text
rep('''	lines.append("FIRST PERSON  [I] exit" + ("   ·   SELF EDIT" if edit_on else "   ·   [F3] self edit"))''','''	if oob_on:
		lines.append("OUT OF BODY  ·  fly around  [F4] return · [I] VR player" + ("   ·   SELF EDIT" if edit_on else "   ·   [F3] self edit"))
		lines.append("WASD fly · PgUp/PgDn up/down · mouse look (hold right mouse)")
	elif fp_on:
		lines.append("VR PLAYER (full dive)  [I] exit" + ("   ·   SELF EDIT / CREATIVE" if edit_on else "   ·   [F3] self edit"))
	else:
		lines.append("MIRROR" + ("   ·   SELF EDIT" if edit_on else ""))
	lines.append("[F4] out of body · [F6] mirror " + ("on" if mirror_on else "off"))''')

# ai edit modes
rep('''		"avoid": ai_avoid = bool(req.get("on", true))''','''		"avoid": ai_avoid = bool(req.get("on", true))
		"mode": set_mode(String(req.get("mode", "third_person")))
		"out_of_body": set_oob(bool(req.get("on", true)))
		"mirror": set_mirror(bool(req.get("on", true)))''')

s = s + open('/workspace/fp_body_work/modes.gd').read()
open(p,'w').write(s)
print('ok')
