class_name NpcRoster
extends RefCounted
## Who lives on the block and what their day looks like. Times are minutes
## after midnight. Each entry: [minute, spot, what they say if you talk then].

static func h(hh: int, mm := 0) -> int:
	return hh * 60 + mm

static func roster() -> Array:
	return [
		{"name": "Mara", "speed": 2.3,
		 "look": {"body_color": Color(1.0, 0.55, 0.25), "accent": Color(1.0, 0.3, 0.8), "skin": Color(0.9, 0.7, 0.55), "hair": Color(0.85, 0.2, 0.35)},
		 "schedule": [
			[h(0), "east_edge", ""],
			[h(6, 30), "cafe_counter", "Opening shift. Coffee's on me if you carry the milk crates."],
			[h(12), "cafe_table", "Lunch after workshop? Sit. The essay can wait ten minutes."],
			[h(12, 50), "cafe_counter", "Back on bar. Ask me about the last bus sometime."],
			[h(17, 30), "cafe_steps", "Break. If the dean says the bus runs empty, who closes this place?"],
			[h(18), "cafe_counter", "Dinner rush. Grab a muffin, they're mysterious today."],
			[h(23, 15), "bus_stop", "Closers ride the last bus. Every night. Count us."],
			[h(23, 46), "east_edge", ""]]},
		{"name": "Laundry attendant", "speed": 1.8,
		 "look": {"body_color": Color(0.3, 0.75, 0.95), "accent": Color(0.7, 1.0, 0.2), "skin": Color(0.55, 0.38, 0.28), "hair": Color(0.85, 0.85, 0.9)},
		 "schedule": [
			[h(0), "west_edge", ""],
			[h(7), "laundry_counter", "Dryer 4 eats quarters. Don't fight it. It wins."],
			[h(10), "washers", "Somebody washed a red hoodie with whites again."],
			[h(11), "laundry_counter", "You're the kid upstairs? Keep the couch noise down."],
			[h(14), "bench", "Break time. Sun's out, washers can wait."],
			[h(14, 40), "laundry_counter", "Folding is meditation. Don't tell anyone."],
			[h(21), "west_edge", ""]]},
		{"name": "Jogger", "speed": 4.2,
		 "look": {"body_color": Color(0.95, 0.95, 0.3), "accent": Color(0.2, 0.95, 1.0), "skin": Color(0.95, 0.78, 0.65), "hair": Color(0.3, 0.2, 0.1)},
		 "schedule": [
			[h(0), "west_edge", ""],
			[h(6), "east_edge", ""],
			[h(6, 20), "noodle_bar", "Can't talk. Personal best."],
			[h(6, 35), "west_edge", ""],
			[h(18), "east_edge", ""],
			[h(18, 25), "bench", "Stretching. Want to race to the bus stop? ...Kidding."],
			[h(18, 40), "west_edge", ""]]},
		{"name": "Upstairs neighbor", "speed": 2.0,
		 "look": {"body_color": Color(0.35, 0.8, 0.5), "accent": Color(1.0, 0.8, 0.25), "skin": Color(0.75, 0.55, 0.4), "hair": Color(0.1, 0.1, 0.1)},
		 "schedule": [
			[h(0), "landing", "Can't sleep either? The couch is still judging us."],
			[h(9), "arcade", "Arcade opens at nine. High score or bust."],
			[h(13), "noodle_bar", "Noodle bar lunch special. Don't tell the dean, it's 'off campus'."],
			[h(16), "landing", "Soda? I keep a cooler on the landing for emergencies."],
			[h(19), "bench", "People-watching. Mara's the only one who waves back."],
			[h(21, 30), "landing", "Night shift on the landing. Best view of the last bus."]]},
	]
