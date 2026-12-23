class_name Hearing
extends Node
## v7 step 3: the last-bus essay hearing (first_playable_gameplay_brief.md section 4).
## Evidence is collected on three separate paths (ride the last bus, interview Gus*, run the
## HarborNet parser) into state.evidence. At the Student Union (Learning Commons lobby, College
## Hill) the dean makes two claims and Jules presents ONLY cards he actually found. A card that
## rebuts the claim gets a tiny thunderclap and the dean's toupee lifts. 2 of 2 saves the bus.
## Anything less (or nothing at all) is a gentle ending, never a game over, with ONE revise of the
## essay (saved) and a second presentation. Staged like a Greek tribunal, with holographic cards.

const DOOR := Vector3(40.0, 0.0, -187.4)    # in front of the Learning Commons (College Hill)
const STAGE := Vector3(3000.0, 0.0, 3000.0)
const OPEN_FROM := 13 * 60
const OPEN_TO := 18 * 60
const CLAIMS := [
	{"text": "Nobody rides the last bus. It runs empty.", "rebut": ["riders", "count"],
	 "good": "...Six people on a clipboard is not 'nobody'. Noted.", "who": "riders"},
	{"text": "And the ridership counts are accurate. The sensor says so.", "rebut": ["sensor", "count"],
	 "good": "...A sensor that reads zero while people board. Hm. That is, regrettably, a fact.", "who": "sensor"},
]

signal picked(i: int)

var main: Node
var state: GameState
var beats: Node
var player: CharacterBody3D
var stage: Node3D
var cam: Camera3D
var dean: PersonModel
var jules_stand: PersonModel
var toupee: MeshInstance3D
var holo: Node3D
var holo_label: Label3D
var marker: Node3D
var _marker_built := false
var running := false
var events: Array = []              # [event, ...] for tests and the clip
var evidence_defs: Array = []
var _toupee_t := -1.0
var _shake := 0.0
var _flash: ColorRect
var _layer: CanvasLayer
var _revise_pending := false
var time_scale := 1.0               # tests run the scene fast


func setup(m: Node) -> Hearing:
	main = m
	state = m.state
	beats = m.beats
	player = m.player
	var p := "res://data/evidence.json"
	if FileAccess.file_exists(p):
		var d = JSON.parse_string(FileAccess.get_file_as_string(p))
		if typeof(d) == TYPE_ARRAY:
			evidence_defs = d
	_layer = CanvasLayer.new()
	_layer.layer = 9
	add_child(_layer)
	_flash = ColorRect.new()
	_flash.color = Color(1, 1, 1, 0)
	_flash.anchor_right = 1.0
	_flash.anchor_bottom = 1.0
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_flash)
	return self

func def_of(id: String) -> Dictionary:
	for e in evidence_defs:
		if e["id"] == id:
			return e
	return {}

func add_evidence(id: String, toast := true) -> bool:
	var ev: Array = state.evidence
	if id in ev or def_of(id).is_empty():
		return false
	ev.append(id)
	events.append(["evidence", id])
	if toast:
		main.toast("EVIDENCE FOUND: %s  (type evidence at your PC to see your notebook)" % def_of(id)["label"])
	return true

func hours_open() -> bool:
	return clockmin() >= OPEN_FROM and clockmin() < OPEN_TO

func clockmin() -> float:
	return main.clock.minute

func available() -> bool:
	return int(state.flags.get("workshops", 0)) > 0 and not bool(state.flags.get("hearing_done", false))

# ---------- the door at the Student Union ----------
func _ensure_marker() -> void:
	if _marker_built:
		return
	var p := player.global_position
	if Vector2(p.x - DOOR.x, p.z - DOOR.z).length() > 150.0:
		return
	_marker_built = true
	var g: float = TownData.ground_y(DOOR.x, DOOR.z)
	marker = Node3D.new()
	marker.name = "StudentUnionDoor"
	marker.position = Vector3(DOOR.x, g, DOOR.z)
	main.world.root.add_child(marker)
	var w: WorldBuilder = main.world
	w.box(marker, Vector3(2.6, 3.0, 0.16), Vector3(0, 1.5, 0.0), Color(0.18, 0.12, 0.35), false)
	w.box(marker, Vector3(2.0, 2.4, 0.06), Vector3(0, 1.2, 0.1), Color(1.0, 0.8, 0.3), false, 0.6)
	var s: Label3D = w.make_sign(marker, "STUDENT UNION\nHearing Room", Vector3(0, 2.75, 0.12), Color(1, 1, 1), 34)
	s.outline_size = 8
	marker.set_meta("ground", g)
	# a notice board the player can read from the path
	var l := Label3D.new()
	l.text = "SUMMER HEARING\n1:00 - 6:00 PM\nbring evidence"
	l.font_size = 30
	l.pixel_size = 0.004
	l.modulate = Color(0.1, 0.05, 0.2)
	l.outline_size = 0
	l.position = Vector3(0, 1.2, 0.15)
	marker.add_child(l)

func focus(p: Vector3) -> Array:
	if running:
		return []
	_ensure_marker()
	if marker == null:
		return []
	if Vector2(p.x - marker.global_position.x, p.z - marker.global_position.z).length() > 3.0 or absf(p.y - marker.global_position.y) > 3.0:
		return []
	if bool(state.flags.get("hearing_done", false)):
		return ["hearing_info", "Student Union: the hearing is over. Result: %s" % result_text()]
	if int(state.flags.get("workshops", 0)) == 0:
		return ["hearing_info", "Student Union hearing room. (Hand in your workshop essay first: type workshop at your PC.)"]
	if not hours_open():
		return ["hearing_info", "Student Union hearing room: open 1:00 PM to 6:00 PM. It's %s." % main.clock.clock_text()]
	if int(state.flags.get("hearing_attempts", 0)) == 1 and not bool(state.flags.get("hearing_revised", false)):
		return ["hearing", "[E] Student Union: revise your essay (one chance), then present again"]
	return ["hearing", "[E] Student Union: enter the hearing room"]

func interact(key: String) -> void:
	if key == "hearing_info":
		main.toast(main.hud_hint.text)
		return
	if key == "hearing":
		if int(state.flags.get("hearing_attempts", 0)) == 1 and not bool(state.flags.get("hearing_revised", false)):
			start_revise()
		else:
			start()

func result_text() -> String:
	match str(state.flags.get("hearing_result", "")):
		"saved": return "THE LAST BUS STAYS (2 of 2)."
		"partial": return "the bus is kept on probation (1 of 2)."
		"none": return "the committee tables it until fall."
	return "pending"

# ---------- stage ----------
func _build_stage() -> void:
	if stage:
		return
	stage = Node3D.new()
	stage.name = "HearingStage"
	stage.position = STAGE
	main.add_child(stage)
	var w: WorldBuilder = main.world
	w.box(stage, Vector3(14, 0.2, 12), Vector3(0, -0.1, 0), Color(0.55, 0.4, 0.3), false)
	w.box(stage, Vector3(14, 5, 0.3), Vector3(0, 2.5, -5.6), Color(0.86, 0.84, 0.92), false)
	w.box(stage, Vector3(0.3, 5, 12), Vector3(-7, 2.5, 0), Color(0.82, 0.8, 0.9), false)
	w.box(stage, Vector3(0.3, 5, 12), Vector3(7, 2.5, 0), Color(0.82, 0.8, 0.9), false)
	# the dean's dais + bench
	w.box(stage, Vector3(6.4, 0.5, 2.4), Vector3(0, 0.25, -3.6), Color(0.45, 0.32, 0.5), false)
	w.box(stage, Vector3(5.2, 0.7, 0.6), Vector3(0, 0.85, -2.8), Color(0.4, 0.28, 0.2), false)
	w.box(stage, Vector3(5.4, 0.08, 0.8), Vector3(0, 1.24, -2.8), Color(0.55, 0.38, 0.26), false)
	# cardboard Zeus mural (the painted one from posters, in a cardboard frame)
	w.box(stage, Vector3(5.2, 2.7, 0.06), Vector3(0, 3.1, -5.4), Color(0.72, 0.55, 0.36), false)
	PosterPass.quad(stage, "mural_zeus_chief_lightning_officer_2048x1024.png", Vector3(0, 3.1, -5.36), Vector3.BACK, Vector2(5.0, 2.5), Rect2(0, 0, 1, 1), 0.0, 200.0)
	var sign: Label3D = w.make_sign(stage, "HARBOR STATE SUMMER HEARING", Vector3(0, 4.55, -5.4), Color(1, 0.85, 0.3), 44)
	sign.outline_size = 8
	# columns, because a tribunal needs columns
	for x in [-3.9, 3.9]:
		w.cyl(stage, 0.28, 3.4, Vector3(x, 1.7, -5.0), Color(0.95, 0.93, 0.98), false)
	# podium for Jules
	w.box(stage, Vector3(1.0, 1.1, 0.6), Vector3(0, 0.55, 2.2), Color(0.45, 0.3, 0.22), false)
	# the dean (bald, with a toupee that lifts), unnamed on purpose
	dean = PersonModel.create({"body_color": Color(0.25, 0.27, 0.36), "accent": Color(1.0, 0.8, 0.25), "skin": Color(0.88, 0.66, 0.54),
		"hair": Color(0.88, 0.66, 0.54), "hair_style": "buzz", "outfit": "jacket", "pants": Color(0.18, 0.18, 0.24), "shoes": Color(0.1, 0.1, 0.12),
		"accessory": "glasses"})
	dean.build()
	stage.add_child(dean)
	dean.position = Vector3(0, 0.5, -3.4)
	dean.rotation.y = 0.0
	dean.sitting = false
	toupee = MeshInstance3D.new()
	var tm := SphereMesh.new()
	tm.radius = 0.22
	tm.height = 0.2
	toupee.mesh = tm
	var tmat := StandardMaterial3D.new()
	tmat.albedo_color = Color(0.82, 0.42, 0.12)
	tmat.roughness = 0.9
	toupee.material_override = tmat
	dean._head.add_child(toupee)
	toupee.position = Vector3(0, 0.3, 0.02)
	jules_stand = PersonModel.create({"hero": "jules", "body_color": Color(0.2, 0.21, 0.24), "accent": Color(1, 0.42, 0.36), "skin": Color(0.78, 0.58, 0.44),
		"hair": Color(0.1, 0.08, 0.08), "hair_style": "short", "outfit": "hoodie", "pants": Color(0.13, 0.15, 0.22), "shoes": Color(0.1, 0.1, 0.12), "hat": true})
	jules_stand.build()
	stage.add_child(jules_stand)
	jules_stand.position = Vector3(0, 0.0, 2.9)
	jules_stand.rotation.y = PI          # facing the dean (-Z)
	# holographic card: cyan frame + text, hovers over the lectern, starts hidden
	holo = Node3D.new()
	holo.position = Vector3(0, 2.3, 0.9)
	holo.visible = false
	stage.add_child(holo)
	var frame := MeshInstance3D.new()
	var fm := QuadMesh.new()
	fm.size = Vector2(3.0, 1.5)
	frame.mesh = fm
	var fmat := StandardMaterial3D.new()
	fmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fmat.albedo_color = Color(0.02, 0.12, 0.2, 0.8)
	fmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	frame.material_override = fmat
	holo.add_child(frame)
	for sgn in [-1.0, 1.0]:
		w.box(holo, Vector3(3.0, 0.025, 0.01), Vector3(0, sgn * 0.75, 0.0), Color(0.4, 0.95, 1.0), false, 2.5)
		w.box(holo, Vector3(0.025, 1.5, 0.01), Vector3(sgn * 1.5, 0, 0.0), Color(0.4, 0.95, 1.0), false, 2.5)
	holo_label = Label3D.new()
	holo_label.font_size = 30
	holo_label.pixel_size = 0.0034
	holo_label.modulate = Color(0.75, 1.0, 1.0)
	holo_label.outline_size = 6
	holo_label.outline_modulate = Color(0.0, 0.25, 0.4)
	holo_label.width = 800.0
	holo_label.autowrap_mode = TextServer.AUTOWRAP_WORD
	holo_label.position = Vector3(0, 0, 0.02)
	holo.add_child(holo_label)
	cam = Camera3D.new()
	cam.fov = 52.0
	stage.add_child(cam)
	var key := OmniLight3D.new()
	key.light_color = Color(1.0, 0.9, 0.75)
	key.light_energy = 2.2
	key.omni_range = 18.0
	key.position = Vector3(0, 4.2, 1.0)
	stage.add_child(key)
	var fill := OmniLight3D.new()
	fill.light_color = Color(0.7, 0.8, 1.0)
	fill.light_energy = 1.0
	fill.omni_range = 14.0
	fill.position = Vector3(-4, 3, 4)
	stage.add_child(fill)

func _wait(secs: float) -> void:
	await get_tree().create_timer(secs * time_scale).timeout

func _cam_to(pos: Vector3, look: Vector3) -> void:
	cam.position = pos
	cam.look_at(stage.global_position + look, Vector3.UP)

func shot_dean() -> void:
	_cam_to(Vector3(0.9, 2.05, -0.3), Vector3(0, 1.85, -3.4))

func shot_wide() -> void:
	_cam_to(Vector3(2.6, 2.6, 4.6), Vector3(0, 1.5, -1.8))

func shot_over_shoulder() -> void:
	_cam_to(Vector3(-1.0, 2.0, 4.6), Vector3(0.2, 1.9, -2.2))

# ---------- the run ----------
func _pick(title: String, opts: Array) -> int:
	beats._ask("hearing", title, opts)
	return await picked

func on_choice(i: int) -> void:
	player.frozen = true
	picked.emit(i)

func _say(who: String, line: String, secs := 2.6) -> void:
	main.say(who, line)
	if who == "DEAN":
		dean.talking = true
	events.append(["say", who, line])
	await _wait(secs)
	dean.talking = false

func _sfx(path: String, db := -3.0) -> void:
	events.append(["sfx", path])
	if ResourceLoader.exists(path):
		main.amb.play(path, db)

func start() -> void:
	if running:
		return
	running = true
	beats.mode = "hearing"
	player.frozen = true
	main.fade_flash()
	_build_stage()
	cam.current = true
	player.visible = false
	main.hud_hint.text = ""
	shot_wide()
	var attempt := int(state.flags.get("hearing_attempts", 0)) + 1
	var cards: Array = state.evidence.duplicate()
	events.append(["start", attempt, cards.duplicate()])
	_sfx("res://audio/sfx/hearing/gavel.ogg")
	await _say("DEAN", "Order. ORDER. The Harbor State Summer Hearing will now consider: should the last bus be cut?", 3.2)
	if cards.is_empty():
		shot_dean()
		await _say("DEAN", "I see no evidence. None. Not a clipboard, not a sensor, not a witness.", 2.8)
		await _say("DEAN", "Come back when you have gone looking. Ride the last bus, ask the driver, run the parser. The Union is open until six.", 3.6)
		_finish_hearing("empty")
		return
	var score := 0
	var used := []
	for ci in CLAIMS.size():
		var claim: Dictionary = CLAIMS[ci]
		shot_dean()
		await _say("DEAN", claim["text"], 3.0)
		shot_over_shoulder()
		var tried := []
		var won := false
		while true:
			var opts := []
			var ids := []
			for id in cards:
				if id in used or id in tried:
					continue
				opts.append("Present: " + def_of(id)["label"])
				ids.append(id)
			opts.append("I have nothing more for that claim")
			var title := "Claim %d of 2: \"%s\"   Present a card you found." % [ci + 1, claim["text"]]
			var i: int = await _pick(title, opts)
			if i >= ids.size():
				break
			var id: String = ids[i]
			_show_holo(def_of(id))
			_sfx("res://audio/sfx/hearing/holo_pop.ogg", -4.0)
			await _wait(1.3)
			if str(def_of(id)["fact"]) in claim["rebut"]:
				won = true
				used.append(id)
				score += 1
				events.append(["rebut", ci, id])
				shot_dean()
				_thunder()
				await _say("DEAN", claim["good"], 3.4)
				_hide_holo()
				break
			else:
				tried.append(id)
				events.append(["miss", ci, id])
				_sfx("res://audio/sfx/hearing/card_wrong.ogg", -5.0)
				shot_dean()
				await _say("DEAN", "Lovely. Does not answer my claim. Next.", 2.2)
				shot_over_shoulder()
				_hide_holo()
				if ids.size() <= 1:
					break
	_finish_hearing("score", score)

func _thunder() -> void:
	_sfx("res://audio/sfx/hearing/thunder_tiny.ogg", -2.0)
	var tw := create_tween()
	_flash.color = Color(1, 1, 0.9, 0.0)
	tw.tween_property(_flash, "color:a", 0.55, 0.05)
	tw.tween_property(_flash, "color:a", 0.0, 0.5)
	_shake = 0.45
	_toupee_t = 0.0
	_sfx("res://audio/sfx/hearing/toupee_boing.ogg", -5.0)

func _show_holo(e: Dictionary) -> void:
	holo.visible = true
	holo_label.text = "EVIDENCE CARD\n%s\n\n%s" % [e["label"], e["text"]]
	holo.scale = Vector3.ONE * 0.2
	var tw := create_tween()
	tw.tween_property(holo, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _hide_holo() -> void:
	holo.visible = false

func _finish_hearing(kind: String, score := 0) -> void:
	var attempts := int(state.flags.get("hearing_attempts", 0))
	if kind == "empty":
		await _end_scene()
		state.flags["hearing_last"] = "empty"
		main.toast("The dean sent you off to find evidence. No harm done: come back any day, 1:00 to 6:00 PM.")
		return
	attempts += 1
	state.flags["hearing_attempts"] = attempts
	state.flags["hearing_score"] = score
	shot_dean()
	if score >= 2:
		_sfx("res://audio/sfx/hearing/gavel.ogg")
		_sfx("res://audio/sfx/hearing/bus_saved.ogg", -3.0)
		await _say("DEAN", "Two claims, two rebuttals, one toupee. The motion fails. The LAST BUS STAYS.", 3.6)
		state.flags["hearing_done"] = true
		state.flags["hearing_result"] = "saved"
		state.flags["bus_saved"] = true
		MacroSkills.record(state, "hearing", main.clock.day)
		if main.academy:
			main.academy.award(2, "The hearing: the last bus stays", "hearing_saved")
		await _end_scene()
		main.toast("THE LAST BUS STAYS. (2 of 2.) The 23:45 is safe, and the closers get home.")
		return
	if attempts == 1:
		await _say("DEAN", "%d of 2. Close. You may revise your essay ONCE, then present again. The Union is open until six." % score, 3.8)
		state.flags["hearing_result"] = ""
		await _end_scene()
		_revise_pending = true
		main.toast("You may revise your essay once. Walk back to the Student Union door and press E (or keep exploring first).")
		return
	# second attempt, still short: a soft ending
	var res := "partial" if score >= 1 else "none"
	state.flags["hearing_result"] = res
	state.flags["hearing_done"] = true
	if res == "partial" and main.academy:
		main.academy.award(1, "The hearing: one rebuttal", "hearing_partial")
	if res == "partial":
		MacroSkills.record(state, "hearing", main.clock.day)
		await _say("DEAN", "One rebuttal. The last bus is kept on probation, reviewed in the fall. Do ride it, Jules.", 3.8)
	else:
		await _say("DEAN", "The committee will table this until fall. Nothing is cut yet. Go enjoy your summer.", 3.4)
	await _end_scene()
	main.toast("The hearing is over for now: %s" % result_text())

func _end_scene() -> void:
	main.fade_flash()
	cam.current = false
	player.camera.current = true
	player.visible = true
	player.frozen = false
	beats.mode = ""
	running = false
	_hide_holo()
	events.append(["end"])

# ---------- revise (one chance, saved) ----------
func missed_cards() -> Array:
	var out := []
	for id in state.evidence:
		out.append(def_of(id))
	return out

func start_revise() -> void:
	main.terminal.open_revise(missed_cards())
	player.frozen = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func revise_done(text: String) -> void:
	state.essay = text
	state.flags["hearing_revised"] = true
	events.append(["revised", text.length()])
	main.toast("Essay revised and saved. Back to the hearing room.")
	await _wait(0.4)
	start()

func _process(delta: float) -> void:
	if _toupee_t >= 0.0 and toupee:
		_toupee_t += delta
		var t := _toupee_t
		toupee.position.y = 0.3 + (0.35 * sin(minf(t / 1.2, 1.0) * PI) if t < 1.2 else 0.0)
		toupee.rotation.z = 0.35 * sin(minf(t / 1.2, 1.0) * PI)
		if t > 1.4:
			_toupee_t = -1.0
			toupee.position.y = 0.3
			toupee.rotation.z = 0.0
	if _shake > 0.0 and cam and cam.current:
		_shake = maxf(_shake - delta, 0.0)
		cam.h_offset = randf_range(-1, 1) * _shake * 0.08
		cam.v_offset = randf_range(-1, 1) * _shake * 0.05
	elif cam:
		cam.h_offset = 0.0
		cam.v_offset = 0.0
	if running and dean:
		dean.animate(delta, 0.0)
		if jules_stand:
			jules_stand.animate(delta, 0.0)
