# M1_LIVING_TOWN_CHECK — spec (Milestone 1: Park-to-Cafe-Row Living Town)

Script: \`m1_living_town_check.gd\` (canonical name from \`MILESTONE1_ROADMAP_GATE.md\` #18, install as \`res://tools/m1_living_town_check.gd\`).
Style: modelled on \`tools/skatepark_check.gd\`, \`loop_check.gd\`, \`skatepark_door_check.gd\` (SceneTree, \`ok()\` lines, md5 event hash, exit 0/1).

    godot --headless --fixed-fps 60 --path godot_slice -s res://tools/m1_living_town_check.gd -- --loop --traffic

Needs (staged here): \`milestone1_npc_schedule_bridge.gd\` (looked up at \`res://scripts/skatepark/\`, \`res://tools/\` or \`res://\`) and \`milestone1_town_schedules.json\` (\`res://data/skatepark/\` or \`res://\`).
One continuous session on the real \`main.tscn\`. Verified on a /tmp copy of the build: **PASS 34/34**, \`M1_HASH 7a49c5c20abf6470361729a1a5dd62c3\` identical on two runs.

## Assertions

| # | Section | Assertion | Pass threshold |
|---|---|---|---|
| A1 | data | bridge script + schedule JSON found | both exist |
| A2 | data | bridge loads cast | 13 NPCs (8 skaters + 5 town locals) |
| A3 | data | canonical slots | exactly 4: \`morning_pre_class\`, \`midday_class_bell_rush\`, \`afternoon_cafe_row_hangout\`, \`dusk_string_lights\` |
| A4 | data | phase/clock mapping | \`morning\`→pre-class, \`midday\`→class-bell, \`golden_hour\`→afternoon, \`dusk\`→string lights; clock 07:30/12:00/16:30/19:30 → those slots |
| A5 | parity | Godot replay hash == Python reference | \`ce33d74d73a55034bfc367186846f2eb\` (seed 7, 10 s steps, no traffic) |
| B1 | skate route | street gate prompt at skatepark door x 40 | \`interior:enter:skatepark\` |
| B2 | skate route | entered park on the board | \`it.current == "skatepark"\`, board \`ride\` |
| B3 | skate route | park exit prompt + back on Front St | within 1.0 m of (40, 0.1, -2.3) |
| B4 | skate route | board kept on transition | board \`ride\` |
| B5 | skate route | route stays on sidewalks / crosswalks | 0 samples on road outside crosswalk (ride line + PedNet route) |
| B6 | skate route | physics ride gate → Cafe Row Coffee | ends within 2.5 m of cafe door (15, -3.3), still riding, no \`bail:wall\` |
| B7 | skate route | continuous traversal | 0 frames with y < -0.5 or y > 2.0; 0 frames outside x [-45, 45], z [-25, 25] |
| C1 | lanes | scheduled NPCs off carriageway outside crosswalk | 0 violations over 4 slots × 0–300 s × 1 s (15,652 samples) |
| C2 | traffic | yield when vehicle within \`min_vehicle_gap_m\` (14 m) | Ada at midday t=12 with car at x -10 → \`crosswalk_wait\`, \`yield_vehicle == c1\` |
| C3 | traffic | clear crossing with no traffic | \`crossing\` |
| C4 | traffic | resume after vehicle passed | car at x +8 heading +x → not \`crosswalk_wait\` |
| C5 | traffic | live traffic snapshot keeps lanes | 0 violations (16 cars sampled with \`--traffic\`) |
| C6 | player | near-miss / collision bounds reported | overlaps inside 0.6 m counted, never silent (note line) |
| D1–D4 | interiors | Cafe Row Coffee enter, inside, return to same spot (< 1.6 m), outdoor sim kept | all true |
| D5–D8 | interiors | Harbor Pawn & Loan same four checks | all true |
| D9 | interiors | NPC interior occupancy at midday | cafe and pawn both populated |
| E1 | schedules | no orphaned/stuck NPCs | 0 NPCs outside known district/zone or still mid-route at slot end, all 4 slots |
| E2 | schedules | morning pre-class: park warm-up | ≥ 4 NPCs in \`harbor_skatepark\` |
| E3 | schedules | midday class-bell rush: Front St / Cafe Row | ≥ 5 NPCs in \`front_st_corridor\` + \`cafe_row\` |
| E4 | schedules | afternoon Cafe Row hangout | ≥ 7 NPCs in \`cafe_row\` |
| E5 | schedules | dusk string lights: crew back at park | ≥ 6 NPCs in \`harbor_skatepark\` |
| E6 | schedules | deterministic replay | two fresh bridges, 5 s steps, same hash |

## Output format

    M1_OK    <label>
    M1_FAIL  <label>
    M1_NOTE  <info>          (crowd per slot, live traffic count, ride events)
    M1_HASH  <md5>           (two runs must match)
    M1_LIVING_TOWN_CHECK PASS n/n          (exit 0)
    M1_LIVING_TOWN_CHECK FAIL n/m: <labels> (exit 1)

## Notes for wiring
- The ride uses the south sidewalk line (z -1.5). Steering straight at the cafe door (z -3.3) drifts into the shopfront and bails (\`bail:wall\`) near x 23–24; worth knowing for the seamless-route work (gate item 8).
- The park is still a separately loaded area behind the door at x 40, so "park → Front St" goes through the existing door, board kept.
- Traffic is off in scripted runs unless \`--traffic\`; yield checks use explicit vehicle snapshots so they pass either way.
