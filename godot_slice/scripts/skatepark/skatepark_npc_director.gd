extends Node
class_name SkateparkNpcDirector
## Skatepark NPC Reactions & Day-Cycle Hangout Engine - Godot 4 adapter.
##
## Zero-dependency GDScript port of /workspace/shared-tools/skatepark_npcs
## (Python). It loads skatepark_roster_and_reactions.json (zones, schedules,
## cast traits, clip ids, barks, tuning) and mirrors the Python state machine
## exactly, including the deterministic xorshift32 RNG, so the same
## (seed, time_of_day, skate_events) gives the same reactions in both.
##
## Drop-in:
##   var director := SkateparkNpcDirector.new()
##   add_child(director)
##   director.setup(7, "morning")            # loads the JSON next to this script
##   director.npc_reaction.connect(_on_npc_reaction)
##   director.on_trick_landed("kickflip", 1, 0.6, 0.85, "bowl_lip")
##   director.on_bail("hard", true, "bowl_lip")
##   director.set_time_of_day("golden_hour")
##
## Every reaction Dictionary has the keys:
##   npc_id, target_zone, facing_target, reaction_type, intensity, bark_text,
##   animation_clip_id, emotion_tag, duration_s, audio_cue  (+ a few extras)

signal npc_reaction(reaction: Dictionary)
signal reactions_emitted(record: Dictionary)
signal time_of_day_changed(phase: String, record: Dictionary)
signal crowd_changed(crowd: Dictionary)

const DEFAULT_CONFIG := "res://data/skatepark/skatepark_roster_and_reactions.json"
const MASK := 0xFFFFFFFF

var config_path: String = DEFAULT_CONFIG
var cfg: Dictionary = {}
var seed_value: int = 1
var phase: String = "morning"
var time_s: float = 0.0
var event_index: int = 0
var crowd_hype: float = 0.35
var combo_count: int = 0
var last_land_t: float = -1.0   # -1 means "none"
var _bark_history: Dictionary = {}
var _last_bark_text: String = ""
var _last_ambient_t: float = -1e9
var _ambient_counter: int = 0
var memory: Dictionary = {
	"tricks_landed": 0, "bails_total": 0, "clean_streak": 0,
	"bail_streak": 0, "best_combo": 0, "last_bail_t": -1.0, "zone_lands": {},
}
var npcs: Dictionary = {}      # npc_id -> state dict
var cast_order: Array = []     # npc ids in roster order
var last_error: String = ""

# ------------------------------------------------------------------ setup
func setup(p_seed: int = 1, start_phase: String = "morning", p_config_path: String = "") -> bool:
	if p_config_path != "":
		config_path = p_config_path
	if not load_config(config_path):
		return false
	seed_value = p_seed
	if not cfg["phases"].has(start_phase):
		last_error = "unknown time_of_day %s" % start_phase
		return false
	phase = start_phase
	time_s = 0.0
	event_index = 0
	combo_count = 0
	last_land_t = -1.0
	_bark_history.clear()
	_last_bark_text = ""
	_last_ambient_t = -1e9
	_ambient_counter = 0
	memory = {
		"tricks_landed": 0, "bails_total": 0, "clean_streak": 0,
		"bail_streak": 0, "best_combo": 0, "last_bail_t": -1.0, "zone_lands": {},
	}
	crowd_hype = float(cfg["phase_info"][phase]["base_energy"])
	npcs.clear()
	cast_order.clear()
	for c in cfg["cast"]:
		cast_order.append(c["npc_id"])
		npcs[c["npc_id"]] = {"present": false, "zone": "", "activity": "", "busy_until": 0.0,
			"busy_kind": "", "busy_zone": "", "cooldowns": {}}
	_apply_schedule()
	return true

func load_config(path: String) -> bool:
	if not FileAccess.file_exists(path):
		last_error = "config not found: %s" % path
		push_error(last_error)
		return false
	var txt := FileAccess.get_file_as_string(path)
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		last_error = "config is not a JSON object: %s" % path
		push_error(last_error)
		return false
	cfg = parsed
	config_path = path
	return true

func _ready() -> void:
	if cfg.is_empty():
		setup(seed_value, phase)

## Call from _process if you drive time with the engine clock instead of passing t.
func advance_to(t: float) -> void:
	_advance_time(t)

# ------------------------------------------------------------------ RNG (matches agentic_npc.rng / skatepark_npcs.rng)
static func fnv1a32(text: String) -> int:
	var h := 0x811C9DC5
	for b in text.to_utf8_buffer():
		h = h ^ b
		h = (h * 0x01000193) & MASK
	return h

var _rng_state: int = 0

func _stream(npc_id: String, purpose: String) -> void:
	var s := fnv1a32("%d:%d:%s:%s" % [seed_value, event_index, npc_id, purpose]) & MASK
	_rng_state = s if s != 0 else 0x9E3779B9

func _next_u32() -> int:
	var x := _rng_state
	x = (x ^ ((x << 13) & MASK)) & MASK
	x = x ^ (x >> 17)
	x = (x ^ ((x << 5) & MASK)) & MASK
	_rng_state = x & MASK
	return _rng_state

func _next_float() -> float:
	return float(_next_u32()) / 4294967296.0

func _choice(seq: Array):
	return seq[_next_u32() % seq.size()]

# ------------------------------------------------------------------ helpers
static func _r3(x: float) -> float:
	return snappedf(x, 0.001)

static func _clamp01(x: float) -> float:
	return clampf(x, 0.0, 1.0)

func _cast(npc_id: String) -> Dictionary:
	for c in cfg["cast"]:
		if c["npc_id"] == npc_id:
			return c
	return {}

func _cast_index(npc_id: String) -> int:
	return cast_order.find(npc_id)

func _dist(a: String, b: String) -> float:
	var pa: Array = cfg["zones"][a]["pos"]
	var pb: Array = cfg["zones"][b]["pos"]
	return Vector2(float(pa[0]), float(pa[1])).distance_to(Vector2(float(pb[0]), float(pb[1])))

func zone_visible(npc_zone: String, event_zone: String) -> bool:
	if npc_zone == event_zone:
		return true
	var adj: Array = cfg["adjacency"].get(npc_zone, [])
	if adj.has(event_zone):
		return _dist(npc_zone, event_zone) <= float(cfg["tuning"]["sight_radius_m"])
	return false

func present_npcs() -> Array:
	var out := []
	for nid in cast_order:
		if npcs[nid]["present"]:
			out.append(nid)
	return out

func _visible_present(zone: String) -> Array:
	var out := []
	for nid in present_npcs():
		if zone_visible(npcs[nid]["zone"], zone):
			out.append(nid)
	return out

func _apply_schedule() -> Array:
	var moves := []
	for c in cfg["cast"]:
		var nid: String = c["npc_id"]
		var st: Dictionary = npcs[nid]
		var slot = c["schedule"][phase]
		var before := [st["present"], st["zone"], st["activity"]]
		if slot == null:
			st["present"] = false
			st["zone"] = ""
			st["activity"] = ""
		else:
			st["present"] = true
			st["zone"] = slot[0]
			st["activity"] = slot[1]
		st["busy_until"] = 0.0
		st["busy_kind"] = ""
		st["busy_zone"] = ""
		var after := [st["present"], st["zone"], st["activity"]]
		if before != after:
			moves.append({"npc_id": nid,
				"from": {"present": before[0], "zone": before[1] if before[1] != "" else null, "activity": before[2] if before[2] != "" else null},
				"to": {"present": after[0], "zone": after[1] if after[1] != "" else null, "activity": after[2] if after[2] != "" else null}})
	return moves

func _advance_time(t: float) -> bool:
	if t < time_s:
		last_error = "event time %f is before current time %f" % [t, time_s]
		return false
	var dt := t - time_s
	time_s = t
	var base := float(cfg["phase_info"][phase]["base_energy"])
	if crowd_hype > base:
		crowd_hype = maxf(base, crowd_hype - float(cfg["tuning"]["hype_decay_per_s"]) * dt)
	for nid in npcs:
		var st: Dictionary = npcs[nid]
		if st["busy_kind"] != "" and time_s >= float(st["busy_until"]):
			st["busy_kind"] = ""
			st["busy_zone"] = ""
	if last_land_t >= 0.0 and time_s - last_land_t > float(cfg["tuning"]["combo_window_s"]) and combo_count != 0:
		combo_count = 0
	return true

func _on_cooldown(nid: String, channel: String) -> bool:
	var cd: Dictionary = npcs[nid]["cooldowns"]
	return cd.has(channel) and time_s < float(cd[channel])

func _set_cooldown(nid: String, channel: String) -> void:
	npcs[nid]["cooldowns"][channel] = time_s + float(cfg["tuning"]["cooldown_s"][channel])

func _bark(nid: String, key: String, trick: String = "", zone: String = "") -> String:
	var pool: Array = cfg["barks"][key]
	if pool.is_empty():
		return ""
	var tuning: Dictionary = cfg["tuning"]
	var window: int = mini(pool.size() - 1, int(tuning.get("bark_recency_window", 6)))
	if not _bark_history.has(key):
		_bark_history[key] = []
	var hist: Array = _bark_history[key]
	var recent := {}
	if window > 0:
		var start_i: int = maxi(0, hist.size() - window)
		for i in range(start_i, hist.size()):
			recent[int(hist[i])] = true
	var candidates := []
	for i in range(pool.size()):
		if not recent.has(i):
			candidates.append(i)
	if candidates.is_empty():
		for i in range(pool.size()):
			candidates.append(i)
	var first_name: String = String(_cast(nid)["name"]).split(" ")[0]
	var zone_label := "spot"
	if zone != "":
		zone_label = String(cfg["zones"][zone]["label"]).to_lower()
	var tk := trick if trick != "" else "trick"
	if _last_bark_text != "" and candidates.size() > 1:
		var non_dup := []
		for i in candidates:
			var cand_txt: String = String(pool[int(i)]).replace("{trick}", tk).replace("{name}", first_name).replace("{zone}", zone_label)
			if cand_txt != _last_bark_text:
				non_dup.append(i)
		if not non_dup.is_empty():
			candidates = non_dup
	_stream(nid, "bark:" + key)
	var idx: int = int(_choice(candidates))
	hist.append(idx)
	var max_h: int = maxi(pool.size(), 8)
	while hist.size() > max_h:
		hist.pop_front()
	var rendered: String = String(pool[idx]).replace("{trick}", tk).replace("{name}", first_name).replace("{zone}", zone_label)
	if rendered != "":
		_last_bark_text = rendered
	return rendered

func session_reputation() -> Dictionary:
	var zl: Dictionary = memory["zone_lands"]
	var sig_zone = null
	var best_count: int = 0
	var zkeys := zl.keys()
	zkeys.sort()
	for z in zkeys:
		var cnt: int = int(zl[z])
		if cnt >= 2 and cnt > best_count:
			best_count = cnt
			sig_zone = String(z)
	var last_bt: float = float(memory["last_bail_t"])
	var comeback_win: float = float(cfg["tuning"].get("comeback_window_s", 35.0))
	var comeback: bool = last_bt >= 0.0 and int(memory["clean_streak"]) == 1 and (time_s - last_bt) <= comeback_win
	var tier := "new_face"
	if comeback:
		tier = "comeback_kid"
	elif int(memory["best_combo"]) >= 5 or int(memory["clean_streak"]) >= 4:
		tier = "local_legend"
	elif int(memory["bail_streak"]) >= 2:
		tier = "rough_session"
	elif int(memory["clean_streak"]) >= 2 or int(memory["tricks_landed"]) >= 3:
		tier = "dialed_in"
	return {
		"tier": tier,
		"tricks_landed": int(memory["tricks_landed"]),
		"bails_total": int(memory["bails_total"]),
		"clean_streak": int(memory["clean_streak"]),
		"bail_streak": int(memory["bail_streak"]),
		"best_combo": int(memory["best_combo"]),
		"signature_zone": sig_zone,
	}

func _payload(nid: String, target_zone: String, facing: String, rtype: String, intensity: float,
		bark_key: String, clip_slot: String, emotion: String, duration: float,
		trick: String = "", audio_key: String = "") -> Dictionary:
	var ak := audio_key if audio_key != "" else bark_key
	return {
		"npc_id": nid,
		"target_zone": target_zone,
		"facing_target": facing,
		"reaction_type": rtype,
		"intensity": _r3(_clamp01(intensity)),
		"bark_text": _bark(nid, bark_key, trick, target_zone) if bark_key != "" else "",
		"animation_clip_id": cfg["clips"][clip_slot],
		"emotion_tag": emotion,
		"duration_s": _r3(duration),
		"audio_cue": cfg["audio_cues"][ak] if ak != "" else "",
	}

func crowd() -> Dictionary:
	var pres := present_npcs()
	var by_zone := {}
	for z in cfg["zone_ids"]:
		by_zone[z] = 0
	var by_activity := {}
	for a in cfg["activities"]:
		by_activity[a] = 0
	for nid in pres:
		var st: Dictionary = npcs[nid]
		var z: String = st["busy_zone"] if st["busy_zone"] != "" else st["zone"]
		by_zone[z] = int(by_zone[z]) + 1
		by_activity[st["activity"]] = int(by_activity[st["activity"]]) + 1
	return {"phase": phase, "present": pres.size(), "present_ids": pres,
		"density": _r3(float(pres.size()) / float(cast_order.size())), "energy": _r3(crowd_hype),
		"by_zone": by_zone, "by_activity": by_activity}

func hangout_table() -> Dictionary:
	var out := {}
	for nid in cast_order:
		var st: Dictionary = npcs[nid]
		out[nid] = {"zone": st["zone"] if st["present"] else null,
			"activity": st["activity"] if st["present"] else null, "present": st["present"],
			"idle_clip_id": cfg["clips"]["idle_" + st["activity"]] if st["present"] else null}
	return out

func _emit(record: Dictionary) -> Dictionary:
	for r in record["reactions"]:
		npc_reaction.emit(r)
	reactions_emitted.emit(record)
	crowd_changed.emit(record["crowd"])
	return record

# ------------------------------------------------------------------ public API
func set_time_of_day(new_phase: String, t: float = -1.0) -> Dictionary:
	if not cfg["phases"].has(new_phase):
		last_error = "unknown time_of_day %s" % new_phase
		push_error(last_error)
		return {}
	if t >= 0.0 and not _advance_time(t):
		return {}
	event_index += 1
	var prev := phase
	phase = new_phase
	var moves := _apply_schedule()
	crowd_hype = float(cfg["phase_info"][phase]["base_energy"])
	combo_count = 0
	var reactions := []
	for m in moves:
		var nid: String = m["npc_id"]
		var to: Dictionary = m["to"]
		if not to["present"]:
			var from_zone = m["from"]["zone"]
			reactions.append(_payload(nid, from_zone if from_zone != null else cfg["zone_ids"][0], "exit",
				"leave_park", 0.2, "", "walk", "calm", 3.0))
			continue
		var rtype := "rotate_hangout" if m["from"]["present"] else "arrive_park"
		var p := _payload(nid, to["zone"], to["zone"], rtype, 0.3, "", "walk", "relaxed", 4.0)
		p["idle_clip_id"] = cfg["clips"]["idle_" + String(to["activity"])]
		p["activity"] = to["activity"]
		reactions.append(p)
	var rec := {"kind": "time_of_day", "t": _r3(time_s), "event_index": event_index, "from_phase": prev,
		"phase": phase, "moves": moves, "reactions": reactions, "crowd": crowd(), "hangouts": hangout_table()}
	time_of_day_changed.emit(phase, rec)
	return _emit(rec)

## Generic entry point; event uses the same keys as the Python engine / JSON timeline.
func handle_event(event: Dictionary) -> Dictionary:
	var ev := event.duplicate(true)
	var etype: String = str(ev.get("type", ""))
	if not cfg["event_types"].has(etype):
		last_error = "unknown event type %s" % etype
		return {}
	var zone: String = str(ev.get("zone", ""))
	if not cfg["zones"].has(zone):
		last_error = "unknown zone %s" % zone
		return {}
	if ev.has("t") and ev["t"] != null:
		if not _advance_time(float(ev["t"])):
			return {}
		ev["t"] = float(ev["t"])
	if not ev.has("player_id") or ev["player_id"] == null:
		ev["player_id"] = "player"
	event_index += 1
	var reactions := []
	var meta := {}
	match etype:
		"trick_landed":
			ev["trick"] = str(ev.get("trick", "trick"))
			if ev.has("combo") and ev["combo"] != null:
				ev["combo"] = maxi(1, int(ev["combo"]))
			ev["air_height"] = maxf(0.0, float(ev.get("air_height", 0.0)))
			ev["cleanliness"] = _clamp01(float(ev.get("cleanliness", 0.8)))
			var r := _trick(ev)
			reactions = r[0]
			meta = r[1]
		"trick_combo_milestone":
			ev["combo"] = maxi(1, int(ev.get("combo", 3)))
			ev["trick"] = str(ev.get("trick", "combo"))
			var r2 := _milestone(ev)
			reactions = r2[0]
			meta = r2[1]
		"bail":
			var sev: String = str(ev.get("severity", "minor"))
			if not cfg["bail_severities"].has(sev):
				last_error = "unknown bail severity %s" % sev
				event_index -= 1
				return {}
			ev["severity"] = sev
			ev["board_flew"] = bool(ev.get("board_flew", false))
			var r3 := _bail(ev)
			reactions = r3[0]
			meta = r3[1]
		_:
			var r4 := _pass_by(ev)
			reactions = r4[0]
			meta = r4[1]
	var out := {"kind": "skate_event", "t": _r3(time_s), "event_index": event_index, "phase": phase,
		"event": ev, "reactions": reactions, "reputation": session_reputation(), "crowd": crowd()}
	for k in meta:
		out[k] = meta[k]
	return _emit(out)

## combo <= 0 means "auto": continues the combo if the last landed trick was within combo_window_s.
func on_trick_landed(trick: String, combo: int, air_height: float, cleanliness: float, zone: String,
		t: float = -1.0, player_id: String = "player") -> Dictionary:
	var ev := {"type": "trick_landed", "trick": trick, "air_height": air_height, "cleanliness": cleanliness,
		"zone": zone, "player_id": player_id}
	if combo > 0:
		ev["combo"] = combo
	if t >= 0.0:
		ev["t"] = t
	return handle_event(ev)

func on_combo_milestone(combo: int, zone: String, trick: String = "combo", t: float = -1.0) -> Dictionary:
	var ev := {"type": "trick_combo_milestone", "combo": combo, "zone": zone, "trick": trick}
	if t >= 0.0:
		ev["t"] = t
	return handle_event(ev)

func on_bail(severity: String, board_flew: bool, zone: String, t: float = -1.0, player_id: String = "player") -> Dictionary:
	var ev := {"type": "bail", "severity": severity, "board_flew": board_flew, "zone": zone, "player_id": player_id}
	if t >= 0.0:
		ev["t"] = t
	return handle_event(ev)

func on_carve_line(zone: String, t: float = -1.0, player_id: String = "player") -> Dictionary:
	var ev := {"type": "carve_line", "zone": zone, "player_id": player_id}
	if t >= 0.0:
		ev["t"] = t
	return handle_event(ev)

func on_near_miss(zone: String, t: float = -1.0, player_id: String = "player") -> Dictionary:
	var ev := {"type": "near_miss", "zone": zone, "player_id": player_id}
	if t >= 0.0:
		ev["t"] = t
	return handle_event(ev)

# ------------------------------------------------------------------ reactions
func _trick(ev: Dictionary) -> Array:
	var zone: String = ev["zone"]
	var trick: String = ev["trick"]
	var tuning: Dictionary = cfg["tuning"]
	if ev.has("combo") and ev["combo"] != null:
		combo_count = int(ev["combo"])
	else:
		if last_land_t >= 0.0 and time_s - last_land_t <= float(tuning["combo_window_s"]):
			combo_count += 1
		else:
			combo_count = 1
	last_land_t = time_s
	var combo := combo_count
	memory["tricks_landed"] = int(memory["tricks_landed"]) + 1
	memory["clean_streak"] = int(memory["clean_streak"]) + 1
	memory["bail_streak"] = 0
	memory["best_combo"] = maxi(int(memory["best_combo"]), combo)
	var zl: Dictionary = memory["zone_lands"]
	zl[zone] = int(zl.get(zone, 0)) + 1
	var rep := session_reputation()
	var rep_bark_used := false
	var air := float(ev["air_height"])
	var clean := float(ev["cleanliness"])
	var quality := 0.25 + 0.35 * clean + 0.25 * _clamp01(air / 2.0) + 0.15 * _clamp01(float(combo - 1) / 4.0)
	var big: bool = air >= float(tuning["big_air_m"]) or combo >= 3 or clean >= 0.95
	var reactions := []
	var throttled := []
	for nid in _visible_present(zone):
		var c := _cast(nid)
		var st: Dictionary = npcs[nid]
		if _on_cooldown(nid, "trick"):
			throttled.append(nid)
			continue
		var same: bool = st["zone"] == zone
		var intensity := _clamp01(quality * (0.45 + 0.55 * float(c["hype"])) * (1.0 if same else 0.8) + 0.15 * crowd_hype)
		var p: Dictionary
		if float(c["filmer"]) >= 0.6 and (big or air >= float(tuning["big_clip_air_m"])):
			p = _payload(nid, zone, ev["player_id"], "film_clip", maxf(intensity, 0.6), "film", "film", "focused", 3.0, trick)
		elif intensity >= 0.7:
			var key := "cheer_big" if big else "cheer"
			if not rep_bark_used:
				if String(rep["tier"]) == "comeback_kid":
					key = "rep_comeback"
					rep_bark_used = true
				elif String(rep["tier"]) == "local_legend" and int(memory["clean_streak"]) >= 4:
					key = "rep_legend"
					rep_bark_used = true
				elif rep["signature_zone"] != null and String(rep["signature_zone"]) == zone and int(zl.get(zone, 0)) >= 3:
					key = "rep_signature_zone"
					rep_bark_used = true
			var slot := "hype_big"
			if big:
				slot = "hype_dance" if combo >= 5 else "hype_call"
			p = _payload(nid, zone, ev["player_id"], "cheer", intensity, key, slot, "stoked", 2.5, trick)
		elif intensity >= 0.45:
			_stream(nid, "trick_variant")
			if _next_float() < 0.5:
				p = _payload(nid, zone, ev["player_id"], "board_tap", intensity, "board_tap", "board_tap", "approving", 1.8, trick)
			else:
				p = _payload(nid, zone, ev["player_id"], "clap", intensity, "clap", "clap", "approving", 1.8, trick)
		else:
			p = _payload(nid, zone, ev["player_id"], "nod", intensity, "nod", "nod", "pleased", 1.2, trick)
		p["sees_from_zone"] = st["zone"]
		p["combo"] = combo
		reactions.append(p)
		_set_cooldown(nid, "trick")
	var gain := 0.06 + 0.06 * quality + 0.03 * minf(float(combo), 6.0)
	crowd_hype = _clamp01(crowd_hype + gain)
	return [reactions, {"combo": combo, "throttled": throttled}]

func _milestone(ev: Dictionary) -> Array:
	var zone: String = ev["zone"]
	var combo := int(ev["combo"])
	var tier := "milestone_5" if combo >= 5 else "milestone_3"
	var reactions := []
	var throttled := []
	var present := present_npcs()
	var candidates := []
	for n in present:
		if npcs[n]["zone"] != zone:
			candidates.append(n)
	candidates.sort_custom(func(a, b):
		var da := _dist(npcs[a]["zone"], zone)
		var db := _dist(npcs[b]["zone"], zone)
		if da != db:
			return da < db
		return a < b)
	var gatherers: Array = candidates.slice(0, 2) if combo >= 3 else []
	for nid in present:
		var c := _cast(nid)
		var st: Dictionary = npcs[nid]
		if _on_cooldown(nid, "milestone"):
			throttled.append(nid)
			continue
		var visible := zone_visible(st["zone"], zone)
		var intensity := _clamp01(0.55 + 0.08 * minf(float(combo), 6.0) + 0.25 * float(c["hype"]) - (0.0 if visible else 0.15))
		var p: Dictionary
		if gatherers.has(nid):
			p = _payload(nid, zone, ev["player_id"], "gather", intensity, "gather", "jog", "excited", 4.0, ev["trick"])
			st["busy_kind"] = "gather"
			st["busy_zone"] = zone
			st["busy_until"] = time_s + 10.0
		elif float(c["filmer"]) >= 0.6 and visible:
			p = _payload(nid, zone, ev["player_id"], "film_clip", intensity, "film", "film", "focused", 3.0, ev["trick"])
		else:
			var slot := "hype_dance" if combo >= 5 and float(c["hype"]) >= 0.7 else "hype_call"
			p = _payload(nid, zone, ev["player_id"] if visible else zone, "park_callout", intensity, tier, slot,
				"ecstatic" if combo >= 5 else "stoked", 3.0, ev["trick"], tier)
		p["combo"] = combo
		p["park_wide"] = true
		reactions.append(p)
		_set_cooldown(nid, "milestone")
		npcs[nid]["cooldowns"]["trick"] = time_s + 0.5
	crowd_hype = _clamp01(crowd_hype + (0.3 if combo >= 5 else 0.18))
	return [reactions, {"combo": combo, "gatherers": gatherers, "throttled": throttled}]

func _bail(ev: Dictionary) -> Array:
	var zone: String = ev["zone"]
	var sev: String = ev["severity"]
	var flew: bool = ev["board_flew"]
	var hard := sev == "hard"
	var tuning: Dictionary = cfg["tuning"]
	combo_count = 0
	last_land_t = -1.0
	memory["bails_total"] = int(memory["bails_total"]) + 1
	memory["bail_streak"] = int(memory["bail_streak"]) + 1
	memory["clean_streak"] = 0
	memory["last_bail_t"] = time_s
	var reactions := []
	var throttled := []
	var visible := _visible_present(zone)
	for nid in visible:
		if _on_cooldown(nid, "bail"):
			throttled.append(nid)
			continue
		var c := _cast(nid)
		var intensity := _clamp01((0.75 if hard else 0.4) * (0.6 + 0.4 * float(c["empathy"])))
		var p := _payload(nid, zone, ev["player_id"], "wince", intensity, "wince_hard" if hard else "wince_minor",
			"wince_hard" if hard else "wince_minor", "shocked" if hard else "concerned", 1.5)
		p["sees_from_zone"] = npcs[nid]["zone"]
		reactions.append(p)
	var pool := []
	for n in visible:
		if not throttled.has(n):
			pool.append(n)
	var helper := ""
	var any_empath := false
	for n in pool:
		if float(_cast(n)["empathy"]) >= 0.7:
			any_empath = true
	if pool.size() > 0 and (hard or flew or any_empath):
		var sorted_pool := pool.duplicate()
		sorted_pool.sort_custom(func(a, b):
			var ea := float(_cast(a)["empathy"])
			var eb := float(_cast(b)["empathy"])
			if ea != eb:
				return ea > eb
			return _cast_index(a) < _cast_index(b))
		helper = sorted_pool[0]
	var retriever := ""
	if flew and pool.size() > 0:
		var order := pool.duplicate()
		order.sort_custom(func(a, b):
			var da := _dist(npcs[a]["zone"], zone)
			var db := _dist(npcs[b]["zone"], zone)
			if da != db:
				return da < db
			return a < b)
		retriever = helper
		for n in order:
			if n != helper:
				retriever = n
				break
	var return_cd := float(tuning["bail_return_cooldown_s"][sev])
	if helper != "":
		var st: Dictionary = npcs[helper]
		var p: Dictionary
		if hard:
			p = _payload(helper, zone, ev["player_id"], "kneel_check_in", 0.85, "kneel_check", "kneel_check", "caring", 5.0)
		else:
			p = _payload(helper, zone, ev["player_id"], "check_in", 0.6, "check_in", "check_in", "caring", 3.5)
		p["moves_to_zone"] = zone
		reactions.append(p)
		st["busy_kind"] = "helping"
		st["busy_zone"] = zone
		st["busy_until"] = time_s + return_cd + float(p["duration_s"])
	if retriever != "":
		var st2: Dictionary = npcs[retriever]
		var p2 := _payload(retriever, zone, "board", "retrieve_board", 0.6, "retrieve_board", "retrieve_board", "helpful", 4.0)
		p2["moves_to_zone"] = zone
		reactions.append(p2)
		if st2["busy_kind"] != "helping":
			st2["busy_kind"] = "retrieving"
			st2["busy_zone"] = zone
			st2["busy_until"] = time_s + return_cd + float(p2["duration_s"])
	var enc_pool := []
	for n in pool:
		if n != helper and n != retriever:
			enc_pool.append(n)
	if enc_pool.size() > 0:
		enc_pool.sort_custom(func(a, b):
			var sa := float(_cast(a)["hype"]) + float(_cast(a)["empathy"])
			var sb := float(_cast(b)["hype"]) + float(_cast(b)["empathy"])
			if sa != sb:
				return sa > sb
			return a < b)
		var enc: String = enc_pool[0]
		var enc_bkey := "rep_rough_session" if int(memory["bail_streak"]) >= 2 else "encourage"
		reactions.append(_payload(enc, zone, ev["player_id"], "encourage", 0.55 if hard else 0.4, enc_bkey, "encourage", "supportive", 2.2))
	for nid in pool:
		_set_cooldown(nid, "bail")
	crowd_hype = clampf(crowd_hype - (0.15 if hard else 0.05), 0.1, 1.0)
	return [reactions, {"severity": sev, "board_flew": flew, "helper": helper if helper != "" else null,
		"retriever": retriever if retriever != "" else null, "return_cooldown_s": return_cd, "throttled": throttled}]

func _pass_by(ev: Dictionary) -> Array:
	var zone: String = ev["zone"]
	var etype: String = ev["type"]
	var reactions := []
	var throttled := []
	for nid in present_npcs():
		var st: Dictionary = npcs[nid]
		var near: bool = st["zone"] == zone
		if not (near or (etype == "carve_line" and zone_visible(st["zone"], zone))):
			continue
		if _on_cooldown(nid, "pass"):
			throttled.append(nid)
			continue
		var c := _cast(nid)
		var p: Dictionary
		if etype == "near_miss" and near:
			p = _payload(nid, zone, ev["player_id"], "sidestep", 0.6, "sidestep", "sidestep", "startled", 1.0)
		else:
			var quiet := false
			if float(c["hype"]) < 0.65:
				_stream(nid, "pass_variant")
				quiet = _next_float() < 0.5
			if quiet:
				p = _payload(nid, zone, ev["player_id"], "head_turn", 0.25, "", "head_turn", "curious", 0.8)
			else:
				var key := "impressed" if etype == "carve_line" else "nod"
				p = _payload(nid, zone, ev["player_id"], "impressed_nod", 0.4, key, "impressed" if key == "impressed" else "nod", "impressed", 1.2)
		p["sees_from_zone"] = st["zone"]
		reactions.append(p)
		_set_cooldown(nid, "pass")
	return [reactions, {"throttled": throttled}]

func tick_ambient(t: float) -> Dictionary:
	if not _advance_time(t):
		return {}
	var interval: float = float(cfg["tuning"].get("ambient_interval_s", 14.0))
	if _last_ambient_t > -1e8 and (time_s - _last_ambient_t) < interval:
		return {"kind": "ambient", "t": _r3(time_s), "phase": phase, "reactions": [],
			"reputation": session_reputation(), "crowd": crowd()}
	var present := []
	for nid in present_npcs():
		if String(npcs[nid]["busy_kind"]) == "":
			present.append(nid)
	if present.is_empty():
		return {"kind": "ambient", "t": _r3(time_s), "phase": phase, "reactions": [],
			"reputation": session_reputation(), "crowd": crowd()}
	_last_ambient_t = time_s
	_ambient_counter += 1
	event_index += 1
	var reactions := []
	var pairs := []
	for i in range(present.size()):
		var a: String = present[i]
		var za: String = npcs[a]["zone"]
		for j in range(i + 1, present.size()):
			var b: String = present[j]
			var zb: String = npcs[b]["zone"]
			if zone_visible(za, zb):
				pairs.append([a, b])
	if not pairs.is_empty() and (_ambient_counter % 2 == 1):
		_stream(present[0], "ambient_pair")
		var pair: Array = _choice(pairs)
		var speaker: String = pair[0]
		var listener: String = pair[1]
		var sz: String = npcs[speaker]["zone"]
		var lz: String = npcs[listener]["zone"]
		reactions.append(_payload(speaker, sz, listener, "ambient_banter", 0.35, "ambient_peer", "idle_chatting", "relaxed", 3.0))
		reactions.append(_payload(listener, lz, speaker, "ambient_nod", 0.25, "nod", "nod", "relaxed", 1.8))
	else:
		_stream(present[0], "ambient_phase")
		var speaker: String = _choice(present)
		var sz: String = npcs[speaker]["zone"]
		var pkey := "ambient_" + phase
		var clip_slot := "hype_call" if phase == "golden_hour" else "idle_chatting"
		reactions.append(_payload(speaker, sz, sz, "ambient_phase_callout", 0.3, pkey, clip_slot, "relaxed", 2.8))
	return _emit({"kind": "ambient", "t": _r3(time_s), "event_index": event_index, "phase": phase,
		"reactions": reactions, "reputation": session_reputation(), "crowd": crowd()})

# ------------------------------------------------------------------ save / load
func to_save_dict() -> Dictionary:
	var out_npcs := {}
	for nid in cast_order:
		var st: Dictionary = npcs[nid]
		out_npcs[nid] = {"present": st["present"], "zone": st["zone"] if st["present"] else null,
			"activity": st["activity"] if st["present"] else null, "busy_until": st["busy_until"],
			"busy_kind": st["busy_kind"] if st["busy_kind"] != "" else null,
			"busy_zone": st["busy_zone"] if st["busy_zone"] != "" else null,
			"cooldowns": st["cooldowns"].duplicate()}
	return {"schema_version": cfg["schema_version"], "seed": seed_value, "phase": phase, "time_s": _r3(time_s),
		"event_index": event_index, "crowd_hype": _r3(crowd_hype), "combo_count": combo_count,
		"last_land_t": last_land_t if last_land_t >= 0.0 else null,
		"reputation": session_reputation(), "npcs": out_npcs}
