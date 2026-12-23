extends SceneTree
func _init() -> void:
	var cat := IdeLabCatalog.new()
	cat.load_all()
	print("sources ", cat.sources)
	for id in cat.order:
		var l: Dictionary = cat.labs[id]
		print(id, " kind=", l["kind"], " shell=", l["shell"], " brief=", str(l["brief"]).length(), " hints=", l["hints"].size(), " rows=", l.get("rows", []).size(), " tests=", l.get("tests", []).size(), " weights=", l.get("weights", {}))
		print("  py starter: ", str(l["starters"]["python"]).substr(0, 60).replace("
", "|"))
		if l.has("tests"):
			print("  tests: ", JSON.stringify(l["tests"]).substr(0, 400))
	var b := cat.baked_last_bus()
	print("baked rows ", b["rows"].size(), " hints ", b["hints"].size())
	for x in cat.baked_campusos():
		print("baked ", x["id"], x["tests"].size(), str(x["starters"]["python"]).substr(0,30))
	var labs := IdeLabs.new()
	print("truth ", labs.last_bus_truth(cat.labs["last_bus"]["rows"]))
	var gp := IdeLabCatalog.find_source("", "labs/last_bus_lab.py")
	print("grader ", gp, " dir ", gp.get_base_dir(), " csv len ", IdeLabCatalog.read_text(gp.get_base_dir().path_join("data/last_bus_ridership.csv")).length())
	var cp := IdeLabCatalog.find_source("", "tools/campusos/labs.py")
	print("campus ", cp)
	var src := IdeLabCatalog.read_text(cp)
	var consts := {}
	print("LABS at ", src.find("LABS"), " Lab( count ", src.count("Lab("))
	quit()
