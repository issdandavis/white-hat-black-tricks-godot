class_name PBInputGuard
extends RefCounted
## Build Mode borrows keys the game already uses (E interact, F punch, Q board, G drop board, R gestures,
## [ ] clock speed, B soft marker, Ctrl manual, mouse buttons for the Dive sword). The game polls actions with
## Input.is_action_just_pressed(), so consuming the InputEvent is not enough: while Build Mode is on the guard
## takes those actions' events out of the InputMap (and releases them if held), and puts the exact same events back
## when Build Mode ends. Movement, sprint, jump and camera actions are never touched.
## MIT License - original code for White Hat, Black Tricks.

## Actions from godot_slice/scripts/input_config.gd that collide with Build Mode keys (read-only survey, Dec 9).
const DEFAULT_SUSPEND := ["interact", "punch", "board", "drop_board", "marker", "slower", "faster", "skip_hour",
	"manual", "planner", "dive_attack", "dive_parry", "dive_rise_step", "dive_logout", "dive_heavy_mod"]
## Never suspended: the player must keep walking, sprinting, jumping and looking around while building.
const KEEP := ["move_forward", "move_back", "move_left", "move_right", "run", "jump", "cam_left", "cam_right",
	"cam_up", "cam_down"]

var saved := {}   # action -> Array[InputEvent]
var freed := {}   # action -> Array[InputEvent] as they were before free_key()

## Input.is_action_just_pressed() reports a press even when the action is released or unbound later in the same
## frame, and Input updates action state BEFORE any _input() runs. So a toggle key that is also bound to a polled
## action (B = day_one soft marker) can't be cancelled when it is pressed. free_key() moves every action bound to
## `keycode` onto `rebind` (if no other action uses it; otherwise the binding is just dropped) for as long as the
## builder is installed. unfree_key() puts the original events back. Returns {action: "N" | ""}.
func free_key(keycode: Key, rebind: Key = KEY_NONE) -> Dictionary:
	var out := {}
	var rebind_ok := rebind != KEY_NONE and actions_using_key(rebind).is_empty()
	for an in actions_using_key(keycode):
		var a := StringName(an)
		if String(an) in KEEP or freed.has(a):
			continue
		var evs := InputMap.action_get_events(a)
		freed[a] = evs.duplicate()
		InputMap.action_erase_events(a)
		for ev in evs:
			var k := ev as InputEventKey
			if k and (k.physical_keycode == keycode or k.keycode == keycode):
				if rebind_ok:
					var nk := InputEventKey.new()
					nk.physical_keycode = rebind
					InputMap.action_add_event(a, nk)
				continue
			InputMap.action_add_event(a, ev)
		out[String(an)] = OS.get_keycode_string(rebind) if rebind_ok else ""
	return out

func unfree_key() -> void:
	for a in freed.keys():
		if InputMap.has_action(a):
			InputMap.action_erase_events(a)
			for ev in freed[a]:
				InputMap.action_add_event(a, ev)
	freed.clear()

func is_active() -> bool:
	return not saved.is_empty()

## Suspend `actions` (only ones that exist; never KEEP). Returns the names actually suspended.
func suspend(actions: Array) -> PackedStringArray:
	var done := PackedStringArray()
	for a in actions:
		var an := StringName(a)
		if String(a) in KEEP or saved.has(an) or not InputMap.has_action(an):
			continue
		saved[an] = InputMap.action_get_events(an).duplicate()
		if Input.is_action_pressed(an):
			Input.action_release(an)   # let go of held actions (a held punch/sprint-attack must not stay latched)
		InputMap.action_erase_events(an)
		done.append(String(a))
	return done

## Put every suspended action's original events back (idempotent).
func restore() -> PackedStringArray:
	var done := PackedStringArray()
	for an in saved.keys():
		if InputMap.has_action(an):
			InputMap.action_erase_events(an)
			for ev in saved[an]:
				InputMap.action_add_event(an, ev)
			done.append(String(an))
	saved.clear()
	return done

## Which InputMap actions use `keycode` (physical or logical) - for collision reports and tests.
static func actions_using_key(keycode: Key) -> PackedStringArray:
	var out := PackedStringArray()
	for an in InputMap.get_actions():
		for ev in InputMap.action_get_events(an):
			if ev is InputEventKey and ((ev as InputEventKey).physical_keycode == keycode or (ev as InputEventKey).keycode == keycode):
				out.append(String(an))
				break
	return out
