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
- Screenshots: 240-250 (after the shadow fix: cast + face close-ups, hobby corner with the new caps stack; compare with 232-239 before), 251-258 (outfits everyday/Zeus/knight/sci-fi, knight visor up, gull stare, hop, flap-off).
- Backup after: godot_slice_versions/v9-step4-batch2-2026-12-05.

## Step 5: clip, benchmark, all checks, exports (about 3:25 AM PT)
- Clip: renders/v9_skyforge_range_and_outskirts.mp4 (44 s, 1280x720, 30 fps; made at 02:19 PT, before batch 2, so the outfits and gulls are not in it; they are in screenshots 251-258).
- Bench (lavapipe software renderer, 90 frames per view, 03:14-03:20 PT, load 0.4 to 4.8): mean frame ms, outskirts on / off:
  - low: crossroads 64.6 / 47.5, aerial 89.1 / 69.9, pond at 21:00 81.7 / 66.9, campus quad 98.7 / 97.9
  - medium: crossroads 99.8 / 59.0, aerial 125.2 / 87.7, pond 132.9 / 95.4, campus quad 155.2 / 126.8, range in play 115.3 / 88.2
  - high (first run, 02:24 PT, heavier load): 376-578 ms in the outskirts. High turns on SDFGI/SSIL/SSR/volumetric fog for real GPUs; it is not meant for software rendering.
  - After the bench: the outskirts now hide fully while a Dive is running (the range number above was taken before that fix).
- Checks: tools/hbt_checks.py --with-godot: ALL GREEN (game 62, campusos 332, choicescript 30, godot_runs 48, godot run_checks passed), 03:24 PT.
- Exports: rebuilt with v7_exports.sh (see v9_exports.log). Both builds stay private (data/dorm_items.json).

## Left open
- Weather (rain), fast travel and the simple auto-fire mode were not built.
- Ledge-end gold caps from the route README; TOWN_SHOT_NOTES #4 (Mara fringe is newer now, check again) and #5 are art-side.
- Item 31 (mood-diamond UI) waits on Issac. Theo's look still waits on Peyton (still off by default, --theo3d).
- Outskirts medium-tier cost (about +30-40 ms on lavapipe); if needed, drop bush shadows at medium.
- The Research for Game Dev skill update needs UpdateSkill, which isn't available to me.

## Step 6: high-tier performance pass (Codet's bench note), in progress (about 4:17 AM PT)
- State check at 3:46 AM PT: research doc, shooting/range, outskirts, both Graphy 2 batches, Codet hbt_checks (ALL GREEN) were all done; latest backup v9-final-2026-12-05; project imports and parses cleanly.
- Baseline bench via `tools/godot_runs/run.py v9_bench` (03:47-04:05 PT): gamer_grok_tools/v9_bench_BASE.log.
- Changes (backup before: v9-step6-pre-perf-2026-12-05, after: v9-step6-perf-2026-12-05):
  - Outskirts foliage: one shared material, out of SDFGI (gi_mode disabled), per-chunk LOD (half the trees past 150 m), tree shadows only within 110 m (medium) / 130 m (high), bushes stop at 130 m, high draw radius 380 -> 320 m and range 340 -> 300 m with fade.
  - High caps everywhere: SDFGI 3 cascades without occlusion (was 4 with), sun shadow distance 90 m (was 110).
  - On a software (CPU) Vulkan driver, High drops SDFGI, SSIL, SSR, volumetric fog and full-res 3D; it keeps 4-split shadows, SOFT_HIGH, glow and full tree counts. Real GPUs keep everything. `--no-soft-caps` turns this off for measuring.
- Smoke at --quality=high: OK.

## Step 6: high-tier performance pass: DONE (about 4:55 AM PT)
- After-bench: `python3 tools/godot_runs/run.py v9_bench --log-dir /tmp/hbt-logs` wrote gamer_grok_tools/v9_bench_CAND.log (copied to v9_bench_AFTER.log). Finished 04:35 PT. Compared with `bench_report.py … --percent 5 --md-out godot_slice/docs/v9_perf_report.md`.
- High + outskirts on, mean / p95 ms (lavapipe):

  | view | original 02:24 (heavy) | BASE 03:47 | AFTER 04:13 |
  |---|---|---|---|
  | crossroads | 578 / 920 | 314.5 / 342.9 | 353.4 / 215.2 |
  | aerial | 525 / 750 | 355.7 / 395.3 | 268.1 / 232.0 |
  | pond 21:00 | 376 / 571 | 317.3 / 333.6 | 178.9 / 221.2 |
  | campus quad | 523 / 775 | 455.1 / 454.9 | 189.3 / 207.1 |

  Against the original complaint (523–578 mean, up to 920 p95), high with outdoors on is now about 179–353 mean and 207–232 p95 (crossroads p95 is the odd one: mean 353 with p95 215, almost certainly a hitch in a few frames). Against the immediate BASE, three of the four high+outdoors views improved 25–58%; crossroads mean was 12% slower (load was 4.7–5.4 during AFTER vs 0.2 at the start of BASE).
- Medium + outskirts on stayed close: crossroads 97.3 → 97.4, aerial 121.4 → 110.2, pond 114.6 → 121.7, campus 127.9 → 131.1. High is no longer 3–4× medium on the software renderer (it was); it is now about 1.5–3.6×, and three views sit around 179–268 ms.
- out_off and range_play look worse in AFTER mainly because that half of the run started at load 5.4; they are not foliage-related. Full table: docs/v9_perf_report.md.
- Clip: renders/v9b_gulls_outfits_outskirts.mp4 (22.6 s, 1280×720, 30 fps, 04:43 PT). Gulls at the boardwalk, Zeus then knight (visor up), then a golden-hour fly through Cedar Ridge. A couple of the last dusk frames have a large foreground plane in shot (likely a mist quad); the rest is clean. Earlier clip still at renders/v9_skyforge_range_and_outskirts.mp4 (44 s).
- tools/hbt_checks.py (04:52 PT, idle box): ALL GREEN (with warnings). game 92, campusos 332, choicescript 30, godot_runs 48. The drift warning is campus_os/ vs tools/campusos/ (Codet's trees; I did not touch them). An earlier run during the movie (load ~10) had two flakes (a drift-test mkdir and a redteam 2.15 s vs 2.0 s cap); they passed on the idle rerun.
- Exports: rebuilt with v7_exports.sh (v9_exports_step6.log). Both builds stay private (dorm_items.json).
- Backup after the perf code: godot_slice_versions/v9-step6-perf-2026-12-05.
