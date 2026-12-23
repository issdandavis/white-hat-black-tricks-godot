class_name Dive
extends Node
## v8 Dives: a minimal first-person Dive with pixel avatars, gated by the Dive license.
## Training Room (TRAINEE), Pixel Arcade: Neon Joust (CADET), Aethermoor (FULL DIVER).
## Pulse tags only; tagged avatars de-res into pixel cubes. No gore. [E] logs out at any time.

const BASE := Vector3(9000, 0, 9000)
const WORLDS := {
	"training": {"title": "TRAINING ROOM · sim", "tier": 0, "secs": 60.0, "bots": 5, "speed": 0.7, "fire": false, "off": Vector3(0, 0, 0),
		"floor": Color(0.16, 0.18, 0.22), "line": Color(0.3, 0.95, 1.0), "bot": Color(0.55, 0.95, 1.0), "half": 14.0},
	"arcade": {"title": "PIXEL ARCADE: NEON JOUST", "tier": 1, "secs": 90.0, "bots": 7, "speed": 2.2, "fire": true, "off": Vector3(0, 0, 120),
		"floor": Color(0.08, 0.03, 0.14), "line": Color(1.0, 0.25, 0.8), "bot": Color(1.0, 0.85, 0.2), "half": 18.0},
	"aethermoor": {"title": "AETHERMOOR · full Dive", "tier": 2, "secs": 120.0, "bots": 8, "speed": 2.6, "fire": true, "off": Vector3(0, 0, 240),
		"floor": Color(0.18, 0.1, 0.3), "line": Color(1.0, 0.82, 0.35), "bot": Color(0.75, 0.55, 1.0), "half": 22.0},
	# v9: a CADET shooting round (three waves of drones + shield knights)
	"range": {"title": "SKYFORGE DRONE RANGE", "tier": 1, "secs": 75.0, "bots": 0, "speed": 2.0, "fire": true, "off": Vector3(0, 0, 360),
		"floor": Color(0.14, 0.09, 0.06), "line": Color(1.0, 0.55, 0.2), "bot": Color(0.4, 0.9, 1.0), "half": 20.0},
}
const ORDER := ["training", "arcade", "aethermoor", "range"]
# v9 shooting feel (see docs/research/shooting_and_outdoor_research.md)
const FOV_HIP := 78.0
const FOV_ADS := 50.0
const FIRE_GAP := 0.16           # seconds between pulses when the trigger is held
const SPREAD_HIP := 1.6          # degrees
const SPREAD_ADS := 0.25
const KICK_HIP := 0.022          # radians of view kick per pulse
const KICK_ADS := 0.012
const KICK_MAX := 0.12
const RECOVER := 9.0             # how fast the kick springs back (per second)
const ASSIST := {"training": 1.0, "arcade": 0.7, "range": 0.7, "aethermoor": 0.5}
const WAVE_SECS := 25.0
const GRADES := [[2600, "S · forge-master"], [1800, "A · knight-errant"], [1000, "B · squire"], [0, "C · enthusiastic apprentice"]]

var main: Node
var arenas := {}          # id -> Node3D
var pillars := {}         # id -> Array of [Vector2 center, radius]
var active := ""
var cam: Camera3D
var gun: Node3D
var pos := Vector3.ZERO   # eye position (world)
var yaw := 0.0
var pitch := 0.0
var t_left := 0.0
var score := 0
var hearts := 3
var bots: Array = []      # dicts: node, home, vel, alive, respawn, fire_t
var shots: Array = []     # enemy pulse orbs: node, vel, life
var bits: Array = []      # de-res cubes: node, vel, life
var beams: Array = []     # [node, life]
var _cool := 0.0
var _return_seat := Vector3.ZERO
var auto := false         # automation: aim and fire by itself
var auto_secs := -1.0     # automation: shorter run
var log_events: Array = []
var hud: CanvasLayer
var hud_top: Label
var hud_bot: Label
var hud_cross: Label
var flash: ColorRect
var _mouse := Vector2.ZERO
# v9 shooting feel state
var ads := false
var ads_t := 0.0                 # 0 = hip, 1 = fully aimed
var kick := 0.0                  # vertical view kick (radians)
var kick_yaw := 0.0
var heat := 0.0                  # builds up while holding fire
var _since_shot := 9.0
var _ads_snap := 0.0
var assist_on := true
var assist_slow := 1.0           # last frame's slowdown factor (for tests)
var points := 0
var streak := 0
var _streak_t := 0.0
var wave := -1
var hits := 0
var shots_fired := 0
var hud_marker: Label
var _marker_t := 0.0
var hud_pop: Label
var _pop_t := 0.0
var _rng := RandomNumberGenerator.new()
var melee: DiveMelee              # v11: Lampwell Threshold (dive_melee.gd), Bram's supervised floor
var _menu_ids: Array = []
var _sun_was := true
var _lw_exit := false

func setup(m: Node) -> Dive:
	main = m
	_rng.seed = 4242
	for id in ORDER:
		_build_arena(id)
	_build_hud()
	melee = DiveMelee.new()
	melee.name = "DiveMelee"
	add_child(melee)
	melee.setup(m)
	return self

# ------------------------------------------------------------------ menu at the rig (license gate)
func open_menu() -> void:
	var ac = main.academy
	var tier: int = ac.license_tier()
	var opts := []
	_menu_ids = []
	opts.append("Training Room sim · 60 s · pulse-tag practice knights  (TRAINEE ✔)")
	_menu_ids.append("training")
	if int(main.state.flags.get("story_day", 0)) >= 2:
		# v11: Bram's supervised exception (Day 2). Unlocks nothing else.
		var why := lampwell_gate()
		opts.append("Aethermoor · Floor 1: Lampwell Threshold (Bram's supervised floor)  " + ("(✔ supervised)" if why == "" else "(locked: %s)" % why))
		_menu_ids.append("lampwell")
	opts.append("Pixel Arcade: Neon Joust · 90 s  " + ("(CADET ✔)" if tier >= 1 else "(locked: CADET needs %d credits, you have %d)" % [ac.CADET_AT, ac.credits()]))
	_menu_ids.append("arcade")
	opts.append("Aethermoor · full Dive · 120 s  " + ("(FULL DIVER ✔)" if tier >= 2 else "(locked: FULL DIVER needs %d credits)" % ac.FULL_AT))
	_menu_ids.append("aethermoor")
	opts.append("Skyforge Drone Range · 75 s · 3 waves  " + ("(CADET ✔)" if tier >= 1 else "(locked: CADET needs %d credits)" % ac.CADET_AT))
	_menu_ids.append("range")
	opts.append("Spirewater League  (sophomores only, see you next year)")
	_menu_ids.append("spirewater")
	opts.append("Not now")
	_menu_ids.append("")
	ac._ask("dive", "RIG · Dive license: %s · %d credits" % [ac.license_name(), ac.credits()], opts)

## "" when Lampwell Threshold may start: Day 2+, >= 1 credit, and the morning class today.
const LW_OPEN_MIN := 17 * 60       # the evening Dive: Bram runs the supervised floor after 5 PM

func lampwell_gate(check_time := true) -> String:
	var ac = main.academy
	if int(main.state.flags.get("story_day", 0)) < 2:
		return "opens on Day 2"
	if ac.credits() < 1:
		return "needs 1 credit"
	if not ac.done_today("math98"):
		return "Bram wants you at the morning class first"
	if check_time and main.clock.minute < LW_OPEN_MIN:
		return "Bram's floor opens at 5:00 PM"
	if check_time and Needs.get_need(main.state, "energy") < float(Needs.LOW["energy"]):   # a wait (eat / sleep), not a lock for the day
		return "needs Energy 20 (eat something that didn't come from a headset, or sleep)"
	return ""

func on_choice(i: int) -> void:
	var ac = main.academy
	var tier: int = ac.license_tier()
	var id: String = _menu_ids[i] if i >= 0 and i < _menu_ids.size() else ""
	match id:
		"training":
			start("training")
		"lampwell":
			var why := lampwell_gate()
			if why == "":
				start_lampwell()
				var nv := Needs.values(main.state)
				if nv["hunger"] < 30.0 or nv["social"] < 20.0:   # core_loop.md: warn only
					main.toast("Bram: \"You look hollow. Floor's still yours, but eat something after.\" (Dive Focus %d)" % int(round(Needs.focus(main.state))))
			elif why.begins_with("needs Energy"):
				log_events.append(["gate", "lampwell", why])
				main.amb.play("res://audio/sfx/lab/lab_check_fail_soft.ogg")
				main.say("BRAM", "Nope. Energy's in the red. Eat something that didn't come from a headset, then come back. The floor isn't going anywhere. Neither are the candles.")
			else:
				log_events.append(["gate", "lampwell", why])
				main.amb.play("res://audio/sfx/lab/lab_check_fail_soft.ogg")
				main.say("BRAM", "Floor 1's my supervised exception, and the deal is: one credit, and you sat in the morning class. Right now it %s. Rules are rules. I wrote them, so I'm stuck with them too." % why.replace("needs", "needs").replace("Bram wants you at", "wants you at"))
		"arcade":
			if tier >= 1:
				start("arcade")
			else:
				_gate_line(ac.CADET_AT - ac.credits(), "CADET", "Neon Joust")
		"aethermoor":
			if tier >= 2:
				start("aethermoor")
			else:
				_gate_line(ac.FULL_AT - ac.credits(), "FULL DIVER", "Aethermoor")
		"range":
			if tier >= 1:
				start("range")
			else:
				_gate_line(ac.CADET_AT - ac.credits(), "CADET", "Skyforge Drone Range")
		"spirewater":
			main.say("BRAM", "Spirewater League is for sophomores. It has a waiting list, a mascot, and a lawyer. Next year, champ.")
			log_events.append(["gate", "spirewater"])
		_:
			pass

# ------------------------------------------------------------------ v11: Lampwell Threshold
var _clock_was_paused := false

func start_lampwell() -> void:
	active = "lampwell"
	_lw_exit = false
	log_events.append(["start", "lampwell"])
	main.state.flags["bram_floor1_ok"] = true
	_return_seat = main.player.global_position
	main.beats.mode = "dive"
	main.player.frozen = true
	main.player.model.sitting = true
	main.hud_clock.get_parent().visible = false
	_clock_was_paused = main.clock.paused
	main.clock.paused = true                # Lampwell is a flat 45 minutes, spent at log-out
	if main.clock.sun:
		_sun_was = main.clock.sun.visible
		main.clock.sun.visible = false      # the Dive has its own fixed false sun
	if main.outskirts and "visible" in main.outskirts:
		main.outskirts.visible = false
	melee.start()
	# Phase 1: Dive Focus = average of the four needs at log-in (needs.gd); nudges timings, never blocks
	var df := Needs.focus(main.state)
	var tm := Needs.dive_timings(df)
	melee.focus = df
	melee.parry_win = float(tm[0])
	melee.dodge_cd_extra = float(tm[1])
	log_events.append(["focus", "lampwell", int(round(df)), float(tm[0])])
	if not main.automation_on() and not TouchControls.is_active():   # Dec 10: no pointer capture with touch controls
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	main.amb.play("res://audio/sfx/lab/lab_hint_oracle.ogg")
	if melee.party():
		main.say("WREN*", "Rig two! Bram said I could tag along since, you know. The ID thing. I'll get the little candle guys. You get the big bell guy.")
	else:
		main.say("BRAM", "Supervised floor. Lampwell Threshold. Read the tells, parry late, dodge early. Three hearts, and [E] gets you out any time.")
	Meters.saw(main.state, "Bram", "Dive Lab. Signed off the supervised floor.")
	main.academy.refresh_dive_board()

const LOGOUT_HOLD_S := 0.5
var _lw_hold := 0.0

func request_lampwell_exit() -> void:
	if active != "lampwell" or _lw_exit:
		return
	_lw_exit = true
	melee.act = "exit"
	melee.act_t = 0.0

func _finish_lampwell(reason: String) -> void:
	var st: GameState = main.state
	var cleared: bool = melee.cleared
	log_events.append(["end", "lampwell", melee.stats["defeated"], reason, 0])
	log_events.append(["result", "lampwell", int(cleared), melee.stats["hits"], ""])
	st.flags["dives"] = int(st.flags.get("dives", 0)) + 1
	st.flags["lampwell_runs"] = int(st.flags.get("lampwell_runs", 0)) + 1
	melee.end()
	active = ""
	_lw_exit = false
	if main.clock.sun:
		main.clock.sun.visible = _sun_was
	if main.outskirts and "visible" in main.outskirts:
		main.outskirts.visible = true
	main.hud_clock.get_parent().visible = true
	main.player.camera.current = true
	main.player.frozen = false
	main.player.stand_up(_return_seat + Vector3(0, 0.1, 1.0))
	main.beats.mode = ""
	main.clock.paused = _clock_was_paused
	main.fade_flash()
	# log-out spends 45 minutes and 30 energy (core_loop.md v2, Lampwell)
	main.clock.advance(45.0)
	main.place_npcs()
	# Phase 1 Dive spend (core_loop.md): Energy -30, Hunger -15; clear Fun +15 (fail +5); party Social +10.
	# The 45 minutes themselves already decayed all four needs through Needs.tick (clock.advance above).
	Needs.apply(st, {"energy": -30.0, "hunger": -15.0, "fun": 15.0 if cleared else 5.0, "social": 10.0 if melee.party() else 0.0})
	NpcMemory.tag(st, "Bram", "lampwell_cleared" if cleared else "lampwell_failed")
	if melee.party():
		NpcMemory.tag(st, "Wren*", "party_dive")
	Meters.add_time(st, "Dive", 45.0)
	st.flags["last_dive"] = {"world": "lampwell", "cleared": cleared, "party": melee.party(), "minutes": 45}
	if not main.automation_on():
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	main.toast("Logged out of Lampwell Threshold · %s · %d defeated · %d parries · %d flicker-outs · -30 energy (+45 min)." % ["CLEARED" if cleared else reason, melee.stats["defeated"], melee.stats["parries"], melee.flickers])
	main.say("BRAM", "Supervised floor, logged. %s Nothing else unlocks, before you ask. Drink water." % ("Clean clear." if cleared else "You'll get it next time."))
	main.academy.refresh_dive_board()

func _gate_line(need: int, tier_name: String, world_name: String) -> void:
	log_events.append(["gate", world_name, need])
	main.amb.play("res://audio/sfx/lab/lab_check_fail_soft.ogg")
	var lines := [
		"Ah-ah. The rig says %s needs a %s license. You're %d credit%s short. Go to class, do the workshop, crack the Python lab. The rig will wait. The rig is very patient. The rig is a chair.",
		"%s is locked for first-years until %s. %d more credit%s. Even Hermes had to do the delivery training. Twice.",
	]
	var l: String = lines[main.clock.day % 2]
	main.say("BRAM", l % [world_name, tier_name, need, "" if need == 1 else "s"])
	main.toast("%s locked · %d more credit%s (classes, workshop, Python lab, hearing). Try 'license' on CampusOS." % [world_name, need, "" if need == 1 else "s"])

# ------------------------------------------------------------------ arenas
func _arena_origin(id: String) -> Vector3:
	return BASE + WORLDS[id]["off"]

func _build_arena(id: String) -> void:
	var w = main.world
	var d: Dictionary = WORLDS[id]
	var r := Node3D.new()
	r.name = "Dive_" + id
	r.position = _arena_origin(id)
	r.visible = false
	main.add_child(r)
	arenas[id] = r
	pillars[id] = []
	var h: float = d["half"]
	var line: Color = d["line"]
	w.box(r, Vector3(h * 2, 0.2, h * 2), Vector3(0, -0.1, 0), d["floor"], false)
	# glowing grid
	var n := int(h / 2.0)
	for k in range(-n, n + 1):
		w.box(r, Vector3(h * 2, 0.02, 0.05), Vector3(0, 0.01, k * 2.0), line, false, 1.6)
		w.box(r, Vector3(0.05, 0.02, h * 2), Vector3(k * 2.0, 0.01, 0), line, false, 1.6)
	# rim walls (pixel blocks)
	for side in 4:
		for k in range(-n, n + 1):
			var hh := 1.0 + float((k * 7 + side * 3) % 4) * 0.5
			var p := Vector3(k * 2.0, hh * 0.5, h) if side == 0 else (Vector3(k * 2.0, hh * 0.5, -h) if side == 1 else (Vector3(h, hh * 0.5, k * 2.0) if side == 2 else Vector3(-h, hh * 0.5, k * 2.0)))
			w.box(r, Vector3(2.0, hh, 2.0), p, d["floor"].lightened(0.25), false, 0.0)
			w.box(r, Vector3(2.02, 0.08, 2.02), p + Vector3(0, hh * 0.5, 0), line, false, 2.0)
	# cover pillars
	var pc := [Vector2(-5, -4), Vector2(5, -4), Vector2(0, 3), Vector2(-8, 6), Vector2(8, 6), Vector2(0, -10)]
	for c in pc:
		var sc: float = h / 14.0
		var cp := Vector2(c.x * sc, c.y * sc)
		w.box(r, Vector3(1.6, 2.6, 1.6), Vector3(cp.x, 1.3, cp.y), d["floor"].lightened(0.35), false)
		w.box(r, Vector3(1.64, 0.1, 1.64), Vector3(cp.x, 2.6, cp.y), line, false, 2.0)
		pillars[id].append([cp, 1.2])
	var sun := OmniLight3D.new()
	sun.position = Vector3(0, 9, 0)
	sun.omni_range = h * 2.4
	sun.light_energy = 1.6
	sun.light_color = line.lerp(Color.WHITE, 0.6)
	r.add_child(sun)
	match id:
		"training":
			w.make_sign(r, "TRAINING ROOM · SIM\npulse-tag the practice knights · nobody gets hurt", Vector3(0, 4.2, -h + 0.4), line, 40, 0.0)
			w.make_sign(r, "[E] LOG OUT · ALWAYS", Vector3(-h + 0.4, 3.4, 0), Color(1, 1, 1), 34, PI / 2)
		"arcade":
			w.make_sign(r, "PIXEL ARCADE · NEON JOUST\nINSERT COIN (just kidding, it's free)", Vector3(0, 5.0, -h + 0.4), line, 48, 0.0)
			for k in 6:
				w.box(r, Vector3(0.8, 0.8, 0.8), Vector3(-10 + k * 4, 7 + (k % 2), -6), [Color(1, 0.2, 0.6), Color(0.2, 1, 0.9), Color(1, 0.9, 0.2)][k % 3], false, 2.2)
		"range":
			w.make_sign(r, "SKYFORGE DRONE RANGE\nHephaestus Industries test floor · drones get reassembled", Vector3(0, 5.2, -h + 0.4), line, 46, 0.0)
			w.make_sign(r, "RIGHT MOUSE: aim · HOLD CLICK: pulse · [E] LOG OUT", Vector3(h - 0.4, 3.0, 0), Color(1, 0.9, 0.7), 30, -PI / 2)
			for k in 4:
				var ax := -12.0 + k * 8.0
				w.box(r, Vector3(1.4, 0.7, 0.8), Vector3(ax, 0.35, -h + 3), Color(0.25, 0.22, 0.22), false)   # anvils
				w.box(r, Vector3(2.0, 0.25, 0.9), Vector3(ax, 0.82, -h + 3), Color(0.35, 0.3, 0.3), false)
				w.cyl(r, 0.5, 0.1, Vector3(ax, 0.98, -h + 3), Color(1.0, 0.5, 0.15), false, 3.0)
			for k in 5:
				w.cyl(r, 0.9, 0.4, Vector3(-14 + k * 7, 7.5 + (k % 2), -10 + (k % 3) * 6), Color(1.0, 0.55, 0.2), false, 1.6)   # floating forge braziers
		"aethermoor":
			# violet/gold aurora + floating shelves + Polly the raven at the lobby
			for k in 5:
				var a: Node3D = w.box(r, Vector3(46, 4, 0.1), Vector3(0, 14 + k * 1.6, -24 - k * 2), Color(0.55, 0.3, 1.0).lerp(Color(1.0, 0.8, 0.3), k / 4.0), false, 1.4)
				a.rotation.x = 0.3
			for k in 8:
				var sp := Vector3(-16 + k * 4.5, 5.5 + (k % 3) * 1.4, -14 + (k % 2) * 26)
				w.box(r, Vector3(3.0, 0.15, 0.7), sp, Color(0.35, 0.22, 0.14), false)
				for b in 6:
					w.box(r, Vector3(0.18, 0.5, 0.45), sp + Vector3(-1.2 + b * 0.45, 0.33, 0), [Color(0.9, 0.3, 0.3), Color(0.3, 0.5, 0.95), Color(0.95, 0.8, 0.3), Color(0.4, 0.8, 0.5)][(b + k) % 4], false, 0.4)
			var lobby := Vector3(0, 0, h - 4)
			w.box(r, Vector3(6, 0.1, 4), lobby + Vector3(0, 0.03, 0), Color(1.0, 0.8, 0.35), false, 0.8)
			var polly := Node3D.new()
			polly.position = lobby + Vector3(2.2, 1.6, -0.5)
			r.add_child(polly)
			w.box(polly, Vector3(0.35, 0.3, 0.5), Vector3.ZERO, Color(0.05, 0.05, 0.08), false)
			w.box(polly, Vector3(0.25, 0.25, 0.25), Vector3(0, 0.22, -0.22), Color(0.05, 0.05, 0.08), false)
			w.box(polly, Vector3(0.06, 0.06, 0.16), Vector3(0, 0.2, -0.4), Color(1.0, 0.8, 0.3), false, 0.6)
			w.box(polly, Vector3(0.05, 0.05, 0.02), Vector3(0.08, 0.27, -0.35), Color(1.0, 0.85, 0.3), false, 3.0)
			w.make_sign(r, "POLLY · lobby guide", lobby + Vector3(2.2, 2.4, -0.5), Color(1.0, 0.85, 0.4), 22, 0.0)
			w.make_sign(r, "AETHERMOOR\nKO · AV · RU · CA · UM · DR", Vector3(0, 6.0, -h + 0.4), Color(1.0, 0.85, 0.4), 56, 0.0)

func _make_drone() -> Node3D:
	var w = main.world
	var b := Node3D.new()
	w.sphere(b, 0.38, Vector3.ZERO, Color(0.85, 0.88, 0.95), 0.4)
	w.box(b, Vector3(1.3, 0.05, 0.12), Vector3(0, 0.1, 0), Color(0.3, 0.32, 0.4), false)
	w.box(b, Vector3(0.12, 0.05, 1.3), Vector3(0, 0.1, 0), Color(0.3, 0.32, 0.4), false)
	w.box(b, Vector3(0.22, 0.12, 0.06), Vector3(0, 0.02, -0.36), Color(0.3, 1.0, 1.0), false, 3.0)
	for c in [Vector3(0.6, 0.16, 0), Vector3(-0.6, 0.16, 0), Vector3(0, 0.16, 0.6), Vector3(0, 0.16, -0.6)]:
		w.cyl(b, 0.22, 0.02, c, Color(1, 1, 1, 0.6), false, 0.6)
	return b

func _make_shield(b: Node3D) -> Node3D:
	var sh: Node3D = main.world.sphere(b, 0.85, Vector3(0, 1.15, 0), Color(0.5, 0.9, 1.0), 1.2)
	var mi := sh as MeshInstance3D
	if mi:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.5, 0.9, 1.0, 0.22)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.emission_enabled = true
		m.emission = Color(0.4, 0.8, 1.0)
		m.emission_energy_multiplier = 0.6
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return sh

func _add_bot(kind: String, p: Vector3) -> void:
	var r: Node3D = arenas[active]
	var n: Node3D = _make_drone() if kind == "drone" else _make_bot(active)
	r.add_child(n)
	n.position = p
	var hp := 1
	var sh: Node3D = null
	if kind == "shield" or (active == "aethermoor" and _rng.randf() < 0.4):
		hp = 2
		sh = _make_shield(n)
	bots.append({"node": n, "vel": Vector3.ZERO, "alive": true, "respawn": 0.0, "fire_t": _rng.randf_range(2.0, 4.0),
		"turn": _rng.randf_range(0.5, 2.0), "hp": hp, "shield": sh, "fly": kind == "drone", "base_y": p.y,
		"h": 0.0 if kind == "drone" else 1.2, "kind": kind, "flash": 0.0, "phase": _rng.randf() * TAU})

func _spawn_wave(i: int) -> void:
	wave = i
	var h: float = WORLDS[active]["half"]
	var plan: Array = [[5, 0], [4, 3], [6, 3]][clampi(i, 0, 2)]
	for k in int(plan[0]):
		_add_bot("drone", Vector3(_rng.randf_range(-h + 4, h - 4), _rng.randf_range(2.4, 5.0), _rng.randf_range(-h + 4, 2.0)))
	for k in int(plan[1]):
		_add_bot("shield", Vector3(_rng.randf_range(-h + 4, h - 4), 0, _rng.randf_range(-h + 4, -2.0)))
	_pop("WAVE %d" % (i + 1), Color(1.0, 0.7, 0.3))
	if i > 0:
		main.amb.play("res://audio/sfx/lab/lab_hint_oracle.ogg")

func _make_bot(id: String) -> Node3D:
	var w = main.world
	var c: Color = WORLDS[id]["bot"]
	var b := Node3D.new()
	w.box(b, Vector3(0.6, 0.7, 0.35), Vector3(0, 1.05, 0), c, false, 1.0)
	w.box(b, Vector3(0.42, 0.42, 0.42), Vector3(0, 1.66, 0), c.lightened(0.3), false, 1.2)
	w.box(b, Vector3(0.3, 0.08, 0.05), Vector3(0, 1.7, -0.22), Color(0.05, 0.05, 0.1), false)
	w.box(b, Vector3(0.18, 0.6, 0.2), Vector3(-0.16, 0.38, 0), c.darkened(0.3), false, 0.6)
	w.box(b, Vector3(0.18, 0.6, 0.2), Vector3(0.16, 0.38, 0), c.darkened(0.3), false, 0.6)
	w.box(b, Vector3(0.14, 0.55, 0.14), Vector3(-0.42, 1.05, 0), c.darkened(0.2), false, 0.6)
	w.box(b, Vector3(0.14, 0.55, 0.14), Vector3(0.42, 1.05, 0), c.darkened(0.2), false, 0.6)
	if id != "training":
		w.box(b, Vector3(0.06, 0.06, 1.1), Vector3(0.42, 1.0, -0.5), Color(1, 1, 1), false, 2.0)  # lance / pulse staff
	else:
		w.box(b, Vector3(0.5, 0.12, 0.5), Vector3(0, 1.95, 0), Color(0.85, 0.85, 0.9), false, 0.3)  # practice helmet plume base
	return b

# ------------------------------------------------------------------ start / end
func start(id: String) -> void:
	var d: Dictionary = WORLDS[id]
	var ac = main.academy
	active = id
	log_events.append(["start", id])
	_return_seat = main.player.global_position
	main.fade_flash()
	main.beats.mode = "dive"
	main.player.frozen = true
	main.player.model.sitting = true
	var r: Node3D = arenas[id]
	r.visible = true
	var h: float = d["half"]
	pos = r.position + Vector3(0, 1.6, h - 4.0)
	yaw = 0.0
	pitch = 0.0
	t_left = auto_secs if auto_secs > 0.0 else float(d["secs"])
	score = 0
	points = 0
	streak = 0
	hits = 0
	shots_fired = 0
	hearts = 3
	ads = false
	ads_t = 0.0
	kick = 0.0
	kick_yaw = 0.0
	heat = 0.0
	wave = -1
	_clear()
	for k in int(d["bots"]):
		_add_bot("knight", Vector3(_rng.randf_range(-h + 3, h - 3), 0, _rng.randf_range(-h + 3, h * 0.2)))
	if id == "range":
		_spawn_wave(0)
	if cam == null:
		cam = Camera3D.new()
		cam.name = "DiveCam"
		cam.fov = 78.0
		cam.far = 400.0
		main.add_child(cam)
		gun = Node3D.new()
		cam.add_child(gun)
		main.world.box(gun, Vector3(0.045, 0.06, 0.32), Vector3(0.24, -0.2, -0.5), Color(0.22, 0.24, 0.3), false, 0.0)
		main.world.box(gun, Vector3(0.05, 0.035, 0.12), Vector3(0.24, -0.16, -0.46), Color(0.3, 1.0, 1.0), false, 2.0)
		main.world.box(gun, Vector3(0.03, 0.03, 0.03), Vector3(0.24, -0.19, -0.68), Color(0.3, 1.0, 1.0), false, 3.0)
	cam.environment = _env(id)
	cam.current = true
	_place_cam()
	hud.visible = true
	main.hud_clock.get_parent().visible = false
	if not auto and not main.automation_on() and not TouchControls.is_active():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	main.amb.play("res://audio/sfx/lab/lab_hint_oracle.ogg")
	match id:
		"training":
			main.say("SIM", "Welcome, first-year. Practice knights ahead. Click or F to pulse-tag. They de-res, they respawn, they don't mind. [E] logs out any time.")
		"arcade":
			main.say("ARCADE", "NEON JOUST! The knights pulse back. Getting tagged costs points, not feelings. Joust fair.")
		"range":
			main.say("FORGE-BOT", "Welcome to the Skyforge test floor! Three waves. Right mouse to aim, hold click to pulse. Drones go pop, shield knights need two. Everything gets reassembled, even your pride.")
		"aethermoor":
			main.say("POLLY", "Caw. Welcome to Aethermoor. I'm Polly, I only exist for this match, so make it a good one. Three hearts. Flicker out and you're back here at the lobby. Mind the shelves, they float.")
	ac.refresh_dive_board()

var _envs := {}
func _env(id: String) -> Environment:
	if _envs.has(id):
		return _envs[id]
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = {"training": Color(0.05, 0.07, 0.1), "arcade": Color(0.06, 0.01, 0.1), "aethermoor": Color(0.1, 0.05, 0.2), "range": Color(0.09, 0.05, 0.04)}[id]
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = {"training": Color(0.55, 0.65, 0.75), "arcade": Color(0.6, 0.4, 0.7), "aethermoor": Color(0.65, 0.5, 0.85), "range": Color(0.75, 0.6, 0.5)}[id]
	e.ambient_light_energy = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.glow_enabled = true
	e.glow_intensity = 0.9
	e.glow_bloom = 0.08
	e.fog_enabled = true
	e.fog_light_color = e.background_color.lightened(0.15)
	e.fog_density = 0.012
	_envs[id] = e
	return e

func _clear() -> void:
	for b in bots:
		b["node"].queue_free()
	for s in shots:
		s["node"].queue_free()
	for b in bits:
		b["node"].queue_free()
	for b in beams:
		b[0].queue_free()
	bots.clear()
	shots.clear()
	bits.clear()
	beams.clear()

func log_out(reason := "log out") -> void:
	if active == "":
		return
	if active == "lampwell":
		_finish_lampwell(reason)
		return
	var id := active
	var ac = main.academy
	log_events.append(["end", id, score, reason, points])
	main.state.flags["dives"] = int(main.state.flags.get("dives", 0)) + 1
	var best: Dictionary = main.state.flags.get("dive_best", {})
	var prev := int(best.get(id, 0))
	if points > prev:
		best[id] = points
	main.state.flags["dive_best"] = best
	_clear()
	arenas[id].visible = false
	active = ""
	hud.visible = false
	main.hud_clock.get_parent().visible = true
	main.player.camera.current = true
	main.player.frozen = false
	main.player.stand_up(_return_seat + Vector3(0, 0.1, 1.0))
	main.beats.mode = ""
	main.fade_flash()
	main.clock.advance(15.0)
	Meters.add_time(main.state, "Dive", 15.0)
	Needs.apply(main.state, SmartObjects.OFFERS["rig"][0]["needs"])     # Phase 1: Fun +15, Energy -10
	NpcMemory.tag(main.state, "Bram", "dive_run")
	Meters.saw(main.state, "Bram", "Dive Lab. The %s." % WORLDS[id]["title"].split(" · ")[0].capitalize())
	if not main.automation_on():
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var tail := " New best!" if points > prev else ""
	var acc := 0 if shots_fired == 0 else int(round(100.0 * hits / shots_fired))
	var grade := ""
	if id == "range":
		for g in GRADES:
			if points >= int(g[0]):
				grade = " · grade " + str(g[1])
				break
	log_events.append(["result", id, points, acc, grade])
	main.toast("Logged out of %s · %s · %d tags · %d pts · %d%% on target%s.%s (+15 min)" % [WORLDS[id]["title"], reason, score, points, acc, grade, tail])
	main.say("BRAM", ["Welcome back. Pupils look fine. Mostly pupil-shaped.", "Back already? Drink some water. Real water. Not sim water.", "Nice run. Rig %d says hi. Rig %d is shy." % [(score % 4) + 1, ((score + 1) % 4) + 1]][score % 3])
	ac.refresh_dive_board()

# ------------------------------------------------------------------ the run
func _unhandled_input(event: InputEvent) -> void:
	if active == "" or active == "lampwell":
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse += event.relative
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		set_ads(not ads)
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_fire()

func set_ads(on: bool) -> void:
	if on and not ads:
		_ads_snap = 0.18
	ads = on

func _place_cam() -> void:
	cam.global_position = pos
	cam.rotation = Vector3(pitch + kick, yaw + kick_yaw, 0)
	cam.fov = lerpf(FOV_HIP, FOV_ADS, ads_t)
	if gun:
		gun.position = Vector3(-0.24 * ads_t, -0.07 * ads_t, 0.04 * clampf(kick / KICK_MAX, 0.0, 1.0))

func _process(delta: float) -> void:
	if active == "":
		return
	if active == "lampwell":
		melee.step(delta)
		# Dec 9 controls: log out is a 0.5 s hold (E / pad Y) so a mis-tap never ends the floor, and pad X
		# (interact in town) is the sword's light attack here
		if Input.is_action_pressed("dive_logout") and not main.automation_on():
			_lw_hold += delta
			if _lw_hold >= LOGOUT_HOLD_S:
				request_lampwell_exit()
		else:
			_lw_hold = 0.0
		if _lw_exit and melee.act_t >= 1.6:
			log_out("log out")
		return
	var d: Dictionary = WORLDS[active]
	var r: Node3D = arenas[active]
	var h: float = d["half"]
	t_left -= delta
	_cool -= delta
	_since_shot += delta
	_ads_snap -= delta
	# ADS (right mouse / Q), eased
	if Input.is_action_just_pressed("board"):
		set_ads(not ads)
	ads_t = move_toward(ads_t, 1.0 if ads else 0.0, delta * 7.0)
	# look, slowed by ADS and by the aim-assist "sticky" zone near a target
	var look := Vector2(_mouse.x * 0.0035, _mouse.y * 0.003)
	look += Vector2(Input.get_axis("cam_left", "cam_right") * 2.4, -Input.get_axis("cam_down", "cam_up") * 1.6) * delta
	_mouse = Vector2.ZERO
	var sens := lerpf(1.0, 0.55, ads_t)
	var tgt = _assist_target()
	assist_slow = 1.0
	if tgt != null and assist_on:
		assist_slow = lerpf(1.0, 0.55, float(ASSIST.get(active, 0.6)))
	yaw -= look.x * sens * assist_slow
	pitch = clampf(pitch - look.y * sens * assist_slow, -1.1, 1.0)
	# gentle pull toward the target while you're aiming, or right after you snap into ADS
	if tgt != null and assist_on and (look.length() > 0.0005 or _ads_snap > 0.0):
		_assist_pull(tgt, delta)
	# recoil springs back once you stop firing
	if _since_shot > 0.1:
		kick = move_toward(kick, 0.0, (absf(kick) * RECOVER + 0.02) * delta)
		kick_yaw = move_toward(kick_yaw, 0.0, (absf(kick_yaw) * RECOVER + 0.01) * delta)
		heat = move_toward(heat, 0.0, delta * 2.5)
	_streak_t -= delta
	if _streak_t <= 0.0:
		streak = 0
	_marker_t -= delta
	hud_marker.modulate.a = clampf(_marker_t / 0.14, 0.0, 1.0)
	hud_marker.scale = Vector2.ONE * (1.0 + maxf(0.0, _marker_t) * 2.0)
	_pop_t -= delta
	hud_pop.modulate.a = clampf(_pop_t / 0.4, 0.0, 1.0)
	hud_cross.text = "·" if ads_t > 0.5 else "+"
	if active == "range":
		var alive := 0
		for b in bots:
			if b["alive"]:
				alive += 1
		var want := int((float(d["secs"]) - t_left) / WAVE_SECS)
		if (alive == 0 or want > wave) and wave < 2:
			if alive == 0:
				var bonus := int(maxf(0.0, (wave + 1) * WAVE_SECS - (float(d["secs"]) - t_left)) * 10.0)
				if bonus > 0:
					points += bonus
					_pop("WAVE CLEAR +%d" % bonus, Color(1.0, 0.9, 0.4))
			_spawn_wave(wave + 1)
	# move
	var inp := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if auto:
		inp = _auto_play(delta)
	var fwd := Vector3(-sin(yaw), 0, -cos(yaw))
	var right := Vector3(cos(yaw), 0, -sin(yaw))
	var spd := 6.5 if Input.is_action_pressed("run") else 4.5
	pos += (right * inp.x - fwd * inp.y) * spd * delta
	var lp := pos - r.position
	lp.x = clampf(lp.x, -h + 1.4, h - 1.4)
	lp.z = clampf(lp.z, -h + 1.4, h - 1.4)
	for pc in pillars[active]:
		var v: Vector2 = Vector2(lp.x, lp.z) - pc[0]
		if v.length() < pc[1]:
			v = v.normalized() * pc[1]
			lp.x = pc[0].x + v.x
			lp.z = pc[0].y + v.y
	pos = r.position + Vector3(lp.x, 1.6, lp.z)
	_place_cam()
	if Input.is_action_just_pressed("interact"):
		log_out("logged out")
		return
	if Input.is_action_pressed("punch") or (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)):
		_fire()
	_tick_bots(delta, d, r)
	_tick_fx(delta)
	_update_hud()
	if t_left <= 0.0:
		log_out("time")
		return
	if hearts <= 0:
		log_out("flickered out (3 tags)")

func _auto_play(delta: float) -> Vector2:
	var best = null
	var bd := 1e9
	for b in bots:
		if b["alive"]:
			var dd: float = b["node"].global_position.distance_to(pos)
			if dd < bd:
				bd = dd
				best = b
	if best == null:
		return Vector2(0.3, 0)
	set_ads(bd > 10.0)
	var to: Vector3 = best["node"].global_position + Vector3(0, best["h"], 0) - pos
	var want := atan2(-to.x, -to.z)
	var wp := atan2(to.y, Vector2(to.x, to.z).length())
	yaw = lerp_angle(yaw, want, minf(1.0, delta * 5.0))
	pitch = lerpf(pitch, wp - kick * 0.8, minf(1.0, delta * 5.0))
	if absf(angle_difference(yaw, want)) < 0.05 and _cool <= 0.0:
		_fire()
	return Vector2(sin(SimTime.now_ms() * 0.001) * 0.6, -0.4 if bd > 9.0 else 0.25)

## Aim assist: the living target closest to the crosshair inside a small cone (wider at the hip).
func _assist_target():
	if cam == null:
		return null
	var dir := -cam.global_transform.basis.z
	var cone := deg_to_rad(lerpf(6.0, 4.0, ads_t))
	var best = null
	var ba := cone
	for b in bots:
		if not b["alive"]:
			continue
		var to: Vector3 = b["node"].global_position + Vector3(0, b["h"], 0) - pos
		if to.length() > 45.0:
			continue
		var a := dir.angle_to(to)
		if a < ba:
			ba = a
			best = b
	return best

func _assist_pull(b: Dictionary, delta: float) -> void:
	var to: Vector3 = b["node"].global_position + Vector3(0, b["h"], 0) - pos
	var want_yaw := atan2(-to.x, -to.z) - kick_yaw
	var want_pitch := atan2(to.y, Vector2(to.x, to.z).length()) - kick
	var k := float(ASSIST.get(active, 0.6)) * lerpf(0.9, 1.6, ads_t) * delta
	if _ads_snap > 0.0:
		k *= 3.0
	yaw += clampf(angle_difference(yaw, want_yaw), -k, k) * 0.6
	pitch += clampf(want_pitch - pitch, -k, k) * 0.6

func _fire() -> void:
	if _cool > 0.0 or active == "":
		return
	_cool = FIRE_GAP
	_since_shot = 0.0
	shots_fired += 1
	# shots go exactly where the (kicked) crosshair points, plus a small spread
	var dir := -cam.global_transform.basis.z
	var spread := deg_to_rad(lerpf(SPREAD_HIP, SPREAD_ADS, ads_t) + heat * 0.8)
	var side := cam.global_transform.basis.x
	var up := cam.global_transform.basis.y
	dir = (dir + side * _rng.randf_range(-spread, spread) + up * _rng.randf_range(-spread, spread)).normalized()
	var hit = null
	var hit_d := 60.0
	for b in bots:
		if not b["alive"]:
			continue
		var c: Vector3 = b["node"].global_position + Vector3(0, b["h"], 0)
		var to := c - pos
		var along := to.dot(dir)
		if along <= 0.0 or along > hit_d:
			continue
		var miss := (to - dir * along).length()
		if miss < (0.55 if b["fly"] else 0.75):
			hit = b
			hit_d = along
	var end := pos + dir * hit_d
	_beam(cam.global_transform * gun.transform * Vector3(0.24, -0.19, -0.7), end)
	main.amb.play("res://audio/ui_blip.wav")
	# recoil: kick up + a little sideways, building with sustained fire, capped
	var kk := lerpf(KICK_HIP, KICK_ADS, ads_t) * (1.0 + heat * 0.5)
	kick = minf(KICK_MAX, kick + kk)
	kick_yaw = clampf(kick_yaw + _rng.randf_range(-1.0, 1.0) * kk * 0.3, -0.04, 0.04)
	heat = minf(1.5, heat + 0.12)
	if hit:
		hits += 1
		hit["hp"] -= 1
		hit["flash"] = 0.12
		if hit["hp"] > 0:
			# shield pops first: a hit you can see on the target, not just the HUD
			if hit["shield"]:
				hit["shield"].queue_free()
				hit["shield"] = null
			_deres(hit["node"].global_position + Vector3(0, hit["h"], 0), Color(0.5, 0.9, 1.0), 6)
			_marker(false)
			points += 25
			return
		_deres(hit["node"].global_position + Vector3(0, hit["h"], 0), WORLDS[active]["bot"])
		hit["alive"] = false
		hit["node"].visible = false
		hit["respawn"] = 2.2
		score += 1
		streak = mini(streak + 1, 8)
		_streak_t = 2.5
		var mult := 1 + mini(streak - 1, 3)
		points += (120 if hit["kind"] == "shield" else 100) * mult
		_marker(true)
		if mult >= 3:
			_pop("STREAK x%d" % mult, Color(1.0, 0.8, 0.3))
		log_events.append(["tag", score])

func _beam(a: Vector3, b: Vector3) -> void:
	var m := MeshInstance3D.new()
	var bm := BoxMesh.new()
	var len := a.distance_to(b)
	bm.size = Vector3(0.04, 0.04, len)
	m.mesh = bm
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.4, 1.0, 1.0)
	m.material_override = mat
	main.add_child(m)
	m.global_position = (a + b) * 0.5
	if len > 0.01:
		m.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)
	beams.append([m, 0.09])

func _deres(p: Vector3, c: Color, count := 18) -> void:
	var w = main.world
	for k in count:
		var n: Node3D = w.box(main, Vector3(0.14, 0.14, 0.14), p + Vector3(_rng.randf_range(-0.3, 0.3), _rng.randf_range(-0.6, 0.6), _rng.randf_range(-0.2, 0.2)), c.lerp(Color.WHITE, _rng.randf() * 0.5), false, 2.5)
		bits.append({"node": n, "vel": Vector3(_rng.randf_range(-2.5, 2.5), _rng.randf_range(1.0, 4.5), _rng.randf_range(-2.5, 2.5)), "life": 0.9})

func _tick_bots(delta: float, d: Dictionary, r: Node3D) -> void:
	var h: float = d["half"]
	for b in bots:
		var n: Node3D = b["node"]
		if not b["alive"]:
			if active == "range":
				continue
			b["respawn"] -= delta
			if b["respawn"] <= 0.0:
				b["hp"] = 1
				if b["kind"] == "shield" and b["shield"] == null:
					b["hp"] = 2
					b["shield"] = _make_shield(n)
				b["alive"] = true
				n.visible = true
				n.position = Vector3(_rng.randf_range(-h + 3, h - 3), 0, _rng.randf_range(-h + 3, 0))
			continue
		b["turn"] -= delta
		if b["turn"] <= 0.0:
			b["turn"] = _rng.randf_range(0.8, 2.4)
			var a := _rng.randf() * TAU
			b["vel"] = Vector3(cos(a), 0, sin(a)) * float(d["speed"]) * _rng.randf_range(0.5, 1.0)
		n.position += b["vel"] * delta
		if absf(n.position.x) > h - 2 or absf(n.position.z) > h - 2:
			b["vel"] = -b["vel"]
			n.position.x = clampf(n.position.x, -h + 2, h - 2)
			n.position.z = clampf(n.position.z, -h + 2, h - 2)
		var to := pos - n.global_position
		n.rotation.y = atan2(-to.x, -to.z)
		if b["fly"]:
			b["phase"] += delta * 1.7
			n.position.y = b["base_y"] + sin(b["phase"]) * 0.8
		else:
			n.position.y = absf(sin(SimTime.ms * 0.004 + n.position.x)) * 0.12   # sim clock, not wall clock (replay determinism, Dec 9)
		if b["flash"] > 0.0:
			b["flash"] -= delta
			n.scale = Vector3.ONE * (1.0 + b["flash"] * 1.2)
		else:
			n.scale = Vector3.ONE
		if d["fire"]:
			b["fire_t"] -= delta
			if b["fire_t"] <= 0.0 and shots.size() < 3 and to.length() < 26.0:
				b["fire_t"] = _rng.randf_range(2.5, 4.5)
				var o: Node3D = main.world.sphere(main, 0.16, n.global_position + Vector3(0, b["h"], 0), Color(1.0, 0.45, 0.2) if active != "aethermoor" else Color(1.0, 0.85, 0.3), 3.0)
				var aim := (pos + Vector3(0, -0.2, 0) - o.global_position).normalized()
				shots.append({"node": o, "vel": aim * 7.0, "life": 5.0})

func _tick_fx(delta: float) -> void:
	for s in shots.duplicate():
		s["node"].global_position += s["vel"] * delta
		s["life"] -= delta
		if s["node"].global_position.distance_to(pos) < 0.6:
			_got_tagged()
			s["life"] = 0.0
		if s["life"] <= 0.0:
			s["node"].queue_free()
			shots.erase(s)
	for b in bits.duplicate():
		b["vel"].y -= 9.0 * delta
		b["node"].global_position += b["vel"] * delta
		b["life"] -= delta
		b["node"].scale = Vector3.ONE * maxf(0.05, b["life"] / 0.9)
		if b["life"] <= 0.0:
			b["node"].queue_free()
			bits.erase(b)
	for bm in beams.duplicate():
		bm[1] -= delta
		if bm[1] <= 0.0:
			bm[0].queue_free()
			beams.erase(bm)
	flash.color.a = maxf(0.0, flash.color.a - delta * 1.6)

func _got_tagged() -> void:
	log_events.append(["tagged", active])
	flash.color = Color(1.0, 0.85, 0.4, 0.55) if active == "aethermoor" else Color(1.0, 0.3, 0.7, 0.45)
	main.amb.play("res://audio/sfx/lab/lab_offline_deflate.ogg")
	if active == "aethermoor":
		hearts -= 1
		var r: Node3D = arenas[active]
		pos = r.position + Vector3(0, 1.6, float(WORLDS[active]["half"]) - 4.0)
		if hearts > 0:
			main.say("POLLY", ["Flicker! Back at the lobby. Heartbeat's fine. Caw.", "You de-res'd beautifully. Ten out of ten. Two hearts left? One? I'm a raven, I can't count."][hearts % 2])
	else:
		points = maxi(0, points - 150)
		streak = 0
		kick += 0.05
		_pop("UNHORSED! -150", Color(1.0, 0.4, 0.6))

# ------------------------------------------------------------------ HUD
func _build_hud() -> void:
	hud = CanvasLayer.new()
	hud.layer = 6
	hud.visible = false
	main.add_child(hud)
	flash = ColorRect.new()
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.color = Color(1, 1, 1, 0)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(flash)
	hud_top = _lab(28, Color(0.6, 1.0, 1.0))
	hud_top.set_anchors_preset(Control.PRESET_TOP_WIDE)
	hud_top.offset_top = 14
	hud_bot = _lab(18, Color(1, 1, 1))
	hud_bot.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	hud_bot.offset_top = -44
	hud_bot.text = "[E] LOG OUT (always)  ·  WASD move  ·  mouse / arrows look  ·  hold click or F: pulse  ·  right mouse or Q: aim  ·  Shift run"
	hud_cross = _lab(34, Color(1, 1, 1, 0.9))
	hud_cross.set_anchors_preset(Control.PRESET_CENTER)
	hud_cross.offset_left = -40
	hud_cross.offset_right = 40
	hud_cross.offset_top = -24
	hud_cross.offset_bottom = 24
	hud_cross.text = "+"
	hud_marker = _lab(40, Color(1, 1, 1))
	hud_marker.set_anchors_preset(Control.PRESET_CENTER)
	hud_marker.offset_left = -40
	hud_marker.offset_right = 40
	hud_marker.offset_top = -28
	hud_marker.offset_bottom = 28
	hud_marker.pivot_offset = Vector2(40, 28)
	hud_marker.text = "✕"
	hud_marker.modulate.a = 0.0
	hud_pop = _lab(30, Color(1, 0.85, 0.4))
	hud_pop.set_anchors_preset(Control.PRESET_CENTER)
	hud_pop.offset_left = -300
	hud_pop.offset_right = 300
	hud_pop.offset_top = 40
	hud_pop.offset_bottom = 90
	hud_pop.modulate.a = 0.0

func _lab(size: int, c: Color) -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	l.add_theme_constant_override("outline_size", 6)
	hud.add_child(l)
	return l

func _update_hud() -> void:
	var d: Dictionary = WORLDS[active]
	var s := "%s   ·   %d:%02d   ·   %d PTS   ·   TAGS %d" % [d["title"], int(maxf(0.0, t_left)) / 60, int(maxf(0.0, t_left)) % 60, points, score]
	if streak >= 2:
		s += "   ·   x%d" % (1 + mini(streak - 1, 3))
	if active == "range":
		s += "   ·   WAVE %d/3" % (wave + 1)
	if active == "aethermoor":
		var beat := "♥".repeat(hearts) + "♡".repeat(3 - hearts)
		var thump := sin(Time.get_ticks_msec() * 0.012) > 0.6
		s += "   ·   HEARTBEAT " + beat + ("  ~" if thump else "   ")
	if ads_t > 0.5:
		s += "   ·   AIM"
	hud_top.text = s

func _marker(kill: bool) -> void:
	_marker_t = 0.28 if kill else 0.14
	hud_marker.add_theme_color_override("font_color", Color(1.0, 0.85, 0.3) if kill else Color(1, 1, 1))
	hud_marker.add_theme_font_size_override("font_size", 52 if kill else 38)
	if kill:
		main.amb.play("res://audio/sfx/lab/lab_check_pass_soft.ogg")

func _pop(t: String, c: Color) -> void:
	hud_pop.text = t
	hud_pop.add_theme_color_override("font_color", c)
	_pop_t = 1.1
