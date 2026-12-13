class_name InputConfig
extends RefCounted
## Dec 9 controls: ONE InputMap with keyboard, mouse and gamepad defaults, rebind-ready.
## DEFAULTS is the single table of every player action (Main.setup_input() calls apply()). Player overrides
## live in user://input_bindings.json ({action: [event spec, ...]}), separate from the save game:
##   InputConfig.rebind("dive_parry", [{"key": "Q"}, {"pad": "LB"}]); InputConfig.save_user()
##   InputConfig.reset_defaults()
## Event specs: {"key": "W"} physical key name (OS.find_keycode_from_string), {"mouse": 1|2|3},
## {"pad": "A"|"B"|"X"|"Y"|"LB"|"RB"|"BACK"|"START"|"L3"|"R3"|"DUP"|"DDOWN"|"DLEFT"|"DRIGHT"},
## {"axis": "LX-"|"LX+"|"LY-"|"LY+"|"RX-"|"RX+"|"RY-"|"RY+"|"LT"|"RT"}.
## Action names the agent bridge presses (agent_actions.gd BUTTONS) are unchanged.
## Prompts: glyph("interact") gives "E" or "X" for the device used last (note_event() from Main._input).

const USER_PATH := "user://input_bindings.json"
const DEADZONE := 0.25

const DEFAULTS := {
	# on foot / board
	"move_forward": [{"key": "W"}, {"axis": "LY-"}], "move_back": [{"key": "S"}, {"axis": "LY+"}],
	"move_left": [{"key": "A"}, {"axis": "LX-"}], "move_right": [{"key": "D"}, {"axis": "LX+"}],
	"cam_left": [{"key": "Left"}, {"axis": "RX-"}], "cam_right": [{"key": "Right"}, {"axis": "RX+"}],
	"cam_up": [{"key": "Up"}, {"axis": "RY-"}], "cam_down": [{"key": "Down"}, {"axis": "RY+"}],
	"run": [{"key": "Shift"}, {"pad": "RB"}], "jump": [{"key": "Space"}, {"pad": "A"}],
	"interact": [{"key": "E"}, {"pad": "X"}], "punch": [{"key": "F"}, {"pad": "Y"}],
	"board": [{"key": "Q"}, {"pad": "B"}], "drop_board": [{"key": "G"}, {"pad": "DLEFT"}],
	"trick_flip": [{"key": "Z"}, {"axis": "RT+"}], "grab": [{"key": "X"}, {"axis": "LT+"}],     # Dec 12 skatepark air tricks
	"manual": [{"key": "Ctrl"}, {"pad": "L3"}], "low_cam": [{"key": "C"}, {"pad": "R3"}],
	"route_view": [{"key": "V"}, {"pad": "DUP"}], "map": [{"key": "M"}, {"pad": "DDOWN"}],
	# clock / system / debug
	"skip_hour": [{"key": "T"}, {"pad": "LB"}], "slower": [{"key": "BracketLeft"}], "faster": [{"key": "BracketRight"}],
	"help": [{"key": "F1"}], "pause_game": [{"key": "Escape"}, {"pad": "START"}], "quality": [{"key": "F2"}],
	"save": [{"key": "F5"}, {"pad": "BACK"}], "load": [{"key": "F9"}], "new_game": [{"key": "F8"}],
	"planner": [{"key": "J"}], "marker": [{"key": "B"}],
	# Lampwell Threshold sword (was raw keys + mouse buttons in dive_melee.gd: no pad, no rebinding)
	"dive_attack": [{"mouse": 1}, {"key": "F"}, {"pad": "X"}],      # tap = light; hold 0.40 s and release = heavy
	"dive_heavy_mod": [{"key": "Shift"}],                            # legacy: held while attacking = heavy at once
	"dive_parry": [{"mouse": 2}, {"key": "C"}, {"pad": "LB"}],
	"dive_dodge": [{"key": "Space"}, {"pad": "A"}],
	"dive_rise_step": [{"key": "R"}, {"pad": "RB"}],
	"dive_logout": [{"key": "E"}, {"pad": "Y"}],                    # hold 0.5 s
}

const PAD := {"A": JOY_BUTTON_A, "B": JOY_BUTTON_B, "X": JOY_BUTTON_X, "Y": JOY_BUTTON_Y,
	"LB": JOY_BUTTON_LEFT_SHOULDER, "RB": JOY_BUTTON_RIGHT_SHOULDER, "BACK": JOY_BUTTON_BACK, "START": JOY_BUTTON_START,
	"L3": JOY_BUTTON_LEFT_STICK, "R3": JOY_BUTTON_RIGHT_STICK, "DUP": JOY_BUTTON_DPAD_UP, "DDOWN": JOY_BUTTON_DPAD_DOWN,
	"DLEFT": JOY_BUTTON_DPAD_LEFT, "DRIGHT": JOY_BUTTON_DPAD_RIGHT}
const AXIS := {"LX": JOY_AXIS_LEFT_X, "LY": JOY_AXIS_LEFT_Y, "RX": JOY_AXIS_RIGHT_X, "RY": JOY_AXIS_RIGHT_Y,
	"LT": JOY_AXIS_TRIGGER_LEFT, "RT": JOY_AXIS_TRIGGER_RIGHT}

static var user := {}            # action -> [spec] overrides loaded from USER_PATH
static var last_device := "kbm"  # "kbm" or "pad", for prompts
## Control settings (user://controls_settings.json): sprint = "double_tap" (default, the old tap-then-hold),
## "hold" (hold Run = sprint, no jog) or "toggle" (press Run to switch sprint on/off; stops when you stop).
const SETTINGS_PATH := "user://controls_settings.json"
static var sprint_mode := "double_tap"
## Dec 10 mobile: on-screen touch controls (touch_controls.gd): "auto" (show on a touchscreen / first touch), "on", "off".
static var touch_mode := "auto"

static func load_settings() -> void:
	sprint_mode = "double_tap"
	touch_mode = "auto"
	if "--default-input" in OS.get_cmdline_user_args() or not FileAccess.file_exists(SETTINGS_PATH):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(SETTINGS_PATH))
	if typeof(d) == TYPE_DICTIONARY and str(d.get("sprint", "")) in ["double_tap", "hold", "toggle"]:
		sprint_mode = str(d["sprint"])
	if typeof(d) == TYPE_DICTIONARY:
		GlyphDB.load_settings(d)       # "pad_style": "auto" | "xbox" | "ps" (prompt glyph set)
		if str(d.get("touch_controls_mode", "")) in ["auto", "on", "off"]:
			touch_mode = str(d["touch_controls_mode"])

static func save_settings() -> void:
	var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"sprint": sprint_mode, "pad_style": GlyphDB.pad_style, "touch_controls_mode": touch_mode}, "  "))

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

## The composed default table: DEFAULTS with the keyboard keys taken from Main.setup_input()'s `keys` table
## (that table stays the keyboard source of truth; tests/controls_regression reads it).
static var table: Dictionary = {}

static func _t() -> Dictionary:
	return table if not table.is_empty() else DEFAULTS

static func compose(main_keys: Dictionary, base: Dictionary = DEFAULTS) -> Dictionary:
	var out := base.duplicate(true)
	for a in main_keys:
		var specs: Array = []
		for k in main_keys[a]:
			specs.append({"key": OS.get_keycode_string(int(k))})
		for spec in out.get(a, []):
			if not spec.has("key"):
				specs.append(spec)
		out[a] = specs
	return out

static func bindings(action: String) -> Array:
	return user.get(action, _t().get(action, []))

## Build every action from DEFAULTS + user overrides. Safe to call again after a rebind.
static func apply(main_keys: Dictionary = {}, base: Dictionary = DEFAULTS) -> void:
	if not main_keys.is_empty():
		table = compose(main_keys, base)
	load_user()
	load_settings()
	for a in _t():
		if InputMap.has_action(a):
			InputMap.action_erase_events(a)
		else:
			InputMap.add_action(a, DEADZONE)
		for spec in bindings(a):
			var ev := make_event(spec)
			if ev != null:
				InputMap.action_add_event(a, ev)

static func load_user() -> void:
	user = {}
	if not FileAccess.file_exists(USER_PATH) or "--default-input" in OS.get_cmdline_user_args():
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(USER_PATH))
	if typeof(d) == TYPE_DICTIONARY:
		for a in d:
			if _t().has(a) and typeof(d[a]) == TYPE_ARRAY:
				user[a] = d[a]

static func save_user() -> void:
	var f := FileAccess.open(USER_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(user, "  ", true))

## Rebind one action. On a conflict (same key/button already on another action in the same mode group)
## the two swap, so nothing is left unbound. Returns the action that was swapped with ("" = none).
static func rebind(action: String, specs: Array) -> String:
	if not _t().has(action):
		return ""
	var swapped := ""
	var group := "dive" if action.begins_with("dive_") else "world"
	for other in _t():
		if other == action or (("dive" if str(other).begins_with("dive_") else "world") != group):
			continue
		var ob: Array = bindings(other).duplicate(true)
		var changed := false
		for spec in specs:
			if spec in ob:
				ob.erase(spec)
				for old in bindings(action):
					if old.keys() == spec.keys() and not old in ob:
						ob.append(old)
				changed = true
		if changed:
			user[other] = ob
			swapped = other
	user[action] = specs.duplicate(true)
	apply_one(action)
	if swapped != "":
		apply_one(swapped)
	return swapped

static func apply_one(a: String) -> void:
	if InputMap.has_action(a):
		InputMap.action_erase_events(a)
	else:
		InputMap.add_action(a, DEADZONE)
	for spec in bindings(a):
		var ev := make_event(spec)
		if ev != null:
			InputMap.action_add_event(a, ev)

static func reset_defaults() -> void:
	user = {}
	if FileAccess.file_exists(USER_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(USER_PATH))
	apply()

static func note_event(ev: InputEvent) -> void:
	if ev is InputEventJoypadButton or (ev is InputEventJoypadMotion and absf((ev as InputEventJoypadMotion).axis_value) > 0.5):
		last_device = "pad"
	elif ev is InputEventKey or ev is InputEventMouseButton:
		last_device = "kbm"    # (touch keeps the keyboard glyphs; the touch buttons carry their own labels)

## Short label of the first binding for the last-used device: "E", "LMB", "X", "LB"...
static func glyph(action: String, device := "") -> String:
	var dev := device if device != "" else last_device
	for spec in bindings(action):
		if dev == "pad" and spec.has("pad"):
			return str(spec["pad"])
		if dev == "pad" and spec.has("axis"):
			return ("LS" if str(spec["axis"]).begins_with("L") else "RS")
		if dev == "kbm" and spec.has("key"):
			return str(spec["key"]).to_upper() if str(spec["key"]).length() == 1 else str(spec["key"])
		if dev == "kbm" and spec.has("mouse"):
			return ["", "LMB", "RMB", "MMB"][clampi(int(spec["mouse"]), 0, 3)]
	return "?"

## Graphy 2's glyph texture for the action on the device ("kbm" / "pad"; "" = last used), or null -> use glyph() text.
static func glyph_texture(action: String, device := "") -> Texture2D:
	return GlyphDB.for_action(action, device)

## Rewrites "[E] talk" style prompts for the device used last (keyboard text stays byte-identical).
static func prompt(text: String) -> String:
	if last_device != "pad" or text == "":
		return text
	for a in ["interact", "board", "punch", "jump", "drop_board"]:
		var k := "[%s]" % glyph(a, "kbm")
		if text.contains(k):
			text = text.replace(k, "[%s]" % glyph(a, "pad"))
	return text
