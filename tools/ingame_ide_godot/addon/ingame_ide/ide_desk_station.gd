class_name IdeDeskStation
extends Node3D
## Keyboard + mouse front-end (MIT, original): a curved desk monitor showing the IDE. The game calls open(camera) when
## the player interacts with the PC; clicks/drags/wheel on the 3D screen are ray-mapped into the SubViewport, keys go
## to the editor, F11 (or the Full button) toggles fullscreen, Esc leaves fullscreen and then gives control back.

signal opened
signal closed
signal fullscreen_changed(on: bool)

const FULLSCREEN_KEY := KEY_F11

var core: IdeCore
var screen: IdeWorldScreen
var panel: IdePanel
var camera: Camera3D
var is_open := false
var fullscreen := false
var agent_label: Label3D
var presence: IdePresence          # set by IngameIde: seating rules shared with agents
var station_id := ""
signal seat_refused(station: String, occupant: String)
## Sit-down transition (see IdeTransition). Created by enable_transition(); null = old instant open / close.
signal transition_state_changed(old: String, new: String)
signal focus_entered(actor: String)
signal focus_exited(actor: String, reason: String)
var transition: IdeTransition
var transition_active := false      # this open came from the transition (Esc then runs STANDING)
var _full_layer: CanvasLayer
var _full_rect: TextureRect


func setup(c: IdeCore, opts := {}) -> IdeDeskStation:
	core = c
	name = str(opts.get("name", "IdeDeskStation"))
	panel = IdePanel.new()
	panel.setup(core, {"layout": "full", "source": "kbm", "font_size": int(opts.get("font_size", 20))})
	panel.fullscreen_requested.connect(func(): set_fullscreen(not fullscreen))
	screen = IdeWorldScreen.new()
	screen.setup(panel, {"name": "Monitor", "size": opts.get("size", Vector2(1.1, 0.48)), "radius": float(opts.get("radius", 1.6)),
		"px": opts.get("px", Vector2i(1760, 768)), "grabbable": false})
	add_child(screen)
	agent_label = Label3D.new()
	agent_label.name = "AgentTyping"
	agent_label.font = IdeTheme.font()
	agent_label.font_size = 28
	agent_label.pixel_size = 0.0012
	agent_label.modulate = IdeTheme.GOLD
	agent_label.outline_size = 6
	agent_label.position = Vector3(0, screen.size.y * 0.5 + 0.05, 0.02)
	agent_label.visible = false
	add_child(agent_label)
	core.event.connect(_on_core_event)
	_full_layer = CanvasLayer.new()
	_full_layer.layer = 60
	_full_layer.visible = false
	add_child(_full_layer)
	var back := ColorRect.new()
	back.color = Color(0, 0, 0, 0.85)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_full_layer.add_child(back)
	_full_rect = TextureRect.new()
	_full_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_full_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_full_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_full_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_full_layer.add_child(_full_rect)
	return self


func _on_core_event(n: String, _d: Dictionary) -> void:
	if n == "agent_activity":
		agent_label.visible = core.is_agent_active()
		agent_label.text = "AGENT TYPING  " + core.agent_summary()


## A camera transform that frames the monitor from dist metres (tween the player camera here on open, optional).
func view_transform(dist := 0.8) -> Transform3D:
	var c := screen.global_transform * Vector3(0, 0, 0)
	var fwd := screen.global_transform.basis.z.normalized()
	return Transform3D(Basis.looking_at(-fwd, Vector3.UP), c + fwd * dist)


## True when an agent character is sitting at this PC (the human cannot sit there too).
func is_taken() -> bool:
	return presence != null and presence.station_taken_by_other(station_id)


func open(cam: Camera3D) -> void:
	if presence != null and not presence.human_sit(station_id):
		seat_refused.emit(station_id, str(presence.stations[station_id]["occupant"]))
		return
	camera = cam
	is_open = true
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	panel.focus_editor()
	opened.emit()


func close() -> void:
	if not is_open:
		return
	if transition_active and transition != null and transition.state in ["FOCUSED", "SEATED_GLANCE", "SITTING"]:
		transition.request_exit("close")     # animated stand; closed is emitted when standing ends
		return
	set_fullscreen(false)
	is_open = false
	screen.pointer_exit()
	if presence != null:
		presence.human_stand(station_id)
	closed.emit()


# ---------------- sit-down transition ----------------
## Turn on the walk-up -> sit -> focus -> stand transition. opts go to IdeTransition.setup (timings, skip, vr_mode,
## first_person, move_camera, focus_mode, approach_radius, seated_dist, screen_dist).
func enable_transition(opts := {}) -> IdeTransition:
	if transition == null:
		transition = IdeTransition.new().setup(self, opts)
		add_child(transition)
		transition.transition_state_changed.connect(func(o, n): transition_state_changed.emit(o, n))
		transition.focus_entered.connect(func(a): focus_entered.emit(a))
		transition.focus_exited.connect(func(a, r): focus_exited.emit(a, r))
	if presence != null:
		transition.bind_presence(presence, station_id)
	return transition


func update_proximity(player_pos: Vector3) -> void:
	if transition != null:
		transition.update_proximity(player_pos)


## Interact key with the transition on: starts SITTING. Returns false if refused or no transition.
func request_use(cam: Camera3D) -> bool:
	if transition == null:
		return false
	if presence != null:
		transition.bind_presence(presence, station_id)
	return transition.request_use(cam)


func request_exit(reason := "player") -> bool:
	return transition != null and transition.request_exit(reason)


## External interrupt (NPC walks up, phone, danger). Returns "glance", "exit" or "".
func interrupt(reason: String, force_exit := false) -> String:
	return transition.interrupt(reason, force_exit) if transition != null else ""


func resume() -> bool:
	return transition != null and transition.resume()


func transition_state() -> String:
	return transition.state if transition != null else ("FOCUSED" if is_open else "IDLE")


## Called by IdeTransition when FOCUSED begins (human). Seats the human (already reserved) and opens input.
func _transition_focus(cam: Camera3D, full: bool) -> void:
	if not is_open:
		transition_active = true
		open(cam)
	if full:
		set_fullscreen(true)


## Called by IdeTransition on a glance or when standing starts: the IDE stops taking input, seat stays.
func _transition_unfocus() -> void:
	if is_open:
		set_fullscreen(false)
		is_open = false
		screen.pointer_exit()


## Called by IdeTransition when standing ends: free the seat and tell the game control is back.
func _transition_closed() -> void:
	var was_active := transition_active
	transition_active = false
	is_open = false
	if presence != null:
		presence.human_stand(station_id)
	if was_active:
		closed.emit()


func set_fullscreen(on: bool) -> void:
	if on == fullscreen:
		return
	fullscreen = on
	if _full_rect.texture == null:
		_full_rect.texture = screen.viewport.get_texture()
	_full_layer.visible = on
	screen.pointer_exit()
	fullscreen_changed.emit(on)


## Window position -> {"hit", "uv"} for the current mode (fullscreen picture or the 3D monitor via camera ray).
func map_window_point(pos: Vector2) -> Dictionary:
	if fullscreen:
		var win := get_viewport().get_visible_rect().size
		var p := IdeScreenMath.window_to_viewport(pos, Vector2(screen.px), win)
		if p.x < 0:
			return {"hit": false}
		return {"hit": true, "uv": p / Vector2(screen.px)}
	if camera == null:
		return {"hit": false}
	return screen.ray_hit(camera.project_ray_origin(pos), camera.project_ray_normal(pos))


func _input(event: InputEvent) -> void:
	if not is_open:
		return
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Route one input event. Returns true when the IDE used it (the game must not see it).
func handle_event(event: InputEvent) -> bool:
	if event is InputEventKey:
		if event.pressed and not event.echo and event.keycode == KEY_ESCAPE and transition_active and transition != null \
				and not fullscreen and transition.state == "FOCUSED":
			transition.request_exit("player")
			return true
		if event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
			if fullscreen:
				set_fullscreen(false)
			else:
				close()
			return true
		if event.pressed and not event.echo and event.keycode == FULLSCREEN_KEY:
			set_fullscreen(not fullscreen)
			return true
		screen.push_key(event)
		return true
	if event is InputEventMouseMotion or event is InputEventMouseButton:
		var h := map_window_point(event.position)
		if not h.get("hit", false):
			screen.pointer_exit()
			return true
		if event is InputEventMouseButton:
			var kind := "wheel" if event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT] else "button"
			if kind == "wheel" and not event.pressed:
				return true
			screen.pointer_event(h["uv"], kind, event.button_index, event.pressed, event.factor if event.factor > 0 else 1.0)
		else:
			screen.pointer_event(h["uv"], "move")
		return true
	if event is InputEventJoypadButton or event is InputEventJoypadMotion:
		screen.push_key(event)       # optional pad navigation: ui_* actions reach the focused control
		return true
	return false
