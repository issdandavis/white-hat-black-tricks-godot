# Pacing review: Day 1 (FIRST DAY) and Day 2

**By:** Chief of Staff · **Dec 10, 2026** · **Method:** static read of `godot_slice/scripts/` (day_one, day_two, hud_clean, prompt_pill, input_config, player, unpacking, academy, beats, dive, day_summary, main) plus `docs/writing/09`, `10` and `controls_spec`. **Nothing was run and nothing in `godot_slice/` was touched.** Line numbers are from today's tree and will drift. Please confirm each item with a `play_day1` / `play_day2` bridge run before fixing.

**Clock facts the review leans on:** 2 game-min per real second (`day_night.gd:9`), so 1 game hour is 30 s. Walk 1.5 m/s, jog 3.3, sprint 5.2 (`player.gd:10-12`). Annex B to Dive Lab is about 150 m, so about 100 s on foot by default.

Priority: **P1** = a new player stalls or can't tell what to do. **P2** = noticeable wait or confusion. **P3** = polish.

---

## P1

**1. The "NEW: <control>" line is hidden, so the one-new-control-per-beat teaching never shows.**
`hud_clean.gd:138` sets `d1.l_teach.visible = debug` (F1 only). The only other place the teach text appears is the `advance()` toast (`day_one.gd:159`, 5 s).
- *Why it hurts:* Shift-jog, double-tap sprint, J planner, B marker, M map, Q board and T skip-hour are taught only by that 5 s toast. See #2 for how it gets overwritten.
- *Fix:* show `l_teach` for the first ~20 s of each step (or until the control is used), then fade it. Keep it hidden in free play.

**2. Toast collisions swallow key messages.** `main.toast()` (`main.gd:270`) is one label with no queue. Several steps toast and then `advance()` toasts in the same frame:
- `_bell()` (`day_one.gd:401` then `:404`): "BELL · the clock is ON, class 08:30" is replaced at once by "✔ Find Ione · NEXT…". This is the moment the clock starts, and the player never reads it.
- `ride_up()` (`:223` then `:225`): the arrival toast is lost.
- `place_held()` (`unpacking.gd:456-458`) then `advance()`: the last item's flavor or "moved in" line is replaced.
- Class end (`academy.gd:580`) is replaced by the Day 1 advance toast.
- *Fix:* give `toast()` a small queue (about 2 s minimum each, drop duplicates). Or merge the `advance()` text into the HUD card and keep toasts for events only.

**3. The Day 1 "free time" finds list is clipped off the HUD, so the player can't tell what to do.**
`hud_clean.gd:137` caps `l_goal` at 2 lines. `DayOne.hud_lines()` (`day_one.gd:~640`) appends the 3 finds as lines 3-5 ("○ gull…", "○ lookout…"). At about 55 characters per line in the 400 px panel, the first sentence alone fills both visible lines. The J planner lists steps only, not finds.
- *Why it hurts:* "Roam" is the one open-ended stretch of Day 1, and its goals are invisible.
- *Fix:* give `roam` and `home` a taller card (3 finds as short single-line chips: ✔ latte · ○ gull · ○ ridge). Or raise `max_lines_visible` for those two steps only. Also list the finds in the planner.

**4. Day 1 beacon and HUD send the player to a closed class.**
`target()` for step `class` (`day_one.gd:550-554`) always returns the Computer Lab door. Python's window is 08:15-09:20 (`academy.gd:20`, `class_window`). After 09:20 the lab door still glows, and inside, the seat only says "[E] sit (no class now)". The HUD text already offers 14:00 / 16:00 as alternatives (`hud_lines()`), but the beacon contradicts it.
- *Also:* the "missed" text triggers at 09:10 (`> 9*60+10`) while the class is still joinable until 09:20.
- *Also:* the clock starts at the bell, 08:15, and the window is only about 32 real seconds. A player who reads signs or the toast can miss it. Missing costs a ~140 s wait for the 14:00 class with no prompt.
- *Fix:* point the beacon at the next open class room (Lecture Hall 14:00, Library 16:00) once the lab window closes, and change the missed trigger to `>= 560`. Offer "wait here until 14:00? [T]" (see #5).

**5. Day 2 afternoon has no direction for about 3 minutes of real time.**
After the ID choice (about 10:50-13:00), step `dive` starts. `target()` (`day_two.gd:424-428`) points at the Dive Lab, which is locked until 17:00 (`dive.gd:125`, `lampwell_gate`). The only in-game cue is the rig toast. Between 10:50 and 17:00 is about 185 s of clock, and it feels like "go to the Dive Lab, get told no".
- *Fix:*
  - Until 17:00, set the goal to "Free time until 17:00. Bram opens the floor at 5 PM." and drop the beacon (or point it at the nearest cheap thing: a find, Mara, a class).
  - Make [T] snap to the next event (see #6) and offer a one-time "skip to 17:00?" prompt.
  - For Day 2 only, list optional things to do (the 14:00 workshop and 16:00 Composition credits, Mara lunch, the Rec steps).

**6. [T] skip-hour is blunt on the days where timing matters.**
`main.gd:609` runs `clock.advance(60)` with no guard. It works even while the clock is paused (Day 1 steps 0-3). The Day 2 teach text promotes it on the first step (`day_two.gd:11`).
- *Why it hurts:* on Day 2, four presses from 07:00 reach 11:00. MATH 98 is then marked skipped (`day_two.gd:362-370`, Rebel +1), and Lampwell is locked for the day because `lampwell_gate` needs today's class. A new player can lose the whole day's content by pressing a key the HUD recommends.
- *Fix:* make T snap to the next scheduled event minus 15 min (09:45 for MATH, 16:45 for the 17:00 floor, 18:30 golden hour) instead of a flat +60. Show a toast like "Skipped to 09:45: MATH 98 starts at 10:00". Never skip past a class start without a confirm. Ignore T while the Day 1 clock is paused.

---

## P2

**7. Unpack: the marker points at the box, not the gold slot, while holding an item.**
`day_one.gd:540-543` always returns the first box that still has items. `remaining_in()` excludes the held item, so when you hold the last item (or both boxes are empty) the target is a different box or `Vector3.INF`, and the beacon vanishes. The slot ghost label is the only guide. Flow cost is about 3 prompts per item (E box, menu, E slot).
- *Fix:* `if main.unpack.held != "": return main.unpack.slot_point(held)`. Consider auto-taking the next item when the box has one left.

**8. Day 2 HUD lost the direction arrow and the planner.**
`day_two.gd:456` prints only "N m · name". Day 1 uses `way_text()` with an 8-way arrow and "[J] planner". Day 2 hides `l_plan` (`:457`), so J does nothing, and its name table is stale for the ID step: it always says "the path / Wren*" even when the beacon points at the lost-and-found or at Icarus.
- *Fix:* reuse `DayOne.way_text()` with a Day 2 name function. Let J show the Day 2 list.

**9. ID "sell" intent before 13:00 points at the wrong place.**
`day_two.gd:415-420`: with `id_intent == "sell"` and Icarus not yet visible (before 13:00), the target falls through to Wren / the lost-and-found. The player is steered toward "return" while they chose "sell". Also, Wren* is only guaranteed after 13:00 (quad bench 13:00-16:00).
- *Fix:* for sell, point at `ICARUS_SPOT` regardless and show "Icarus House shows up 13:00" in the goal. For return, point at the lost-and-found until Wren is visible.

**10. Tour guide is slower than the player, and the sprint lesson doesn't apply.**
Ione walks 1.6 m/s (`day_one.gd:367`). Leg 1 to 2 is about 58 m, so about 36 s of guide time, and the jog speed is twice hers. The tour step teaches sprinting, but there is no reason to sprint on a paced tour.
- *Fix:* scale her speed to the player's gait (`clamp(player_speed * 0.9, 1.6, 4.0)`) or a flat 3.0 m/s with a short "keep up" bark if you lag more than 15 m. Move the sprint lesson to a step where distance matters (Hill to Dive Lab, about 150 m).

**11. Default movement is slow for the map size, and sprint is a double-tap.**
Default walk is 1.5 m/s with no button. Sprint is tap-then-hold within 0.32 s (`player.gd:19`, `input_config.gd` default `double_tap`). The turn-in-place lock is 0.55 s (`player.gd:413`) and triggers on any 45+ degree turn from rest, which is common indoors during unpacking and class seating.
- *Fix (matches controls_spec #4):* default `sprint_mode` to `hold` (Shift = sprint), or at least show the mode in the teach card. Skip or shorten the turn lock indoors (<= 0.2 s). Hold-to-run on the Hill-to-Dive Lab leg saves about 55 s.

**12. Class dialogue is unskippable and long.**
`academy.gd:598-604` `_say()` waits 1.6-4.5 s per line with no skip. A Python class has 2 intro lines, 3 questions and 3 reply lines (8 `_say` calls), so about 25-30 s with the clock paused. MATH 98 has 2 questions. On replay or a retry this is a pure wait.
- *Fix:* [E] / Space skips the current line. Optionally compress the intro to one line after the first class of each day.

---

## P3

- **13. Summary card can be dismissed by accident.** `day_summary.gd:137` accepts E, Enter and Space. Space is jump/dodge, so held or mashed keys can close the card instantly. Add a 0.6 s lockout, or accept only Enter and E.
- **14. Tour teaches M/map but "signposts point the way" is the only nav cue until the bell.** Add one "[M] map" line to the step-3 teach card.
- **15. Overwritten sleep toast.** `beats.gd:867` "Slept until 07:00. Game saved." overwrites the `complete()` toast from `day_one.gd:168`. Fix with #2.
- **16. Dive-gate wording.** `lampwell_gate` messages ("Bram wants you at the morning class first") appear only at the rig. Mirror them in the Day 2 `dive` goal, so a player who skipped MATH knows before walking over.
- **17. Phone prompt radius.** `day_one.gd:191` uses 3D distance to a prop 0.86 m up, so the effective ring is about 1.2 m. Use XZ distance.
- **18. Day 1 "Mara: RUN! It'll wait." (`:329`)** while the clock is paused. Harmless, but the line implies pressure that isn't there.

---

## Suggested order
1. #2 (toast queue) and #1 (teach line): one change to the HUD layer fixes both.
2. #3 and #4 (roam list, class beacon).
3. #6 and #5 (T snap, Day 2 afternoon).
4. #7-#9, then #10-#12.
