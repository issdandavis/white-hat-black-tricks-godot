p='ide_vr_rig.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b,1)
rep('var mode := "flat_fallback"\n', 'var mode := "flat_fallback"\nvar presence: IdePresence\nvar station_id := ""\nvar agent_label: Label3D\n')
rep('''	kb.rotation.x = deg_to_rad(float(cfg["keyboard_tilt_deg"]))
	return self''', '''	kb.rotation.x = deg_to_rad(float(cfg["keyboard_tilt_deg"]))
	if core.labs != null:
		var lp := _panel("Lab", IdeLabPanel.new().setup(core, {"source": "vr", "mode": "full"}),
			Vector2(ss.x * 0.9, ms.y + 0.1), 0.0, ppm, true)
		var op: IdeWorldScreen = panels["Output"]
		lp.position = op.position + Vector3(cos(yaw), 0, -sin(yaw)) * (ss.x * 0.95)
		lp.rotation.y = op.rotation.y
	agent_label = Label3D.new()
	agent_label.name = "AgentTyping"
	agent_label.font = IdeTheme.font()
	agent_label.font_size = 40
	agent_label.pixel_size = 0.0012
	agent_label.modulate = IdeTheme.GOLD
	agent_label.outline_size = 6
	agent_label.position = status.position + Vector3(0, st.y * 0.5 + 0.06, 0)
	agent_label.visible = false
	add_child(agent_label)
	core.event.connect(_on_core_event)
	return self


func _on_core_event(n: String, _d: Dictionary) -> void:
	if n == "agent_activity" and agent_label:
		agent_label.visible = core.is_agent_active()
		agent_label.text = "AGENT TYPING  " + core.agent_summary()''')
open(p,'w').write(s)
print('ok')
