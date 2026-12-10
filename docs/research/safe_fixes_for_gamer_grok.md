# Safe fixes for Gamer Grok (files outside Peyton's edit scope)

From `story_canon_conflicts.md`, Fri Dec 4, 2026 (PT). Nothing here was edited. None of these decides an Issac item (C01, C05, C08, C09, C12, C15, C17, C24).

## C02: MVP section still names Unreal 5.8 and Unreal-only tools
File: `docs/designs/white-hat-black-tricks-design-doc.md`
- Line 591. Old: "one small block of Harbor State in Unreal Engine 5.8, playable end to end" → New: "one small block of Harbor State, built in the current engine (the live slice is Godot 4.7, `godot_slice/`), playable end to end"
- Line 593. Old: "World Partition and day and night Data Layers wait until after the slice." → New: "Streaming town chunks and day/night lighting presets wait until after the slice."
- Line 595. Old: "Third-person locomotion on a small Motion Matching database, Control Rig for sitting and for the couch wobble, and Chaos knockback in one fight." → New: "Third-person movement with simple animation blending, IK for sitting and for the couch wobble, and physics knockback in one fight."
- Line 603. Old: "add parkour and climbing, World Partition, day and night Data Layers," → New: "add parkour and climbing, streaming town chunks, day/night lighting presets,"
Why: the live build is Godot 4.7 (`godot_slice/project.godot:9`), and the gameplay brief follows this section. The wording keeps the "which engine is canon" question (C01) open for Issac.

## C10: Chapter 1 cast missing from the design doc
File: `docs/designs/white-hat-black-tricks-design-doc.md`, after the Pitch and pillars list (after line 16).
- Old: (nothing)
- New: "- **Chapter 1 cast (from `Chapters/01_Arrival/`):** Ski, a first-year skater and tour guide; Amari, the new fight-club leader; Holland, the old leader; Cassian Whitlock and the Harbor Charter, a prestige clique and one of the rival crews; Wren Calder. Their exact villain roles wait on Issac (C09)."
Why: if the design doc is canon, these characters don't exist on paper yet. The roles are left open because C09 waits on Issac.

## C11 (design-doc half): Mara's counter location
File: `docs/designs/white-hat-black-tricks-design-doc.md`
- Line 551. Old: "Mara at the Student Union coffee counter" → New: "Mara at the Cafe Row coffee counter"
- Line 272. Old: "lecture hall and Student Union cafe." → New: "lecture hall and Mara's cafe on Cafe Row."
Why: lines 327 and 350 put Mara's cafe on Cafe Row by the laundromat and the last-bus stop, the slice uses Cafe Row, and the chapters now do too.

## C23: Root README lists only 7 of the 12 chapter files
File: `README.md`, line 13.
- Old: "(Intro, Prologue, Character Design, Arrival Action, Cafe and Hat Chase, Gym Basement Dorm, Cutscenes and Assets)"
- New: "(Overview, Intro, Prologue, Character Design, Arrival Action, Cafe and Hat Chase, Gym Basement Dorm, Cutscenes and Assets, Campus Tour, Roof Sneak-In, Fight Club, Chief Reveal)"
Why: files 08–11 exist and `PROLOGUE_AND_DORM_SPEC.md` already lists them.

## C05: Jules's basement is under the frat house (Issac decided, Dec 4)
File: `docs/designs/` (all files checked)
- Old: (none found) → New: (nothing to change)
Why: Issac decided Jules's basement dorm is under the frat house, not the gym. I searched `docs/designs/` for "basement", "frat" and "gym basement" and found no lines to change. The chapter lines that still say "gym" are listed in `docs/research/frat_basement_dorm_reference.md` under "Canon updates needed". If the slice uses names like `L_GymBasement` or "Gym Basement," those are yours to rename when it suits you.
- **Game-build renames to make when you're ready (added Dec 4, 3:35 PM PT, after C05 was applied in the chapters):** level `L_GymBasement` → frat house basement; switch `GymBasement_Unlisted`; cutscene `CS_01_RoofBrawlEnd` (now a side-yard brawl at the coal chute); chapter files `06_Gym_Basement_Dorm.md` and `09_Roof_Sneak_In.md` (titles changed, file names kept so links don't break); any gym-roof or hatch geometry in `godot_slice/` → the frat house's old coal chute on the east side, in a side yard about 12 × 8 m. Asset names are tied to C01, so Issac or Chief of Staff decides when.

- **`L_GymBasement` resize (added Dec 4, 6:24 PM PT; waiting on C01):** Issac approved swapping Section 06 to the 13.5 × 10.5 m frat-house basement plan (`Chapters/01_Arrival/06_Gym_Basement_Dorm.md`, diagram `docs/research/look_refs/frat_basement_plan_v2.svg`). The chapter greybox is already updated. When you resize the slice level (still named `L_GymBasement` until C01 is decided), go from 22.0 × 16.0 m to **13.5 m east–west × 10.5 m north–south**, typical ceiling 2.13 m with a 1.93 m beam across the main room, and use the zone table in Section 06. The old 22 × 16 plan is in `Chapters/01_Arrival/06_Gym_Basement_Dorm.22x16_backup.md`.
