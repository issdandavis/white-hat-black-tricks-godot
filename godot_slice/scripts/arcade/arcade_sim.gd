class_name ArcadeSim
extends RefCounted
## ArcadeSim: the cabinet contract (ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md section 3.3).
## Pure logic. No Node, no Time.*, no OS.*, no FileAccess, no network. The sim owns its seeded RNG.
## Fixed step: every step() call advances exactly one tick of DT = 1/60 s (the dt argument is checked,
## never trusted). Same seed + same tuning + same inputs => same state_hash() on any run.
##
## Identical copies live in arcade_lab/scripts/arcade_sim.gd and godot_slice/scripts/arcade/arcade_sim.gd.

const DT := 1.0 / 60.0
const TICK_HZ := 60

var seed_used := 0
var tuning := {}
var tick := 0
var rng := RandomNumberGenerator.new()
var _events: Array = []

## Default tunables for this cabinet (override in the cabinet). reset() merges the caller's tuning over these.
func defaults() -> Dictionary:
	return {}

## Build all state from the seed and the tunables. Cabinets call super.reset(s, t) first.
func reset(s: int, t: Dictionary) -> void:
	seed_used = s
	tuning = defaults()
	for k in t:
		if tuning.has(k):
			var dv = tuning[k]
			tuning[k] = int(t[k]) if typeof(dv) == TYPE_INT else (float(t[k]) if typeof(dv) == TYPE_FLOAT else t[k])
	tick = 0
	rng = RandomNumberGenerator.new()
	rng.seed = hash("arcade:%d" % s)
	_events = []

## Advance exactly one tick. inputs = {name: bool or number}. Cabinets override _tick(inputs).
func step(inputs: Dictionary, dt: float = DT) -> void:
	if absf(dt - DT) > 1e-6:
		push_warning("ArcadeSim.step: dt %f ignored, the sim always runs 1/60 s ticks" % dt)
	if is_done():
		return
	_tick(inputs)
	tick += 1

func _tick(_inputs: Dictionary) -> void:
	pass

## Seconds of sim time so far (derived from the tick count, so nothing drifts).
func t() -> float:
	return tick * DT

## Compact state for an action model (numbers, no pixels).
func observe() -> Dictionary:
	return {"tick": tick}

## Typed events since the last call ([] if none). Each: {type, tick, ...}.
func events() -> Array:
	var e := _events
	_events = []
	return e

func emit(type: String, data := {}) -> void:
	var e := {"type": type, "tick": tick}
	e.merge(data)
	_events.append(e)

func is_done() -> bool:
	return false

func score() -> int:
	return 0

## "S" / "A" / "B" / "C" / "D" (cabinets override).
func tier() -> String:
	return "D"

## Everything that defines the state (cabinets override). Floats are snapped before hashing.
func state() -> Dictionary:
	return {"tick": tick, "seed": seed_used}

func state_hash() -> String:
	var s := state()
	s["_rng_state"] = str(rng.state)
	return JSON.stringify(canon(s), "", true).sha256_text()

## What the host / bridge returns when a run ends.
func result() -> Dictionary:
	return {"score": score(), "tier": tier(), "seconds": snappedf(t(), 0.001), "ticks": tick, "done": is_done()}

## Canonical form: floats snapped to 1e-6, dictionaries rebuilt with sorted keys (stringify sorts too).
static func canon(v: Variant) -> Variant:
	match typeof(v):
		TYPE_FLOAT:
			return snappedf(v, 0.000001)
		TYPE_DICTIONARY:
			var o := {}
			var ks: Array = (v as Dictionary).keys()
			ks.sort()
			for k in ks:
				o[str(k)] = canon(v[k])
			return o
		TYPE_ARRAY:
			var a: Array = []
			for x in v:
				a.append(canon(x))
			return a
	return v
