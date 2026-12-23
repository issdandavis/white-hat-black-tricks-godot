class_name SkipClock
extends RefCounted
## Dec 10 pacing review P1-6: [T] used to be a blunt clock.advance(60). Four presses from 07:00 on DAY TWO
## skipped MATH 98 (Rebel +1) and locked Lampwell for the day. Now [T] snaps to the next scheduled event
## minus 15 game minutes (09:45 for MATH 98, 16:45 for Bram's 17:00 floor, 18:15 for golden hour ...),
## shows where it stopped, and never jumps past the start of a class the day still needs without a
## second press. Ignored while the FIRST DAY clock is off. Sim clock only (no wall clock), so a bridge
## replay of the same presses lands on the same minutes.

const LEAD_MIN := 15.0
const FALLBACK_MIN := 60.0      # nothing scheduled ahead today: the old flat hour
const HOLD_S := 1.5             # holding [T] this long (sim seconds) skips past a class the day still needs

## Upcoming fixed points today: [minute, label, class id or ""]. While the day needs a class, only those
## classes count as stops (DAY TWO's 08:30 Python is not a reason to stop on the way to MATH 98).
static func events(main: Node) -> Array:
	var ev: Array = []
	var need := needed_classes(main)
	var ac: Academy = main.academy
	for c in Academy.CLASSES:
		var id := str(c["id"])
		if ac.done_today(id) or (not need.is_empty() and not id in need):
			continue
		var title: String = str(c["title"]).split(":")[0]
		ev.append([float(c["start"]), "%s starts at %s (%s)" % [title, _hm(float(c["start"])), Academy.DOORS[c["room"]]["title"]], id])
	var d2: DayTwo = main.get("day_two")
	if d2 and d2.active() and d2.step_id() in ["class", "id", "dive"]:
		ev.append([float(Dive.LW_OPEN_MIN), "Bram's Lampwell floor opens at %s (Dive Lab)" % _hm(float(Dive.LW_OPEN_MIN)), ""])
	ev.append([float(DayOne.GOLDEN_MIN), "golden hour at %s" % _hm(float(DayOne.GOLDEN_MIN)), ""])
	ev.append([float(DayOne.LAST_BUS_GONE), "the last bus up the Hill leaves at %s" % _hm(float(DayOne.LAST_BUS_GONE)), ""])
	ev.sort_custom(func(a, b): return a[0] < b[0])
	return ev

## Classes the current day still needs (skipping past their start asks first).
static func needed_classes(main: Node) -> Array:
	var ac: Academy = main.academy
	var d1: DayOne = main.get("day_one")
	var d2: DayTwo = main.get("day_two")
	if d1 and d1.active() and d1.step_id() == "class":
		var out: Array = []
		for id in DayOne.DAY1_CLASSES:
			if not ac.done_today(id):
				out.append(id)
		return out
	if d2 and d2.active() and d2.step_id() == "class" and not ac.done_today("math98"):
		return ["math98"]
	return []

## A needed class whose seat is about to open or still open right now ({} when none).
static func blocking_class(main: Node) -> Dictionary:
	var now: float = main.clock.minute
	var need := needed_classes(main)
	for c in Academy.CLASSES:
		if not str(c["id"]) in need:
			continue
		var st := float(c["start"])
		var join_until := float(c["end"]) - 10.0       # academy.gd only offers the seat until 10 min before the end
		if now >= st - LEAD_MIN - 0.01 and now < join_until:
			return c
	return {}

## What one press does right now: {"to": minute or -1 (nothing skipped), "msg": toast text, "armed": bool}.
## armed = a needed class is about to start: a tap only warns, holding [T] for HOLD_S skips (force()).
static func plan(main: Node) -> Dictionary:
	var clock: DayNight = main.clock
	var d1: DayOne = main.get("day_one")
	if clock.paused or (d1 and d1.off_clock()):
		return {"to": -1.0, "msg": "The clock is off until the first-class bell. [T] works once it rings.", "armed": false}
	var now: float = clock.minute
	var c := blocking_class(main)
	if not c.is_empty():
		var st := float(c["start"])
		var title: String = str(c["title"]).split(":")[0]
		var room: String = Academy.DOORS[c["room"]]["title"]
		return {"to": -1.0, "armed": true, "msg": "%s %s. Hold [T] to skip it anyway." % [title,
			("starts at %s, %s" % [_hm(st), room]) if now < st else "is on now in %s" % room]}
	return _snap_after(main, now, now, "")

## Hold-to-confirm: skip past the needed class the tap warned about.
static func force(main: Node) -> Dictionary:
	var c := blocking_class(main)
	var p: Dictionary
	if c.is_empty():
		p = plan(main)
	else:
		# stop when the class lets out, so the rest of the day (DAY TWO's afternoon ID beat) is still there
		var end := float(c["end"])
		p = {"to": end, "armed": false, "msg": "Skipped %s on purpose. It's %s; class is out." % [str(c["title"]).split(":")[0], _hm(end)]}
	_apply(main, p)
	return p

static func _snap_after(main: Node, now: float, after: float, prefix: String) -> Dictionary:
	for e in events(main):
		var target: float = float(e[0]) - LEAD_MIN
		if target > now + 0.5 and float(e[0]) > after:
			var msg := "Skipped to %s · %s." % [_hm(target), e[1]]
			return {"to": target, "msg": (prefix + " " + msg) if prefix != "" else msg, "armed": false}
	var to := now + FALLBACK_MIN
	return {"to": to, "msg": ((prefix + " ") if prefix != "" else "") + "Skipped an hour.", "armed": false}

## [T] / LB tap (main._process) and the bridge's low {buttons:{skip_hour:true}}.
static func press(main: Node) -> Dictionary:
	var p := plan(main)
	_apply(main, p)
	return p

static func _apply(main: Node, p: Dictionary) -> void:
	var to: float = float(p["to"])
	if to >= 0.0:
		var clock: DayNight = main.clock
		clock.advance(to - clock.minute)
		main.place_npcs()
	main.toast(str(p["msg"]), true)     # the answer to a key press: shown now, not queued

static func _hm(m: float) -> String:
	var mm := int(round(m))
	return "%02d:%02d" % [(mm / 60) % 24, mm % 60]
