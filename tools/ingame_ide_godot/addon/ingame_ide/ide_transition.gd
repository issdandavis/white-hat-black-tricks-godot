class_name IdeTransition
extends Node
## Sit-down / stand-up transition for a desk PC (MIT, original). Ideas from pc_transition_research.md, no game code.
##
##   IDLE -> APPROACH (player within prompt range) -> SITTING (sit pose + camera lerp to the seated view, then a
##   dolly to the screen) -> FOCUSED (diegetic on the monitor, or fullscreen) -> STANDING (exit, reversed) -> IDLE
##   FOCUSED --interrupt(reason)--> SEATED_GLANCE (camera pulls back, IDE stops taking input, still seated)
##   SEATED_GLANCE --resume()--> FOCUSED,  --request_exit()--> STANDING;  danger reasons exit straight away.
## The world is never paused. VR: no camera motion; a fade out / panel placement / fade in instead.
## Agents: the same states, driven by the API sit / stand calls through IdePresence, with the same timings.
## Camera: the station moves the given Camera3D only when move_camera is true; otherwise it emits
## camera_pose_requested(xform, seconds, phase) and the game moves its own camera rig.

signal transition_state_changed(old: String, new: String)
signal focus_entered(actor: String)
signal focus_exited(actor: String, reason: String)
signal sit_pose_requested(actor: String, station: String)
signal stand_pose_requested(actor: String, station: String)
signal glance_requested(actor: String, reason: String)
signal prompt_changed(visible: bool, text: String)
signal camera_pose_requested(xform: Transform3D, seconds: float, phase: String)
signal vr_fade_changed(alpha: float)
signal vr_panels_place_requested(show: bool)
signal seat_refused(station: String, occupant: String)
signal interrupted(reason: String, outcome: String)

const STATES := ["IDLE", "APPROACH", "SITTING", "FOCUSED", "SEATED_GLANCE", "STANDING"]
## Defaults chosen from the research (no source published timings; see research/pc_transition_research.md).
const DEFAULT_TIMINGS := {
	"sit": 0.8,            # sit animation length (pose hook fires at the start of SITTING)
	"camera_lerp": 0.55,   # walking camera -> seated over-the-shoulder view
	"dolly": 0.45,         # seated view -> close on the screen
	"glance": 0.35,        # pull back to the seated view on an interrupt, and back to the screen on resume
	"exit_dolly": 0.4,     # screen -> seated view on exit
	"stand": 0.7,          # seated view -> walking camera, stand animation
	"vr_fade": 0.25,       # VR fade out / in (no camera motion)
}
const EXIT_REASONS := ["danger", "alarm", "caught", "combat", "forced"]

var station: Node3D
var station_id := ""
var presence: IdePresence
var state := "IDLE"
var phase := ""
var actor := ""             # "" none, "player" human, or an agent character id
var actor_kind := ""        # "human" | "agent"
var camera: Camera3D
var move_camera := true
var vr_mode := false
var skip := false           # accessibility: instant transitions
var first_person := false
var focus_mode := "diegetic"   # "diegetic" | "fullscreen"
var approach_radius := 2.2
var seated_dist := 1.25
var screen_dist := 0.62
var timings := DEFAULT_TIMINGS.duplicate()
var fade_alpha := 0.0
var player_near := false
var last_interrupt := ""
var walk_xf := Transform3D.IDENTITY
var prompt: Label3D
var _t := 0.0
var _dur := 0.0
var _from := Transform3D.IDENTITY
var _to := Transform3D.IDENTITY
var _focused_once := false
var _exit_reason := ""
var _resume_placed := false
var _fade_layer: CanvasLayer
var _fade_rect: ColorRect
var _bound := false


func setup(st: Node3D, opts := {}) -> IdeTransition:
	station = st
	name = "IdeTransition"
	timings.merge(opts.get("timings", {}), true)
	for k in ["move_camera", "vr_mode", "skip", "first_person", "focus_mode", "approach_radius", "seated_dist", "screen_dist"]:
		if opts.has(k):
			set(k, opts[k])
	if first_person:
		seated_dist = float(opts.get("seated_dist", 0.95))
	prompt = Label3D.new()
	prompt.name = "UsePrompt"
	prompt.font = IdeTheme.font()
	prompt.font_size = 30
	prompt.pixel_size = 0.0014
	prompt.modulate = IdeTheme.GOLD
	prompt.outline_size = 8
	prompt.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	prompt.no_depth_test = true
	prompt.visible = false
	station.add_child(prompt)
	var sy: float = station.screen.size.y if "screen" in station and station.screen != null else 0.5
	prompt.position = Vector3(0, sy * 0.5 + 0.16, 0.02)
	_fade_layer = CanvasLayer.new()
	_fade_layer.layer = 90
	_fade_layer.visible = false
	add_child(_fade_layer)
	_fade_rect = ColorRect.new()
	_fade_rect.color = Color(0, 0, 0, 0)
	_fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade_layer.add_child(_fade_rect)
	set_process(true)
	return self


## Bind to the shared seating rules (called by the station once presence is known).
func bind_presence(p: IdePresence, id: String) -> void:
	if _bound or p == null:
		return
	_bound = true
	presence = p
	station_id = id
	presence.character_sat.connect(_on_character_sat)
	presence.character_stood.connect(_on_character_stood)


func _process(delta: float) -> void:
	if not _bound and "presence" in station and station.presence != null:
		bind_presence(station.presence, station.station_id)
	advance(delta)


# ---------------- views ----------------
func _view(dist: float) -> Transform3D:
	if station.has_method("view_transform"):
		return station.view_transform(dist)
	return station.global_transform


func seated_view() -> Transform3D:
	return _view(seated_dist)


func screen_view() -> Transform3D:
	return _view(screen_dist)


func _ease(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


func _set_camera(xf: Transform3D, seconds: float, ph: String) -> void:
	camera_pose_requested.emit(xf, seconds, ph)
	if move_camera and camera != null and is_instance_valid(camera) and not vr_mode:
		camera.global_transform = xf


func _lerp_camera(a: float) -> void:
	var xf := _from.interpolate_with(_to, _ease(a))
	if move_camera and camera != null and is_instance_valid(camera) and not vr_mode:
		camera.global_transform = xf


func _set_fade(a: float) -> void:
	fade_alpha = clampf(a, 0.0, 1.0)
	_fade_rect.color = Color(0, 0, 0, fade_alpha)
	_fade_layer.visible = fade_alpha > 0.001
	vr_fade_changed.emit(fade_alpha)


func _go(new_state: String) -> void:
	if new_state == state:
		return
	var old := state
	state = new_state
	transition_state_changed.emit(old, new_state)
	_update_prompt()


func _taken_by_other() -> bool:
	if presence == null or not presence.stations.has(station_id):
		return false
	var occ := str(presence.stations[station_id]["occupant"])
	return occ != "" and occ != actor


func prompt_text() -> String:
	if _taken_by_other():
		return "PC in use"
	return "E  Use PC"


func _update_prompt() -> void:
	var vis := state == "APPROACH"
	if prompt.visible != vis or (vis and prompt.text != prompt_text()):
		prompt.visible = vis
		prompt.text = prompt_text()
		prompt_changed.emit(vis, prompt.text)


func is_busy() -> bool:
	return state in ["SITTING", "FOCUSED", "SEATED_GLANCE", "STANDING"]


## True while the IDE should take keyboard / mouse input.
func accepts_ide_input() -> bool:
	return state == "FOCUSED" and actor_kind == "human"


# ---------------- human ----------------
## Feed the player's position each frame (or call set_near). IDLE <-> APPROACH.
func desk_refused(occ: String) -> void:
	if station.has_signal("seat_refused"):
		station.emit_signal("seat_refused", station_id, occ)


func update_proximity(player_pos: Vector3) -> void:
	set_near(station.global_position.distance_to(player_pos) <= approach_radius)


func set_near(near: bool) -> void:
	player_near = near
	if state == "IDLE" and near:
		_go("APPROACH")
	elif state == "APPROACH" and not near:
		_go("IDLE")
	elif state == "APPROACH":
		_update_prompt()


## Player pressed the interact key. Returns false when refused (seat taken, or not in a state that can sit).
func request_use(cam: Camera3D) -> bool:
	if presence != null and presence.stations.has(station_id):
		var busy_occ := str(presence.stations[station_id]["occupant"])
		if busy_occ != "" and busy_occ != IdePresence.HUMAN:
			seat_refused.emit(station_id, busy_occ)
			desk_refused(busy_occ)
			return false
	if state in ["SITTING", "FOCUSED", "SEATED_GLANCE", "STANDING"]:
		return false
	if presence != null and presence.stations.has(station_id):
		var occ := str(presence.stations[station_id]["occupant"])
		if occ != "" and occ != IdePresence.HUMAN:
			seat_refused.emit(station_id, occ)
			desk_refused(occ)
			return false
		if not presence.human_sit(station_id):
			seat_refused.emit(station_id, str(presence.stations[station_id]["occupant"]))
			return false
	camera = cam
	if cam != null:
		walk_xf = cam.global_transform
	actor = IdePresence.HUMAN
	actor_kind = "human"
	_start_sitting()
	return true


## Leave the PC (Esc, or the game). Works from SITTING, FOCUSED and SEATED_GLANCE.
func request_exit(reason := "player") -> bool:
	if state not in ["SITTING", "FOCUSED", "SEATED_GLANCE"]:
		return false
	_exit_reason = reason
	if actor_kind == "agent":
		# free the seat through presence so the API sees the agent standing; _on_character_stood starts STANDING
		var sid := _session_of(actor)
		if presence != null and sid != "":
			presence.stand(sid)
			return true
	_start_standing()
	return true


func _session_of(cid: String) -> String:
	if presence == null or not presence.characters.has(cid):
		return ""
	return str(presence.characters[cid].get("owner", ""))


## External interrupt, e.g. an NPC walking up or a phone ringing. Pops out to SEATED_GLANCE, or exits on danger.
## Returns "glance", "exit" or "" (nothing to interrupt).
func interrupt(reason: String, force_exit := false) -> String:
	last_interrupt = reason
	if state not in ["FOCUSED", "SITTING"]:
		return ""
	var r := reason.to_lower()
	var leave := force_exit or EXIT_REASONS.any(func(k): return r.contains(k))
	if leave:
		interrupted.emit(reason, "exit")
		request_exit(reason)
		return "exit"
	if state == "SITTING":
		return ""       # still sitting down: a soft interrupt waits until focused
	_start_glance(reason)
	interrupted.emit(reason, "glance")
	return "glance"


## Back to the screen after a glance.
func resume() -> bool:
	if state != "SEATED_GLANCE":
		return false
	phase = "resume"
	_resume_placed = false
	_t = 0.0
	_dur = 0.0 if skip else (float(timings["vr_fade"]) * 2.0 if vr_mode else float(timings["glance"]))
	_from = seated_view()
	_to = screen_view()
	if vr_mode:
		if _dur <= 0.0:
			vr_panels_place_requested.emit(true)
			_enter_focus()
		return true
	camera_pose_requested.emit(_to, _dur, "resume")
	if _dur <= 0.0:
		_enter_focus()
	return true


# ---------------- phases ----------------
func _start_sitting() -> void:
	_focused_once = false
	_go("SITTING")
	sit_pose_requested.emit(actor, station_id)
	_t = 0.0
	if skip:
		phase = "skip"
		if vr_mode:
			vr_panels_place_requested.emit(true)
		elif actor_kind == "human":
			_set_camera(screen_view(), 0.0, "screen")
		_enter_focus()
		return
	if vr_mode:
		phase = "vr_fade_out"
		_dur = float(timings["vr_fade"])
		return
	phase = "to_seated"
	_dur = maxf(float(timings["camera_lerp"]), 0.001)
	_from = walk_xf if actor_kind == "human" else seated_view()
	_to = seated_view()
	if actor_kind == "human":
		camera_pose_requested.emit(seated_view(), _dur, "to_seated")


func _enter_focus() -> void:
	phase = "focused"
	if vr_mode and fade_alpha > 0.0:
		_set_fade(0.0)
	_go("FOCUSED")
	if actor_kind == "human" and station.has_method("_transition_focus"):
		station._transition_focus(camera, focus_mode == "fullscreen")
	_focused_once = true
	focus_entered.emit(actor)


func _start_glance(reason: String) -> void:
	_go("SEATED_GLANCE")
	phase = "glance"
	_t = 0.0
	_dur = 0.0 if skip else (float(timings["vr_fade"]) if vr_mode else float(timings["glance"]))
	_from = screen_view()
	_to = seated_view()
	if actor_kind == "human" and station.has_method("_transition_unfocus"):
		station._transition_unfocus()
	focus_exited.emit(actor, reason)
	glance_requested.emit(actor, reason)
	if not vr_mode and actor_kind == "human":
		camera_pose_requested.emit(seated_view(), _dur, "glance")
	if _dur <= 0.0:
		if vr_mode:
			vr_panels_place_requested.emit(false)
		elif actor_kind == "human":
			_set_camera(seated_view(), 0.0, "glance")
		phase = "glance_hold"


func _start_standing() -> void:
	var was_focused := state == "FOCUSED"
	if station.has_method("set_fullscreen"):
		station.set_fullscreen(false)
	if actor_kind == "human" and station.has_method("_transition_unfocus"):
		station._transition_unfocus()
	_go("STANDING")
	if was_focused:
		focus_exited.emit(actor, _exit_reason)
	stand_pose_requested.emit(actor, station_id)
	_t = 0.0
	if skip:
		phase = "skip"
		_finish_standing()
		return
	if vr_mode:
		phase = "vr_exit_fade_out"
		_dur = float(timings["vr_fade"])
		return
	phase = "exit_dolly" if _focused_once else "exit_stand"
	if phase == "exit_dolly":
		_dur = float(timings["exit_dolly"])
		_from = camera.global_transform if (camera != null and actor_kind == "human" and move_camera) else screen_view()
		_to = seated_view()
		if actor_kind == "human":
			camera_pose_requested.emit(seated_view(), _dur, "exit_dolly")
	else:
		_begin_exit_stand()


func _begin_exit_stand() -> void:
	phase = "exit_stand"
	_t = 0.0
	_dur = float(timings["stand"])
	_from = seated_view()
	_to = walk_xf
	if actor_kind == "human":
		camera_pose_requested.emit(walk_xf, _dur, "exit_stand")


func _finish_standing() -> void:
	if actor_kind == "human":
		if not vr_mode:
			_set_camera(walk_xf, 0.0, "exit_stand")
		else:
			if phase != "vr_exit_fade_in":
				vr_panels_place_requested.emit(false)
			_set_fade(0.0)
		if presence != null:
			presence.human_stand(station_id)
		if station.has_method("_transition_closed"):
			station._transition_closed()
	phase = ""
	actor = ""
	actor_kind = ""
	_go("APPROACH" if player_near else "IDLE")


## Advance the transition by delta seconds (called from _process; tests may call it directly).
func advance(delta: float) -> void:
	if phase in ["", "focused", "glance_hold", "skip"]:
		return
	_t += delta
	var a := 1.0 if _dur <= 0.0 else clampf(_t / _dur, 0.0, 1.0)
	match phase:
		"to_seated":
			if actor_kind == "human":
				_lerp_camera(a)
			if a >= 1.0:
				phase = "dolly"
				_t = 0.0
				_dur = maxf(float(timings["dolly"]), 0.001)
				_from = seated_view()
				_to = screen_view()
				if actor_kind == "human":
					camera_pose_requested.emit(screen_view(), _dur, "dolly")
		"dolly":
			if actor_kind == "human":
				_lerp_camera(a)
			if a >= 1.0:
				_enter_focus()
		"vr_fade_out":
			_set_fade(a)
			if a >= 1.0:
				vr_panels_place_requested.emit(true)
				phase = "vr_fade_in"
				_t = 0.0
		"vr_fade_in":
			_set_fade(1.0 - a)
			if a >= 1.0:
				_enter_focus()
		"glance":
			if not vr_mode and actor_kind == "human":
				_lerp_camera(a)
			elif vr_mode:
				_set_fade(a)
			if a >= 1.0:
				if vr_mode:
					vr_panels_place_requested.emit(false)
				phase = "glance_hold"
		"resume":
			if vr_mode:
				if a >= 0.5:
					if not _resume_placed:
						_resume_placed = true
						vr_panels_place_requested.emit(true)
					_set_fade(2.0 * (1.0 - a))
				else:
					_set_fade(2.0 * a)
			elif actor_kind == "human":
				_lerp_camera(a)
			if a >= 1.0:
				_enter_focus()
		"exit_dolly":
			if actor_kind == "human":
				_lerp_camera(a)
			if a >= 1.0:
				_begin_exit_stand()
		"exit_stand":
			if actor_kind == "human":
				_lerp_camera(a)
			if a >= 1.0:
				_finish_standing()
		"vr_exit_fade_out":
			_set_fade(a)
			if a >= 1.0:
				vr_panels_place_requested.emit(false)
				phase = "vr_exit_fade_in"
				_t = 0.0
		"vr_exit_fade_in":
			_set_fade(1.0 - a)
			if a >= 1.0:
				_finish_standing()


## Seconds from request_use to FOCUSED with the current settings.
func enter_seconds() -> float:
	if skip:
		return 0.0
	if vr_mode:
		return float(timings["vr_fade"]) * 2.0
	return float(timings["camera_lerp"]) + float(timings["dolly"])


func exit_seconds() -> float:
	if skip:
		return 0.0
	if vr_mode:
		return float(timings["vr_fade"]) * 2.0
	return float(timings["exit_dolly"]) + float(timings["stand"])


# ---------------- agents (API sit / stand through IdePresence) ----------------
func _on_character_sat(cid: String, st: String) -> void:
	if st != station_id or cid == IdePresence.HUMAN:
		return
	if actor == cid and is_busy():
		return
	actor = cid
	actor_kind = "agent"
	camera = null
	_start_sitting()


func _on_character_stood(cid: String, st: String) -> void:
	if st != station_id or cid != actor or actor_kind != "agent":
		return
	if state == "STANDING":
		return
	_exit_reason = "stand"
	_start_standing()


## Snapshot for tests, the API or debugging.
func describe() -> Dictionary:
	return {"state": state, "phase": phase, "actor": actor, "actor_kind": actor_kind, "vr": vr_mode, "skip": skip,
		"fade": fade_alpha, "prompt": prompt.visible, "prompt_text": prompt.text}
