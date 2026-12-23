R='/workspace/college-hacker-game/godot_slice/scripts/'
s=open(R+'fp_body_edit.gd').read()
a='func _exit_tree() -> void:\n'
assert s.count(a)==1
s=s.replace(a,a+'	_pad_capture(false)\n',1)
open(R+'fp_body_edit.gd','w').write(s)
s=open(R+'agent_actions.gd').read()
a='\treturn err("unknown_action", "Unknown action'
assert s.count(a)==1
s=s.replace(a,'''		"self_model", "self_model_edit":
			# Dec 20 AI self-modeling: observation of the first-person self model / edits on it
			var fp = main.get("fp_body")
			if fp == null or not fp._find_model():
				return err("unavailable", "no first-person self-model (detailed hero model not loaded)")
			if action == "self_model_edit":
				var r: Dictionary = fp.ai_edit(req)
				if not bool(r.get("ok", false)):
					return err("bad_args", str(r.get("error", "edit failed")))
			return ok(fp.self_model_observation())
'''+a,1)
open(R+'agent_actions.gd','w').write(s)
s=open(R+'agent_bridge.gd').read()
a='''			"observe":
				res = actions.ok({})
'''
print('observe block', s.count(a))
if s.count(a)==1:
    s=s.replace(a,'''			"observe":
				res = actions.ok({})
			"self_model", "self_model_edit":
				res = await actions.run(main, act, req) if main else actions.err("not_ready", "Send reset first.")
''',1)
    open(R+'agent_bridge.gd','w').write(s)
print('ok')
