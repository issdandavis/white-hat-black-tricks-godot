# v9 status: shooting feel + KCD-style outskirts (Dec 5, 2026, PT)

Request (Issac, 1:35 AM PT): research CoD: Mobile-style shooting and Kingdom Come: Deliverance outdoors, then build the top borrows.

## Step 0: research: DONE (about 1:40 AM PT)
- `docs/research/shooting_and_outdoor_research.md`: summary, verified/unverified tables, a ranked borrow list, implementation notes, MLA Works Cited.
- Backup before code: `godot_slice_versions/v9-step1-pre-2026-12-05`.

## Step 1: shooting feel + Skyforge Drone Range: DONE (about 1:48 AM PT)
- scripts/dive.gd: ADS (right mouse or Q), light tier-scaled aim assist (slowdown + gentle pull only while you aim), recoil kick with recovery, hit markers, score pops, streak multiplier, grades.
- New CADET world "Skyforge Drone Range": 75 s, 3 waves (drones, then shield knights). Rig menu option 4.
- Smoke checks added (_smoke_v9). The first checks run failed two timing-based checks under load (ADS zoom, recoil recovery); both now wait on real time instead of frame counts.
- Screenshots 205-210 in screenshots-town/.

## Step 2: Cedar Ridge Outskirts: CODE DONE, smoke OK (about 1:53 AM PT)
- scripts/outskirts.gd (new): countryside east of town (x 190-470), dirt road loop with 6 signposts, windmill knoll, pond, Hermes' Waystone, cairn, lookout, fields, instanced forest (chunked, F2 quality scaled), deer that bolt, bird flock, 3 travellers on a fixed loop (never follow Jules), fireflies and morning mist, lanterns at night.
- Hill trail from College Hill (east edge) down to the outskirts.
- Backup: godot_slice_versions/v9-step2-outskirts-2026-12-05 (includes step 1).
- Next: outdoor screenshots, clip, benchmark, exports.

## Step 3: Graphy 2's Dec 5 handoff + lighting/NPC items: DONE (about 2:15 AM PT)
Backup before: godot_slice_versions/v9-step3-pre-handoff-2026-12-05. Backup after: v9-step3-handoff-2026-12-05.
1. theo.glb (01:58 PT export) swapped in; the `_ext_tex` stopgap and its 3 loose textures are gone. Jules/Mara untouched.
2. Skin-in-shade fix on every hero skin surface (body + face, all three): emission = albedo texture, colour (1.0, 0.86, 0.72), energy 0.06, rim tint 1.0. (Low-poly PersonModel NPCs have no textured skin, so they are unchanged.)
3. Inspect view (`scripts/inspect_view.gd`): carved bird and Name Log (A5 portrait, 148 x 210 mm) on Jules's desk; [E] opens a small dark stage, only InspectPivot turns. A/D or drag turn, W/S tilt, scroll or Q/Z zoom, F opens/closes the book, E/Esc puts it down. Framing from the props README table.
4. Route materials in `assets/materials/route/`: laundromat stair slab + landing calm, 12 gold nosing strips, coral rails, gold door in a coral frame. Pink shop signs (#ff40bf) now soft pink #D96FA6. Ledge-end gold caps: not done yet (left open).
5. PAL.window_glow is #FFA45A.
6. Six Mill Square cards copied and mapped (Lyric, vape/video, diner, SPINS, library, bakery); the four Cafe Row cards replaced with the amber versions.
7. TOWN_SHOT_NOTES_DEC5: #1 skin (item 2), #2 cap/hoodie normal scale 1.0, #3 lashes fade out past 3 m, #6 hero models pose their idle at build (lineups no longer in bind pose). #4 Mara fringe and #5 caps stack are art-side (waiting on Graphy 2). #7 done (item 6).
8. ART_DIRECTION §16: item 22 ambient floor 0.5 and blue-violet ambient at 19.4 and 20.6 (SDFGI was already on at High only; low/web unchanged). Item 23 clock runs 0.75 game-min/s from 18:30 to 21:00 at normal speed (HUD says "golden hour (clock slows)"). Items 26-28 for the outskirts travellers: schedules (hours on the road), off-screen errands they mention later, stop-and-face chats with each other, turn to face Jules on greeting; they still never follow him. Item 31 skipped (waits on Issac).
- Smoke checks added for all of the above; run_checks exit 0, pytest 45, choicescript 30 (v9_checks3.log, 02:11 PT).
- Screenshots 222-231 (route stair, Mill Square windows, golden-hour shade, desk props, inspect views).

## Step 4: Graphy 2's second Dec 5 batch: CODE DONE, smoke OK (about 2:55 AM PT)
Backup before: godot_slice_versions/v9-step4-pre-batch2-2026-12-05.
1. jules.glb (02:08 PT), mara.glb and theo.glb (02:11 PT) re-imported (lash alpha 0.22, darker brows, Mara's new fringe); new face SSS maps for Mara and Theo. HeroModel's shadow-off rule for mouth/lash/brow/eye meshes kept as is.
2. Sun soft-shadow dither (the cloth "moire"): medium and high now use light_angular_distance 0.05, shadow_normal_bias 2.0 and the SOFT_HIGH filter; low/web keeps angular 0 and SOFT_LOW. Before/after close-ups: 232-239 (before) vs 240+ (after).
3. Event outfits (`scripts/costume_events.gd` + Graphy 2's `scripts/jules_costume.gd`): sci-fi suit only inside the Dive Lab; Zeus on Toga Day (day 5, 12, 19... 07:00-19:00); foam knight at the Foam Joust Fair (day 6, 13, 20... 10:00-20:00) with the visor down while walking and up when someone talks to him. Every other day he is in the hoodie, jeans and cap. The json files are added to both export include filters.
4. Gulls (`scripts/gulls.gd`): 7 at Ferry Landing, Old Mill Square and the College Hill edge. They stare (body + head turn to Jules), hop away inside 4.2 m, flap off with a squawk inside 2.2 m (or if he runs at them), circle, and glide back 18-32 s later once he has moved on. They never follow him.
5. Caps stack re-imported.
- Smoke checks added (costume days, costume on/off, Dive Lab suit, gulls placed, hop, flee).
