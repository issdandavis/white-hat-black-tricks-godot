extends Node3D
## White Hat, Black Tricks: Harbor End open-world greybox around the first
## zone (Cafe Row). Controls: WASD/left stick move · Shift/RB run · Space/A
## jump/ollie/climb · mouse (click to capture), arrows or right stick camera ·
## E/X interact · F/Y punch · Q/B skateboard on/off · G drop board · Ctrl/L3
## manual · C/R3 low street camera · V/D-pad up HarborNet route view ·
## M/D-pad down town map · T skip one hour · [ ] clock speed · F5 save ·
## F9 load · F8 new game · F1 help · Esc/Start pause.

var world: WorldBuilder
var clock: DayNight
var state := GameState.new()
var amb: Ambience
var player: CharacterBody3D
var npcs: Array[TownNPC] = []
var terminal: CampusTerminal
var beats: Beats
var hud_clock: Label
var hud_info: Label
var hud_hint: Label
var hud_talk: Label
var hud_toast: Label
var hud_help: Label
var fade: ColorRect
var _talk_timer := 0.0
var _toast_timer := 0.0
# Dec 10 pacing P1-2: toasts queue instead of overwriting each other (each stays up >= TOAST_MIN_S)
const TOAST_MIN_S := 2.0
const TOAST_LIFE_S := 5.0
const TOAST_QUEUE_MAX := 4
var _toast_q: Array[String] = []
var _toast_age := 0.0
var _skip_armed := false     # pacing P1-6: the last [T] tap warned about a needed class
var _skip_hold_t := 0.0
var _focus := ""
var _hint_override := ""
var automation := ""
var route: RouteNet
var town: TownBuilder
var extras: BlockExtras
var town_npcs: Array[TownWalker] = []
var agentic_drivers: Array = []   # v10: Codet's in-engine NPC brain, opt-in with -- --agentic-npcs (theo, ines)
var all_spots := {}
var hud_trick: Label
var hud_where: Label
var route_overlay: ColorRect
var map_layer: Control
var map_dot: ColorRect
var _chunk_t := 0.0
var _tour_t := 0.0
var tour_cam: Camera3D

static func setup_input() -> void:
	# Keyboard defaults (the source of truth for keys; tests/controls_regression reads this table).
	# Mouse buttons, gamepad buttons, sticks and player rebinding (user://input_bindings.json) are in InputConfig.
	var keys := {
		"move_forward": [KEY_W], "move_back": [KEY_S], "move_left": [KEY_A], "move_right": [KEY_D],
		"cam_left": [KEY_LEFT], "cam_right": [KEY_RIGHT], "cam_up": [KEY_UP], "cam_down": [KEY_DOWN],
		"run": [KEY_SHIFT], "jump": [KEY_SPACE], "interact": [KEY_E], "punch": [KEY_F], "skip_hour": [KEY_T],
		"slower": [KEY_BRACKETLEFT], "faster": [KEY_BRACKETRIGHT], "help": [KEY_F1], "pause_game": [KEY_ESCAPE],
		"save": [KEY_F5], "load": [KEY_F9], "new_game": [KEY_F8],
		"board": [KEY_Q], "drop_board": [KEY_G], "truck_preset": [KEY_U], "trick_mold_preset": [KEY_Y], "trick_flip": [KEY_Z], "grab": [KEY_X], "manual": [KEY_CTRL], "low_cam": [KEY_C], "route_view": [KEY_V], "map": [KEY_M], "quality": [KEY_F2],
		"planner": [KEY_J], "marker": [KEY_B],
		"dive_attack": [KEY_F], "dive_heavy_mod": [KEY_SHIFT], "dive_parry": [KEY_C], "dive_dodge": [KEY_SPACE], "dive_rise_step": [KEY_R], "dive_logout": [KEY_E]}
	var pads: Dictionary = InputConfig.DEFAULTS   # gamepad / mouse / stick bindings per action
	InputConfig.apply(keys, pads)

const NEW_GAME_HOLD_S := 1.5
var _new_game_t := 0.0

func _input(event: InputEvent) -> void:
	InputConfig.note_event(event)      # last device used, for prompt glyphs

var photo: PhotoMode
var fp_body: FpBodyEdit        # Dec 20: first-person self view + live body self edit
var wheel: GestureWheel
var unpack: Unpacking           # v7: moving-day unpacking
var hearing: Hearing            # v7: the essay hearing + evidence
var academy: Academy            # v8: classes, rooms, credits, Dive license
var crowd: CampusCrowd          # v8: College Hill crowd + polish
var outskirts: Outskirts        # v9: Cedar Ridge countryside east of town
var inspect: InspectView        # v9: carved bird + Name Log inspect view
var costumes: CostumeEvents     # v9: Jules's event outfits (Dive Lab, Toga Day, Foam Joust Fair)
var gulls: Gulls                # v9: stare-and-hop gulls at the harbor, Mill Square and campus edge
var charm_dress: CharmDress     # Dec 21 charm pass
var charm_text: CharmText
var critters: Critters
var town_bells: TownBells
var dive: Dive                  # v8: the Dive rigs (dive.gd)
var day_one: DayOne             # v10: FIRST DAY mission (day_one.gd)
var day_two: DayTwo             # v11: DAY TWO (day_two.gd)
var day_summary: DaySummary     # v11: the night summary card (day_summary.gd)
var cutscenes: CutscenePlayer   # v10: still-panel cutscenes (cutscene_player.gd)
var arcade_host: ArcadeHost     # Dec 9: Cafe Row arcade cabinets (scripts/arcade/arcade_host.gd); made on first use
var needs_hud: HudNeeds         # Inside Pause / Today
var home_base: HomeBase
var _notice_chime: AudioStreamPlayer
var player_build: NetBuildController   # Dec 10: Codet's Player Build Mode (addons/player_build) + LAN seam; K toggles
var lan: LanMultiplayer         # Dec 10: LAN session (/root/LanSession) or null; only with -- --lan-host / --lan-join
var touch: TouchControls        # Dec 10 mobile: on-screen touch controls (hidden + inert on desktop unless a touch / --touch-ui)
var interiors: Interiors        # Dec 12: loaded interior scenes (scripts/interiors/interiors.gd)
var gadgets: Gadgets            # Dec 16: unlockable concept devices (scripts/gadgets/gadgets.gd)
var free_loop: FreeLoop         # Dec 12: the free-play loop (scripts/free_loop.gd); -- --loop or after DAY TWO
var daily_gigs: DailyGigs       # Dec 22: one paid gig a day after the loop (scripts/daily_gigs.gd); -- --gigs
var traffic: Traffic            # Dec 11: ambient AI traffic (scripts/traffic/); off in scripted runs unless -- --traffic
var street_spots: StreetSkateSpots   # Dec 18 M1: Front St <-> Cafe Row street skate spots
var living_routine: LivingTownRoutine # Dec 18 M1: 4 class/NPC schedule slots, skate commute/needs, street skate audio
const SkateHudOverlayScript = preload("res://scripts/skate_hud_overlay.gd")
var skate_hud: Control                # Dec 18 visual upgrade: sleek glowing-cyan skate HUD overlay
var _bd_t := 0.0

func _ready() -> void:
	SimTime.ms = 0.0
	setup_input()
	var args := OS.get_cmdline_user_args()
	for a in ["--shots", "--smoke", "--tour", "--shots2", "--tour2", "--shots3", "--shots4", "--bench", "--tour4", "--shots_art", "--shots_chars", "--shots_posters", "--shots_photo", "--shots_gestures", "--movie_faces", "--shots_v7", "--movie_v7", "--bench_close", "--shots_theo", "--shots_interiors", "--shots_campus", "--shots_rooms", "--shots_dive", "--bench_campus", "--movie_v8", "--shots_v9_dive", "--shots_v9_outskirts", "--movie_v9", "--bench_v9", "--shots_v9_handoff", "--shots_v9_batch2", "--movie_v9b", "--shots_v10", "--movie_v10", "--movie_v10_loco", "--shots_v10_cutscene", "--shots_looks", "--shots_day2"]:
		if a in args:
			automation = a
	world = WorldBuilder.new(self)
	world.build()
	route = RouteNet.new()
	route.name = "HarborNetRoutes"
	add_child(route)
	town = TownBuilder.new(self, world, route)
	town.build()
	extras = BlockExtras.new(world)
	extras.build()
	LookPass.apply(world, town)      # v5: PBR surfaces + decals
	StreetDensity.build(town, PbrLib.pick_quality())   # looks pass §5: poles + wires, meters, bollards, stop signs
	PosterPass.apply(world)          # v6: Graphy 2 posters/signs (art-work/posters)
	PropPass.apply(world)            # v7: Graphy 2 cafe props on Mara's counter
	PropPass.backdrop(world.root)    # v7: painted mountain backdrop (not on low/web)
	photo = PhotoMode.new().setup(self)   # v6 F2: P = photo mode / movie camera
	wheel = GestureWheel.new().setup(self)   # v6 step 5: R = gesture wheel
	_spot_uses()
	SmartProps.build(self)           # Dec 9: campus snack machine + Rec lockers (smart objects) as town spots
	var apt_node := find_child("JulesApartment", true, false)
	if apt_node:                     # Dec 9 controls: camera-only colliders on the apartment block's bare wall meshes
		print("CAMERA_COLLIDERS ", CameraColliders.add(apt_node.get_parent()))
	clock = DayNight.new()
	clock.neon = world.neon_mats
	clock.lamps = world.lamps
	clock.lamp_heads = world.lamp_heads
	clock.spill = town.art.spill_decals
	add_child(clock)
	clock.setup(self)
	amb = Ambience.new()
	add_child(amb)
	amb.setup(world, self)
	player = preload("res://scripts/player.gd").new()
	player.name = "Jules"
	add_child(player)
	player.global_position = Vector3(2, 0.1, -1.5)
	player.route = route
	player.skate_event.connect(_on_skate_event)
	state.skills_improved.connect(_on_skills_improved)
	_notice_chime = AudioStreamPlayer.new()
	_notice_chime.bus = "SFX"
	_notice_chime.stream = preload("res://audio/sfx/ui_notification.ogg")
	_notice_chime.volume_db = -7.0
	add_child(_notice_chime)
	for r in NpcRoster.roster():
		var n := TownNPC.new().setup(r["name"], r["schedule"], world.spots, r["look"], r["speed"])
		n.overrides = r.get("overrides", [])
		add_child(n)
		npcs.append(n)
	all_spots = world.spots.duplicate()
	all_spots.merge(town.spots)
	for r in TownRoster.roster():
		var w := TownWalker.new()
		w.setup(r["name"], r["plan"], all_spots, r["look"], r["speed"])
		w.setup_town(town)
		add_child(w)
		town_npcs.append(w)
	if "--agentic-npcs" in OS.get_cmdline_user_args():   # opt-in while we test it; never the default
		var cast_ids: Array = AgenticCast.spawn(self)   # Dec 9: Dez* and later kit-built townsfolk
		agentic_drivers = load("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs], [], ["theo", "ines"] + cast_ids)
		print("AGENTIC_NPCS %d driver(s)" % agentic_drivers.size())
	place_npcs()
	terminal = CampusTerminal.new()
	terminal.host = self
	add_child(terminal)
	terminal.closed.connect(func(): player.frozen = false)
	_build_hud()
	HudClean.apply(self)     # looks pass: calmer HUD
	skate_hud = SkateHudOverlayScript.new().setup(self)
	hud_clock.get_parent().add_child(skate_hud)
	needs_hud = HudNeeds.new()
	touch = TouchControls.new().setup(self)   # Dec 10 mobile: touch overlay (scripts/touch_controls.gd)
	add_child(touch)
	fp_body = FpBodyEdit.new().setup(self)   # Dec 20: [I] first-person self view, [F3] self edit
	add_child(fp_body)
	beats = Beats.new()
	add_child(beats)
	beats.setup(self)
	hearing = Hearing.new().setup(self)
	add_child(hearing)
	unpack = Unpacking.new()
	add_child(unpack)
	unpack.setup(self)
	academy = Academy.new()
	add_child(academy)
	academy.setup(self)
	dive = Dive.new()
	add_child(dive)
	dive.setup(self)
	crowd = CampusCrowd.new()
	add_child(crowd)
	crowd.setup(self)
	outskirts = Outskirts.new()
	add_child(outskirts)
	outskirts.setup(self)
	inspect = InspectView.new()
	add_child(inspect)
	inspect.setup(self)
	costumes = CostumeEvents.new()
	add_child(costumes)
	costumes.setup(self)
	gulls = Gulls.new()
	add_child(gulls)
	gulls.setup(self)
	charm_dress = CharmDress.new()
	charm_dress.build(self)          # Dec 21 charm: street greenery and clutter
	charm_text = CharmText.new()
	charm_text.build(self)           # Dec 21 charm: shop boards, notice board, plaques, boat names
	critters = Critters.new()
	add_child(critters)
	critters.setup(self)             # Dec 21 charm: seal, crows, lawn flamingo
	town_bells = TownBells.new()
	add_child(town_bells)
	town_bells.setup(self)           # Dec 21 charm: campus bell, Tide Clock bell, bus stop PA
	day_one = DayOne.new()
	add_child(day_one)
	day_one.setup(self)
	day_two = DayTwo.new()
	add_child(day_two)
	day_two.setup(self)
	day_summary = DaySummary.new()
	add_child(day_summary)
	day_summary.setup(self)
	day_summary.woke.connect(_on_woke)
	interiors = Interiors.new().setup(self)
	add_child(interiors)
	gadgets = Gadgets.new().setup(self)   # Dec 16: unlockable concept devices (book scanner)
	add_child(gadgets)
	free_loop = FreeLoop.new().setup(self)
	add_child(free_loop)
	daily_gigs = DailyGigs.new().setup(self)
	add_child(daily_gigs)
	cutscenes = CutscenePlayer.new()
	add_child(cutscenes)
	# Dec 10: Player Build Mode, after setup_input() + day_one.setup() (the builder reads the finished InputMap).
	# K toggles it, so B stays the soft marker and the InputMap is untouched outside Build Mode (free_toggle off).
	player_build = NetBuildController.new()
	player_build.setup(self, player, player.camera, {"slot": "playtest", "toggle_key": KEY_K, "free_toggle": false})
	player_build.piece_placed.connect(_on_piece_placed)
	player_build.build_saved.connect(func(_path, _count): if GameState.has_save(): _save_builds())
	lan = LanMultiplayer.ensure(self)   # null (and no network at all) unless a LAN flag was given
	traffic = Traffic.new()          # Dec 11: ambient AI traffic, after beats (it yields to the Harbor Transit buses)
	add_child(traffic)
	traffic.setup(self)
	home_base = HomeBase.new()
	add_child(home_base)
	home_base.setup(self)
	street_spots = StreetSkateSpots.new().setup(route)
	add_child(street_spots)
	living_routine = LivingTownRoutine.new()
	add_child(living_routine)
	living_routine.setup(self, street_spots)
	if automation != "":
		GameState.pending = {}
		call_deferred({"--shots": "_take_screenshots", "--smoke": "_smoke", "--tour": "_tour_start", "--shots2": "_take_screenshots_town", "--tour2": "_tour2_start", "--shots3": "_take_screenshots_compare", "--shots4": "_take_screenshots_v5", "--bench": "_bench", "--tour4": "_tour4_start", "--shots_art": "_take_screenshots_art", "--shots_chars": "_take_screenshots_chars", "--shots_posters": "_take_screenshots_posters", "--shots_photo": "_take_screenshots_photo", "--shots_gestures": "_take_screenshots_gestures", "--movie_faces": "_movie_faces", "--shots_v7": "_shots_v7", "--movie_v7": "_movie_v7", "--bench_close": "_bench_close", "--shots_theo": "_shots_theo", "--shots_interiors": "_shots_interiors", "--shots_campus": "_shots_campus", "--shots_rooms": "_shots_rooms", "--shots_dive": "_shots_dive", "--bench_campus": "_bench_campus", "--movie_v8": "_movie_v8", "--shots_v9_dive": "_shots_v9_dive", "--shots_v9_outskirts": "_shots_v9_outskirts", "--movie_v9": "_movie_v9", "--bench_v9": "_bench_v9", "--shots_v9_handoff": "_shots_v9_handoff", "--shots_v9_batch2": "_shots_v9_batch2", "--movie_v9b": "_movie_v9b", "--shots_v10": "_shots_v10", "--movie_v10": "_movie_v10", "--movie_v10_loco": "_movie_v10_loco", "--shots_v10_cutscene": "_shots_v10_cutscene", "--shots_looks": "_shots_looks", "--shots_day2": "_shots_day2"}[automation])
	elif "--loop" in args:
		GameState.pending = {}    # Dec 12: straight into the free-play loop (Day 3 morning, in 3A)
		call_deferred("_start_loop")
	elif "--gigs" in args:
		GameState.pending = {}    # Dec 22: a free morning with the first loop done and the daily gigs on
		call_deferred("_start_gigs")
	elif "--skatepark" in args:
		GameState.pending = {}    # Dec 17: direct entry into "A Day at the Skatepark" vertical slice
		call_deferred("_start_skatepark")
	elif agent_bridge_on():
		GameState.pending = {}    # agent bridge: no intro, no cutscene, no player save; FIRST DAY at 07:30
		call_deferred("_start_day1")
	elif "--day1" in args:
		GameState.pending = {}
		call_deferred("_start_day1")
	elif GameState.pending.get("post_intro", false):
		GameState.pending = {}
		call_deferred("_opening")
	elif GameState.has_save():
		load_game()
	else:
		call_deferred("_opening")

## v10: a new game opens on the Moving Day cutscene (still panels, pan/zoom, bubbles); its 2-choice
## ending is the couch choice, then play goes live on the landing. -- --no-cutscene skips it.
func _opening() -> void:
	if "--no-cutscene" in OS.get_cmdline_user_args() or CutscenePlayer.load_data("moving_day").is_empty():
		beats.start_couch_choice()
		return
	beats.start_couch_choice(false)
	var hud_was: bool = hud_clock.get_parent().visible
	hud_clock.get_parent().visible = false
	var c := await cutscenes.play("moving_day")
	hud_clock.get_parent().visible = hud_was
	if c >= 0:
		beats.couch_from_cutscene(c)
	else:
		beats.start_couch_choice()

func _exit_tree() -> void:
	PersonModel._mat_cache.clear()

# ---------- helpers other scripts call ----------
func npc(n: String) -> TownNPC:
	for x in npcs:
		if x.npc_name == n:
			return x
	return null

func place_npcs() -> void:
	for n in npcs:
		n.day = clock.day
		if not n.hold:
			n.place_at(clock.minute)
	for w in town_npcs:
		w.day = clock.day
		if not w.hold:
			w.place_at(clock.minute)
			w.far = false
			w.visible = not w.spots[w.target_spot(clock.minute)]["hidden"]

## Objects people use at the block's spots (Sims borrow): face it, sit, fiddle.
func _spot_uses() -> void:
	var uses := {
		"washers": [Vector3(1.5, 0, -13.3), "gesture"], "laundry_counter": [Vector3(-3, 0, -7.5), "gesture"],
		"cafe_counter": [Vector3(15, 0, -10.2), "gesture"], "noodle_bar": [Vector3(-6, 0, 13), "watch"],
		"arcade": [Vector3(-16, 0, 13), "gesture"], "bench": [Vector3(3.5, 0, 1.0), "sit"],
		"bus_stop": [Vector3(-13.5, 0, 2.6), "watch"], "cafe_steps": [Vector3(16.5, 0, 2.0), "watch"]}
	for k in uses:
		if world.spots.has(k):
			world.spots[k]["use"] = {"face": uses[k][0], "act": uses[k][1]}

func say(who: String, line: String) -> void:
	hud_talk.text = "%s: \"%s\"" % [who, line]
	_talk_timer = 3.0 + line.length() * 0.045
	var n := npc(who.capitalize()) if who == "MARA" else null
	if n:
		n.say_anim(2.5)

func hint(text: String) -> void:
	_hint_override = text

func _on_skate_event(kind: String, info: Dictionary) -> void:
	MacroSkills.skate(state, clock.day, kind, info)
	if living_routine != null:
		living_routine.on_skate_event(kind, info)
	if skate_hud != null:
		skate_hud.on_skate_event(kind, info)

func _on_piece_placed(_id: String, record: Dictionary) -> void:
	if not player_build.applying and record.get("by", "") == "player":
		MacroSkills.record(state, "build", clock.day)

func _apply_skills() -> void:
	player.manual_limit = 5.0 + 0.15 * MacroSkills.rank_of(state, "coordination")

func _on_skills_improved(skills: Array) -> void:
	_apply_skills()
	var names := PackedStringArray()
	for skill in skills:
		names.append(str(skill).capitalize())
	_notice_chime.play()
	toast("Practice paid off  ·  " + " + ".join(names))

func _log_notice(text: String) -> void:
	var logbook: Array = state.flags.get("notice_log", [])
	var day := int(state.flags.get("story_day", 0))
	if day <= 0:
		day = clock.day
	if not logbook.is_empty() and logbook.back().text == text and int(logbook.back().day) == day:
		return
	logbook.append({"day": day, "time": clock.clock_text(), "text": text})
	while logbook.size() > 24:
		logbook.pop_front()
	state.flags["notice_log"] = logbook

## A short event line for the HUD. Dec 10 (pacing P1-2): a new toast never wipes one that has been up for
## less than TOAST_MIN_S; it waits in a small queue (duplicates dropped, oldest dropped past TOAST_QUEUE_MAX).
## Timing is frame-delta (sim) time only, so bridge replays stay identical.
## urgent = direct feedback to a key the player just pressed (e.g. [T]): shown at once, the queue keeps waiting.
func toast(text: String, urgent := false) -> void:
	if text == "":
		clear_toasts()
		return
	_log_notice(text)
	if urgent:
		_toast_q.erase(text)
		_show_toast(text)
		return
	if text == hud_toast.text or text in _toast_q:
		return
	if hud_toast.text != "" and (_toast_age < TOAST_MIN_S or not _toast_q.is_empty()):
		_toast_q.append(text)
		while _toast_q.size() > TOAST_QUEUE_MAX:
			_toast_q.pop_front()
		return
	_show_toast(text)

func _show_toast(text: String) -> void:
	hud_toast.text = text
	_toast_timer = TOAST_LIFE_S
	_toast_age = 0.0

func clear_toasts() -> void:
	_toast_q.clear()
	hud_toast.text = ""
	_toast_timer = 0.0
	_toast_age = 0.0

## Per frame (main._process): age the shown toast, hand over to the next queued one after TOAST_MIN_S.
func _toast_tick(delta: float) -> void:
	_toast_age += delta
	if not _toast_q.is_empty() and (hud_toast.text == "" or _toast_age >= TOAST_MIN_S):
		_show_toast(_toast_q.pop_front())
		return
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer <= 0.0:
			hud_toast.text = ""

func fade_flash() -> void:
	var tw := create_tween()
	fade.color.a = 1.0
	tw.tween_property(fade, "color:a", 0.0, 0.8)

func save_game() -> void:
	var pos: Vector3 = HomeBase.EXIT if beats.mode == "home_visit" else player.global_position
	if state.save(clock, pos, player.yaw):
		_save_builds()
		toast("Game saved (F9 loads).")

## Dec 22: what the player built belongs to the save: written beside it, and back with it. In a LAN session the host
## keeps the build, so nothing is written or read here.
func _save_builds() -> void:
	if player_build != null and not player_build.net_on():
		player_build.build_log.save(GameState.builds_path())

func _load_builds() -> void:
	if player_build == null or player_build.net_on():
		return
	var path := GameState.builds_path()
	if not FileAccess.file_exists(path):
		path = player_build.default_path()      # a save from before Dec 22: take what Ctrl+S had kept
	if FileAccess.file_exists(path):
		player_build.load_build(path)
	else:
		player_build.clear()

## Dec 9 arcade: the cabinet host, created lazily so a run that never plays has no extra node.
func arcade() -> ArcadeHost:
	if arcade_host == null or not is_instance_valid(arcade_host):
		arcade_host = ArcadeHost.new().setup(self)
		add_child(arcade_host)
	return arcade_host

## Agent bridge (scripts/agent_bridge.gd, autoload): on only with -- --agent-bridge.
func agent_bridge_on() -> bool:
	var ab := get_node_or_null("/root/AgentBridge")
	return ab != null and bool(ab.get("active"))

func automation_on() -> bool:
	return automation != ""

## v11: the summary card's Wake up. After FIRST DAY -> DAY TWO starts; after DAY TWO -> the morning hook.
func _on_woke() -> void:
	var sd := int(state.flags.get("story_day", 0))
	if sd <= 1 and bool(state.flags.get("day1_done", false)) and int(state.flags.get("day2_step", -1)) < 0:
		day_two.begin()
	elif sd == 2 and bool(state.flags.get("day2_done", false)):
		Meters.open_day(state, 3, clock.minute)
		day_two.morning_hook()
	save_game()

func load_game() -> void:
	if dive and dive.active != "":
		dive.log_out("load")
	var d := state.load_save()
	if d.is_empty():
		toast("No save yet (F5 saves).")
		return
	clock.minute = float(d.get("minute", 840.0))
	clock.day = int(d.get("day", 1))
	clock.apply()
	Needs.sync(state, clock)     # Phase 1: no decay across the load jump
	var p: Array = d.get("pos", [2, 0.1, -1.5])
	player.stand_up(Vector3(p[0], p[1] + 0.1, p[2]))
	player.yaw = float(d.get("yaw", 0.0))
	for n in npcs:
		n.release()
	place_npcs()
	beats.mode = ""
	beats.apply_couch_state()
	unpack.sync()
	home_base.reset_after_load()
	_apply_skills()
	clear_toasts()
	academy.sync_after_load()
	day_one.sync_after_load()
	day_two.sync_after_load()
	interiors.sync_after_load()
	daily_gigs.sync_after_load()
	if gadgets:
		gadgets.sync_after_load()
	_load_builds()
	amb.set_radio(state.flags["radio_on"])
	toast("Loaded  ·  " + HudClean.clock_line(self, ""))

# ---------- HUD ----------
func _build_hud() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	hud_clock = _hud_label(c, Vector2(18, 12), 26, Color(0.2, 0.95, 1.0))
	hud_info = _hud_label(c, Vector2(18, 46), 17, Color(1.0, 0.85, 0.3))
	hud_help = _hud_label(c, Vector2(18, 72), 15, Color(0.95, 0.9, 1.0))
	hud_help.text = "WASD/stick move · Shift run · Space jump / climb / ollie · click+mouse / arrows: camera · E talk/use · F punch\nQ skateboard on/off · G put board down · Ctrl manual · C low street cam · V HarborNet route view · M town map\nT +1 hour · [ ] clock speed · F2 graphics quality · P photo mode · R gestures · J day planner · B soft marker · F5 save · F9 load · F8 new game · F1 hide help · Esc / Start pause"
	hud_hint = _bottom(c, -64, 22, Color(1, 0.85, 0.3))
	hud_talk = _bottom(c, -128, 22, Color(1, 1, 1))
	hud_toast = _hud_label(c, Vector2(0, 0), 19, Color(0.6, 1.0, 0.7))
	hud_toast.anchor_left = 0.5
	hud_toast.anchor_right = 0.5
	hud_toast.offset_left = -480
	hud_toast.offset_right = 480
	hud_toast.offset_top = 112
	hud_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hud_toast.autowrap_mode = TextServer.AUTOWRAP_WORD
	hud_trick = _bottom(c, -200, 30, Color(1.0, 0.35, 0.55))
	hud_where = _hud_label(c, Vector2(0, 12), 18, Color(0.75, 1.0, 0.95))
	hud_where.anchor_left = 1.0
	hud_where.anchor_right = 1.0
	hud_where.offset_left = -760
	hud_where.offset_right = -18
	hud_where.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	route_overlay = ColorRect.new()
	route_overlay.anchor_right = 1.0
	route_overlay.anchor_bottom = 1.0
	route_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform float t = 0.0;
void fragment() {
	float scan = 0.5 + 0.5 * sin(SCREEN_UV.y * 420.0 + t * 6.0);
	float edge = smoothstep(0.35, 0.75, distance(SCREEN_UV, vec2(0.5)));
	COLOR = vec4(0.2, 0.95, 1.0, 0.035 * scan + 0.22 * edge);
}"""
	var smat := ShaderMaterial.new()
	smat.shader = sh
	route_overlay.material = smat
	route_overlay.visible = false
	c.add_child(route_overlay)
	var rl := _hud_label(c, Vector2(0, 0), 18, Color(0.2, 0.95, 1.0))
	rl.text = "HARBORNET · ROUTE VIEW  (glowing edges: grind / climb / vault)"
	rl.anchor_left = 0.5
	rl.anchor_right = 0.5
	rl.offset_left = -320
	rl.offset_right = 320
	rl.offset_top = 150
	rl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rl.visible = false
	route_overlay.set_meta("label", rl)
	_build_map(c)
	fade = ColorRect.new()
	fade.color = Color(0.03, 0.01, 0.08, 0.0)
	fade.anchor_right = 1.0
	fade.anchor_bottom = 1.0
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(fade)

func _build_map(c: CanvasLayer) -> void:
	map_layer = Control.new()
	map_layer.anchor_right = 1.0
	map_layer.anchor_bottom = 1.0
	map_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	map_layer.visible = false
	c.add_child(map_layer)
	var bg := ColorRect.new()
	bg.color = Color(0.05, 0.02, 0.12, 0.75)
	bg.anchor_right = 1.0
	bg.anchor_bottom = 1.0
	map_layer.add_child(bg)
	var tr := TextureRect.new()
	tr.texture = load("res://assets/harbor_end_map.png")
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.anchor_right = 1.0
	tr.anchor_bottom = 1.0
	tr.offset_top = 10
	tr.offset_bottom = -10
	map_layer.add_child(tr)
	map_dot = ColorRect.new()
	map_dot.color = Color(1.0, 0.2, 0.6)
	map_dot.size = Vector2(12, 12)
	map_layer.add_child(map_dot)

## Player position -> pixel on the map PNG (same transform as tools/town_map.py).
func _map_point(p: Vector3) -> Vector2:
	var img := Vector2((p.x + 360.0) * 2.0, (p.z + 300.0) * 2.0 + 70.0)
	var vp := get_viewport().get_visible_rect().size
	var tex_size := Vector2(1070, 1150)
	var area := Vector2(vp.x, vp.y - 20.0)
	var sc := minf(area.x / tex_size.x, area.y / tex_size.y)
	var origin := Vector2((vp.x - tex_size.x * sc) * 0.5, 10.0 + (area.y - tex_size.y * sc) * 0.5)
	return origin + img * sc

func district_at(p: Vector3) -> String:
	if academy and academy.current != "":
		return "Harbor State · " + Academy.DOORS[academy.current]["title"]
	var name := "Harbor End"
	for d in TownData.DISTRICTS:
		if p.x >= d[1] and p.x <= d[3] and p.z >= d[2] and p.z <= d[4]:
			name = str(d[0]).split(" (")[0]
	if p.x > 166.0 and p.x < 480.0 and p.z > -345.0 and p.z < 75.0:
		name = "Cedar Ridge Outskirts"
	return name

func _bottom(c: CanvasLayer, top: int, size: int, col: Color) -> Label:
	var l := _hud_label(c, Vector2.ZERO, size, col)
	l.anchor_left = 0.5
	l.anchor_right = 0.5
	l.anchor_top = 1.0
	l.anchor_bottom = 1.0
	l.offset_top = top
	l.offset_left = -560
	l.offset_right = 560
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	return l

func _hud_label(c: CanvasLayer, pos: Vector2, size: int, col: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.04, 0.25))
	l.add_theme_constant_override("outline_size", 8)
	c.add_child(l)
	return l

func _info_text() -> String:
	var s := ""
	if state.withdrawn("Mara", beats.abs_min()):
		s += " · Mara is withdrawn today"
	var m := clock.minute
	if m >= 22 * 60 and m < Beats.LAST_BUS + Beats.DWELL:
		var left := int(Beats.LAST_BUS + Beats.DWELL - m)
		s += " · LAST BUS leaves 23:45 (in %d:%02d)" % [left / 60, left % 60]
	elif beats.last_bus_gone(m) and m >= Beats.LAST_BUS:
		s += " · last bus: gone"
	return s.trim_prefix(" · ")

# ---------- frame ----------
## Agent bridge profiling: per-section microseconds in _process (off unless the bridge's profile action turns it on).
var prof_on := false
var _info_t := 0.0
var prof := {}
func _pt(k: String, t0: int) -> int:
	var now := Time.get_ticks_usec()
	prof[k] = int(prof.get(k, 0)) + now - t0
	return now

func _process(delta: float) -> void:
	SimTime.tick(delta)
	_build_input_owner()
	var _t0 := Time.get_ticks_usec() if prof_on else 0
	if automation == "--tour":
		_tour_tick(delta)
	elif automation == "--tour2" or automation == "--tour4":
		_tour2_tick(delta)
	var spd_txt := "" if clock.min_per_sec <= 2.0 else "  (%dx)" % int(clock.min_per_sec / 2.0)
	if clock.rate() < clock.min_per_sec:
		spd_txt += "  · golden hour (clock slows)"
	hud_clock.text = HudClean.clock_line(self, spd_txt + ("  ⏸ fixed clock" if clock.paused and automation == "" else ""))   # looks pass: one calm line
	_info_t -= delta
	if _info_t <= 0.0 or automation != "":   # agent-bridge profile: string building 4x a second is plenty
		_info_t = 0.25
		hud_info.text = _info_text()
	if prof_on: _t0 = _pt("hud_text", _t0)
	for drv in agentic_drivers:
		drv.update(delta, clock)
	for n in npcs:
		n.day = clock.day
		n.tick(delta, clock.minute)
	if prof_on: _t0 = _pt("npcs_tick", _t0)
	var cam := get_viewport().get_camera_3d()
	var cam_pos := cam.global_position if cam else player.global_position
	for w in town_npcs:
		w.day = clock.day
		w.set_far(w.global_position.distance_to(cam_pos) > 150.0)
		w.tick(delta, clock.minute)
	if prof_on: _t0 = _pt("town_walkers", _t0)
	crowd.tick(delta, cam_pos)
	if prof_on: _t0 = _pt("campus_crowd", _t0)
	outskirts.tick(delta, cam_pos)
	if prof_on: _t0 = _pt("outskirts", _t0)
	_chunk_t -= delta
	if _chunk_t <= 0.0:
		_chunk_t = 0.25
		town.update_chunks(cam_pos)
	if prof_on: _t0 = _pt("town_chunks", _t0)
	extras.tick(delta, player.global_position, 1.0 - clock.daylight())
	if prof_on: _t0 = _pt("block_extras", _t0)
	_hint_override = ""
	beats.tick(delta)
	if prof_on: _t0 = _pt("beats_buses", _t0)
	unpack.tick(delta)
	academy.tick(delta)
	day_one.tick(delta)
	day_two.tick(delta)
	interiors.tick(delta)
	free_loop.tick(delta)
	daily_gigs.tick(delta)
	if living_routine != null:
		living_routine.tick(delta)
	if player.model is HeroModel:
		(player.model as HeroModel).set_meters(Meters.kc(state), Meters.rr(state))
	_needs_tick()
	if prof_on: _t0 = _pt("unpack_academy_day1", _t0)
	_bd_t -= delta
	if _bd_t <= 0.0:
		_bd_t = 0.5
		PropPass.tint(clock.minute, clock.heavy)
	if prof_on: _t0 = _pt("prop_tint", _t0)
	if automation == "--tour2" and _t2_seg in [2, 3, 4]:
		for b in beats.ghost_buses + [world.refs["bus"]]:
			if (b as Node3D).global_position.distance_to(player.global_position) < 40.0:
				b.visible = false   # keep buses from blocking the chase camera
	_animate_world(delta)
	if prof_on: _t0 = _pt("animate_world", _t0)
	hud_trick.text = player.trick_text if player.trick_timer > 0.0 else ""
	var _m1_cue := ("  ·  " + living_routine.hud_summary(player.board_state == "ride", player.get_truck_preset(), player.get_trick_mold_preset())) if living_routine != null else ""
	hud_where.text = district_at(player.global_position) + ("  ·  on the board" if player.board_state == "ride" else "") + _m1_cue

	HudClean.tick(self, delta)     # looks pass: debug text behind F1, labels only when looked at
	if skate_hud != null:
		skate_hud.tick(delta)
	var tc: Array = town.refs.get("tide_clock", [])
	for l in tc:
		l.text = clock.clock_text()
	route_overlay.visible = route.view_on
	(route_overlay.get_meta("label") as Label).visible = route.view_on
	(route_overlay.material as ShaderMaterial).set_shader_parameter("t", Time.get_ticks_msec() / 1000.0)
	if map_layer.visible:
		map_dot.position = _map_point(player.global_position) - Vector2(6, 6)
	amb.set_daylight(clock.daylight())
	amb.set_music(clock.minute, absf(player.global_position.x) < 45.0 and absf(player.global_position.z) < 26.0, clock.heavy, delta)   # v6: Cafe Row block theme
	if _talk_timer > 0.0:
		_talk_timer -= delta
		if _talk_timer <= 0.0:
			hud_talk.text = ""
	_toast_tick(delta)
	if terminal.is_open or (arcade_host != null and arcade_host.is_open) or (gadgets != null and gadgets.is_open) or automation in ["--tour", "--tour2", "--tour4"]:
		hud_hint.text = ""
		return
	if prof_on: _t0 = _pt("hud_map_music", _t0)
	_update_focus()
	if InputConfig.last_device == "pad":
		hud_hint.text = InputConfig.prompt(hud_hint.text)    # [E] -> [X] etc. (keyboard text unchanged)
	if prof_on: _t0 = _pt("focus", _t0)
	if Input.is_action_just_pressed("save"):
		save_game()
	if Input.is_action_just_pressed("load"):
		load_game()
	# Dec 9 controls: F8 wiped the save on one press; now it has to be held 1.5 s
	if Input.is_action_pressed("new_game"):
		if _new_game_t == 0.0:
			toast("Hold F8 to start a new game (this deletes the save)")
		_new_game_t += delta
		if _new_game_t >= NEW_GAME_HOLD_S:
			_new_game_t = 0.0
			GameState.delete_save()
			get_tree().change_scene_to_file("res://scenes/intro.tscn")
			return
	else:
		_new_game_t = 0.0
	if Input.is_action_just_pressed("help"):
		HudClean.toggle_debug(self)     # looks pass: F1 = help + debug lines
	if Input.is_action_just_pressed("route_view"):
		route.set_view(not route.view_on)
	if Input.is_action_just_pressed("quality"):
		toast("Graphics: %s (F2 to change)" % clock.cycle_quality())
	if Input.is_action_just_pressed("map") and interiors.current != "skatepark":
		map_layer.visible = not map_layer.visible
	if beats.busy():
		return
	if Input.is_action_just_pressed("interact"):
		_interact()
	if Input.is_action_just_pressed("punch"):
		player.model.punch(1.0)
	# Dec 10 pacing P1-6: [T] snaps to the next event minus 15 min; before a class the day still needs a tap
	# only warns and holding [T] for SkipClock.HOLD_S (sim time) skips it on purpose
	if Input.is_action_just_pressed("skip_hour"):
		_skip_armed = bool(SkipClock.press(self)["armed"])
		_skip_hold_t = 0.0
	elif _skip_armed and Input.is_action_pressed("skip_hour"):
		_skip_hold_t += delta
		if _skip_hold_t >= SkipClock.HOLD_S:
			_skip_armed = false
			SkipClock.force(self)
	else:
		_skip_armed = false
	if Input.is_action_just_pressed("faster"):
		clock.min_per_sec = minf(clock.min_per_sec * 2.0, 64.0)
	if Input.is_action_just_pressed("slower"):
		clock.min_per_sec = maxf(clock.min_per_sec / 2.0, 0.5)

## Phase 1: needs decay on the game clock (needs.gd), heavy legs, one nudge per low need per day.
func _needs_tick() -> void:
	var fresh: Array = Needs.tick(state, clock)
	if not fresh.is_empty():
		_notice_chime.play()
	for k in fresh:
		toast(str(Needs.LOW_TIP[k]))
	player.sprint_mul = Needs.sprint_mul(state)

func _animate_world(delta: float) -> void:
	for d in world.spinners:
		d.rotation.z += delta * float(d.get_meta("speed"))
	var night := 1.0 - clock.daylight()
	for b in world.blinkers:
		var on := fmod(Time.get_ticks_msec() / 1000.0, 3.7) > 0.25
		b.emission_energy_multiplier = (2.5 + 2.0 * night) if on else 0.2
	for l in world.interior_lights:
		l.light_energy = 0.35 + 0.9 * night
	var tv: Node3D = world.refs["tv_screen"]
	var tm: StandardMaterial3D = (tv.get_child(0) as MeshInstance3D).material_override
	tm.emission = Color.from_hsv(fmod(Time.get_ticks_msec() / 4000.0, 1.0), 0.5, 1.0)
	var sig: Node3D = world.refs["walk_signal"]
	var sm: StandardMaterial3D = (sig.get_child(0) as MeshInstance3D).material_override
	var walk := fmod(clock.minute, 4.0) < 2.0
	sm.albedo_color = WorldBuilder.NEON_LIME if walk else Color(1.0, 0.35, 0.2)
	sm.emission = sm.albedo_color

func _unhandled_input(event: InputEvent) -> void:
	if terminal.is_open:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and not TouchControls.is_active():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED   # (never with touch controls: a captured pointer breaks mobile browsers)
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

## Dec 10: Build Mode keys stay off while something else owns the keyboard (the bridge adapter still works).
func _build_input_owner() -> void:
	if player_build == null:
		return
	var owned: bool = terminal.is_open or photo.active or cutscenes.playing or day_summary.is_open or beats.menu.is_open \
		or wheel.is_open or inspect.active != "" or (arcade_host != null and arcade_host.is_open) or (gadgets != null and gadgets.is_open) or (dive != null and dive.active != "")
	player_build.input_enabled = not owned
	if owned and player_build.active:
		player_build.set_active(false)

var _focus_prev := ""   # last person focus (stickiness)

func _update_focus() -> void:
	_focus = ""
	if _hint_override != "":
		hud_hint.text = _hint_override
		return
	if beats.busy():
		hud_hint.text = ""
		return
	var p := player.global_position
	if player.seated:
		var lf: Array = free_loop.seated_focus() if free_loop else []
		if not lf.is_empty():
			_focus = "beat:" + str(lf[0])
			hud_hint.text = lf[1]
			return
		hud_hint.text = "[E] get up"
		_focus = "couch"
		return
	var f := beats.focus()
	if not f.is_empty():
		_focus = "beat:" + f[0]
		hud_hint.text = f[1]
		return
	if p.distance_to(world.refs["pc"]) < 1.6:
		_focus = "pc"
		hud_hint.text = "[E] use your PC (CampusOS)"
		return
	if p.distance_to(world.refs["couch_seat"]) < 1.6:
		_focus = "couch"
		hud_hint.text = "[E] sit on the green couch"
		return
	var ns := Needs.focus_at(p)    # Phase 1: noodle bar / arcade / bakery / snack machine / ice cream (1.1 m)
	if not ns.is_empty() and interiors.replaces_station(str(ns[0]).substr(5)):   # Dec 22: a door opened there
		ns = []
	if not ns.is_empty():
		_focus = ns[0]
		hud_hint.text = ns[1]
		return
	# Dec 9 (controls): one prompt, for the person Jules is actually facing. score = distance + 1.5 x (1 - facing dot),
	# people within 2.0 m; the current focus is kept unless another beats it by 0.3 (no flicker between two).
	var pf: Vector3 = player.facing()
	var best_id := ""
	var best_name := ""
	var best_s := 1e9
	var keep_s := 1e9
	for grp in [["npc:", npcs], ["town:", town_npcs]]:
		for n in grp[1]:
			if not n.visible:
				continue
			var dn: float = p.distance_to(n.global_position)
			if dn >= 2.0:
				continue
			var to_n: Vector3 = n.global_position - p
			to_n.y = 0.0
			var fd: float = pf.dot(to_n.normalized()) if to_n.length() > 0.05 else 1.0
			var sc: float = dn + 1.5 * (1.0 - fd)
			var fid: String = str(grp[0]) + str(n.npc_name)
			if fid == _focus_prev:
				keep_s = sc
			if sc < best_s:
				best_s = sc
				best_id = fid
				best_name = n.npc_name
	if best_id != "":
		if keep_s < 1e8 and best_id != _focus_prev and best_s > keep_s - 0.3:
			best_id = _focus_prev
			best_name = _focus_prev.substr(_focus_prev.find(":") + 1)
		_focus = best_id
		_focus_prev = best_id
		hud_hint.text = "[E] talk to %s" % best_name
		return
	_focus_prev = ""
	var o := extras.focus(p)
	if not o.is_empty():
		_focus = "open:" + str(o["id"])
		hud_hint.text = o["hint"]
		return
	if player.board_state == "ground" and player.loose_board and p.distance_to(player.loose_board.global_position) < 2.2:
		_focus = "board"
		hud_hint.text = "[E] pick up your board"
		return
	hud_hint.text = ""

func _interact() -> void:
	if _focus.begins_with("beat:"):
		beats.interact(_focus.substr(5))
	elif _focus == "pc":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		player.frozen = true
		terminal.open()
		Needs.toast_delta(self, Needs.use_object(state, "pc", Needs.abs_min(clock)))   # Phase 1: Fun +8, Energy -3 (30 min cooldown)
	elif _focus == "couch":
		if player.seated:
			player.stand_up(world.refs["couch_seat"] + Vector3(0, 0.1, 0))
		else:
			player.sit_at(world.refs["couch_sit_pos"], PI)
			say("JULES", "This couch is hideous. It's perfect.")
			Needs.toast_delta(self, Needs.use_object(state, "couch", Needs.abs_min(clock)))   # Phase 1: Energy +5, Fun +3
	elif _focus.begins_with("need:"):
		var used := Needs.use_station(self, _focus.substr(5))
		# Dec 9 arcade: a human at the Cafe Row machine also gets to play the cabinet (the flat payout above is
		# unchanged). Scripted runs and the agent bridge keep the instant payout; agents use arcade_start instead.
		if _focus == "need:arcade" and bool(used.get("ok", false)) and not automation_on() and not agent_bridge_on():
			var ap := int(ArcadeHost.save_block(state)["plays"])
			arcade().open_modal(ArcadeHost.DEFAULT_CABINET, int(Needs.abs_min(clock)) * 7 + ap)
	elif _focus.begins_with("town:"):
		for w in town_npcs:
			if w.npc_name == _focus.substr(5):
				w.say_anim(2.5)
				MacroSkills.record(state, "meet", clock.day, NpcMemory.id_of(w.npc_name))
				if w.has_meta("agentic_id"):   # Dec 9: kit-built cast speak from their JSON pools + voice hook
					say(w.npc_name, AgenticCast.talk_line(self, w))
					Needs.social_from_talk(state, NpcMemory.met(state, w.npc_name))   # Phase 1
					return
				# Phase 1: they remember earlier talks / tagged beats (a short lead-in; the line itself is unchanged)
				say(w.npc_name, NpcMemory.recall(state, w.npc_name) + w.current_line(clock.minute))
				Meters.saw(state, w.npc_name.split(" (")[0], "%s. \"%s\"" % [district_at(w.global_position).split(" (")[0], w.current_line(clock.minute).split(". ")[0].left(60)])
	elif _focus.begins_with("open:"):
		for o in extras.openables:
			if o["id"] == _focus.substr(5):
				toast(extras.use(o))
	elif _focus == "board":
		pass   # the player script picks it up on the same key press
	elif _focus.begins_with("npc:"):
		var n := npc(_focus.substr(4))
		if n == null:
			return
		if n.npc_name == "Mara" and state.withdrawn("Mara", beats.abs_min()):
			say("MARA", "I'm working. Just... not for you today.")
			return
		var line := n.current_line(clock.minute)
		if n.npc_name == "Mara" and state.tier("Mara") != "Scripted":
			line = "Jules! " + line
		if n.npc_name.begins_with("Theo") and state.flags["couch_choice"] == "wrestle":
			line = "You and that couch. Respect. " + line
		var base := line
		if not line.begins_with("Jules!"):     # Phase 1: memory lead-in (Mara's Familiar "Jules!" already says it)
			line = NpcMemory.recall(state, n.npc_name) + line
		if n.arrived():
			state.qualify(n.npc_name, "talk", beats.shift_key(n.npc_name))
		n.say_anim(2.5)
		say(n.npc_name, line)
		Meters.saw(state, n.npc_name.split(" (")[0], "%s. \"%s\"" % [district_at(n.global_position).split(" (")[0], base.split(". ")[0].left(60)])

# ---------- automation: smoke test, screenshots, tour ----------
const SHOT_SOLUTION := """def analyze(rows):
    last = [r for r in rows if r["route"] == "LAST"]
    dean = sum(int(r["boardings"]) for r in last) / len(last)
    faulty = [r for r in last if r["sensor_ok"] == "0"]
    totals, counts = {}, {}
    for r in last:
        n = int(r["boardings"])
        if r["sensor_ok"] == "0" and r["manual_count"] != "":
            n = int(r["manual_count"])
        totals[r["stop"]] = totals.get(r["stop"], 0) + n
        counts[r["stop"]] = counts.get(r["stop"], 0) + 1
    avg = {s: round(totals[s] / counts[s], 2) for s in totals}
    return {"dean_avg": round(dean, 2), "faulty_rows": len(faulty),
            "corrected_avg_by_stop": avg, "busiest_stop": max(avg, key=avg.get)}
"""

func _check(errors: Array, cond: bool, what: String) -> void:
	if not cond:
		errors.append(what)

func _smoke() -> void:
	for i in 20:
		await get_tree().process_frame
	var e: Array[String] = []
	_check(e, npcs.size() >= 4, "npcs")
	for n in npcs:
		for s in n.schedule:
			_check(e, world.spots.has(s[1]), "bad spot " + str(s[1]))
	# no-stalking guardrail: schedules only name spots, never the player
	for n in npcs:
		for s in n.schedule:
			_check(e, not "player" in str(s[1]) and not "jules" in str(s[1]).to_lower(), "schedule targets player")
	# Moving Day override: Day 1 evening Mara is on the landing; Day 2 she's at the cafe
	var mara := npc("Mara")
	mara.day = 1
	_check(e, mara.target_spot(19 * 60) == "landing" and mara.target_spot(22 * 60 + 10) == "cafe_counter", "moving day override")
	mara.day = 2
	_check(e, mara.target_spot(19 * 60) == "cafe_counter", "override is day 1 only")
	mara.day = clock.day
	# couch choice -> lasting effect
	beats.start_couch_choice()
	beats.menu.pick(1)
	_check(e, state.flags["couch_choice"] == "sit" and state.flags["latte_bet"] == "jules_owes", "couch sit")
	_check(e, world.refs["landing_couch"].visible and not world.refs["couch"].visible, "couch placement")
	beats.mode = ""
	player.stand_up(Vector3(2, 0.1, -1.5))
	for n in npcs:
		n.release()
	# bus timetable: last bus dwells 23:42-23:45 and is gone after
	_check(e, beats.dwelling_run(23 * 60 + 43) == Beats.LAST_BUS, "last bus dwell")
	_check(e, beats.dwelling_run(23 * 60 + 46) == -1 and beats.last_bus_gone(23 * 60 + 50), "last bus gone")
	_check(e, beats.bus_position(23 * 60 + 58).distance_to(world.refs["bus_stop"]) > 30.0 and beats.dwelling_run(23 * 60 + 58) == -1, "no bus at Cafe Row after the last run")
	_check(e, beats.bus_position(5 * 60).y < -10.0, "no buses before the first run")
	# fixed-clock workshop
	clock.minute = 10 * 60 + 20
	_check(e, beats.workshop_start() == "" and clock.paused, "workshop start")
	clock.advance(0.0)
	var fb := beats.workshop_done("The clipboard count shows closers at Cafe Row ride; the sensor is broken.")
	_check(e, absf(clock.minute - 660.0) < 0.01 and not clock.paused and "strong" in fb, "workshop fixed clock")
	_check(e, beats.workshop_start() != "", "one workshop per day")
	# Mara tiers + one qualifying visit per shift
	var st := GameState.new()
	st.qualify("Mara", "order", "1:a")
	st.qualify("Mara", "order", "1:a")
	_check(e, st.r("Mara")["visits"] == 1, "one visit per shift")
	st.qualify("Mara", "talk", "1:b")
	st.qualify("Mara", "lunch", "2:a")
	_check(e, st.tier("Mara") == "Familiar", "familiar tier")
	# railing: pile-on makes Mara withdraw for a day
	clock.minute = 18 * 60
	_check(e, beats.railing_window(), "railing window")
	beats._resolve_railing(2)
	_check(e, state.withdrawn("Mara", beats.abs_min() + 60.0) and not state.withdrawn("Mara", beats.abs_min() + 1500.0), "boundary")
	# v6 gesture wheel: a liked gesture gets a reaction + one rapport visit; the pose runs
	var dot := npc("Dot*")
	var keep_pos := player.global_position
	player.global_position = dot.global_position + Vector3(0.6, 0, 0)
	var g_res := wheel.react("Thumbs Up")
	_check(e, g_res == "liked" and state.r("Dot*")["types"].has("gesture"), "gesture wheel reaction " + str(wheel.gesture_log))
	_check(e, wheel.react("Fart") == "disliked", "gesture wheel dislike " + str(wheel.gesture_log))
	player.model.play_gesture("Dramatic Bow")
	for i in 5:
		player.model.animate(0.1, 0.0)
	_check(e, player.model.gesture_name == "Dramatic Bow" and player.model.gesture_env() > 0.5, "gesture plays")
	for i in 20:
		player.model.animate(0.1, 0.0)
	_check(e, player.model.gesture_name == "", "gesture ends")
	player.global_position = keep_pos
	# v6 hanging out: trivia + gesture judging count once per shift; "Get up" is the only way up
	beats._trivia_i = 0
	beats._trivia_choice(0)
	_check(e, beats.TRIVIA.size() >= 5 and beats.HANGOUT_OPTS.has("Get up"), "hangout menu")
	# v6 fight: at 1 heart Tanner* can yield (honorable punch-up + Mara +1)
	beats._start_fight()
	beats.senior_hp = 1
	beats._fight_yield()
	_check(e, beats._yielded and state.flags.get("railing_yield", false), "fight yield")
	beats.mode = ""
	beats._senior_down = 0.0
	# save / load round trip
	state.flags["athletic"] = 7
	var saved := state.save(clock, Vector3(1, 2, 3), 0.5)
	var st2 := GameState.new()
	var d := st2.load_save()
	_check(e, saved and st2.flags["athletic"] == 7 and st2.flags["railing"] == "pile_on" and int(d["day"]) == clock.day, "save/load")
	GameState.delete_save()
	await _smoke_v7(e)
	await _smoke_v8(e)
	await _smoke_v9(e)
	await _smoke_v10(e)
	await _smoke_move(e)
	await _smoke_cutscene(e)
	await _smoke_town(e)
	await _smoke_board(e)
	Phase1Smoke.run(self, e)     # Phase 1: needs + per-NPC memory
	await ArcadeSmoke.run(self, e)   # Dec 9: Cafe Row arcade modal (Parry Pulse)
	print("SMOKE ", "OK" if e.is_empty() else "FAIL " + str(e), " npcs=", npcs.size(), " spots=", world.spots.size(),
		" town_npcs=", town_npcs.size(), " town_spots=", town.spots.size(), " route_edges=", route.edges.size(), " bus_loop_m=", int(beats.loop.length))
	get_tree().quit(0 if e.is_empty() else 1)

func _smoke_town(e: Array[String]) -> void:
	_check(e, town.chunks.size() == 5, "town chunks")
	_check(e, TownData.BUILDINGS.size() >= 50, "town buildings")
	_check(e, absf(TownData.ground_y(60, -200) - 6.0) < 0.01 and TownData.ground_y(150, -130) > 2.0, "College Hill height + ramp")
	_check(e, route.edges.size() > 80, "route edges")
	var path := town.route_between(town.spots["plaza_bench"]["pos"], town.spots["pier_end"]["pos"])
	_check(e, path.size() > 3, "sidewalk graph route plaza -> pier")
	_check(e, town.route_between(town.spots["quad_bench"]["pos"], town.spots["yard_dock"]["pos"]).size() > 3, "graph route campus -> yards")
	for w in town_npcs:
		for s in w.schedule:
			_check(e, all_spots.has(s[1]), "town spot " + str(s[1]))
			_check(e, not "player" in str(s[1]) and not "jules" in str(s[1]).to_lower(), "town schedule targets player")
	_check(e, town_npcs.size() >= 10, "town npcs")
	# the loop bus: every run stops at Cafe Row at its minute; the last one leaves 23:45 and is gone
	var L := beats.loop
	_check(e, L.length > 1000.0 and L.stops.size() == 6, "bus loop + stops")
	for r in beats.bus_runs:
		_check(e, L.trip_s(r, r + 1.0, Beats.DWELL) == 0.0 and beats.bus_position(r + 1.0).distance_to(Vector3(-13, 0, 2.6)) < 1.0, "bus at Cafe Row for run %d" % r)
	_check(e, beats.dwelling_run(Beats.LAST_BUS + 3) == -1, "last bus leaves 23:45")
	# v6 audio: the last bus pulls in with bus_arrive and leaves with bus_depart at 23:45 sharp
	amb.bus_log.clear()
	beats._was_dwelling = -1
	for mm in [Beats.LAST_BUS - 1.0, Beats.LAST_BUS + 0.5, Beats.LAST_BUS + 2.9, Beats.LAST_BUS + Beats.DWELL + 0.05]:
		clock.minute = mm
		beats.tick(0.0)
	_check(e, amb.bus_log == ["arrive@%d" % Beats.LAST_BUS, "depart@%d" % (Beats.LAST_BUS + Beats.DWELL)], "bus sounds at the last bus " + str(amb.bus_log))
	var visible_loop := 0
	clock.minute = 15 * 60
	beats.tick(0.0)
	for g in beats.ghost_buses:
		if g.visible:
			visible_loop += 1
	_check(e, visible_loop >= 3, "other buses out on the loop at 15:00 (%d)" % visible_loop)
	# NPCs keep their own routines town-wide (walk a few seconds, nobody comes to Jules)
	clock.minute = 9 * 60 + 55
	place_npcs()
	var before := {}
	for w in town_npcs:
		before[w.npc_name] = w.global_position
	for i in 30:
		for w in town_npcs:
			w.tick(0.1, clock.minute + 10.0)
	var moved := 0
	for w in town_npcs:
		if w.global_position.distance_to(before[w.npc_name]) > 0.5:
			moved += 1
	_check(e, moved >= 2, "town npcs walk their routines (%d moving)" % moved)
	# openables + cutaway
	_check(e, extras.openables.size() >= 5 and extras.use(extras.openables[0]).length() > 10, "openables")
	extras.tick(0.1, Vector3(0, 0.1, -9), 1.0)
	var cut_hidden := true
	for n in world.refs["cut_laundry"]:
		for ch in n.get_children():
			if ch is MeshInstance3D and ch.visible:
				cut_hidden = false
	_check(e, cut_hidden, "cutaway front wall hides indoors")
	extras.tick(0.1, Vector3(0, 0.1, 5), 0.0)

func _smoke_board(e: Array[String]) -> void:
	clock.paused = true
	clock.minute = 14 * 60
	beats.mode = ""
	player.frozen = false
	# push and coast down Front St
	player.stand_up(Vector3(80, 0.3, 4.5))
	player.model.rotation.y = PI / 2
	player.velocity = Vector3.ZERO
	await _physics(10)
	player.board_action()
	_check(e, player.board_state == "ride", "board: drop in")
	player.heading = PI / 2
	Input.action_press("move_forward")
	await _physics(80)
	Input.action_release("move_forward")
	_check(e, player.speed > 3.0 and player.global_position.x > 82.0, "board: push (speed %.1f x %.1f)" % [player.speed, player.global_position.x])
	var sp: float = player.speed
	await _physics(30)
	_check(e, player.speed > 0.5 and player.speed <= sp, "board: coast")
	# ollie
	var y0 := player.global_position.y
	Input.action_press("jump")
	await _physics(2)
	Input.action_release("jump")
	var peak := y0
	for i in 20:
		await _physics(1)
		peak = maxf(peak, player.global_position.y)
	_check(e, peak > y0 + 0.4, "board: ollie (%.2f m)" % (peak - y0))
	await _physics(40)
	# grind the plaza rail (62..78, z -10, top 0.55)
	player.stand_up(Vector3(63.0, 0.9, -10.0))
	player.heading = PI / 2
	if player.board_state != "ride":
		player.board_action()
	player.heading = PI / 2
	player.speed = 6.0
	player.velocity = Vector3(6.0, -0.5, 0.0)
	player._was_floor = false
	await _physics(6)
	_check(e, not player.grinding.is_empty(), "board: grind the highlighted rail")
	for i in 240:
		await _physics(1)
		if player.grinding.is_empty():
			break
	_check(e, player.grinding.is_empty() and player.trick_text.find("grind") >= 0, "board: grind ends + scores (%s)" % player.trick_text)
	# manual
	player.stand_up(Vector3(100, 0.1, 4.5))
	await _physics(10)
	player.heading = PI / 2
	player.speed = 5.0
	player.velocity = Vector3(5, 0, 0)
	Input.action_press("manual")
	await _physics(30)
	_check(e, player.manual, "board: manual")
	Input.action_release("manual")
	await _physics(5)
	# bail: board flies off as a physics object, Jules tumbles, then picks it up
	player.speed = 7.0
	player.bail("smoke test")
	await _physics(20)
	_check(e, player.board_state == "ground" and player.loose_board != null and player.bail_t > 0.0, "board: bail")
	await _physics(110)
	_check(e, player.bail_t <= 0.0, "board: get up after bail")
	player.pick_up_board()
	_check(e, player.board_state == "carry", "board: carry")
	player.drop_board()
	_check(e, player.board_state == "ground" and player.loose_board != null, "board: put it down")
	player.pick_up_board()
	# parkour: climb onto a plaza ledge (0.5 m) and onto the depot office roof via the route
	player.stand_up(Vector3(60, 0.1, -18.7))
	player.model.rotation.y = PI
	await _physics(5)
	var ok_climb: bool = player.try_parkour(0.0)
	await _physics(40)
	_check(e, ok_climb and player.global_position.y > 0.4, "parkour: mantle onto ledge (y %.2f)" % player.global_position.y)
	player.stand_up(Vector3(2, 0.1, -1.5))
	clock.paused = false

func _physics(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func _shot(path: String, frames := 10) -> void:
	for i in frames:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)

func _set_time(m: float) -> void:
	clock.minute = m
	clock.apply()
	for n in npcs:
		n.release()
	place_npcs()

func _cam(pos: Vector3, yaw: float, pitch: float, dist: float) -> void:
	player.stand_up(pos)
	player.yaw = yaw
	player.pitch = pitch
	player.spring.spring_length = dist

func _take_screenshots() -> void:
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-slice")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	GameState.delete_save()
	# 06 couch choice right after the intro
	beats.start_couch_choice()
	player.spring.spring_length = 5.5
	await _shot(dir.path_join("06_couch_choice.png"), 20)
	beats.menu.pick(1)
	await _shot(dir.path_join("07_sit_and_meet_neighbor.png"), 40)
	beats.mode = ""
	for n in npcs:
		n.release()
	# 08 street by day
	_set_time(12 * 60 + 20)
	_cam(Vector3(4, 0.1, 1.8), 0.25, -0.3, 14.0)
	await _shot(dir.path_join("08_cafe_row_street_day.png"))
	# 09 laundromat interior
	_set_time(10 * 60 + 40)
	_cam(Vector3(-1.0, 0.1, -9.5), -0.4, -0.35, 4.5)
	await _shot(dir.path_join("09_laundromat_interior.png"))
	# 10 apartment rooms (dollhouse view)
	_set_time(20 * 60 + 40)
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	_cam(Vector3(0, WorldBuilder.FLOOR_Y + 0.1, -7.5), 0.0, -0.95, 9.0)
	await _shot(dir.path_join("10_apartment_rooms.png"))
	# 11 cafe interior: lunch with Mara
	_set_time(12 * 60 + 5)
	for i in 5:
		await get_tree().process_frame
	beats._lunch_choice(0)
	player.yaw = 2.6
	player.pitch = -0.4
	player.spring.spring_length = 4.5
	await _shot(dir.path_join("11_cafe_lunch_with_mara.png"), 30)
	beats.mode = ""
	player.stand_up(Vector3(15, 0.1, -6))
	# 12 bag on the railing (menu)
	_set_time(18 * 60 + 30)
	_cam(Vector3(16.2, 0.1, -1.2), 0.9, -0.25, 5.0)
	await _shot(dir.path_join("12_bag_on_the_railing.png"), 20)
	beats.interact("railing")
	await _shot(dir.path_join("13_railing_choice.png"), 10)
	beats.menu.pick(0)
	player.global_position = Vector3(17.3, 0.1, -1.0)
	for i in 30:
		await get_tree().process_frame
	await _shot(dir.path_join("14_punch_up.png"), 1)
	beats.mode = ""
	# 15 last bus ride with Mara
	_set_time(23 * 60 + 43)
	_cam(Vector3(-11.5, 0.1, -0.6), 1.3, -0.2, 6.0)
	await _shot(dir.path_join("15_last_bus_boarding.png"), 15)
	beats.interact("bus")
	for i in 150:
		await get_tree().process_frame
	await _shot(dir.path_join("16_last_bus_ride_with_mara.png"), 1)
	beats._end_ride()
	# 17 missed it: it's gone
	_set_time(23 * 60 + 52)
	_cam(Vector3(-12.5, 0.1, -1.8), 0.9, -0.2, 5.5)
	beats.interact("stop")
	await _shot(dir.path_join("17_last_bus_gone.png"), 15)
	# 18 character lineup
	_set_time(15 * 60)
	var line := [npc("Mara"), npc("Dot*"), npc("Rex*"), npc("Theo* (3A)")]
	for i in line.size():
		line[i].scene_place(Vector3(-2.2 + i * 1.3, 0, -2.2), "bench", 0.0)
	_cam(Vector3(0.2, 0.1, -2.6), 0.0, -0.12, 4.6)
	player.model.rotation.y = 0.0
	await _shot(dir.path_join("18_character_lineup.png"), 15)
	# 19 workshop on the PC (fixed clock)
	_set_time(10 * 60 + 15)
	_cam(world.refs["pc"] + Vector3(0, 0.1, 0.3), 0.6, -0.6, 5.0)
	terminal.open()
	terminal.run_command("workshop")
	await _shot(dir.path_join("19_workshop_fixed_clock.png"), 20)
	terminal.close()
	GameState.delete_save()
	get_tree().quit()

# --- tour: a ~44 s walkthrough for Movie Maker ---
const TOUR := [
	# [start, end, minute_from, minute_to, cam_from, cam_to, look_from, look_to, title]
	[0.0, 6.0, 12 * 60 + 5, 12 * 60 + 12, Vector3(-22, 6, 10), Vector3(22, 4.5, 9), Vector3(-10, 1.5, -5), Vector3(14, 2, -6), "FIRST ZONE · CAFE ROW"],
	[6.0, 12.0, 10 * 60 + 30, 10 * 60 + 36, Vector3(4.5, 2.2, -5.0), Vector3(-3.5, 2.0, -5.5), Vector3(0, 1.0, -13), Vector3(-4, 1.2, -10), "Harbor Coin Laundry · Dot* on shift"],
	[12.0, 19.0, 20 * 60 + 30, 20 * 60 + 40, Vector3(6, 9.5, -1.5), Vector3(-5, 9.0, -3.0), Vector3(1, 3.5, -10), Vector3(-2, 3.5, -10), "Jules's apartment · bedroom + PC · bath · kitchen · living room"],
	[19.0, 26.0, 12 * 60 + 8, 12 * 60 + 14, Vector3(18.8, 2.3, -4.8), Vector3(12.0, 2.3, -4.8), Vector3(15, 1.0, -10), Vector3(12.5, 0.9, -7), "Cafe Row Coffee · lunch with Mara (fixed clock: workshop ends 11:00 sharp)"],
	[26.0, 32.0, 18 * 60 + 30, 18 * 60 + 36, Vector3(22, 2.0, 2.5), Vector3(20, 1.8, 0.8), Vector3(18.4, 1.0, -3), Vector3(18.2, 1.0, -3), "Cafe steps · the bag on the railing"],
	[32.0, 44.0, 23 * 60 + 39, 23 * 60 + 47, Vector3(-5.5, 2.0, -2.8), Vector3(-6.5, 3.5, -3.6), Vector3(-13, 1.5, 0), Vector3(-12, 1.5, 1.5), "Cafe Row stop · LAST BUS 23:45 — miss it and it's gone"],
]
var _tour_seg := -1
var tour_title: Label

func _tour_start() -> void:
	GameState.delete_save()
	hud_help.visible = false
	clock.paused = true
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	tour_cam = Camera3D.new()
	tour_cam.fov = 60.0
	add_child(tour_cam)
	tour_cam.current = true
	player.set_physics_process(false)
	tour_title = _bottom(hud_clock.get_parent(), -190, 30, Color(1.0, 0.35, 0.8))
	fade.color.a = 1.0

func _tour_tick(delta: float) -> void:
	_tour_t += delta
	var seg := -1
	for i in TOUR.size():
		if _tour_t >= TOUR[i][0] and _tour_t < TOUR[i][1]:
			seg = i
	if seg == -1:
		get_tree().quit()
		return
	var s: Array = TOUR[seg]
	var u := clampf((_tour_t - s[0]) / (s[1] - s[0]), 0.0, 1.0)
	var su := u * u * (3.0 - 2.0 * u)
	clock.minute = lerpf(s[2], s[3], u)
	clock.apply()
	if seg != _tour_seg:
		_tour_seg = seg
		place_npcs()
		tour_title.text = s[8]
		if seg == 1:
			player.global_position = Vector3(-2.0, 0, -6.5)
		elif seg == 2:
			player.global_position = world.refs["pc"]
		elif seg == 3:
			player.global_position = Vector3(14.0, 0, -7.6)
		elif seg == 4:
			player.global_position = Vector3(15.0, 0, -1.2)
		elif seg == 5:
			player.global_position = Vector3(-10.0, 0, -1.6)
	if seg == 0:
		player.global_position = Vector3(lerpf(-8, 10, u), 0, -1.6)
		player.model.rotation.y = PI / 2
		player.model.animate(delta, 3.6)
	else:
		player.model.animate(delta, 0.0)
	if seg == 4 and fmod(_tour_t, 3.0) < delta:
		say("TANNER* (senior)" if int(_tour_t / 3.0) % 2 == 0 else "PIP* (first-year)", "Jump for it, freshman!" if int(_tour_t / 3.0) % 2 == 0 else "C'mon, my laptop's in there...")
	if seg == 3 and absf(_tour_t - 20.0) < delta:
		say("MARA", "Workshop out at eleven sharp, right? See — fixed clock. You still made lunch.")
	if seg == 5 and absf(_tour_t - 40.5) < delta:
		say("TIMETABLE", "The last bus left at 23:45. It's gone. Next bus 06:10.")
	tour_cam.global_position = s[4].lerp(s[5], su)
	tour_cam.look_at(s[6].lerp(s[7], su), Vector3.UP)
	var edge := minf(_tour_t - s[0], s[1] - _tour_t)
	fade.color.a = clampf(1.0 - edge / 0.45, 0.0, 1.0) if seg != 0 or _tour_t > 0.5 else 1.0 - _tour_t / 0.5

# ---------- open-world screenshots (20+) ----------
var shot_cam: Camera3D

func _aerial(pos: Vector3, look: Vector3, fov := 55.0) -> void:
	if shot_cam == null:
		shot_cam = Camera3D.new()
		add_child(shot_cam)
	shot_cam.fov = fov
	shot_cam.global_position = pos
	shot_cam.look_at(look, Vector3.UP)
	shot_cam.current = true
	clock.env.fog_depth_begin = 380.0   # aerials see the whole town; fog is for street level
	clock.env.fog_depth_end = 1500.0
	town.update_chunks(pos)

func _player_cam() -> void:
	if shot_cam:
		shot_cam.current = false
	clock.env.fog_depth_begin = 140.0
	clock.env.fog_depth_end = 380.0
	player.camera.current = true

## Freeze Jules in a pose and aim his own camera (no physics).
func _pose(pos: Vector3, yaw: float, pitch: float, dist: float, board := "", heading := 0.0) -> void:
	_player_cam()
	player.set_physics_process(false)
	player.trick_timer = 0.0
	hud_talk.text = ""
	clear_toasts()
	player.stand_up(pos)
	player.yaw = yaw
	player.pitch = pitch
	player.spring.spring_length = dist
	player.cam_pivot.global_position = pos + Vector3(0, 1.4, 0)
	player.cam_pivot.rotation = Vector3(pitch, yaw, 0)
	player.heading = heading
	if board == "ride":
		player._attach_board("ride")
		player.board.rotation = Vector3(0, heading, 0)
		player.model.rotation.y = heading + PI / 2
		player.model.position.y = 0.12
		for i in 12:
			player.model.skate_pose(0.1, 0.35, 0.2, 0.0)
	else:
		if player.board_state == "ride":
			player._attach_board("carry")
		player.model.clear_skate_pose()
		player.model.position.y = 0.0
		player.model.rotation = Vector3(0, heading, 0)
	town.update_chunks(pos)

func _take_screenshots_town() -> void:
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-town")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	GameState.delete_save()
	hud_help.visible = false
	beats.mode = ""
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	# 20 the town map overlay
	_set_time(13 * 60)
	_pose(Vector3(2, 0.1, -1.5), 0.0, -0.3, 5.5)
	map_layer.visible = true
	map_dot.position = _map_point(player.global_position) - Vector2(6, 6)
	await _shot(dir.path_join("20_town_map_overlay.png"), 8)
	map_layer.visible = false
	# 21 aerial: the whole town at noon
	_set_time(12 * 60)
	_aerial(Vector3(-60, 240, 260), Vector3(-80, 0, -90), 60.0)
	await _shot(dir.path_join("21_harbor_end_aerial_noon.png"), 12)
	# 22 Cafe Row street with the new lighting
	_set_time(12 * 60 + 20)
	_pose(Vector3(4, 0.1, 1.8), 0.25, -0.3, 14.0)
	await _shot(dir.path_join("22_cafe_row_new_lighting.png"))
	# 23 laundromat: cutaway front wall while Jules is inside
	_set_time(10 * 60 + 40)
	_pose(Vector3(0.5, 0.05, -8.0), 0.0, -0.32, 6.5, "", PI)
	extras.tick(0.1, player.global_position, 0.0)
	await _shot(dir.path_join("23_laundromat_cutaway_wall.png"))
	# 24 the fridge, open
	_set_time(20 * 60)
	_pose(Vector3(5.2, WorldBuilder.FLOOR_Y + 0.05, -12.3), 0.5, -0.35, 3.6, "", PI)
	toast(extras.use(extras.openables[0]))
	for i in 20:
		extras.tick(0.05, player.global_position, 1.0)
	await _shot(dir.path_join("24_open_the_fridge.png"))
	# 25 SNAX machine + washers
	_set_time(15 * 60)
	_pose(Vector3(4.6, 0.05, -11.6), 0.9, -0.25, 3.8, "", PI * 0.9)
	toast(extras.use(extras.openables[3]))
	for i in 20:
		extras.tick(0.05, player.global_position, 0.0)
	await _shot(dir.path_join("25_snax_machine.png"))
	# 26 night: warm light spills onto the sidewalk
	_set_time(22 * 60 + 40)
	_pose(Vector3(8, 0.1, 3.5), 0.35, -0.22, 13.0, "", 0.0)
	extras.tick(0.1, player.global_position, 1.0)
	await _shot(dir.path_join("26_night_light_spill.png"))
	# 27 low street camera at golden hour
	_set_time(19 * 60 + 50)
	_pose(Vector3(12, 0.1, -1.6), -1.2, -0.08, 2.4, "", PI / 2)
	player.camera.fov = 74.0
	player.cam_pivot.global_position = player.global_position + Vector3(0, 0.85, 0)
	await _shot(dir.path_join("27_low_street_camera.png"))
	player.camera.fov = 62.0
	# 28 HarborNet route view on Cafe Row
	_set_time(17 * 60)
	route.set_view(true)
	_pose(Vector3(12, 0.1, 3.0), 0.55, -0.4, 16.0)
	await _shot(dir.path_join("28_harbornet_route_view.png"), 12)
	route.set_view(false)
	# 29 Old Mill Square: Kip skating the plaza, townsfolk on their own day
	_set_time(10 * 60 + 40)
	_pose(Vector3(72, 0.06, -12), 0.3, -0.38, 15.0, "", PI)
	await _shot(dir.path_join("29_old_mill_square_plaza.png"), 15)
	# 30 skate: push down Front St
	_set_time(16 * 60 + 12)
	_pose(Vector3(110, 0.05, 4.5), -PI / 2 + 0.35 + PI, -0.18, 4.2, "ride", PI / 2)
	for i in 12:
		player.model.skate_pose(0.1, 0.3, 0.0, 0.25)
	await _shot(dir.path_join("30_skate_push_front_st.png"))
	# 31 ollie over the plaza
	_pose(Vector3(80, 0.95, -20), 0.15, -0.12, 4.5, "ride", PI / 2)
	for i in 12:
		player.model.skate_pose(0.1, 0.7, 0.0, 0.0)
	player.board.rotation = Vector3(0, PI / 2, -0.35)
	await _shot(dir.path_join("31_ollie_mill_square.png"))
	# 32 grind the plaza rail (sparks)
	_pose(Vector3(70, 0.57, -10), 2.3, -0.2, 4.0, "ride", PI / 2)
	for i in 12:
		player.model.skate_pose(0.1, 0.45, 0.3, 0.0)
	player.sparks.emitting = true
	await _shot(dir.path_join("32_grind_plaza_rail.png"), 25)
	player.sparks.emitting = false
	# 33 manual on the pad
	_pose(Vector3(70, 0.3, -30), 1.0, -0.2, 4.0, "ride", PI / 2)
	player.board.rotation = Vector3(-0.28, PI / 2, 0)
	await _shot(dir.path_join("33_manual_pad.png"))
	# 34 bail: the board goes flying (real physics), Jules tumbles
	_pose(Vector3(60, 0.1, 4.5), PI * 1.5 + 0.6, -0.25, 6.0, "ride", PI / 2)
	player.set_physics_process(true)
	player.speed = 8.0
	player.bail("caught the curb")
	for i in 14:
		await get_tree().physics_frame
	await _shot(dir.path_join("34_bail_board_flies.png"), 2)
	for i in 120:
		await get_tree().physics_frame
	player.pick_up_board()
	# 35 carry the board, walking by the bakery
	_pose(Vector3(62, 0.1, 9.5), PI + 0.4, -0.25, 4.5, "", PI / 2)
	for i in 6:
		player.model.animate(0.1, 3.0)
	await _shot(dir.path_join("35_carry_the_board.png"))
	# 36 a loop bus climbing College Ave to Harbor State
	_set_time(14 * 60 + 54)
	beats.tick(0.0)
	_aerial(Vector3(178, 16, -96), Vector3(147, 4, -138), 60.0)
	await _shot(dir.path_join("36_bus_climbs_to_college_hill.png"), 12)
	# 37 Hill Stairs from the top: rails down to downtown
	_set_time(18 * 60 + 30)
	_pose(Vector3(60, 6.05, -153), PI, -0.42, 6.5, "ride", 0.0)
	await _shot(dir.path_join("37_hill_stairs_rails.png"))
	# 38 College Hill campus
	_set_time(13 * 60 + 10)
	_aerial(Vector3(120, 34, -132), Vector3(40, 8, -215), 62.0)
	await _shot(dir.path_join("38_harbor_state_college_hill.png"), 12)
	# 39 Larkspur Heights terraces
	_set_time(16 * 60)
	_aerial(Vector3(-60, 26, -40), Vector3(-140, 3, -140), 62.0)
	await _shot(dir.path_join("39_larkspur_heights.png"), 12)
	# 40 Cedar Spur Yards + KettleCloud DC-1
	_set_time(11 * 60)
	_aerial(Vector3(-240, 22, -30), Vector3(-305, 4, -90), 62.0)
	await _shot(dir.path_join("40_cedar_spur_yards_dc1.png"), 12)
	# 41 Ferry Landing at sunset: boardwalk, pier, Tide Clock, ferry
	_set_time(20 * 60 + 40)
	_aerial(Vector3(-95, 12, 60), Vector3(-150, 6, 140), 62.0)
	await _shot(dir.path_join("41_ferry_landing_sunset.png"), 12)
	# 42 waterfront at night
	_set_time(22 * 60 + 30)
	_pose(Vector3(-120, 0.45, 67), PI * 0.85, -0.2, 9.0)
	await _shot(dir.path_join("42_boardwalk_night.png"), 12)
	# 43 the depot: a bus pulls out for its Cafe Row run
	_set_time(17 * 60 + 40 - 7.5)
	beats.tick(0.0)
	_aerial(Vector3(-34, 14, 46), Vector3(-62, 2, 18), 62.0)
	await _shot(dir.path_join("43_bus_depot.png"), 12)
	# 44 riding the loop bus through downtown
	_set_time(15 * 60 + 41)
	beats._start_ride(15 * 60 + 40)
	clock.minute = 15 * 60 + 43 + 15.0
	beats.tick(0.0)
	await _shot(dir.path_join("44_riding_the_loop_bus.png"), 12)
	beats._end_ride()
	# 45 parkour: on the cafe roof after climbing the dumpster route
	_set_time(18 * 60 + 10)
	route.set_view(true)
	_pose(Vector3(18.5, 3.95, -6.5), -0.6, -0.3, 6.0, "", PI / 2)
	await _shot(dir.path_join("45_rooftop_route_cafe.png"), 10)
	route.set_view(false)
	# 46 the whole town at night
	_set_time(23 * 60 + 20)
	_aerial(Vector3(60, 180, 200), Vector3(-80, 0, -90), 60.0)
	await _shot(dir.path_join("46_harbor_end_night_aerial.png"), 12)
	GameState.delete_save()
	get_tree().quit()

# --- tour2: ~60 s open-world tour for Movie Maker (map, skating, day into night) ---
## Skate paths: [x, y, z, kind] where kind is the move used to reach that point:
## 0 roll, 1 grind (sparks, board sideways), 2 hop (small ollie arc).
const SKATE_DOWNTOWN := [
	[16, 0, 6.5, 0], [50, 0, 6.5, 0], [56, 0, 0.5, 0], [58, 0, -8, 0], [61.5, 0.57, -10, 2],
	[78, 0.57, -10, 1], [82, 0, -12, 2], [86, 0, -18, 0], [86, 0, -26, 0], [86, 0.6, -29.5, 2],
	[86, 0.6, -36.5, 1], [86.5, 0, -40, 2], [88, 0, -48, 0]]
const SKATE_HILL := [
	[60, 6, -186, 0], [56, 6, -168, 0], [52.5, 6, -156, 0], [52.5, 6.9, -150.5, 2],
	[52.5, 0.9, -130, 1], [52.5, 0, -125, 2], [53, 0, -110, 0], [56, 0, -96, 0]]
const SKATE_SHORE := [
	[-62, 0.4, 70, 0], [-96, 0.4, 72, 0], [-102, 1.0, 77.6, 2], [-130, 1.0, 77.6, 1],
	[-136, 0.4, 72, 2], [-150, 0.6, 84, 0], [-150, 0.6, 118, 0]]
const TOUR2 := [
	# [start, end, minute_from, minute_to, kind, title, data]
	[0.0, 8.0, 11 * 60, 11 * 60 + 25, "orbit", "HARBOR END · an original small town around Harbor State (art pass v4)", [Vector3(-60, 0, -110), 340.0, 190.0, 0.9, 1.9]],
	[8.0, 14.0, 12 * 60, 12 * 60 + 15, "fly", "Cafe Row is one block of the town now · one bus loop links every district", [Vector3(-40, 130, 190), Vector3(14, 9, 24), Vector3(-80, 0, -70), Vector3(2, 2, -6)]],
	[14.0, 28.0, 15 * 60 + 40, 16 * 60 + 30, "skate", "Skateboarding · push, coast, ollie, grind the glowing rails · Mill Square", SKATE_DOWNTOWN],
	[28.0, 37.0, 19 * 60 + 25, 19 * 60 + 55, "skate", "College Hill · down the Hill Stairs handrail at sunset", SKATE_HILL],
	[37.0, 46.0, 21 * 60 + 45, 22 * 60 + 25, "skate", "Ferry Landing · seawall rail · the pier at night (HarborNet route view)", SKATE_SHORE],
	[46.0, 53.0, 23 * 60 + 35, 23 * 60 + 41, "bus", "The loop keeps the rule · the last bus reaches Cafe Row for 23:45", []],
	[53.0, 60.0, 23 * 60 + 43, 23 * 60 + 47.5, "fly", "Cafe Row stop · LAST BUS 23:45 · miss it and it's gone", [Vector3(-5.5, 2.2, -2.8), Vector3(-4, 7.5, 6), Vector3(-13, 1.5, 0), Vector3(-22, 2, 3)]],
]
var _t2_seg := -1
var _t4_cast: Array = []

func _tour2_start() -> void:
	_tour_start()
	tour_title.offset_top -= 70.0
	tour_title.offset_bottom -= 70.0

func _path_len(path: Array) -> PackedFloat32Array:
	var acc := PackedFloat32Array([0.0])
	for i in range(1, path.size()):
		var a := Vector3(path[i - 1][0], path[i - 1][1], path[i - 1][2])
		var b := Vector3(path[i][0], path[i][1], path[i][2])
		acc.append(acc[i - 1] + a.distance_to(b))
	return acc

## Position, direction and move kind at fraction u of a skate path.
func _path_at(path: Array, u: float) -> Array:
	var acc := _path_len(path)
	var d := clampf(u, 0.0, 1.0) * acc[acc.size() - 1]
	var i := 1
	while i < acc.size() - 1 and acc[i] < d:
		i += 1
	var a := Vector3(path[i - 1][0], path[i - 1][1], path[i - 1][2])
	var b := Vector3(path[i][0], path[i][1], path[i][2])
	var f := clampf((d - acc[i - 1]) / maxf(acc[i] - acc[i - 1], 0.01), 0.0, 1.0)
	var kind := int(path[i][3])
	var pos := a.lerp(b, f)
	if kind == 2:
		pos.y += sin(f * PI) * 0.75
	var dir := b - a
	dir.y = 0.0
	return [pos, dir.normalized(), kind, f]

func _tour2_tick(delta: float) -> void:
	_tour_t += delta
	var v4 := automation == "--tour4"
	var tbl: Array = TOUR4 if v4 else TOUR2
	var seg := -1
	for i in tbl.size():
		if _tour_t >= tbl[i][0] and _tour_t < tbl[i][1]:
			seg = i
	if seg == -1:
		get_tree().quit()
		return
	var s: Array = tbl[seg]
	var u := clampf((_tour_t - s[0]) / (s[1] - s[0]), 0.0, 1.0)
	var su := u * u * (3.0 - 2.0 * u)
	clock.minute = lerpf(s[2], s[3], u)
	clock.apply()
	var kind: String = s[4]
	var data: Array = s[6]
	var first := seg != _t2_seg
	if first:
		_t2_seg = seg
		place_npcs()
		tour_title.text = s[5]
		for m4 in _t4_cast:
			m4.queue_free()
		_t4_cast.clear()
		if v4 and seg == 2:      # the cast lined up in front of the laundromat
			var looks := []
			for r in NpcRoster.roster():
				looks.append(r["look"])
			for r in TownRoster.roster():
				looks.append(r["look"])
			for i in looks.size():
				var pm := _lineup_model(looks[i])
				pm.global_position = Vector3(-7.5 + i * 1.15, 0.0, -1.6 + (0.5 if i % 2 == 0 else 0.0))
				_t4_cast.append(pm)
			for t in npcs:
				t.visible = false
		var aerial: bool = kind == "orbit" or (kind == "fly" and seg == 1 and not v4) or kind == "bus"
		clock.env.fog_depth_begin = 380.0 if aerial else 140.0
		clock.env.fog_depth_end = 1500.0 if aerial else 380.0
		route.set_view((seg == 2 or seg == 4) and not v4)
		player.sparks.emitting = false
		player.trick_timer = 0.0
		if kind == "skate":
			player._attach_board("ride")
		else:
			player._attach_board("carry")
			player.model.clear_skate_pose()
			player.model.position.y = 0.0
			player.global_position = Vector3(-11, 0, -1.6)
			player.model.rotation.y = PI / 2
	match kind:
		"orbit":
			var c: Vector3 = data[0]
			var ang := lerpf(data[3], data[4], u)
			tour_cam.global_position = c + Vector3(cos(ang) * data[1], data[2], sin(ang) * data[1])
			tour_cam.look_at(c, Vector3.UP)
		"fly":
			tour_cam.global_position = (data[0] as Vector3).lerp(data[1], su)
			tour_cam.look_at((data[2] as Vector3).lerp(data[3], su), Vector3.UP)
			if seg == 6 and not v4:
				clock.env.fog_depth_begin = lerpf(110.0, 200.0, su)
		"bus":
			var bp := beats.bus_position(clock.minute)
			var ahead := beats.bus_position(clock.minute + 0.4)
			var fwd := ahead - bp
			fwd.y = 0.0
			fwd = fwd.normalized() if fwd.length() > 0.01 else Vector3.RIGHT
			var want := bp - fwd * 26.0 + Vector3(0, 16, 0) + fwd.cross(Vector3.UP) * 8.0
			tour_cam.global_position = want if first else tour_cam.global_position.lerp(want, 1.0 - exp(-3.0 * delta))
			tour_cam.look_at(bp + fwd * 6.0 + Vector3(0, 1.5, 0), Vector3.UP)
		"skate":
			var pa := _path_at(data, u)
			var pos: Vector3 = pa[0]
			var dir: Vector3 = pa[1]
			var mv: int = pa[2]
			player.global_position = pos
			player.heading = atan2(dir.x, dir.z)
			player.model.position.y = 0.12
			player.model.rotation.y = player.heading + PI / 2
			player.board.rotation = Vector3(0, player.heading + (PI / 2 if mv == 1 else 0.0), 0)
			if mv == 2:
				player.board.rotation.z = -0.3 * sin(float(pa[3]) * PI)
			player.sparks.emitting = mv == 1
			var push := fmod(_tour_t * 1.1, 1.0) if mv == 0 and fmod(_tour_t, 4.0) < 1.8 else 0.0
			player.model.skate_pose(delta, 0.7 if mv == 2 else (0.45 if mv == 1 else 0.15), sin(_tour_t * 1.3) * 0.3, push)
			if mv == 1:
				player.trick_text = "50-50 GRIND" if seg != 3 else "BOARDSLIDE · HILL STAIRS"
				player.trick_timer = 1.0
			elif mv == 2:
				player.trick_text = "OLLIE"
				player.trick_timer = 1.0
			else:
				player.trick_timer = 0.0
			var side := dir.cross(Vector3.UP)
			var want := pos - dir * 5.0 + Vector3(0, 2.1, 0) + side * 1.6
			if seg == 3 and not v4:
				want = pos - dir * 6.0 + Vector3(0, 3.0, 0) - side * 2.5   # east side: clear of the gate pillar
			elif v4:
				want = pos - dir * 6.5 + Vector3(0, 3.4, 0) + side * 1.2     # a bit higher: clear of ledges
			tour_cam.global_position = want if first else tour_cam.global_position.lerp(want, 1.0 - exp(-4.0 * delta))
			tour_cam.look_at(pos + dir * 4.0 + Vector3(0, 0.9, 0), Vector3.UP)
	if seg == 2 and not v4 and absf(_tour_t - 16.0) < delta:
		say("KIP* (skater)", "Mill Square! Skating tolerated. Mostly.")
	if seg == 6 and not v4 and absf(_tour_t - 57.5) < delta:
		say("TIMETABLE", "The last bus left at 23:45. It's gone. Next bus 06:10.")
	var edge := minf(_tour_t - s[0], s[1] - _tour_t)
	fade.color.a = clampf(1.0 - edge / 0.4, 0.0, 1.0) if seg != 0 or _tour_t > 0.5 else 1.0 - _tour_t / 0.5

# ---------- before/after art-pass comparison shots (same spots, day + night) ----------
const SHOTS3 := [
	# [name, minute, cam, look, fov, aerial]
	["cafe_row_day", 13 * 60, Vector3(9, 5.0, 10.8), Vector3(6, 2.4, -6), 64.0, false],
	["cafe_row_night", 22 * 60 + 20, Vector3(9, 5.0, 10.8), Vector3(6, 2.4, -6), 64.0, false],
	["mill_square_day", 13 * 60, Vector3(96, 10, -2), Vector3(70, 0, -32), 62.0, false],
	["mill_square_night", 22 * 60 + 20, Vector3(96, 10, -2), Vector3(70, 0, -32), 62.0, false],
	["college_gate_day", 13 * 60, Vector3(60, 3.2, -116), Vector3(60, 8, -170), 62.0, false],
	["college_gate_night", 22 * 60 + 20, Vector3(60, 3.2, -116), Vector3(60, 8, -170), 62.0, false],
	["front_st_day", 15 * 60, Vector3(140, 2.5, 9.5), Vector3(100, 3, 0), 62.0, false],
	["larkspur_heights_day", 16 * 60, Vector3(-60, 26, -40), Vector3(-140, 3, -140), 62.0, false],
	["ferry_landing_night", 21 * 60 + 50, Vector3(-95, 12, 60), Vector3(-150, 6, 140), 62.0, false],
	["town_aerial_day", 12 * 60, Vector3(-60, 240, 260), Vector3(-80, 0, -90), 60.0, true],
	["characters", 15 * 60, Vector3(0.0, 1.5, 2.4), Vector3(0.0, 1.0, -2.2), 55.0, false],
]

func _take_screenshots_compare() -> void:
	var after := "--after" in OS.get_cmdline_user_args()
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-town")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	GameState.delete_save()
	hud_help.visible = false
	beats.mode = ""
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	player.set_physics_process(false)
	player.stand_up(Vector3(4, 0.1, -1.0))
	var n := 58 if after else 47
	for sh in SHOTS3:
		_set_time(sh[1])
		hud_talk.text = ""
		clear_toasts()
		_aerial(sh[2], sh[3], sh[4])
		if not sh[5]:
			clock.env.fog_depth_begin = 140.0
			clock.env.fog_depth_end = 380.0
		if sh[0] == "characters":
			var line := [npc("Mara"), npc("Dot*"), npc("Rex*"), npc("Theo* (3A)")]
			for i in line.size():
				line[i].scene_place(Vector3(-2.6 + i * 1.3, 0, -2.2), "bench", 0.0)
			player.stand_up(Vector3(2.6, 0.1, -2.2))
			player.model.rotation.y = 0.0
		await _shot(dir.path_join("%02d_%s_%s.png" % [n, "after" if after else "before", sh[0]]), 12)
		n += 1
	GameState.delete_save()
	get_tree().quit()

# ---------- v5: performance benchmark (same camera path every run) ----------
const BENCH_PATH := [Vector3(-30, 2.2, 8), Vector3(40, 2.2, 8.5), Vector3(60, 2.2, -20), Vector3(90, 2.2, -52),
	Vector3(140, 2.2, -55), Vector3(148, 4.0, -130), Vector3(100, 8.2, -200), Vector3(60, 8.2, -160),
	Vector3(50, 2.2, -100), Vector3(45, 2.2, 40), Vector3(-60, 2.2, 52), Vector3(-150, 2.2, 66), Vector3(-262, 2.2, 0)]

func _bench_pos(u: float) -> Array:
	var n := BENCH_PATH.size() - 1
	var f := clampf(u, 0.0, 0.9999) * n
	var i := int(f)
	var a: Vector3 = BENCH_PATH[i]
	var b: Vector3 = BENCH_PATH[i + 1]
	return [a.lerp(b, f - i), b]

func _bench() -> void:
	clock.paused = true
	hud_help.visible = false
	player.set_physics_process(false)
	player.stand_up(Vector3(4, 0.1, -1.0))
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	cam.current = true
	var out := {}
	# profiling switches: BENCH_OFF=ssao,glow,fxaa,shadows,sky,decals,fog ; BENCH_FRAMES=n ; BENCH_DAYONLY=1
	var off := OS.get_environment("BENCH_OFF").split(",")
	var phases := [["day", 15 * 60], ["night", 22 * 60 + 10]]
	if OS.get_environment("BENCH_DAYONLY") != "":
		phases = [phases[0]]
	for phase in phases:
		_set_time(phase[1])
		if "ssao" in off: clock.env.ssao_enabled = false
		if "glow" in off: clock.env.glow_enabled = false
		if "fxaa" in off: get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
		if "shadows" in off: clock.sun.shadow_enabled = false
		if "sky" in off:
			clock.env.background_mode = Environment.BG_COLOR
			clock.env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		if "fog" in off: clock.env.fog_enabled = false
		if "decals" in off:
			for d in find_children("*", "Decal", true, false):
				d.visible = false
		var frames := int(OS.get_environment("BENCH_FRAMES")) if OS.get_environment("BENCH_FRAMES") != "" else 160
		var times: Array[float] = []
		var dc := 0.0
		var prims := 0.0
		var objs := 0.0
		for i in 12:     # warm-up
			var w := _bench_pos(0.0)
			cam.global_position = w[0]
			cam.look_at(w[1] + Vector3(0, 1.5, 0), Vector3.UP)
			await get_tree().process_frame
		var t0 := Time.get_ticks_usec()
		var last := t0
		for i in frames:
			var w := _bench_pos(float(i) / frames)
			cam.global_position = w[0]
			var look: Vector3 = w[1]
			look.y = w[0].y - 0.3
			cam.look_at(look, Vector3.UP)
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			times.append((now - last) / 1000.0)
			last = now
			dc += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
			prims += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
			objs += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
		times.sort()
		var total := 0.0
		for t in times:
			total += t
		var avg := total / frames
		out[phase[0]] = {"avg_ms": snappedf(avg, 0.1), "fps": snappedf(1000.0 / avg, 0.01),
			"p95_ms": snappedf(times[int(frames * 0.95)], 0.1), "draw_calls": int(dc / frames),
			"objects": int(objs / frames), "triangles": int(prims / frames)}
	print("BENCH ", JSON.stringify({"quality": clock.quality if "quality" in clock else "n/a", "renderer": RenderingServer.get_current_rendering_method(),
		"size": str(get_viewport().get_visible_rect().size), "result": out}))
	get_tree().quit()

# ---------- v5: before/after shots for characters + town infill ----------
const SHOTS4 := [
	# [name, minute, cam, look, fov, kind]
	["cast_block_lineup", 15 * 60, Vector3(0.6, 1.45, 3.6), Vector3(0.6, 1.0, -2.0), 50.0, "block"],
	["cast_town_lineup", 15 * 60, Vector3(0.0, 1.6, 6.4), Vector3(0.0, 1.0, -2.0), 58.0, "town"],
	["faces_closeup", 15 * 60, Vector3(-0.65, 1.62, 0.3), Vector3(-0.65, 1.5, -2.2), 32.0, "block"],
	["jules_skate_closeup", 16 * 60, Vector3(8.5, 1.3, 7.8), Vector3(6, 1.0, 5.6), 50.0, "skate"],
	["ferry_way_street", 13 * 60, Vector3(-58.5, 2.4, 9), Vector3(-63, 1.5, 56), 62.0, ""],
	["front_st_west", 13 * 60, Vector3(-72, 2.4, 9), Vector3(-200, 1.5, 4.5), 62.0, ""],
	["shore_dr", 14 * 60, Vector3(40, 2.4, 52), Vector3(-60, 1.5, 57), 62.0, ""],
	["dock_rd", 14 * 60, Vector3(49.5, 2.4, -22), Vector3(45, 1.5, 50), 62.0, ""],
	["mill_st", 15 * 60, Vector3(100, 2.4, -50.5), Vector3(150, 1.5, -55), 62.0, ""],
	["downtown_night_street", 22 * 60 + 10, Vector3(60, 2.2, 8.6), Vector3(130, 2.5, 2), 62.0, ""],
	["town_aerial_southeast", 12 * 60, Vector3(70, 95, 130), Vector3(-30, 0, 10), 60.0, "aerial"],
]

func _lineup_model(look: Dictionary) -> PersonModel:
	var pm := PersonModel.new()
	for k in look:
		pm.set(k, look[k])
	pm.build()
	add_child(pm)
	for i in 20:
		pm.animate(0.05, 0.0)
	return pm

func _take_screenshots_v5() -> void:
	var after := "--after" in OS.get_cmdline_user_args()
	var dir := "/workspace/college-hacker-game/screenshots-town"
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	state.flags["couch_choice"] = "wrestle"
	beats.apply_couch_state()
	player.set_physics_process(false)
	var n := 80 if after else 69
	var made: Array = []
	var list: Array = SHOTS4.duplicate()
	if after:     # extra close-ups that only make sense for the new faces
		list.append(["faces_closeup_near", 15 * 60, Vector3(0.0, 1.62, -0.55), Vector3(0.0, 1.52, -2.2), 38.0, "block"])
		list.append(["jules_backpack_back", 15 * 60, Vector3(3.6, 1.7, -4.4), Vector3(3.25, 1.2, -2.2), 45.0, "block"])
	for sh in list:
		for m2 in made:
			m2.queue_free()
		made.clear()
		_set_time(sh[1])
		player.stand_up(Vector3(-30, 0.1, -1.0))
		player.model.rotation.y = 0.0
		match sh[5]:
			"block":
				var looks := []
				for r in NpcRoster.roster():
					looks.append(r["look"])
				for i in looks.size():
					var pm := _lineup_model(looks[i])
					pm.global_position = Vector3(-1.95 + i * 1.3, 0.0, -2.2)
					made.append(pm)
				for t in npcs:
					t.visible = false
				player.stand_up(Vector3(3.25, 0.1, -2.2))
				player.model.rotation.y = 0.0
			"town":
				var i := 0
				for r in TownRoster.roster():
					var pm := _lineup_model(r["look"])
					pm.global_position = Vector3(-5.4 + (i % 5) * 2.7 + (0.0 if i < 5 else 1.35), 0.0, -2.2 if i < 5 else -0.4)
					made.append(pm)
					i += 1
				for t in npcs:
					t.visible = false
				for w in town_npcs:
					w.visible = false
			"skate":
				_pose(Vector3(6, 0.05, 5.6), 0.0, -0.1, 4.0, "ride", PI / 2)
				for i in 12:
					player.model.skate_pose(0.1, 0.3, 0.0, 0.25)
		_aerial(sh[2], sh[3], sh[4])
		if sh[5] != "aerial":
			clock.env.fog_depth_begin = 140.0 if after else 110.0
			clock.env.fog_depth_end = 380.0 if after else 330.0
		await _shot(dir.path_join("%02d_%s_%s.png" % [n, "after" if after else "before", sh[0]]), 12)
		for t in npcs:
			t.visible = true
		for w in town_npcs:
			w.visible = true
		n += 1
	GameState.delete_save()
	get_tree().quit()

# ---------- v6 art direction: before/after shots (same spots, morning to night) ----------
# Writes to ../screenshots-art/NN_<before|after>_<name>.png. `-- --shots_art [--after]`
const SHOTS_ART := [
	# [name, minute, cam, look, fov, kind]
	["cafe_row_morning", 7 * 60 + 40, Vector3(14, 1.7, 9.5), Vector3(-12, 2.6, -4), 62.0, ""],
	["front_st_west_midday", 13 * 60, Vector3(-72, 2.4, 9), Vector3(-200, 1.5, 4.5), 62.0, ""],
	["mill_square_afternoon", 15 * 60 + 30, Vector3(100, 2.4, -50.5), Vector3(150, 1.5, -55), 62.0, ""],
	["hill_stairs_scale", 16 * 60, Vector3(60, 1.8, -116), Vector3(60, 4.5, -148), 62.0, ""],
	["cast_scale_lineup", 15 * 60, Vector3(0.0, 1.6, 6.4), Vector3(0.0, 1.0, -2.0), 58.0, "town"],
	["shore_dr_sunset", 20 * 60 + 35, Vector3(40, 2.4, 52), Vector3(-60, 1.5, 57), 62.0, ""],
	["downtown_night", 22 * 60 + 10, Vector3(60, 2.2, 8.6), Vector3(130, 2.5, 2), 62.0, ""],
	["town_aerial_midday", 12 * 60, Vector3(70, 95, 130), Vector3(-30, 0, 10), 60.0, "aerial"],
]

func _take_screenshots_art() -> void:
	var after := "--after" in OS.get_cmdline_user_args()
	var dir := ProjectSettings.globalize_path("res://").path_join("../screenshots-art")
	DirAccess.make_dir_recursive_absolute(dir)
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	player.set_physics_process(false)
	var fog_b := clock.env.fog_depth_begin
	var fog_e := clock.env.fog_depth_end
	var made: Array = []
	var n := 1
	var list: Array = SHOTS_ART.duplicate()
	if after:     # after-only: the golden-hour mood is new in v6
		list.append(["golden_hour_front_st", 19 * 60 + 25, Vector3(-72, 2.4, 9), Vector3(-200, 1.5, 4.5), 62.0, ""])
		list.append(["golden_hour_mill_st", 19 * 60 + 25, Vector3(100, 2.4, -50.5), Vector3(150, 1.5, -55), 62.0, ""])
	for sh in list:
		for m2 in made:
			m2.queue_free()
		made.clear()
		_set_time(sh[1])
		player.stand_up(Vector3(-30, 0.1, -1.0))
		player.model.rotation.y = 0.0
		if sh[5] == "town":
			var i := 0
			for r in TownRoster.roster():
				var pm := _lineup_model(r["look"])
				pm.global_position = Vector3(-5.4 + (i % 5) * 2.7 + (0.0 if i < 5 else 1.35), 0.0, -2.2 if i < 5 else -0.4)
				made.append(pm)
				i += 1
			for t in npcs:
				t.visible = false
			for w in town_npcs:
				w.visible = false
		_aerial(sh[2], sh[3], sh[4])
		if sh[5] != "aerial":
			clock.env.fog_depth_begin = fog_b
			clock.env.fog_depth_end = fog_e
		await _shot(dir.path_join("%02d_%s_%s.png" % [n, "after" if after else "before", sh[0]]), 12)
		for t in npcs:
			t.visible = true
		for w in town_npcs:
			w.visible = true
		n += 1
	GameState.delete_save()
	get_tree().quit()

# ---------- v5 tour: characters + denser town + new materials (~38 s) ----------
const TOUR4 := [
	[0.0, 6.0, 12 * 60, 12 * 60 + 10, "orbit", "HARBOR END v5 · denser streets: infill shops, alleys, parking, murals", [Vector3(-40, 0, 10), 210.0, 105.0, 1.1, 1.7]],
	[6.0, 12.0, 13 * 60, 13 * 60 + 10, "fly", "Front St · asphalt with cracks and oil stains, slab sidewalks, real brick and plaster", [Vector3(72, 2.3, 8.8), Vector3(128, 2.3, 8.8), Vector3(110, 2.0, 6.5), Vector3(170, 2.5, 4.5)]],
	[12.0, 19.0, 15 * 60 + 30, 15 * 60 + 40, "fly", "New characters · grounded proportions, outfits, faces · Jules has a backpack", [Vector3(-9, 1.6, 6.5), Vector3(9, 1.6, 6.0), Vector3(-6, 1.2, -1.5), Vector3(8, 1.2, -1.5)]],
	[19.0, 27.0, 15 * 60 + 40, 16 * 60 + 10, "skate", "Skate the streets · Mill Square", SKATE_DOWNTOWN],
	[27.0, 32.0, 19 * 60 + 40, 19 * 60 + 50, "fly", "Shore Dr at golden hour · new sky with drifting clouds", [Vector3(40, 2.4, 51.5), Vector3(-30, 2.4, 51.5), Vector3(-60, 2.0, 55), Vector3(-130, 2.0, 57)]],
	[32.0, 38.0, 22 * 60 + 10, 22 * 60 + 14, "fly", "Night · wet streets, neon, stars · last bus still 23:45", [Vector3(60, 2.2, 8.6), Vector3(105, 2.2, 8.6), Vector3(120, 2.5, 3.5), Vector3(165, 2.5, 3.0)]],
]

func _tour4_start() -> void:
	_tour2_start()


# ---------- v6 F1: character before/after shots (3D Jules + Mara) ----------
# `-- --shots_chars --no-hero` = before (low-poly PersonModel), `-- --shots_chars` = after.
# Writes ../screenshots-town/93..99 (before) and 100..106 (after).
const SHOTS_CHARS := [
	# [name, minute, cam offset from Jules, look offset, fov, pose]
	["jules_face_closeup", 15 * 60, Vector3(0.35, 1.66, 1.05), Vector3(0.0, 1.6, 0.0), 30.0, "idle"],
	["jules_full_idle", 15 * 60, Vector3(1.6, 1.3, 3.2), Vector3(0.0, 0.95, 0.0), 40.0, "idle"],
	["jules_walk", 15 * 60, Vector3(2.8, 1.2, 1.6), Vector3(0.0, 0.9, 0.0), 40.0, "walk"],
	["jules_skate", 16 * 60, Vector3(3.0, 1.3, -1.2), Vector3(0.0, 0.9, 0.0), 42.0, "skate"],
	["mara_full", 15 * 60, Vector3(1.3, 1.3, 3.3), Vector3(1.3, 0.9, 0.0), 40.0, "mara"],
	["mara_face_closeup", 15 * 60, Vector3(1.0, 1.52, 1.0), Vector3(1.3, 1.48, 0.0), 30.0, "mara"],
	["jules_mara_talk_night", 21 * 60 + 30, Vector3(0.65, 1.55, 2.6), Vector3(0.65, 1.35, 0.0), 40.0, "talk"],
]

func _take_screenshots_chars() -> void:
	var hero_on := HeroModel.allowed()
	var dir := "/workspace/college-hacker-game/screenshots-town"
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	player.set_physics_process(false)
	var n := 100 if hero_on else 93
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots_base="):
			n = int(a.get_slice("=", 1))
	var base := Vector3(6.0, 0.0, 5.6)
	var Y := PI / 2      # everyone faces +X here (open sidewalk, nothing between camera and cast)
	var mara_look: Dictionary = NpcRoster.roster()[0]["look"]
	var mara := PersonModel.create(mara_look)
	mara.build()
	add_child(mara)
	for t in npcs:
		t.visible = false
	for w in town_npcs:
		w.visible = false
	for sh in SHOTS_CHARS:
		_set_time(sh[1])
		if player.board_state == "ride":
			player._attach_board("carry")
		player.model.clear_skate_pose()
		player.stand_up(base + Vector3(0, 0.1, 0))
		player.model.rotation = Vector3(0, Y, 0)
		player.model.position.y = 0.0
		player.model.talking = false
		player.model.mood = 0.0
		mara.visible = sh[5] in ["mara", "talk"]
		mara.global_position = base + Vector3(1.3, 0, 0).rotated(Vector3.UP, Y)
		mara.rotation.y = Y
		mara.talking = false
		mara.mood = 0.0
		var dt := 1.0 / 30.0
		match sh[5]:
			"idle":
				player.model.mood = 0.6 if sh[0].contains("face") else 0.0
				for i in 50:
					player.model.animate(dt, 0.0)
			"walk":
				for i in 41:
					player.model.animate(dt, 1.3)
			"skate":
				_pose(base + Vector3(0, 0.05, 0), 0.0, -0.1, 4.0, "ride", PI)
				for i in 12:
					player.model.skate_pose(dt, 0.3, 0.0, 0.25)
			"mara":
				mara.mood = 0.6
				for i in 50:
					mara.animate(dt, 0.0)
			"talk":
				player.model.rotation.y = Y + 0.55
				mara.rotation.y = Y - 0.9
				mara.global_position = base + Vector3(1.3, 0, 0.1).rotated(Vector3.UP, Y)
				player.model.talking = true
				mara.mood = 0.7
				player.model.mood = 0.3
				for i in 37:
					player.model.animate(dt, 0.0)
					mara.animate(dt, 0.0)
		_aerial(base + (sh[2] as Vector3).rotated(Vector3.UP, Y), base + (sh[3] as Vector3).rotated(Vector3.UP, Y), sh[4])
		await _shot(dir.path_join("%02d_%s_%s.png" % [n, "after" if hero_on else "before", sh[0]]), 14)
		n += 1
	GameState.delete_save()
	get_tree().quit()


# v6: Graphy 2's posters in place (after-only shots). `-- --shots_posters [--n=107]`
const SHOTS_POSTERS := [
	["posters_zeus_mural", 16 * 60, Vector3(-14.0, 1.7, -6.0), Vector3(-6.1, 1.7, -9.0), 55.0],
	["posters_bus_stop_ads", 17 * 60, Vector3(-12.0, 1.6, 2.4), Vector3(-13.0, 1.6, -3.1), 55.0],
	["posters_cafe_chalkboard", 15 * 60, Vector3(13.4, 1.2, 0.2), Vector3(12.4, 0.6, -2.2), 40.0],
	["posters_rocket_ride_dusk", 19 * 60 + 50, Vector3(-11.0, 1.5, 9.0), Vector3(-12.6, 1.5, 12.7), 45.0],
]

func _take_screenshots_posters() -> void:
	var dir := "/workspace/college-hacker-game/screenshots-town"
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	player.set_physics_process(false)
	var n := 107
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--n="):
			n = int(a.substr(4))
	player.stand_up(Vector3(30, 0.1, -1.0))
	for sh in SHOTS_POSTERS:
		_set_time(sh[1])
		_aerial(sh[2], sh[3], sh[4])
		await _shot(dir.path_join("%02d_after_%s.png" % [n, sh[0]]), 12)
		n += 1
	GameState.delete_save()
	get_tree().quit()


# v6 F2: gameplay camera (before) vs photo mode (after). `-- --shots_photo [--n=111]`
const SHOTS_PHOTO := [
	# [name, minute, kind, grade, target, yaw offset, pitch, dist, height]
	["before_gameplay_cam_day", 15 * 60, "game", 0, "jules", 0.0, -0.25, 4.0, 1.4],
	["before_gameplay_cam_mara", 19 * 60 + 35, "game", 0, "jules", 0.9, -0.2, 4.0, 1.4],
	["before_gameplay_cam_night", 22 * 60 + 30, "game", 0, "jules", 0.0, -0.25, 4.0, 1.4],
	["after_photo_closeup_dof_warm_day", 15 * 60, "photo", 1, "jules", 0.45, -0.05, 1.25, 1.62],
	["after_photo_mara_golden", 19 * 60 + 35, "photo", 2, "mara", 0.6, -0.04, 1.3, 1.5],
	["after_photo_two_shot_blue_hour", 20 * 60 + 40, "photo", 3, "jules", 1.1, -0.08, 3.0, 1.45],
	["after_photo_rain_night", 22 * 60 + 30, "photo", 4, "jules", 2.6, -0.32, 3.6, 1.1],
	["after_photo_heavy_beat", 17 * 60, "photo", 5, "jules", 0.5, -0.06, 1.6, 1.58],
	["after_photo_old_camcorder_skate", 16 * 60, "skate", 6, "jules", 0.9, -0.2, 3.4, 1.0],
]

func _take_screenshots_photo() -> void:
	var dir := "/workspace/college-hacker-game/screenshots-town"
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	var n := 111
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--n="):
			n = int(a.substr(4))
	var base := Vector3(6.0, 0.0, 5.6)
	var Y := PI / 2
	var mara := PersonModel.create(NpcRoster.roster()[0]["look"])
	mara.build()
	add_child(mara)
	for t in npcs:
		t.visible = false
	for sh in SHOTS_PHOTO:
		photo.leave()
		_set_time(sh[1])
		mara.global_position = base + Vector3(1.1, 0, 0.35).rotated(Vector3.UP, Y)
		mara.rotation.y = Y - 1.2
		var heading := Y
		if sh[2] == "skate":
			_pose(base + Vector3(0, 0.05, 0), 0.0, -0.1, 4.0, "ride", PI)
			heading = PI
			for i in 12:
				player.model.skate_pose(1.0 / 30.0, 0.3, 0.0, 0.25)
		else:
			_pose(base + Vector3(0, 0.1, 0), Y + PI + float(sh[5]), float(sh[6]), float(sh[7]), "", Y + 0.35)
		for i in 40:
			mara.animate(1.0 / 30.0, 0.0)
		if sh[2] == "game":
			player.set_physics_process(true)
			await _shot(dir.path_join("%02d_%s.png" % [n, sh[0]]), 16)
			player.set_physics_process(false)
		else:
			var tgt: Node3D = mara if sh[4] == "mara" else player.model
			photo.enter(tgt)
			photo.move = 0
			photo.letterbox = true
			photo.dof = true
			photo.yaw = tgt.global_rotation.y + float(sh[5])
			photo.pitch = float(sh[6])
			photo.dist = float(sh[7])
			photo.height = float(sh[8])
			photo.set_grade(int(sh[3]))
			photo.help.visible = sh[0].contains("closeup")
			if tgt is PersonModel:
				(tgt as PersonModel).mood = 0.6
			await _shot(dir.path_join("%02d_%s.png" % [n, sh[0]]), 16)
			if tgt is PersonModel:
				(tgt as PersonModel).mood = 0.0
		n += 1
	photo.leave()
	GameState.delete_save()
	get_tree().quit()


# v6 step 5: the gesture wheel and the gestures on 3D Jules (after-only). `-- --shots_gestures [--n=120]`
func _take_screenshots_gestures() -> void:
	var dir := "/workspace/college-hacker-game/screenshots-town"
	clock.paused = true
	GameState.delete_save()
	hud_clock.get_parent().visible = false
	beats.mode = ""
	var n := 120
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--n="):
			n = int(a.substr(4))
	var base := Vector3(6.0, 0.0, 5.6)
	var Y := PI / 2
	for t in npcs:
		t.visible = false
	for w in town_npcs:
		w.visible = false
	var mara := PersonModel.create(NpcRoster.roster()[0]["look"])
	mara.build()
	add_child(mara)
	mara.visible = false
	_set_time(16 * 60)
	_pose(base + Vector3(0, 0.1, 0), Y + PI + 0.5, -0.2, 3.6, "", Y)
	player.set_physics_process(false)
	wheel.sel = 3
	wheel.is_open = true
	wheel.layer.visible = true
	wheel._refresh()
	for i in 30:
		player.model.animate(1.0 / 30.0, 0.0)
	await _shot(dir.path_join("%02d_after_gesture_wheel_open.png" % n), 14)
	n += 1
	wheel.is_open = false
	wheel.layer.visible = false
	for g in ["Heroic Salute", "Dramatic Bow", "Victory Pose", "Thumbs Up", "Shrug"]:
		player.model.rotation.y = Y
		player.model.play_gesture(g)
		for i in 22:
			player.model.animate(1.0 / 30.0, 0.0)
		_aerial(base + Vector3(1.6, 1.25, 2.6).rotated(Vector3.UP, Y), base + Vector3(0, 1.0, 0), 38.0)
		await _shot(dir.path_join("%02d_after_gesture_%s.png" % [n, g.to_lower().replace(" ", "_").replace("&", "and")]), 6)
		n += 1
	# Point & Laugh with Mara judging back
	mara.visible = true
	mara.global_position = base + Vector3(1.6, 0, 0.3).rotated(Vector3.UP, Y)
	mara.rotation.y = Y + PI - 0.3
	player.model.rotation.y = Y + 0.2
	player.model.play_gesture("Dramatic Bow")
	mara.play_gesture("Thumbs Up")
	mara.mood = 1.0
	for i in 22:
		player.model.animate(1.0 / 30.0, 0.0)
		mara.animate(1.0 / 30.0, 0.0)
	_aerial(base + Vector3(0.8, 1.45, 2.9).rotated(Vector3.UP, Y), base + Vector3(0.8, 1.15, 0).rotated(Vector3.UP, Y), 40.0)
	say("MARA", GestureWheel.MARA_SCORES["Dramatic Bow"])
	await _shot(dir.path_join("%02d_after_gesture_bow_mara_scores.png" % n), 6)
	GameState.delete_save()
	get_tree().quit()


# v6: short Movie Maker clip of 3D Jules + Mara with faces acting, shot in photo mode
# (letterbox, focus blur, grades). Run with --write-movie ... --fixed-fps 30 -- --movie_faces
func _movie_faces() -> void:
	clock.paused = true
	GameState.delete_save()
	beats.mode = ""
	var base := Vector3(6.0, 0.0, 5.6)
	var Y := PI / 2
	for t in npcs:
		t.visible = false
	for w in town_npcs:
		w.visible = false
	var mara := PersonModel.create(NpcRoster.roster()[0]["look"])
	mara.build()
	add_child(mara)
	_set_time(15 * 60 + 30)
	_pose(base + Vector3(0, 0.1, 0), Y, -0.1, 4.0, "", Y + 0.45)
	player.set_physics_process(false)
	mara.global_position = base + Vector3(1.25, 0, 0.0).rotated(Vector3.UP, Y)
	mara.rotation.y = Y + PI - 0.45
	var jm: PersonModel = player.model
	var jh: HeroModel = jm as HeroModel
	var mh: HeroModel = mara as HeroModel
	photo.drive_player = false
	photo.enter(jm)
	photo.move = 0
	photo.help.visible = false
	photo.info.visible = false
	photo.set_grade(1)
	var dt := 1.0 / 30.0
	var T := 0.0
	var cues := {}
	var head_j := jm.global_position + Vector3(0, 1.66, 0)
	var head_m := mara.global_position + Vector3(0, 1.52, 0)
	while T < 25.0:
		# -------- script: [time, action] (each fires once)
		var fire := func(at: float, key: String) -> bool:
			if T >= at and not cues.has(key):
				cues[key] = true
				return true
			return false
		if fire.call(0.2, "j_say1") and jh:
			jh.face.look_at_point(head_m)
			jh.face.say("So the dean says the last bus runs empty?")
		if fire.call(3.4, "j_smirk") and jh:
			jh.hold_expression = "smirk"
		if fire.call(5.0, "cut_mara"):
			photo.target = mara
		if fire.call(5.2, "m_say1") and mh:
			mh.face.look_at_point(head_j)
			mh.face.say("Empty? I ride it every night. Me and two nurses.")
		if fire.call(8.3, "m_laugh") and mh:
			mh.hold_expression = "laugh"
		if fire.call(10.0, "cut_two"):
			photo.target = jm
			if mh:
				mh.hold_expression = ""
			if jh:
				jh.hold_expression = ""
		if fire.call(10.6, "bow"):
			jm.play_gesture("Dramatic Bow")
			amb.play("res://audio/sfx/gestures/gesture_dramatic_bow.ogg", -3.0)
		if fire.call(12.4, "m_score"):
			mara.play_gesture("Thumbs Up")
			if mh:
				mh.face.say("Nine out of ten. The cape was implied.")
		if fire.call(15.0, "golden"):
			_set_time(19 * 60 + 35)
			photo.set_grade(2)
			photo.target = mara
			if mh:
				mh.hold_expression = "smirk"
			if jh:
				jh.hold_expression = "laugh"
		if fire.call(15.6, "m_say2") and mh:
			mh.face.say("Count the riders, Jules. Then they can't call it empty.")
		if fire.call(20.0, "blue"):
			_set_time(20 * 60 + 45)
			photo.set_grade(3)
			photo.target = jm
			if jh:
				jh.hold_expression = ""
				jh.face.say("Hermes' Ledger it is.")
		if fire.call(22.2, "victory"):
			jm.play_gesture("Victory Pose")
			amb.play("res://audio/sfx/gestures/gesture_victory_pose.ogg", -3.0)
		# -------- camera per shot
		if T < 5.0:          # Jules close-up, slow push in
			photo.yaw = jm.global_rotation.y + 0.55
			photo.pitch = -0.04
			photo.dist = lerpf(1.6, 1.05, T / 5.0)
			photo.height = 1.62
		elif T < 10.0:       # Mara close-up, slight drift
			photo.yaw = mara.global_rotation.y - 0.45 + (T - 5.0) * 0.03
			photo.pitch = -0.03
			photo.dist = 1.15
			photo.height = 1.5
		elif T < 15.0:       # two-shot from the side, slow orbit
			photo.yaw = Y + 1.95 + (T - 10.0) * 0.05
			photo.pitch = -0.1
			photo.dist = 3.3
			photo.height = 1.25
		elif T < 20.0:       # golden hour over Jules's shoulder onto Mara
			photo.yaw = mara.global_rotation.y + 0.25 - (T - 15.0) * 0.03
			photo.pitch = -0.05
			photo.dist = 1.9
			photo.height = 1.5
		else:                # blue hour, crane up and out
			photo.yaw = Y + 1.4
			photo.pitch = lerpf(-0.05, -0.32, (T - 20.0) / 5.0)
			photo.dist = lerpf(2.2, 4.6, (T - 20.0) / 5.0)
			photo.height = 1.3
		for t in npcs:
			t.visible = false
		jm.animate(dt, 0.0)
		mara.animate(dt, 0.0)
		await get_tree().process_frame
		T += dt
	photo.leave()
	GameState.delete_save()
	get_tree().quit()


# v7: before/after shots, the unpacking + hearing clip, the close-up cast benchmark (scripts/v7_demo.gd)
func _shots_v7() -> void:
	await V7Demo.shots(self)

func _movie_v7() -> void:
	await V7Demo.movie(self)

func _shots_campus() -> void:
	await V8Demo.shots_campus(self)

func _shots_rooms() -> void:
	await V8Demo.shots_rooms(self)

func _shots_dive() -> void:
	await V8Demo.shots_dive(self)

func _bench_campus() -> void:
	await V8Demo.bench_campus(self)

func _movie_v8() -> void:
	await V8Demo.movie_v8(self)

func _shots_v9_batch2() -> void:
	await V9Demo.shots_batch2(self)

func _shots_v9_handoff() -> void:
	await V9Demo.shots_handoff(self)

func _movie_v9b() -> void:
	await V9Demo.movie_v9b(self)

func _movie_v9() -> void:
	await V9Demo.movie_v9(self)

func _bench_v9() -> void:
	await V9Demo.bench_v9(self)

func _shots_v9_outskirts() -> void:
	await V9Demo.shots_outskirts(self)

func _shots_v9_dive() -> void:
	await V9Demo.shots_dive(self)

func _shots_interiors() -> void:
	await V7Demo.shots_interiors(self)

func _shots_theo() -> void:
	await V7Demo.shots_theo(self)

func _bench_close() -> void:
	await V7Demo.bench_close(self)


# v7: props, unpacking, evidence and the hearing (headless-safe: the hearing runs at 2% speed)
func _hearing_drive(e: Array[String], picks: Array, label: String) -> void:
	for pk in picks:
		var guard := 0
		while not beats.menu.is_open and guard < 900:
			await get_tree().process_frame
			guard += 1
		_check(e, beats.menu.is_open, "hearing menu opens (%s)" % label)
		if not beats.menu.is_open:
			return
		beats.menu.pick(pk)
	var g2 := 0
	while hearing.running and g2 < 900:
		await get_tree().process_frame
		g2 += 1
	_check(e, not hearing.running, "hearing ends (%s)" % label)

func _smoke_v7(e: Array[String]) -> void:
	# props
	var cafe: Node = world.root.get_node_or_null("CafeProps")
	_check(e, cafe != null and cafe.get_child_count() >= 11, "cafe props placed (11)")
	_check(e, PropKit.path_for("cafe_tip_jar") != "" and PropKit.path_for("gpu-msi-rtx5080") != "", "prop glbs present")
	# unpacking: open box -> take -> glowing slot -> place, six items, saved ids
	state.flags["couch_choice"] = "wrestle"
	player.stand_up(Vector3(-4.6, WorldBuilder.FLOOR_Y + 0.1, -11.0))
	var f: Array = unpack.focus(player.global_position)
	_check(e, not f.is_empty() and str(f[0]).begins_with("unpack_box"), "unpack: box focus " + str(f))
	unpack.interact("unpack_box:A")
	_check(e, beats.menu.is_open, "unpack: box menu")
	beats.menu.pick(0)
	_check(e, unpack.held == "crucial-ddr4-16gb" and unpack.slot_ghost != null, "unpack: item in hand + slot outline")
	player.stand_up(unpack.slot_point(unpack.held) + Vector3(0.6, 0.1, 0.5))
	f = unpack.focus(player.global_position)
	_check(e, not f.is_empty() and f[0] == "unpack_place", "unpack: slot focus " + str(f))
	unpack.interact("unpack_place")
	_check(e, int(state.flags["unpacked"]) == 1 and unpack.placed_nodes.has("crucial-ddr4-16gb"), "unpack: first item placed")
	for id in ["sandisk-portable-ssd-2tb", "ruggard-case", "build_plan", "case-fractal-north-xl"]:
		unpack.debug_place(id)
	_check(e, int(state.flags["unpacked"]) == 5 and not state.flags["moved_in"], "unpack: 5 placed, not moved in yet")
	unpack.debug_place("mailers")
	_check(e, state.flags["moved_in"] == true, "unpack: moved_in when every slot is filled")
	var ids: Array = state.flags["unpacked_ids"].duplicate()
	var rt = JSON.parse_string(JSON.stringify(state.to_dict(clock, Vector3.ZERO, 0.0)))
	_check(e, rt["flags"]["unpacked_ids"].size() == 6 and rt["evidence"] is Array, "unpack: ids survive save/load JSON")
	for k in unpack.placed_nodes.keys():
		(unpack.placed_nodes[k] as Node).free()
	unpack.placed_nodes.clear()
	unpack.sync()
	_check(e, unpack.placed_nodes.size() == ids.size(), "unpack: room rebuilt from saved ids")
	var case_node: Node3D = unpack.placed_nodes["case-fractal-north-xl"]
	_check(e, case_node.find_child("slot_gpu", true, false) != null and case_node.find_child("slot_gpu", true, false).get_child_count() >= 1, "unpack: planned parts sit in the tower slots")
	# evidence paths, each on its own
	state.evidence.clear()
	_check(e, hearing.add_evidence("clipboard_count") and hearing.add_evidence("sensor_drop") and hearing.add_evidence("closers") and not hearing.add_evidence("closers"), "evidence: 3 cards, no duplicates")
	state.evidence.clear()
	# hearing: zero evidence -> gentle, no attempt used
	hearing.time_scale = 0.02
	state.flags["workshops"] = 1
	clock.minute = 14 * 60
	hearing.start()
	await _hearing_drive(e, [], "empty")
	_check(e, int(state.flags["hearing_attempts"]) == 0 and not state.flags["hearing_done"] and player.visible, "hearing: zero evidence is gentle")
	# only the clipboard: 1 of 2 -> revise offered, once
	hearing.add_evidence("clipboard_count", false)
	hearing.start()
	await _hearing_drive(e, [0, 0], "one card")
	_check(e, int(state.flags["hearing_attempts"]) == 1 and int(state.flags["hearing_score"]) == 1 and not state.flags["hearing_done"], "hearing: 1 of 2 offers a revision " + str(hearing.events.slice(-8)) + str(state.flags["hearing_attempts"]))
	terminal.open_revise(hearing.missed_cards())
	_check(e, terminal.revise_mode, "hearing: revise opens the essay")
	terminal.editor.text += "\nThe clipboard says six."
	terminal._done()
	_check(e, state.flags["hearing_revised"] == true and "clipboard says six" in state.essay, "hearing: revision saved, once")
	await _hearing_drive(e, [0, 0], "second attempt")
	_check(e, state.flags["hearing_done"] == true and state.flags["hearing_result"] == "partial", "hearing: second try ends softly (partial)")
	# all three cards: closers answers claim 1, the sensor drop answers claim 2 -> saved
	state.flags["hearing_attempts"] = 0
	state.flags["hearing_done"] = false
	state.flags["hearing_revised"] = false
	state.flags["hearing_result"] = ""
	hearing.add_evidence("sensor_drop", false)
	hearing.add_evidence("closers", false)
	hearing.start()
	await _hearing_drive(e, [2, 1], "all cards")
	_check(e, state.flags["hearing_result"] == "saved" and state.flags["bus_saved"] == true and int(state.flags["hearing_score"]) == 2, "hearing: 2 of 2 saves the bus")
	hearing.time_scale = 1.0
	# reset for later tests
	for k in ["hearing_done", "hearing_revised", "bus_saved", "moved_in"]:
		state.flags[k] = false
	state.flags["hearing_attempts"] = 0
	state.flags["unpacked"] = 0
	state.flags["unpacked_ids"] = []
	state.evidence.clear()
	unpack.sync()


# v8: the academy day (rooms, a class with the fixed clock, credits, license tiers)
func _smoke_v8(e: Array[String]) -> void:
	var ac := academy
	state.flags["credits"] = 0
	state.flags["credit_keys"] = []
	state.flags["classes_done"] = []
	_check(e, ac.rooms.size() == 5, "academy: 5 rooms built")
	clock.paused = true
	_set_time(8 * 60 + 20)
	var d: Vector3 = Academy.DOORS["lab"]["door"]
	player.stand_up(d + Vector3(0, 0.15, 0.9))
	var f: Array = beats.focus()
	_check(e, not f.is_empty() and f[0] == "academy:enter:lab", "academy: lab door focus " + str(f))
	beats.interact(f[0])
	_check(e, ac.current == "lab", "academy: entered the lab")
	var info: Dictionary = ac.rooms["lab"]
	player.stand_up(info["origin"] + info["seats"][int(info["player_seat"])] + Vector3(0, 0.1, 0.3))
	f = beats.focus()
	_check(e, not f.is_empty() and f[0] == "academy:seat", "academy: seat focus " + str(f))
	var c0 := ac.credits()
	ac.time_scale = 0.01
	ac.auto_answers = []
	# answer right each time: find the shown index of option 0 for today's rotation
	for r in 3:
		var rot := (clock.day + r) % 3
		var order := [0, 1, 2]
		order = order.slice(rot) + order.slice(0, rot)
		ac.auto_answers.append(order.find(0))
	ac.attend("python")
	var guard := 0
	while ac.in_class != "" and guard < 3000:
		await get_tree().process_frame
		guard += 1
	_check(e, ac.in_class == "" and absf(clock.minute - 560.0) < 0.5, "academy: class ends at 09:20 sharp (minute %.1f)" % clock.minute)
	_check(e, ac.credits() == c0 + 1 and ac.done_today("python"), "academy: passing a class gives 1 credit")
	_check(e, not ac.award(1, "dup", "class:%d:python" % clock.day), "academy: the same credit can't count twice")
	_check(e, ac.license_tier() == 0, "academy: still TRAINEE at 1 credit")
	# Dive lab: the rig menu gates by license
	ac.exit_room()
	ac.enter("dive")
	var dv: Dictionary = ac.rooms["dive"]
	player.stand_up(dv["origin"] + dv["rigs"][1] + Vector3(0, 0.1, 0.4))
	f = beats.focus()
	_check(e, not f.is_empty() and f[0] == "academy:rig", "dive: rig focus " + str(f))
	beats.interact(f[0])
	_check(e, beats.menu.is_open, "dive: rig menu opens")
	beats.menu.pick(1)
	_check(e, dive.active == "" and dive.log_events.size() > 0 and dive.log_events[-1][0] == "gate", "dive: Neon Joust locked for a TRAINEE")
	dive.auto = true
	dive.auto_secs = 1.5
	beats.interact("academy:rig")
	beats.menu.pick(0)
	_check(e, dive.active == "training" and beats.mode == "dive" and dive.cam.current, "dive: training sim starts in first person")
	var g := 0
	while dive.active != "" and g < 600:
		await get_tree().process_frame
		g += 1
	_check(e, dive.active == "" and beats.mode == "" and int(state.flags["dives"]) >= 1, "dive: run ends on the timer and counts")
	_check(e, player.camera.current and not player.frozen, "dive: back in the body on campus")
	ac.award(2, "test", "smoke_a")
	_check(e, ac.license_name() == "CADET", "academy: CADET at 3 credits")
	ac.award(3, "test", "smoke_b")
	_check(e, ac.license_name() == "FULL DIVER", "academy: FULL DIVER at 6 credits")
	beats.interact("academy:rig")
	beats.menu.pick(2)
	_check(e, dive.active == "aethermoor" and dive.hearts == 3, "dive: Aethermoor opens for a FULL DIVER")
	for k in 3:
		dive._got_tagged()
	await get_tree().process_frame
	_check(e, dive.active == "", "dive: three tags flicker you out to the rig")
	dive.auto = false
	dive.auto_secs = -1.0
	ac.exit_room()
	ac.enter("lab")
	player.stand_up(info["origin"] + info["exit"] + Vector3(0, 0.1, -0.4))
	f = beats.focus()
	_check(e, not f.is_empty() and f[0] == "academy:exit", "academy: exit focus " + str(f))
	beats.interact(f[0])
	_check(e, ac.current == "" and player.global_position.distance_to(d) < 3.0, "academy: back on campus at the door")
	var rt = JSON.parse_string(JSON.stringify(state.to_dict(clock, Vector3.ZERO, 0.0)))
	_check(e, int(rt["flags"]["credits"]) == ac.credits(), "academy: credits survive a save")
	_set_time(23 * 60)
	player.stand_up(d + Vector3(0, 0.15, 0.9))
	f = beats.focus()
	_check(e, not f.is_empty() and str(f[0]).begins_with("academy:locked"), "academy: doors closed at night")
	# campus crowd: density follows the day
	_check(e, crowd.density(8 * 60 + 22) > crowd.density(9 * 60) and crowd.density(9 * 60) > crowd.density(2 * 60), "crowd: rush at class change > in class > night")
	_set_time(8 * 60 + 20)
	player.stand_up(Vector3(70, 6.2, -170))
	var gc := 0
	while gc < 240:
		await get_tree().process_frame
		gc += 1
	_check(e, crowd.on_campus and crowd.active_count >= 8, "crowd: students out at 08:20 (%d)" % crowd.active_count)
	player.stand_up(Vector3(2, 0.1, -1.5))
	state.flags["credits"] = 0
	state.flags["credit_keys"] = []
	state.flags["classes_done"] = []


# v9: shooting feel in the Dives (ADS, aim assist, recoil, hit markers, the Skyforge range)
func _smoke_v9(e: Array[String]) -> void:
	var ac := academy
	state.flags["credits"] = 0
	state.flags["credit_keys"] = []
	ac.enter("dive")
	var dv: Dictionary = ac.rooms["dive"]
	player.stand_up(dv["origin"] + dv["rigs"][0] + Vector3(0, 0.1, 0.4))
	beats.interact("academy:rig")
	beats.menu.pick(3)
	_check(e, dive.active == "" and dive.log_events[-1][0] == "gate", "v9: Skyforge range locked for a TRAINEE")
	ac.award(3, "test", "v9_smoke")
	beats.interact("academy:rig")
	beats.menu.pick(3)
	_check(e, dive.active == "range" and dive.wave == 0 and dive.bots.size() == 5, "v9: range starts with wave 1 (5 drones)")
	dive.set_ads(true)
	var wt := 0.0
	while dive.ads_t < 0.99 and wt < 3.0:
		await get_tree().process_frame
		wt += get_process_delta_time()
	_check(e, dive.cam.fov < 60.0 and dive.ads_t > 0.9, "v9: ADS zooms in (fov %.0f)" % dive.cam.fov)
	var b: Dictionary = dive.bots[0]
	var to: Vector3 = b["node"].global_position - dive.pos
	dive.yaw = atan2(-to.x, -to.z)
	dive.pitch = atan2(to.y, Vector2(to.x, to.z).length())
	dive.kick = 0.0
	dive.kick_yaw = 0.0
	dive._place_cam()
	dive._cool = 0.0
	dive._fire()
	_check(e, dive.hits == 1 and not b["alive"] and dive.points >= 100, "v9: an aimed pulse tags a drone")
	_check(e, dive.kick > 0.005 and dive._marker_t > 0.0, "v9: recoil kick + hit marker")
	var k0: float = dive.kick
	wt = 0.0
	while wt < 0.6:
		await get_tree().process_frame
		wt += get_process_delta_time()
	_check(e, dive.kick < k0 * 0.6, "v9: recoil recovers (%.3f -> %.3f)" % [k0, dive.kick])
	var b2: Dictionary = dive.bots[1]
	to = b2["node"].global_position - dive.pos
	dive.yaw = atan2(-to.x, -to.z) + deg_to_rad(1.5)
	dive.pitch = atan2(to.y, Vector2(to.x, to.z).length())
	dive._place_cam()
	await get_tree().process_frame
	_check(e, dive._assist_target() != null and dive.assist_slow < 1.0, "v9: aim assist slows the crosshair near a target")
	dive.log_out("smoke")
	_check(e, int(state.flags["dive_best"].get("range", 0)) >= 100, "v9: range best score saved")
	ac.exit_room()
	state.flags["credits"] = 0
	state.flags["credit_keys"] = []
	# outskirts: built, signposts, quality scaling, deer bolt, travellers stay on the road
	var ok := outskirts
	_check(e, ok.signposts.size() == 6 and ok.tree_points.size() > 800, "v9: outskirts built (%d signposts, %d trees)" % [ok.signposts.size(), ok.tree_points.size()])
	ok.apply_quality("low")
	var vlow: int = ok.multimeshes[0].multimesh.visible_instance_count
	ok.apply_quality("high")
	var vhigh: int = ok.multimeshes[0].multimesh.visible_instance_count
	_check(e, vlow < vhigh, "v9: F2 quality scales the forest (%d < %d)" % [vlow, vhigh])
	ok.apply_quality(clock.quality)
	_check(e, district_at(Vector3(300, 0, -100)) == "Cedar Ridge Outskirts", "v9: district name for the outskirts")
	_set_time(10 * 60)
	var d0: Node3D = ok.deer[0]["node"]
	player.stand_up(d0.global_position + Vector3(6, 0.2, 0))
	ok.log_events.clear()
	var g9 := 0
	while g9 < 40 and ok.log_events.is_empty():
		await get_tree().process_frame
		g9 += 1
	_check(e, ["deer_flee"] in ok.log_events, "v9: deer bolt when Jules gets close (cam x %.0f)" % get_viewport().get_camera_3d().global_position.x)
	var worst := 0.0
	wt = 0.0
	while wt < 2.0:
		await get_tree().process_frame
		wt += get_process_delta_time()
		for t in ok.travellers:
			var tp: Vector3 = t["m"].position
			worst = maxf(worst, ok.road_dist(Vector2(tp.x, tp.z)))
	_check(e, worst < 2.5, "v9: travellers stay on the road (worst %.2f m)" % worst)
	# Dec 5 handoff: golden hour clock, ambient floor, window glow, Mill Square cards, inspect view, schedules
	_set_time(19 * 60)
	_check(e, is_equal_approx(clock.rate(), DayNight.GOLDEN_SLOW) and clock.env.ambient_light_energy >= 0.5, "v9: golden hour slows the clock (%.2f) and ambient stays >= 0.5" % clock.rate())
	_set_time(12 * 60)
	_check(e, is_equal_approx(clock.rate(), clock.min_per_sec), "v9: normal clock outside golden hour")
	_check(e, ArtDirection.PAL["window_glow"].is_equal_approx(Color("#FFA45A")) and InteriorCards.key_for("THE LYRIC") == "lyric" and InteriorCards.key_for("NIGHT OWL DINER") == "diner", "v9: amber window glow + Mill Square cards mapped")
	_check(e, not ok.on_shift(1, 8 * 60) and ok.on_shift(1, 12 * 60), "v9: traveller schedules")
	_check(e, inspect.desk_props.size() == 2, "v9: carved bird + notebook on the desk (%d)" % inspect.desk_props.size())
	inspect.open("bird")
	var yaw0: float = inspect.pivot.rotation.y
	inspect.spin(0.8)
	await get_tree().process_frame
	await get_tree().process_frame
	var spun: bool = absf(inspect.pivot.rotation.y - yaw0) > 0.5 and inspect.pivot.name == "InspectPivot"
	_check(e, spun and inspect.cam.current and beats.busy(), "v9: inspect view turns InspectPivot")
	inspect.open("book_open")
	_check(e, inspect.active == "book_open" and inspect.pivot.name == "InspectPivot", "v9: Name Log opens in the inspect view")
	inspect.close()
	_check(e, not beats.busy() and not player.frozen, "v9: inspect view closes cleanly")
	# batch 2: event costumes + gulls
	_check(e, CostumeEvents.event_today(5, 600) == "zeus" and CostumeEvents.event_today(6, 700) == "knight" and CostumeEvents.event_today(3, 700) == "", "v9: costume event days")
	if player.model is HeroModel:
		costumes.set_costume("knight")
		var vis := (player.model as HeroModel)._glb.find_child("Knight_Visor", true, false)
		var hood := (player.model as HeroModel)._glb.find_child("Jules_Hoodie", true, false) as Node3D
		_check(e, vis != null and hood != null and not hood.visible, "v9: knight costume goes on (hoodie hidden)")
		costumes.set_costume("")
		_check(e, (player.model as HeroModel)._glb.find_child("Knight_Visor", true, false) == null and hood.visible, "v9: costume comes off, casual look back")
		academy.enter("dive")
		costumes.set_costume(costumes.wanted())
		_check(e, costumes.current == "scifi", "v9: Dive Lab suit")
		academy.exit_room()
		costumes.set_costume(costumes.wanted())
		_check(e, costumes.current == "", "v9: suit off outside the Dive Lab")
	var gw := 0
	while gulls.gulls.is_empty() and gw < 10:
		await get_tree().process_frame
		gw += 1
	_check(e, gulls.gulls.size() == Gulls.SPOTS.size(), "v9: gulls placed (%d)" % gulls.gulls.size())
	if not gulls.gulls.is_empty():
		var g0: Dictionary = gulls.gulls[0]
		var gn: Node3D = g0["node"]
		var gp0 := gn.position
		player.stand_up(gp0 + Vector3(3.6, 0.3, 0))
		gulls.log_events.clear()
		wt = 0.0
		while wt < 1.0:
			await get_tree().process_frame
			wt += get_process_delta_time()
		_check(e, ["gull_hop"] in gulls.log_events and gn.position.distance_to(player.global_position) > 3.6, "v9: gull hops away from Jules")
		player.stand_up(gn.position + Vector3(1.2, 0.3, 0))
		wt = 0.0
		while wt < 1.0:
			await get_tree().process_frame
			wt += get_process_delta_time()
		_check(e, ["gull_flee"] in gulls.log_events and gn.position.distance_to(player.global_position) > 2.0, "v9: gull flaps off when Jules gets too close")
		player.stand_up(Vector3(2, 0.1, -1.5))
	player.stand_up(Vector3(2, 0.1, -1.5))

# ---------- v10: FIRST DAY ----------
func _shots_looks() -> void:
	await LooksShots.run(self)

func _shots_day2() -> void:
	await Day2Shots.run(self)

func _shots_v10() -> void:
	await V10Demo.shots_v10(self)

func _movie_v10() -> void:
	await V10Demo.movie_v10(self)

func _movie_v10_loco() -> void:
	await V10Demo.movie_loco(self)

func _shots_v10_cutscene() -> void:
	await V10Demo.shots_cutscene(self)

func _start_loop() -> void:
	free_loop.start_loop()

func _start_gigs() -> void:
	daily_gigs.start_gigs()

func _start_skatepark() -> void:
	clock.day = maxi(clock.day, 3)
	clock.minute = 510.0          # 08:30 AM morning showcase
	state.flags["couch_choice"] = state.flags.get("couch_choice", "wrestle")
	if player.board_state != "ride":
		player.board_action()
	interiors.enter("skatepark")
	if interiors.node != null and interiors.node.has_method("set_day_phase"):
		interiors.node.set_day_phase("morning")
	toast("A Day at the Skatepark · [L] Morning/Golden/Dusk · [M] Music · [F1] Controls")

func _start_day1() -> void:
	clock.day = maxi(clock.day, 2)
	day_one.begin()

func _smoke_v10(e: Array[String]) -> void:
	var d1 := day_one
	var keep_day := clock.day
	var keep_couch: String = state.flags["couch_choice"]
	state.flags["couch_choice"] = "wrestle"
	clock.day = 9
	d1.begin()
	_check(e, d1.active() and d1.step_id() == "unpack" and clock.paused and absf(clock.minute - DayOne.START_MIN) < 0.5, "v10: Day 1 starts off the clock at 07:30 in the room")
	_check(e, d1.panel != null and d1.hud_lines()[0].begins_with("FIRST DAY 1/8"), "v10: objective tracker shows step 1/8")
	# beat 1: unpack two things (E)
	for i in 2:
		for k in unpack.box_nodes:
			var rem: Array = unpack.remaining_in(k)
			if not rem.is_empty():
				unpack.take(rem[0][0])
				break
		unpack.place_held()
	d1.tick(0.016)
	_check(e, d1.step_id() == "phone", "v10: unpacking two things moves on to the phone")
	# beat 2: phone + student ID (J planner)
	player.stand_up(d1.phone_prop.global_position + Vector3(0.6, -0.7, 0.4))
	var f := beats.focus()
	_check(e, not f.is_empty() and f[0] == "day1:phone", "v10: phone focus " + str(f))
	beats.interact("day1:phone")
	_check(e, d1.step_id() == "bus" and state.flags["has_phone"] and d1.planner_open and not d1.phone_prop.visible, "v10: phone + ID taken, planner opens")
	# beat 3: run for the bus, Mara waves (never follows), ride up the Hill
	player.stand_up(Vector3(-9.0, 0.1, 6.0))
	d1.tick(0.016)
	_check(e, d1._mara_waved and npc("Mara").hold, "v10: Mara waits at the stop")
	player.stand_up(DayOne.BUS_STOP + Vector3(0.5, 0.1, 0.5))
	f = beats.focus()
	_check(e, not f.is_empty() and f[0] == "day1:bus", "v10: bus focus " + str(f))
	beats.interact("day1:bus")
	_check(e, d1.step_id() == "tour" and Vector2(player.global_position.x - DayOne.HILL_STOP.x, player.global_position.z - DayOne.HILL_STOP.z).length() < 3.0 and d1.guide.visible, "v10: arrive at College Hill, Ione is waiting")
	# beat 4: the guide waits ahead; if Jules is far behind she does not move toward Jules
	var g0 := d1.guide.position
	player.stand_up(g0 + Vector3(60, 0.2, 0))
	for i in 10:
		d1.tick(0.1)
	_check(e, d1.guide.position.distance_to(g0) < 0.01 and not d1._g_walking, "v10: guide waits (no following)")
	var guard := 0
	while d1.step_id() == "tour" and guard < 60:
		guard += 1
		if d1._g_walking:
			d1.guide.position = d1._ground3(DayOne.TOUR_PTS[d1._g_idx].x, DayOne.TOUR_PTS[d1._g_idx].y)
		player.stand_up(d1.guide.position + Vector3(2.0, 0.2, 0))
		d1.tick(0.1)
		d1.tick(0.1)
	_check(e, d1.step_id() == "class" and not clock.paused and absf(clock.minute - DayOne.BELL_MIN) < 0.5, "v10: tour ends with the bell, clock on at 08:15")
	_check(e, d1.target() == Academy.DOORS["lab"]["door"], "v10: marker points at the Computer Lab door")
	# beat 5: first class, first credit
	var c0 := academy.credits()
	academy.enter("lab")
	academy.time_scale = 0.01
	academy.auto_answers = V10Demo._answers(self)
	academy.attend("python")
	guard = 0
	while academy.in_class != "" and guard < 3000:
		await get_tree().process_frame
		guard += 1
	d1.tick(0.016)
	academy.time_scale = 1.0
	_check(e, academy.credits() == c0 + 1 and d1.step_id() == "dive", "v10: first class gives the first credit, on to the Dive Lab")
	academy.exit_room()
	# beat 6: Dive Lab Training taste
	_check(e, d1.target() == Academy.DOORS["dive"]["door"], "v10: marker points at the Dive Lab")
	academy.enter("dive")
	dive.auto = true
	dive.auto_secs = 0.6
	dive.start("training")
	guard = 0
	while dive.active != "" and guard < 600:
		await get_tree().process_frame
		guard += 1
	dive.auto = false
	dive.auto_secs = -1.0
	d1.tick(0.016)
	_check(e, d1.step_id() == "roam", "v10: Training Room run opens free time")
	academy.exit_room()
	# beat 7: free roam finds
	player.stand_up(Vector3(300, TownData.ground_y(300, -100) + 0.3, -100))
	d1.tick(0.1)
	var gw := 0
	while gulls.gulls.is_empty() and gw < 10:
		await get_tree().process_frame
		gw += 1
	if not gulls.gulls.is_empty():
		var gn: Node3D = gulls.gulls[2]["node"]
		player.stand_up(gn.global_position + Vector3(5.5, 0.3, 0))
		for i in 4:
			d1.tick(1.0)
	player.stand_up(world.refs["cafe_counter_front"] + Vector3(0, 0.1, 0.3))
	f = beats.focus()
	_check(e, not f.is_empty() and f[0] == "day1:latte", "v10: latte focus " + str(f))
	beats.interact("day1:latte")
	_check(e, d1.finds().size() == 3, "v10: three first-day finds (%s)" % str(d1.finds()))
	_check(e, d1.target() == world.refs["bed"], "v10: with all finds done the marker points home")
	_check(e, d1.way_text().find(" m · ") > 0, "v10: wayfinding line " + d1.way_text())
	d1.set_marker(false)
	d1.tick(0.016)
	_check(e, not d1.beacon.visible, "v10: [B] hides the soft marker")
	d1.set_marker(true)
	_set_time(DayOne.GOLDEN_MIN + 1)
	d1.tick(0.016)
	_check(e, d1.step_id() == "home", "v10: golden hour -> head home")
	_set_time(DayOne.LAST_BUS_GONE + 2)
	player.stand_up(Vector3(60, 0.3, -20))
	d1.tick(0.016)
	_check(e, d1._last_bus_warned, "v10: last-bus warning after 23:45 away from home")
	d1.on_slept()
	_check(e, state.flags["day1_done"] and not d1.active() and not d1.beacon.visible, "v10: sleeping completes FIRST DAY")
	_check(e, d1.signs.size() == 6, "v10: six wayfinding signposts")
	# clean up for the next suites
	for k in ["day1_step", "day1_done", "day1_finds", "has_phone"]:
		state.flags.erase(k)
	state.flags["couch_choice"] = keep_couch
	state.flags["credits"] = 0
	state.flags["credit_keys"] = []
	clock.day = keep_day
	clock.paused = false
	npc("Mara").release()
	player.stand_up(Vector3(2, 0.1, -1.5))

## v10 movement pass (Graphy 2's MOVEMENT_ANIMATION_PROPOSAL.md): gaits, double-tap sprint, skid,
## speed-matched clips, one-shots, root-motion turns, gestures and grips.
func _smoke_move(e: Array[String]) -> void:
	var p := player
	p.stand_up(Vector3(-30, 0.1, -1.5))
	p.yaw = 0.0
	await get_tree().physics_frame
	var gaits := {"walk": 1.5, "jog": 3.3, "sprint": 5.2}
	for g in gaits:
		p.set_gait(g)
		p.stand_up(Vector3(-30, 0.1, -1.5))
		Input.action_press("move_right")
		var wt := 0.0
		var top := 0.0
		while wt < 1.6:
			await get_tree().physics_frame
			wt += get_physics_process_delta_time()
			top = maxf(top, Vector2(p.velocity.x, p.velocity.z).length())
		Input.action_release("move_right")
		_mcheck(e, absf(top - float(gaits[g])) < 0.15, "move: %s reaches %.1f m/s (got %.2f)" % [g, gaits[g], top])
		if g == "sprint":
			p.log_moves.clear()
			var t2 := 0.0
			while t2 < 0.3:
				await get_tree().physics_frame
				t2 += get_physics_process_delta_time()
			_mcheck(e, ["skid"] in p.log_moves and p.skid_t > 0.0, "move: letting go of a sprint plays the run_stop skid")
			while t2 < 2.0 and Vector2(p.velocity.x, p.velocity.z).length() > 0.05:
				await get_tree().physics_frame
				t2 += get_physics_process_delta_time()
			_mcheck(e, t2 > 0.6 and t2 < 1.6, "move: the skid stops in about 0.9 s (%.2f s)" % t2)
		else:
			var t3 := 0.0
			while t3 < 1.0:
				await get_tree().physics_frame
				t3 += get_physics_process_delta_time()
	p.set_gait("")
	# sprint build-up: 3.3 -> 5.2 takes about half a second
	p.set_gait("sprint")
	p.stand_up(Vector3(-30, 0.1, -1.5))
	Input.action_press("move_right")
	var tb := 0.0
	var t_jog := -1.0
	var t_spr := -1.0
	while tb < 2.0 and t_spr < 0.0:
		await get_tree().physics_frame
		tb += get_physics_process_delta_time()
		var hs := Vector2(p.velocity.x, p.velocity.z).length()
		if t_jog < 0.0 and hs >= 3.29:
			t_jog = tb
		if hs >= 5.19:
			t_spr = tb
	Input.action_release("move_right")
	p.set_gait("")
	_mcheck(e, t_jog > 0.0 and t_spr - t_jog > 0.4 and t_spr - t_jog < 0.7, "move: sprint builds up over ~0.5 s (%.2f s)" % (t_spr - t_jog))
	for i in 70:
		await get_tree().physics_frame
	# clips on a real 3D model (headless can still load the glb)
	var cam := get_viewport().get_camera_3d()
	for h in ["jules", "mara"]:
		var hm := HeroModel.new()
		hm.hero = h
		hm.build()
		add_child(hm)
		hm.global_position = cam.global_position - cam.global_transform.basis.z * 3.0 if cam else Vector3.ZERO
		hm._lod()
		var ap: AnimationPlayer = hm._ap
		_mcheck(e, ap.get_animation(h + "_walk_start").loop_mode == Animation.LOOP_NONE and ap.get_animation(h + "_jog").loop_mode == Animation.LOOP_LINEAR, "move: %s one-shots play once, loops loop" % h)
		var pw := hm.pick_loop(1.5, "walk")
		var pj := hm.pick_loop(3.3, "jog")
		var ps := hm.pick_loop(5.2, "sprint")
		var npc_w := hm.pick_loop(1.6)
		_mcheck(e, npc_w[0] == "walk_brisk", "move: %s as an NPC at 1.6 m/s walks briskly (%s x%.2f)" % [h, npc_w[0], npc_w[1]])
		_mcheck(e, pw[0] == "walk_brisk" and pj[0] == "jog" and ps[0] == "sprint", "move: %s picks walk_brisk / jog / sprint (%s %s %s)" % [h, pw[0], pj[0], ps[0]])
		_mcheck(e, absf(pj[1] - 3.3 / float(hm.clip_speeds["jog"])) < 0.001 and absf(ps[1] - 5.2 / hm._loop_clip_speed("sprint")) < 0.001 and float(ps[1]) > 1.28, "move: %s playback = game speed / clip speed (jog x%.2f, sprint x%.2f)" % [h, pj[1], ps[1]])
		if h == "jules":
			# turn_r90 only turns ~81 degrees in the clip; scaled in code to the angle wanted
			hm.one_shot("turn_r90", 1.0, 0.0, -1.0, true, -90.0, 0.0)
			var yaw_sum := 0.0
			var g := 0
			while hm.shot != "" and g < 400:
				hm.animate(1.0 / 30.0, 0.0)
				yaw_sum += hm.root_yaw
				g += 1
			_mcheck(e, absf(absf(rad_to_deg(yaw_sum)) - 90.0) < 4.0 and hm.shot == "", "move: turn_r90 plays once and is finished to 90 deg in code (%.1f)" % rad_to_deg(yaw_sum))
			hm.set_costume_grips("zeus")
			_mcheck(e, hm.grip_r and not hm.grip_l and hm._grip_pose["r"].size() >= 10, "move: Zeus costume grips the bolt (%d finger bones)" % hm._grip_pose["r"].size())
			hm.play_gesture("Victory Pose")
			_mcheck(e, hm.shot == "zeus_raise", "move: Victory Pose in the Zeus costume plays zeus_raise")
			hm.stop_shot()
			hm.set_costume_grips("")
			hm.gesture_name = ""
			hm.play_gesture("Point & Laugh")
			_mcheck(e, hm.shot == "laugh", "move: Point & Laugh plays the laugh clip")
			hm.stop_shot()
			hm.gesture_name = ""
			hm._idle_t = 0.0
			var gi := 0
			while hm.shot == "" and gi < 600:
				hm.animate(1.0 / 30.0, 0.0)
				gi += 1
			_mcheck(e, hm.shot == "fidget_yawn" and gi / 30.0 >= 7.9 and gi / 30.0 <= 15.1, "move: fidget_yawn after %.1f s idle" % (gi / 30.0))
			hm.stop_shot()
			hm.talking = true
			hm.animate(1.0 / 30.0, 0.0)
			_mcheck(e, hm._clip == "jules_talk_explain", "move: talking plays talk_explain (%s)" % hm._clip)
			hm.mood = -0.8
			hm.animate(1.0 / 30.0, 0.0)
			_mcheck(e, hm._clip == "jules_talk_angry", "move: a grumpy talk plays talk_angry")
		hm.queue_free()
	p.stand_up(Vector3(2, 0.1, -1.5))
	var theo = npc("Theo* (3A)")
	_mcheck(e, all_spots.has("library_desk") and not theo.spots.has("library_desk"), "move: library_desk lives in town.spots, not Theo's default table")
	var merged: Dictionary = theo.spots.duplicate(true)
	for k in all_spots:
		if not merged.has(k):
			merged[k] = all_spots[k]
	_mcheck(e, merged.has("library_desk") and merged["library_desk"]["pos"] is Vector3, "move: hookup merge would give Theo library_desk")


func _mcheck(e: Array[String], ok: bool, msg: String) -> void:
	print("MOVE %s %s" % ["ok  " if ok else "FAIL", msg])
	_check(e, ok, msg)


## v10 cutscene player: JSON loads, panels play in order, inserts + SFX pop, the choice returns, Esc skips to it.
func _smoke_cutscene(e: Array[String]) -> void:
	var d := CutscenePlayer.load_data("moving_day")
	var panels: Array = d.get("panels", [])
	_mcheck(e, panels.size() == 3 and ResourceLoader.exists(String(d["dir"]) + String(panels[0]["tex"])), "cutscene: moving_day.json loads (%d panels, art found)" % panels.size())
	var cs := cutscenes
	cs.auto = true
	cs.auto_line_secs = 0.05
	cs.auto_choice = 1
	cs.log_events.clear()
	var c := await cs.play("moving_day")
	var kinds := cs.log_events.map(func(x: Array) -> String: return String(x[0]))
	var lines := kinds.count("line")
	_mcheck(e, c == 1 and kinds.count("panel") == 3 and lines == 15 and kinds.count("insert") == 2 and "sfx" in kinds and "choice_shown" in kinds and not cs.visible,
		"cutscene: plays 3 panels, %d lines, 2 inserts, THUNK, then the choice (got %d)" % [lines, c])
	cs.log_events.clear()
	cs.auto_line_secs = 3.0
	cs.auto_choice = 0
	get_tree().create_timer(1.0).timeout.connect(cs.skip)
	c = await cs.play("moving_day")
	kinds = cs.log_events.map(func(x: Array) -> String: return String(x[0]))
	_mcheck(e, c == 0 and "skip" in kinds and kinds.count("panel") == 2 and "choice_shown" in kinds, "cutscene: Esc skips straight to the choice panel (%s)" % str(kinds))
	cs.auto = false
	cs.auto_line_secs = -1.0
	beats.start_couch_choice(false)
	_mcheck(e, not beats.menu.is_open and player.frozen, "cutscene: the landing is set up silently behind the cutscene")
	player.frozen = false
	npc("Mara").release()
	npc("Theo* (3A)").release()
	npc("Mara").model.sitting = false
