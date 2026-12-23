extends RefCounted
## Two-line hookup for main.gd (see HANDOFF.md):
##   var agentic_drivers: Array = preload("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs])
##   ... in _process, before the NPCs tick:  for drv in agentic_drivers: drv.update(delta, clock)
##
## Loads every res://data/npcs/*.json and binds each to the game NPC whose npc_name equals the
## definition's identity.engine_name. Pass `only` (definition ids) to opt in a subset, or `pairs`
## ([[npc_name, definition_id], ...]) to bind explicitly instead.

const Driver := preload("npc_driver.gd")
const Data := preload("npc_data.gd")
const World := preload("npc_world.gd")
const NPC_DIR := "res://data/npcs"
const WORLD_DIR := "res://data/npc_worlds"

## lists: Arrays of TownNPC/TownWalker nodes (typed arrays are fine).
## Returns the drivers that loaded; an NPC that fails to load keeps its authored schedule.
static func attach(parent: Node, lists: Array, pairs: Array = [], only: Array = [], world_id := "harbor_end_slice",
		seed := 7, npc_dir := NPC_DIR, world_dir := WORLD_DIR, catalog_path := Driver.CATALOG_PATH,
		offscreen_interval := 2.0) -> Array:
	var by_id := {}
	for d in Data.load_all_definitions(npc_dir):
		by_id[str(d["id"])] = d
	var binds: Array = []   # [[npc_name, definition]]
	if pairs.is_empty():
		var ids: Array = by_id.keys()
		ids.sort()
		for i in ids:
			var nm := str(by_id[i]["identity"].get("engine_name", ""))
			if nm != "" and (only.is_empty() or i in only):
				binds.append([nm, by_id[i]])
	else:
		for pair in pairs:
			if by_id.has(str(pair[1])):
				binds.append([str(pair[0]), by_id[str(pair[1])]])
			else:
				push_warning("agentic_npc: no definition '%s' in %s" % [pair[1], npc_dir])
	var out: Array = []
	var wd = Data.load_json("%s/%s.json" % [world_dir, world_id])
	var shared_world = World.new().setup(wd) if wd != null else null   # Codet Dec 9: one world for all drivers (shared object occupancy)
	for b in binds:
		var target: Node = null
		for lst in lists:
			for x in lst:
				if str(x.get("npc_name")) == b[0]:
					target = x
		if target == null:
			push_warning("agentic_npc: no NPC named '%s' to drive" % b[0])
			continue
		# TownNPC (Theo, Mara) is built with world.spots only; library_desk lives in town.spots.
		# Each driven NPC gets its own copy plus any missing all_spots entries (never mutate the shared table).
		if "spots" in target and parent.get("all_spots") is Dictionary:
			var merged: Dictionary = target.spots.duplicate(true)
			for k in parent.all_spots:
				if not merged.has(k):
					merged[k] = parent.all_spots[k]
			target.spots = merged
		var drv = Driver.new()
		drv.name = "AgenticDriver_%s" % b[1]["id"]
		drv.offscreen_interval = offscreen_interval
		parent.add_child(drv)
		if drv.setup(target, b[1], "%s/%s.json" % [world_dir, world_id], seed, catalog_path, shared_world):
			out.append(drv)
		else:
			drv.queue_free()
	for drv in out:
		drv.peers = out
	return out
