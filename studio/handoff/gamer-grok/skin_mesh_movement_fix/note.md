# Skin + mesh + movement fix (Graphy 2, Dec 11 2026)

For Gamer Grok to apply to `godot_slice/`. I did not touch `godot_slice/`. I built and tested everything in
`/workspace/slice-skinfix-check/`, then applied this exact folder to a fresh copy of today's slice
(`/workspace/slice-skinfix-merge/`, which includes your 12:09 PM traffic / `Vehicle.LAYER` edits) and ran `tests/run_checks.sh` there.
Issac's ask [pt61u]: "fix the skin and meshes, movement controls as well". Visual target: his Bully fan-remake refs.

## What was wrong (audit renders: `art-work/renders_skinfix_dec11/before/`)
- **Skin:** flat, waxy and orange-plastic. No pores, an almost flat face normal, one roughness everywhere and no warm SSS at the ears or nose.
- **Brows** rendered as speckled dots, because alpha-scissor loses coverage in the mips. **Lashes** showed as dotted lower lids. **Gus's mustache** was noisy.
- **Hair cards** read as solid helmets with stair-stepped ends (Mara, Theo). Jules's side hair was a black clump.
- **Meshes:**
  - All leads had a jagged neckline: the body's cut-edge skin poked through the collar.
  - Gus's skull poked through his cap, and his top poked through the vest edge. The hoodie had seam slits at the hips.
  - Joint weights were rough: shoulders, elbows, neck and hips stretched in run_stop, sprint and vault.
  - Theo looked too much like the others.
- **Movement:**
  - Speed ramped linearly. Velocity was separate from facing, so Jules crab-walked and slid while turning.
  - Turn-in-place triggered at 45° or more, locked for 0.55 s and snapped yaw at the end.
  - Loops cross-faded between speed bands. The `speed_scale` clamp (0.5–1.6) made feet slide at low speed.
  - The camera moved only on physics ticks, so it juddered on 144 Hz screens. Its pitch was high (-0.35).

## What changed
| Area | Fix |
|---|---|
| Skin | New `shaders/hero_skin.gdshader` (+ `hero_skin_lite.gdshader` for Medium/Low, + shared `hero_skin.gdshaderinc`). It uses Burley diffuse, GGX spec at skin F0 and `sss_mode_skin` with a warm tint, plus thin-area transmittance driven by a vertex mask (ears, nose, fingers). It adds a tiling pore detail normal (RNM blend), micro-roughness, an oily T-zone, cheek/nose flush, optional freckles (Mara 0.25), a subtle rim and the old warm self-fill. Each lead keeps its own albedo and tone; only per-character SSS strength differs (jules .30, mara .32, theo .26, gus .28). It reads 5 textures, and LITE drops SSS. |
| Eyes / mouth | Eyes: roughness 0.05 with clearcoat 1. Mouth and teeth: roughness 0.38, spec 0.45 and albedo 0.92, so the teeth no longer glow. |
| Brows / lashes / mustache | Alpha blend with render_priority 2. The mustache also gets a depth prepass. |
| Hair cards | Alpha-scissor 0.5 with ALPHA_TO_COVERAGE_AND_TO_ONE, plus a soft alpha-blend next_pass for the edges. The hair shell uses roughness 0.5 with rim. |
| Cloth | `shaders/hero_cloth.gdshader`: lambert-wrap diffuse plus a weave detail normal (knit, denim, jersey, canvas, leather; textures in `assets/characters/shared/`) that fades out by 9 m. Roughness and sheen are set per fabric. |
| Meshes (all 4 glbs) | I welded seams (Body 0.08 mm, others 0.3 mm), cleared custom normals, smoothed joint weights at the shoulders, elbows, wrists, neck and hips (max 4 influences) and pushed clipping cloth/skin inside. I tucked the body cut-edge rings under the collars, sculpted Theo's head (cheekbones, brow ridge, jaw, chin, lips, crown, ears) and wrote skin-region masks into COLOR_0. The rig, bone names, face shapes, clip names and materials are unchanged: `glb_compare.py` reports GLB_COMPARE OK for all 4. The exporter aborts if any texture is missing. |
| Movement | New `scripts/loco_feel.gd` (stick deadzone 0.18/0.95 radial, analog walk under half tilt, front-loaded accel, planted decel, eased facing). New `scripts/loco_blend.gd`: an AnimationTree BlendSpace1D of idle/walk/walk_brisk/jog/sprint, phase-locked at each clip's left heel-strike, played at cycles/s = speed / measured stride. `player.gd` gets `_foot_tick_v2`: speed travels along the facing, turn-in-place only for flicks of 90° or more (0.30 s lock, eased with no snap), pivot_180 for flicks of 135° or more, a brake on hard reversals and the skid capped at 0.7 s. |
| Camera | Physics interpolation is on for the player subtree only, so the camera and Jules are smooth at any refresh rate. The camera stays low, behind the back like ref 2: walk 3.8 m / pivot 1.38 m / fov 58 / pitch -0.12; jog 4.1/1.40/61; sprint 4.5/1.40/65; talk 3.0/1.55/50. Height and look-ahead ease between gaits. The sprint recentre only runs when the stick points camera-forward, because strafing with recentre made Jules run in circles (the smoke test caught this). Any teleport over 2.5 m resets the interpolation. |

Both new code paths can be switched off: `-- --old-skin` restores the previous StandardMaterial setup (COLOR_0 masks are kept off albedo) and `-- --old-loco` restores the v10 movement and camera.

## Apply (exact)
From `/workspace/college-hacker-game/`:
```bash
H=studio/handoff/gamer-grok/skin_mesh_movement_fix/files
G=godot_slice
cp $H/scripts/hero_skin.gd $H/scripts/loco_blend.gd $H/scripts/loco_feel.gd $G/scripts/
cp $H/scripts/hero_model.gd $H/scripts/player.gd $G/scripts/   # full files, already merged with your 12:09 PM Vehicle.LAYER edits
cp $H/shaders/*.gdshader $H/shaders/hero_skin.gdshaderinc $G/shaders/
for c in jules mara theo; do cp $H/assets/characters/$c/$c.glb $G/assets/characters/$c/; done
mkdir -p $G/assets/characters/shared && cp $H/assets/characters/shared/*.png $G/assets/characters/shared/
# optional: Gus as a 3D lead
mkdir -p $G/assets/characters/gus && cp $H/assets/characters/gus/* $G/assets/characters/gus/
# optional: test tools
mkdir -p $G/tools/skinfix && cp $H/tools/skinfix/* $G/tools/skinfix/
cd $G && godot --headless --path . --import && GODOT=godot bash tests/run_checks.sh
```
If you changed `player.gd` or `hero_model.gd` after Dec 11, 12:09 PM PT, apply `patches/player.gd.diff` and `patches/hero_model.gd.diff` instead. They are unified diffs against the Dec 11 12:09 PM slice: `patch -p0` or apply by hand. Every hunk is tagged "Dec 11" or `loco_v2`.

Changed files: `scripts/{player,hero_model}.gd` (modified); `scripts/{hero_skin,loco_blend,loco_feel}.gd`, `shaders/{hero_skin,hero_skin_lite,hero_cloth}.gdshader`, `shaders/hero_skin.gdshaderinc`, `assets/characters/shared/{skin_pores_n,skin_micro_r,cloth_knit_n,cloth_denim_n,cloth_jersey_n,cloth_canvas_n,cloth_leather_n}.png` (new); `assets/characters/{jules,mara,theo}/*.glb` (replaced; backups in `art-work/backups/before_skinfix_dec11/`); `assets/characters/gus/` (new, optional).
Note: `jules.glb` is rebuilt from the slice version, which has 24 clips. The art-work copy has 29 meter clips, and I did not merge them in.

## Verification
- **Errors / warnings:**
  - Scratch smoke, headless and Vulkan: `SMOKE OK`. Compared with the same build run with `--old-skin --old-loco`, it adds 0 errors and 0 warnings; the unique message set is identical (56 messages).
  - The leftovers were there before this change: costume-owner warnings on `jules_knight`/`jules_scifi` and leak-at-exit lines.
  - `run_checks.sh` in the merged fresh copy (`/workspace/slice-skinfix-merge`, this folder applied with the steps above): PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK, SCALE AUDIT 75/0, ALL CHECKS PASSED.
- **VRAM**, all four leads on screen at 1280x720 (llvmpipe, relative): 570.2 MB before → 572.5 MB after (+2.3 MB textures). Draw calls 111 → 118, primitives 69.5k → 94.0k. The extra draws and primitives come from the hair soft-edge pass and the mustache depth prepass. To save that cost, drop the HairCards next_pass in `hero_skin.gd`.
- **Movement test** (`tools/skinfix/loco_test.gd`): real `player.gd` + HeroModel Jules, scripted input, 144 Hz render / 60 Hz physics. Graph: `previews/movement_graph_before_after.png`; raw traces are in `data/`.
  - Speeds hit 1.50 / 3.30 / 5.20 m/s. Time to 90%: walk 0.78 → 0.58 s, jog 0.32 s, sprint build 0.51 s.
  - Analog half tilt: 0.34 → 1.11 m/s. Before, a light tilt crawled at 0.34 m/s.
  - Walk stop 0.17 s, with slide p75 148 → 3 cm/s. Skid stop 0.82 s.
  - **Camera smoothness** (per-frame travel CV, 0 = perfectly smooth): walk 1.18 → 0.012, jog 1.18 → 0.006, sprint 1.18 → 0.003. That is the 144 Hz judder fixed.
  - **Planted-foot slide**, median cm/s before → after: walk 45 → 48, half-tilt 15 → 21, jog 38 → 43, sprint 98 → 74, walk curve 48 → 37, jog curve 28 → 33, hard reversal 56 → 81. Steady-state feet are about the same; sprint and walking curves improved.
  - The tree measures every clip's real planted-foot speed from its tracks. Authored `speed_mps` was off: sprint 3.97 vs 4.34 at the feet.
  - The ~40 cm/s floor at a walk appears in both versions, so it is in the clips or the metric, not in the blend.
- Previews (`previews/`):
  - `compare_faces_golden_night.png`
  - `compare_mid_golden_night.png`
  - `compare_day_eyes_bend.png`
  - `compare_jules_vs_theo.png`
  - `compare_moodboard_bully_refs.png` (Issac's refs are shown for comparison only and copied into nothing)
  - `movement_graph_before_after.png`

## Known gaps
- Gus has only idle/walk/run clips: no jog, sprint, start, stop or turn. His arms stay stiff at jog speed.
- The AnimationTree covers loops only. Starts, stops, turns, jumps and skids are still AnimationPlayer one-shots, joined with a 0.2 s pose fade.
- The skeleton pose is not physics-interpolated. The body and camera are smooth, but the limbs update at 60 Hz.
- Hard-reversal slide got worse (56 → 81 cm/s) because Jules brakes on the spot before pivot_180. A proper reversal clip would fix it.
- Skid total stop is 0.82 s; the smoke test window is 0.6–1.6 s and the 0.7 s cap applies to the skid clip.
- The skin reads warmer and more saturated than before, especially under sodium light. If that is too orange, lower `sss_strength` in `HeroSkin.PRESETS` or `self_fill`.
- Theo's black hair now reads slightly blue-grey in day light from the sky reflection on the 0.5-roughness shell. If it bothers anyone, raise the hair shell roughness in `hero_skin.gd` to 0.65.
- Hair is softer at the edges but still card geometry: Mara's bun shows stair-steps up close. It needs re-authored cards. Theo's re-sculpt is subtle; the cheekbones and brow ridge show in the side light.
- Collar edges are much cleaner but not perfect: a few mm of jag remain on Jules's hoodie rim in close-ups. Remaining clip counts: Gus Top under Vest 1195 verts, Mara Top under Apron 372.
- llvmpipe performance numbers are relative only; test on the 1660 Ti.

---

# Pass 2 (Dec 11 2026, ~1:00–1:45 PM PT)

Issac's notes for this pass: the Bully and other refs are inspiration only, not a target to copy [pt64u]. Night light should be mixed bulbs with a yellow-white moon, not a cool-blue fix. As before, I built and tested in `/workspace/slice-skinfix-merge/` (today's slice + pass 1) and did not touch `godot_slice/`. The pass 1 versions of `files/` and `patches/` are kept in `pass1_snapshot/`.

## What changed
| # | Area | Pass 2 change |
|---|---|---|
| 1 | Skin tone | `hero_skin.gdshaderinc`: new `skin_sat` (albedo saturation around luma, default 0.86) and `shade_sat` (0.8, desaturates the warm self-fill). The SSS tint is calmer (0.90, 0.52, 0.42 instead of a hot orange), `self_fill_color` is near-neutral (1.0, 0.93, 0.87) and SSS strength now follows the thin-area mask (`0.45 + 0.9*thin`). `HeroSkin.PRESETS` sets a per-lead tint, strength and saturation (jules .24/.86, mara .26/.88 with freckles .25, theo .20/.90 with a deeper, redder tint, gus .22/.84), so each tone still reads. |
| 2 | Hair | Cards: scissor 0.62 with A2C, a soft next_pass at 0.9 alpha, roughness 0.66, spec 0.16, rim off and anisotropy 0.55. The hair shell gets roughness 0.66, spec 0.16, rim off and anisotropy 0.55. That removes the blue sky-sheen on Theo's black hair and softens the stair-steps. Mara's bun is better but still card geometry (see gaps). |
| 3 | Theo | Extra sculpt on the Theo glb only (`art-work/src/skinfix_dec11_p2/fix_p2.py`): jaw +7 mm wide / -2 mm down, cheekbones +4 out / +3 fwd, chin +4 fwd / -4 down, nose bridge +3.5, tip +2.5, wings +2.5, brow ridge +3.5, temples -3. The rig, bone names and shape-key names are unchanged. |
| 4 | Gus clips | `gus_jog`, `gus_sprint`, `gus_walk_brisk`, `gus_walk_start`, `gus_walk_stop`, `gus_run_stop`, `gus_turn_l90`, `gus_turn_r90`, `gus_pivot_180`. They are retargeted from Jules's shared-rig clips, with root/pelvis travel scaled by 0.968 (pelvis height) and Gus's own posture (spine/neck/head/clavicle deltas from his idle). `clip_speeds.json` gets a `gus` entry. |
| 5 | Movement | `loco_blend.gd`: the AnimationTree now has a OneShot "act" over the loop blend, fed by a "shot" AnimationNodeAnimation (custom timeline) through a TimeScale. `hero_model.gd` routes `walk_start`, `walk_stop`, `run_stop`, `turn_l90`, `turn_r90` and `pivot_180` through it, so starts, stops and turns blend in the tree with no pose pop, and turns use the clip's own Root yaw. `player.gd`: turn-in-place follows the clip's root yaw, bounded to ±25° of the eased curve. A new **reversal plant**: a hard reversal above 1.6 m/s fires `run_stop` as a plant, facing is frozen, braking follows the clip's root travel (never slower than decel 14), and `pivot_180` fires at rest. The skid uses the clip's root speed, so the feet stay planted. |
| 6 | Cloth | Instead of pushing verts, under-layer faces are deleted when they are fully covered in the rest pose, at least 3 cm from the outer garment's edges, **and** a ray-visibility test passes: rays along the normal plus a 45° cone must all hit the outer garment, with one extra ring kept for motion. Neck openings, vest fronts and cuffs keep their under-layer, so you can't see through the collar. A first version without the ray test opened see-through holes at the necklines, which I caught in the renders and fixed. Faces removed: Gus Top under Vest 1455; Mara Top under Apron 295; Jules Body under Hoodie+HoodRoll 24 and Jeans under Hoodie 107; Theo Body under Top+TeeCollar 84. Shape keys are kept. |

Night lighting proposal (no `godot_slice` edits): `art-work/world_kit/proposals/night_lighting_p2.md`, also copied to `studio/handoff/codet/world_graphics_kit/night_lighting_p2_proposal.md`. It covers HPS #FFA552 (2000–2200K) on older streets, LED 3500K #FFDDB4 on newer ones, porch 2700K #FFB86E, moon (1.0, 0.93, 0.82) at 0.12–0.16 and night ambient (0.33, 0.33, 0.37) at 0.55. It lists the exact spots in `art_direction.gd`, `day_night.gd`, `town_builder.gd` and `world_lighting.gd`.

## Flags (A/B, all still work)
- `-- --old-skin`: pre-Dec-11 StandardMaterial skin
- `-- --old-loco`: v10 movement and camera
- `-- --old-shots` (new): start/stop/turn one-shots go back through the AnimationPlayer with a pose fade instead of the tree OneShot

## Apply (pass 2)
Same steps as above (all files in `files/` are now pass 2), plus:
```bash
cp $H/assets/characters/clip_speeds.json $G/assets/characters/
for c in jules mara theo gus; do mkdir -p $G/assets/characters/$c && cp $H/assets/characters/$c/$c.glb $G/assets/characters/$c/; done
```
`patches/{player,hero_model}.gd.diff` and the new `patches/clip_speeds.json.diff` are regenerated against the current `godot_slice` (player.gd 12:09 PM, hero_model.gd unchanged). The new `hero_skin.gd`, `loco_blend.gd` and `hero_skin.gdshaderinc` are full-file copies. Glb backups: `art-work/backups/before_skinfix_p2_dec11/`.

## Verification
- `tests/run_checks.sh` in `/workspace/slice-skinfix-merge`: PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK, SCALE AUDIT 75/0, **ALL CHECKS PASSED**, 0 ERROR/WARNING lines (log: `data/run_checks_p2.log`).
- **Planted-foot slide**, median cm/s, old → pass 1 → pass 2 (`data/loco_{old,p1,p2}.json`, `data/slide_summary_p2.json`):
  - sprint 97.8 → 73.7 → **71.3**
  - skid 111.5 → 76.9 → **4.0** (stop 0.83 → 0.76 s)
  - hard reverse 56.5 → 81.4 → **56.3**
  - flick turn 51.7 → 67.4 → **49.2**
  - walk curve 47.5 → 37.1 → **33.0**
  - jog curve 28.3 → 33.1 → 31.3
  - walk 44.7 → 48.1 → 46.6
  - jog 37.8 → 43.3 → 49.3 (worse, see gaps)
  - The camera CV holds at 0.012 / 0.006 / 0.003.
- **Cloth:** the vertex poke-through metric barely moves: the totals are within ±3%, and Gus's matching clips are unchanged (idle 114, walk 97, run 91). It samples rest-pose-covered verts, so it does not see the deleted faces and stays noisy. The real check is the renders: the Gus vest and Mara apron read clean in the jog bend (`p2_gus_clips_and_cloth.png`), and the collars show no holes (`p2_compare_faces_golden_night.png`). Reports are in `art-work/src/skinfix_dec11_p2/reports/`.
- Previews (`previews/p2_*`):
  - `p2_compare_faces_golden_night.png`
  - `p2_night_lighting_compare.png` (current night vs HPS / LED / moon-only / porch, all leads)
  - `p2_compare_hair.png`
  - `p2_compare_jules_vs_theo.png`
  - `p2_gus_clips_and_cloth.png`
  - `p2_movement_graph.png`
  - Renders: `art-work/renders_skinfix_dec11/after_p2/` and `p1_hair/`.

## Known gaps after pass 2
- Mara's bun is smoother but still blocky in silhouette up close; it needs re-authored bun cards or a small mesh bun under the cards.
- Jog foot slide (49 cm/s) is a little worse than old (38). The jog loop's stride vs blend point needs a re-measure, or a jog-specific phase lock.
- Pivot/turn-in-place feet still slide about 50–70 cm/s while rotating; real foot IK (SkeletonModifier3D / two-bone IK) would fix it.
- Jules's hoodie collar is cleaner but still shows a few mm of rim jag in extreme close-ups.
- The clip-through metric is noisy after face deletion, so trust the renders.
- Limbs are still not physics-interpolated (60 Hz).
- llvmpipe performance numbers are relative only.

## Pass 2 status - paused Dec 11 (~1:50 PM PT)
**Done**
- Skin desaturation, hair materials, Theo sculpt, Gus clips, tree OneShot for start/stop/turn, reversal plant, and cloth trim with the ray-visibility test. All of it is in `files/` and in the scratch copy `/workspace/slice-skinfix-merge`.
- Patches regenerated. `run_checks`: ALL CHECKS PASSED (run before the glb v2 swap). Loco numbers are as listed above.
- Movement graph is done: `previews/p2_movement_graph.png`.
- Night-lighting proposal, Codet note (`studio/handoff/codet/skin_mesh_movement_fix_p2_dec11.md`), LICENSES rows and TEAM_BOARD row are written.

**Half-done**
- Cloth glbs v2 (ray-visibility trim, which fixes the see-through neck holes of v1) are in `files/` and the scratch copy; the v1 glbs are in `/tmp/sf2/glb_v1/`.
- Background workers (`/tmp/sf2/worker.sh`, logs `/tmp/sf2/w2_*.log`) were re-rendering `art-work/renders_skinfix_dec11/after_p2/*` with the v2 glbs when I paused. Some files there may still be v1 renders, which show the neck holes.
- The `previews/p2_compare_*.png`, `p2_night_lighting_compare.png` and `p2_gus_clips_and_cloth.png` sheets were built from the v1 renders, so they still show the v1 neck holes and need a rebuild.
- `run_checks` and `loco_test` have not been re-run since the v2 glb swap.

**Resume**
1. Check that `after_p2/` has 28 PNGs with mtimes after 13:40 PT. If not, run `/tmp/sf2/worker.sh <char>` for each missing character.
2. Rebuild the sheets: `python3 art-work/src/skinfix_dec11_p2/sheets_p2.py`, then eye-check the collars.
3. In `/workspace/slice-skinfix-merge`, run `GODOT=/workspace/gamedev/bin/godot bash tests/run_checks.sh`.
4. Optionally re-run the loco test: `OUT=/tmp/sf2/loco_p2.json ... -s tools/skinfix/loco_test.gd`, then `python3 /tmp/sf2/graph_p2.py`.


---

# Pass 3 - Face & Graphics Upgrade Dec 16

Issac [pt75u], Dec 16: "upgrade our main characters face and graphics for the game." Built and tested in the existing scratch copy `/workspace/slice-skinfix-check/` (brought up to the Pass 2 state from `/workspace/slice-skinfix-merge/` first, so "before" = Pass 2 v2 with the ray-visibility cloth trim). `godot_slice/` was not touched. Source scripts: `art-work/src/skinfix_dec16_p3/` (`fix_p3.py` Blender mesh pass, `bake_face_p3.py` face-paint bake, `sheets_p3.py`). The Pass 2 `files/`, `patches/` and `note.md` are kept in `pass2_snapshot/`.

## What changed
| Area | Pass 3 change |
|---|---|
| Eyes (all 4) | New `shaders/hero_eye.gdshader`. Procedural iris drawn in polar UVs (the eye mesh's pole faces forward): radial fibres, a lighter collarette, crypts, a soft pupil edge and a darker limbal ring. The iris takes each lead's own colour, measured from its eye texture (jules brown, mara green, theo dark brown, gus hazel). The sclera is slightly warm and darkens toward the lids, with veins from the texture. The cornea gets a clearcoat, and the iris normal is bent concave. There is a crisp catchlight, so eyes no longer read as flat or dull. |
| Face paint (all 4) | New 1024² textures per lead, `<c>_face_detail.png` (R lips, G blush, B eye-socket shade, A stubble) and `<c>_face_paint.png` (RG wrinkle / lip-line normal, B spots, A crease cavity). They are placed in 3D from each head's landmarks, then sampled by `hero_skin.gdshaderinc` on the Face surface only. Features: lip tone with a soft sheen, cheek / nose / chin blush, under-eye and lid-crease shading, and stubble shadow (Jules light, Theo darker, Gus grey). Mara gets freckles, Theo a few freckles and moles, Gus forehead lines, crow's feet, nasolabial folds and age spots. Pores, T-zone oil and warm SSS from Pass 2 are kept. |
| Brows / lashes | New `shaders/hero_strand.gdshader`: alpha-blended coverage through a contrast curve, slightly darker. Brows read as a clean shape at 3.8 m and as hairs up close. |
| Hair | New `shaders/hero_hair_shell.gdshader` (+ shared `hero_hair.gdshaderinc`) for Mara's solid coiled bun: Kajiya-Kay two-lobe strand highlight along the coil, per-strand value jitter, wrap diffuse. Hair cards and the hair shell keep the Pass 2 StandardMaterial flow path. I tried the strand shader on cards, but it showed the card planes as flakes, so I reverted that part. |
| Cloth | `hero_cloth.gdshader`: the weave now also drives fibre cavities in the albedo and a roughness variation, plus a soft large-scale lint / wear variation, so fabric reads less like plastic. |
| Mara bun | `Mara_HairBun` rebuilt as a smooth coiled bun: spiral strand ridges, 491 → 2242 verts, smooth normals, skin weights copied from the nearest old verts. The stair-stepped bun cards around it were trimmed (797 faces). The magenta hair tie stays. |
| Collars / rims | Taubin smoothing on open garment rims (collars, hoodie rim, cap edge, cuffs), capped at 5 mm (9 mm on neck loops). Hidden rims of trimmed under-layers are skipped. Jules's tee collar improved most (edge wobble 3.0 → 0.5 mm). |
| Cap button | Checked: Jules's cap button sits 2.8 mm off the crown at its nearest point, but its underside is seated, so it was left as is. |

Flag: `-- --old-p3` turns off all Pass 3 material changes and gives the Pass 2 look (the glbs themselves are Pass 3). `--old-skin` still works.

## Apply (Pass 3, on top of Pass 2)
```bash
H=studio/handoff/gamer-grok/skin_mesh_movement_fix/files; G=godot_slice
cp $H/scripts/hero_skin.gd $G/scripts/
cp $H/shaders/hero_skin.gdshaderinc $H/shaders/hero_cloth.gdshader $H/shaders/hero_eye.gdshader $H/shaders/hero_hair.gdshader $H/shaders/hero_hair_shell.gdshader $H/shaders/hero_hair.gdshaderinc $H/shaders/hero_strand.gdshader $G/shaders/
for c in jules mara theo gus; do cp $H/assets/characters/$c/$c.glb $H/assets/characters/$c/${c}_face_detail.png $H/assets/characters/$c/${c}_face_paint.png $G/assets/characters/$c/; done
```
No script other than `hero_skin.gd` changes. `hero_model.gd` and `player.gd` are unchanged from Pass 2. The `patches/` folder is still the Pass 2 set.

## Verification
- **Rig / shapes / clips:** `glb_compare.py` Pass 2 → Pass 3 gives **GLB_COMPARE OK** for all 4. Joints 55 on each, morph targets 38 on each, and mesh nodes, animation names, materials and images unchanged (`data/glb_compare_p3.txt`).
- **Checks:** `tests/run_checks.sh` in `/workspace/slice-skinfix-check`: PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK, SCALE AUDIT 75/0, **ALL CHECKS PASSED**, 0 ERROR lines (`data/run_checks_p3.log`).
- **Renderer:** every render logs `Vulkan 1.4.305 - Forward+ ... llvmpipe`. It is Vulkan Forward+, not an OpenGL fallback, but software-rendered.
- **VRAM** (all 4 leads, 1280x720, llvmpipe): 572.5 → **604.1 MB** (+31.6 MB). The rise comes from the 8 new 1024² face textures, imported uncompressed. Draw calls stay at 118; primitives 95.1k → 96.6k (the bun). To save VRAM, set the face-detail PNGs to VRAM-compressed import (about -75%).
- Triangles: Mara +2.8k (bun); the other three are unchanged.

## Previews (`previews/`)
- `p3_compare_faces_golden_night.png`: Pass 2 vs Pass 3, golden hour and HPS night, dialogue close-up.
- `p3_compare_eyes_brows.png`
- `p3_compare_hair.png`: Mara bun.
- `p3_compare_collars.png`: necklines, golden and night. No see-through holes on any of the 4.
- `p3_cast_lineup_compare.png`, `p3_cast_lineup_golden.png` (full-size lineup still), `p3_gameplay_distance_faces.png` (cast at 3.8 m, fov 58).
- Renders: `art-work/renders_skinfix_dec16/{before_p3,after_p3}/`.
- The Pass 2 sheets (`p2_*`) were left as they were. The new `before_p3` set is rendered from the Pass 2 v2 glbs, so these Pass 3 sheets are the clean Pass 2 reference.

## Still needs work
- **Jules's hoodie collar** still shows the saw-tooth rim in close-ups. Smoothing the loop did not remove the stair-steps, which look like the rim's own faceted geometry. It needs the collar rim re-authored or subdivided.
- **Hair cards** still read as card planes at the hairline and sideburns (Mara's temple, Jules's side hair, Theo's ends). They need re-authored cards or hair meshes.
- **Catchlights** are subtle at dialogue distance. Bump `catch_strength` / lower `catch_size` in `hero_eye.gdshader` if Issac wants a stronger sparkle.
- Iris fibres are soft at dialogue distance. A higher-res painted iris would sharpen them.
- Mara's bun looks good from the side but is still a solid mesh, with no flyaway strands.
- Movement gaps from Pass 2 (jog slide, turn-in-place slide) were out of scope and are unchanged.
- VRAM +31.6 MB as above. Perf numbers are llvmpipe / relative only; test on the 1660 Ti.
