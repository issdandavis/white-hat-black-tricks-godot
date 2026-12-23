class_name NpcRoster
extends RefCounted
## Who lives on the block and what their day looks like. Times are minutes
## after midnight. Each entry: [minute, spot, what they say if you talk then].
## Names marked * are PLACEHOLDERS: the design doc names only Mara.

static func h(hh: int, mm := 0) -> int:
	return hh * 60 + mm

static func roster() -> Array:
	return [
		{"name": "Mara", "speed": 1.6,   # v10: brisk-walk pace (her walk_brisk clip is 1.28 m/s)
		 "look": {"hero": "mara", "outfit": "apron", "hair_style": "bun", "eye_color": Color(0.25, 0.45, 0.3), "brow": "arched", "shoes": Color(0.3, 0.25, 0.3), "pants": Color(0.16, 0.19, 0.36), "body_color": Color(0.72, 0.36, 0.24), "accent": Color(1.0, 0.3, 0.8), "skin": Color(0.9, 0.7, 0.55), "hair": Color(0.24, 0.14, 0.11)},   # v6: matches 3D Mara (Peyton review: dark-brown hair, indigo jeans)
		 "schedule": [
			[h(0), "east_edge", ""],
			[h(6, 30), "cafe_counter", "Opening shift. Coffee's on me if you carry the milk crates."],
			[h(12), "cafe_table", "Lunch after workshop? Sit. The essay can wait ten minutes."],
			[h(12, 50), "cafe_counter", "Back on bar. Ask me about the last bus sometime."],
			[h(17, 30), "cafe_steps", "Break. If the dean says the bus runs empty, who closes this place?"],
			[h(18), "cafe_counter", "Dinner rush. Grab a muffin, they're mysterious today."],
			[h(23, 15), "bus_stop", "Closers ride the last bus. Every night. Count us."],
			[h(23, 45), "on_bus", ""]],
		 # Day 1 is Moving Day: she's on the landing with the couch (intro + couch choice),
		 # then walks back into her normal evening at the cafe at 22:00.
		 "overrides": [{"day": 1, "from": h(17, 30), "to": h(22), "spot": "landing",
			"line": "Moving day. That couch is not going to un-jam itself."}]},
		{"name": "Dot*", "role": "laundry attendant", "speed": 1.8,
		 "look": {"outfit": "coat", "hair_style": "bob", "accessory": "glasses", "height": 0.94, "pants": Color(0.25, 0.25, 0.3), "shoes": Color(0.35, 0.22, 0.18), "brow": "arched", "body_color": Color(0.3, 0.75, 0.95), "accent": Color(0.7, 1.0, 0.2), "skin": Color(0.55, 0.38, 0.28), "hair": Color(0.85, 0.85, 0.9)},
		 "schedule": [
			[h(0), "west_edge", ""],
			[h(7), "laundry_counter", "Dryer 4 eats quarters. Don't fight it. It wins."],
			[h(10), "washers", "Somebody washed a red hoodie with whites again."],
			[h(11), "laundry_counter", "You're the kid upstairs? Keep the couch noise down."],
			[h(14), "bench", "Break time. Sun's out, washers can wait."],
			[h(14, 40), "laundry_counter", "Folding is meditation. Don't tell anyone."],
			[h(21), "west_edge", ""]]},
		{"name": "Rex*", "role": "jogger", "speed": 4.2,
		 "look": {"outfit": "tracksuit", "hair_style": "undercut", "accessory": "headphones", "pants": Color(0.18, 0.18, 0.22), "eye_color": Color(0.3, 0.45, 0.6), "brow": "angry", "body_color": Color(0.95, 0.95, 0.3), "accent": Color(0.2, 0.95, 1.0), "skin": Color(0.95, 0.78, 0.65), "hair": Color(0.3, 0.2, 0.1)},
		 "schedule": [
			[h(0), "west_edge", ""],
			[h(6), "east_edge", ""],
			[h(6, 20), "noodle_bar", "Can't talk. Personal best."],
			[h(6, 35), "west_edge", ""],
			[h(18), "east_edge", ""],
			[h(18, 25), "bench", "Stretching. Want to race to the bus stop? ...Kidding."],
			[h(18, 40), "west_edge", ""]]},
		{"name": "Theo* (3A)", "role": "upstairs neighbor", "speed": 1.6,
		 "look": {"hero": "theo", "outfit": "tee", "hair_style": "long", "height": 1.05, "bottom": "shorts", "pants": Color(0.4, 0.38, 0.3), "shoes": Color(0.9, 0.35, 0.3), "body_color": Color(0.35, 0.8, 0.5), "accent": Color(1.0, 0.8, 0.25), "skin": Color(0.75, 0.55, 0.4), "hair": Color(0.1, 0.1, 0.1)},
		 "schedule": [
			[h(0), "landing", "Can't sleep either? The couch is still judging us."],
			[h(9), "arcade", "Arcade opens at nine. High score or bust."],
			[h(13), "noodle_bar", "Noodle bar lunch special. Don't tell the dean, it's 'off campus'."],
			[h(16), "landing", "Soda? I keep a cooler on the landing for emergencies."],
			[h(19), "bench", "People-watching. Mara's the only one who waves back."],
			[h(21, 30), "landing", "Night shift on the landing. Best view of the last bus."]]},
	]
