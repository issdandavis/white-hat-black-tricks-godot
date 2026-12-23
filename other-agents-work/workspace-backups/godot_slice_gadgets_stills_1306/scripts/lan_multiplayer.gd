class_name LanMultiplayer
extends Node
## Dec 10: local LAN / loopback multiplayer for White Hat, Black Tricks so every bot on the shared box (and humans)
## can be in one live world and build together. OFF unless Godot gets a LAN flag, so single-player is unchanged.
##
##   host:   godot --path . -- --lan-host[=<port>] [--lan-port=<port>] [--bot-name=<slug>] [--bot-color=#rrggbb]
##   client: godot --path . -- --lan-join=127.0.0.1:7777 [--bot-name=<slug>] [--bot-color=#rrggbb]
##   + AgentBridge on its own port: --agent-bridge --agent-port=<port> (or --port <port>); add --headless for bots.
##
## Godot ENetMultiplayerPeer, server bound to 127.0.0.1 (default port 7777). Lives at /root/LanSession so the
## connection survives AgentBridge `reset` (scene reloads); it re-attaches to each new Main.
## Replicated: per-peer avatar (pos, yaw, anim, bot name, colour) at 15 Hz unreliable; join/leave/roster reliable.
## Building is host-authoritative: peers send place/remove/undo/save requests to the host, the host validates and
## applies them with its NetBuildController, then broadcasts the op (same id/piece/pos/rot/by) to every peer.
## Late joiners get the full build as a snapshot. Wire contract: docs/lan_multiplayer_status.md.

const PROTOCOL := "whbt-lan/1"
const DEFAULT_PORT := 7777
const MAX_CLIENTS := 16
const SEND_HZ := 15.0
const NODE_NAME := "LanSession"

var role := "off"            # host | client | off
var host_addr := "127.0.0.1"
var port := DEFAULT_PORT
var bot_name := ""
var bot_color := Color(0.36, 0.88, 0.9)
var color_given := false
var connected := false
var my_id := 0
var state := "idle"          # idle | listening | connecting | connected | failed | disconnected
var last_error := ""
var peers := {}              # id -> {id, name, color, pos: [x,y,z], yaw, anim}
var main: Node
var avatars := {}            # id -> LanAvatar
var undo_stacks := {}        # host: peer id -> Array of {op, id | rec}
var authority_log: PBBuildLog   # host: the shared build, kept across Main reloads
var stats := {"ops_applied": 0, "ops_requested": 0, "snapshots_in": 0, "snapshots_out": 0, "xf_in": 0, "xf_out": 0}
var _enet: ENetMultiplayerPeer
var _last_send_ms := -100000
var _seq := 0
var _results := {}
var _pending_snapshot: Variant = null
var _avatar_root: Node3D

# ------------------------------------------------------------------ CLI

## All args Godot got (engine + user, after "--"). LAN flags are read from both lists.
static func all_args() -> PackedStringArray:
	var out := PackedStringArray(OS.get_cmdline_args())
	out.append_array(OS.get_cmdline_user_args())
	return out

static func _val(args: PackedStringArray, flag: String) -> Variant:
	for i in args.size():
		if args[i] == flag:
			if i + 1 < args.size() and not args[i + 1].begins_with("--"):
				return args[i + 1]
			return ""
		if args[i].begins_with(flag + "="):
			return args[i].substr(flag.length() + 1)
	return null

## {} when no LAN flag was given (single-player), else {role, host, port, name, color, color_given}.
static func parse_args(args: PackedStringArray = all_args()) -> Dictionary:
	var h: Variant = _val(args, "--lan-host")
	var j: Variant = _val(args, "--lan-join")
	if h == null and j == null:
		return {}
	var cfg := {"role": "host" if h != null else "client", "host": "127.0.0.1", "port": DEFAULT_PORT}
	if h != null and String(h).is_valid_int():
		cfg["port"] = int(h)
	var lp: Variant = _val(args, "--lan-port")
	if lp != null and String(lp).is_valid_int():
		cfg["port"] = int(lp)
	if h == null:
		var s := String(j)
		if s.contains(":"):
			cfg["host"] = s.get_slice(":", 0) if s.get_slice(":", 0) != "" else "127.0.0.1"
			if s.get_slice(":", 1).is_valid_int():
				cfg["port"] = int(s.get_slice(":", 1))
		elif s != "":
			cfg["host"] = s
	var bn: Variant = _val(args, "--bot-name")
	cfg["name"] = slug(String(bn)) if bn != null else ""
	var bc: Variant = _val(args, "--bot-color")
	cfg["color_given"] = bc != null and Color.html_is_valid(String(bc))
	cfg["color"] = Color.html(String(bc)) if cfg["color_given"] else Color()
	return cfg

static func slug(s: String) -> String:
	var out := ""
	for ch in s.strip_edges().to_lower():
		out += ch if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9") or ch == "_" or ch == "-" else "_"
	return out.left(24)

## Deterministic colour from a slug (stable across runs and machines; no RNG).
static func color_for(name_s: String) -> Color:
	var h := 2166136261
	for b in name_s.to_utf8_buffer():
		h = ((h ^ b) * 16777619) & 0xFFFFFFFF
	return Color.from_hsv(float(h % 360) / 360.0, 0.62, 0.95)

## Session node if this run is a LAN run (made on first call), else null. Main calls this in _ready.
static func ensure(m: Node) -> LanMultiplayer:
	var cfg := parse_args()
	if cfg.is_empty():
		return null
	var root := m.get_tree().root
	var s := root.get_node_or_null(NODE_NAME) as LanMultiplayer
	if s == null:
		s = LanMultiplayer.new()
		s.name = NODE_NAME
		s.configure(cfg)
		root.add_child.call_deferred(s)
	s.attach_main.call_deferred(m)
	return s

## The running session (or null) from anywhere in the tree.
static func session(n: Node) -> LanMultiplayer:
	if n == null or not n.is_inside_tree():
		return null
	return n.get_tree().root.get_node_or_null(NODE_NAME) as LanMultiplayer

func configure(cfg: Dictionary) -> void:
	role = String(cfg["role"])
	host_addr = String(cfg["host"])
	port = int(cfg["port"])
	bot_name = String(cfg.get("name", ""))
	color_given = bool(cfg.get("color_given", false))
	if color_given:
		bot_color = cfg["color"]

# ------------------------------------------------------------------ lifecycle

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS     # the AgentBridge pauses the tree between steps; the net never pauses
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(_on_failed)
	multiplayer.server_disconnected.connect(_on_server_gone)
	_enet = ENetMultiplayerPeer.new()
	if role == "host":
		_enet.set_bind_ip("127.0.0.1")
		var e := _enet.create_server(port, MAX_CLIENTS)
		if e != OK:
			state = "failed"
			last_error = "create_server(%d) failed: %s" % [port, error_string(e)]
			printerr("LAN_HOST_FAILED port=%d err=%s" % [port, error_string(e)])
			return
		multiplayer.multiplayer_peer = _enet
		my_id = 1
		connected = true
		state = "listening"
		if bot_name == "":
			bot_name = "host"
		if not color_given:
			bot_color = color_for(bot_name)
		peers[1] = _entry(1, bot_name, bot_color)
		print("LAN_HOST_READY port=%d name=%s" % [port, bot_name])
	else:
		var e := _enet.create_client(host_addr, port)
		if e != OK:
			state = "failed"
			last_error = "create_client(%s:%d) failed: %s" % [host_addr, port, error_string(e)]
			printerr("LAN_JOIN_FAILED %s:%d err=%s" % [host_addr, port, error_string(e)])
			return
		multiplayer.multiplayer_peer = _enet
		state = "connecting"
		print("LAN_JOINING %s:%d" % [host_addr, port])

func _exit_tree() -> void:
	if multiplayer and multiplayer.multiplayer_peer == _enet:
		multiplayer.multiplayer_peer = null
	if _enet:
		_enet.close()

func in_session() -> bool:
	return role != "off" and connected

func is_host() -> bool:
	return role == "host"

func ctl() -> NetBuildController:
	if main == null or not is_instance_valid(main):
		return null
	return main.get("player_build") as NetBuildController

## Called (deferred) from every new Main: avatars + build controller hook-up.
func attach_main(m: Node) -> void:
	main = m
	avatars.clear()
	_avatar_root = Node3D.new()
	_avatar_root.name = "LanAvatars"
	_avatar_root.process_mode = Node.PROCESS_MODE_ALWAYS
	m.add_child(_avatar_root)
	var c := ctl()
	if c:
		c.net = self
		if is_host():
			if authority_log != null:
				c.apply_snapshot(_log_dict(authority_log))
			authority_log = c.build_log
		elif _pending_snapshot != null:
			_apply_snapshot(_pending_snapshot)
			_pending_snapshot = null
		elif connected:
			_rpc_want_snapshot.rpc_id(1)
	_sync_avatars()
	print("LAN_ATTACHED role=%s id=%d name=%s" % [role, my_id, bot_name])

func _entry(id: int, n: String, col: Color) -> Dictionary:
	return {"id": id, "name": n, "color": "#" + col.to_html(false), "pos": [0.0, 0.0, 0.0], "yaw": 0.0, "anim": "idle"}

# ------------------------------------------------------------------ connection events

func _on_connected() -> void:
	my_id = multiplayer.get_unique_id()
	connected = true
	state = "connected"
	if bot_name == "":
		bot_name = "peer_%d" % my_id
	if not color_given:
		bot_color = color_for(bot_name)
	peers[my_id] = _entry(my_id, bot_name, bot_color)
	print("LAN_CONNECTED id=%d name=%s" % [my_id, bot_name])
	_rpc_hello.rpc_id(1, PROTOCOL, bot_name, "#" + bot_color.to_html(false))

func _on_failed() -> void:
	connected = false
	state = "failed"
	last_error = "could not reach %s:%d" % [host_addr, port]
	printerr("LAN_CONNECT_FAILED %s:%d" % [host_addr, port])

func _on_server_gone() -> void:
	connected = false
	state = "disconnected"
	last_error = "host closed the session"
	for id in peers.keys():
		if id != my_id:
			_drop(id)
	print("LAN_HOST_GONE")

func _on_peer_connected(id: int) -> void:
	if is_host():
		print("LAN_PEER_CONNECTED id=%d" % id)

func _on_peer_disconnected(id: int) -> void:
	_drop(id)
	if is_host():
		print("LAN_PEER_LEFT id=%d" % id)
		_rpc_roster.rpc(peers)

func _drop(id: int) -> void:
	peers.erase(id)
	var a = avatars.get(id)
	avatars.erase(id)
	if a != null and is_instance_valid(a):
		a.queue_free()

# ------------------------------------------------------------------ roster / avatars (reliable)

@rpc("any_peer", "call_remote", "reliable")
func _rpc_hello(proto: String, n: String, col_hex: String) -> void:
	if not is_host():
		return
	var sid := multiplayer.get_remote_sender_id()
	if proto != PROTOCOL:
		printerr("LAN_PROTOCOL_MISMATCH id=%d %s" % [sid, proto])
	var nm := slug(n) if slug(n) != "" else "peer_%d" % sid
	var used := {}
	for id in peers:
		if id != sid:
			used[String(peers[id]["name"])] = true
	var base := nm
	var k := 2
	while used.has(nm):
		nm = "%s_%d" % [base, k]
		k += 1
	var col := Color.html(col_hex) if Color.html_is_valid(col_hex) else color_for(nm)
	peers[sid] = _entry(sid, nm, col)
	undo_stacks[sid] = undo_stacks.get(sid, [])
	print("LAN_HELLO id=%d name=%s" % [sid, nm])
	_rpc_roster.rpc(peers)
	_sync_avatars()
	_send_snapshot(sid)

@rpc("authority", "call_remote", "reliable")
func _rpc_roster(table: Dictionary) -> void:
	var keep := {}
	for id in table:
		var e: Dictionary = (table[id] as Dictionary).duplicate(true)
		if peers.has(id) and id != 1:      # keep the newest transform we already have from that peer
			e["pos"] = peers[id]["pos"]
			e["yaw"] = peers[id]["yaw"]
			e["anim"] = peers[id]["anim"]
		keep[int(id)] = e
	if keep.has(my_id):
		bot_name = String(keep[my_id]["name"])   # the host may have de-duplicated our name
		bot_color = Color.html(String(keep[my_id]["color"]))
	for id in peers.keys():
		if not keep.has(id):
			_drop(id)
	peers = keep
	_sync_avatars()

func _sync_avatars() -> void:
	if _avatar_root == null or not is_instance_valid(_avatar_root):
		return
	for id in avatars.keys():
		var old = avatars[id]
		if not peers.has(id) or not is_instance_valid(old):
			if is_instance_valid(old):
				old.queue_free()
			avatars.erase(id)
	for id in peers:
		if id == my_id:
			continue
		var e: Dictionary = peers[id]
		var a = avatars.get(id)
		if a == null or not is_instance_valid(a):
			a = LanAvatar.new().setup(id, String(e["name"]), Color.html(String(e["color"])))
			_avatar_root.add_child(a)
			avatars[id] = a
		else:
			a.set_meta_info(String(e["name"]), Color.html(String(e["color"])))
		var p: Array = e["pos"]
		if not (p[0] == 0.0 and p[1] == 0.0 and p[2] == 0.0):
			a.set_state(Vector3(p[0], p[1], p[2]), float(e["yaw"]), String(e["anim"]))

# ------------------------------------------------------------------ transforms (unreliable, ~15 Hz)

func _process(_delta: float) -> void:
	if not in_session() or main == null or not is_instance_valid(main) or main.get("player") == null:
		return
	var now := Time.get_ticks_msec()            # wall clock: the bridge's fast mode runs frames far faster than 60 Hz
	if now - _last_send_ms < int(1000.0 / SEND_HZ):
		return
	_last_send_ms = now
	var st := local_state()
	if peers.has(my_id):
		peers[my_id]["pos"] = st["pos"]
		peers[my_id]["yaw"] = st["yaw"]
		peers[my_id]["anim"] = st["anim"]
	if multiplayer.get_peers().is_empty():
		return
	_rpc_xf.rpc(Vector3(st["pos"][0], st["pos"][1], st["pos"][2]), float(st["yaw"]), String(st["anim"]))
	stats["xf_out"] += 1

func local_state() -> Dictionary:
	var pl: Node3D = main.player
	var p := pl.global_position
	var v: Vector3 = pl.get("velocity") if pl.get("velocity") != null else Vector3.ZERO
	var sp := Vector2(v.x, v.z).length()
	var an := "idle"
	var c := ctl()
	if c != null and c.active:
		an = "build"
	elif String(pl.get("board_state")) == "ride":
		an = "skate"
	elif pl is CharacterBody3D and not (pl as CharacterBody3D).is_on_floor() and absf(v.y) > 0.5:
		an = "jump"
	elif sp > 2.5:
		an = "run"
	elif sp > 0.2:
		an = "walk"
	return {"pos": [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)], "yaw": snappedf(float(pl.get("yaw")), 0.001), "anim": an}

@rpc("any_peer", "call_remote", "unreliable")
func _rpc_xf(pos: Vector3, yaw: float, anim: String) -> void:
	var sid := multiplayer.get_remote_sender_id()
	if not peers.has(sid):
		return
	stats["xf_in"] += 1
	peers[sid]["pos"] = [snappedf(pos.x, 0.001), snappedf(pos.y, 0.001), snappedf(pos.z, 0.001)]
	peers[sid]["yaw"] = snappedf(yaw, 0.001)
	peers[sid]["anim"] = anim if anim in LanAvatar.ANIMS else "idle"
	var a = avatars.get(sid)
	if a != null and is_instance_valid(a):
		a.set_state(pos, yaw, peers[sid]["anim"])
	elif _avatar_root != null and is_instance_valid(_avatar_root):
		_sync_avatars()

# ------------------------------------------------------------------ build: requests (any peer -> host)

func _next_seq() -> int:
	_seq += 1
	return _seq

func _send_req(req: Dictionary) -> Dictionary:
	var seq := _next_seq()
	stats["ops_requested"] += 1
	_rpc_req.rpc_id(1, seq, req)
	return {"ok": true, "pending": true, "req": seq, "op": req["op"]}

func request_place(key: String, pos: Vector3, rot_y: float, by: String) -> Dictionary:
	var req := {"op": "place", "key": key, "pos": [pos.x, pos.y, pos.z], "rot": rot_y, "by": by}
	return _host_apply(1, req) if is_host() else _send_req(req)

func request_remove(id: String, by: String) -> Dictionary:
	var req := {"op": "remove", "id": id, "by": by}
	return _host_apply(1, req) if is_host() else _send_req(req)

func request_undo() -> Dictionary:
	var req := {"op": "undo"}
	return _host_apply(1, req) if is_host() else _send_req(req)

func request_save(path: String) -> Dictionary:
	var req := {"op": "save", "path": path}
	return _host_apply(1, req) if is_host() else _send_req(req)

## Bridge helper: wait (wall clock) for the host's answer to request `seq`.
func wait_result(seq: int, timeout_s := 5.0) -> Dictionary:
	var t0 := Time.get_ticks_msec()
	while not _results.has(seq):
		if Time.get_ticks_msec() - t0 > int(timeout_s * 1000.0) or not in_session():
			return {"ok": false, "error": "lan_timeout", "reason": "no answer from the host in %.1f s" % timeout_s}
		await get_tree().process_frame
	var r: Dictionary = _results[seq]
	_results.erase(seq)
	return r

@rpc("any_peer", "call_remote", "reliable")
func _rpc_req(seq: int, req: Dictionary) -> void:
	if not is_host():
		return
	var sid := multiplayer.get_remote_sender_id()
	var res := _host_apply(sid, req)
	_rpc_result.rpc_id(sid, seq, res)

@rpc("authority", "call_remote", "reliable")
func _rpc_result(seq: int, res: Dictionary) -> void:
	_results[seq] = res

# ------------------------------------------------------------------ build: host authority

func _tag(pid: int, by: String) -> String:
	var n := String(peers.get(pid, {}).get("name", "peer_%d" % pid))
	if by.begins_with("agent"):
		return "agent:" + n
	if by == "undo":
		return "undo"
	return "player:" + n

func _player_positions() -> Array:
	var out: Array = []
	for id in peers:
		var p: Array = peers[id]["pos"]
		if id == my_id and main != null and is_instance_valid(main):
			out.append(main.player.global_position)
		elif not (p[0] == 0.0 and p[1] == 0.0 and p[2] == 0.0):
			out.append(Vector3(p[0], p[1], p[2]))
	return out

func _host_apply(pid: int, req: Dictionary) -> Dictionary:
	var c := ctl()
	if c == null:
		return {"ok": false, "error": "not_ready", "reason": "the host has no world loaded"}
	var stack: Array = undo_stacks.get(pid, [])
	undo_stacks[pid] = stack
	match String(req.get("op", "")):
		"place":
			var def := c.pieces.find(String(req.get("key", "")))
			if def.is_empty():
				return {"ok": false, "error": "unknown_piece", "reason": "no piece '%s'" % req.get("key", "")}
			var pa: Array = req.get("pos", [0, 0, 0])
			var pos := Vector3(float(pa[0]), float(pa[1]), float(pa[2]))
			var rot := float(req.get("rot", 0.0))
			var v := c.validate_net(def, pos, rot, _player_positions())
			if not bool(v["valid"]):
				return {"ok": false, "error": "blocked", "reason": String(v["reason"])}
			c.applying = true
			var r := c._commit(def, pos, rot, _tag(pid, String(req.get("by", "player"))), "", false)
			c.applying = false
			if not bool(r.get("ok", false)):
				return r
			stack.append({"op": "place", "id": String(r["id"])})
			_broadcast({"op": "place", "rec": r["record"]})
			return r
		"remove":
			var id := String(req.get("id", ""))
			if not c.build_log.pieces.has(id):
				return {"ok": false, "error": "unknown_id", "reason": "no piece '%s'" % id}
			var tag := _tag(pid, String(req.get("by", "player")))
			var r := c.apply_remove(id, tag)
			if bool(r.get("ok", false)):
				stack.append({"op": "remove", "rec": (r["record"] as Dictionary).duplicate(true)})
				_broadcast({"op": "remove", "id": id, "by": tag})
			return r
		"undo":
			while not stack.is_empty():
				var e: Dictionary = stack.pop_back()
				if e["op"] == "place":
					if not c.build_log.pieces.has(String(e["id"])):
						continue          # someone else already removed it: undo the step before
					var r := c.apply_remove(String(e["id"]), "undo")
					_broadcast({"op": "remove", "id": String(e["id"]), "by": "undo"})
					r["undid"] = "place"
					return r
				var rec: Dictionary = e["rec"]
				if c.build_log.pieces.has(String(rec["id"])):
					continue
				var r2 := c.apply_record(rec)
				if bool(r2.get("ok", false)):
					_broadcast({"op": "place", "rec": c.build_log.pieces[String(rec["id"])]})
				r2["undid"] = "remove"
				return r2
			return {"ok": false, "error": "nothing_to_undo", "reason": "nothing of yours to undo"}
		"save":
			var path := String(req.get("path", ""))
			var r := c.apply_save(path)
			r["saved_by"] = "host"
			r["host"] = String(peers.get(1, {}).get("name", "host"))
			return r
	return {"ok": false, "error": "bad_request", "reason": "unknown op '%s'" % req.get("op", "")}

func _broadcast(op: Dictionary) -> void:
	stats["ops_applied"] += 1
	if not multiplayer.get_peers().is_empty():
		_rpc_op.rpc(op)

@rpc("authority", "call_remote", "reliable")
func _rpc_op(op: Dictionary) -> void:
	var c := ctl()
	if c == null:
		return        # no world right now; the snapshot on attach catches us up
	stats["ops_applied"] += 1
	match String(op.get("op", "")):
		"place":
			c.apply_record(op["rec"])
		"remove":
			if c.build_log.pieces.has(String(op["id"])):
				c.apply_remove(String(op["id"]), String(op.get("by", "host")))

# ------------------------------------------------------------------ snapshots (late join / reload)

func _log_dict(b: PBBuildLog) -> Dictionary:
	var d := b.to_dict()
	d.erase("history")
	d["next_n"] = b.next_n
	return d

func _send_snapshot(pid: int) -> void:
	var c := ctl()
	var snap := c.snapshot() if c != null else (_log_dict(authority_log) if authority_log != null else {})
	if snap.is_empty():
		return
	stats["snapshots_out"] += 1
	_rpc_snapshot.rpc_id(pid, snap)

@rpc("any_peer", "call_remote", "reliable")
func _rpc_want_snapshot() -> void:
	if is_host():
		_send_snapshot(multiplayer.get_remote_sender_id())

@rpc("authority", "call_remote", "reliable")
func _rpc_snapshot(snap: Dictionary) -> void:
	stats["snapshots_in"] += 1
	if ctl() == null:
		_pending_snapshot = snap
		return
	_apply_snapshot(snap)

func _apply_snapshot(snap: Dictionary) -> void:
	var c := ctl()
	c.applying = true
	var n := c.apply_snapshot(snap)
	c.applying = false
	print("LAN_SNAPSHOT pieces=%d" % n)

# ------------------------------------------------------------------ observation

func build_count() -> int:
	var c := ctl()
	return c.build_log.count() if c != null else 0

func build_ids() -> Array:
	var c := ctl()
	return Array(c.build_log.order).duplicate() if c != null else []

func _avatar_count() -> int:
	var n := 0
	for id in avatars:
		if is_instance_valid(avatars[id]) and (avatars[id] as Node).is_inside_tree():
			n += 1
	return n

## Full piece records in placement order (lan_status {"records": true}; the sync test compares these).
func build_records() -> Array:
	var c := ctl()
	return Array(c.build_log.ordered()).duplicate(true) if c != null else []

## obs["lan"] / lan_status: where every teammate is, what they are doing, how big the shared build is.
func obs() -> Dictionary:
	if main != null and is_instance_valid(main) and main.get("player") != null and peers.has(my_id):
		var st := local_state()
		peers[my_id]["pos"] = st["pos"]
		peers[my_id]["yaw"] = st["yaw"]
		peers[my_id]["anim"] = st["anim"]
	var ids: Array = peers.keys()
	ids.sort()
	var list: Array = []
	for id in ids:
		var e: Dictionary = (peers[id] as Dictionary).duplicate(true)
		e["me"] = id == my_id
		e["host"] = id == 1
		list.append(e)
	return {"protocol": PROTOCOL, "role": role, "state": state, "connected": connected, "peer_id": my_id,
		"bot_name": bot_name, "color": "#" + bot_color.to_html(false), "host": host_addr, "port": port,
		"peer_count": list.size(), "peers": list, "avatars": _avatar_count(), "build": {"pieces": build_count(), "ids": build_ids(),
		"authority": "host"}, "last_error": last_error, "stats": stats.duplicate()}
