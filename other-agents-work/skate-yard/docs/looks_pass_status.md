# Looks pass (realistic, "like GTA 4 or better") — status (resume here)
Started 4:26 PM PT, Dec 5, 2026. Backup: `../godot_slice.bak-2026-12-05-r1` (tar, no .godot).
Source checklist: art-work/proposed_for_gamer_grok/first_day_looks_pass/LOOKS_PASS_FIRST_DAY.md (Graphy 2).
Rules: only godot_slice changes (plus the requested renders/looks_pass/ outputs); nohup + log files; CC0/CC-BY only, logged;
no push; checks green; bridge play_day1 + replay_check must still pass (0 errors, deterministic).

## Steps
- [x] Backup
- [x] 0. BEFORE shots (done 16:44 PT): scripts/looks_shots.gd (`--shots_looks`), driver tools/looks_pass/run_shots.sh (high stills
  with --no-soft-caps so SDFGI/SSIL/SSR/vol fog are on as on a real GPU; medium + low with the normal software caps). Six spots, 16:30.
  Output: ../renders/looks_pass/before/01..06_*.png (1920x1080) + times_{high,medium,low}.json. 90 frames per spot, lavapipe (CPU).
  | spot | high ms | medium ms | low ms |
  |---|---|---|---|
  | cafe_row_bus_stop | 661.7 | 285.3 | 179.9 |
  | bedroom | 656.9 | 295.7 | 193.2 |
  | quad | 596.8 | 225.1 | 142.3 |
  | classroom | 515.5 | 194.7 | 114.5 |
  | dive_lab | 487.8 | 205.4 | 115.5 |
  | cedar_ridge | 555.0 | 193.1 | 117.3 |
  Texture memory (Godot RENDER_TEXTURE_MEM_USED, includes render targets): high 1142.6 MB, medium 750.1 MB, low 156.3 MB.
- [x] 1. VRAM: tools/looks_pass/set_vram_compress.py -> 147 authored PNGs + the new PBR jpgs to compress/mode=2 (BC7, high_quality),
  normal maps normal_map=1 (BC5); 2D cutscene stills + town map stay lossless. logs/.gdignore added (bridge PNGs no longer imported).
  Medium texture memory 750.1 -> 324.3 MB (-426 MB at the same six spots; Graphy estimated ~750 MB if all art were resident).
  Box cost: medium mean 233 -> 281 ms (+21%). Lavapipe decodes BC in its software sampler; on a real GPU BC is cheaper
  than RGBA8 (less bandwidth), so this is a box-only cost. Kept.
- [~] 2-8 CODE APPLIED, all scripts parse (--check-only), NOT yet verified in a rendered run (interrupted 17:15 PT).
  Per-step text snapshots: /workspace/looks-pass-work/step_backups/pre_step{1,2,3,4,5,7}.tgz (restore = untar over godot_slice).
  2 grade: day_night.gd tonemap_agx_white 8, agx_contrast 1.15+0.10*night, adjustment_contrast 1.0, sat >= 1.08; art_direction LUT at 50%.
  3 time of day: MOODS 19.4 (#FFB366, 1.9, exp 0.95) + 20.6 rows; golden-hour sun 12-15 deg; sodium SpotLight pool (16/8/4,
    #FF9A3C, 14, range 12, 62 deg, shadows 2 nearest on real-GPU High) parked on world.lamp_heads every 0.5 s; lamp heads #FF8A26;
    shop windows #FFA040; town omni lamps sodium at 1.6.
  4 materials: scripts/pbr_lib.gd + assets/materials/pbr (18 CC0 Poly Haven sets, 512/1K/2K) on roads, sidewalks, grass, walls
    (brick/stucco/concrete/metal), kit stucco grain; CC0 decals (cracks, manholes) assets/materials/decals_cc0; logged.
  5 interiors: scripts/interior_dress.gd (apartment wood floor, 2.4x1.7 rug #6F7F92, baseboards, desk lamp #FFC58A, window spot +
    additive shaft, clutter, poster); academy rooms PBR floor/walls, chair rail, ceiling collider; lab desks jittered/tinted, props 40%,
    screen colours, 4 new posters. 8 original posters in assets/posters/poster_*_1024x1408.png.
  6 countryside: shaders/countryside_ground.gdshader + scripts/countryside_dress.gd (grass hexes, 35 m noise, soft 0.9 m road edge,
    clumps 6/3/1.5 per 10 m2, rocks); tree height mix (same RNG draws); near-fade fix untouched.
  7 Jules: _glb scale 1.0286, clip speeds x1.03, SSS only at High (wrap below), clothes rim 0.3.
  8 extras: HDRI (CC0 Kloofendal 48d) cloud layer in town_sky; TAA on real-GPU High; positional atlas 1024/2048/4096; PbrLib.retier on
    F2; HUD cleanup scripts/hud_clean.gd (one line, F1 debug, subtitle band, labels when looked at); scripts/street_density.gd.
  Bisect (scripts/looks_shots.gd --looks_ab, cafe_row, medium, cumulative): all on 945 / no window sun 894 / no density 875 /
    no sky photo 857 / 512 tex 892 / no decals 859 / no SSAO 486 / no glow 462 ms. Repeat: no aniso -16, no normal maps -13,
    no rough tex -3, no SSAO -348 ms. => the SSAO normal-roughness prepass re-samples all PBR maps in lavapipe's CPU BC decoder.
    Fix 17:35: day_night.gd drops SSAO at Medium on the software GPU only (soft cap, like SDFGI/SSIL/SSR/fog at High). Real GPUs keep it.
  17:47 check6 (high, --no-soft-caps) cafe_row looks right: clean HUD, HDRI clouds, PBR asphalt/sidewalk. High = 1581 ms on lavapipe
    (before 662) for the same prepass reason. HUD fix: location band now hugs its text (was a 742 px empty bar).
  check6 classroom/bedroom/quad also fine; high timed out at 1500 s on spot 5 (lavapipe ~2.5 s/frame at High).
  run_shots.sh: timeout 4500, High uses --looks_warm=25 --looks_frames=40 (BEFORE used 45/90; means are comparable).
- [x] AFTER shots, contact sheet, checks, bridge re-run, board (finished 8:32 PM PT).

## Wrap-up (6:57 PM PT onward)
- AFTER high stills complete 18:48 PT (all six, 1920x1080, --no-soft-caps, 25 warm / 40 frames): `../renders/looks_pass/after/01..06_*.png` + `times_high.json`. Contact sheet already at `../renders/looks_pass/contact_sheet_before_after.jpg` (will regenerate after visual fixes).
- Medium timing still running under the original `run_shots.sh after` (do not kill). Low not started yet.
- 18:58 PT visual fixes (code only; not in the AFTER stills yet):
  (a) Living-room 5.0x3.2 purple "couch goes here" rug replaced by 2.4x1.7 m `#6F7F92` at the couch spot. `couch_note` is in `debug_label` and hidden unless F1 debug (beats still tracks `wanted` from couch_choice). Bedroom 2.4x1.7 rug from InteriorDress is unchanged.
  (b) Dive Lab: cooler/lighter floor+wall palette, ceiling omnis boosted to `#E8F2FF` energy 2.0, extra fill omni 1.6, two high windows with no-shadow spots (hidden at night/Low like the apartment shaft).
- Re-shoot bedroom + dive_lab at High after the medium/low times finish.
- 19:22 PT: medium + low after times done (90 frames, soft caps on). Saved times_{medium,low}.json.
  Medium mean 233.2 -> 791.9 ms (3.40x); Low 143.8 -> 661.8 (4.60x); High 578.9 -> 2200 (3.80x, --no-soft-caps).
  Texture memory: High 1142.6 -> 958.8 MB; Medium 750.1 -> 354.7 MB; Low 156.3 -> 151.5 MB.
  SSIL already off at Medium; SSAO already off at Medium on lavapipe (soft cap). Interiors (classroom 5.1x, dive 6.3x) are the PBR+BC decoder cost, not grass.
  19:25: grass clumps hidden on software GPU at Medium/Low (tier cut #3). Real GPUs keep Medium density. Will re-time Medium after the High reshoot.
- 19:25: High reshoot of bedroom + dive_lab after the rug/label and Dive Lab fill/window fixes (same after/ paths, 02 and 05).
- 19:53 PT after_med2 (medium, grass clumps off on lavapipe, 25 warm / 40 frames): cafe 513, bedroom 910, quad 388, classroom 1025, dive 1275, cedar 693 ms.
  vs first after medium (90 frames, grass on): cedar 737->693 only (~6%). Interiors unchanged. Still ~3.4x vs before. Grass cut kept as a software-only cap (small).
  Contact sheet regenerated 19:48 PT with reshot 02/05: `../renders/looks_pass/contact_sheet_before_after.jpg` and `../renders/looks_pass/before_after.png`.
  Next: A/B medium cafe_row + classroom, current BC textures vs `--pbr-raw-512` (uncompressed 512 ImageTexture, software-only).
- 20:10 PT A/B medium (40 frames, cafe_row + classroom), current BC vs `--pbr-raw-512`:
  | spot | before | A current BC | B raw 512 | B vs before |
  |---|---|---|---|---|
  | cafe_row_bus_stop | 285.3 | 463.5 | 268.3 | 0.94x |
  | classroom | 194.7 | 985.1 | 182.6 | 0.94x |
  Both spots within (actually under) 10% of BEFORE. Kept as a software-only cap in `PbrLib._use_raw_512()`: on lavapipe, load the 512 JPGs as uncompressed ImageTextures. Real GPUs keep BC 1K/2K. `--pbr-bc` disables; `--no-soft-caps` also disables (High stills unchanged). **The real Medium budget still needs a frame-time run on Issac's 1660 Ti.**
- 20:21 PT: hbt_checks --with-godot first pass failed the Godot smoke (`move: jules playback ... sprint x1.27`, need > 1.28) because looks-pass Jules clip speeds x1.03 dropped sprint playback. Fixed `_loop_clip_speed` sprint fudge for Jules only (0.16 + 0.03*4.13) so playback stays ~x1.31. Godot suite re-run: PASSED, 49.6 s. Combined: game 92, campusos 332, choicescript 30, godot_runs 48, godot PASS; usual campus_os drift WARNING. ALL GREEN.
- 20:24–20:25 PT: `play_day1.py --port 18771 --seed 1 --name looks_pass_day1`: FIRST DAY complete, 72 steps, **0 errors**, finds latte/gull/lookout, ends day 3 07:00. `replay_check.py --copies 2 --base-port 18781`: **REPLAY_IDENTICAL**, 72/72, 13.0–13.3 game-s/wall-s. Logs: `logs/agent_runs/looks_pass_day1.*` + `logs/agent_runs/replay_looks_pass_day1/`.
- Board row updated 8:32 PM PT.

## Final table (lavapipe, box; does NOT predict a 1660 Ti)

High AFTER: 25 warm / 40 frames, `--no-soft-caps` (SDFGI/SSIL/SSR/fog on, BC textures). Medium/Low AFTER: 45/90, soft caps on, BC textures (before the raw-512 cap).

| spot | high before | high after | med before | med after | low before | low after |
|---|---|---|---|---|---|---|
| cafe_row_bus_stop | 661.7 | 1601.6 | 285.3 | 474.5 | 179.9 | 428.2 |
| bedroom | 656.9 | 2717.6 | 295.7 | 856.5 | 193.2 | 735.4 |
| quad | 596.8 | 1446.7 | 225.1 | 396.6 | 142.3 | 274.5 |
| classroom | 515.5 | 2593.6 | 194.7 | 998.3 | 114.5 | 761.8 |
| dive_lab | 487.8 | 3699.8 | 205.4 | 1288.4 | 115.5 | 1157.0 |
| cedar_ridge | 555.0 | 1541.4 | 193.1 | 737.2 | 117.3 | 613.8 |
| **mean** | **578.9** | **2200.2** | **233.2** | **791.9** | **143.8** | **661.8** |

Texture memory (RENDER_TEXTURE_MEM_USED): High 1142.6 → 958.8 MB; Medium 750.1 → 354.7 MB; Low 156.3 → 151.5 MB.

Software-only cap (kept): uncompressed 512 PBR on lavapipe. A/B medium 40 frames: cafe 463.5 → 268.3, classroom 985.1 → 182.6 (both 0.94x BEFORE). Real GPUs keep BC 1K/2K + SSAO at Medium + grass clumps.

## Deferred
- Full Medium/High frame times on Issac's 1660 Ti (required before treating any budget as real).
- 7 of 25 Poly Haven sets not wired (18 in). Lecture-hall high-window spot, wainscot panels, more 4D/4E props.
- Golden-hour / dusk / night stills (16:30 only). Some street props (blade signs, crates, litter, fire escapes).
- 8:35 PM PT: private exports rebuilt (not published; dorm_items.json is inside both).
  Windows: `../windows-export/WhiteHatBlackTricks.exe` (678,897,480 bytes, sha256 0c31c9b01e4baf7e67e4e9e184ead2fbc9cf7dbe2e93a29f0f32ced4b6233d7e) + `PLAY_ME.txt`.
  Web: `../web-export/index.html` + `index.pck` (262,805,624 bytes, sha256 27c6e2895fdfa439aebd9f4634fd19d5a71bdb1649c338f18ebc9770086c1a77).
  software_gpu() / _use_raw_512() now key only on adapter name containing "llvmpipe" or "lavapipe" (never platform, never a generic "software" substring).
  Headless smoke of the exported Windows pack (`--main-pack` + `res://scenes/main.tscn --quit-after 20`): exit 0, INFILL + DENSITY printed, no script errors.
