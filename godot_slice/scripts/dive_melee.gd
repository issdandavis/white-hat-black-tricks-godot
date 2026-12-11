class_name DiveMelee
extends Node
## v11 Step E: Lampwell Threshold, the third-person melee Dive (docs/design/core_loop.md v2).
## Bram's supervised exception for Day 2: needs >= 1 credit + the morning class; unlocks nothing.
## Camera: spring arm 3.8 m, fov 58, pivot 1.45 m. Light 0.12/0.18/0.20 (3-hit chain), heavy hold
## 0.40, parry window 0.22 s at the end of a tell (perfect = 0.8 s stun), dodge 0.28 s i-frames /
## 0.60 s cooldown, Rise-Step [R] (12 s after passing MATH 98, 18 s otherwise). Three hearts;
## flicker-out sends Jules to the lobby (the run goes on). Wren* joins only if her ID went back.
## Pulse-free: swords de-res avatars into light; nobody gets hurt. [E] logs out at any time.

const ARM := 3.8
const FOV := 58.0
const PIVOT := 1.45
const LIGHT := [0.12, 0.18, 0.20]
const HEAVY := [0.40, 0.20, 0.35]
const REACH := 2.4
const PARRY_WIN := 0.22
const DODGE_I := 0.28
const DODGE_CD := 0.60
const DODGE_M := 3.2
const SPEED := 4.2
const LOBBY := Vector3(0, 0, -36.0)
const POOL_R := 8.9
const HALF := 37.5
const WAVES := [
	{"name": "West Colonnade", "at": Vector3(-26, 0, -18), "spawn": [["wickrunner", Vector3(-29, 0, -24)], ["wickrunner", Vector3(-24, 0, -27)], ["wickrunner", Vector3(-30, 0, -14)]]},
	{"name": "Stepped Channel", "at": Vector3(-22, 0, 2), "spawn": [["plinth_guard", Vector3(-20, 0, 8)], ["plinth_guard", Vector3(-27, 0, 7)], ["wickrunner", Vector3(-16, 0, 5)], ["wickrunner", Vector3(-30, 0, 4)]]},
	{"name": "East Colonnade", "at": Vector3(26, 0, 14), "spawn": [["banner_kite", Vector3(28, 0, 20)], ["banner_kite", Vector3(23, 0, 22)], ["banner_kite", Vector3(30, 0, 10)]]},
	{"name": "The Ring", "at": Vector3(0, 0, 21), "spawn": [["seneschal", Vector3(0, 0, 27)]]},
]

var main: Node
var env: DiveEnvLampwell
var avatar: PersonModel
var wren: PersonModel
var sword: Node3D
var sword_mat: StandardMaterial3D
var glow_strip: MeshInstance3D
var pivot: Node3D
var arm: SpringArm3D
var cam: Camera3D
var hud: CanvasLayer
var l_top: Label
var l_bot: Label
var l_pop: Label
var fade: ColorRect
var active := false
var pos := Vector3.ZERO           # Jules (arena-local)
var yaw := 0.0
var cam_yaw := 0.0
var cam_pitch := -0.22
var hearts := 3
var iframe := 0.0
var act := "free"                 # free | attack | dodge | rise | flicker | enter | exit
var act_t := 0.0
var chain := 0
var queued := false
var heavy := false
var hit_done := false
var parry_t := 9.0                # time since the parry opened (window = PARRY_WIN)
var parry_cd := 0.0
var dodge_cd := 0.0
var focus := -1.0                 # Phase 1: Dive Focus at log-in (needs.gd); -1 = not set
var parry_win := PARRY_WIN        # 0.22, 0.18 when Focus < 40, 0.25 when Focus >= 80 (dive.gd sets it)
var dodge_cd_extra := 0.0         # +0.10 s when Focus < 40
var rise_cd := 0.0
var dodge_dir := Vector3.ZERO
var move_in := Vector2.ZERO       # stick (bridge or keyboard), camera-relative
var move_target := Vector3.INF    # bridge: walk here (arena-local)
var enemies: Array = []
var wave := -1
var wave_live := false
var cleared := false
var clear_t := 0.0
var flickers := 0
var _uid := 0
var _pop_t := 0.0
var _wren_t := 0.0
var _mouse := Vector2.ZERO
# Dec 9 controls: sword input through the InputMap (dive_* actions, keyboard + mouse + pad, see InputConfig)
const BUFFER_S := 0.15          # a press that lands while busy is retried for this long
const HEAVY_HOLD_S := 0.40      # hold attack this long and release = heavy (Shift+attack stays a heavy too)
# Arcade lab port (TuningDB, data/tuning/dive_melee.json): the live values, set in start(); no file = the constants.
var buffer_s := BUFFER_S
var heavy_hold_s := HEAVY_HOLD_S
var _buf_kind := ""
var _buf_t := 0.0
var _atk_held := -1.0           # seconds the attack button has been held (-1 = up)
var bits: Array = []
var auto := false                 # clips: simple autopilot using the same actions
var events: Array = []            # bridge/tests: [kind, ...]
var log_events: Array = []
var stats := {"hits": 0, "blocked": 0, "parries": 0, "perfect": 0, "dodged": 0, "taken": 0, "defeated": 0, "wren_tags": 0}
var _rng := RandomNumberGenerator.new()

func setup(m: Node) -> DiveMelee:
	main = m
	_rng.seed = 1777
	return self

func origin() -> Vector3:
	return Dive.BASE + Vector3(0, 0, 600)

func rise_cooldown() -> float:
	var sk: Array = main.state.flags.get("dive_skills", [])
	return 12.0 if "rise_step" in sk else 18.0

func party() -> bool:
	return "wren" in main.state.flags.get("party_eligible", [])

# ------------------------------------------------------------------ build
func _build() -> void:
	if env == null:
		env = (load("res://scenes/dive_lampwell.tscn") as PackedScene).instantiate() as DiveEnvLampwell
		env.position = origin()
		main.add_child(env)
		env.build()
		_build_rig()
		_build_hud()
	env.set_active(true)

func _build_rig() -> void:
	pivot = Node3D.new()
	pivot.name = "LampwellCamPivot"
	env.add_child(pivot)
	arm = SpringArm3D.new()
	arm.spring_length = ARM
	arm.margin = 0.2
	pivot.add_child(arm)
	cam = Camera3D.new()
	cam.name = "LampwellCam"
	cam.fov = FOV
	cam.far = 300.0
	cam.environment = env.env
	arm.add_child(cam)

func _make_avatar() -> void:
	avatar = PersonModel.create({"hero": "jules"})
	avatar.build()
	env.add_child(avatar)
	if avatar is HeroModel:
		(avatar as HeroModel).set_meters(int(main.state.flags.get("kind_cold", 0)), int(main.state.flags.get("rule_rebel", 0)))
	avatar.gait_hint = ""
	# stand-in seam strip + sword fuller carry the quadrant glow (town clothes never glow)
	var g := Meters.glow(main.state)
	var strip := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.2
	tm.outer_radius = 0.225
	strip.mesh = tm
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = g
	sm.emission_enabled = true
	sm.emission = g
	sm.emission_energy_multiplier = 2.2
	strip.material_override = sm
	strip.position = Vector3(0, 1.0, 0)
	strip.scale = Vector3(1.0, 0.6, 0.8)
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	avatar.add_child(strip)
	glow_strip = strip
	sword = Node3D.new()
	sword.name = "LampwellSword"
	var blade := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.05, 0.9, 0.012)
	blade.mesh = HeroModel.array_mesh(bm)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("#C9C2B0")
	mat.metallic = 0.9
	mat.roughness = 0.25
	blade.material_override = mat
	blade.position = Vector3(0, 0.55, 0)
	sword.add_child(blade)
	var fuller := MeshInstance3D.new()
	var fm := BoxMesh.new()
	fm.size = Vector3(0.012, 0.7, 0.016)
	fuller.mesh = HeroModel.array_mesh(fm)
	sword_mat = sm.duplicate()
	fuller.material_override = sword_mat
	fuller.position = Vector3(0, 0.6, 0)
	sword.add_child(fuller)
	var grip := MeshInstance3D.new()
	var gm := BoxMesh.new()
	gm.size = Vector3(0.18, 0.03, 0.03)
	grip.mesh = HeroModel.array_mesh(gm)
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color("#8A6A3A")
	gmat.metallic = 0.8
	grip.material_override = gmat
	grip.position = Vector3(0, 0.1, 0)
	sword.add_child(grip)
	var attached := false
	if avatar is HeroModel:
		var hm := avatar as HeroModel
		if hm._skel and hm._skel.find_bone("hand_r") >= 0:
			var ba := BoneAttachment3D.new()
			ba.bone_name = "hand_r"
			hm._skel.add_child(ba)
			ba.add_child(sword)
			sword.position = Vector3(0, 0.08, 0.02)
			sword.rotation = Vector3(0, 0, -PI * 0.5)
			attached = true
	if not attached:
		avatar.add_child(sword)
		sword.position = Vector3(0.32, 0.95, 0.15)
		sword.rotation = Vector3(0.6, 0, 0)

func _make_wren() -> void:
	var look: Dictionary = {}
	for r in TownRoster.roster():
		if str(r.get("name", "")).begins_with("Wren"):
			look = r["look"]
	if look.is_empty():
		look = {"outfit": "hoodie", "hair_style": "ponytail", "accessory": "headphones", "body_color": Color(0.7, 0.4, 1.0), "accent": Color(0.7, 1.0, 0.2), "skin": Color(0.9, 0.72, 0.6), "hair": Color(0.95, 0.5, 0.2)}
	wren = PersonModel.new()
	for k in look:
		wren.set(k, look[k])
	wren.display_name = "WREN* (party, this match only)"
	wren.build()
	env.add_child(wren)
	wren.position = LOBBY + Vector3(1.6, 0, -0.8)

func _build_hud() -> void:
	hud = CanvasLayer.new()
	hud.layer = 5
	main.add_child(hud)
	l_top = _lab(22, Color("#F0E2B0"))
	l_top.position = Vector2(24, 18)
	l_bot = _lab(16, Color("#D8E4E0"))
	l_bot.anchor_top = 1.0
	l_bot.anchor_bottom = 1.0
	l_bot.position = Vector2(24, -44)
	l_bot.offset_top = -44
	l_pop = _lab(30, Color("#FFCC40"))
	l_pop.anchor_left = 0.5
	l_pop.anchor_right = 0.5
	l_pop.offset_left = -300
	l_pop.offset_right = 300
	l_pop.offset_top = 140
	l_pop.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fade = ColorRect.new()
	fade.color = Color(0.04, 0.1, 0.11, 0.0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(fade)
	hud.visible = false

func _lab(size: int, c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.08, 0.09))
	l.add_theme_constant_override("outline_size", 7)
	hud.add_child(l)
	return l

# ------------------------------------------------------------------ run lifecycle
func start() -> void:
	_build()
	active = true
	cleared = false
	clear_t = 0.0
	hearts = 3
	iframe = 0.0
	focus = -1.0
	parry_win = TuningDB.get_val("dive_melee.parry_window_mid", PARRY_WIN)
	buffer_s = TuningDB.get_val("dive_melee.input_buffer", BUFFER_S)
	heavy_hold_s = TuningDB.get_val("dive_melee.heavy_hold", HEAVY_HOLD_S)
	dodge_cd_extra = 0.0
	flickers = 0
	wave = -1
	wave_live = false
	_uid = 0
	events.clear()
	for k in stats:
		stats[k] = 0
	_clear_enemies()
	if avatar == null:
		_make_avatar()
	avatar.visible = true
	if glow_strip:
		var g := Meters.glow(main.state)
		(glow_strip.material_override as StandardMaterial3D).albedo_color = g
		(glow_strip.material_override as StandardMaterial3D).emission = g
		sword_mat.albedo_color = g
		sword_mat.emission = g
	if avatar is HeroModel:
		(avatar as HeroModel).set_meters(Meters.kc(main.state), Meters.rr(main.state))
	if party():
		if wren == null:
			_make_wren()
		wren.visible = true
		wren.position = LOBBY + Vector3(1.6, 0, -0.8)
	elif wren:
		wren.visible = false
	pos = LOBBY
	yaw = 0.0
	cam_yaw = 0.0
	act = "enter"
	act_t = 0.0
	parry_t = 9.0
	dodge_cd = 0.0
	rise_cd = 0.0
	move_target = Vector3.INF
	hud.visible = true
	fade.color.a = 1.0
	cam.current = true
	_place()
	log_events.append(["lampwell_start", party()])
	_event("start", {"party": party()})

func end() -> void:
	active = false
	_clear_enemies()
	for b in bits:
		b[0].queue_free()
	bits.clear()
	if wren:
		wren.visible = false      # match-scoped: Wren's avatar never leaves the Dive
	if env:
		env.set_active(false)
	hud.visible = false

func _clear_enemies() -> void:
	for e in enemies:
		(e as Node).queue_free()
	enemies.clear()

func _event(kind: String, extra := {}) -> void:
	var e := {"kind": kind}
	e.merge(extra)
	events.append(e)
	log_events.append([kind, extra])

func _pop(t: String, c := Color("#FFCC40")) -> void:
	l_pop.text = t
	l_pop.add_theme_color_override("font_color", c)
	_pop_t = 1.1

func spawn(kind: String, p: Vector3) -> DiveEnemy:
	_uid += 1
	var e := DiveEnemy.new().setup(self, kind, "%s_%d" % [kind, _uid], p)
	env.add_child(e)
	enemies.append(e)
	return e

func live_enemies() -> Array:
	var out: Array = []
	for e in enemies:
		if (e as DiveEnemy).alive():
			out.append(e)
	return out

func _next_wave() -> void:
	wave += 1
	if wave >= WAVES.size():
		cleared = true
		clear_t = 0.0
		main.state.flags["lampwell_cleared"] = true
		var best: Dictionary = main.state.flags.get("dive_best", {})
		best["lampwell"] = maxi(int(best.get("lampwell", 0)), 1)
		main.state.flags["dive_best"] = best
		_pop("LAMPWELL THRESHOLD · CLEARED", Color("#F0E2B0"))
		_event("cleared", {"party": party(), "flickers": flickers})
		if wren and wren.visible:
			wren.gesture(1.0)
			main.say("WREN*", "We did that! Okay. Okay okay okay. Same time next week? Kidding. Unless?")
		else:
			main.say("BRAM", "Floor clear. Supervised, on the record, nothing else unlocked. Log out when you're ready.")
		return
	wave_live = false
	_event("wave", {"index": wave, "name": WAVES[wave]["name"]})

func _start_wave() -> void:
	wave_live = true
	for s in WAVES[wave]["spawn"]:
		spawn(str(s[0]), s[1])
	_pop(WAVES[wave]["name"].to_upper(), Color("#F0E2B0"))
	if wave == 3:
		main.say("SENESCHAL", "Lamps lit. Bell rung. Visitors are... noted.")

# ------------------------------------------------------------------ actions (keyboard, bridge, autopilot)
func can_act() -> bool:
	return active and act in ["free", "attack"] and not cleared

func attack(heavy_hit := false) -> bool:
	if not active or act in ["enter", "exit", "flicker", "dodge", "rise"]:
		return false
	if act == "attack":
		if chain < 3 and not heavy:
			queued = true
			return true
		return false
	_face_nearest()
	act = "attack"
	act_t = 0.0
	chain = 1
	queued = false
	heavy = heavy_hit
	hit_done = false
	return true

func parry() -> bool:
	if not active or parry_cd > 0.0 or act in ["enter", "exit", "flicker"]:
		return false
	parry_t = 0.0
	parry_cd = 0.35
	if act == "attack":
		act = "free"
	_face_nearest()
	return true

func dodge(dir := Vector2.ZERO) -> bool:
	if not active or dodge_cd > 0.0 or act in ["enter", "exit", "flicker", "dodge", "rise"]:
		return false
	var d3: Vector3
	if dir.length() > 0.1:
		d3 = Vector3(dir.x, 0, dir.y).normalized().rotated(Vector3.UP, cam_yaw + PI)
	else:
		var n := nearest()
		if n:
			d3 = (pos - n.position)
			d3.y = 0
			d3 = d3.normalized().rotated(Vector3.UP, 0.6)
		else:
			d3 = Vector3(-sin(yaw), 0, -cos(yaw))
	dodge_dir = d3
	act = "dodge"
	act_t = 0.0
	iframe = maxf(iframe, DODGE_I)
	dodge_cd = DODGE_CD + dodge_cd_extra
	return true

func rise_step() -> bool:
	if not active or rise_cd > 0.0 or act in ["enter", "exit", "flicker", "dodge", "rise"]:
		return false
	act = "rise"
	act_t = 0.0
	iframe = maxf(iframe, 0.45)
	rise_cd = rise_cooldown()
	_event("rise_step", {"cooldown": rise_cd})
	return true

func nearest() -> DiveEnemy:
	var best: DiveEnemy = null
	var bd := INF
	for e in live_enemies():
		var de := e as DiveEnemy
		var dd := Vector2(de.position.x - pos.x, de.position.z - pos.z).length()
		if dd < bd:
			bd = dd
			best = de
	return best

func _face_nearest() -> void:
	var n := nearest()
	if n and Vector2(n.position.x - pos.x, n.position.z - pos.z).length() < 6.0:
		yaw = atan2(n.position.x - pos.x, n.position.z - pos.z)

func _swing() -> void:
	var dmg := 3 if heavy else (2 if chain == 3 else 1)
	var f := Vector2(sin(yaw), cos(yaw))
	var any := false
	for e in live_enemies():
		var de := e as DiveEnemy
		var dv := Vector2(de.position.x - pos.x, de.position.z - pos.z)
		var reach := REACH + float(de.d.get("radius", 0.5))
		if dv.length() > reach:
			continue
		if dv.length() > 0.3 and f.dot(dv.normalized()) < 0.45:
			continue
		var r := de.take_hit(dmg, pos)
		if r == "":
			continue
		any = true
		if r == "blocked":
			stats["blocked"] += 1
			_pop("BLOCKED · parry its shove", Color("#8FB4C8"))
			main.amb.play("res://audio/sfx/lab/lab_check_fail_soft.ogg")
		else:
			stats["hits"] += 1
			if r == "defeated":
				stats["defeated"] += 1
				_event("defeated", {"id": de.uid, "kind": de.kind})
		_event("hit", {"id": de.uid, "result": r, "dmg": dmg})
	if not any:
		_event("whiff", {"chain": chain})
	avatar.punch(1.0)

## An enemy's strike lands this frame (end of its tell). Decide: dodged / parried / hit.
func on_strike(e: DiveEnemy, tell: String) -> void:
	if tell == "call":
		e.calls += 1
		for k in int(e.d["tells"]["call"].get("spawns", 3)):
			var a := TAU * float(k) / 3.0 + 0.4
			spawn("wickrunner", e.position + Vector3(cos(a) * 3.0, 0, sin(a) * 3.0))
		_event("lamp_call", {"id": e.uid})
		_pop("LAMP-CALL · three Wickrunners", Color("#E8C86A"))
		return
	var dv := Vector2(pos.x - e.position.x, pos.z - e.position.z)
	var reach := float(e.d["reach"]) + 0.6
	var fwd := Vector2(sin(e.yaw), cos(e.yaw))
	var in_arc := dv.length() < 0.5 or fwd.dot(dv.normalized()) > (-0.2 if tell == "sweep" else 0.35)
	if dv.length() > reach or not in_arc or act == "flicker":
		_event("strike_miss", {"id": e.uid})
		return
	if parry_t <= parry_win:
		var perfect := parry_t <= float(DiveEnemy.data().get("perfect_parry_s", 0.11))
		e.parried(perfect)
		stats["parries"] += 1
		if perfect:
			stats["perfect"] += 1
		parry_t = 9.0
		_pop("PERFECT PARRY" if perfect else "PARRY", Color("#FFCC40"))
		main.amb.play("res://audio/sfx/lab/lab_check_pass_soft.ogg")
		_event("parried", {"id": e.uid, "perfect": perfect, "tell": tell})
		return
	if iframe > 0.0:
		stats["dodged"] += 1
		_event("dodged", {"id": e.uid})
		return
	hearts -= 1
	stats["taken"] += 1
	iframe = 0.8
	_event("hurt", {"id": e.uid, "hearts": hearts})
	_pop("-1 ♥", Color("#C4844A"))
	if hearts <= 0:
		_flicker()

func _flicker() -> void:
	flickers += 1
	act = "flicker"
	act_t = 0.0
	_event("flicker_out", {"count": flickers})
	main.say("BRAM", "Flickered out. Happens to everyone. Lobby, three hearts, go again. The floor waits.")

func deres(e: DiveEnemy) -> void:
	# de-res defeat sparks: light-cubes rise and fade (particles; no gore)
	var p := GPUParticles3D.new()
	p.amount = 48
	p.lifetime = 1.1
	p.one_shot = true
	p.explosiveness = 0.85
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = maxf(0.3, float(e.d.get("size_m", 1.0)) * 0.35)
	pm.direction = Vector3(0, 1, 0)
	pm.spread = 55.0
	pm.initial_velocity_min = 1.2
	pm.initial_velocity_max = 3.2
	pm.gravity = Vector3(0, 1.4, 0)
	pm.scale_min = 0.5
	pm.scale_max = 1.2
	pm.color = Color("#F0E2B0")
	p.process_material = pm
	var bm := BoxMesh.new()
	bm.size = Vector3(0.07, 0.07, 0.07)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color("#F0E2B0")
	mat.emission_enabled = true
	mat.emission = Color("#F0E2B0")
	mat.emission_energy_multiplier = 3.0
	mat.vertex_color_use_as_albedo = true
	bm.material = mat
	p.draw_pass_1 = bm
	env.add_child(p)
	p.position = e.position + Vector3(0, float(e.d.get("size_m", 1.0)) * 0.5 + float(e.d.get("hover_m", 0.0)), 0)
	p.emitting = true
	bits.append([p, 1.6])
	_event("deres", {"id": e.uid, "kind": e.kind})

# ------------------------------------------------------------------ per frame
func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse += event.relative

## One sword input. If it can't happen right now (mid-swing, cooling down) it is buffered for BUFFER_S
## and retried every frame, so a press a hair early still lands. A newer press replaces an older one.
func _press(kind: String) -> bool:
	var done := _do(kind)
	_buf_kind = "" if done else kind
	_buf_t = buffer_s
	return done

func _do(kind: String) -> bool:
	match kind:
		"light":
			return attack(false)
		"heavy":
			return attack(true)
		"parry":
			return parry()
		"dodge":
			return dodge(move_in)
		"rise":
			return rise_step()
	return false

## Polled (not _unhandled_input), so HUD controls under the mouse and town handlers that share a button
## (Space = jump, pad X = interact) can't swallow a sword press.
func _input_tick(delta: float) -> void:
	if not main.automation_on() and not main.agent_bridge_on():
		if Input.is_action_just_pressed("dive_attack"):
			if Input.is_action_pressed("dive_heavy_mod"):
				_press("heavy")
				_atk_held = -1.0
			else:
				_atk_held = 0.0          # tap = light on release; held 0.40 s = heavy on release
		elif Input.is_action_just_released("dive_attack") and _atk_held >= 0.0:
			_press("heavy" if _atk_held >= heavy_hold_s else "light")
			_atk_held = -1.0
		if Input.is_action_just_pressed("dive_parry"):
			_press("parry")
		if Input.is_action_just_pressed("dive_dodge"):
			_press("dodge")
		if Input.is_action_just_pressed("dive_rise_step"):
			_press("rise")
	if _atk_held >= 0.0:
		_atk_held += delta
	if _buf_kind != "":
		_buf_t -= delta
		if _buf_t <= 0.0:
			_buf_kind = ""
		elif _do(_buf_kind):
			_buf_kind = ""

func step(delta: float) -> void:
	if not active:
		return
	act_t += delta
	parry_t += delta
	parry_cd = maxf(0.0, parry_cd - delta)
	dodge_cd = maxf(0.0, dodge_cd - delta)
	rise_cd = maxf(0.0, rise_cd - delta)
	iframe = maxf(0.0, iframe - delta)
	_input_tick(delta)
	_pop_t -= delta
	l_pop.visible = _pop_t > 0.0
	if not main.automation_on() and not main.agent_bridge_on():
		move_in = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var look := Vector2(_mouse.x * 0.004, _mouse.y * 0.003)
	_mouse = Vector2.ZERO
	cam_yaw -= look.x
	cam_pitch = clampf(cam_pitch - look.y, -0.9, 0.25)
	if auto:
		_auto_tick()
	var speed := 0.0
	match act:
		"enter":
			fade.color.a = clampf(1.0 - act_t / 2.0, 0.0, 1.0)     # 2.0 s enter transition
			if act_t >= 2.0:
				act = "free"
				_next_wave()
		"exit":
			fade.color.a = clampf(act_t / 1.6, 0.0, 1.0)           # 1.6 s exit transition
		"flicker":
			fade.color.a = clampf(sin(act_t / 1.2 * PI) * 1.2, 0.0, 1.0)
			if act_t >= 0.6 and pos != LOBBY:
				pos = LOBBY
				hearts = 3
			if act_t >= 1.2:
				act = "free"
				iframe = 1.0
		"attack":
			var ph: Array = HEAVY if heavy else LIGHT
			var t0: float = ph[0]
			if not hit_done and act_t >= t0:
				hit_done = true
				_swing()
			if act_t >= float(ph[0]) + float(ph[1]) + float(ph[2]):
				if queued and chain < 3:
					chain += 1
					queued = false
					act_t = 0.0
					hit_done = false
					_face_nearest()
				else:
					act = "free"
					chain = 0
		"dodge":
			var k := clampf(act_t / DODGE_I, 0.0, 1.0)
			pos += dodge_dir * (DODGE_M / DODGE_I) * delta * (1.0 - k * 0.5)
			speed = 6.0
			if act_t >= DODGE_I:
				act = "free"
		"rise":
			pos += Vector3(sin(yaw), 0, cos(yaw)) * 9.0 * delta
			speed = 6.0
			if act_t >= 0.5:
				act = "free"
	if act == "free":
		var mv := Vector3.ZERO
		if move_target != Vector3.INF:
			var dv := move_target - pos
			dv.y = 0
			if dv.length() > 0.2:
				mv = dv.normalized()
		elif move_in.length() > 0.1:
			mv = Vector3(move_in.x, 0, move_in.y).rotated(Vector3.UP, cam_yaw + PI)
			if mv.length() > 1.0:
				mv = mv.normalized()
		if mv.length() > 0.05:
			pos += mv * SPEED * delta
			yaw = lerp_angle(yaw, atan2(mv.x, mv.z), clampf(12.0 * delta, 0.0, 1.0))
			speed = SPEED * mv.length()
	pos = _block(pos, 0.4)
	# waves: start when Jules nears the zone, then the next once everything is down
	if not cleared and wave >= 0 and wave < WAVES.size():
		if not wave_live:
			var at: Vector3 = WAVES[wave]["at"]
			if Vector2(at.x - pos.x, at.z - pos.z).length() < 12.0:
				_start_wave()
		elif live_enemies().is_empty():
			_next_wave()
	if cleared:
		clear_t += delta
	# enemies
	for e in enemies:
		var de := e as DiveEnemy
		if de.state == "gone":
			continue
		de.tick(delta, pos, act != "flicker")
		de.position = _block(de.position, float(de.d.get("radius", 0.5)))
	_separate()
	_wren_tick(delta)
	for b in bits:
		b[1] -= delta
	for i in range(bits.size() - 1, -1, -1):
		if bits[i][1] <= 0.0:
			bits[i][0].queue_free()
			bits.remove_at(i)
	# avatar
	avatar.position = pos
	avatar.rotation.y = yaw
	avatar.visible = act != "flicker" or fmod(act_t, 0.16) < 0.08
	avatar.gait_hint = "sprint" if speed > 5.0 else ("jog" if speed > 2.0 else "")
	avatar.animate(delta, speed)
	if avatar is HeroModel:
		(avatar as HeroModel).set_meters(Meters.kc(main.state), Meters.rr(main.state))
	if sword:
		sword.rotation.x = (-1.1 if parry_t < parry_win else 0.0)
	_place()
	_hud()

func _block(p: Vector3, r: float) -> Vector3:
	var q := p
	q.x = clampf(q.x, -HALF + r, HALF - r)
	q.z = clampf(q.z, -HALF - 1.0 + r, HALF - r)
	var v := Vector2(q.x, q.z)
	if v.length() < POOL_R + r:
		v = v.normalized() * (POOL_R + r) if v.length() > 0.01 else Vector2(0, -(POOL_R + r))
	if env:
		for c in env.columns:
			var cc: Vector2 = c[0]
			var rr: float = float(c[1]) + r
			var dv := v - cc
			if dv.length() < rr:
				v = cc + (dv.normalized() if dv.length() > 0.01 else Vector2(1, 0)) * rr
	q.x = v.x
	q.z = v.y
	q.y = 0.0
	return q

func _separate() -> void:
	var live := live_enemies()
	for e in live:
		var de := e as DiveEnemy
		var dv := Vector2(de.position.x - pos.x, de.position.z - pos.z)
		var mind := float(de.d.get("radius", 0.5)) + 0.35
		if dv.length() < mind and dv.length() > 0.001:
			var push := dv.normalized() * (mind - dv.length())
			de.position += Vector3(push.x, 0, push.y)
	for i in live.size():
		for j in range(i + 1, live.size()):
			var a := live[i] as DiveEnemy
			var b := live[j] as DiveEnemy
			var dv := Vector2(a.position.x - b.position.x, a.position.z - b.position.z)
			var mind := float(a.d.get("radius", 0.5)) + float(b.d.get("radius", 0.5))
			if dv.length() < mind and dv.length() > 0.001:
				var push := dv.normalized() * (mind - dv.length()) * 0.5
				a.position += Vector3(push.x, 0, push.y)
				b.position -= Vector3(push.x, 0, push.y)

## Wren*: tags Wickrunners near her, stays out of the Seneschal's sweep, never tanks for Jules.
func _wren_tick(delta: float) -> void:
	if wren == null or not wren.visible:
		return
	_wren_t -= delta
	var want := pos + Vector3(sin(yaw + 2.3), 0, cos(yaw + 2.3)) * 3.2
	for e in live_enemies():
		var de := e as DiveEnemy
		if de.kind == "seneschal":
			var away := Vector2(want.x - de.position.x, want.z - de.position.z)
			if away.length() < 8.5:
				var a2 := away.normalized() * 8.5 if away.length() > 0.01 else Vector2(8.5, 0)
				want = Vector3(de.position.x + a2.x, 0, de.position.z + a2.y)
	want = _block(want, 0.35)
	var dv := want - wren.position
	dv.y = 0
	var sp := 0.0
	if dv.length() > 0.3:
		var step_len := minf(dv.length(), 4.0 * delta)
		wren.position += dv.normalized() * step_len
		wren.rotation.y = atan2(dv.x, dv.z)
		sp = step_len / maxf(delta, 0.0001)
	wren.animate(delta, sp)
	if _wren_t <= 0.0:
		for e in live_enemies():
			var de := e as DiveEnemy
			if de.kind == "wickrunner" and Vector2(de.position.x - wren.position.x, de.position.z - wren.position.z).length() < 5.5:
				var r := de.take_hit(1, wren.position)
				if r != "":
					stats["wren_tags"] += 1
					wren.gesture(0.6)
					_event("wren_tag", {"id": de.uid, "result": r})
					if r == "defeated":
						stats["defeated"] += 1
						_event("defeated", {"id": de.uid, "kind": de.kind, "by": "wren"})
					_wren_t = 2.6
					break

func _place() -> void:
	var target := avatar.position if avatar else pos
	if not auto and not main.agent_bridge_on() and _mouse == Vector2.ZERO and move_in.length() < 0.1:
		pass
	if auto or main.agent_bridge_on() or main.automation_on():
		cam_yaw = lerp_angle(cam_yaw, yaw + PI, 0.06)
	pivot.position = target + Vector3(0, PIVOT, 0)
	pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)
	arm.rotation = Vector3.ZERO

func _hud() -> void:
	var hs := ""
	for i in 3:
		hs += "♥" if i < hearts else "♡"
	var wn: String = WAVES[clampi(wave, 0, WAVES.size() - 1)]["name"] if wave >= 0 else "the threshold arch"
	var live := live_enemies().size()
	var rs := "ready" if rise_cd <= 0.0 else "%d s" % int(ceil(rise_cd))
	l_top.text = "AETHERMOOR · LAMPWELL THRESHOLD   %s   %s%s   Rise-Step %s%s" % [hs, wn, (" · %d left" % live) if wave_live and live > 0 else "", rs, "   · Wren* with you" if wren and wren.visible else ""]
	if cleared:
		l_top.text = "AETHERMOOR · LAMPWELL THRESHOLD · CLEARED   [E] log out"
	var wc: String = main.clock.clock_text()
	l_bot.text = "[LMB/F] attack (hold or Shift = heavy) · [RMB/C] parry at the end of a tell · [Space] dodge · [R] Rise-Step · hold [E] log out   ⌚ %s (town keeps going)" % wc

# ------------------------------------------------------------------ autopilot (clips only)
func _auto_tick() -> void:
	move_target = Vector3.INF
	if act != "free" and act != "attack":
		return
	for e in live_enemies():
		var de := e as DiveEnemy
		if de.state == "tell" and de.tell_left() < 0.15 and Vector2(de.position.x - pos.x, de.position.z - pos.z).length() < float(de.d["reach"]) + 0.8:
			parry()
			return
	var n := nearest()
	if n == null:
		if wave >= 0 and wave < WAVES.size():
			move_target = WAVES[wave]["at"]
		return
	var dd := Vector2(n.position.x - pos.x, n.position.z - pos.z).length()
	if dd > REACH + float(n.d.get("radius", 0.5)) - 0.3:
		move_target = n.position
	elif act == "free" and n.state != "spawn":
		attack()
