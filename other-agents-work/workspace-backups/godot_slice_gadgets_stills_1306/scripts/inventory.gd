class_name Inventory
extends RefCounted
## Dec 12: the simplest inventory, a list of item ids in GameState.flags.inventory (saves with the game;
## old saves load with an empty list). First item: "laptop" (Harbor Pawn & Loan) -> HarborNet anywhere ([L]).

const NAMES := {"laptop": "used laptop (ThinkPadlet T4-ish, stickers included)"}

static func items(st: GameState) -> Array:
	var a = st.flags.get("inventory", null)
	if typeof(a) != TYPE_ARRAY:
		a = []
		st.flags["inventory"] = a
	return a

static func has(st: GameState, id: String) -> bool:
	return id in items(st)

static func add(st: GameState, id: String) -> void:
	if not has(st, id):
		items(st).append(id)
