# Free-play loop — status (Dec 12, 2026)

## How to play
- `godot --path . -- --loop` starts the loop right away: Day 3, 10:00, Jules waking up tired (Energy 30, fatigued).
- In normal play it switches on by itself after Day 2. The Day 1 and Day 2 story beats and replays don't change.
- Keys: **E** interact, **L** open the laptop once you own it, **Esc** close the terminal. Choices use 1/2 or the arrow keys plus E. The goal card (top left) always shows the next step and which way to go.

## The loop
1. **Leave the dorm** and walk or skate to Cafe Row.
2. **Cafe Row Coffee** is a separate interior scene: press E at the door, the screen fades and the scene loads. Exiting puts you back on the same street spot, and saving/loading inside works.
3. **Order and sit:** [E] at the counter opens Mara's menu (from `data/cafe_loop.json`): latte $4 (Energy +35, Fun +2), drip $3 (Energy +22, Fun +1), mystery muffin $2 (Hunger +15, Fun +3) or the latte + muffin combo $5. Coffee clears fatigue; the muffin alone doesn't. Ordering a coffee seats Jules at the window table.
4. **Gig:** Rook* (the regular) offers $20 to fix Pixel Arcade's router. Accept it, then go to the router box on Cafe Row, open it and pick the amber cable. You get +$20 plus some Social and Fun.
5. **Harbor Pawn & Loan** (a few doors east of the cafe, same interior system): Vic* sells a used laptop on the counter for $30. You get the inventory item `laptop` and the money is taken off.
6. **Home:** Theo* (3A) is waiting with pizza (home event, +Social). Grab a slice.
7. **Side gig (after Rook's gig is paid): Mara's till, "The double-charge" Tap.** At the counter, Mara asks about the till. A 4×4 grid of receipts appears: tap one copy of each of the 3 double charges, then press REFUND. There's a 45 s soft timer: when it runs out, the grid reshuffles with no penalty. A wrong tap costs 2 s, and 3 wrong taps reshuffle. Nothing fails for good, and it costs no Kind. Reward: +$15, Social +4, a favor from Mara and a banked free latte. Mouse, touch or Esc to walk away. (`scripts/taps/till_tap.gd`)
8. **Surf:** press L to open the laptop. The CampusOS terminal opens on HarborNet, the offline in-game web, with 7 made-up sites: harbornet.home, cafe-row.coffee, pixelarcade.gg, harborstate.edu/board, transit.harbor, pawnbook.harbor, gigs.harbor. Type `web N` or `web <name>`. Visiting any site other than the home page finishes the loop. **There's no real network access.** Every page is fixed text inside `terminal.gd`.

## Code
- `scripts/interiors/interiors.gd` (`Interiors`): reusable door → fade → instanced interior → return. Doors have opening hours, a stored return spot and save/load sync. Adding a Phase 3 interior is one `DOORS` entry plus a scene with `setup(main)` and anchors.
- `scripts/interiors/cafe_interior.gd`, `pawn_interior.gd` and their `.tscn` files: greybox rooms built from primitives.
- `scripts/free_loop.gd` (`FreeLoop`): steps, goal card, choices, payouts, home event and laptop.
- `data/cafe_loop.json`: Peyton's spec data, pasted as-is (menu, gigs, tap_params, home events, ambient). The menu and the till Tap read from it.
- `scripts/taps/till_tap.gd` (`TillTap`): the Tap. Its seed comes from (day, attempt), so it's deterministic.
- `scripts/inventory.gd` (`Inventory`): items stored in `flags.inventory`.
- `scripts/terminal.gd`: `web` / `surf` / `browse` / `go` commands and `open_web()`.
- `scripts/needs.gd`: a `fatigued` state that slows sprinting, cleared by coffee or sleep.

## Tests
- `tools/loop_check.gd -- --loop`: plays the whole loop headless, from bed to surfing, in 71 checks, then goes back to the cafe for the muffin, drip, till Tap and free latte, and prints LOOP_HASH (the same on repeated runs). `-- --day1` is a guard that confirms the loop stays off in the story days.
- Add `--stills` (rendered run) to write `renders/loop/loop_01_cafe_seated.png`, `loop_02_gig_offer.png`, `loop_03_home_event.png`, `loop_04_cafe_row_crossing.png`, `loop_05_pawnshop.png`, `loop_06_harbornet_laptop.png` and `loop_07_till_tap.png`.

## Limits / next
- Rooms and NPCs are greybox, and the scripted walk in loop_check passes through furniture (collision mask off).
- There's one gig and one home event so far. More gigs and HarborNet pages are data-only additions.
- The laptop opens the same CampusOS terminal, so its header still reads "Jules's PC".

## Peyton's CAFE_LOOP_SPEC_DEC12: what's in and what was skipped
- IN: the menu (drip $3, mystery muffin $2, combo $5, using Mara's lines), the till Tap with all its numbers, the free latte, and data/cafe_loop.json.
- SKIPPED for now (usage): Mara/Rook idle banter pools, the three time-of-day ambient customers, the Theo laundry sticky-note home event and the Harbor Coin Laundry setup, plus the tip jar, community board, condiment station and cafe sounds. The data for the ambient customers and the laundry note is already in cafe_loop.json.

## Verified so far (Dec 12, 3:47 AM PT)
- `loop_check -- --loop`: PASS 71/71, LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe on two runs. This covers the menu, the till Tap (wrong tap, reshuffle, timer reset, REFUND, free latte), the pawnshop and HarborNet. `-- --day1` guard 4/4.
- After the till Tap code: pedestrian_check 15/15 (same hash), hbt_checks green, controls PASS, touch 57/57.
- Full suite on the pre-Tap code (02:30–02:50): play_day1 62 steps, play_day2 100 steps with 0 errors, both replays REPLAY_IDENTICAL, touch 57/57 and 54/54, traffic 54/54, peds 15/15, Marlow seeds 1/7/11 32/32 each, Dez 34/34. Odessa 1/37 and Hollis 2/44 fail on test/brain schedule issues unrelated to the loop (see systems_pass_WIP.md).
- Stills 01–06 are in `renders/loop/`. The till Tap still (07) is still rendering; the Tap itself is verified headless.

Final full suite on the till Tap code, 03:57–04:27 AM PT (log: /workspace/gamer_grok_tools/loop/loop_regression_final.log). No code changed after this run.
- play_day1: DONE, 62 steps. play_day2: DONE, 100 steps, errors=0.
- replay_check Day 1: REPLAY_IDENTICAL. Day 2: REPLAY_IDENTICAL.
- traffic_check: PASS 54/54, TRAFFIC_HASH 5c827df5… (same as before).
- Also in the same run: hbt ALL GREEN (with warnings), controls PASS, touch 57/57 and 54/54, peds 15/15, loop 71/71 (hash e3ebedc6), loop day1 guard 4/4, Marlow seeds 1/7/11 32/32 each, Dez 34/34. Odessa 1/37 and Hollis 2/44 still fail on the existing test/brain schedule issues.
- Stills: loop_01..07 in renders/loop/. loop_07 shows the till Tap with the moved menu board. loop_04 shows pedestrians on the Cafe Row crosswalk.
- Not re-run at 04:37 (lean): the results above already cover the current code.
