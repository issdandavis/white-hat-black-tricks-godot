extends SceneTree
## Drives a stand-in for TownNPC (same public fields: spots, overrides) through a game day
## and checks the driver only ever writes spots from the spot table. Prints AGENTIC_NPC_DRIVER OK/FAIL.

const Driver := preload("res://addons/agentic_npc/npc_driver.gd")
const Hookup := preload("res://addons/agentic_npc/npc_hookup.gd")

class FakeTownNPC extends Node3D:
	var npc_name := "Mara"
	var spots := {}
	var overrides: Array = []
	var day := 1

func _init() -> void:
	var fake := FakeTownNPC.new()
	for s in ["cafe_counter", "cafe_table", "cafe_steps", "bus_stop", "bench", "laundry_counter", "washers", "landing", "noodle_bar", "arcade", "east_edge", "west_edge", "on_bus"]:
		fake.spots[s] = {"pos": Vector3.ZERO, "hidden": s.ends_with("_edge"), "exits": []}
	fake.overrides = [{"day": 1, "from": 17.5 * 60, "to": 22.0 * 60, "spot": "landing", "line": "Moving day."}]
	root.add_child(fake)
	var drv = Driver.new()
	root.add_child(drv)
	var ok: bool = drv.setup(fake, "res://data/npcs/mara.json", "res://data/npc_worlds/harbor_end_slice.json", 7)
	var seen := {}
	var bad := 0
	var decisions := [0]
	drv.decided.connect(func(_id, _g, _r, _p): decisions[0] += 1)
	var minute := 360.0
	var day := 1
	for _f in range(24 * 60):   # one game minute per step, a full day
		drv.update(0.5, {"day": day, "minute": minute})
		if fake.overrides.is_empty() or fake.overrides[0]["line"] != "Moving day.":
			bad += 1    # authored override must stay first
		for o in fake.overrides:
			seen[o["spot"]] = true
			if not fake.spots.has(o["spot"]):
				bad += 1
		minute += 1.0
		if minute >= 1440.0:
			minute -= 1440.0
			day += 1
	# hookup helper: finds NPCs by name across several (typed) arrays; unknown names are skipped
	var walker := FakeTownNPC.new()
	walker.npc_name = "Ines* (librarian)"
	walker.spots = {"library_desk": {}, "civic_steps": {}, "diner_booth": {}, "home_a": {}, "cafe_counter": {}}
	root.add_child(walker)
	var typed_a: Array[Node3D] = [fake]
	var typed_b: Array[Node3D] = [walker]
	var drivers: Array = Hookup.attach(root, [typed_a, typed_b], [["Ines* (librarian)", "ines"], ["Nobody*", "nobody"]])
	if drivers.size() != 1:
		bad += 1
	for i in range(200):
		drivers[0].update(0.5, {"day": 1, "minute": 360.0 + i * 5.0})
	if walker.overrides.is_empty():
		bad += 1
	# auto-bind: every res://data/npcs/*.json with identity.engine_name matching a game NPC
	var auto: Array = Hookup.attach(root, [typed_a, typed_b])
	var auto_ids: Array = []
	for d in auto:
		auto_ids.append(d.brain.id)
	auto_ids.sort()
	if auto_ids != ["ines", "mara"]:
		bad += 1
		print("  auto-bind got %s" % [auto_ids])
	if auto.size() == 2 and auto[0].peers.size() != 2:
		bad += 1
	var spots_list := seen.keys()
	spots_list.sort()
	if ok and bad == 0 and decisions[0] > 3 and seen.size() >= 2:
		print("AGENTIC_NPC_DRIVER OK decisions=%d spots=%s" % [decisions[0], ",".join(PackedStringArray(spots_list))])
		quit(0)
	else:
		print("AGENTIC_NPC_DRIVER FAIL ok=%s bad=%d decisions=%d spots=%s" % [ok, bad, decisions[0], spots_list])
		quit(1)
