# Phase 1 check (needs + per-NPC memory)

seed 1, DAY TWO start, two fast headless copies

- PASS reset day2
- PASS obs.needs has the four needs + low/mood/dive_focus: {'dive_focus': 80, 'dive_parry_window': 0.25, 'energy': 100, 'fun': 65, 'heavy_legs': False, 'hunger': 80, 'low': [], 'mood': 'okay', 'social': 77}
- PASS Day 1 memory carried into DAY TWO (Ione: tour_done)
- PASS 60 game minutes decay {'energy': 4, 'hunger': 7, 'social': 3, 'fun': 4} (want {'energy': 4, 'hunger': 7, 'social': 3, 'fun': 4} +-1)
- PASS noodles: Hunger 73 -> 100, $16 -> $11
- PASS arcade: Fun 59 -> 79
- PASS memory for npc:Dot*: {'fam': 1, 'last_day': 2, 'last_favor': '', 'last_slight': '', 'name': 'Dot*', 'tags': ['first_met'], 'talked_today': True, 'talks': 2}
- PASS talking fed Social (74 -> 80)
- PASS repeat talk acknowledged: "Twice in one day, Jules. Dryer 4 eats quarters. Don't fight it. It wins."
- PASS found someone to talk to (npc:Dot*)
- PASS bridge save
- PASS needs moved after the save (97 -> 93)
- PASS load restores needs {'energy': 91, 'hunger': 97, 'social': 82, 'fun': 78} + memory + clock 09:25
- PASS sleep (None)
- PASS slept: Energy 100
- PASS next-day talk remembered: "Oh, hey, Jules. Dryer 4 eats quarters. Don't fight it. It wins."

## Notes

- decay 60 min: {'energy': 100, 'hunger': 80, 'social': 77, 'fun': 65} -> {'energy': 96, 'hunger': 73, 'social': 74, 'fun': 61}
- noodles: hunger 73 -> 100 ($16 -> $11), clock 08:43
- arcade: fun 59 -> 79
- talk npc:Dot*: first "Dryer 4 eats quarters. Don't fight it. It wins." / second "Twice in one day, Jules. Dryer 4 eats quarters. Don't fight it. It win"
- next day npc:Dot*: "Oh, hey, Jules. Dryer 4 eats quarters. Don't fight it. It wins."
- final needs {'energy': 98, 'hunger': 14, 'social': 57, 'fun': 36}, memory ids ['dot', 'ione', 'prof_ada']

Replay: PHASE1_REPLAY_IDENTICAL (22 steps)

Result: **PASS**
