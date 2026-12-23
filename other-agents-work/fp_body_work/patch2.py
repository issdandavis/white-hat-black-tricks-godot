p='/workspace/college-hacker-game/godot_slice/scripts/body_edit_modifier.gd'
s=open(p).read()
a='var hero := "jules"\n'
assert s.count(a)==1
s=s.replace(a,a+'var ai_offsets := {}          # avoidance layer from the self-model controller: bone -> {"rot": [x,y,z] deg, "off": [x,y,z] m}\nvar ai_curl := {}             # avoidance layer: "l"/"r" -> extra finger curl 0..1\n',1)
a='	var bones: Dictionary = edits.get("bones", {})\n'
assert s.count(a)==1
s=s.replace(a,'''	for side in ["l", "r"]:
		var ac := float(ai_curl.get(side, 0.0))
		if ac > 0.001 and hand_model != null and hand_model.ready_rig:
			var ah := default_hand()
			ah["curl"] = [ac, ac, ac, ac]
			var at := _target(side, ah, {})
			for b in at:
				if String(b).ends_with("_" + side):
					_blend_to(sk, b, at[b], clampf(ac * 1.6, 0.0, 1.0))
	var bones: Dictionary = (edits.get("bones", {}) as Dictionary).duplicate(true)
	for bone in ai_offsets:
		var ao: Dictionary = ai_offsets[bone]
		if not bones.has(bone):
			bones[bone] = {"rot": [0.0, 0.0, 0.0], "scale": 1.0, "off": [0.0, 0.0, 0.0]}
		var be: Dictionary = bones[bone]
		for k in 3:
			be["rot"][k] = float(be["rot"][k]) + float(ao.get("rot", [0, 0, 0])[k])
			be["off"][k] = float(be["off"][k]) + float(ao.get("off", [0, 0, 0])[k])
''',1)
open(p,'w').write(s)
print('ok')
