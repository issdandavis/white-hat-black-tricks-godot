extends SceneTree
## godot --headless --path godot_slice -s res://tools/skills_activity_check.gd
## Exercise activity completion, including early exits, without opening a save or starting CampusOS.

class TestClock extends DayNight:
	func apply() -> void: pass

class Student extends CharacterBody3D:
	func sit_at(_seat: Vector3, _yaw: float) -> void: pass
	func stand_up(_pos: Vector3) -> void: pass

class Quiz extends Academy:
	func _say(_who: String, _line: String) -> void: pass
	func _ask_q(_title: String, _opts: Array) -> int:
		return auto_answers.pop_front()

class Campus extends Node:
	var state := GameState.new()
	var clock := TestClock.new()
	var academy := Quiz.new()
	var beats := Beats.new()
	var amb := self
	var notices := []
	func play(_path: String, _db := -4.0) -> void: pass
	func place_npcs() -> void: pass
	func fade_flash() -> void: pass
	func say(_who: String, _line: String) -> void: pass
	func toast(line: String) -> void:
		notices.append(line)

var checks := 0
var failures := 0

func _check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		print("SKILLS_ACTIVITY_FAIL ", label)

func _initialize() -> void:
	var m := Campus.new()
	var st := m.state
	st.flags.merge({"credit_keys": [], "classes_done": []}, true)
	var ac := m.academy
	ac.player = Student.new()
	ac.rooms["lab"] = {"origin": Vector3.ZERO, "seats": [Vector3.ZERO], "player_seat": 0}
	var id_story := DayTwo.new()
	for activity in [ac, m.beats, id_story]:
		activity.main = m
		activity.clock = m.clock
		activity.state = st
		m.add_child(activity)
	m.add_child(m.clock)
	m.add_child(ac.player)

	# The Python answer order rotates with the day and question.
	m.clock.minute = 510
	ac.auto_answers = [0, 0, 0]
	await ac.attend("python")
	_check(st.flags.get("class_scores", {}).get("python") == {"day": 1, "right": 1, "total": 3, "passed": false}, "failed paper saved")
	_check(MacroSkills.points(st, "intelligence") == 0, "failed class gives no practice")
	m.clock.day = 2
	m.clock.minute = 510
	ac.auto_answers = [1, 0, 2]
	await ac.attend("python")
	_check(st.flags.get("class_scores", {}).get("python") == {"day": 2, "right": 3, "total": 3, "passed": true}, "retake replaces paper")
	var learned := MacroSkills.points(st, "intelligence")
	_check(learned > 0 and ac.credits() == 1, "passed class")
	ac.study()
	_check(MacroSkills.points(st, "intelligence") > learned and m.clock.minute == 580, "study costs time")

	m.beats.workshop_done(Beats.ESSAY_PROMPT)
	_check(MacroSkills.points(st, "creativity") == 0, "unchanged starter prompt")
	m.clock.day += 1
	var draft := "The driver counted students missed by the sensor."
	m.beats.workshop_done(draft)
	var writing := MacroSkills.points(st, "creativity")
	m.clock.day += 1
	m.beats.workshop_done(draft)
	_check(writing > 0 and MacroSkills.points(st, "creativity") == writing, "only new writing earns practice")

	var terminal := CampusTerminal.new()
	terminal.host = m
	terminal.output = RichTextLabel.new()
	terminal.add_child(terminal.output)
	terminal._on_bridge("lab", true, {"passed": false, "score": 0.0})
	_check(MacroSkills.points(st, "precision") == 0, "failed lab")
	terminal._on_bridge("lab", true, {"passed": true, "score": 1.0})
	var lab := MacroSkills.points(st, "precision")
	terminal._on_bridge("lab", true, {"passed": true, "score": 1.0})
	_check(lab > 0 and MacroSkills.points(st, "precision") == lab, "lab credited once")
	terminal.free()

	var arcade := ArcadeHost.new()
	arcade.main = m
	# A dodge scores on the first of two signals. Only finishing the round earns practice.
	for finish in [false, true]:
		arcade.session.start("parry_pulse", 1, {"attacks": 2, "gap_min_s": 0.1, "gap_max_s": 0.1, "tell_min_s": 0.1, "tell_max_s": 0.1})
		arcade.session.step({"dodge": true}, 13)
		if finish:
			arcade.session.step({}, 30)
		var result := arcade._finish()
		_check(result["score"] > 0 and result["done"] == finish, "arcade fixture")
		_check((MacroSkills.points(st, "coordination") > 0) == finish, "arcade completion")
	arcade.free()

	id_story._resolve("return")
	_check(MacroSkills.points(st, "social") > 0, "returning Wren's ID")
	m.notices.clear()
	Needs.set_need(st, "hunger", 10.0)
	for i in 3:
		Needs.toast_delta(m, Needs.apply(st, {"hunger": 10.0}))
	_check(m.notices == [Needs.RECOVERED["hunger"]], "single quiet recovery cue")
	m.free()
	print("SKILLS_ACTIVITY_CHECK ", "PASS " if failures == 0 else "FAIL ", checks - failures, "/", checks)
	quit(0 if failures == 0 else 1)
