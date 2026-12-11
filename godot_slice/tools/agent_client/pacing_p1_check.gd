extends SceneTree
## Dec 10 pacing review P1s (studio/handoff/gamer-grok/pacing_review_day1_day2/review.md #1-#6): a headless
## scene run on the real main.tscn that measures each P1 and prints one JSON line per item plus a verdict.
## Works on the old and the new code (it only reads labels, the beacon, the toast and the clock), so the
## same script is the "before" confirmation and the "after" check.
## Run: godot --headless --fixed-fps 60 --path godot_slice -s res://tools/agent_client/pacing_p1_check.gd -- --day1
## Prints PACING_P1 <id> {json} per item and PACING_P1_CHECK PASS n/6 (exit 0) or FAIL (exit 1).
## Sim-clock only: every wait is a counted frame at the fixed 60 fps, so the run is deterministic.

const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
var results := {}
var toasts_seen: Array = []     # [text, frames shown] in order

func _initialize() -> void:
	_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await physics_frame
		_watch_toast()

func _watch_toast() -> void:
	if m == null:
		return
	var t: String = m.hud_toast.text
	if toasts_seen.is_empty() or toasts_seen[-1][0] != t:
		toasts_seen.append([t, 0])
	toasts_seen[-1][1] += 1

func _press(action: String) -> void:
	await physics_frame
	Input.action_press(action)
	await _frames(2)
	Input.action_release(action)
	await _frames(4)

func _report(id: String, confirmed_bug: bool, facts: Dictionary) -> void:
	facts["bug_present"] = confirmed_bug
	results[id] = facts
	print("PACING_P1 ", id, " ", JSON.stringify(facts))

func _run() -> void:
	GameState.pending = {}
	if GameState.has_save():
		GameState.delete_save()
	change_scene_to_file(MAIN_SCENE)
	for i in 3000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("day_one") != null and cs.day_one.active():
			m = cs
			break
	if m == null:
		print("PACING_P1_CHECK FAIL main scene didn't start FIRST DAY")
		quit(1)
		return
	await _frames(10)
	var d1: DayOne = m.day_one
	var d2: DayTwo = m.day_two
	var ac: Academy = m.academy

	# ---- P1-1: the NEW: teach line on the card (default HUD, F1 off)
	HudClean.debug = false
	d1._enter_step(0)
	await _frames(30)
	var teach_early: bool = d1.l_teach.visible and d1.panel.visible
	var teach_text: String = d1.l_teach.text
	await _frames(60 * 21)
	var teach_late: bool = d1.l_teach.visible
	_report("P1-1", not teach_early or teach_late, {"teach_visible_at_0.5s": teach_early, "teach_visible_at_21.5s": teach_late, "teach_text": teach_text})

	# ---- P1-2: toast collisions (ride_up -> advance, _bell -> advance)
	d1._enter_step(2)
	await _frames(400)    # let older toasts expire (5 s life + any queue)
	toasts_seen = []
	d1.ride_up()
	await _frames(60 * 6)
	var ride := _shown_frames("Harbor Transit")
	var ride_next := _shown_frames("NEXT: Find Ione")
	await _frames(400)
	toasts_seen = []
	d1._bell()
	await _frames(60 * 6)
	var bell := _shown_frames("BELL")
	var bell_next := _shown_frames("NEXT: First class")
	var order: Array = []
	for e in toasts_seen:
		if e[0] != "":
			order.append([str(e[0]).substr(0, 40), e[1]])
	_report("P1-2", bell < 120 or ride < 120 or bell_next == 0 or ride_next == 0, {"bell_frames": bell, "bell_next_frames": bell_next, "ride_frames": ride, "ride_next_frames": ride_next, "sequence": order})

	# ---- P1-4: Day 1 class step after the 08:30 class can no longer be joined
	m.player.stand_up(DayOne.HILL_STOP + Vector3(0, 0.15, 0))
	var lab_door: Vector3 = Academy.DOORS["lab"]["door"]
	var facts4 := {}
	for mm in [540, 552, 565]:
		m.clock.minute = float(mm)
		m.clock.apply()
		await _frames(4)
		var tgt: Vector3 = d1.target()
		facts4["%d" % mm] = {"goal": str(d1.hud_lines()[1]).substr(0, 60), "target_is_lab_door": tgt.distance_to(lab_door) < 0.5,
			"target": [snappedf(tgt.x, 0.1), snappedf(tgt.z, 0.1)], "beacon_visible": d1.beacon.visible}
	var seat_cut := int(Academy.CLASSES[0]["end"]) - 10
	facts4["python_seat_offered_until_min"] = seat_cut
	var bug4: bool = facts4["565"]["target_is_lab_door"] or facts4["552"]["target_is_lab_door"]
	_report("P1-4", bug4, facts4)

	# ---- P1-3: roam card shows all 3 finds with F1 off
	d1.finds().clear()
	d1._enter_step(6)
	m.clock.minute = 15.0 * 60.0
	m.clock.apply()
	await _frames(6)
	var lg: Label = d1.l_goal
	var total := lg.get_line_count()
	var cap := lg.max_lines_visible
	var shown := total if cap < 0 else mini(total, cap)
	var txt := lg.text
	var lines := txt.split("\n")
	var finds_in_text := 0
	for k in DayOne.FINDS:
		for ln in lines:
			if ln.begins_with("○") or ln.begins_with("✔"):
				pass
	# which find rows land inside the visible lines? count wrapped lines up to each "○" row
	var vis_finds := _visible_find_rows(lg)
	_report("P1-3", vis_finds < 3, {"goal_text": txt, "wrapped_lines": total, "max_lines_visible": cap, "visible_lines": shown, "find_rows_visible": vis_finds})

	# ---- P1-6: Day 2 from 07:00, press [T] four times
	d1.complete()
	d2.agent_start_after_day1()
	await _frames(10)
	var mins: Array = []
	var toasts6: Array = []
	for i in 4:
		await _press("skip_hour")
		mins.append(int(m.clock.minute))
		toasts6.append(m.hud_toast.text.substr(0, 70))
	await _frames(10)
	var skipped := false
	for e in Meters.deeds_today(m.state):
		if str(e.get("deed", "")) == "math_skip":
			skipped = true
	var gate: String = m.dive.lampwell_gate(false)
	var f6 := {"minutes_after_each_T": mins, "toast_after_each_T": toasts6, "math98_skipped": skipped, "day2_step": d2.step_id(),
		"lampwell_gate": gate, "toast": m.hud_toast.text}
	# holding [T] (new: SkipClock.HOLD_S) is the deliberate way past the class
	if ClassDB.class_exists("SkipClock") or ResourceLoader.exists("res://scripts/skip_clock.gd"):
		await physics_frame
		Input.action_press("skip_hour")
		await _frames(120)
		Input.action_release("skip_hour")
		await _frames(10)
		f6["after_hold_minute"] = int(m.clock.minute)
		f6["after_hold_step"] = d2.step_id()
	_report("P1-6", skipped or mins[-1] > 600 or mins[-1] < 585, f6)

	# ---- P1-5: Day 2 afternoon, step dive at 11:00 (MATH 98 attended)
	var key := "%d:math98" % m.clock.day
	if not key in (m.state.flags["classes_done"] as Array):
		(m.state.flags["classes_done"] as Array).append(key)
	m.state.flags["id_choice"] = "return"
	m.clock.minute = 11.0 * 60.0
	m.clock.apply()
	d2._enter_step(2)
	m.player.stand_up(DayOne.HILL_STOP + Vector3(0, 0.15, 0))
	await _frames(6)
	var dive_door: Vector3 = Academy.DOORS["dive"]["door"]
	var b: Node3D = d1.beacon
	var f5 := {"step": d2.step_id(), "goal": d1.l_goal.text, "goal_lines": d1.l_goal.get_line_count(), "goal_cap": d1.l_goal.max_lines_visible,
		"way": d1.l_way.text, "beacon_visible": b.visible, "beacon_on_dive_door": b.visible and b.global_position.distance_to(dive_door) < 0.5,
		"gate_now": m.dive.lampwell_gate()}
	var t5: Array = []
	for i in 3:
		await _press("skip_hour")
		t5.append([int(m.clock.minute), m.hud_toast.text.substr(0, 60)])
	f5["T_presses"] = t5
	f5["T_reaches_1645"] = t5.any(func(e): return e[0] >= 1005 and e[0] <= 1006)
	f5["T_never_past_1700"] = t5.all(func(e): return e[0] < 1020)
	m.clock.minute = 17.0 * 60.0 + 1.0
	m.clock.apply()
	await _frames(6)
	f5["at_1701_beacon_on_dive_door"] = b.visible and b.global_position.distance_to(dive_door) < 0.5
	f5["at_1701_goal"] = d1.l_goal.text
	var bug5: bool = f5["beacon_on_dive_door"] or not str(f5["goal"]).to_lower().contains("free time") \
		or int(f5["goal_lines"]) > int(f5["goal_cap"]) or not f5["at_1701_beacon_on_dive_door"] \
		or (f5.has("T_reaches_1645") and not (f5["T_reaches_1645"] and f5["T_never_past_1700"]))
	_report("P1-5", bug5, f5)

	var fixed := 0
	for k in results:
		if not results[k]["bug_present"]:
			fixed += 1
	print("PACING_P1_SUMMARY ", JSON.stringify(results.keys().map(func(k): return [k, "BUG" if results[k]["bug_present"] else "OK"])))
	if fixed == results.size():
		print("PACING_P1_CHECK PASS %d/%d" % [fixed, results.size()])
		quit(0)
	else:
		print("PACING_P1_CHECK FAIL %d/%d fixed" % [fixed, results.size()])
		quit(1)

func _shown_frames(prefix: String) -> int:
	var n := 0
	for e in toasts_seen:
		if str(e[0]).contains(prefix):
			n += int(e[1])
	return n

## How many find rows ("○ ..." / "✔ ...") start inside the label's visible lines.
func _visible_find_rows(lg: Label) -> int:
	var cap := lg.max_lines_visible
	var total := lg.get_line_count()
	var vis := total if cap < 0 else mini(total, cap)
	# measure: wrapped line index where each paragraph starts, using a scratch label of the same width/font
	var probe := Label.new()
	probe.autowrap_mode = lg.autowrap_mode
	probe.custom_minimum_size = lg.custom_minimum_size
	probe.size = lg.size
	probe.add_theme_font_size_override("font_size", lg.get_theme_font_size("font_size"))
	lg.get_parent().add_child(probe)
	var paras := lg.text.split("\n")
	var n := 0
	for i in paras.size():
		probe.text = "\n".join(paras.slice(0, i + 1))
		var end_line := probe.get_line_count()
		var p: String = paras[i]
		if (p.contains("○") or p.contains("✔")) and end_line <= vis:
			# a chips row can hold several finds
			n += p.count("○") + p.count("✔")
	probe.queue_free()
	return n
