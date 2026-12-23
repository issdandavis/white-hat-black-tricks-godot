# v8 academy status (Dec 4, 2026, PT)

Direction (Issac, 9:55 PM PT): focus on the school itself; first-years earn full Dives; academy parts working with the world running and looking good.

## Step 1: a working academy day: DONE (about 10:10 PM PT)
- Backups: `godot_slice_versions/v8-step1-pre-2026-12-04` (before), `v8-step1-done-2026-12-04` (after).
- New: `scripts/academy.gd` (Academy: schedule, doors, rooms, classes, credits, license), `scripts/academy_rooms.gd` (room builders), `scripts/v8_demo.gd` (shots).
- Five enterable rooms (hidden sets far from town, so the town pays nothing): Lecture Hall 101 (Learning Commons), Computer Lab (Annex B), Library + seminar table (Learning Commons), Counselor's office (Annex B, Dr. Sandforson 10:00-17:00), Dive Lab (Maker building, Bram 08:00-23:00). Door markers on campus with opening hours; locked doors say when they open.
- Schedule tied to the clock: 08:30 Intro to Python (Prof. Ada*, lab), 14:00 Machines & Meaning workshop demo (Prof. Okafor*, lecture hall), 16:00 Composition seminar (Prof. Vale*, library). Doors open 15 min before. Professors and seated classmates appear in the right room at the right time.
- Attending: walk in, find the gold-marked seat, E to sit. Clock jumps to start if early and stays fixed during class (design-doc rule), 3 questions from the Python lab / Code Workshop / essay material (options rotate by day). Studying at the library carrel (+20 min) gives a second try on a wrong answer that day. 2 of 3 = pass = +1 credit (once per class per day).
- Credits also from: the writing workshop (+1/day), the green Python lab suite (+2 once), the hearing (saved +2, partial +1). Terminal: `schedule`, `license`. HUD top right shows credits, license and next class.
- Smoke test `_smoke_v8` covers door focus, entering, seat, a full class with the fixed clock, credit idempotence, tiers, exit, save round-trip and locked doors at night.
- Shots 180-187 (rooms, doors, a class in progress with the question menu).
- Checks: run_checks exit 0 (SMOKE OK), pytest 45 passed, choicescript 30 passed (10:09 PM PT).

## Step 2: earned Dives: DONE (about 10:17 PM PT)
- Backup before: `v8-step1-done-2026-12-04` (taken after step 1, nothing changed in between). After: `v8-step2-done-2026-12-04`.
- New `scripts/dive.gd` (Dive): a minimal first-person Dive. WASD move, mouse (captured) or arrow keys to look, click or F to pulse-tag, Shift run, [E] log out at any time (always on the HUD). Pixel-box avatars de-res into pixel cubes and respawn after 2 s. Timer, tag count, crosshair, own sky/fog/glow per world. Arenas are hidden sets far from town.
- License gate at the Dive Lab rigs (menu on any rig): TRAINEE gets the Training Room sim (60 s, practice knights that don't fire back). CADET (3 credits) opens Pixel Arcade: Neon Joust (90 s, knights pulse back, a tag costs 2 points: "UNHORSED!"). FULL DIVER (6 credits) opens Aethermoor (120 s, violet/gold aurora, floating shelves, Polly the raven at the lobby, 3-heart heartbeat HUD, a tag = flicker-out and respawn at the lobby, 3 tags = logged out). Spirewater League shows as sophomores-only.
- Locked choices get a friendly Bram line plus a toast saying how many credits are missing and how to earn them. License upgrades announce themselves. The Dive Lab board shows tier, credits and what's open.
- Save: `credits`, `credit_keys`, `classes_done`, `dives`, `dive_best` (per world) in the save flags. Logging out adds 15 in-game minutes.
- HUD top right: credits, license, next class or IN SESSION. CampusOS: `license` and `schedule`.
- Smoke: rig focus, menu, locked gate, an auto training run that ends on its timer, back in the body, Aethermoor open at 6 credits, flicker-out after 3 tags.
- Shots 188-195.
- Checks: run_checks exit 0 (SMOKE OK), pytest 45 passed, choicescript 30 passed (10:16 PM PT).
