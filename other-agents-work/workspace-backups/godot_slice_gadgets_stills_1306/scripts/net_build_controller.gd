class_name NetBuildController
extends PlayerBuildController
## Dec 10 LAN: Codet's PlayerBuildController (addons/player_build, unmodified) with one seam for LAN play.
## Outside a LAN session every override is a straight pass-through to the addon (single-player unchanged).
## In a LAN session (scripts/lan_multiplayer.gd) place / remove / undo / save become requests to the host,
## which validates, applies and broadcasts the authoritative op; peers apply it with `applying = true`.

var net: Node = null        # LanMultiplayer (autoload-style node at /root/LanSession) or null
var applying := false       # true while an authoritative op from the host (or a snapshot) is being applied

func net_on() -> bool:
	return net != null and is_instance_valid(net) and net.in_session()

func _commit(def: Dictionary, pos: Vector3, rot_y: float, by: String, id := "", undoable := true) -> Dictionary:
	if applying or not net_on():
		return super._commit(def, pos, rot_y, by, id, undoable)
	return net.request_place(String(def["key"]), pos, rot_y, by)

func remove_piece(id: String, by := "agent", undoable := true) -> Dictionary:
	if applying or not net_on():
		return super.remove_piece(id, by, undoable)
	return net.request_remove(id, by)

func undo() -> Dictionary:
	if applying or not net_on():
		return super.undo()
	menu_tick.emit("undo")
	return net.request_undo()

func save(path := "") -> Dictionary:
	if applying or not net_on():
		return super.save(path)
	return net.request_save(path)

# ------------------------------------------------------------------ authoritative apply (called by LanMultiplayer)

## Apply a host record exactly (same id, piece, pos, rot, by). No undo entry (the host keeps per-peer undo).
func apply_record(rec: Dictionary) -> Dictionary:
	var def := pieces.find(String(rec.get("category", "structures")) + "/" + String(rec.get("piece", "")))
	if def.is_empty():
		return {"ok": false, "error": "unknown_piece", "reason": "no piece '%s'" % rec.get("piece", "")}
	if build_log.pieces.has(String(rec["id"])):
		return {"ok": true, "id": rec["id"], "record": build_log.pieces[String(rec["id"])], "dup": true}
	applying = true
	var r := super._commit(def, PBBuildLog.rec_pos(rec), float(rec["rot_y"]), String(rec.get("by", "player")), String(rec["id"]), false)
	applying = false
	if bool(r.get("ok", false)):   # keep the host's exact record (t_ms and all) so every peer's log is identical
		build_log.pieces[String(rec["id"])] = rec.duplicate(true)
		r["record"] = build_log.pieces[String(rec["id"])]
	return r

func apply_remove(id: String, by: String) -> Dictionary:
	applying = true
	var r := super.remove_piece(id, by, false)
	applying = false
	return r

func apply_save(path: String) -> Dictionary:
	applying = true
	var r := super.save(path)
	applying = false
	return r

## Overlap / limit check for a request from another peer: the addon's rules, with the "would trap you" test run
## against every player in the session (not just this machine's Jules).
func validate_net(def: Dictionary, pos: Vector3, rot_y: float, player_positions: Array) -> Dictionary:
	var keep := player
	player = null
	var v := validate(def, pos, rot_y)
	player = keep
	if not bool(v.get("valid", false)) or not bool(def.get("solid", true)):
		return v
	var box := {"pos": pos, "footprint": def["footprint"], "height": float(def["height"]), "rot_y": rot_y}
	for pp in player_positions:
		var pbox := {"pos": pp, "footprint": Vector2(PLAYER_RADIUS * 2.0, PLAYER_RADIUS * 2.0), "height": PLAYER_HEIGHT, "rot_y": 0.0}
		if PBGrid.boxes_overlap(box, pbox):
			return {"valid": false, "reason": "would trap a player - step back"}
	return v

## Replace the whole live build with a host snapshot (late join / scene reset). No effects.
func apply_snapshot(snap: Dictionary) -> int:
	for n in live_root.get_children():
		n.queue_free()
	nodes.clear()
	var b := PBBuildLog.from_dict(snap)
	if b == null:
		build_log = PBBuildLog.new(save_slot, build_log.author if build_log else "player")
	else:
		build_log = b
		build_log.next_n = maxi(build_log.next_n, int(snap.get("next_n", 1)))
	for rec in build_log.ordered():
		var def := pieces.find(String(rec["category"]) + "/" + String(rec.get("piece", "")))
		if not def.is_empty():
			_spawn(rec, def, false)
	_refresh_hud()
	return build_log.count()

## What the host sends a late joiner: the build log as its saved-file dict (schema player_build/live/1).
func snapshot() -> Dictionary:
	var d := build_log.to_dict()
	d.erase("history")
	d["next_n"] = build_log.next_n
	return d
