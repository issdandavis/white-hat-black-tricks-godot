# Day 2 slice: status

Plan: `docs/design/core_loop.md` v2 (supporting: `../docs/research/day_two_content_plan.md`).
Started Sat Dec 5, 2026, 8:47 PM PT. Backup: `../godot_slice.bak-2026-12-05-day2` (tar, no .godot, 390 MB).
Rules: small saved steps, nohup Godot, checks green, no push, original assets only, board row at the end.

| Step | What | State |
|---|---|---|
| 0 | Backup, read plan + art README | done |
| A | Save v3 keys + `meters.gd` (±3 clamp, ±2/day, reason lines, logs) | done; re-verified Dec 9 (day2 smoke + play_day2 meters kind +1 / rebel -2, summary deltas) |
| B | `meter_pose.gd` SkeletonModifier3D (jules_meter_* additive) + zip/strap toggles | done (code Dec 5); rendered in the Dec 9 stills, no errors in the rendered log |
| C | MATH 98 morning class (Lesson 2 slope, credits, rise_step) | done; play_day2 Dec 9: 2 of 2 slopes, credits 1 -> 2 |
| D | `day_two.gd` + Wren ID beat (return / keep / sell to Icarus House) | done; play_day2 (return) + stills 01/02 re-rendered 12:23 Dec 9 |
| E | Lampwell Threshold Dive (kit, enemies, melee, tells, party) | done; Wren in party; stills 03-05 re-rendered 12:25 Dec 9 |
| F | Night summary card (Day 1 + Day 2) + morning hooks | done; **fixed Dec 9**: the Kind/Rule-keeper delta chips (and any label in a row) wrapped one letter per line; still 06 re-rendered 12:3x. Day 1 also ends on it (play_day1 obs.summary) |
| 5 | Cutscene panel player upgrade | optional / maybe defer |
| G | Bridge (attack/parry/dodge, obs), play_day2.py, replay, checks, renders, board | done Dec 9, board row updated 13:0x: timed dodge added; play_day2 100 steps 0 errors; REPLAY_IDENTICAL; hbt_checks; stills in `renders/day2/` |

## Log
- 9:5x PM · Steps A-F code written (meters.gd, meter_pose.gd + wear toggles in hero_model.gd, math_class.gd + MATH 98 in academy.gd, day_two.gd, dive_env_lampwell.gd + scenes/dive_lampwell.tscn, dive_enemies.gd + data/dive_enemies.json, dive_melee.gd, Lampwell wired into dive.gd, day_summary.gd, bridge actions/obs). Dive art imported with shared materials: `tools/day2/import_dive_art.py` (147 MB of glbs with embedded 2K textures -> 7.6 MB, 23 shared materials, 18 1K textures). Meter poses baked by `tools/day2/extract_meter_poses.py` -> data/jules_meter_poses.json. All scripts parse; smoke OK (Day 1 unchanged).
- Wed Dec 9, 11:08 AM PT · Resume state check: no Godot processes running. New backup `../godot_slice.bak-2026-12-09-r1` (no .godot, no logs, 360 MB). Since the 9:5x PM entry, later runs exist (not logged above until now): play_day2.py + day2_try1..7 (try7, 9:28 PM Dec 5: DAY TWO complete, 99 steps, 0 errors, summary card), day2_smoke.gd, day2_shots.gd, renders/day2/01-06 (last 3:36 AM Dec 6). The table above was never updated past step A. Not re-verified yet today: checks, replay_check for Day 2.
- Waiting on the three-part brief text (characters / Day 2 B-G / controls). It isn't in any doc, board row or memory I can read, so no new code has been written today.

- Wed Dec 9, 12:1x PM PT · Part 2 started (brief confirmed: finish Day 2 A-G). play_day2.py headless seed 1 at 11:58: DAY TWO complete, 99 steps, 0 errors, summary card shown; meters kind_cold +1 / rule_rebel -2, credits 2, party [wren]; combat attack 28 / parry 17 (13 parried, 13 perfect) / **dodge 0**. Dodge was never exercised, so: bridge `dodge` gains optional `at_tell_left` / `within_s` (waits for a tell in reach, like parry; returns `evaded` when the i-frames ate a hit; old calls unchanged) and play_day2 dodges when two tells overlap plus once on the first plain tell. Re-running (12:1x).
- 12:2x PM · play_day2 seed 1 (headless, 12:18): DAY TWO complete, 100 steps, 0 errors, summary card; combat attack 28 / parry 17 (13 parried, 13 perfect) / dodge 1 (evaded 1). `logs/agent_runs/day2_seed1.{jsonl,md}`, actions `day2_seed1_actions.json`. replay_check (2 copies): **REPLAY_IDENTICAL**, both end day 4 07:00 "done". hbt_checks --with-godot running.
- 12:3x PM · Day 2 stills re-rendered (vulkan/llvmpipe, 1280x720) into `../renders/day2/` (Dec 6 copies kept in `/workspace/brief-1209-work/day2_renders_prev/`): 01 Wren ID found, 02 Wren returned, 03 tell + parry, 04 de-res, 05 Seneschal, 06 summary card (fixed). `day2_shots.gd` now stops once the Ring shot is in unless `--day2_clip`. play_day1 (12:34): FIRST DAY complete, 72 steps, 0 errors, ends on the summary card (obs.summary: abs_day 2, "Dive was the Training Room, 2h 15m.", money $16); play_day1.py now reports the card and fails if it's missing.
- 13:0x PM · Board row updated (`docs/TEAM_BOARD.md`, Gamer Grok row via `/workspace/gamer_grok_tools/board_gg.py`): Day 2 A-G done and verified; characters + controls pass summary. Day 2 is complete.

## Day 2 closeout, Wed Dec 9, 2026 (7:44-8:10 PM PT)
**Step G low/medium benches. BOX SOFTWARE-GL ONLY (xvfb + lavapipe/llvmpipe CPU, 1280x720, soft caps ON). Not a prediction of Issac's 1660 Ti.**
Same six spots / 16:30 / `tools/looks_pass/run_times.sh <tag> <quality> --looks_times_only` (45 warm + 90 timed frames). Run files: `renders/looks_pass/day2{,b}_{low,medium}/times_*.json`.
NOISY: another bot's Godot (`/workspace/player-build-check`) ran on the box during these (load avg 3-9), so both runs are shown; the lower mean per quality is the fairer one. Looks-pass "before" (Dec 5, quiet box) for reference.

mean_ms (p95_ms) per spot:
| spot | low before | low run1 | low run2 | med before | med run1 | med run2 |
|---|---|---|---|---|---|---|
| cafe_row_bus_stop | 179.9 | 178.4 (196.6) | 162.7 (179.5) | 285.3 | 296.8 (346.5) | 239.1 (253.6) |
| bedroom | 193.2 | 219.4 (253.5) | 282.6 (325.4) | 295.7 | 311.5 (323.9) | 325.1 (533.2) |
| quad | 142.3 | 147.3 (157.5) | 128.0 (135.9) | 225.1 | 279.8 (315.8) | 407.8 (539.5) |
| classroom | 114.5 | 145.8 (155.7) | 113.1 (124.7) | 194.7 | 198.6 (297.0) | 285.5 (393.9) |
| dive_lab | 115.5 | 140.2 (152.3) | 121.3 (130.8) | 205.4 | 236.5 (300.8) | 245.3 (363.6) |
| cedar_ridge | 117.3 | 130.3 (143.2) | 111.0 (121.2) | 193.1 | 267.4 (329.6) | 193.2 (209.7) |
| **mean of 6** | **143.8** | **160.2** | **153.1** | **233.2** | **265.1** | **282.7** |

Draw calls (run1): bedroom 1460 (low) / 1750 (med), cafe_row 1191 / 1514, quad 487 / 571, classroom 341 / 379, dive_lab 141 / 186, cedar_ridge 420 / 497. Texture memory 175.6 MB (low), 342.9 MB (medium); before (after the VRAM-compress step): low 156.3 MB, medium 324.3 MB. 
Read: low/medium means are ~6-11% and ~14-21% above the Dec 5 numbers on a loaded box; spots that were quiet in a run (low run2 cafe/quad/classroom/cedar) match or beat "before", so no clear Day 2/controls regression. Real budget still needs the laptop `times_*.json`.

**Windows private build rebuilt** (Godot 4.7.2 headless `--export-release "Windows"`, preset 1, log `/workspace/gamer_grok_tools/export_win_day2.log`, exit 0): `windows-export/WhiteHatBlackTricks.exe`, 699,145,920 bytes (666.8 MiB), sha256 `9ca3bb4c63aba2a942722c470360be1c467849c6099f683f88541cdea353e90f`. Previous exe kept as `WhiteHatBlackTricks.exe.bak-2026-12-09-pre-day2` (678,897,480 bytes, sha256 `0c31c9b01e4baf7e67e4e9e184ead2fbc9cf7dbe2e93a29f0f32ced4b6233d7e`). Headless pack smoke (`--main-pack`, `--quit-after 20`): exit 0, 0 script errors, INFILL/DENSITY printed. Contains Day 2 + controls pass + AgentBridge/HUD r2 fixes. PRIVATE: includes `data/dorm_items.json`; OneDrive only, not published, not pushed. Web export NOT rebuilt (not asked). `PLAY_ME.txt` updated (backup `.bak-2026-12-09`).
