# Systems pass (chunks 1 + 2) — WIP, stopped 2026-12-11 ~1:50 PM PT (usage limit)

Pre-edit backup (untouched): `godot_slice.bak-2026-12-11-systems-pass.tgz`. WIP snapshot: `godot_slice.wip-2026-12-11-systems-pass.tgz`.
Logs: `/workspace/gamer_grok_tools/systems_pass/` (tc1..tc6.log; tc6 = latest, PASS).

## Chunk 1 — traffic logic: DONE in code, traffic_check PASS 54/54 (tc6.log)
- Right-hand Harbor Transit buses: `town_data.gd` BUS_LOOP/BUS_STOPS moved to right lanes (College Hill, Larkspur, Cedar Spur shelters on right kerb); `tools/town_map.py` mirrored. Front St x -63..150 stays one-way eastbound with a north kerbside bus lane (Day-1 stops unchanged).
- Bus physics (`traffic.gd`: `place_bus`, `_ensure_bus_nodes`, `_step_buses`, `bus_info`; `beats.gd` `_place_bus` → traffic): brakes for cars, buses, Jules, peds, red lights, stop signs; only when traffic density != off (scripted runs stay timetable-exact).
  - Fix today: bus obstacle sweep now uses the front half of the body along the loop (no more clipping cars inside square corners).
- Car deadlock fix (`traffic.gd` `request()`): only the lead car in a lane may take a grant (refusal "behind"). Soak: 0 respawns, longest wait 18 s.
- Shuttle curb stop + merge yield (`ai_driver.gd` kerb_off/merge_*; `traffic.gd` `merge_clear`; `data/traffic_lanes.json` curb fields).
- Ferry Way: lane exclusion removed (depot shed clears the road); soak sees cars on it.
- Peds/crowd/LAN avatars are car obstacles (`_gather`); cars yield at occupied crosswalks (`request()` "ped").
- traffic_check new tests all pass: bus stops for Jules + resumes, shuttle kerb 0.95 m + merges back, merge yield, car stops for ped in lane, car waits at crosswalk, bus brakes behind cars / red stops / stop signs, bus right-side 1695 samples 0 wrong, 0 car-bus overlaps.
- Unverified: TRAFFIC_HASH second run comparison after the last two edits (prior runs all e1868420…), collider sweep visually.
- Known limits: buses lag a lot behind timetable (stop-sign holds) → ~30 snaps per 2-min soak; buses freeze when clock paused; cars can't pass a kerbed shuttle; boarding still timetable-based.
- NEXT (chunk 1): run traffic_check twice (hash), then the full suite (copy `/workspace/gamer_grok_tools/traffic/traffic_regression.sh`, logs to systems_pass/), then stills (bus braking, shuttle at curb) into `renders/systems_pass/`, update `docs/traffic_status.md`.

## Chunk 2 — pedestrian pathfinding: code written, NOT yet tested
- `scripts/traffic/ped_net.gd` (NEW PedNet sidewalk/crosswalk graph, Dijkstra, `route`, `on_road`, `crosswalk_at`).
- `traffic.gd`: `_link_crosswalks`, `walk_signal`, `cross_ok`, `cross_enter/leave`, `people()`, `_build_zebras`; sim clock always runs.
- `scripts/town_walker.gd` rewritten: PedNet routes, crosswalk gate, side-step avoidance, hurry ×1.3 to repay waits (anti drift).
- `scripts/campus_crowd.gd`: crosswalk gating for students (crowd has no ped-ped avoidance yet).
- Smoke run + traffic_check load it without script errors; behaviour unmeasured.
- Half-done: `tools/pedestrian_check.gd` NOT written yet. Plan: boot main --day1, clock unpaused, density medium, ~90 s sampling every 6 frames:
  sidewalk adherence (moving walker with `ped.on_road(p)` and `crosswalk_at(p) < 0`, target ~0 %), signal starts only on walk phase + forced `cross_enter` red/green unit test, ped-car/bus contact (rect vs r 0.35) = 0, town-walker ped-ped and ped-Jules min distance (Jules placed on a walker's sidewalk line), schedule drift (walkers arrived at `target_spot` when expected), hash over two runs.
- NEXT (chunk 2): write `tools/pedestrian_check.gd`, run, fix; then test_character.py (Marlow seeds 1/7/11, Odessa, Dez, Hollis), replay_check Day1/Day2; stills (peds waiting at signal, crossing while car waits) + optional mp4; write `docs/pedestrians_status.md`; board row via board_gg.py.

## Dec 12 update — loop pass (see docs/loop_status.md, docs/pedestrians_status.md)
- Chunk 2 pedestrians: now TESTED. `tools/pedestrian_check.gd` passes 15/15 with a deterministic hash (Cafe Row: 0 off-road samples, 0 contacts).
- Traffic: lead-car-only signal grants (fixes the deadlock), bus clipping fixed, bus snaps only when out of sight. traffic_check passes 54/54 with a stable hash.
- Done: the free-play loop (cafe interior → gig → pawnshop laptop → home event → HarborNet on the laptop), the reusable Interiors system, inventory, and fatigue.
- First-person clip fix in `agent_views.gd` ("first" view chooses an open yaw when a wall is closer than 1.4 m). Written, but no rendered check yet.
- Peyton's cafe spec: menu and till Tap done. Banter, ambient customers and the laundry note were skipped (listed in loop_status.md).
### Still open
- Skate slopes part 1: NOT started. Next.
- test_character: Odessa 1/37 (nap drift during roster_check 17:15–18:30) and Hollis 2/44 (section 7 ignores the schedule `days` field, so the weekday and weekend blocks overlap). Both are test or brain issues, not caused by the loop.
- Crowd sampling only happens on campus. Walkers ignore props. Block NPCs use the old exits. The bus can run late because of out-of-sight catch-ups.
- The COPY + PRINT doorway overlap is untouched (needs Issac's OK).
