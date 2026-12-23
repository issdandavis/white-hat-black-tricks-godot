extends SceneTree
## intro_cinematic_check.gd (Graphy 2, Dec 16): headless smoke test for the title cinematic.
## Loads the scene as a child, checks the camera keys, fires a key press before the title (expects a jump
## to the snap-back at 55 s), then another on the title (expects finished), and counts audio cues.
## godot --headless --path . -s tools/intro_cinematic_check.gd
var ic: Node
var frames := 0
var cues := 0
var finished_ok := false
var stage := 0
var fails: Array[String] = []

func _initialize() -> void:
	var ps: PackedScene = load("res://scenes/intro_cinematic.tscn")
	ic = ps.instantiate()
	ic.set("next_scene", "")
	ic.connect("audio_cue", func(_id, _t): cues += 1)
	ic.connect("finished", func(): finished_ok = true)
	get_root().add_child(ic)

func _key() -> void:
	var e := InputEventKey.new()
	e.keycode = KEY_SPACE
	e.pressed = true
	Input.parse_input_event(e)

func _process(_d: float) -> bool:
	frames += 1
	if frames == 5:
		var ap: AnimationPlayer = ic.get("ap")
		if ap == null or not ap.has_animation("intro"):
			fails.append("no intro animation")
		elif absf(ap.get_animation("intro").length - 72.0) > 0.01:
			fails.append("length")
	if frames == 60:
		_key()
	if frames == 64 and stage == 0:
		stage = 1
		var t: float = ic.get("t")
		if t < 55.0:
			fails.append("skip did not jump to 55 (t=%.2f)" % t)
	if frames == 70:
		_key()      # 55..57.5 -> jumps to title
	if frames == 76:
		_key()      # on title -> finish
	if frames == 90:
		if not finished_ok:
			fails.append("finished not emitted")
		print("INTRO_CHECK cues=%d finished=%s fails=%s" % [cues, finished_ok, fails])
		print("INTRO_CHECK " + ("OK" if fails.is_empty() else "FAIL"))
		quit(0 if fails.is_empty() else 1)
	return false
