# Agent client tools (standard-library Python)

Protocol and design: `docs/design/agent_bridge.md`. Status/resume notes: `docs/agent_bridge_status.md`.

| File | What it does |
|---|---|
| `bridge_client.py` | `launch()` starts Godot with the bridge (fast = `--headless --fixed-fps 60 --agent-fast`), output to a log file; `Bridge(port).call(action, **args)` sends one NDJSON request and returns the reply. |
| `play_day1.py` | Plays FIRST DAY to the end with high-level actions only, deciding from each observation. Writes `logs/agent_runs/<name>.jsonl` + `<name>.md`. `--actions-out` saves the action list for replay. |
| `phase1_check.py` | Phase 1 (needs + per-NPC memory) through the bridge, two copies at once: decay over game time, noodle/arcade refills, talk memory + repeat-talk line, save/load round trip, sleep, next-day recall, identical obs hashes. Prints `PHASE1_CHECK PASS` and `PHASE1_REPLAY_IDENTICAL`. |
| `phase1_shots.py` | Rendered proof stills of the needs strip and a remembered line (`xvfb-run -a python3 phase1_shots.py`, writes `renders/phase1/`). |
| `bridge_fixes_check.py` | Regression for the Dec 9 r2 fixes: PC terminal exits (`close_terminal`, `low ui_cancel`, `terminal`), the inspect-view message, and Ione's tour chase (`go_to ione`). Exit 0 = pass. |
| `arcade_check.py` | Dec 9 Cafe Row arcade + TuningDB: two game copies + the `arcade_lab/` bridge at once. `arcade_list` / `arcade_start` / `arcade_step` / `arcade_stop` lock-step, `obs.arcade`, same `state_hash` (in a copy, across copies, and game copy == lab copy), tuning overrides, `flags.arcade` hi/plays incl. save/load, `pay:true`, and `tuning_db_check.gd`. Prints `ARCADE_CHECK PASS` and `ARCADE_REPLAY_IDENTICAL`. |
| `tuning_db_check.gd` | `godot --headless --path godot_slice --script res://tools/agent_client/tuning_db_check.gd`: TuningDB defaults == today's Dive constants with no `data/tuning/` file; a pack in a temp folder overrides; broken file = defaults. Prints `TUNING_DB_CHECK PASS`. |
| `replay_check.py` | Runs a saved action list in N fresh fast copies at once (different ports), compares per-step `obs_hash`, prints speed (game seconds per wall second). |
| `views_and_profile.py` | Grabs first/second/third views and runs the `profile` action at a few spots (rendered copy; headless reports views unavailable). |

Quick start (fast, headless):
```
python3 tools/agent_client/play_day1.py --port 8765 --seed 1 --actions-out /tmp/acts.json
python3 tools/agent_client/replay_check.py --actions /tmp/acts.json --seed 1 --copies 2
```
Ports must be free; the bridge binds 127.0.0.1 only. Run logs and views are private (they include dorm item names).

## Skate hooks check (Dec 9)
`godot --headless --fixed-fps 60 --path . -s res://tools/agent_client/skate_hooks_check.gd` builds a tiny skate lab around the real `player.gd` (flat pad, 5.7 % downhill + wall, rail, 6 m drop) and checks the grounded ollie apex, the wall-bail retune, `skate_snapshot()` (+4 wheels), every skate event / bail cause and `SkateClipPlayer` (fallback + a baked test clip). Prints `SKATE_HOOKS_CHECK PASS n/n`. Status: `docs/skate_hooks_status.md`.

## Dec 10: LAN multiplayer + Player Build Mode
| script | what |
|---|---|
| `lan_multiplayer_check.py` | 1 headless host + 2 headless clients + a late joiner on 127.0.0.1 (ENet 17777, bridges 19201-19204; `--enet`, `--ports`). Presence, transforms, host-authoritative build sync, per-peer undo, late-join snapshot, host save, mid-session resets. `LAN_CHECK PASS` → `logs/agent_runs/lan_multiplayer_check.md`. Stops all its Godots even on failure. |
| `player_build_check.py` | single-player check of the 7 `build_*` actions + `lan_status` off (`--port`, default 19251). `PB_CHECK PASS`. |
Flags and wire contract: `docs/lan_multiplayer_status.md`.

## Dec 10: pacing review P1s
| script | what |
|---|---|
| `pacing_p1_check.py` | runs `pacing_p1_check.gd` (headless `main.tscn` -- --day1: teach line, toast queue, roam finds card, Day 1 class beacon, Day 2 afternoon card, [T] snap) + a fast bridge copy (`--port`, default 19262) pressing [T] via `low {buttons:{skip_hour:true}}`. `PACING_P1_CHECK PASS 6/6` and `PACING_P1_PY PASS`. Status: `docs/pacing_p1_status.md`. |
