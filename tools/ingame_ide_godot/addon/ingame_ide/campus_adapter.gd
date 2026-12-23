class_name IdeCampusAdapter
extends IdeLanguageAdapter
## Runs .py files through the game's existing CampusOS sandbox (MIT, original).
## It wraps godot_slice's CampusBridge (scripts/campus_bridge.gd) by duck typing, so this addon never edits or
## depends on the game: any Node with  request(tag, path, body)  and a  finished(tag, ok, data)  signal works.
## The Python itself runs in tools/campusos / campus_os sandbox.run_code (policy-checked, subprocess, timeout),
## never in Godot. The file must define main(); its return value is printed.

var bridge: Object = null
var _state := "idle"
var _error := ""
var _print: Callable
var _tag := ""
static var _counter := 0

func _init(campus_bridge: Object = null) -> void:
	bridge = campus_bridge

func id() -> String:
	return "campusos-python"

func extensions() -> Array:
	return [".py"]

func is_async() -> bool:
	return true

func start(source: String, ctx: Dictionary) -> Dictionary:
	if bridge == null or not bridge.has_method("request") or not bridge.has_signal("finished"):
		return {"ok": false, "error": "CampusOS bridge not connected (Python runs need the CampusOS backend)"}
	if not "def main" in source:
		return {"ok": false, "error": "line 1: define main() so CampusOS knows what to run"}
	_counter += 1
	_tag = "ingame_ide_run_%d" % _counter
	_print = ctx.get("print", Callable())
	_state = "running"
	_error = ""
	if not bridge.is_connected("finished", _on_finished):
		bridge.connect("finished", _on_finished)
	bridge.call("request", _tag, "/run", {"code": source, "entry": "main", "args": [], "timeout": 5})
	return {"ok": true}

func _on_finished(tag: String, ok: bool, data: Dictionary) -> void:
	if tag != _tag or _state != "running":
		return
	if data.get("offline", false):
		_state = "error"
		_error = "CampusOS is offline (start it with: python3 -m campus_os serve)"
		return
	if not ok or data.get("ok", true) == false:
		_state = "error"
		_error = "%s %s" % [str(data.get("error", "error")), str(data.get("detail", "")).left(300)]
		return
	for l in str(data.get("stdout", "")).split("\n", false):
		if _print.is_valid():
			_print.call(l.left(2000))
	if data.has("result") and _print.is_valid():
		_print.call("result: " + JSON.stringify(data["result"]).left(2000))
	_state = "done"

func step(_budget_steps: int, _deadline_usec: int) -> String:
	return _state

func stop() -> void:
	if _state == "running":
		_state = "stopped"     # a late reply is ignored (tag no longer matches a running state)

func last_error() -> String:
	return _error
