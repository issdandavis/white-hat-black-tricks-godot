class_name CampusBridge
extends Node
## Talks to the CampusOS Python backend over the local 127.0.0.1 bridge:
##   python3 -m campus_os serve        (from /workspace/college-hacker-game)
## Routes: GET /health, POST /run, POST /lab/submit, POST /tool/transit.
## Everything is a sandbox on fictional data. If the bridge isn't running,
## callers get {"offline": true} and the terminal shows a friendly message.

signal finished(tag: String, ok: bool, data: Dictionary)

var base_url := "http://127.0.0.1:8765"
var timeout_s := 6.0

func request(tag: String, path: String, body = null) -> void:
	var http := HTTPRequest.new()
	http.timeout = timeout_s
	add_child(http)
	http.request_completed.connect(_on_done.bind(tag, http))
	var err: int
	if body == null:
		err = http.request(base_url + path)
	else:
		err = http.request(base_url + path, ["Content-Type: application/json"], HTTPClient.METHOD_POST, JSON.stringify(body))
	if err != OK:
		http.queue_free()
		finished.emit(tag, false, {"offline": true, "error": "request failed (%d)" % err})

func _on_done(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray, tag: String, http: HTTPRequest) -> void:
	http.queue_free()
	if result != HTTPRequest.RESULT_SUCCESS:
		finished.emit(tag, false, {"offline": true, "error": "no connection (result %d)" % result})
		return
	var parsed = JSON.parse_string(body.get_string_from_utf8())
	if typeof(parsed) != TYPE_DICTIONARY:
		finished.emit(tag, false, {"error": "bad reply (HTTP %d)" % code})
		return
	finished.emit(tag, code == 200, parsed)
