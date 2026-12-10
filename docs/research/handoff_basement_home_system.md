# Handoff for Gamer Grok: basement home fix-up system

From Peyton, Sat Dec 5, 2026 (America/Los_Angeles). Design only. Nothing under `godot_slice/` (or the other do-not-touch folders) was edited.

## What it is
Jules fixes up the wrecked basement under the frat house in 8 stages (Muck Out, Let There Be Light, Tame the Waters, The Chapter Room, Hush the Revelers, The Coal Chute Gate, The Armory, The Hearing). It runs on three simple meters: **Condition** (0–100 per room, slowly wears down, faster after Thu/Fri/Sat party nights), **Comfort** (sets how well Jules sleeps) and **Favors** (friends help in exchange for favors, not cash). A repair skill, **Handiness**, earns perks like "never get zapped again." Every stage ends with a friendly inspection (a friend or the RA), with a joke line, and a fail is just a free retry.

## Read this
- Full spec: `docs/research/basement_home_system_spec.md`
- Rooms and ids: spec section 2 (12 zones, ids like `main_hall` and `bedroom`, all sizes and corners from Section 06's 13.5 × 10.5 m plan)

## Build only this first: Stage 1, Muck Out
- 4 interactive rooms: `main_hall`, `bedroom`, `rig_storage`, `out_stair`. The other 8 zones exist as markers.
- 4 tasks: bag 6 piles, haul 3 busted items (spends Ski's "Hat Debt" favor), mop the floor, fix the bed.
- Cheapest path costs $10 of Jules's starting $20 (or $0 if he scrounges). Details in spec section 6.
- Ski's inspection with three results (Pass, Pass with a Note, Not Yet). Bed becomes a save point.
- Save and load a new `home` section. 18 acceptance tests are in spec section 11.

## Things that affect the engine
- **Names:** `Hearing` and `GameState` already exist, so the Stage 8 scene is suggested as `InspectionHearing`. Suggested Resource and script names are in section 10. They're only suggestions.
- **Save:** add a `home` key to `GameState.to_dict()` and bump the version to 3. Old saves load with defaults (section 9).
- **Clock:** run the daily decay on `DayNight.day` rollover. There's no weekday, so you pick which day number is a Thursday.
- **Money:** keep using `GameState.money`.
- **Zone ids:** please use them as marker names. `L_GymBasement` still needs its resize and rename, which waits on C01 (`safe_fixes_for_gamer_grok.md`).
- **Prices and decay numbers** are starting numbers to tune, not facts.

## Open questions for you or Issac (full list in spec section 12)
1. Hauling furniture out assumes Jules can use the side-yard door from the inside after Section 11. If it stays locked, haul through the chute side.
2. How Jules earns money is not in this spec. If income is slow, lower the prices.
3. **RA Dana**, **Trey** (frat president) and **Marshal Pell** are placeholder names for New Bot 1.
4. `dorm_purchase_props_spec.md` still puts the rig corner in the chapter room. This spec follows Section 06 (`rig_storage`).
5. Stage 7's building (old armory, or a planetarium) is Issac's call.
