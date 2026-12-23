# Pacing review P1s (Day 1 + Day 2): status, Dec 10, 2026

Source: `studio/handoff/gamer-grok/pacing_review_day1_day2/review.md` (Chief of Staff, static read). Backup before any edit:
`/workspace/college-hacker-game/godot_slice.bak-2026-12-10-pacing-p1.tgz` (no `.godot`, no `logs`).
New Bot 1's two held text bugs (Day 1 Dive tip "right-click focus" in `day_one.gd:16`, Q-vs-R gesture wheel hint) are **untouched**.

## How each P1 was confirmed (before any fix, ~01:00-01:05 AM PT)
- Live AgentBridge runs on the untouched tree: `play_day1` (62 steps, 0 errors) and `play_day2` (100 steps, 0 errors), logs
  `logs/agent_runs/pacing_before_day1.jsonl` / `pacing_before_day2.jsonl`. Their toast events show the collisions.
- Headless scene run on the real `main.tscn`: `tools/agent_client/pacing_p1_check.gd` (same script before and after).
  Before log: `logs/agent_runs/pacing_p1_before_probe.log` → `PACING_P1_CHECK FAIL 0/6 fixed` (all six reproduced).

| # | Review claim | Live "before" result | Verdict |
|---|---|---|---|
| P1-1 | `hud_clean.gd:138` hides `l_teach` outside F1 | `l_teach.visible` false at 0.5 s and 21.5 s into step `unpack` (F1 off) | **Confirmed** |
| P1-2 | `toast()` overwrites without a queue | bridge log: the `ride_up` "Harbor Transit…" and `_bell` "BELL · The clock is ON…" toasts never appear in the events (only the `✔ … NEXT` advance toast); also class end ("Class over at 09:20…") overwrote the Day 1 advance toast with its NEW: line. Probe: BELL shown 0 frames, ride 0 frames | **Confirmed** (plus the class-end case) |
| P1-3 | `l_goal` 2-line cap clips the 3 finds | roam card: 6 wrapped lines, 2 visible, **0 of 3** find rows visible | **Confirmed** |
| P1-4 | beacon stays on the lab door after 09:20; "missed" fires at 09:10 while still joinable to 09:20 | beacon/target = lab door at 09:12 and 09:25. **Differs from the static read:** the seat itself is only offered until 09:10 (`academy.gd` seat check `minute < end - 10`), so the 09:10 "missed" text was right; only the beacon/target was wrong | **Confirmed (beacon); "move missed to 09:20" not applied** — it would advertise a seat the room no longer offers |
| P1-5 | Day 2 afternoon: beacon on a locked Dive Lab until 17:00 | 11:00, step `dive`: goal "Dive Lab… opens at 5 PM", beacon visible on the Dive Lab door, `lampwell_gate` = "Bram's floor opens at 5:00 PM" | **Confirmed** |
| P1-6 | `T` can skip MATH 98 and lock Lampwell | Day 2 from 07:00, 4×T → 08:00, 09:00, 10:01, 11:01; MATH 98 marked skipped (Rebel +1), step `id`, `lampwell_gate` = "Bram wants you at the morning class first". T also advanced the clock while FIRST DAY's clock was off | **Confirmed** |

## Fixes (all sim-clock: frame delta / game minutes, no wall clock)
- **P1-1** `day_one.gd`: `TEACH_S = 20.0`, `teach_t` reset in `_enter_step` (Day 2's `_enter_step` resets it too). `hud_clean.gd`: counts `teach_t` down only while the card is up; `l_teach.visible = debug or teach_t > 0`. F1 still shows it always.
- **P1-2** `main.gd`: `toast()` queue: a new toast never wipes one shown for < `TOAST_MIN_S` (2.0 s); it waits (duplicates dropped, max 4, oldest dropped). `_toast_tick(delta)` hands over to the next one. `toast(text, true)` = urgent (answer to a key press, shown at once). `clear_toasts()` replaces the two direct `hud_toast.text = ""` clears in the screenshot helpers.
- **P1-3** `day_one.gd` `_update_hud`: on `roam`/`home` the card shows the goal + one chips row (`✔ Mara's latte bet · ○ gull stare-down · ○ Cedar Ridge`), `goal_cap = 4` (else 2). `hud_lines()` (agent obs, smoke test) is unchanged; the J planner now lists the full find lines on those steps.
- **P1-4** `day_one.gd`: `class_pick()` / `class_room()` = first of Python → Workshop demo (14:00, Lecture Hall) → Composition (16:00, Library) whose seat is still offered (`< end - 10`); `target()` and the way-text name follow it. `lab_missed()` uses the same cut-off (09:10). `agent_obs.gd`: the Day 1 `class` objective id follows `class_room()` too (unchanged while the 08:30 seat is open, so play_day1 is unchanged).
- **P1-5** `day_two.gd`: `afternoon_free()` (step `dive` before 17:00): `target()` = none (beacon off; inside the Dive Lab the rig is still marked), goal "Free time until 17:00, when Bram opens the Lampwell floor. Optional: 14:00 Workshop, 16:00 Composition, Mara's counter. [T] skips ahead." (card cap 3 lines), way line "free time · Dive Lab opens 17:00". The agent objective id (`beat:academy:locked:lampwell_after_5pm`) is unchanged, so play_day2 is unchanged.
- **P1-6** new `scripts/skip_clock.gd` (`SkipClock`): [T] snaps to the next event minus 15 min (class starts the day still offers, Bram's 17:00 floor on Day 2, 18:30 golden hour, 23:45 last bus; +60 if nothing is left) and toasts where it stopped ("Skipped to 09:45 · MATH 98 starts at 10:00 (Lecture Hall 101)."). While the day still needs a class (Day 1 step `class`; Day 2 MATH 98) and its seat is about to open or still open, a tap only warns ("… Hold [T] to skip it anyway.") and **holding [T] 1.5 s** (sim time) skips on purpose, stopping when the class lets out (10:50 on Day 2, so the afternoon ID beat is still there). Ignored while FIRST DAY's clock is off. `main.gd` calls it; the bridge can press it with `low {buttons:{skip_hour:true}}` (new low button in `agent_actions.gd`). The bridge's `wait {skip:true}` is unchanged.

## After (verification, ~01:06-01:22 AM PT)
- `python3 tools/agent_client/pacing_p1_check.py --port 19262` → **PACING_P1_CHECK PASS 6/6** + 5/5 bridge checks, **PACING_P1_PY PASS**:
  - P1-1 teach visible at 0.5 s, hidden at 21.5 s.
  - P1-2 BELL 120 frames (2.0 s) then the advance toast 240 frames; ride_up the same.
  - P1-3 3 wrapped lines, cap 4, 3/3 finds visible.
  - P1-4 09:12 and 09:25 target = Lecture Hall 101 door (28, -187.4); 09:00 still the lab door.
  - P1-5 11:00 beacon off, "free time" goal fits 3/3 lines; T → 13:45, 15:45, 16:45 (never past 17:00); 17:01 beacon back on the Dive Lab door.
  - P1-6 4×T from 07:00 → 09:45 ×4, MATH 98 not skipped, step still `class`; hold → 10:50, skipped on purpose. Bridge: Day 1 07:30 T ignored.
- play_day1: 62 steps, 0 errors, ends on the summary card (`pacing_after_day1`). play_day2: 100 steps, 0 errors (`pacing_after_day2`).
- replay_check (2 copies each): Day 1 **REPLAY_IDENTICAL** (62 steps), Day 2 **REPLAY_IDENTICAL** (100 steps).
- `hbt_checks.py --with-godot`: game 100, campusos 332, choicescript 30, godot_runs 50 passed, godot PASSED; drift WARNING only (pre-existing CampusOS copies) → ALL GREEN (with warnings).
- controls_regression: **CONTROLS PASS** (walk, sprint, interact, camera, bindings).
- Also green: lan_multiplayer_check **36/36**, player_build_check 14/14, bridge_fixes_check ALL PASS, phase1_check PASS + PHASE1_REPLAY_IDENTICAL, sword_input_check 0 fails, input_check 0, glyph_check 0, camera_clip_check exit 0.

## Notes / follow-ups (not done)
- Teach strings still say "[T] skip an hour" (Day 1 `roam`, Day 2 `class`). [T] now skips to the next event; left as is because text changes go past Issac. Suggested: "[T] skip ahead".
- P2/P3 items (#7-#18) not started. #15 (overwritten sleep toast) is likely fixed by the queue as a side effect; not separately verified.
