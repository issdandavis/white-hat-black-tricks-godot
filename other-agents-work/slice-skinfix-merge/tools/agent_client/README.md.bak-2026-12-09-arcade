# Agent client tools (standard-library Python)

Protocol and design: `docs/design/agent_bridge.md`. Status/resume notes: `docs/agent_bridge_status.md`.

| File | What it does |
|---|---|
| `bridge_client.py` | `launch()` starts Godot with the bridge (fast = `--headless --fixed-fps 60 --agent-fast`), output to a log file; `Bridge(port).call(action, **args)` sends one NDJSON request and returns the reply. |
| `play_day1.py` | Plays FIRST DAY to the end with high-level actions only, deciding from each observation. Writes `logs/agent_runs/<name>.jsonl` + `<name>.md`. `--actions-out` saves the action list for replay. |
| `phase1_check.py` | Phase 1 (needs + per-NPC memory) through the bridge, two copies at once: decay over game time, noodle/arcade refills, talk memory + repeat-talk line, save/load round trip, sleep, next-day recall, identical obs hashes. Prints `PHASE1_CHECK PASS` and `PHASE1_REPLAY_IDENTICAL`. |
| `phase1_shots.py` | Rendered proof stills of the needs strip and a remembered line (`xvfb-run -a python3 phase1_shots.py`, writes `renders/phase1/`). |
| `bridge_fixes_check.py` | Regression for the Dec 9 r2 fixes: PC terminal exits (`close_terminal`, `low ui_cancel`, `terminal`), the inspect-view message, and Ione's tour chase (`go_to ione`). Exit 0 = pass. |
| `replay_check.py` | Runs a saved action list in N fresh fast copies at once (different ports), compares per-step `obs_hash`, prints speed (game seconds per wall second). |
| `views_and_profile.py` | Grabs first/second/third views and runs the `profile` action at a few spots (rendered copy; headless reports views unavailable). |

Quick start (fast, headless):
```
python3 tools/agent_client/play_day1.py --port 8765 --seed 1 --actions-out /tmp/acts.json
python3 tools/agent_client/replay_check.py --actions /tmp/acts.json --seed 1 --copies 2
```
Ports must be free; the bridge binds 127.0.0.1 only. Run logs and views are private (they include dorm item names).
