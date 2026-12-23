class_name PlayerBuildBridgeAdapter
extends RefCounted
## AgentBridge command spec for live building, so cloud playtesters (Grok, open models) co-build with humans.
## Every command returns the bridge's own shape: {"ok": true, "result": {...}} or {"ok": false, "error": {code, message}}.
##
##   build_mode         {"on": true|false}  (omit "on" to toggle)                 -> {active}
##   build_list_pieces  {}                                                         -> {structures: [...], props: [...], grid, reach}
##   build_place        {"piece": "wall", "pos": [x, y, z], "rot": 0, "snap": true, "fine": false}
##                   or {"piece": "floor", "cell": [i, k], "level": 1, "rot": 90}    (grid cell; walls: "edge": "N|E|S|W")
##                                                                                 -> {id, record}  | error blocked/unknown_piece
##   build_remove       {"id": "p0007"}  or  {"aim": true}                         -> {id, record}
##   build_undo         {}                                                         -> {id, undid}
##   build_save         {"slot": "playtest"} or {"path": "user://live_builds/x.json"} -> {path, abs_path, count}
##   build_status       {}                                                         -> mode, selection, counts, candidate, last error
##
## Placement goes through the same validation as the human controls (no overlap with solid pieces, never inside the
## player), and every piece the AI places is tagged by: "agent:<req.by or 'grok'>" in the saved file.
## MIT License - original code for White Hat, Black Tricks.

const COMMANDS := ["build_mode", "build_list_pieces", "build_place", "build_remove", "build_undo", "build_save", "build_status"]
const EDGE_AIM := {"N": Vector3(0, 0, -1.5), "S": Vector3(0, 0, 1.5), "E": Vector3(1.5, 0, 0), "W": Vector3(-1.5, 0, 0)}

var ctl: PlayerBuildController

func _init(controller: PlayerBuildController = null) -> void:
	ctl = controller

static func handles(action: String) -> bool:
	return action in COMMANDS

static func ok(result := {}) -> Dictionary:
	return {"ok": true, "result": result}

static func err(code: String, message: String, extra := {}) -> Dictionary:
	var e := {"code": code, "message": message}
	e.merge(extra)
	return {"ok": false, "error": e}

func handle(action: String, req: Dictionary) -> Dictionary:
	if ctl == null or not is_instance_valid(ctl):
		return err("not_ready", "Player build is not set up in this scene.")
	match action:
		"build_mode":
			ctl.set_active(bool(req.get("on", not ctl.active)))
			return ok({"active": ctl.active})
		"build_list_pieces":
			var l := ctl.pieces.listing()
			l["grid"] = ctl.pieces.grid
			l["reach"] = [ctl.pieces.reach.x, ctl.pieces.reach.y]
			return ok(l)
		"build_place":
			return _place(req)
		"build_remove":
			var r := {}
			if bool(req.get("aim", false)):
				if not ctl.active:
					ctl.set_active(true)
				r = ctl.remove_aimed()
			else:
				r = ctl.remove_piece(String(req.get("id", "")), _by(req))
			return _wrap(r)
		"build_undo":
			return _wrap(ctl.undo())
		"build_save":
			var path := String(req.get("path", ""))
			if path == "" and req.has("slot"):
				path = ctl.default_path(String(req["slot"]))
			if path != "" and not (path.begins_with("user://") or path.begins_with("res://") or path.is_absolute_path()):
				return err("bad_request", "path must be user://, res:// or absolute")
			return _wrap(ctl.save(path))
		"build_status":
			return ok(ctl.status())
	return err("unknown_action", "Unknown build action '%s'. Try: %s." % [action, ", ".join(COMMANDS)])

func _by(req: Dictionary) -> String:
	return "agent:%s" % String(req.get("by", "grok"))

func _place(req: Dictionary) -> Dictionary:
	var piece := String(req.get("piece", ""))
	if piece == "":
		return err("bad_request", "build_place needs \"piece\" (see build_list_pieces).")
	var rot := float(req.get("rot", 0.0))
	var at := Vector3.ZERO
	if req.has("cell"):
		var c: Variant = req["cell"]
		if typeof(c) != TYPE_ARRAY or c.size() != 2:
			return err("bad_request", "cell must be [i, k].")
		var cell := float(ctl.pieces.grid["cell"])
		at = PBGrid.cell_center(Vector2i(int(c[0]), int(c[1])), cell)
		var oy := ctl.build_log.origin_y if ctl.build_log.has_origin else ctl.ground_y(at.x, at.z, ctl.player.global_position.y if ctl.player else 0.0)
		at.y = oy + float(req.get("level", 0)) * float(ctl.pieces.grid["level"])
		var edge := String(req.get("edge", "N")).to_upper()
		if EDGE_AIM.has(edge):
			at += EDGE_AIM[edge]
	elif req.has("pos"):
		var p: Variant = req["pos"]
		if typeof(p) != TYPE_ARRAY or p.size() != 3:
			return err("bad_request", "pos must be [x, y, z].")
		at = Vector3(float(p[0]), float(p[1]), float(p[2]))
	else:
		return err("bad_request", "build_place needs \"pos\": [x, y, z] or \"cell\": [i, k].")
	var r := ctl.place_at(piece, at, rot, {"snap": bool(req.get("snap", true)), "fine": bool(req.get("fine", false)),
		"on_piece": req.has("cell"), "by": _by(req)})
	return _wrap(r)

func _wrap(r: Dictionary) -> Dictionary:
	if bool(r.get("ok", false)):
		var out := r.duplicate()
		out.erase("ok")
		return ok(out)
	return err(String(r.get("error", "failed")), String(r.get("reason", r.get("error", "failed"))))
