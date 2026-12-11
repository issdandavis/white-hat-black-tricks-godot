class_name CamRigInput
extends RefCounted
## Camera actions + a binding conflict checker (MIT, original). Specs use godot_slice InputConfig's format
## ({"key": "Y"}, {"mouse": 3}, {"pad": "R3"}, {"axis": "LT"}) so Gamer Grok can paste DEFAULTS straight into
## InputConfig.DEFAULTS (and main.gd's `keys` table) and get rebinding for free.
##
## Key choice (checked against godot_slice Dec 11): V = route_view, C = low_cam, K = Build Mode toggle, P = photo
## mode, Q/G/E/F/T/J/B/M taken. Free everywhere outside Build/Photo mode: Y, H, U, I, L, O, X, Z, Alt.
## -> POV cycle = Y; shoulder swap = middle mouse or X; aim = right mouse / LT; breath = Shift / L3 (aim only).

const DEFAULTS := {
	"cam_pov_cycle": [{"key": "Y"}],                      # pad: no free button; see note (Back = save, D-pad full)
	"cam_shoulder_swap": [{"mouse": 3}, {"key": "X"}],    # pad: R3 swaps while aiming (built into CameraRig)
	"cam_aim": [{"mouse": 2}, {"axis": "LT"}],
	"cam_breath": [{"key": "Shift"}, {"pad": "L3"}],      # only read while aiming
}

## Overlaps that are fine because the two actions never matter at the same moment.
const CONTEXT_OK := {
	"cam_breath": ["run", "dive_heavy_mod", "manual"],    # breath is read only while aiming; you can't run/ride and aim
	"cam_aim": ["dive_parry", "raw:rmb_drag_look"],       # Dive owns its own right-mouse ADS (dive.gd); world aim is off in
	                                                      # Dives. player.gd's RMB-drag look goes away when the rig owns look
	"cam_shoulder_swap": ["raw:build_mode_keys", "raw:photo_mode_keys"],  # X only inside Build / Photo mode (rig input off)
	"cam_pov_cycle": [],
}

const PAD := {"A": JOY_BUTTON_A, "B": JOY_BUTTON_B, "X": JOY_BUTTON_X, "Y": JOY_BUTTON_Y,
	"LB": JOY_BUTTON_LEFT_SHOULDER, "RB": JOY_BUTTON_RIGHT_SHOULDER, "BACK": JOY_BUTTON_BACK, "START": JOY_BUTTON_START,
	"L3": JOY_BUTTON_LEFT_STICK, "R3": JOY_BUTTON_RIGHT_STICK, "DUP": JOY_BUTTON_DPAD_UP, "DDOWN": JOY_BUTTON_DPAD_DOWN,
	"DLEFT": JOY_BUTTON_DPAD_LEFT, "DRIGHT": JOY_BUTTON_DPAD_RIGHT}
const AXIS := {"LX": JOY_AXIS_LEFT_X, "LY": JOY_AXIS_LEFT_Y, "RX": JOY_AXIS_RIGHT_X, "RY": JOY_AXIS_RIGHT_Y,
	"LT": JOY_AXIS_TRIGGER_LEFT, "RT": JOY_AXIS_TRIGGER_RIGHT}

## A stable string for comparing specs ("key:Y", "mouse:3", "pad:R3", "axis:LT").
static func spec_id(spec: Dictionary) -> String:
	for k in ["key", "mouse", "pad", "axis"]:
		if spec.has(k):
			return "%s:%s" % [k, str(spec[k]).to_lower()]
	return ""

## Every clash between `proposed` and `existing` (both {action: [spec, ...]}).
## Returns [{action, other, input, context_ok}], sorted; context_ok = listed in CONTEXT_OK.
static func find_conflicts(existing: Dictionary, proposed: Dictionary = DEFAULTS, context_ok: Dictionary = CONTEXT_OK) -> Array:
	var owners := {}
	for a in existing:
		if proposed.has(a):
			continue
		for s in existing[a]:
			var id := spec_id(s)
			if id != "":
				if not owners.has(id):
					owners[id] = []
				owners[id].append(str(a))
	var out: Array = []
	for a in proposed:
		for s in proposed[a]:
			var id := spec_id(s)
			for other in owners.get(id, []):
				out.append({"action": str(a), "other": other, "input": id,
					"context_ok": other in context_ok.get(a, [])})
	out.sort_custom(func(x, y): return str(x["action"]) + str(x["other"]) < str(y["action"]) + str(y["other"]))
	return out

static func hard_conflicts(existing: Dictionary, proposed: Dictionary = DEFAULTS) -> Array:
	return find_conflicts(existing, proposed).filter(func(c): return not c["context_ok"])

static func make_event(spec: Dictionary) -> InputEvent:
	if spec.has("key"):
		var k := InputEventKey.new()
		k.physical_keycode = OS.find_keycode_from_string(str(spec["key"]))
		return k
	if spec.has("mouse"):
		var m := InputEventMouseButton.new()
		m.button_index = int(spec["mouse"]) as MouseButton
		return m
	if spec.has("pad"):
		var b := InputEventJoypadButton.new()
		b.button_index = PAD.get(str(spec["pad"]), JOY_BUTTON_A)
		return b
	if spec.has("axis"):
		var s := str(spec["axis"])
		var j := InputEventJoypadMotion.new()
		j.axis = AXIS.get(s.substr(0, 2), JOY_AXIS_LEFT_X)
		j.axis_value = -1.0 if s.ends_with("-") else 1.0
		return j
	return null

## Add any missing camera action to the InputMap (never touches an action that already exists, so a game that
## registers them through its own InputConfig keeps its rebinds). Returns the actions it added.
static func register(bindings: Dictionary = DEFAULTS, deadzone := 0.25) -> Array:
	var added: Array = []
	for a in bindings:
		if InputMap.has_action(a):
			continue
		InputMap.add_action(a, deadzone)
		for s in bindings[a]:
			var ev := make_event(s)
			if ev:
				InputMap.action_add_event(a, ev)
		added.append(a)
	return added

static func has(action: String) -> bool:
	return InputMap.has_action(action)
