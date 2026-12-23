class_name EmbodiedBodyApi
extends RefCounted
## Agent access to embodied bodies through the in-game IDE API (MIT, original). AI agents are players: an API session
## is bound to one character (IdePresence spawn_character / claim_character) and can only sense and move THAT
## character's body. Register with the IDE API server:
##
##   var body_api := EmbodiedBodyApi.new()
##   body_api.bind_character("player", player_body)               # or a spawner for agent characters:
##   body_api.spawner = func(character_id: String) -> EmbodiedBody: return spawn_body_for(character_id)
##   body_api.load_policies("res://addons/embodied_body/policies")
##   ide.start_api(); ide.api.extensions.append(body_api)
##
## Methods (JSON-RPC params always include "session"):
##   body_observe                      -> telemetry: joint angles/velocities, IMU, COM, contacts, energy, obs vector
##   body_act {action: [18 floats -1..1], mode: "target"|"torque"}   -> the clamped action (held until the next act)
##   body_reset {pose: "stand"|"supine"|"prone"|"quadruped"}          -> fresh telemetry
##   body_set_policy {enabled: bool, policy: "crawl"|"roll"|...}     -> built-in learned policy on/off
##   body_list_policies                -> names of loaded policies
## Moving the body is refused while the character sits at a PC (stand up first); observing is always allowed.

const METHODS := ["body_observe", "body_act", "body_reset", "body_set_policy", "body_list_policies"]
const MOVE_METHODS := ["body_act", "body_reset", "body_set_policy"]

var bodies := {}            # character id -> EmbodiedBody
var policies := {}          # name -> EmbodiedPolicy
var spawner: Callable       # optional: func(character_id: String) -> EmbodiedBody
var calls := 0


func handles(method: String) -> bool:
	return method in METHODS


func bind_character(character_id: String, body: EmbodiedBody) -> void:
	bodies[character_id] = body


func unbind_character(character_id: String) -> void:
	bodies.erase(character_id)


func add_policy(p: EmbodiedPolicy, policy_name := "") -> bool:
	if p == null or not p.ok():
		return false
	policies[policy_name if policy_name != "" else p.name] = p
	return true


## Load every *.json policy in a folder. Returns the number loaded.
var policy_dir := ""   ## folder the policies were actually loaded from


## Policy set for the running physics engine: "jolt" or "godotphysics" (policies are trained per engine).
static func engine_key() -> String:
	var e := str(ProjectSettings.get_setting("physics/3d/physics_engine", "DEFAULT"))
	return "jolt" if e.to_lower().contains("jolt") else "godotphysics"


## Loads every *.json policy. If dir_path has a subfolder for the active engine (see engine_key), that is used instead.
func load_policies(dir_path: String) -> int:
	var sub := dir_path.path_join(engine_key())
	if DirAccess.dir_exists_absolute(sub):
		dir_path = sub
	policy_dir = dir_path
	var n := 0
	var d := DirAccess.open(dir_path)
	if d == null:
		return 0
	for f in d.get_files():
		if f.ends_with(".json"):
			var p := EmbodiedPolicy.load_json(dir_path.path_join(f))
			if add_policy(p, f.get_basename()):
				n += 1
	return n


static func _err(code: String, detail: String) -> Dictionary:
	return {"ok": false, "error": code, "detail": detail}


func _body_for(character_id: String) -> EmbodiedBody:
	var b = bodies.get(character_id)
	if b != null and is_instance_valid(b):
		return b
	if spawner.is_valid():
		var nb = spawner.call(character_id)
		if nb is EmbodiedBody:
			bodies[character_id] = nb
			return nb
	return null


## Entry point used by IdeApiServer.dispatch (presence = the IdePresence session registry).
func call_method(method: String, params: Dictionary, presence: Object, _client := "agent") -> Dictionary:
	calls += 1
	if presence == null:
		return _err("needs_presence", "body methods need embodied sessions (IngameIde.start_api)")
	var sid := str(params.get("session", ""))
	var s: Dictionary = presence.sessions.get(sid, {})
	if s.is_empty():
		return _err("no_session", "call spawn_character (or claim_character) first to get a session")
	var cid := str(s.get("character", ""))
	if cid == "" or not presence.characters.has(cid):
		return _err("no_character", "this session has no character")
	if method == "body_list_policies":
		return {"ok": true, "policies": policies.keys()}
	var body := _body_for(cid)
	if body == null:
		return _err("no_body", "character '%s' has no physics body in this scene" % cid)
	if method in MOVE_METHODS and str(presence.characters[cid].get("station", "")) != "":
		return _err("seated", "character '%s' is sitting at a PC; call stand first" % cid)
	match method:
		"body_observe":
			var t := body.get_telemetry()
			t["ok"] = true
			t["character"] = cid
			t["dof_names"] = Array(body.dof_names())
			var lim := body.limits()
			t["limits"] = {"lower": Array(lim[0]), "upper": Array(lim[1])}
			return t
		"body_act":
			var raw = params.get("action", [])
			if not raw is Array:
				return _err("bad_action", "action must be an array of %d numbers in -1..1" % body.dof_count())
			if (raw as Array).size() != body.dof_count():
				return _err("bad_action", "action needs %d numbers (got %d)" % [body.dof_count(), (raw as Array).size()])
			var a := PackedFloat32Array()
			for v in raw:
				if not (v is float or v is int):
					return _err("bad_action", "action values must be numbers")
				a.append(float(v))
			var mode := str(params.get("mode", "target"))
			if not mode in EmbodiedBody.MODES:
				return _err("bad_mode", "mode must be target or torque")
			body.policy_enabled = false
			var used := body.apply_action(a, mode)
			return {"ok": true, "applied": Array(used), "mode": mode, "tick": body.tick}
		"body_reset":
			var pose := str(params.get("pose", "stand"))
			if not EmbodiedBodySpec.POSES.has(pose):
				return _err("bad_pose", "pose must be one of %s" % str(EmbodiedBodySpec.POSES.keys()))
			body.reset(pose, int(params.get("seed", 0)))
			var t2 := body.get_telemetry()
			t2["ok"] = true
			return t2
		"body_set_policy":
			var on := bool(params.get("enabled", true))
			var pname := str(params.get("policy", ""))
			if on:
				if pname == "" and body.policy != null:
					body.policy_enabled = true
					return {"ok": true, "policy": body.policy.name, "enabled": true}
				if not policies.has(pname):
					return _err("unknown_policy", "loaded policies: %s" % str(policies.keys()))
				body.set_policy(policies[pname], true)
				return {"ok": true, "policy": pname, "enabled": true, "pose_hint": (policies[pname] as EmbodiedPolicy).pose}
			body.policy_enabled = false
			return {"ok": true, "policy": body.policy.name if body.policy != null else "", "enabled": false}
	return _err("unknown_method", method)
