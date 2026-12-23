extends Node
## Drives an existing TownNPC / TownWalker (godot_slice/scripts/npc.gd) with an in-engine agentic
## brain (npc_brain.gd; no Python at runtime), WITHOUT editing npc.gd.
##
## Each update it calls  intent = brain.tick(delta, world_ctx)  and applies the intent:
##   go_to(marker) / play(gesture) / talk_to(id) / idle  ->  one short entry in the NPC's public
##   `overrides` array ({day, from, to, spot, line}) that TownNPC.entry_for() already honours, so the
##   NPC keeps doing its own walking, hiding, sitting (spot "use" acts) and scripted-beat `hold`.
##   Gesture-wheel names (e.g. "Dramatic Bow") are also played once on the NPC's model.
## Off-screen NPCs (hidden, or outside the camera frustum) think every `offscreen_interval` s.
##
## HARD RULE: NPCs never follow Jules. Markers only come from the world JSON (engine_spot);
## the brain's check_intent() turns anything aimed at the player into idle, and this driver never
## reads the player's position.
##
## Usage (main.gd), or use npc_hookup.gd which does this for every res://data/npcs/*.json:
##   var drv = preload("res://addons/agentic_npc/npc_driver.gd").new()
##   add_child(drv)
##   drv.setup(npc("Mara"), "res://data/npcs/mara.json", "res://data/npc_worlds/harbor_end_slice.json", 7)
##   ...each frame, before n.tick(delta, clock.minute):
##   drv.update(delta, clock)          # clock = the DayNight node (reads clock.day / clock.minute)

signal decided(npc_id: String, goal: String, reason: String, plan: Array)
signal acted(npc_id: String, action: String, place: String)
signal said(npc_id: String, text: String)
signal intent_changed(npc_id: String, intent: Dictionary)
signal talked(npc_id: String, other_id: String)

const Brain := preload("npc_brain.gd")
const World := preload("npc_world.gd")
const Data := preload("npc_data.gd")
const CATALOG_PATH := "res://data/npc_catalog.json"
const WHEEL_GESTURES := ["Thumbs Up", "Point & Laugh", "Victory Pose", "Heroic Salute", "Dramatic Bow", "Shrug"]

@export var offscreen_interval := 2.0   # real seconds between thinks while off-screen

var brain                    # npc_brain.gd instance
var world                    # npc_world.gd instance
var target: Node = null      # the TownNPC being driven
var peers: Array = []        # other drivers (set by npc_hookup) - used for talk_to partners
var enabled := true
var intent: Dictionary = {}
var _warned := {}
var authored: Array = []     # the NPC's own overrides (e.g. Mara's Moving Day) - always win over the brain

## definition: a res:// path or an already-loaded definition Dictionary.
## Returns true when everything loaded; on failure the NPC simply keeps its authored schedule.
## shared_world: optional npc_world.gd instance shared by all drivers of one attach() call, so smart-object
## occupancy and per-day use limits are seen by every NPC (npc_hookup.gd passes one). Null = load our own.
func setup(town_npc: Node, definition: Variant, world_path: String, seed := 1, catalog_path := CATALOG_PATH, shared_world = null) -> bool:
	target = town_npc
	var cat = Data.load_json(catalog_path)
	var wd = Data.load_json(world_path) if shared_world == null else {}
	var defn: Dictionary = {}
	if typeof(definition) == TYPE_DICTIONARY:
		var problem := Data.check_definition(definition)
		if problem == "":
			defn = definition
		else:
			push_error("agentic_npc: %s: %s" % [definition.get("id", "?"), problem])
	else:
		defn = Data.load_definition(str(definition))
	if cat == null or wd == null or defn.is_empty() or target == null:
		push_warning("agentic_npc: driver disabled for %s (see errors above)" % str(definition if typeof(definition) != TYPE_DICTIONARY else definition.get("id", "?")))
		enabled = false
		return false
	world = shared_world if shared_world != null else World.new().setup(wd)
	brain = Brain.new().setup(cat, defn, world, seed)
	brain.offscreen_interval = offscreen_interval
	if "overrides" in target:
		authored = (target.get("overrides") as Array).duplicate(true)
	return true

## Stop driving and give the NPC its authored overrides back.
func release() -> void:
	enabled = false
	if target != null and "overrides" in target:
		target.set("overrides", authored.duplicate(true))

func is_on_screen() -> bool:
	if target == null or not (target is Node3D):
		return true
	var n3 := target as Node3D
	if not n3.is_inside_tree():
		return true
	if not n3.is_visible_in_tree():
		return false
	var cam := n3.get_viewport().get_camera_3d() if n3.get_viewport() != null else null
	return cam == null or cam.is_position_in_frustum(n3.global_position)

## NPC ids standing at the same place as this one (from peer drivers). Never includes the player.
func nearby_ids() -> Array:
	var out: Array = []
	for p in peers:
		if p != self and p.enabled and p.brain != null and p.brain.location == brain.location and p.brain.travel_left == 0:
			out.append(p.brain.id)
	return out

## Call once per frame. clock = the DayNight node (or {day, minute}). Cheap: the brain only
## thinks when the game clock crosses a tick (10 game minutes), less often when off-screen.
func update(delta: float, clock: Variant) -> void:
	if not enabled or brain == null:
		return
	brain.offscreen_interval = offscreen_interval
	var ctx := {"clock": clock, "on_screen": is_on_screen(), "nearby": nearby_ids()}
	var it: Dictionary = brain.tick(delta, ctx)
	for e in brain.pending_events:
		match e["type"]:
			"decide":
				decided.emit(brain.id, str(e["goal"]), str(e["reason"]), e["plan"])
			"act":
				acted.emit(brain.id, str(e["action"]), str(e["place"]))
			"say":
				said.emit(brain.id, str(e["text"]))
	if it != intent:
		intent = it
		intent_changed.emit(brain.id, it)
		_on_new_intent(it)
	var dm: Array = Brain._clock_read(ctx)
	_apply(int(dm[0]), float(dm[1]))

func _on_new_intent(it: Dictionary) -> void:
	if it.get("type") == "talk_to":
		talked.emit(brain.id, str(it["id"]))
		if target != null and target.has_method("say_anim"):
			target.say_anim()
	elif it.get("type") == "play" and str(it.get("gesture")) in WHEEL_GESTURES:
		var m = target.get("model") if target != null else null
		if m != null and m.has_method("play_gesture"):
			m.play_gesture(str(it["gesture"]))

func _apply(day: int, minute: float) -> void:
	if target == null or not ("overrides" in target):
		return
	var spot := str(intent.get("marker", ""))
	var spots: Dictionary = target.get("spots")
	if spot == "" or not spots.has(spot):
		if not _warned.has(spot):
			_warned[spot] = true
			push_warning("agentic_npc: %s wants '%s' but that spot isn't in its spot table; using its authored schedule" % [brain.id, spot])
		target.set("overrides", authored.duplicate(true))
		return
	var tm: int = brain.tick_minutes
	var from := float(int(minute) / tm * tm)
	# TownNPC.entry_for() returns the FIRST matching override, so authored scripted days come first.
	var ov: Array = authored.duplicate(true)
	ov.append({"day": day, "from": from, "to": from + tm, "spot": spot, "line": brain.last_line})
	target.set("overrides", ov)

## For debug overlays: what the brain is doing right now.
func debug_state() -> Dictionary:
	if brain == null:
		return {}
	return {"id": brain.id, "goal": brain.goal, "doing": brain.doing, "location": brain.location,
		"needs": brain.needs.duplicate(), "plan": brain.plan, "intent": intent, "guardrail_trips": brain.guardrail_trips,
		"object": str(brain.obj["id"]) if brain.obj != null else ""}
