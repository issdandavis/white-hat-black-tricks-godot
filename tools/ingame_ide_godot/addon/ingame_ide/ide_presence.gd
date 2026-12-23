class_name IdePresence
extends RefCounted
## Embodied agents and players (MIT, original). AI agents are players: an API session must be bound to an in-game
## character, and that character must be seated at a PC station before any IDE or lab call works. The same rules
## apply to the human player (the desk station seats the human when it opens).
##
##   sessions[sid]   = {"id", "client", "character"}           one API session (MCP client) = one agent
##   characters[cid] = {"id", "name", "kind": "human"|"agent", "owner": sid or "human", "station": id or ""}
##   stations[id]    = {"id", "kind": "desk"|"vr", "node", "core": IdeCore, "occupant": cid or "", "session": sid or ""}
## Each station has its own IdeCore (own open files, cursor, output, lab view) that shares the one in-game VFS and
## the shared lab progress. Each PC belongs to one session at a time.

signal character_sat(character: String, station: String)
signal character_stood(character: String, station: String)

const HUMAN := "player"

var _ide_ref: WeakRef        # weak: IngameIde owns this IdePresence
var ide: IngameIde:
	get:
		return _ide_ref.get_ref() if _ide_ref != null else null
var sessions := {}
var characters := {}
var stations := {}
var station_order: Array[String] = []
var shared_lab_state := {"passed": {}, "unlocked": [], "hints": {}}
var catalog: IdeLabCatalog
var campus_bridge: Object = null
var _n := 0


func setup(i: IngameIde) -> IdePresence:
	_ide_ref = weakref(i)
	catalog = IdeLabCatalog.new()
	catalog.load_all()
	characters[HUMAN] = {"id": HUMAN, "name": "Jules", "kind": "human", "owner": "human", "station": ""}
	return self


## Give a station core its own lab mode, sharing files + progress with the main IDE.
func attach_labs(core: IdeCore) -> void:
	if core.labs != null:
		return
	if core != ide.core:
		core.vfs = ide.core.vfs
		core.persist = ide.core.persist
		core.host_functions = ide.core.host_functions
		for a in ide.core.adapters:
			if a is IdeCampusAdapter and not core.adapters.any(func(x): return x is IdeCampusAdapter):
				core.register_adapter(a)
	core.labs = IdeLabs.new().setup(core, catalog, shared_lab_state)


func register_station(node: Node, core: IdeCore, kind: String, id := "") -> String:
	attach_labs(core)
	if id == "":
		var base := kind
		var k := 1
		id = base
		while stations.has(id):
			k += 1
			id = "%s%d" % [base, k]
	stations[id] = {"id": id, "kind": kind, "node": node, "core": core, "occupant": "", "session": ""}
	station_order.append(id)
	if node != null:
		node.set_meta("ide_station_id", id)
	return id


func station_of(node: Node) -> String:
	for id in stations:
		if stations[id]["node"] == node:
			return id
	return ""


func _new_id(prefix: String) -> String:
	_n += 1
	return "%s_%s%d" % [prefix, Crypto.new().generate_random_bytes(6).hex_encode(), _n]


# ---------------- human player (same rules) ----------------
## Seat the human at a station. Returns false (and changes nothing) when someone else is sitting there.
func human_sit(station_id: String) -> bool:
	var c: Dictionary = characters[HUMAN]
	if not stations.has(station_id):
		return true          # unregistered station: nothing to enforce
	var st: Dictionary = stations[station_id]
	if st["occupant"] != "" and st["occupant"] != HUMAN:
		return false
	if c["station"] != "" and c["station"] != station_id:
		human_stand(c["station"])
	st["occupant"] = HUMAN
	st["session"] = "human"
	c["station"] = station_id
	character_sat.emit(HUMAN, station_id)
	return true


func human_stand(station_id: String) -> void:
	if stations.has(station_id) and stations[station_id]["occupant"] == HUMAN:
		stations[station_id]["occupant"] = ""
		stations[station_id]["session"] = ""
		characters[HUMAN]["station"] = ""
		character_stood.emit(HUMAN, station_id)


func station_taken_by_other(station_id: String, who := HUMAN) -> bool:
	return stations.has(station_id) and stations[station_id]["occupant"] not in ["", who]


# ---------------- API sessions ----------------
func _session(sid: String) -> Dictionary:
	return sessions.get(sid, {})


func _seated_core(sid: String) -> Dictionary:
	var s := _session(sid)
	if s.is_empty():
		return {"ok": false, "error": "no_session", "detail": "call spawn_character (or claim_character) first to get a session"}
	var cid := str(s["character"])
	if cid == "" or not characters.has(cid):
		return {"ok": false, "error": "no_character", "detail": "this session has no character; call spawn_character or claim_character"}
	var st := str(characters[cid]["station"])
	if st == "" or not stations.has(st) or stations[st]["occupant"] != cid:
		return {"ok": false, "error": "not_seated", "detail": "character '%s' is not seated at a PC; call list_stations then sit" % cid}
	return {"ok": true, "core": stations[st]["core"], "station": st, "character": cid}


func session_info(sid: String) -> Dictionary:
	var s := _session(sid)
	if s.is_empty():
		return {"session": "", "character": "", "station": "", "seated": false}
	var cid := str(s["character"])
	var st := str(characters[cid]["station"]) if characters.has(cid) else ""
	return {"session": sid, "character": cid, "station": st, "seated": st != ""}


func list_stations() -> Array:
	var out: Array = []
	for id in station_order:
		var st: Dictionary = stations[id]
		var occ := str(st["occupant"])
		out.append({"id": id, "kind": st["kind"], "free": occ == "", "occupant": occ,
			"occupant_name": characters[occ]["name"] if characters.has(occ) else ""})
	return out


## Presence / embodiment methods. Returns null when the method is not a presence method.
func presence_call(method: String, params: Dictionary, client: String) -> Variant:
	match method:
		"spawn_character":
			var sid := str(params.get("session", ""))
			if sid != "" and sessions.has(sid):
				return IdeCore.err("already_has_session", "this session already exists; use it, or leave_session first")
			var cid := _new_id("agent")
			sid = _new_id("sess")
			var nm := str(params.get("name", client)).left(32)
			characters[cid] = {"id": cid, "name": nm if nm != "" else client, "kind": "agent", "owner": sid, "station": ""}
			sessions[sid] = {"id": sid, "client": client, "character": cid}
			return IdeCore.ok({"session": sid, "character": cid, "name": characters[cid]["name"], "seated": false,
				"next": "list_stations, then sit"})
		"claim_character":
			var cid := str(params.get("character", ""))
			if not characters.has(cid):
				return IdeCore.err("unknown_character", cid)
			var ch: Dictionary = characters[cid]
			if ch["kind"] == "human":
				return IdeCore.err("not_claimable", "the human player's character cannot be claimed by an agent")
			if str(ch["owner"]) != "" and sessions.has(ch["owner"]):
				return IdeCore.err("character_claimed", "another session owns this character")
			var sid := _new_id("sess")
			ch["owner"] = sid
			sessions[sid] = {"id": sid, "client": client, "character": cid}
			return IdeCore.ok(session_info(sid))
		"leave_session":
			var sid := str(params.get("session", ""))
			if not sessions.has(sid):
				return IdeCore.err("no_session", "unknown session")
			stand(sid)
			var cid := str(sessions[sid]["character"])
			if characters.has(cid):
				characters[cid]["owner"] = ""
			sessions.erase(sid)
			return IdeCore.ok({"left": sid})
		"list_stations":
			return IdeCore.ok({"stations": list_stations()})
		"session_status":
			return IdeCore.ok(session_info(str(params.get("session", ""))))
		"sit":
			return sit(str(params.get("session", "")), str(params.get("station", "")))
		"stand":
			return stand(str(params.get("session", "")))
	return null


func sit(sid: String, station_id: String) -> Dictionary:
	var s := _session(sid)
	if s.is_empty():
		return IdeCore.err("no_session", "call spawn_character (or claim_character) first")
	var cid := str(s["character"])
	if station_id == "":
		for id in station_order:
			if stations[id]["occupant"] == "":
				station_id = id
				break
		if station_id == "":
			return IdeCore.err("no_free_station", "every PC is taken")
	if not stations.has(station_id):
		return IdeCore.err("unknown_station", station_id)
	var st: Dictionary = stations[station_id]
	var ch: Dictionary = characters[cid]
	if ch["station"] == station_id:
		return IdeCore.ok({"station": station_id, "character": cid, "seated": true, "walked": false})
	if st["occupant"] != "":
		return IdeCore.err("station_occupied", "%s is taken by %s" % [station_id, st["occupant"]])
	if ch["station"] != "":
		stand(sid)       # walk over from the other PC
	st["occupant"] = cid
	st["session"] = sid
	ch["station"] = station_id
	st["core"].emit_event("seat_changed", {"station": station_id, "character": cid, "name": ch["name"], "seated": true})
	character_sat.emit(cid, station_id)
	return IdeCore.ok({"station": station_id, "character": cid, "seated": true, "walked": true})


func stand(sid: String) -> Dictionary:
	var s := _session(sid)
	if s.is_empty():
		return IdeCore.err("no_session", "call spawn_character (or claim_character) first")
	var cid := str(s["character"])
	var ch: Dictionary = characters.get(cid, {})
	var st := str(ch.get("station", ""))
	if st == "":
		return IdeCore.ok({"seated": false, "station": ""})
	if stations.has(st) and stations[st]["occupant"] == cid:
		stations[st]["occupant"] = ""
		stations[st]["session"] = ""
		stations[st]["core"].emit_event("seat_changed", {"station": st, "character": cid, "seated": false})
	ch["station"] = ""
	character_stood.emit(cid, st)
	return IdeCore.ok({"seated": false, "stood_from": st})
