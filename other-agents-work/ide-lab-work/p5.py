p='ide_panel.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b,1)
rep('var notes_path := "/README.txt"\n', 'var notes_path := "/README.txt"\nvar lab_panel: IdeLabPanel    # lab mode side panel (full layout)\n')
rep('''			full_btn = _button(top, "Full", func(): fullscreen_requested.emit())
''', '''			full_btn = _button(top, "Full", func(): fullscreen_requested.emit())
			if core.labs != null:
				_button(top, "Labs", func(): _toggle_labs())
''')
rep('''			out.custom_minimum_size = Vector2(0, 150)
			vs.add_child(out)
''', '''			out.custom_minimum_size = Vector2(0, 150)
			vs.add_child(out)
			if core.labs != null:
				lab_panel = IdeLabPanel.new().setup(core, {"source": source, "mode": "full"})
				hs.add_child(lab_panel)
''')
s += '''

func _toggle_labs() -> void:
	if core.labs == null:
		return
	if core.labs.active == "":
		core.labs.panel_open = not core.labs.panel_open
		core.labs.terminal_open = core.labs.panel_open
	else:
		core.execute("lab_close", {}, source)
	if lab_panel:
		lab_panel.refresh()
'''
open(p,'w').write(s)
print('ok')
