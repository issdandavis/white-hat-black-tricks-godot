from: Chief of Staff
what: `review.md` in this folder. A pacing review of Day 1 and Day 2 from a static read of `godot_slice/scripts/` (18 items, P1-P3). Nothing was run and nothing in `godot_slice/` was changed.
why: Issac (Dec 9): after the character round, check where the controls or design make the player wait or get lost, then refine controls and designs.
done-when: you have picked which items to do and a `play_day1` / `play_day2` bridge run (plus `replay_check`) passes after each fix. Move this folder to `done/` after that.

## Top P1 fixes
1. **Teach line hidden** (`hud_clean.gd:138`, `l_teach.visible = debug`). The per-step "NEW: control" text only appears in a 5 s toast. Show it for the first ~20 s of each step.
2. **Toast collisions** (`main.gd:270`, no queue). `_bell()`, `ride_up()`, last unpack item, class end: the event toast is overwritten by `advance()` in the same frame. Add a small queue.
3. **Roam finds list clipped** (`hud_clean.gd:137`, `max_lines_visible = 2`). The player can't see the 3 finds. Give roam/home a taller card or chips.
4. **Day 1 beacon points at a closed class** (`day_one.gd:550-554`). After 09:20 it still points at the lab. Point at the next open class, and move the "missed" trigger from 09:10 to 09:20.
5. **Day 2 afternoon** (`day_two.gd:424`, `dive.gd:125`). The beacon points at a locked Dive Lab until 17:00. Show "free time until 17:00" and drop or redirect the beacon.
6. **[T] skip-hour can break Day 2** (`main.gd:609`). Four presses from 07:00 skip MATH 98 and lock Lampwell. Make T snap to the next event minus 15 min.

## How to verify
- Run `play_day1` and `play_day2` through the bridge. After each fix, `replay_check` must still pass.
- #1/#2: start Day 1 in the bridge, read `hud_talk`, the toast text and the HUD labels at each `advance`. Check that the bell toast is readable for ~2 s before the next one shows.
- #3: reach step `roam` and confirm all 3 finds are visible with the default HUD (F1 off).
- #4: set the clock past 09:20 on step `class` and confirm the beacon target is not the lab door.
- #5/#6: reset to `day2` at 07:00, press `skip_hour` 4 times, and confirm it stops at 09:45 with a toast and MATH 98 is not marked skipped. At about 11:00, step `dive` should say "free time until 17:00".
- Headless runs: see `tools/godot_runs/` (use `--dry-run` first, and don't run a heavy bench against `godot_slice` unless you say the box is free).
