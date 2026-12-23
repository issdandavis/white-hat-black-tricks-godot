class_name GlyphDB
extends RefCounted
## Dec 9 controls (priority 2): Graphy 2's original control glyphs (res://assets/ui/controls/, 2x PNGs with mipmaps)
## looked up by device. Keyboard/mouse -> kbd_*.png / mouse_*.png; gamepad -> xbox_*.png or ps_*.png (style: "auto" picks
## from the connected pad's name, or "xbox" / "ps" in user://controls_settings.json {"pad_style": ...}).
## Every lookup returns null when a glyph is missing: callers fall back to the plain text label ("E", "X").
## Bindings come from InputConfig (controls_spec.md wins), NOT from Graphy 2's mockup table, so a rebind re-draws correctly.

const DIR := "res://assets/ui/controls/"
static var pad_style := "auto"          # "auto" | "xbox" | "ps"
static var _cache := {}

const XBOX := {"A": "xbox_a", "B": "xbox_b", "X": "xbox_x", "Y": "xbox_y", "LB": "xbox_lb", "RB": "xbox_rb",
	"START": "xbox_menu", "BACK": "xbox_view", "L3": "pad_ls_click", "R3": "pad_rs_click", "LS": "pad_ls_move", "RS": "pad_rs_look",
	"LT": "xbox_lt", "RT": "xbox_rt", "DUP": "pad_dpad_up", "DDOWN": "pad_dpad_down", "DLEFT": "pad_dpad_left", "DRIGHT": "pad_dpad_right"}
const PS := {"A": "ps_cross", "B": "ps_circle", "X": "ps_square", "Y": "ps_triangle", "LB": "ps_l1", "RB": "ps_r1",
	"START": "ps_options", "BACK": "ps_create", "L3": "pad_ls_click", "R3": "pad_rs_click", "LS": "pad_ls_move", "RS": "pad_rs_look",
	"LT": "ps_l2", "RT": "ps_r2", "DUP": "pad_dpad_up", "DDOWN": "pad_dpad_down", "DLEFT": "pad_dpad_left", "DRIGHT": "pad_dpad_right"}
const MOUSE := {"LMB": "mouse_left", "RMB": "mouse_right", "MMB": "mouse_middle"}
const KEY_NAMES := {"Escape": "esc", "Esc": "esc", "Return": "enter", "Enter": "enter", "BracketLeft": "bracketleft",
	"BracketRight": "bracketright", "QuoteLeft": "grave", "Control": "ctrl", "Ctrl": "ctrl", "Shift": "shift", "Alt": "alt",
	"Space": "space", "Tab": "tab", "BackSpace": "backspace", "Backspace": "backspace", "Delete": "delete", "CapsLock": "capslock",
	"Up": "up", "Down": "down", "Left": "left", "Right": "right", "Comma": "comma", "Period": "period", "Slash": "slash",
	"Minus": "minus", "Equal": "equal", "Semicolon": "semicolon", "Apostrophe": "apostrophe", "BackSlash": "backslash"}

## "xbox" or "ps" for the current pad (setting, else the connected pad's name).
static func style() -> String:
	if pad_style in ["xbox", "ps"]:
		return pad_style
	for id in Input.get_connected_joypads():
		var nm := Input.get_joy_name(id).to_lower()
		if nm.contains("ps3") or nm.contains("ps4") or nm.contains("ps5") or nm.contains("dualshock") or nm.contains("dualsense") or nm.contains("playstation") or nm.contains("sony"):
			return "ps"
	return "xbox"

static func texture(glyph_name: String) -> Texture2D:
	if glyph_name == "":
		return null
	if _cache.has(glyph_name):
		return _cache[glyph_name]
	var path := DIR + glyph_name + ".png"
	var t: Texture2D = load(path) if ResourceLoader.exists(path) else null
	_cache[glyph_name] = t
	return t

## Glyph file name (no extension) for a short label as InputConfig.glyph() / prompt() print it:
## "E", "F1", "Space", "LMB" on keyboard/mouse; "X", "LB", "LS" on a pad. "" when there is no glyph for it.
static func name_for_label(label: String, device: String) -> String:
	if device == "pad":
		var tbl: Dictionary = PS if style() == "ps" else XBOX
		return str(tbl.get(label.to_upper(), ""))
	if MOUSE.has(label.to_upper()):
		return str(MOUSE[label.to_upper()])
	var k: String = str(KEY_NAMES.get(label, label.to_lower()))
	var n := "kbd_" + k
	return n if ResourceLoader.exists(DIR + n + ".png") else ""

static func for_label(label: String, device: String) -> Texture2D:
	return texture(name_for_label(label, device))

## Glyph file name for one binding spec (InputConfig event spec).
static func name_for_spec(spec: Dictionary) -> String:
	if spec.has("key"):
		return name_for_label(str(spec["key"]), "kbm")
	if spec.has("mouse"):
		return name_for_label(["", "LMB", "RMB", "MMB"][clampi(int(spec["mouse"]), 0, 3)], "kbm")
	if spec.has("pad"):
		return name_for_label(str(spec["pad"]), "pad")
	if spec.has("axis"):
		var a := str(spec["axis"])
		if a.begins_with("LT") or a.begins_with("RT"):
			return name_for_label(a.substr(0, 2), "pad")
		return name_for_label("LS" if a.begins_with("L") else "RS", "pad")
	return ""

## Glyph file name of the first binding of `action` for the device ("kbm" or "pad"; "" = the last device used).
static func name_for_action(action: String, device := "") -> String:
	var dev := device if device != "" else InputConfig.last_device
	for spec in InputConfig.bindings(action):
		if (dev == "pad") == (spec.has("pad") or spec.has("axis")):
			var n := name_for_spec(spec)
			if n != "":
				return n
	return ""

static func for_action(action: String, device := "") -> Texture2D:
	return texture(name_for_action(action, device))

static func load_settings(d: Dictionary) -> void:
	pad_style = str(d.get("pad_style", "auto")) if str(d.get("pad_style", "auto")) in ["auto", "xbox", "ps"] else "auto"
