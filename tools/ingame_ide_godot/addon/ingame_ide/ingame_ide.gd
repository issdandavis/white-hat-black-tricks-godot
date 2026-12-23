class_name IngameIde
extends Node
## One node to drop into the game (MIT, original): owns the IdeCore, ticks it, saves the in-game files under
## user://, and builds the front-ends that all drive the same core:
##   ide.make_desk_station(parent, transform)   keyboard + mouse on a desk monitor (+ fullscreen)
##   ide.make_vr_rig(parent)                    OpenXR panels + laser pointers (flat fallback without a headset)
##   ide.start_api()                            local JSON API on 127.0.0.1 (token in user://), for agents / MCP
## Optional: ide.use_campus_bridge(bridge) lets .py files run through the game's existing CampusOS sandbox.

var core := IdeCore.new()
var api: IdeApiServer
var desk: IdeDeskStation
var vr: IdeVrRig
var save_path := "user://ingame_ide/vfs.json"
var persist := true
var presence: IdePresence          # stations, characters, API sessions (embodied agents)
var stations: Array = []           # every desk station / VR rig, in creation order

## Lab / story signals (also core events with the same names). lab_passed data carries lab, language, score/grade,
## unlock_tool, first_pass. Hook these to quests.
signal lab_started(lab_id: String, data: Dictionary)
signal lab_passed(lab_id: String, data: Dictionary)
signal lab_failed(lab_id: String, data: Dictionary)
signal lab_closed(lab_id: String, data: Dictionary)


func _init() -> void:
	presence = IdePresence.new().setup(self)
	presence.attach_labs(core)
	core.event.connect(_on_station_event)


func _ready() -> void:
	core.vfs.save_path = save_path
	core.persist = persist
	if persist:
		core.vfs.load_from_disk()
	core.seed_starter_files()
	if core.active_path == "" and core.vfs.exists("/home/jules/hello.harbor"):
		core.execute("open_file", {"path": "/home/jules/hello.harbor"})


func _process(delta: float) -> void:
	core.tick(delta)
	for id in presence.stations:
		var c: IdeCore = presence.stations[id]["core"]
		if c != core:
			c.tick(delta)


func use_campus_bridge(bridge: Object) -> void:
	presence.campus_bridge = bridge
	core.register_adapter(IdeCampusAdapter.new(bridge))
	for id in presence.stations:
		var c: IdeCore = presence.stations[id]["core"]
		if not c.adapters.any(func(x): return x is IdeCampusAdapter):
			c.register_adapter(IdeCampusAdapter.new(bridge))


## Register a game function HarborScript code may call, e.g. register_host_function("bus_riders", func(stop): ...).
## Only plain data (numbers, strings, lists, dicts) crosses the boundary.
func register_host_function(fn_name: String, fn: Callable) -> void:
	core.host_functions[fn_name] = fn


func make_desk_station(parent: Node3D, xform := Transform3D.IDENTITY, opts := {}) -> IdeDeskStation:
	var c := _station_core()
	desk = IdeDeskStation.new().setup(c, opts)
	parent.add_child(desk)
	desk.transform = xform
	desk.presence = presence
	desk.station_id = presence.register_station(desk, c, "desk", str(opts.get("station_id", "")))
	if c != core:
		c.event.connect(_on_station_event)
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
	return c.execute("lab_start", {"lab": lab_id, "language": language})


func make_vr_rig(parent: Node3D, opts := {}) -> IdeVrRig:
	var c := _station_core()
	vr = IdeVrRig.new().setup(c, opts)
	parent.add_child(vr)
	vr.presence = presence
	vr.station_id = presence.register_station(vr, c, "vr", str(opts.get("station_id", "")))
	if c != core:
		c.event.connect(_on_station_event)
	stations.append(vr)
	return vr


func start_api(opts := {}) -> Dictionary:
	if api == null:
		api = IdeApiServer.new()
		api.name = "IdeApi"
		add_child(api)
	api.presence = presence
	return api.start(core, opts)
