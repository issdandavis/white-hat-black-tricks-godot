class_name SmartObjects
extends RefCounted
## Smart-object offers (Sims-style): an object advertises what it offers, and the AI player's
## nearby verbs come from those offers. Need effects use core_loop.md's four needs (0-100):
## energy, hunger, social, fun. Phase 1 (needs.gd) applies them: Jules's couch/PC/rig uses go through
## Needs.use_object / Needs.apply, the food and fun stations through Needs.use_station (same numbers).
## offer = {verb, needs: {need: delta per use}, anim, minutes}

const OFFERS := {
	"bed": [{"verb": "sleep", "needs": {"energy": 100}, "anim": "lie_down", "minutes": 0}],
	"couch": [{"verb": "sit", "needs": {"energy": 5, "fun": 3}, "anim": "sit", "minutes": 10}],
	"bench": [{"verb": "sit", "needs": {"energy": 4}, "anim": "sit", "minutes": 10}],
	"pc": [{"verb": "use", "needs": {"fun": 8, "energy": -3}, "anim": "type", "minutes": 30}],
	"radio": [{"verb": "toggle", "needs": {"fun": 1}, "anim": "gesture", "minutes": 0}],
	"counter": [{"verb": "order", "needs": {"hunger": 20, "social": 5}, "anim": "gesture", "minutes": 5}],
	"vending": [{"verb": "buy_snack", "needs": {"hunger": 12}, "anim": "gesture", "minutes": 1}],
	"locker": [{"verb": "store", "needs": {}, "anim": "gesture", "minutes": 1}],
	"timetable": [{"verb": "read", "needs": {}, "anim": "watch", "minutes": 1}],
	"box": [{"verb": "unpack", "needs": {"fun": 2}, "anim": "gesture", "minutes": 0}],
	"seat": [{"verb": "attend", "needs": {"energy": -8}, "anim": "sit", "minutes": 50}],
	"rig": [{"verb": "dive", "needs": {"energy": -10, "fun": 15}, "anim": "lie_down", "minutes": 15}],
	# Phase 1 player stations (needs.gd STATIONS has the prices / lines; keep the numbers in step)
	"noodles": [{"verb": "eat", "needs": {"hunger": 40, "social": 3}, "anim": "gesture", "minutes": 20}],
	"arcade": [{"verb": "play", "needs": {"fun": 20, "energy": -2}, "anim": "gesture", "minutes": 15}],
	"bakery": [{"verb": "buy_food", "needs": {"hunger": 25, "fun": 3}, "anim": "gesture", "minutes": 5}],
	"ice_cream": [{"verb": "buy_food", "needs": {"fun": 8, "hunger": 8}, "anim": "gesture", "minutes": 10}],
}

## Which offer table an object id uses ("" = none).
static func kind_of(id: String) -> String:
	if id == "beat:bed":
		return "bed"
	if id == "couch" or id == "beat:landing_sit":
		return "couch"
	if id == "pc":
		return "pc"
	if id == "beat:radio":
		return "radio"
	if id in ["beat:counter", "beat:day1:latte"]:
		return "counter"
	if id == "beat:stop":
		return "timetable"
	if id.begins_with("beat:unpack_box:"):
		return "box"
	if id == "beat:academy:seat":
		return "seat"
	if id.begins_with("beat:academy:rig"):
		return "rig"
	if id.begins_with("need:"):
		return "vending" if id == "need:vending" else id.substr(5)
	if id == "place:bench":
		return "bench"
	if id.begins_with("place:"):   # Dec 9: campus_vending, rec_lockers and the town benches (smart_props.gd)
		return SmartProps.object_at(id.substr(6))
	return ""

static func offers_for(id: String) -> Array:
	return OFFERS.get(kind_of(id), [])
