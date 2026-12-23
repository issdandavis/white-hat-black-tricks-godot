extends SceneTree
func _init() -> void:
	var src := IdeLabCatalog.read_text("/workspace/college-hacker-game/tools/campusos/labs.py")
	var consts := {}
	var rx := RegEx.create_from_string("(?m)^([A-Z_]+) = " + IdeLabCatalog.Q3())
	for m in rx.search_all(src):
		consts[m.get_string(1)] = IdeLabCatalog.triple(src, m.get_string(1))
	print("consts ", consts.keys(), consts.values().map(func(v): return str(v).length()))
	var lab_rx := RegEx.create_from_string("Lab\\(\\s*id=\"([a-z0-9_]+)\"")
	var ms := lab_rx.search_all(src, src.find("LABS"))
	print("matches ", ms.size())
	var out := IdeLabCatalog.parse_campusos(src)
	print("parsed ", out.size())
	quit()
