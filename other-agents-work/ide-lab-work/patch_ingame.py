import sys
def patch(p, pairs):
    s=open(p).read()
    for a,b in pairs:
        assert a in s, (p,a)
        s=s.replace(a,b,1)
    open(p,'w').write(s)
    print('patched',p)

patch('ingame_ide.gd', [
('var persist := true\n', '''var persist := true
var presence: IdePresence          # stations, characters, API sessions (embodied agents)
var stations: Array = []           # every desk station / VR rig, in creation order

## Lab / story signals (also core events with the same names). lab_passed data carries lab, language, score/grade,
## unlock_tool, first_pass. Hook these to quests.
signal lab_started(lab_id: String, data: Dictionary)
signal lab_passed(lab_id: String, data: Dictionary)
signal lab_failed(lab_id: String, data: Dictionary)
signal lab_closed(lab_id: String, data: Dictionary)
'''),
('func _ready() -> void:\n', '''func _init() -> void:
	presence = IdePresence.new().setup(self)
	presence.attach_labs(core)


func _ready() -> void:
'''),
('	core.register_adapter(IdeCampusAdapter.new(bridge))\n', '''	presence.campus_bridge = bridge
	core.register_adapter(IdeCampusAdapter.new(bridge))
	for id in presence.stations:
		var c: IdeCore = presence.stations[id]["core"]
		if not c.adapters.any(func(x): return x is IdeCampusAdapter):
			c.register_adapter(IdeCampusAdapter.new(bridge))
'''),
('''	desk = IdeDeskStation.new().setup(core, opts)
	parent.add_child(desk)
	desk.transform = xform
	return desk''', '''	var c := _station_core()
	desk = IdeDeskStation.new().setup(c, opts)
	parent.add_child(desk)
	desk.transform = xform
	desk.presence = presence
	desk.station_id = presence.register_station(desk, c, "desk", str(opts.get("station_id", "")))
	stations.append(desk)
	return desk


## The first station uses the main core (so ide.core keeps working); later stations get their own core that
## shares the same in-game files and lab progress.
func _station_core() -> IdeCore:
	if stations.is_empty():
		return core
	var c := IdeCore.new()
	c.seed_starter_files()
	presence.attach_labs(c)
	if c.active_path == "" and c.vfs.exists("/home/jules/hello.harbor"):
		c.execute("open_file", {"path": "/home/jules/hello.harbor"})
	return c


func _on_station_event(n: String, d: Dictionary) -> void:
	match n:
		"lab_started": lab_started.emit(str(d.get("lab", "")), d)
		"lab_passed": lab_passed.emit(str(d.get("lab", "")), d)
		"lab_failed": lab_failed.emit(str(d.get("lab", "")), d)
		"lab_closed": lab_closed.emit(str(d.get("lab", "")), d)


## Open a story lab on a station's IDE (default: the first station). The game can call this from a quest.
func open_lab(lab_id: String, language := "", station := 0) -> Dictionary:
	if stations.is_empty():
		return core.execute("lab_start", {"lab": lab_id, "language": language})
	var node = stations[clampi(station, 0, stations.size() - 1)]
	var c: IdeCore = node.core
	return c.execute("lab_start", {"lab": lab_id, "language": language})'''),
('''	vr = IdeVrRig.new().setup(core, opts)
	parent.add_child(vr)
	return vr''', '''	var c := _station_core()
	vr = IdeVrRig.new().setup(c, opts)
	parent.add_child(vr)
	vr.presence = presence
	vr.station_id = presence.register_station(vr, c, "vr", str(opts.get("station_id", "")))
	stations.append(vr)
	return vr'''),
])
