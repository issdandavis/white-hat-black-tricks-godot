# AI player bridge — status (resume here)
Started 3:10 PM PT, Dec 5, 2026. Backup: `../godot_slice.bak-2026-12-05-bridge` (tar, no .godot).
Rules: only godot_slice/ changes (client/tests in tools/agent_client/); Godot via nohup + log files; no GitHub push; hbt_checks green at the end; board row via board_gg.py.

## Steps
- [x] 0. Backup + this file
- [x] 1. Read code (main ready flow, beats focus/interact/menu, DayOne, bus, academy, dive, RNGs, saves)
- [x] 2. docs/design/agent_bridge.md
- [x] 3. scripts/agent_bridge.gd autoload (written + check-only clean 3:19 PM; agent_obs.gd, agent_actions.gd, sim_time.gd; GameState.save_path; main.agent_bridge_on(); [autoload] in project.godot) (TCP NDJSON, lock-step, observe/reset)
- [x] 4. Observation builder
- [x] 5. Actions (high + low level, errors)
- [x] 6. Fast mode + seeds + multi-port + replay hash proof
- [x] 7. JSONL step log
- [x] 8. Godot RL Agents check (scratch copy)
- [x] 9. tools/agent_client/play_day1.py + run log + summary
- [ ] 10. hbt_checks, board row, report
Deferred from perf: after-fix outskirts re-bench (only when load < 3), private export, (board row handled at the end).

## Steering 3:19 PM (Issac via parent)
- Add: zero-person view (= JSON obs) + optional rendered views first/second/third via SubViewports (UPDATE_ONCE, 640x360, unavailable in headless).
- Add: per-frame game-logic profile, top costs here, cheap wins.
- Add: shared interfaces scaffolding (PerceptionEvent bus, smart-object offers, timetable LOD near any observer) + phases in docs/design/agent_bridge.md.
- Keep the Day 1 milestone first.

## Progress log
- 3:24 PM: first smoke OK (hello, reset 15 s, bad JSON / unknown action errors, go_to + interact opens box menu). Port 8791 was taken by another agent: tests use 18761+.
- 3:25 PM: try1/try2 found bugs: wait while the clock is off (added `seconds`), sidewalk-graph detours (straight line when the graph is >1.6x longer), objective inside/outside rooms (exit first). Client now stops after 4 identical errors.
- 3:27 PM: try3 finished FIRST DAY: 194 steps, 0 errors, sim 424 s, wall 94 s (box load ~29).
- 3:28 PM: Godot RL Agents plugin works on 4.7.2 (scratch: real wire protocol vs stand-in server). Vendored into addons/godot_rl_agents (not enabled as editor plugin). License log + CREDITS updated.
- 3:35 PM: steering items built: agent_views.gd (first/second/third SubViewports, UPDATE_ONCE), perception_bus.gd, smart_objects.gd, `profile` action + main._process section timers (prof_on, off by default). Design doc phases A/B/C written.
- Running: milestone run day1_seed1 + 2-copy replay; headless + rendered views/profile runs.
- 3:31 PM: milestone attempt 1 stuck at the bed (go_to "arrived" 1.68 m away, bed focus needs 1.5) and spent hours walking home late. Fixes: `sleep` steps right up to the bed; client goes home first, then skips to 21:00 at home; waits use `seconds` (0.2 game-min is only 0.1 s). That 400-step run still replayed identically 3 ways (original + 2 copies).
- 3:44 PM: **MILESTONE: logs/agent_runs/day1_seed1.jsonl + .md**: FIRST DAY complete, 72 steps, 0 errors, all 3 finds, game day 2 07:30 → day 3 07:00 (slept ~21:2x), sim 480.3 s.
- 3:47 PM: **Replay: REPLAY_IDENTICAL**: original run + 2 concurrent copies, 73/73 obs hashes equal (logs/agent_runs/replay_day1_seed1/).
- Speed (fast mode, box load 25-32 from other agents): single copy 4.25 game-s per wall-s (480.3 s in 113 s after reset); two copies at once 4.13 and 3.92 each (~8.0 combined). Boot + reset ~15 s.
- 3:52 PM: view rig aligned with Issac's three_views.gd placement (eye 1.62, first +0.12 m / 10 m out / 0.6 m down; watcher eye 1.6 → head 1.55, fallback 3.5 m ahead, 30 m range; chase 4.5 back 1.4 up on a SpringArm3D). Uses player.facing() not heading_dir() (heading only tracks the board). No API changed: heading_dir(), main.npcs, main.town_npcs untouched.

## Profile: per-frame game logic (3:55-4:25 PM, `profile` action, 120-240 frames per spot)
Box: no GPU (lavapipe software Vulkan), load 21-34 from other agents' Blender/Godot/Python jobs, so absolute
numbers are inflated; the split is what matters. Raw: logs/agent_runs/views_check/ and the scratch JSON.

| Spot | headless frame (all scripts + physics) | main._process total | physics | rendered frame (lavapipe) | draw calls | nodes |
|---|---|---|---|---|---|---|
| Jules's room 07:30 | 2.3 ms | 0.87 ms (1.15 rendered run) | 5.9 ms* | 137 ms | 1,502 | 17,654 |
| Cafe Row stop | 4.2 ms | 1.03 ms (1.08) | 3.2 ms* | 125 ms | 1,154 | 17,658 |
| College Hill stop | 2.6 ms | 0.60 ms (1.31) | 3.3 ms* | 109 ms | 856 | 17,665 |
*Godot's TIME_PHYSICS_PROCESS monitor, averaged; TIME_PROCESS is not meaningful with --fixed-fps.

Top main._process sections (ms/frame, rendered run, worst spot): hud_text 0.10-0.17 (clock + info strings every
frame), town_walkers 0.07-0.16, outskirts 0.04-0.16, npcs_tick 0.10-0.15, beats_buses 0.14-0.16, campus_crowd
0.02-0.16, unpack_academy_day1 0.06-0.13, hud_map_music 0.07-0.52 (spike at Cafe Row: music/ambience switch), focus 0.01-0.08.

Reading: the script side of game logic is small (~1 ms in main._process, ~2-4 ms for every script plus physics,
headless). Issac's ~30 ms of CPU per frame on the 1660 Ti is therefore mostly **render-side CPU**: ~17.6k nodes
and 850-1,500 draw calls per camera (culling, draw-list building, shadow passes). That also explains 5-15 ms per
extra camera. Cheap win done: HUD info string now rebuilds 4x a second instead of every frame (automation keeps
every frame). Not cheap, deferred: cut draw calls (MultiMesh for infill props/bikes/cars, merge static block
meshes, visibility ranges/HLOD on far town chunks, fewer shadow casters); a per-node CPU profile on Issac's
machine (Godot's profiler) to confirm the render-side split.

## Views check (4:05-4:25 PM, rendered copy, --quality=low at 640x360 on xvfb)
- Bridge views work: first/second/third PNGs at the room, Cafe Row stop (second from Mara, line of sight) and
  College Hill (second from IONE, talking). Saved under logs/agent_runs/views_check/.
- Indoor chase cam: the apartment walls have no colliders (roofless dollhouse), so the SpringArm can't feel them;
  indoors the chase cam tilts up ~45° over the walls. Outdoors the bus shelter panels also lack colliders, so
  Jules can be hidden behind them in third/second views.
- Rendered runs at medium quality were OOM-killed twice (exit 137) while other agents held ~10 GB of the box's
  16 GB; the bridge now unloads the old scene before loading main so two worlds never overlap.
- **Reference sanity check** (tools_inbox/three_views_ref/three_views.gd, read-only, run unchanged with
  `--resolution 1280x720 --script ... -- <scratch out>`): main.tscn loads with the AgentBridge autoload present
  (inert without --agent-bridge); the script measured window_only_720p (median 273 ms/frame on lavapipe) and wrote
  the 360p first/second/third PNGs, then was OOM-killed (exit 137) during the heavier configs on this busy box.
  Its third view at the start spot sits behind a wall (no spring arm), which the bridge's SpringArm3D avoids
  wherever walls have colliders. Note: the file's sha256 starts 8c7c930b977f3658, not 3313d91c235a00fa.

## Resume 4:22 PM
- State checked: backup present (300 MB), no stray Godot processes of mine, no half-written files (all scripts check-only clean).
- Checks (run 4:16 PM, after every code change): hbt_checks ALL GREEN (with the usual drift warning): game 92, campusos 332, choicescript 30, godot_runs 48; smoke SMOKE OK.
- Re-confirming the milestone on the final code (scratch run), then the board row.
- 4:23 PM: final-code confirm run logs/agent_runs/confirm_final.jsonl: FIRST DAY complete, 72 steps, hashes identical to the 3:44 milestone run (73/73).
- 4:24 PM: box idle (load ~1.1-1.8): single copy 12.98 game-s per wall-s (480.3 s in 37 s after reset); two copies at once 12.40 + 12.32 (~24.7 combined), REPLAY_IDENTICAL again.

## Deferred
- Roster/observer LOD (Phase B): designed, not built. Witness heat, per-NPC memory, reactions, gossip (Phase C): design only.
- Dive combat verbs (attack/parry/dodge) are clean stubs; Training Room plays via `wait` autopilot.
- go_to `via: "bus"` returns not_available (walks instead; last bus rule untouched in the game).
- needs/meters are placeholders (null / 0) until core_loop.md Phase 1 / Day 2 lands. Day 1 has no summary card yet: it ends on the FIRST DAY ✔ toast after sleep.
- play_day1 answers class questions with option 1, so it earns 0 credits (class step still completes).
- Draw-call reduction (the real CPU cost) and a profiler pass on Issac's machine.
- Colliders on the apartment walls / bus shelter panels so the spring arm can feel them.
- Godot RL Agents: no AIController wrapping AgentObs yet; ONNX needs .NET Godot. No training.
- From the perf follow-up: after-fix outskirts re-bench, private export rebuild (web/windows exports predate the bridge).
