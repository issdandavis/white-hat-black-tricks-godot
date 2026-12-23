class_name PerceptionBus
extends RefCounted
## Shared perception for NPCs and AI players (docs/design/agent_bridge.md, "Zero person").
## One event = something a witness saw or heard: {id, kind: "sight"|"hearing", witness, subject,
## desc: {jacket, board, companions, line...}, pos, t_min (absolute game minute), t_ms (sim ms)}.
## Everyone reads the same stream through their own cursor, so an AI player is just another witness.
## v1 feeds it from the bridge (Jules's sight + hearing each step); NPC brains subscribe in Phase B.

const MAX := 512
var events: Array = []
var _next_id := 0
var _cursor := {}      # witness id -> next event id to read

func emit(kind: String, witness: String, subject: String, desc: Dictionary, pos: Vector3, t_min: float) -> Dictionary:
	var e := {"id": _next_id, "kind": kind, "witness": witness, "subject": subject, "desc": desc,
		"pos": [snappedf(pos.x, 0.01), snappedf(pos.y, 0.01), snappedf(pos.z, 0.01)], "t_min": snappedf(t_min, 0.01), "t_ms": int(SimTime.ms)}
	_next_id += 1
	events.append(e)
	if events.size() > MAX:
		events.pop_front()
	return e

## Unread events for a witness (or "*" = everything); advances that witness's cursor.
func take(witness: String) -> Array:
	var from: int = _cursor.get(witness, 0)
	var out: Array = []
	for e in events:
		if e["id"] >= from and (witness == "*" or e["witness"] == witness):
			out.append(e)
	_cursor[witness] = _next_id
	return out

## What a person looks like to a witness (outfit-based recognition hooks in here later).
static func describe(main: Node, who: String) -> Dictionary:
	if who == "jules":
		var pl = main.player
		var jacket := "everyday"
		if main.get("costumes") and str(main.costumes.current) != "":
			jacket = str(main.costumes.current)
		return {"jacket": jacket, "board": pl.board_state, "companions": []}
	return {"jacket": "", "board": "none", "companions": []}
