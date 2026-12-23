class_name IdeVirtualKeyboard
extends PanelContainer
## On-screen keyboard for VR (MIT, original). Each key is a Button pressed with the laser; it sends IdeCore
## commands with source "vr", exactly like a hardware keyboard would. Shift is one-shot; Caps stays on.

var core: IdeCore
var source := "vr"
var shift := false
var caps := false
var keys := {}      # label -> Button (for tests / highlighting)

const ROWS := [
	["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "Bksp"],
	["Tab", "q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "[", "]"],
	["Caps", "a", "s", "d", "f", "g", "h", "j", "k", "l", ";", "'", "Enter"],
	["Shift", "z", "x", "c", "v", "b", "n", "m", ",", ".", "/", "#", "Up"],
	["Undo", "Redo", "Space", "Left", "Down", "Right", "Run", "Stop"],
]
const SHIFTED := {"1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(", "0": ")",
	"-": "_", "=": "+", "[": "{", "]": "}", ";": ":", "'": "\"", ",": "<", ".": ">", "/": "?", "#": "~"}


func setup(c: IdeCore, opts := {}) -> IdeVirtualKeyboard:
	core = c
	source = str(opts.get("source", "vr"))
	theme = IdeTheme.make_theme(true, int(opts.get("font_size", 22)))
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	for row in ROWS:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 6)
		h.size_flags_vertical = Control.SIZE_EXPAND_FILL
		v.add_child(h)
		for label in row:
			var b := Button.new()
			b.text = label
			b.focus_mode = Control.FOCUS_NONE
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			b.size_flags_stretch_ratio = 3.0 if label == "Space" else (1.6 if label.length() > 1 else 1.0)
			b.size_flags_vertical = Control.SIZE_EXPAND_FILL
			b.pressed.connect(press.bind(label))
			h.add_child(b)
			keys[label] = b
	return self


## Press a key by its label (what the laser click calls). Returns the core reply.
func press(label: String) -> Dictionary:
	var r := {"ok": true}
	match label:
		"Bksp": r = core.execute("backspace", {}, source)
		"Tab":
			var b := core.active_buffer()
			if b and IdeCore.SNIPPETS.has(b.word_before_cursor()):
				r = core.execute("expand_snippet", {}, source)
			else:
				r = core.execute("insert_text", {"text": "    "}, source)
		"Enter": r = core.execute("newline", {}, source)
		"Space": r = core.execute("insert_text", {"text": " "}, source)
		"Shift": shift = not shift
		"Caps": caps = not caps
		"Up", "Down", "Left", "Right": r = core.execute("move", {"dir": label.to_lower()}, source)
		"Undo": r = core.execute("undo", {}, source)
		"Redo": r = core.execute("redo", {}, source)
		"Run": r = core.execute("run", {}, source)
		"Stop": r = core.execute("stop", {}, source)
		_:
			var ch := label
			if shift and SHIFTED.has(label):
				ch = SHIFTED[label]
			elif (shift != caps) and label.length() == 1:
				ch = label.to_upper()
			r = core.execute("insert_text", {"text": ch}, source)
			shift = false
	_relabel()
	return r


func _relabel() -> void:
	for label in keys:
		var b: Button = keys[label]
		if label.length() == 1:
			b.text = SHIFTED.get(label, label) if shift and SHIFTED.has(label) else (label.to_upper() if shift != caps else label)
	if keys.has("Shift"):
		keys["Shift"].modulate = IdeTheme.GOLD if shift else Color.WHITE
	if keys.has("Caps"):
		keys["Caps"].modulate = IdeTheme.GOLD if caps else Color.WHITE
