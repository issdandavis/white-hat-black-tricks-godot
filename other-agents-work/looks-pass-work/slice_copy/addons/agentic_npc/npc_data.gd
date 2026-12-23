extends RefCounted
## JSON loading with clear errors. Definitions should be exported by `npc export-godot`
## (already validated and normalized by the Python tools); this does a light check only.

const REQUIRED := ["schema_version", "id", "identity", "personality", "needs", "schedule", "dialogue", "actions"]
const NPC_DIR := "res://data/npcs"
const HARD_RULE := "HARD RULE: NPCs never follow Jules (the player)"
const FORBIDDEN := ["player", "jules", "the_player", "player_pos", "player_position"]
const FOLLOW_WORDS := ["follow", "chase", "stalk", "tail", "shadow", "seek", "pursue"]

## Same rule as Python's definition.follow_player_issues(): token-level match ("tail" alone, not "retail").
static func _tokens(s: String) -> PackedStringArray:
	return s.to_lower().replace(":", "_").replace(".", "_").replace("-", "_").replace(" ", "_").split("_", false)

static func _is_player(s: String) -> bool:
	for tok in _tokens(s):
		if tok == "player" or tok == "jules":
			return true
	return s.to_lower() in FORBIDDEN

static func _is_follow(s: String) -> bool:
	for tok in _tokens(s):
		if tok in FOLLOW_WORDS:
			return true
	return false

## "" when the definition can't produce a follow-player goal, else the first problem found.
static func follow_player_problem(d: Dictionary) -> String:
	var ident: Dictionary = d.get("identity", {})
	for f in ["home", "start_place"]:
		if ident.has(f) and _is_player(str(ident[f])):
			return "identity.%s is the player" % f
	for s in d.get("schedule", []):
		if _is_player(str(s.get("place", ""))):
			return "schedule '%s' goes to the player" % s.get("id", s.get("place"))
		if _is_follow(str(s.get("action", ""))):
			return "schedule action '%s' follows someone" % s.get("action")
	for dr in d.get("drives", []):
		if _is_follow(str(dr.get("id", ""))) or _is_player(str(dr.get("id", ""))):
			return "drive '%s' is about following the player" % dr.get("id")
	var acts: Dictionary = d.get("actions", {})
	for aid in acts.get("allowed", []):
		if _is_follow(str(aid)):
			return "allowed action '%s' follows someone" % aid
	for a in acts.get("custom", []):
		if _is_follow(str(a.get("id", ""))):
			return "custom action '%s' follows someone" % a.get("id")
		for tg in a.get("tags", []):
			if _is_follow(str(tg)):
				return "custom action '%s' is tagged '%s'" % [a.get("id"), tg]
		if a.get("affordance") != null and _is_player(str(a.get("affordance"))):
			return "custom action '%s' uses the player as its affordance" % a.get("id")
		for f in a.get("pre", []) + a.get("post", []):
			if _is_follow(str(f)) or _is_player(str(f).get_slice(":", str(f).count(":"))):
				return "custom action '%s' fact '%s' ties it to the player" % [a.get("id"), f]
	return ""

static func load_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		push_error("agentic_npc: file not found: %s" % path)
		return null
	var txt := FileAccess.get_file_as_string(path)
	var j := JSON.new()
	var err := j.parse(txt)
	if err != OK:
		push_error("agentic_npc: %s line %d: %s" % [path, j.get_error_line(), j.get_error_message()])
		return null
	return j.data

## Returns "" when OK, else a human-readable problem.
static func check_definition(d: Variant) -> String:
	if typeof(d) != TYPE_DICTIONARY:
		return "definition is not a JSON object"
	for k in REQUIRED:
		if not d.has(k):
			return "definition '%s' is missing '%s'" % [d.get("id", "?"), k]
	if str(d["schema_version"]) != "1.0":
		return "unsupported schema_version %s (addon supports 1.0)" % d["schema_version"]
	if not ("idle" in d["actions"]["allowed"]):
		return "definition '%s' must allow 'idle'" % d["id"]
	if d.get("guardrails", {}).get("never_seek_player", true) != true:
		return "guardrails.never_seek_player must be true; " + HARD_RULE
	var fp := follow_player_problem(d)
	if fp != "":
		return fp + "; " + HARD_RULE
	for s in d["schedule"]:
		if not s.has("id"):
			return "schedule entries need ids (export with `npc export-godot`, which normalizes)"
	return ""

static func load_definition(path: String) -> Dictionary:
	var d: Variant = load_json(path)
	var problem := check_definition(d)
	if problem != "":
		push_error("agentic_npc: %s: %s" % [path, problem])
		return {}
	return d

## Every definition in res://data/npcs/*.json (sorted, so load order is stable). Bad files are skipped with an error.
static func load_all_definitions(dir := NPC_DIR) -> Array:
	var out: Array = []
	var da := DirAccess.open(dir)
	if da == null:
		push_error("agentic_npc: can't open %s" % dir)
		return out
	var names: Array = []
	for f in da.get_files():
		var fn := str(f).trim_suffix(".remap")
		if fn.ends_with(".json") and not (fn in names):
			names.append(fn)
	names.sort()
	for fn in names:
		var d := load_definition("%s/%s" % [dir, fn])
		if not d.is_empty():
			out.append(d)
	return out
