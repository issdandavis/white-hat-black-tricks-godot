class_name PBBuildLog
extends RefCounted
## The live build as data: placed pieces, undo stack and the JSON file format (schema player_build/live/1)
## that `wb import-live` reads (shared-tools/world_build/world_build/live_import.py).
## MIT License - original code for White Hat, Black Tricks.

const SCHEMA := "player_build/live/1"
const MAX_UNDO := 256

var build_id := ""
var slot := "playtest"
var author := "player"
var created := ""
var pieces := {}                    # id -> record (Dictionary, JSON-ready)
var order: Array[String] = []       # placement order
var undo_stack: Array[Dictionary] = []
var history: Array[Dictionary] = [] # compact op history (place/remove/undo), capped
var next_n := 1
var grid := {}                      # {"cell", "level", "thickness", "origin": [x, y, z]} once the first piece lands
var has_origin := false
var origin_y := 0.0

func _init(slot_name := "playtest", author_name := "player") -> void:
	slot = slot_name
	author = author_name
	created = Time.get_datetime_string_from_system(true) + "Z"
	build_id = "%s-%s" % [slot_name, created.replace("-", "").replace(":", "").replace("T", "").replace("Z", "")]

func new_id() -> String:
	var id := "p%04d" % next_n
	while pieces.has(id):
		next_n += 1
		id = "p%04d" % next_n
	next_n += 1
	return id

func count() -> int:
	return pieces.size()

func set_origin(y: float, grid_spec: Dictionary) -> void:
	if has_origin:
		return
	has_origin = true
	origin_y = y
	grid = {"cell": grid_spec.get("cell", 4.0), "level": grid_spec.get("level", 4.0),
		"thickness": grid_spec.get("thickness", 0.2), "origin": [0.0, snappedf(y, 0.0001), 0.0]}

func add(rec: Dictionary, undoable := true) -> void:
	var id := String(rec["id"])
	pieces[id] = rec
	if not order.has(id):
		order.append(id)
	_hist({"op": "place", "id": id, "piece": rec.get("piece", "")})
	if undoable:
		_push_undo({"op": "place", "id": id})

func remove(id: String, undoable := true) -> Dictionary:
	if not pieces.has(id):
		return {}
	var rec: Dictionary = pieces[id]
	pieces.erase(id)
	order.erase(id)
	_hist({"op": "remove", "id": id})
	if undoable:
		_push_undo({"op": "remove", "rec": rec.duplicate(true)})
	return rec

func pop_undo() -> Dictionary:
	if undo_stack.is_empty():
		return {}
	return undo_stack.pop_back()

func _push_undo(e: Dictionary) -> void:
	undo_stack.append(e)
	while undo_stack.size() > MAX_UNDO:
		undo_stack.pop_front()

func _hist(e: Dictionary) -> void:
	e["t"] = Time.get_ticks_msec()
	history.append(e)
	while history.size() > 2000:
		history.pop_front()

func ordered() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id in order:
		out.append(pieces[id])
	return out

func to_dict() -> Dictionary:
	return {"schema": SCHEMA, "build_id": build_id, "slot": slot, "author": author, "created": created,
		"saved": Time.get_datetime_string_from_system(true) + "Z", "engine": "Godot %s" % Engine.get_version_info()["string"],
		"grid": grid, "count": pieces.size(), "pieces": ordered(), "history": history.slice(maxi(0, history.size() - 500))}

func save(path: String) -> Error:
	var dir := path.get_base_dir()
	if dir != "" and not DirAccess.dir_exists_absolute(dir):
		var e := DirAccess.make_dir_recursive_absolute(dir)
		if e != OK:
			return e
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_string(JSON.stringify(to_dict(), " ", false))
	f.close()
	return OK

## Parse a saved file. Returns null (and pushes an error) if it is not a live build.
static func load_file(path: String) -> PBBuildLog:
	if not FileAccess.file_exists(path):
		push_error("PBBuildLog: %s does not exist" % path)
		return null
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return from_dict(d)

static func from_dict(d: Variant) -> PBBuildLog:
	if typeof(d) != TYPE_DICTIONARY or d.get("schema", "") != SCHEMA or typeof(d.get("pieces")) != TYPE_ARRAY:
		push_error("PBBuildLog: not a %s file" % SCHEMA)
		return null
	var b := PBBuildLog.new(String(d.get("slot", "playtest")), String(d.get("author", "player")))
	b.build_id = String(d.get("build_id", b.build_id))
	b.created = String(d.get("created", b.created))
	var g: Variant = d.get("grid", {})
	if typeof(g) == TYPE_DICTIONARY and not g.is_empty():
		b.grid = g
		b.has_origin = true
		b.origin_y = float(g.get("origin", [0, 0, 0])[1])
	var top := 0
	for rec in d["pieces"]:
		if typeof(rec) != TYPE_DICTIONARY or not rec.has("id"):
			continue
		b.pieces[String(rec["id"])] = rec
		b.order.append(String(rec["id"]))
		var n := String(rec["id"]).trim_prefix("p").to_int()
		top = maxi(top, n)
	b.next_n = top + 1
	return b

## Record helpers (records keep JSON-friendly arrays; these give typed values back).
static func rec_pos(rec: Dictionary) -> Vector3:
	var p: Array = rec["pos"]
	return Vector3(float(p[0]), float(p[1]), float(p[2]))

static func rec_box(rec: Dictionary) -> Dictionary:
	var fp: Array = rec["footprint"]
	return {"pos": rec_pos(rec), "footprint": Vector2(float(fp[0]), float(fp[1])), "height": float(rec["height"]),
		"rot_y": float(rec["rot_y"])}
