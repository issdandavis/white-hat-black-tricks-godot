extends RefCounted
## Both CampusOS surfaces read the same game snapshot. Never advance the
## clock, buy a refill or write a second copy of a player's journal.

static func snapshot(main: Node) -> Dictionary:
	var st: GameState = main.state
	var task := []
	if main.day_one.active():
		task = main.day_one.hud_lines()
	elif main.day_two.active():
		task = main.day_two.hud_lines()
	else:
		for item in HomeBase.entries(st):
			if not item.done:
				task = ["Getting settled", item.detail, ""]
				break
		if task.is_empty():
			task = ["Free time", "Explore Harbor End or practice a skill.", ""]
	var log_entries: Array = st.flags.get("notice_log", [])
	var last := ""
	if not log_entries.is_empty():
		var entry: Dictionary = log_entries.back()
		last = "Day %d   /   %s   ·   %s" % [entry.day, entry.time, entry.text]
	return {"task": task, "tip": suggestion(st), "last": last}

static func suggestion(st: GameState) -> String:
	# Exhaustion and hunger affect movement and stamina. Keep their priority
	# stable even if several meters cross their thresholds together.
	var low := Needs.low(st)
	if "energy" in low:
		return "Tired · Rest on the couch at home. Low energy slows your sprint."
	if "hunger" in low:
		# Pick the shortest affordable stop that clears the warning.
		var choice := {}
		for key in ["vending", "bakery", "noodles"]:
			var stop: Dictionary = Needs.STATIONS[key]
			if st.money < stop.cost:
				continue
			choice = stop
			if Needs.get_need(st, "hunger") + stop.needs.hunger >= Needs.LOW.hunger:
				break
		if choice.is_empty():
			return "Hungry · Save $%d for the Commons snack machine. Hunger drains energy faster." % Needs.STATIONS.vending.cost
		return "Hungry · %s   /   $%d   /   %d min   /   +%d Hunger" % [choice.name, choice.cost, choice.minutes, choice.needs.hunger]
	if "social" in low:
		return "Lonely · Talk to someone you haven’t spoken to today."
	if "fun" in low:
		return "Bored · Take a break at your PC at home."
	return ""
