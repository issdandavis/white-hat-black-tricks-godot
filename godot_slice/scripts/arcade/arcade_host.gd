class_name ArcadeHost
extends CanvasLayer
## ArcadeHost (ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md 3.2, 3.7): plays an approved Cafe Row cabinet in a 480x270
## SubViewport. Loads cabinets ONLY from res://arcade/approved/<id>/ and only ids listed in index.json
## (agent-written lab code never loads here). Created lazily by main.arcade(), so nothing exists until first use.
##   Human: [E] at the Cafe Row arcade station pays the flat Fun +20 / Energy -2 / $1 / 15 min (needs.gd, unchanged),
##          then opens this modal (Parry Pulse). Esc leaves early; the score still counts. [E]/Esc closes the result.
##   Bridge: arcade_list / arcade_start / arcade_step / arcade_stop drive `session` lock-step (agent_bridge.gd);
##          the viewport renders only when a step asks for views:["arcade"] (agent_views.gd).
## Results go to the save: flags.arcade = {hi: {cabinet: best score}, plays} (additive, no version bump).

const ROOT := "res://arcade/approved"
const INDEX := "res://arcade/approved/index.json"
const DEFAULT_CABINET := "parry_pulse"
## Buttons and help line of a cabinet whose cabinet.json has no "actions" / "prompts" (Parry Pulse).
## Never use `interact` as a game button: [E] closes the result.
const DEFAULT_ACTIONS := {"parry": ["dive_parry"], "dodge": ["dive_dodge"], "attack": ["dive_attack"]}
const DEFAULT_PROMPTS := {
	"keys": "PARRY [C / right-click]   DODGE [Space]   ATTACK [F / click] tap / hold",
	"pad": "PARRY [LB]   DODGE [A]   ATTACK [X] tap / hold",
	"touch": "tap PARRY · DODGE (left)   ATTACK (right) tap / hold",   # Dec 10 mobile: the on-screen buttons
}
const RESULT_MIN_S := 0.7     # a result stays up at least this long (a late button must not close it)

## The player stepped back from the machine (after a result, or in the middle of a round).
signal closed(cabinet: String, result: Dictionary)

var main: Node
var session := ArcadeSession.new(ROOT, INDEX)
var vp: SubViewport
var view: Control
var cont: SubViewportContainer
var backdrop: ColorRect
var hint: Label
var is_open := false          # the human modal (never true in bridge runs)
var _shown := ""
var _result_s := 0.0          # how long the result has been up
var _sounds := {}             # path -> its player

func setup(m: Node) -> ArcadeHost:
	main = m
	name = "ArcadeHost"
	layer = 40
	process_mode = Node.PROCESS_MODE_ALWAYS
	backdrop = ColorRect.new()
	backdrop.color = Color(0.03, 0.02, 0.06, 0.92)
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.visible = false
	add_child(backdrop)
	cont = SubViewportContainer.new()
	cont.stretch = true
	cont.stretch_shrink = 2                   # the cabinet renders at 480x270 and is shown 2x (crisp, nearest)
	cont.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	cont.size = Vector2(960, 540)
	cont.position = Vector2(160, 70)          # centred in the 1280x720 canvas
	cont.visible = false
	add_child(cont)
	vp = SubViewport.new()
	vp.name = "ArcadeView"
	vp.size = Vector2i(480, 270)
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.process_mode = Node.PROCESS_MODE_ALWAYS
	cont.add_child(vp)
	vp.size = Vector2i(480, 270)
	hint = Label.new()
	hint.position = Vector2(160, 620)
	hint.size = Vector2(960, 30)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.visible = false
	add_child(hint)
	return self

## Put the running cabinet's view.tscn into the viewport (bridge and modal both call this after a start).
func attach_view() -> void:
	if session.sim == null:
		return
	if view and _shown == session.cabinet:
		view.set("sim", session.sim)
		return
	if view:
		view.queue_free()
		view = null
	var vf := str(session.manifest.get("view", "view.tscn")) if typeof(session.manifest) == TYPE_DICTIONARY else "view.tscn"
	var vpath := "%s/%s/%s" % [ROOT, session.cabinet, vf]
	if ResourceLoader.exists(vpath):
		view = (load(vpath) as PackedScene).instantiate()
		vp.add_child(view)
		view.set("sim", session.sim)
		_shown = session.cabinet
		if view.has_signal("sound"):
			view.connect("sound", _play_sound)

## A cabinet names its sounds in cabinet.json ("sounds": {"stomp": "res://audio/..."}); its view only says which one.
func _play_sound(id: String) -> void:
	var path := str(session.manifest.get("sounds", {}).get(id, ""))
	if not is_open or path == "" or not ResourceLoader.exists(path):
		return
	if not _sounds.has(path):
		var p := AudioStreamPlayer.new()
		p.stream = load(path)
		p.bus = "SFX"
		p.volume_db = -6.0
		add_child(p)
		_sounds[path] = p
	(_sounds[path] as AudioStreamPlayer).play()

## Human play from the Cafe Row machine. Returns false (and changes nothing) if no cabinet is approved.
func open_modal(cabinet := DEFAULT_CABINET, s := 1) -> bool:
	if not cabinet in session.ids():
		return false
	var r := session.start(cabinet, s, {})
	if r.has("error"):
		return false
	attach_view()
	if view:
		var device := "touch" if TouchControls.is_active() else ("pad" if InputConfig.last_device == "pad" else "keys")
		view.set("prompts", str(session.manifest.get("prompts", DEFAULT_PROMPTS).get(device, "")))
	is_open = true
	backdrop.visible = true
	cont.visible = true
	hint.visible = true
	hint.text = "Exit (top right): walk away (your score still counts)" if TouchControls.is_active() else "Esc: walk away (your score still counts)"
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	main.player.frozen = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return true

func _physics_process(d: float) -> void:
	if not is_open or session.sim == null:
		return
	if session.active and Input.is_action_just_pressed("ui_cancel"):
		_finish()
		_close()
		return
	if not session.active or session.sim.is_done():
		if session.active:
			_finish()
			_result_s = 0.0
			hint.text = "Back: step back from the machine" if TouchControls.is_active() else "[E] / Esc: step back from the machine"
			return
		_result_s += d
		if _result_s >= RESULT_MIN_S and (Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("ui_cancel")):
			_close()
		return
	var acts: Dictionary = session.manifest.get("actions", DEFAULT_ACTIONS)
	var inp := {}
	for k in acts:
		inp[k] = acts[k].any(func(a): return Input.is_action_pressed(a))
	var r := session.step(inp, 1)
	if view and view.has_method("show_events"):
		view.show_events(r.get("events", []))

func _finish() -> Dictionary:
	var r := session.stop()
	var best := record(main.state, r)
	# Walking away still saves the high score. Only a completed, scoring round trains timing.
	if r.get("done", false) and int(r["score"]) > 0:
		MacroSkills.record(main.state, "arcade", main.clock.day, session.cabinet)
	main.toast("%s: %d · tier %s%s" % [str(session.manifest.get("title", session.cabinet)), int(r["score"]), str(r["tier"]), "  ·  NEW HIGH SCORE" if best else ""])
	return r

func _close() -> void:
	is_open = false
	backdrop.visible = false
	cont.visible = false
	hint.visible = false
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.player.frozen = false
	closed.emit(session.cabinet, session.last_result)

## Best score on this cabinet so far (0 = never played).
static func hi(st: GameState, cabinet: String) -> int:
	return int(save_block(st)["hi"].get(cabinet, 0))

## Save a finished (or abandoned) run: plays + 1, best score per cabinet. Returns true on a new high score.
static func record(st: GameState, r: Dictionary) -> bool:
	var a = st.flags.get("arcade", null)
	if typeof(a) != TYPE_DICTIONARY:
		a = {}
	if typeof(a.get("hi", null)) != TYPE_DICTIONARY:
		a["hi"] = {}
	a["plays"] = int(a.get("plays", 0)) + 1
	var cab := str(r.get("cabinet", ""))
	var sc := int(r.get("score", 0))
	var newbest: bool = not a["hi"].has(cab) or sc > int(a["hi"][cab])
	if newbest:
		a["hi"][cab] = sc
	st.flags["arcade"] = a
	return newbest

static func save_block(st: GameState) -> Dictionary:
	var a = st.flags.get("arcade", {})
	if typeof(a) != TYPE_DICTIONARY:
		a = {}
	var hi := {}
	if typeof(a.get("hi", null)) == TYPE_DICTIONARY:
		for k in a["hi"]:
			hi[str(k)] = int(a["hi"][k])        # JSON loads numbers as floats; scores are ints
	return {"hi": hi, "plays": int(a.get("plays", 0))}
