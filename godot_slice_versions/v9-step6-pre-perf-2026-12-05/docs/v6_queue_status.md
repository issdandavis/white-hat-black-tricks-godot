# v6 queue status (Fri Dec 4, 2026, 6:23 PM to ~7:30 PM PT): Gamer Grok

Backups before each step: `godot_slice_versions/v6-step0-pre-`, `v6-step1-pre-`, `v6-step2-pre-`,
`v6-step3-pre-`, `v6-step4-pre-`, `v6-step5-pre-2026-12-04/`. `tests/run_checks.sh` passed after every step.

## Step 0: sanity check + Graphy 2's v6 patch
godot_slice matched my v5 state (only MELON DIABLO's `audio/` drop was new). Applied the v6 art patch and added the
heavy-beat light mood (ART_DIRECTION §0A) in `day_night.gd` (`clock.heavy` 0..1).

## Step 1 (F1): 3D Jules + Mara
- `scripts/hero_model.gd` (`HeroModel extends PersonModel`) loads `assets/characters/jules|mara/*.glb` behind the
  old API, so player, NPC, intro and story code are unchanged. `PersonModel.create(look)` picks it when the look has
  `"hero"` and `HeroModel.allowed()`.
- Motion: the 5 CMU mocap clips (relaxed idle, walk scaled to speed, run, skate push on the board). Code poses on
  top for things the clips don't have: sitting, carrying, wave, punch, and the 7 gesture-wheel poses.
- Face: Graphy 2's `scripts/jules_face.gd` (unchanged): blinks, expressions from `mood`, lip flap from `talking`
  or `face.say(text)`, eye look-at. `hold_expression` keeps a face (photo mode, movie).
- Materials per the characters_3d README §2 (skin SSS + face SSS map, clearcoat eyes, anisotropic hair cards with
  the flow map, alpha-scissor brows, hashed lashes, wrap-lit cloth, coral zip glow).
- Cheaper fallbacks: past 45 m a low-poly PersonModel twin; the face stops updating past 16 m. **Low quality,
  the web build and the Compatibility renderer use the old PersonModel** (and the web export leaves the 76 MB of glbs
  out). `--no-hero` forces the old look (used for the "before" shots).
- The old PersonModel looks now match the 3D outfits (charcoal hoodie with one coral accent; Mara dark-brown hair and
  indigo jeans, per Peyton's review).
- Posters: 8 of Graphy 2's 11 painted pieces, placed per the posters README (`scripts/poster_pass.gd`). The 3 quiet
  pieces are held for an inspect view (README rule 1).
- Licenses: `docs/art_assets_and_licenses.md`, and `CREDITS.txt` (CMU mocap line; ships in both exports). No MPFB
  (GPL) code anywhere in godot_slice or the exports.

### Step 1b (7:15 PM PT, after the interruption): Mara v1 final build
Graphy 2's newer `mara.glb` (6:46 PM PT build, after the look fixes) replaced my 6:25 PM PT copy, along with `mara_face_sss.png` and
`mara_hair_cards_flow.png`. Her default standing idle is `mara_idle_relaxed`. `skate_pose()` on Mara now falls back to her normal
idle/walk, so she never gets the board or the skate clip. `mara_skateboard.glb` was removed from godot_slice; a copy is in the
backup `v6-step1b-mara-v1-pre-2026-12-04/`. New after-shots: `screenshots-town/127-133`. The quiet posters (renamed to Nate Briggs
and Riley Cho by Graphy 2) are still not placed, so nothing in the game changed for them.

## Step 2 (F2): photo mode / movie camera (`scripts/photo_mode.gd`, key **P**)
Orbit any nearby person (N/Tab), Z/X zoom, Q/E height, camera moves (still, slow drift, dolly in, crane, handheld),
focus blur on the eyes, 2.39:1 bars, HUD hidden, 6 grades (Warm Day, Golden, Blue Hour, Rain Night, Heavy Beat,
Old Camcorder with its own screen shader), J slow-mo, L hold expression, F12 saves to `user://photos/`.
Cheap F3: a `town_wetness` global shader value in `town_surface.gdshader` (darker ground, mirror puddles). Rain Night turns it on.
Not done: the 2K CC0 texture sets and Graphy's full `wet_road.gdshader` on the roads, decals from `art-work/city/`,
and F4 (facade kit and occluders). They're bigger than "cheap" and would cost perf.

## Step 3 (C05): the dorm is the basement under the frat house
godot_slice had no gym-basement names. Renamed in the game build: `L_GymBasement` → `L_FratBasement`,
`GymBasement_Unlisted` → `FratBasement_Unlisted`, `ECHPrologueBeat::RoofBrawl` → `SideYardBrawl`,
`CS_01_RoofBrawlEnd` → `CS_01_SideYardBrawlEnd` (Source/, Content/Maps/README.md, README.md, Chapters 02 and 07 asset
tables; backups `*.bak-2026-12-04-c05`). Chapter file names are kept so links don't break.

## Step 4: audio
See `docs/audio_decision_v6.md`.

## Step 5: gameplay (first_playable_gameplay_brief.md)
- **Gesture wheel** (`scripts/gesture_wheel.gd`, key **R**): Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute,
  Dramatic Bow, Shrug, Fart. The nearest person reacts (likes and dislikes per person). Mara scores it like a judge, and a
  liked gesture is one rapport visit per shift (`state.qualify`). Withdrawn people pretend not to see.
- **Python lab polish**: `mail` (Prof. Ada*'s brief), `hint` (5 oracle hints, free), "NEW ARTIFACT ACQUIRED:
  Hermes' Ledger", and lab sounds (including the offline deflate).
- **Hanging out**: at lunch, E opens Trade stories / Myth trivia / Ask Mara to judge a gesture / Just sit / Get up.
  Each counts once per shift, and nothing makes you stand up.
- **Fight upgrade**: knightly taunt exchange, "[E] let him yield" at 1 heart (he kneels, Pip* knights Jules with a
  baguette, Mara +1), pigeons scatter, and a 60-second no-soft-lock.
- Not started: moving-day unpacking (M) and the essay hearing (L).

## Deliverables (7:32 PM PT)
- Clip: `renders/jules_mara_faces_v6.mp4` (25 s, 1280x720, 30 fps, Movie Maker). Talking, smirk, laugh, bow, thumbs-up and victory pose; Golden and Blue Hour grades.
- Medium bench, 1280x720, with the box load at 4 to 6 (Graphy 2's Blender run had finished), two A/B runs:
  - Run 1: old models day 264.2 / night 154.6 ms; 3D cast day 183.6 / night 143.2 ms.
  - Run 2: old models day 200.9 / night 172.2 ms; 3D cast day 162.7 / night 191.5 ms.
  - v5 was day 162.5 / night 176.3. The swings come from the box load (p95 is 190 to 350 ms). The bench path barely frames
    the 3D cast (triangle counts within 0.1%), so this shows the town didn't get slower, not what the 3D cast costs up close.
- Exports rebuilt at 7:27 PM PT: `web-export/` (pck 15.6 MB, old low-poly cast, no glbs) and `windows-export/WhiteHatBlackTricks.exe` (190 MB, 3D cast).
