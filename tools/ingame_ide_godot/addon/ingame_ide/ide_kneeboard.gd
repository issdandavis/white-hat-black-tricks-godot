class_name IdeKneeboard
extends Node
## VR kneeboard (MIT, original; the idea comes from flight-sim kneeboards such as OpenKneeboard, no code borrowed):
## a small holo panel (output console or a notes file) riding on the off-hand or lap anchor.
## show_mode: "look_down" (appears when the head pitches below look_down_deg, with hysteresis), "toggle" (only
## toggle()), "always". pin() leaves it where it is in the world; grabbing it with a laser pointer pins it too, and
## the pointer's resize works while grabbed. unpin() sends it back to the anchor (keeping the new size).

signal visibility_changed(shown: bool)
signal pinned_changed(pinned: bool)

var rig: IdeVrRig
var screen: IdeWorldScreen
var anchor: Node3D
var head: Node3D
var show_mode := "look_down"
var look_down_deg := 35.0
var hysteresis_deg := 6.0
var offset := Transform3D(Basis.from_euler(Vector3(deg_to_rad(-55.0), 0, 0)), Vector3(0, 0.06, -0.04))
var pinned := false
var toggled := false            # toggle() state (counts in every mode except "always")
var shown := false
var _looking_down := false


func setup(r: IdeVrRig, s: IdeWorldScreen, a: Node3D, h: Node3D, opts := {}) -> IdeKneeboard:
	rig = r
	screen = s
	anchor = a
	head = h
	show_mode = str(opts.get("show_mode", show_mode))
	look_down_deg = float(opts.get("look_down_deg", look_down_deg))
	if opts.has("offset"):
		offset = opts["offset"]
	screen.visible = false
	update(0.0)
	return self


func _process(delta: float) -> void:
	update(delta)


func head_pitch_deg() -> float:
	if head == null:
		return 0.0
	var f := -head.global_transform.basis.z.normalized()
	return rad_to_deg(asin(clampf(f.y, -1.0, 1.0)))


func update(_delta: float) -> void:
	if screen == null:
		return
	var p := head_pitch_deg()
	if _looking_down:
		_looking_down = p < -(look_down_deg - hysteresis_deg)
	else:
		_looking_down = p < -look_down_deg
	var want: bool
	match show_mode:
		"always": want = true
		"toggle": want = toggled
		_: want = toggled or _looking_down
	want = want or pinned
	if want != shown:
		shown = want
		screen.visible = want
		if not want:
			screen.pointer_exit()
		visibility_changed.emit(want)
	if not pinned and rig:
		for ptr in rig.pointers:
			if ptr.grabbing == screen:
				pin()
	if shown and not pinned and anchor:
		var sc := screen.scale
		screen.global_transform = anchor.global_transform * offset
		screen.scale = sc


func toggle() -> void:
	toggled = not toggled
	update(0.0)


func pin() -> void:
	if not pinned:
		pinned = true
		pinned_changed.emit(true)


func unpin() -> void:
	if pinned:
		pinned = false
		pinned_changed.emit(false)
		update(0.0)
