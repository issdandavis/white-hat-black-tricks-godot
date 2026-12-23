> **SUPERSEDED (Dec 18, 2026):** This Dec 11 roadmap is replaced by the asset-driven, Rockstar-inspired update **[`studio/MASTER_ROADMAP_DEC18.md`](MASTER_ROADMAP_DEC18.md)** (`/workspace/college-hacker-game/studio/MASTER_ROADMAP_DEC18.md`). Use the Dec 18 file for current milestones (M0–M4, Milestone 1 "Park-to-Cafe-Row Living Town"). The Dec 11 content below is kept intact for history.

# White Hat, Black Tricks: Master Roadmap (Dec 11, 2026)

Written by Peyton for Issac Davis and the whole team. It puts everything we've talked about in one order. Usage is low, so each bot takes one small item at a time, saves, and stops.

## North star

1. **Systems first.** Pathfinding, AI logic, and movement control come before graphics. Graphics get layered on top once the systems underneath work.
2. **One small town, finished properly.** Harbor State's town comes first. Spirewater, the big city across the water, comes later as a bus ride and waits until then.
3. **Controls for everyone.** Controller, mouse and keyboard, and the touch controls that already work. Everything goes through one input layer, so VR can plug in later.
4. **Physics that feel like Bully and Skate, but more realistic, like GTA and robot sims.** Real momentum, real slopes, and real bails. Realistic physics also make the game better for training AI.
5. **Fun, engaging, college PG-13.** Jules is a hacker. Hacking is his main tool, and he only uses it on people who deserve it.

## Where things stand (Dec 11, about 2 PM PT)

- **Traffic:** written, and `traffic_check` passes 54/54. Buses drive on the right and brake. Cars stop for people in the lane and at crosswalks. Still to do: a second hash run, the full suite, and stills.
- **Pedestrians:** the sidewalk and crosswalk graph (`ped_net.gd`) and the new `town_walker.gd` are written but **not tested**. `pedestrian_check.gd` isn't written yet.
- **Skate slopes:** not started.
- **Controls:** keyboard, mouse, and gamepad share one `input_config.gd` InputMap. The touch controls are in, and the web export is ready for phone and tablet testing.
- **Interiors:** `academy_rooms.gd` already puts small rooms far away from town (at `ROOM_BASE`). That's the starting point for separate interior scenes.
- **Life sim:** the four needs (Energy, Hunger, Social, Fun) and per-NPC memory are in (`phase1_status.md`).
- **Palettes:** the planned palette is in `studio/art/ART_DIRECTION.md` §2 and is partly live in `art_direction.gd`. I found **no demo room scene yet**, so Phase 5 adds one.
- **Districts plan:** `docs/research/DISTRICTS_AND_INTERIORS_GODFATHER_MODEL_DEC11.md`, including Issac's decisions at the end.

---

## Phase 0: Finish what's half-done (systems pass)

| # | Item | Owner | Done when |
|---|---|---|---|
| 0.1 | Traffic close-out: run `traffic_check` twice and compare the hash, run the full regression suite, take stills (bus braking, shuttle at the curb), update `traffic_status.md` | Gamer Grok | Both hashes match, the suite is green, and the stills are saved |
| 0.2 | Pedestrian pathfinding: write `tools/pedestrian_check.gd`, run it, and fix problems. Targets: walkers stay on sidewalks, cross only on the walk signal, and have 0 contacts with cars or buses | Gamer Grok | `pedestrian_check` passes, and `docs/pedestrians_status.md` is written |
| 0.3 | Character and replay regression after 0.2: `test_character.py` (Marlow seeds 1/7/11, Odessa, Dez, Hollis), `replay_check` Day 1 and Day 2 | Gamer Grok | All character checks pass and both replays stay identical |
| 0.4 | Skate slopes, part 1: the board follows the ground normal on slopes, ramps, and banks, and keeps momentum downhill | Gamer Grok | The board lines up with the slope on every test ramp, and `skate_hooks_check` still passes |
| 0.5 | Fix the first-person camera wall clip in Marlow's first scene, and the COPY + PRINT 24H building overlapping the south doorway at (18, 19.9) if Issac approves | Gamer Grok (Graphy 2 flags) | Both spots are clear in stills |
| 0.6 | Finish Codet's US 101 corridor work: full `region_sim` pytest (expect 97) and `run_all_tests.sh` | Codet | Both suites pass |
| 0.7 | Update the board with the Phase 0 results | Chief of Staff | `studio/BOARD.md` matches the status docs |

## Phase 1: Controls for controller, mouse and keyboard, touch, and later VR

| # | Item | Owner | Done when |
|---|---|---|---|
| 1.1 | Input abstraction layer: one `InputRouter` that turns raw devices into game actions (move, look, interact, skate, hack, menu). Devices: keyboard/mouse, gamepad, touch | Gamer Grok | Every action works on all three device types through the same code path |
| 1.2 | Hot-swap: prompts change when the player switches device (key glyphs vs button glyphs vs touch labels). Use Graphy 2's 121-glyph `ui_controls` pack | Gamer Grok + Graphy 2 | Switching device mid-game updates every prompt |
| 1.3 | Replace the key-only HUD hint lines ("[E] PUSH") with device-aware prompts | Gamer Grok | No prompt shows the wrong device |
| 1.4 | Camera abstraction: third-person rig now, with a hook for a VR head rig later (Codet's camera rig handoff) | Codet | The camera rig reads only from the router, not from raw devices |
| 1.5 | VR-ready rules written down: no forced camera shakes, readable text sizes, teleport or smooth move as an option, seated play possible | Peyton | A short VR readiness checklist exists for Gamer Grok |
| 1.6 | Controls regression: extend the 26-scenario suite to cover all device types | Codet | The suite passes for keyboard, mouse, gamepad, and touch |

## Phase 2: Realistic physics (Bully + Skate feel, GTA + robot-sim realism)

| # | Item | Owner | Done when |
|---|---|---|---|
| 2.1 | Jules on foot: weight and momentum (accelerate, brake, turn radius), slope alignment, step-up limits | Gamer Grok | Running, stopping, and turning feel weighty but responsive in a test scene |
| 2.2 | Skate physics: four wheel rays, slope alignment, pump and carve momentum, grind detection, landing impact | Gamer Grok | A skate test track (flat, slope, ramp, rail) runs with telemetry logged |
| 2.3 | Ragdoll on bails and hard falls: switch to the ragdoll, then get back up | Gamer Grok | Bails ragdoll and recover without clipping through the ground |
| 2.4 | AI traffic vehicle physics: raycast suspension on the code-built "pre-build" cars and buses, body roll and pitch, braking weight transfer. Visual and physical only; the AI logic stays from Phase 0 | Gamer Grok | Vehicles sit on their suspension and react to bumps without breaking traffic tests |
| 2.5 | Physics telemetry for AI training: log position, velocity, contacts, slope, and bail events in a fixed format | Codet + Gamer Grok | A logged run replays identically and the log loads in the region sim tools |
| 2.6 | Physics tuning sheet: target numbers for speed, friction, and jump height | Peyton | One table Gamer Grok can tune against |

## Phase 3: Separate interiors and the Cafe Row slice

Interiors are separate scenes loaded when you enter. The outside world and the insides stay separate, which keeps loading lighter. The existing far-away `AcademyRooms` shell is the base. Most doors use a loaded interior scene. A door gets a walk-in interior only if it has a job (gig, Drop, Booth Talk, crash spot).

| # | Item | Owner | Done when |
|---|---|---|---|
| 3.1 | Interior loader: fade out at the door, load the interior scene, unload or pause the town, and restore the town on exit. Keep the outdoor sim state (traffic, peds, clock) | Gamer Grok | Entering and leaving any door works with no errors, and memory drops while inside |
| 3.2 | `districts.json` and `interiors.json` load with defaults (no save breaks) | Gamer Grok | Old saves load unchanged |
| 3.3 | Cafe Row doors: Cafe Row Coffee, Pixel Arcade (+ back booth), noodle bar, laundromat, apartment 3A | Gamer Grok | Every Cafe Row door enters and exits cleanly and obeys its hours |
| 3.4 | Late nights: Jules gets tired around 1–2 AM. At 3–4 AM he says "Ight, I'm going home," the screen fades to black, and he wakes in bed tired, with a fatigue debuff. Coffee and more sleep clear it | Gamer Grok + New Bot 1 (line) | The late-night sequence plays and the debuff clears with coffee or sleep |
| 3.5 | `districts_check.gd`: doors, hours, NPC paths near doors, no traffic lane crossing a door apron, save/load round trip | Gamer Grok | `districts_check` passes |
| 3.6 | Interior kits for the Cafe Row rooms, using existing templates | Graphy 2 | Each Cafe Row room has a greybox or kit layout ready |

## Phase 4: Hacking, collectibles, and the basement hideout

| # | Item | Owner | Done when |
|---|---|---|---|
| 4.1 | Tap v1 hacking puzzles (Terminal, Board, Hotspot), touch-friendly, Watch Dogs-style targeting | Gamer Grok | Three Cafe Row gigs can be finished with puzzles (POS fix, arcade board, noodle app) |
| 4.2 | 12 Drops (001–012) in Cafe Row. Every 10 collected gives a stat bonus or room upgrade | Gamer Grok | Collecting 10 Drops grants the reward |
| 4.3 | Basement hideout: the outdated gym in the second-campus expansion building. Stage 1 is rundown; later stages upgrade it, Saints Row 2 style. Drop rewards can feed upgrades | Gamer Grok + Graphy 2 | Stage 1 is walkable, and at least one upgrade changes the room |
| 4.4 | Punching-up rule: hacking someone who didn't deserve it costs reputation | Gamer Grok + Peyton | A wrong-target hack lowers reputation |
| 4.5 | Hack puzzle and gig text, plus booth-talk banter | New Bot 1 | Text is staged for Issac's review |

## Phase 5: Graphics on top: palettes tested in the demo room

| # | Item | Owner | Done when |
|---|---|---|---|
| 5.1 | Build a demo room: one test scene with a street, a building, props, a character, and day/night lighting, using existing templates and kits | Graphy 2 + Gamer Grok | The demo room loads and shows the current look |
| 5.2 | Load the planned palette (`ART_DIRECTION.md` §2) as a switchable set in the demo room | Graphy 2 | Palettes can be swapped in the demo room without editing the town |
| 5.3 | Stills of each palette in morning, dusk, and night moods, for Issac to pick | Graphy 2 | A still sheet is ready for Issac |
| 5.4 | Roll the chosen palette out to the town and interiors | Gamer Grok | The town and Cafe Row interiors use the approved palette |
| 5.5 | Sound pass for movement, skate, bails, traffic, and interiors (existing staged packs) | MELON | Sounds play on the right events |

## Phase 6: Widen the small town

| # | Item | Owner | Done when |
|---|---|---|---|
| 6.1 | Old Mill Square outdoors: plaza, Tideline, Hill Stairs, skate lines with Drops, first doors (library, diner) | Gamer Grok + Graphy 2 | The district is skatable and its doors work |
| 6.2 | Old Mill interiors, including the copy shop and the bar (real bars can serve drinks) | Gamer Grok | Doors work and interiors use separate scenes |
| 6.3 | Cedar Spur Yards and Ferry Landing | Gamer Grok | District is open and connected by pathfinding |
| 6.4 | Larkspur Heights and College Hill | Gamer Grok | Both districts are open |
| 6.5 | Drop rewards across the town: every 10 Drops a reward, all Drops unlock a new skateboard | Gamer Grok | Collecting all Drops unlocks the board |
| 6.6 | Bus stops that can later go to Spirewater (sign only for now) | Gamer Grok | A bus stop exists with a "coming later" route |

---

## Parking lot (deferred)

- **Spirewater, the big city:** reached by bus later. Details get decided when it's built.
- **Player driving:** Jules starts with no driver's license. Driving unlocks later. AI traffic drives now.
- **VR build:** the input and camera layers are built VR-ready now; the actual VR version comes later.
- **Real coding hacks (Tap v2):** time freezes, Watch Dogs-style, and the player types real code. Different hack types for different jobs.
- LAN multiplayer polish, Dive floors 2–3, seeded origins (pending Issac's calls).
- Fresh private Windows build and the OneDrive upload of `web-export/` (needs Issac's go-ahead).

## Waiting on Issac

1. Keep or pull **Hollis\*** and **Marlow Quince\*** (both opt-in until approved).
2. Ear-check MELON's previews (scenes, Ori kit, control_feel, voices v5, SFX v3).
3. Approve New Bot 1's two text bug fixes, the tutorial-pass questions, and the Deke Harlan details.
4. Pick the default sprint control (hold/toggle or double-tap).
5. Review Graphy 2's Round 4 cutscene strips and Gus\*.
6. Fix the COPY + PRINT 24H doorway overlap?
7. Change "[T] skip an hour" to "[T] skip ahead"?
8. Creative-direction calls: number of origins, when the origin is picked, Nerve meter visibility, 3 or 5 cliques, Day 1–2 news as flavor only. (Tone is settled: college PG-13.)
9. Pick a palette once the demo room stills are ready (Phase 5).
