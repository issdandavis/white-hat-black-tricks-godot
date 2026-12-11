class_name ArcadeSession
extends RefCounted
## One cabinet run driven lock-step from outside (AgentBridge, the lab bridge, the batch runner, the modal host).
## Host-side code (it reads cabinet folders); the sim it drives stays pure (ArcadeSim).
## Identical copies: arcade_lab/scripts/arcade_session.gd and godot_slice/scripts/arcade/arcade_session.gd.
##   list()                          -> [{id, title, version, tunables, inputs, targets, mechanic, obs_schema}]
##   start(id, seed, tuning)         -> {cabinet, seed, tuning, ignored_keys, state_hash, obs}
##   step(inputs, frames)            -> {frames, tick, events, done, state_hash, obs}  (inputs held for every frame)
##   stop()                          -> {score, tier, seconds, ...}
##   obs()                           -> the obs.arcade block

const MAX_FRAMES := 3600
const EVENT_KEEP := 64

var root := "res://cabinets"     # lab; the game uses res://arcade/approved
var index_file := ""             # game: res://arcade/approved/index.json (only ids listed there load)
var cabinet := ""
var manifest := {}
var sim: ArcadeSim
var seed_used := 0
var frames_run := 0
var active := false
var last_events: Array = []
var last_result: Variant = null
var recorded := false

func _init(r := "res://cabinets", idx := "") -> void:
	root = r
	index_file = idx

func ids() -> Array:
	var out: Array = []
	if index_file != "":
		var d = _json(index_file)
		if typeof(d) == TYPE_DICTIONARY:
			for x in d.get("approved", []):
				if FileAccess.file_exists("%s/%s/cabinet.json" % [root, str(x)]):
					out.append(str(x))
		return out
	var da := DirAccess.open(root)
	if da == null:
		return out
	for dn in da.get_directories():
		if FileAccess.file_exists("%s/%s/cabinet.json" % [root, dn]):
			out.append(dn)
	out.sort()
	return out

func list() -> Array:
	var out: Array = []
	for id in ids():
		var m = _json("%s/%s/cabinet.json" % [root, id])
		if typeof(m) == TYPE_DICTIONARY:
			out.append({"id": id, "title": m.get("title", id), "version": m.get("version", 1), "tick_hz": m.get("tick_hz", 60),
				"inputs": m.get("inputs", {}), "tunables": default_tuning(id), "targets": m.get("targets", {}),
				"mechanic": str(m.get("mechanic", id)), "obs_schema": m.get("obs_schema", {})})   # mechanic: P5 pack name, falls back to id
	return out

func default_tuning(id: String) -> Dictionary:
	var t = _json("%s/%s/tuning.json" % [root, id])
	if typeof(t) == TYPE_DICTIONARY:
		return t.get("tunables", t)
	return {}

func make_sim(id: String) -> ArcadeSim:
	if not id in ids():
		return null
	var scr = load("%s/%s/sim.gd" % [root, id])
	if scr == null:
		return null
	var s = scr.new()
	return s as ArcadeSim

## tuning: the cabinet's tuning.json first, then the caller's overrides (unknown keys are reported, not used).
func start(id: String, s: int, tuning := {}) -> Dictionary:
	var sm := make_sim(id)
	if sm == null:
		return {"error": "unknown_cabinet", "message": "No approved cabinet '%s'. Try arcade_list." % id, "cabinets": ids()}
	var tn := default_tuning(id)
	var ignored: Array = []
	for k in tuning:
		if tn.has(k) or sm.defaults().has(k):
			tn[k] = tuning[k]
		else:
			ignored.append(str(k))
	sm.reset(s, tn)
	sim = sm
	cabinet = id
	manifest = _json("%s/%s/cabinet.json" % [root, id])
	seed_used = s
	frames_run = 0
	active = true
	recorded = false
	last_result = null
	last_events = sim.events()
	return {"cabinet": id, "seed": s, "tuning": sim.tuning.duplicate(), "ignored_keys": ignored, "state_hash": sim.state_hash()}

func step(inputs: Dictionary, frames := 1) -> Dictionary:
	if not active or sim == null:
		return {"error": "no_cabinet", "message": "Send arcade_start {cabinet, seed} first."}
	var n := clampi(frames, 1, MAX_FRAMES)
	var evs: Array = []
	var ran := 0
	for i in n:
		if sim.is_done():
			break
		sim.step(inputs, ArcadeSim.DT)
		ran += 1
		evs.append_array(sim.events())
	frames_run += ran
	last_events = evs.slice(maxi(0, evs.size() - EVENT_KEEP))
	return {"frames": ran, "tick": sim.tick, "events": evs, "done": sim.is_done(), "state_hash": sim.state_hash()}

func stop() -> Dictionary:
	if sim == null:
		return {"error": "no_cabinet", "message": "Nothing is running."}
	last_result = sim.result()
	last_result["cabinet"] = cabinet
	last_result["seed"] = seed_used
	last_result["state_hash"] = sim.state_hash()
	active = false
	return last_result

func obs() -> Dictionary:
	if sim == null:
		return {"active": false, "cabinet": "", "result": last_result}
	return {"active": active, "cabinet": cabinet, "title": str(manifest.get("title", cabinet)) if typeof(manifest) == TYPE_DICTIONARY else cabinet,
		"seed": seed_used, "tick": sim.tick, "frames": frames_run, "done": sim.is_done(), "score": sim.score(), "tier": sim.tier(),
		"state_hash": sim.state_hash(), "sim": sim.observe(), "events": last_events, "result": last_result}

static func _json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(path))
