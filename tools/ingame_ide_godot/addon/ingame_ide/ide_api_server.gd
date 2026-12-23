class_name IdeApiServer
extends Node
## Local JSON API for agents, scripts and LAN tools (MIT, original). HTTP/1.1 + JSON-RPC 2.0 on 127.0.0.1 ONLY by
## default. A fresh random token per session is written to user://ingame_ide/api_session.json (never printed or
## logged); every /rpc call needs  Authorization: Bearer <token>. Requests with a browser Origin header are refused.
## A token bucket rate-limits calls. Every agent call goes through IdeCore.execute(source "api"), so the in-game
## "agent typing" chip shows it.
##
##   POST /rpc  {"jsonrpc":"2.0","id":1,"method":"insert_text","params":{"text":"print(1)"}}
##   GET  /health  -> {"ok":true,"protocol":"ingame-ide/1"}   (no auth, no secrets)
## Methods: see METHODS. Events: subscribe {"events":[...]} -> {"subscription"}, then poll_events (long-poll).

const PROTOCOL := "ingame-ide/1"
const METHODS := ["list_files", "read_file", "write_file", "open_file", "save_file", "get_buffer", "set_buffer", "insert_text",
	"backspace", "move", "undo", "redo", "run", "stop", "get_output", "get_cursor", "set_cursor", "set_selection", "get_state",
	"subscribe", "unsubscribe", "poll_events",
	"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"]
## Embodied agents: these manage the session's character and seat; every other method needs a seated character.
const PRESENCE_METHODS := ["spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"]
const MAX_BODY := 1024 * 1024
const MAX_CONNS := 16
const MAX_WAIT_MS := 25000
const IDLE_TIMEOUT_MS := 10000

var core: IdeCore
var presence: IdePresence = null   # set by IngameIde.start_api: agents must be seated characters
## Extra method providers (e.g. EmbodiedBodyApi): objects with handles(method) -> bool and
## call_method(method, params, presence, client) -> Dictionary. They get the embodied session registry and do their
## own per-character checks (a body method never needs a seat; IDE methods still do).
var extensions: Array = []
var port := 47615
var bind_address := "127.0.0.1"
var allow_lan := false
var token := ""
var session_path := "user://ingame_ide/api_session.json"
var rate_per_sec := 20.0
var burst := 40.0
var listening := false
var calls := 0
var rejected_auth := 0
var rate_limited := 0
var _bucket := 40.0
var _bucket_t := 0
var _server: TCPServer
var _conns: Array = []          # {"peer", "buf", "t0", "wait"}
var _subs := {}                 # id -> {"events": Array, "client": String}
var _sub_n := 0


## Start listening. opts: {"port": int (0 = any free), "bind": "127.0.0.1", "allow_lan": false, "session_path", "rate_per_sec", "burst"}
## Returns {"ok", "port"} or {"ok": false, "error"}. Never returns or prints the token (it is in the session file).
func start(c: IdeCore, opts := {}) -> Dictionary:
	core = c
	port = int(opts.get("port", port))
	allow_lan = bool(opts.get("allow_lan", false))
	session_path = str(opts.get("session_path", session_path))
	rate_per_sec = float(opts.get("rate_per_sec", rate_per_sec))
	burst = float(opts.get("burst", burst))
	var want := str(opts.get("bind", "127.0.0.1"))
	if not bind_allowed(want, allow_lan):
		return {"ok": false, "error": "bind_refused", "detail": "the IDE API binds to 127.0.0.1 only (LAN needs allow_lan and a private address)"}
	if not session_path.begins_with("user://"):
		return {"ok": false, "error": "bad_session_path"}
	bind_address = want
	_server = TCPServer.new()
	var e := _server.listen(port, bind_address)
	if e != OK:
		return {"ok": false, "error": "listen_failed", "detail": str(e)}
	port = _server.get_local_port()
	token = Crypto.new().generate_random_bytes(24).hex_encode()
	var w := _write_session()
	if not w:
		_server.stop()
		return {"ok": false, "error": "session_file_failed"}
	_bucket = burst
	_bucket_t = Time.get_ticks_msec()
	listening = true
	set_process(true)
	print("INGAME_IDE_API_READY port=%d bind=%s session=%s" % [port, bind_address, ProjectSettings.globalize_path(session_path)])
	return {"ok": true, "port": port, "bind": bind_address}


## Loopback always; LAN only with allow_lan and an RFC 1918 address. Never a wildcard.
static func bind_allowed(addr: String, lan: bool) -> bool:
	if addr == "127.0.0.1":
		return true
	if not lan or not addr.is_valid_ip_address():
		return false
	if addr.begins_with("10.") or addr.begins_with("192.168."):
		return true
	if addr.begins_with("172."):
		var o := addr.split(".")
		return o.size() == 4 and int(o[1]) >= 16 and int(o[1]) <= 31
	return false


func _write_session() -> bool:
	DirAccess.make_dir_recursive_absolute(session_path.get_base_dir())
	var f := FileAccess.open(session_path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify({"protocol": PROTOCOL, "url": "http://%s:%d/rpc" % [bind_address, port], "port": port,
		"token": token, "pid": OS.get_process_id(), "started_unix": int(Time.get_unix_time_from_system())}))
	f.close()
	return true


func stop() -> void:
	listening = false
	for c in _conns:
		c["peer"].disconnect_from_host()
	_conns.clear()
	if _server:
		_server.stop()
	if FileAccess.file_exists(session_path):
		DirAccess.remove_absolute(session_path)


func _exit_tree() -> void:
	if listening:
		stop()


func _process(_delta: float) -> void:
	if not listening:
		return
	while _server.is_connection_available():
		var peer := _server.take_connection()
		if _conns.size() >= MAX_CONNS:
			peer.disconnect_from_host()
			continue
		_conns.append({"peer": peer, "buf": PackedByteArray(), "t0": Time.get_ticks_msec(), "wait": {}})
	var now := Time.get_ticks_msec()
	for c in _conns.duplicate():
		var peer: StreamPeerTCP = c["peer"]
		peer.poll()
		if peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
			_conns.erase(c)
			continue
		if not c["wait"].is_empty():
			_service_wait(c, now)
			continue
		var n := peer.get_available_bytes()
		if n > 0:
			var r := peer.get_data(mini(n, MAX_BODY + 8192))
			if r[0] == OK:
				c["buf"].append_array(r[1])
		if c["buf"].size() > MAX_BODY + 8192:
			_reply(c, 413, {"error": {"code": -32600, "message": "request too large"}})
			continue
		var req := parse_http(c["buf"])
		if req.get("complete", false):
			_handle(c, req)
		elif now - int(c["t0"]) > IDLE_TIMEOUT_MS:
			_reply(c, 408, {"error": {"code": -32600, "message": "timeout"}})


## Parse an HTTP request from raw bytes: {"complete", "method", "path", "headers" (lower-case), "body"}.
static func parse_http(buf: PackedByteArray) -> Dictionary:
	var text := buf.get_string_from_ascii()
	var he := text.find("\r\n\r\n")
	if he < 0:
		return {"complete": false}
	var head := text.substr(0, he).split("\r\n")
	var first := head[0].split(" ")
	if first.size() < 2:
		return {"complete": true, "method": "", "path": "", "headers": {}, "body": ""}
	var headers := {}
	for i in range(1, head.size()):
		var k := head[i].find(":")
		if k > 0:
			headers[head[i].substr(0, k).strip_edges().to_lower()] = head[i].substr(k + 1).strip_edges()
	var length := int(headers.get("content-length", "0"))
	var body_start := he + 4
	if buf.size() < body_start + length:
		return {"complete": false}
	return {"complete": true, "method": first[0], "path": first[1], "headers": headers,
		"body": buf.slice(body_start, body_start + length).get_string_from_utf8()}


static func _ct_equal(a: String, b: String) -> bool:
	if a.length() != b.length() or a.is_empty():
		return false
	var diff := 0
	for i in a.length():
		diff |= a.unicode_at(i) ^ b.unicode_at(i)
	return diff == 0


func _take_token() -> bool:
	var now := Time.get_ticks_msec()
	_bucket = minf(burst, _bucket + (now - _bucket_t) * 0.001 * rate_per_sec)
	_bucket_t = now
	if _bucket < 1.0:
		return false
	_bucket -= 1.0
	return true


func _handle(c: Dictionary, req: Dictionary) -> void:
	var h: Dictionary = req["headers"]
	if h.has("origin"):
		_reply(c, 403, {"error": {"code": -32003, "message": "browser origins are not allowed"}})
		return
	if req["method"] == "GET" and req["path"] == "/health":
		_reply(c, 200, {"ok": true, "protocol": PROTOCOL})
		return
	if req["method"] != "POST" or req["path"] != "/rpc":
		_reply(c, 404, {"error": {"code": -32601, "message": "not found"}})
		return
	var auth := str(h.get("authorization", ""))
	if not auth.begins_with("Bearer ") or not _ct_equal(auth.substr(7).strip_edges(), token):
		rejected_auth += 1
		_reply(c, 401, {"jsonrpc": "2.0", "id": null, "error": {"code": -32001, "message": "unauthorized"}})
		return
	if not _take_token():
		rate_limited += 1
		_reply(c, 429, {"jsonrpc": "2.0", "id": null, "error": {"code": -32029, "message": "rate limited",
			"data": {"retry_after_ms": int(1000.0 / maxf(rate_per_sec, 0.1))}}})
		return
	var jp := JSON.new()
	var msg = jp.data if jp.parse(str(req["body"])) == OK else null
	if typeof(msg) != TYPE_DICTIONARY:
		_reply(c, 400, {"jsonrpc": "2.0", "id": null, "error": {"code": -32700, "message": "parse error"}})
		return
	var client := _clean_client(str(h.get("x-ide-client", "agent")))
	var res := dispatch(str(msg.get("method", "")), msg.get("params", {}) if msg.get("params", {}) is Dictionary else {}, client, c)
	if res.has("__wait"):
		c["wait"] = res["__wait"]
		c["wait"]["id"] = msg.get("id")
		return
	_reply_rpc(c, msg.get("id"), res)


static func _clean_client(s: String) -> String:
	var out := ""
	for ch in s.left(32):
		if (ch >= "a" and ch <= "z") or (ch >= "A" and ch <= "Z") or (ch >= "0" and ch <= "9") or ch in ["-", "_", " ", "."]:
			out += ch
	return out if out != "" else "agent"


## Run one API method. Returns the result dictionary ({"ok": false, ...} for errors).
func dispatch(method: String, params: Dictionary, client := "agent", conn: Dictionary = {}) -> Dictionary:
	calls += 1
	var target := core
	for ext in extensions:
		if ext != null and ext.has_method("handles") and ext.handles(method):
			return ext.call_method(method, params, presence, client)
	if presence != null:
		if method in PRESENCE_METHODS:
			var pr = presence.presence_call(method, params, client)
			return pr
		if not method in METHODS:
			return {"ok": false, "error": "unknown_method", "detail": method}
		var sc := presence._seated_core(str(params.get("session", "")))
		if not sc["ok"]:
			return {"ok": false, "error": sc["error"], "detail": sc["detail"]}
		target = sc["core"]
		if not client.begins_with(str(presence.characters[sc["character"]]["name"])):
			client = "%s (%s)" % [presence.characters[sc["character"]]["name"], client]
	if not method in METHODS:
		return {"ok": false, "error": "unknown_method", "detail": method}
	match method:
		"subscribe":
			_sub_n += 1
			var id := "sub%d" % _sub_n
			var ev: Array = params["events"] if params.get("events") is Array else []
			_subs[id] = {"events": ev, "client": client, "core": target}
			if _subs.size() > 32:
				_subs.erase(_subs.keys()[0])
			return {"ok": true, "subscription": id, "seq": target.last_seq()}
		"unsubscribe":
			return {"ok": _subs.erase(str(params.get("subscription", "")))}
		"poll_events":
			var id := str(params.get("subscription", ""))
			if not _subs.has(id):
				return {"ok": false, "error": "no_subscription"}
			var since := int(params.get("since", 0))
			var evs: Array = (_subs[id].get("core", core) as IdeCore).events_since(since, _subs[id]["events"])
			var wait := clampi(int(params.get("wait_ms", 0)), 0, MAX_WAIT_MS)
			if evs.is_empty() and wait > 0 and not conn.is_empty():
				return {"__wait": {"sub": id, "since": since, "deadline": Time.get_ticks_msec() + wait}}
			return {"ok": true, "events": evs, "seq": (_subs[id].get("core", core) as IdeCore).last_seq()}
	return target.execute(method, params, "api", client)


func _service_wait(c: Dictionary, now: int) -> void:
	var w: Dictionary = c["wait"]
	if not _subs.has(w["sub"]):
		_reply_rpc(c, w["id"], {"ok": false, "error": "no_subscription"})
		return
	var wc: IdeCore = _subs[w["sub"]].get("core", core)
	var evs := wc.events_since(int(w["since"]), _subs[w["sub"]]["events"])
	if not evs.is_empty() or now >= int(w["deadline"]):
		_reply_rpc(c, w["id"], {"ok": true, "events": evs, "seq": wc.last_seq()})


func _reply_rpc(c: Dictionary, id, res: Dictionary) -> void:
	if res.get("ok", false):
		_reply(c, 200, {"jsonrpc": "2.0", "id": id, "result": res})
	else:
		_reply(c, 200, {"jsonrpc": "2.0", "id": id, "error": {"code": -32000, "message": str(res.get("error", "error")),
			"data": res}})


func _reply(c: Dictionary, code: int, obj: Dictionary) -> void:
	var body := JSON.stringify(obj).to_utf8_buffer()
	var reason: String = {200: "OK", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 408: "Request Timeout",
		413: "Payload Too Large", 429: "Too Many Requests"}.get(code, "OK")
	var head := "HTTP/1.1 %d %s\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\nCache-Control: no-store\r\n\r\n" % [code, reason, body.size()]
	var peer: StreamPeerTCP = c["peer"]
	peer.put_data(head.to_ascii_buffer())
	peer.put_data(body)
	peer.disconnect_from_host()
	_conns.erase(c)
