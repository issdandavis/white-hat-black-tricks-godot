# Ambient traffic status (Dec 11, 2026) - Gamer Grok

Cars, a delivery van and a campus shuttle drive around Harbor End on their own. Jules can't drive yet (no licence), so this is ambient only, but the Vehicle has a swappable driver so he can later.

## Files
- `scripts/traffic/traffic.gd` (Traffic: spawn, density, cap, culling, intersections, obs, F7), `traffic_net.gd` (lane/node/move network built from `TownData.ROADS`), `ai_driver.gd`, `vehicle_driver.gd` (base), `player_driver.gd` (stub), `vehicle.gd`, `vehicle_models.gd`
- `data/traffic_lanes.json` (speeds, one-way stretches, signals, shuttle route/stops, density table, type mix), `audio/sfx/traffic/car_horn.ogg`, `tools/make_traffic_audio.py`, `tools/traffic_check.gd`
- Small edits: `main.gd`, `player.gd` (collision mask + "Slammed into a car" bail), `street_density.gd`, `world_builder.gd` (Cafe Row parked cars 0.3 m back), `touch_controls.gd` (menu entry), `agent_obs.gd`, `agent_actions.gd`, `town_builder.gd` (road slabs no longer overhang ramp tops), `town_data.gd` + `tools/town_map.py` (Larkspur shelter walk point x -150 -> -140), `day_one.gd` (Front St bus sign post moved off the centre line to (-20.2,-0.8); text untouched)

## Behaviour
- Right-hand traffic. 21 nodes, 43 lanes, 75 moves, 3130 lane-metres. Stop-sign nodes (full stop 0.6 s, first-come, conflict check), two signals (45,4.5) and (95,4.5) (14 s green / 3 s yellow / 1.5 s all-red / 10 s cross), pass-through corners, dead-end U-turns.
- Types: sedan, hatchback, delivery van, shuttle. Kinematic path followers; wheels spin, brake lamps, night headlights/tail lamps, horn.
- Cars brake for the car ahead, for Harbor Transit buses (cars treat them as obstacles; buses run on their own clock), and for Jules/NPCs (stand-still gap 3 m, slow near pedestrians). They honk at Jules within 14 m and never touch him. If Jules skates into a car he bails ("Slammed into a car").
- Shuttle: loops the town, dwells 9 s at Cafe Row and College Hill.
- Determinism: seeded RNG per car, own sim clock (physics delta), no global randf.

## Settings
- Density off/low(8)/medium(16)/high(26), hard cap 32. Default medium (low on low quality). Saved in `user://settings.cfg` [traffic] density. F7 cycles; touch Menu has "Traffic density". Flags `--traffic`, `--traffic=<d>`, `--no-traffic`.
- Off by default for scripted/agent-bridge/headless/`-s`/LAN runs unless `--traffic`; on in normal play.
- Bridge: `obs.traffic` = {count, nearest distance, stopped_for_player...} (only when on) and action `traffic_set {density}`.

## Future driving
`Traffic.take_control(car, driver)` swaps a car's driver; `PlayerDriver.licensed(state)` reads the `drivers_license` flag. Vehicle only exposes pose/speed/lamps, so a player driver just writes the pose.

## Tests
- `tools/traffic_check.gd`: 38/38 PASS (default off, net, ground continuity, no props in lanes, 30 s medium sim: on-road/right-side/no overlaps/no node conflicts, shuttle dwell, Jules standing/skating/bail, obs + bridge action, cap, determinism, 2-min high-density soak: 0 car-car and 0 car-bus overlaps, longest wait 25 s). TRAFFIC_HASH 661ad7b7be7900b8933da584b6631afe identical across two processes.
- Suite (logs `/workspace/gamer_grok_tools/traffic/`): hbt_checks --with-godot ALL GREEN (with the existing drift warning); controls_regression PASS; touch_controls_check 57/57 desktop, 54/54 touch-ui; play_day1 62 steps, play_day2 100 steps 0 errors; replay_check Day 1 and Day 2 REPLAY_IDENTICAL.
- Stills: `renders/traffic/` (cafe_row_day, shuttle_stop_and_signal, car_waits_for_jules, front_st_dusk).

## Known limits
- Harbor Transit bus loop drives its own lane side, so cars use one-way stretches where it runs; Ferry Way (depot shed) has no traffic.
- Campus crowd and LAN avatars are not obstacles; traffic is not networked (off in LAN).
- Shuttle stops in its lane, not at the kerb. Procedural low-poly cars, no interiors.

## Dec 12 close-out (Phase 0.1)
- `traffic_check` PASS 54/54 twice. TRAFFIC_HASH `5c827df5…` on both runs; offline seed hashes match.
- Fixes since the WIP:
  - Cars: only the front car in a lane may take a junction grant. This removed a deadlock at signals (0 watchdog respawns, longest wait about 18 s).
  - Buses: the obstacle sweep now covers the front half of the body along the loop, so buses no longer clip cars inside square corners (0 car–bus overlaps).
  - Bus timetable snap: buses that fall more than 160 m behind still jump to the timetable, but only when they are more than 120 m from the camera (or more than 420 m behind). They never pop in view. `catch_up` raised 1.5 → 1.8.
- Known: buses still run late at busy all-way stops (about 29 out-of-sight catch-ups per 2-minute high-density soak).
