class_name EmbodiedTrainServer
extends Node
## Lock-step training server (MIT, original). One headless Godot process holds an EmbodiedArena of N bodies; a Python
## trainer drives it over a local TCP socket (127.0.0.1 only). Physics never advances unless the trainer asks:
## while waiting for a command the server blocks inside _physics_process, so every step is exactly reproducible.
##
## Frame: 4-byte little-endian length + UTF-8 JSON. Float arrays travel as base64 float32 ("*_b64").
##   {"cmd":"hello"}                                    -> dims, names, limits, poses, physics rate
##   {"cmd":"reset","pose":"quadruped","seeds":[..],"noise":0.05}   -> obs, extras
##   {"cmd":"step","actions_b64":..,"mode":"target","repeat":2}     -> obs, extras (after repeat physics ticks)
##   {"cmd":"set_policy","policy":{..}|null,"enabled":true}         -> every body runs the GDScript policy
##   {"cmd":"run","ticks":600}                                       -> obs, extras after free-running ticks
##   {"cmd":"policy_forward","policy":{..},"obs_b64":..,"t":[..]}  -> actions from the GDScript MLP (parity tests)
##   {"cmd":"quit"}
## Prints  EMB_READY {"port": N}  on stdout when listening.

const PROTOCOL := "embodied-train/1"
const IDLE_LIMIT_MS := 900000

var arena: EmbodiedArena
var port := 0
var _server := TCPServer.new()
var _peer: StreamPeerTCP = null
var _steps_left := 0
var _reply_after_steps := false
var _quit := false
var commands := 0


func start(a: EmbodiedArena, want_port := 0) -> int:
	arena = a
	var err := _server.listen(want_port, "127.0.0.1")
	if err != OK:
		push_error("EmbodiedTrainServer: listen failed %d" % err)
		return -1
	port = _server.get_local_port()
	print("EMB_READY ", JSON.stringify({"port": port, "bodies": arena.bodies.size(), "protocol": PROTOCOL}))
	return port


func _physics_process(dt: float) -> void:
	if arena == null or _quit:
		return
	if _steps_left > 0:
		arena.step_all(dt)
		_steps_left -= 1
		return
	if _reply_after_steps:
		_reply_after_steps = false
		_send(_obs_reply())
	while not _quit:
		var msg := _recv()
		if msg.is_empty():
			_quit = true
			get_tree().quit(0)
			return
		commands += 1
		var cmd := str(msg.get("cmd", ""))
		if cmd == "step" or cmd == "run":
			var n := 0
			if cmd == "step":
				var acts := _floats(msg, "actions")
				var nb := arena.bodies.size()
				var dof_n := arena.bodies[0].dof_count() if nb > 0 else 0
				var tg_n := arena.bodies[0].tendon_group_count() if nb > 0 else 0
				var na := acts.size() / maxi(nb, 1)
				var ok_dim := (na == dof_n) or (tg_n > 0 and na == dof_n + tg_n)
				if not ok_dim or acts.size() != na * nb:
					_send({"ok": false, "error": "bad_actions", "detail": "need %d or %d floats" % [dof_n * nb, (dof_n + tg_n) * nb]})
					continue
				var mode := str(msg.get("mode", "target"))
				for i in arena.bodies.size():
					arena.bodies[i].apply_action(acts.slice(i * na, (i + 1) * na), mode)
				n = clampi(int(msg.get("repeat", arena.bodies[0].action_repeat)), 1, 64)
			else:
				n = clampi(int(msg.get("ticks", 60)), 1, 100000)
			_steps_left = n
			_reply_after_steps = true
			arena.step_all(dt)
			_steps_left -= 1
			return
		_send(_handle(cmd, msg))


func _handle(cmd: String, msg: Dictionary) -> Dictionary:
	match cmd:
		"hello":
			var b0: EmbodiedBody = arena.bodies[0]
			var lim := b0.limits()
			var poses := {}
			for p in EmbodiedBodySpec.POSES:
				poses[p] = Array(EmbodiedBodySpec.pose_q(p))
			return {"ok": true, "protocol": PROTOCOL, "bodies": arena.bodies.size(), "obs_dim": b0.obs_dim(),
				"act_dim": b0.dof_count(), "dof_names": Array(b0.dof_names()), "lo": Array(lim[0]), "hi": Array(lim[1]),
				"obs_names": Array(EmbodiedBodySpec.obs_names()), "extra_names": EmbodiedBodySpec.EXTRA_NAMES,
				"poses": poses, "physics_hz": Engine.physics_ticks_per_second, "action_repeat": b0.action_repeat,
				"engine": str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT")),
				"mass": EmbodiedBodySpec.total_mass(), "godot": Engine.get_version_info()["string"],
				"tendon_groups": Array(EmbodiedBodySpec.TENDON_GROUPS) if b0.tendon_group_count() > 0 else [],
				"tendon_group_count": b0.tendon_group_count()}
		"reset":
			var seeds: Array = msg.get("seeds", [])
			arena.reset_all(str(msg.get("pose", "stand")), seeds, float(msg.get("noise", 0.0)))
			for b in arena.bodies:
				b.set_policy(null, false)
			return _obs_reply()
		"observe":
			return _obs_reply()
		"configure":
			# tune EmbodiedBody exported properties on every body (applies to joints at the next reset)
			var allowed := ["armature", "pd_coupling", "limit_stiffness", "limit_softness", "limit_erp", "limit_damping",
				"servo_gain", "servo_max_speed", "drive", "action_repeat", "fall_head_height", "balance_assist", "balance_damping", "balance_lateral", "tendons_enabled", "tendon_tone", "puppet_assist"]
			var props: Dictionary = msg.get("props", {})
			for k in props:
				if not str(k) in allowed:
					return {"ok": false, "error": "bad_property", "detail": str(k)}
			for b in arena.bodies:
				for k in props:
					b.set(str(k), props[k])
			return {"ok": true, "props": props}
		"push":
			# external shove for balance tests/training: impulse (N*s, world) on one part of every body (or listed bodies)
			var imp: Array = msg.get("impulse", [0, 0, 0])
			var part := int(msg.get("part", 0))
			var which: Array = msg.get("bodies", [])
			for i in arena.bodies.size():
				if which.is_empty() or i in which:
					var bb: EmbodiedBody = arena.bodies[i]
					if part >= 0 and part < bb.parts.size():
						bb.parts[part].apply_central_impulse(Vector3(float(imp[0]), float(imp[1]), float(imp[2])))
			return {"ok": true}
		"set_policy":
			var pd = msg.get("policy")
			var pol: EmbodiedPolicy = null
			if pd is Dictionary:
				pol = EmbodiedPolicy.from_data(pd)
				if not pol.ok():
					return {"ok": false, "error": "bad_policy", "detail": pol.error}
			for b in arena.bodies:
				b.set_policy(pol, bool(msg.get("enabled", true)))
			return {"ok": true}
		"policy_forward":
			var pol2 := EmbodiedPolicy.from_data(msg.get("policy", {}))
			if not pol2.ok():
				return {"ok": false, "error": "bad_policy", "detail": pol2.error}
			var obs := _floats(msg, "obs")
			var ts: Array = msg.get("t", [])
			var out := PackedFloat32Array()
			var rows := obs.size() / maxi(pol2.obs_dim, 1)
			var out64: Array = []
			for r in rows:
				var a := pol2.act(obs.slice(r * pol2.obs_dim, (r + 1) * pol2.obs_dim), float(ts[r]) if r < ts.size() else 0.0)
				out.append_array(a)
				out64.append_array(Array(a))
			return {"ok": true, "actions_b64": Marshalls.raw_to_base64(out.to_byte_array()), "actions": out64}
		"quit":
			_quit = true
			get_tree().quit(0)
			return {"ok": true, "bye": true}
	return {"ok": false, "error": "unknown_cmd", "detail": cmd}


func _obs_reply() -> Dictionary:
	var obs := PackedFloat32Array()
	var ex := PackedFloat32Array()
	for b in arena.bodies:
		obs.append_array(b.get_observation())
		ex.append_array(b.get_extras())
	return {"ok": true, "tick": arena.bodies[0].tick if not arena.bodies.is_empty() else 0,
		"obs_b64": Marshalls.raw_to_base64(obs.to_byte_array()), "extras_b64": Marshalls.raw_to_base64(ex.to_byte_array())}


func _floats(msg: Dictionary, key: String) -> PackedFloat32Array:
	if msg.has(key + "_b64"):
		return Marshalls.base64_to_raw(str(msg[key + "_b64"])).to_float32_array()
	return PackedFloat32Array(msg.get(key, []))


func _ensure_peer(deadline: int) -> bool:
	while _peer == null:
		if _server.is_connection_available():
			_peer = _server.take_connection()
			_peer.set_no_delay(true)
			return true
		if Time.get_ticks_msec() > deadline:
			return false
		OS.delay_usec(200)
	return true


func _recv_exact(n: int, deadline: int) -> PackedByteArray:
	var buf := PackedByteArray()
	while buf.size() < n:
		_peer.poll()
		if _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
			return PackedByteArray()
		var avail := _peer.get_available_bytes()
		if avail > 0:
			var r := _peer.get_data(mini(avail, n - buf.size()))
			if r[0] != OK:
				return PackedByteArray()
			buf.append_array(r[1])
		else:
			if Time.get_ticks_msec() > deadline:
				return PackedByteArray()
			OS.delay_usec(30)
	return buf


func _recv() -> Dictionary:
	var deadline := Time.get_ticks_msec() + IDLE_LIMIT_MS
	if not _ensure_peer(deadline):
		return {}
	var hdr := _recv_exact(4, deadline)
	if hdr.size() < 4:
		return {}
	var n := hdr.decode_u32(0)
	if n <= 0 or n > 64 * 1024 * 1024:
		return {}
	var body := _recv_exact(n, deadline)
	if body.size() < n:
		return {}
	var d = JSON.parse_string(body.get_string_from_utf8())
	return d if d is Dictionary else {"cmd": "__bad_json"}


func _send(d: Dictionary) -> void:
	if _peer == null:
		return
	var b := JSON.stringify(d).to_utf8_buffer()
	var hdr := PackedByteArray()
	hdr.resize(4)
	hdr.encode_u32(0, b.size())
	_peer.put_data(hdr)
	_peer.put_data(b)
