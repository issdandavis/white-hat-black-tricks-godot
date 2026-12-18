class_name LivingTownRoutine
extends Node
## Milestone 1: Park-to-Cafe-Row Living Town routine, 4 class/NPC schedule slots,
## skate commute/spot telemetry, gentle Needs tie-in, and street skate audio.

const SCHEDULE_SLOTS := [
	{
		"id": "morning_preclass",
		"label": "Morning Pre-Class",
		"start_min": 360.0,
		"end_min": 660.0,
		"next_cue": "11:00 Class Bell",
		"hot_spot": "park_curb_apron",
		"audio_phase": "morning",
		"traffic_density": "low",
	},
	{
		"id": "midday_rush",
		"label": "Midday Class-Bell Rush",
		"start_min": 660.0,
		"end_min": 900.0,
		"next_cue": "15:00 Cafe Row Hangout",
		"hot_spot": "cafe_south_stairs",
		"audio_phase": "morning",
		"traffic_density": "medium",
	},
	{
		"id": "afternoon_hangout",
		"label": "Afternoon Cafe Row Hangout",
		"start_min": 900.0,
		"end_min": 1140.0,
		"next_cue": "19:00 Dusk Session",
		"hot_spot": "front_st_ledge",
		"audio_phase": "golden",
		"traffic_density": "medium",
	},
	{
		"id": "dusk_session",
		"label": "Dusk String-Lights",
		"start_min": 1140.0,
		"end_min": 1440.0,
		"next_cue": "06:00 Morning Pre-Class",
		"hot_spot": "west_curb_drop",
		"audio_phase": "dusk",
		"traffic_density": "low",
	},
]

const WALK_SPEED_MPS := 3.2
const SKATE_AVG_SPEED_MPS := 7.2

var main: Node
var street_spots: StreetSkateSpots
var street_audio: SkateparkAudio

var active_slot_id: String = "morning_preclass"
var skate_distance_m: float = 0.0
var street_distance_m: float = 0.0
var park_distance_m: float = 0.0
var commute_saved_min: float = 0.0
var spots_hit: Dictionary = {}
var corridor_trips: int = 0
var last_zone: String = ""
var last_spot_id: String = ""
var needs_events: int = 0

var _prev_pos: Vector3 = Vector3.ZERO
var _has_prev: bool = false
var _last_audio_phase: String = ""

func setup(m: Node, spots_node: StreetSkateSpots) -> LivingTownRoutine:
	name = "LivingTownRoutine"
	main = m
	street_spots = spots_node
	if main != null and main.player != null:
		main.player.allow_street_hero_rig = true
	street_audio = SkateparkAudio.new()
	street_audio.name = "StreetSkateAudio"
	add_child(street_audio)
	street_audio.setup()
	# Street skate audio supplies SFX/roll/grind only; town Ambience owns town music & ambience loops.
	if not street_audio.music_muted:
		street_audio.toggle_music()
	if main != null and main.clock != null:
		var sl := slot_for_minute(main.clock.minute)
		active_slot_id = str(sl["id"])
		_last_audio_phase = str(sl["audio_phase"])
		street_audio.set_day_phase(_last_audio_phase, true)
	return self

static func slot_for_minute(minute: float) -> Dictionary:
	var m := fposmod(minute, 1440.0)
	for s in SCHEDULE_SLOTS:
		if m >= float(s["start_min"]) and m < float(s["end_min"]):
			return s
	return SCHEDULE_SLOTS[3] # 00:00..05:59 stays in dusk/night session

func current_slot() -> Dictionary:
	if main == null or main.clock == null:
		return SCHEDULE_SLOTS[0]
	return slot_for_minute(main.clock.minute)

func tick(delta: float) -> void:
	if main == null or main.player == null or main.clock == null:
		return
	var sl := current_slot()
	var sid := str(sl["id"])
	if sid != active_slot_id:
		active_slot_id = sid
	var phase := str(sl["audio_phase"])
	if street_audio != null and phase != _last_audio_phase:
		_last_audio_phase = phase
		street_audio.set_day_phase(phase, false)

	var pl = main.player
	var pos: Vector3 = pl.global_position
	var riding: bool = pl.board_state == "ride"
	var in_park: bool = bool(pl.park_mode)

	# Track skate distance & Park <-> Cafe Row corridor runs
	if _has_prev and riding:
		var step_d := Vector2(pos.x - _prev_pos.x, pos.z - _prev_pos.z).length()
		if step_d > 0.001 and step_d < 8.0: # ignore interior teleports
			skate_distance_m += step_d
			if in_park:
				park_distance_m += step_d
			else:
				street_distance_m += step_d
			# Commute time saved vs. walking (in game-minutes; 1 game-min ≈ 2 real-sec, scaled cleanly)
			var walk_s := step_d / WALK_SPEED_MPS
			var skate_s := step_d / SKATE_AVG_SPEED_MPS
			commute_saved_min += maxf(0.0, (walk_s - skate_s) / 60.0) * 6.0
			_sync_flags()
	_prev_pos = pos
	_has_prev = true

	if riding and not in_park:
		var zone := ""
		if pos.x >= 32.0 and pos.x <= 46.0 and absf(pos.z) < 12.0:
			zone = "skatepark_gate"
		elif pos.x >= -26.0 and pos.x <= 22.0 and absf(pos.z) < 16.0:
			zone = "cafe_row"
		if zone != "" and last_zone != "" and zone != last_zone:
			corridor_trips += 1
			if main.has_method("toast"):
				var msg := "Skated Park -> Cafe Row (saved %.1f min)" % commute_saved_min if zone == "cafe_row" else "Skated Cafe Row -> Harbor Skatepark"
				main.toast(msg)
			_sync_flags()
		if zone != "":
			last_zone = zone

	# Tick street skate audio when riding outside the skatepark
	if street_audio != null:
		if riding and not in_park:
			var on_floor: bool = pl.is_on_floor()
			var grinding: bool = not pl.grinding.is_empty()
			var on_wood: bool = str(pl.surface) == "wood"
			var stone_grind: bool = grinding and str(pl.grinding.get("kind", "")) == "ledge"
			street_audio.update_motion(float(pl.speed), on_floor, grinding, on_wood, stone_grind, delta)
		else:
			street_audio.update_motion(0.0, false, false, false, false, delta)

func on_skate_event(kind: String, info: Dictionary) -> void:
	if main == null or main.player == null or main.state == null:
		return
	var pl = main.player
	var in_park: bool = bool(pl.park_mode)
	var pos: Vector3 = pl.global_position
	var on_wood: bool = str(pl.surface) == "wood"

	# Route outdoor street skate events to street_audio
	if not in_park and street_audio != null:
		var ev := info.duplicate()
		ev["kind"] = kind
		street_audio.on_park_event(ev, maxi(1, int(info.get("combo", 1))), on_wood)

	# Detect street skate spot hits
	if not in_park and street_spots != null and kind in ["grind_start", "pop", "land", "trick"]:
		var sp := street_spots.nearest_spot(pos, 3.8)
		if not sp.is_empty():
			var sp_id := str(sp["id"])
			var prev := int(spots_hit.get(sp_id, 0))
			spots_hit[sp_id] = prev + 1
			last_spot_id = sp_id
			if prev == 0:
				Needs.apply(main.state, {"fun": 3.0})
				needs_events += 1
				if main.has_method("toast"):
					main.toast("Street Spot: %s" % str(sp["label"]))
			_sync_flags()

	# Gentle Needs tie-in (only when Jules actually skates)
	match kind:
		"push", "pop":
			Needs.apply(main.state, {"energy": -0.35, "hunger": -0.25})
			needs_events += 1
		"grind_start":
			var near_cafe := not in_park and absf(pos.x) < 42.0 and absf(pos.z) < 20.0
			Needs.apply(main.state, {"fun": 1.8, "social": 0.5 if near_cafe else 0.0})
			needs_events += 1
		"land":
			if float(info.get("air_t", 0.0)) >= 0.25:
				Needs.apply(main.state, {"fun": 1.2})
				needs_events += 1
		"combo_bank":
			Needs.apply(main.state, {"fun": 2.5, "social": 0.6})
			needs_events += 1

func _sync_flags() -> void:
	if main == null or main.state == null:
		return
	main.state.flags["m1_routine"] = {
		"slot": active_slot_id,
		"skate_m": snappedf(skate_distance_m, 0.1),
		"street_m": snappedf(street_distance_m, 0.1),
		"park_m": snappedf(park_distance_m, 0.1),
		"commute_saved_min": snappedf(commute_saved_min, 0.1),
		"spots_hit": spots_hit.duplicate(),
		"corridor_trips": corridor_trips,
		"needs_events": needs_events,
	}

func hud_summary(on_board: bool, truck_preset: String, mold_preset: String) -> String:
	var sl := current_slot()
	var base := "%s · Next: %s" % [str(sl["label"]), str(sl["next_cue"])]
	if on_board:
		return "%s · %s/%s · %.0fm" % [base, truck_preset.to_upper(), mold_preset.to_upper(), skate_distance_m]
	return base
