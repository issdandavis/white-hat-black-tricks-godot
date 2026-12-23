class_name ArcadeBridgeOps
extends RefCounted
## The arcade_* bridge actions, shared by godot_slice's AgentBridge and the lab's standalone bridge.
## Identical copies: arcade_lab/scripts/arcade_bridge_ops.gd and godot_slice/scripts/arcade/arcade_bridge_ops.gd.
##   arcade_list                                  -> {cabinets: [{id, title, version, tick_hz, inputs, tunables, targets, mechanic, obs_schema}]}
## View capture variant (harness V3 A/B), read from the request by the host before it renders:
##   juice: bool   and/or   variant: "no_juice" | "juice"   -> juice_choice(req) is false / true / null (not asked)
##   arcade_start {cabinet, seed, tuning}         -> {cabinet, seed, tuning, ignored_keys, state_hash}
##   arcade_step  {inputs: {name: bool}, frames}  -> {frames, tick, events, done, state_hash}  (inputs held for every frame)
##   arcade_stop                                  -> {score, tier, seconds, ticks, won, hearts, stats, state_hash, ...}
## Returns {} for any other action (the caller handles it).

const ACTIONS := ["arcade_list", "arcade_start", "arcade_step", "arcade_stop"]

static func ok(r := {}) -> Dictionary:
	return {"ok": true, "result": r}

static func err(code: String, msg: String, extra := {}) -> Dictionary:
	var e := {"code": code, "message": msg}
	e.merge(extra)
	return {"ok": false, "error": e}

static func handle(session: ArcadeSession, req: Dictionary) -> Dictionary:
	match str(req.get("action", "")):
		"arcade_list":
			return ok({"cabinets": session.list()})
		"arcade_start":
			var cab := str(req.get("cabinet", ""))
			if cab == "":
				return err("bad_args", "arcade_start needs {cabinet, seed, tuning?}. Try arcade_list.", {"cabinets": session.ids()})
			var tn = req.get("tuning", {})
			if typeof(tn) != TYPE_DICTIONARY:
				return err("bad_args", "tuning must be an object of {tunable: value}.")
			var r := session.start(cab, int(req.get("seed", 1)), tn)
			if r.has("error"):
				return err(str(r["error"]), str(r["message"]), {"cabinets": r.get("cabinets", [])})
			return ok(r)
		"arcade_step":
			var inp = req.get("inputs", {})
			if typeof(inp) != TYPE_DICTIONARY:
				return err("bad_args", "inputs must be an object, e.g. {\"parry\": true}.")
			var r2 := session.step(inp, int(req.get("frames", 1)))
			if r2.has("error"):
				return err(str(r2["error"]), str(r2["message"]))
			return ok(r2)
		"arcade_stop":
			var r3 := session.stop()
			if r3.has("error"):
				return err(str(r3["error"]), str(r3["message"]))
			return ok(r3)
	return {}

static func obs_block(session: ArcadeSession, extra: Dictionary) -> Dictionary:
	var o := session.obs()
	o.merge(extra, true)
	return o

## Dec 9 harness ask 1: which juice variant a capture request wants. Explicit `juice` wins over `variant`.
## null = the request doesn't say, so the host leaves the view as it is (default: juice on).
static func juice_choice(req: Dictionary) -> Variant:
	if req.has("juice"):
		return bool(req["juice"])
	var v := str(req.get("variant", "")).strip_edges().to_lower()
	if v in ["no_juice", "no-juice", "juice_off", "b"]:
		return false
	if v in ["juice", "juice_on", "a"]:
		return true
	return null

## Apply juice_choice() to a cabinet view (if it has set_juice) and report it: {} when not asked,
## else {"juice": bool, "variant": "juice" | "no_juice", "juice_applied": bool (the view supports the toggle)}.
static func apply_juice(view: Object, req: Dictionary) -> Dictionary:
	var j = juice_choice(req)
	if j == null:
		return {}
	var applied := false
	if view != null and is_instance_valid(view) and view.has_method("set_juice"):
		view.call("set_juice", bool(j))
		applied = true
	return {"juice": bool(j), "variant": "juice" if bool(j) else "no_juice", "juice_applied": applied}
