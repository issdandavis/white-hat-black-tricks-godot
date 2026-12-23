p='ingame_ide.gd'; s=open(p).read()
s=s.replace('''func _process(delta: float) -> void:
	core.tick(delta)
''','''func _process(delta: float) -> void:
	core.tick(delta)
	for id in presence.stations:
		var c: IdeCore = presence.stations[id]["core"]
		if c != core:
			c.tick(delta)
''',1)
open(p,'w').write(s)
p='ide_desk_station.gd'; s=open(p).read()
s=s.replace('''var agent_label: Label3D
''','''var agent_label: Label3D
var presence: IdePresence          # set by IngameIde: seating rules shared with agents
var station_id := ""
signal seat_refused(station: String, occupant: String)
''',1)
s=s.replace('''func open(cam: Camera3D) -> void:
	camera = cam
''','''## True when an agent character is sitting at this PC (the human cannot sit there too).
func is_taken() -> bool:
	return presence != null and presence.station_taken_by_other(station_id)


func open(cam: Camera3D) -> void:
	if presence != null and not presence.human_sit(station_id):
		seat_refused.emit(station_id, str(presence.stations[station_id]["occupant"]))
		return
	camera = cam
''',1)
s=s.replace('''	is_open = false
	screen.pointer_exit()
	closed.emit()''','''	is_open = false
	screen.pointer_exit()
	if presence != null:
		presence.human_stand(station_id)
	closed.emit()''',1)
open(p,'w').write(s)
print("ok")
