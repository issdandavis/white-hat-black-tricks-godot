class_name GameState
extends RefCounted
## Everything that should survive a save: clock, where Jules is, story flags,
## relationships (doc: Scripted -> Familiar tiers), money, the essay draft.

signal skills_improved(skills: Array)

const SAVE_PATH := "user://savegame.json"
static var save_path := SAVE_PATH   # agent bridge: per-port saves (user://agent_saves/)
static var pending := {}      # hand-off between scenes (e.g. {"post_intro": true})

var flags := {
	"macro_skills": {},
	"class_scores": {},
	"credits": 0, "credit_keys": [], "classes_done": [], "studied_day": 0,
	"counselor_visits": 0, "dives": 0, "dive_best": {},
	"home_visits": {}, "last_summary": {},
	"notice_log": [],
	"couch_choice": "",        # "" (not decided yet) | "wrestle" | "sit"
	"latte_bet": "",           # "mara_owes" | "jules_owes" | "settled"
	"railing": "",             # "" | "punch_up" | "walk_away" | "pile_on"
	"rode_last_bus": false,
	"missed_last_bus_nights": 0,
	"heard_bus_detail": false,
	"workshops": 0,
	"workshop_day": 0,
	"lunch_with_mara_day": 0,
	"athletic": 0,             # Habits stand-in (wrestling the couch counts)
	"standing_first_years": 0,
	"standing_seniors": 0,
	"radio_on": true,
	"unpacked": 0,             # v7: moving-day unpacking (see unpacking.gd)
	"unpacked_ids": [],
	"moved_in": false,
	"hearing_attempts": 0,     # v7: the essay hearing (see hearing.gd)
	"hearing_revised": false,
	"hearing_done": false,
	"hearing_result": "",      # "" | "saved" | "partial" | "none"
	"hearing_score": 0,
	"bus_saved": false,
	"interviewed_gus": false,
	# v3 (Day 2 slice, docs/design/core_loop.md v2): meters, logs, Dive state. See meters.gd.
	"kind_cold": 0,            # -3 (Cold) .. +3 (Kind)
	"rule_rebel": 0,           # -3 (Rule-keeper) .. +3 (Rebel)
	"meter_log": [],           # {day, deed, d_kind, d_rebel, reason}
	"day_meters": {},          # "story day" -> {wake: [kc, rr], turn_in: [kc, rr], wake_min, turn_min}
	"energy": 100,
	"dive_skills": [],         # "rise_step" | "rise_step_long"
	"party_eligible": [],      # "wren" only after returning her ID
	"id_choice": "",           # "" | "return" | "keep" | "sell"
	"day2_step": -1,
	"day2_done": false,
	"story_day": 0,            # 1 = FIRST DAY, 2 = DAY TWO (the summary header + weekday)
	"people_log": [],          # {day, name, line}
	"money_log": [],           # {day, label, amount}
	"time_log": {},            # "story day" -> {Class, Town, Dive, Travel, Open} minutes
	"wake_minute": 420,
	"summary_pending": false,
	"heard_second_verse": false,
	"bram_floor1_ok": false,
	# v4 (Phase 1, core_loop.md): the four needs (energy above stays the Energy value) + per-person memory.
	"needs": {},               # see needs.gd: {hunger, social, fun, at, low_seen, uses}; missing keys = Needs.DEFAULTS
	"npc_memory": {},          # see npc_memory.gd: id -> {name, talks, last_day, fam, tags, events, ...}
	# Arcade (Dec 9, additive, no version bump): Cafe Row cabinet scores. See scripts/arcade/arcade_host.gd.
	"arcade": {"hi": {}, "plays": 0},   # hi: {cabinet_id: best score}
}
var money := 20
var essay := ""
var evidence: Array = []       # v7: ids from data/evidence.json found so far
## per-NPC record: visits, interaction types, last shift visited, boundary
var rel := {}

func r(npc: String) -> Dictionary:
	if not rel.has(npc):
		rel[npc] = {"visits": 0, "types": [], "last_shift": "", "boundary_until": -1.0, "usual": "", "rapport": 0}
	return rel[npc]

## Doc rule: at most one qualifying visit per shift. Returns true if it counted.
func qualify(npc: String, kind: String, shift_key: String) -> bool:
	var d := r(npc)
	if not kind in d["types"]:
		d["types"].append(kind)
	if d["last_shift"] == shift_key:
		return false
	d["last_shift"] = shift_key
	d["visits"] += 1
	d["rapport"] += 1
	MacroSkills.record(self, "meet", int(shift_key.get_slice(":", 0)), NpcMemory.id_of(npc))
	return true

func tier(npc: String) -> String:
	var d := r(npc)
	if d["visits"] >= 8 and d["rapport"] >= 6 and d["boundary_until"] < 0.0:
		return "Adaptive (stub)"
	if d["visits"] >= 3 and d["types"].size() >= 2:
		return "Familiar"
	return "Scripted"

func withdrawn(npc: String, abs_minute: float) -> bool:
	return r(npc)["boundary_until"] > abs_minute

func to_dict(clock: DayNight, player_pos: Vector3, player_yaw: float) -> Dictionary:
	return {"version": 4, "minute": clock.minute, "day": clock.day, "pos": [player_pos.x, player_pos.y, player_pos.z],
		"yaw": player_yaw, "flags": flags, "money": money, "essay": essay, "rel": rel, "evidence": evidence}

func save(clock: DayNight, player_pos: Vector3, player_yaw: float) -> bool:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(JSON.stringify(to_dict(clock, player_pos, player_yaw), "  "))
	return true

static func has_save() -> bool:
	return FileAccess.file_exists(save_path)

## Dec 22: what the player built, kept beside the save.
static func builds_path() -> String:
	return save_path.get_basename() + "_builds.json"

static func delete_save() -> void:
	for p in [save_path, builds_path()]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(p))

## Returns the raw dict (or {}), and fills this state's fields.
func load_save() -> Dictionary:
	if not has_save():
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if not d is Dictionary or not d.get("flags", {}) is Dictionary:
		return {}
	# Fresh defaults keep progress from a newer run out of a legacy save.
	flags = GameState.new().flags
	for k in d.get("flags", {}):
		flags[k] = d["flags"][k]
	money = int(d.get("money", 20))
	essay = str(d.get("essay", ""))
	var ev = d.get("evidence", [])
	evidence = ev if typeof(ev) == TYPE_ARRAY else []
	rel = d.get("rel", {})
	for npc in rel:
		var types: Array = rel[npc].get("types", [])
		rel[npc]["types"] = types
	return d
