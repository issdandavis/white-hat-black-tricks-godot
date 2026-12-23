p='ide_core.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b,1)
rep('"clear_output", "get_state", "get_events"]', '"clear_output", "get_state", "get_events",\n\t"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"]')
rep('var _events: Array = []', 'var labs: IdeLabs = null         # lab mode for this station\'s IDE (set by IngameIde)\nvar _events: Array = []')
rep('	if run_state != "running" or run_adapter == null:\n		return', '	if labs != null:\n		labs.tick(delta)\n	if run_state != "running" or run_adapter == null:\n		return')
rep('		"run":\n			return _run(args, source)', '		"run":\n			return _run(args, source)\n		"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal":\n			if labs == null:\n				return err("no_lab_mode", "lab mode is not set up")\n			return labs.command(cmd, args, source)')
rep('"runners": adapters.map(func(x): return {"id": x.id(), "extensions": x.extensions()})}', '"runners": adapters.map(func(x): return {"id": x.id(), "extensions": x.extensions()}),\n\t\t"lab": labs.status() if labs != null else {}}')
open(p,'w').write(s)
print("patched")
