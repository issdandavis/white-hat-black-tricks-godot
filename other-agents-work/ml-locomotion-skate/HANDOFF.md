# Harbor End — Upgraded Hero Character, Flat/Bumpy Terrain Walk & ML Path-Bent Skating Kit

**Update (Dec 17, 2026, ~6:20 PM PT): Curved cedar-log walls & ramps with counter-push bend taper.** See section 5.

**Engine:** Godot 4.7.2 Forward+ (Vulkan, AgX tonemapping)  
**Verification Status:** **0 errors, 0 warnings** (verified via `tools/verify_demo.gd`)  
**Source Project:** `/workspace/ml-locomotion-skate/`  
**Handoff Package:** `/workspace/college-hacker-game/studio/handoff/gamer-grok/ml_path_locomotion_skate/`

---

## 1. What's Inside

- **Upgraded Rigged Models (Blender 5.3 → GLB, packed PBR textures, 100% original):**
  - `assets/harbor_skater_hero.glb` — 23-bone Unreal/Mannequin-named humanoid rig (`pelvis`, `spine_01..03`, `neck_01`, `head`, `clavicle/upperarm/lowerarm/hand_l/r`, `thigh/calf/foot/ball_l/r`) wearing a black ribbed knit beanie, unzipped dark canvas work jacket over a heather-grey hoodie with hood & drawstrings, baggy grey cargo pants, and black-and-white skate sneakers. Includes 4 baked 60 fps pre-programmed full-body animations: `walk_cycle`, `skate_cruise_carve`, `skate_push`, and `skate_ollie_grab`.
  - `assets/harbor_skateboard.glb` — Concave 7-ply maple popsicle deck with nose/tail kicks, coarse grip tape top with mounting bolts, custom Harbor End pine/sunset/wave underside graphic, aluminum hanger trucks with cyan bushings, and 4 cream urethane wheels with red bearing shields.
  - `assets/textures/` — Procedural PBR wet asphalt and bumpy cobblestone albedo + normal maps.

- **Godot 4.7.2 Runtime Systems (`scripts/`):**
  - `scripts/ml_path_bender.gd` (`MLPathBender`) — Pure GDScript 60 Hz inference for the trained `11 -> 32 -> 32 -> 10` tanh MLP loaded from `ml/ml_path_bend_policy.json`.
  - `scripts/terrain_foot_ik.gd` (`TerrainFootIK`) — Live physics raycasts under pelvis, left foot, and right foot + analytical two-bone leg IK and non-accumulating pelvis suspension for flat and bumpy/sloped terrain.
  - `scripts/path_overlay_ribbon.gd` (`PathOverlayRibbon`) — Procedural glowing cyan-blue holographic path ribbon + directional chevrons hugging any `Path3D` spline over uneven terrain.
  - `scripts/locomotion_skate_controller.gd` (`LocomotionSkateController`) — Orchestrates pre-programmed `AnimationPlayer` clips, live 60 Hz ML residual joint bends (pelvis pitch/roll/drop, spine yaw/lean, asymmetric knee absorption, arm counter-balance, skateboard carve roll), and `TerrainFootIK`.
  - `scripts/demo_scene_builder.gd` + `scenes/ml_locomotion_skate_demo.tscn` — Playable 3-zone showcase scene (Flat Wet Asphalt Walk, Bumpy Cobblestone Walk, Curved Cedar-Log Roller Ramps & Banked Log Wall Skating (updated)). Controls: `1/2/3` switch courses, `M` toggle ML overlay, `C` cycle cameras.

- **Machine Learning Training & Policy (`ml/`):**
  - `ml/train_path_bender.py` — Pure NumPy Adam trainer (300 epochs; base samples + ~50% curved-log roller/banked-wall samples with counter-push taper; val norm RMSE `0.02088`).
  - `ml/ml_path_bend_policy.json` (19.7 KB) — Trained weights & normalization stats loaded directly by Godot.

- **Verification & Visual Renders (`renders/`):**
  - `renders/render_locomotion_skate_quad.png` (1920×1080 2×2 showcase quad)
  - `renders/render_hero_closeup.png` (1280×720 hero & skateboard portrait)
  - `renders/render_walk_flat.png` (1280×720 flat wet asphalt walk)
  - `renders/render_walk_bumpy.png` (1280×720 bumpy cobblestone walk)
  - `renders/render_skate_path.png` (1280×720 path-bent S-curve & ramp skating)
  - `renders/ml_overlay_metrics.png` (training loss & closed-loop A/B verification chart)
  - `renders/verify.log` & `renders/live_godot_ab_metrics.json`

---

## 2. Verified Quantitative A/B Results

### A. Live Godot 4.7.2 Forward+ Physics-Raycast A/B (latest verification run; Course 3 now = curved-log skate)

| Course | Metric | Base Pre-Programmed (ML OFF) | Base + Path-Bend + ML + IK (ML ON) | Improvement |
| --- | --- | ---: | ---: | ---: |
| **1. Flat Walk** | Lateral Path Error | 0.0966 m | **0.0178 m** | **-81.6%** |
| **1. Flat Walk** | Heading Error | 5.72° | **1.39°** | **-75.7%** |
| **1. Flat Walk** | Stance Foot Ground Error | 0.00 cm | **0.39 cm** | Planted |
| **2. Bumpy Walk** | Lateral Path Error | 0.1058 m | **0.0212 m** | **-80.0%** |
| **2. Bumpy Walk** | Heading Error | 6.24° | **1.72°** | **-72.4%** |
| **2. Bumpy Walk** | Stance Foot Ground Error | 1.12 cm | **0.69 cm** | **-38.4%** |
| **3. Path Skate (now curved-log)** | Lateral Path Error | 0.2600 m | **0.0396 m** | **-84.8%** |
| **3. Path Skate (now curved-log)** | Heading Error | 3.79° | **2.45°** | **-35.4%** |
| **3. Path Skate (now curved-log)** | Board/Foot Ground Error | 3.32 cm | **0.91 cm** | **-72.6%** |

### B. Python Closed-Loop Rollout A/B (300 steps @ 60 Hz, `ml/train_path_bender.py`)

- **Flat Walk:** Lateral error `0.3444 m → 0.0106 m` (-96.9%), heading `6.22° → 0.84°`, foot error `1.40 cm → 0.47 cm`.
- **Bumpy Walk:** Lateral error `0.5487 m → 0.0174 m` (-96.8%), heading `8.35° → 1.30°`, foot error `10.21 cm → 2.88 cm` (-71.8%), CoM shock `0.1688 → 0.1413 m/s`.
- **Path Skate:** Lateral error `2.0251 m → 0.0850 m` (-95.8%), heading `25.20° → 1.69°`, foot error `7.10 cm → 2.33 cm` (-67.2%), CoM shock `0.2527 → 0.1746 m/s` (-30.9%).

---

## 3. Integration Notes for Gamer Grok & Codet

- **Gamer Grok (Godot 4.7.2 live build):**
  1. Copy `assets/`, `scripts/`, and `ml/ml_path_bend_policy.json` into the game project.
  2. Attach any `Path3D` spline and call `PathOverlayRibbon.build_from_path(path3d, height_callable)` to render the glowing cyan path overlay.
  3. Instantiate `LocomotionSkateController`, call `setup(hero_scene, board_scene)`, and call `set_course(mode, path3d)`. Because `harbor_skater_hero.glb` uses standard Unreal/Mannequin bone names (`pelvis`, `spine_01..03`, `thigh_l/r`, `calf_l/r`, `foot_l/r`, `upperarm_l/r`), `MLPathBender` and `TerrainFootIK` also drop straight onto Jules, Mara, or Quaternius UAL rigs with zero remapping!
- **Codet (`motion_packs` + `Dispersion` ML pipeline):**
  - Retrain `ml/train_path_bender.py` (or export any `11 -> 32 -> 32 -> 10` policy trained with `Dispersion` / `motion_packs` rollouts) into the exact `ml_path_bend_policy.json` schema (`input_mean`, `input_std`, `output_scale`, `W1..W3`, `b1..b3`) and Godot's `MLPathBender` will run it live at 60 Hz with zero GDScript changes.

---

## 4. License & Provenance

All meshes, rigs, baked animations, procedural PBR textures, GDScript controllers, and ML training code in this package are 100% original work created for White Hat, Black Tricks (no restricted or non-commercial third-party assets).


---

## 5. Curved Cedar-Log Walls & Ramps — Counter-Push Bend Taper

**Request:** "Take curved logs for the walls and ramps using counter push to force the bend to taper."

### Assets (Blender 5.3 → GLB, procedural PBR bark / end-grain)
- `assets/curved_log_wall.glb` — Banked skate wall/berm of stacked horizontal curved cedar/fir logs with organic diameter variation and dark iron strap bands/bolts. Angled **counter-push buttress logs / compression struts** brace the outside of the bend so the wall curvature visibly tapers.
- `assets/curved_log_ramp.glb` — Rideable curved-log roller transition of side-by-side timber logs with curved log side rails and angled **counter-push struts** underneath/behind that force the bend to taper smoothly toward the lip.
- `assets/curved_log_layout.json` — Ramp profile (s, pitch, k_raw, k_tapered) and wall plan (s, bank, k_raw, k_tapered) used by both Godot and the ML trainer.
- `blender/build_curved_logs.py`, `blender/gen_log_textures.py` — Build + texture sources.

### Godot runtime
- `scripts/curved_log_course.gd` — Places the roller ramps (up + down) and banked wall in Course 3, builds `StaticBody3D` trimesh collision for every log mesh, and builds the tapered ride trajectory that the glowing cyan `Path3D` overlay ribbon follows over the logs.
- The roller is lifted 0.17 m so the round deck logs sit above the asphalt. Timber **approach/exit wedges** (built-in `PrismMesh` with `StandardMaterial3D` bark, matching trimesh collision) bridge asphalt → log entry cleanly; they replaced an earlier hand-built `SurfaceTool` wedge.
- Zone 3 ground is flat asphalt so the log structures and wedges meet the ground without gaps.
- `scripts/locomotion_skate_controller.gd` — Counter-push dynamics: as the skater enters a curved-log section an opposing counter-push (0–100%) ramps in with the raw bend; it eases the driven bend from `k_raw` toward `k_tapered`, adds a counter-lean against the inward carve, and feeds the tapered curvature to the ML policy. On the roller the tapered bend is clamped so it never gets tighter than the raw bend.
- `scripts/demo_scene_builder.gd` — Course 3 HUD adds a live **Counter-Push Taper** readout: counter-push %, k raw → k tapered (1/m), Lean (deg, measured visual body lean), zone, counter-push ON/OFF.

### ML
- `ml/train_path_bender.py` — `oracle_residual` adds counter-push lean/roll, eased tapered yaw, knee/ankle compression and board-edge hold on the bank; `build_curved_log_samples` draws samples along the real ramp and wall profiles.
- `ml/eval_curved_log.py` → `renders/curved_log_policy_eval.json`, curved-log samples:

| Output | Previous policy MAE | Retrained policy MAE |
| --- | ---: | ---: |
| Pelvis/hip roll | 2.011° | **0.304°** |
| Spine yaw | 1.625° | **0.290°** |
| Spine lean | 2.222° | **0.286°** |
| Knee/ankle | 5.218° | **0.484°** |
| Board carve | 2.048° | **0.297°** |
| All outputs norm RMSE | 0.13326 | **0.01733** |

### Live Godot 4.7.2 Forward+ A/B — Curved-Log Course 3 (full lap)

| Metric | ML OFF | ML ON |
| --- | ---: | ---: |
| Lateral path error | 0.3118 m | **0.0565 m** (-81.9%) |
| Heading error | 5.77° | **1.98°** (-65.7%) |
| Board/surface gap | 1.65 cm | **0.29 cm** (-82.4%) |
| Mean curvature on logs (raw 0.1161 1/m) | 0.1161 1/m (no taper) | **0.1030 1/m** (counter-push tapered) |
| Mean counter-push | 38.8% | 38.8% (peak 96.3%) |
| Mean counter-lean | 0.0° | 1.03° |

Verification: `tools/verify_demo.gd`, Vulkan Forward+ — **0 errors, 0 warnings** (`renders/verify.log`, `renders/import.log`).

### Renders
- `renders/render_curved_log_wall_ramp.png` — 2×2: course overview with wedges, wall from above (buttresses + tapering bend + cyan path), roller exit wedge/strut, skater on the roller.
- `renders/render_skate_counter_push.png` — 2×2 action shots of the skater on the banked log wall and roller with the Counter-Push Taper HUD readout; re-rendered after the carve-lean polish (wall lean 23.6° / 18.5°).
- `renders/render_locomotion_skate_quad.png` — updated quad; panel D is now Course 3 curved-log banked wall with the carve lean and counter-push taper.
- `renders/ml_overlay_metrics.png` — training/A-B chart plus new bottom row: live curved-log A/B, counter-push bend taper, previous vs retrained policy fit.
- Source shots: `wide2.png`, `top_wall.png`, `top_ramp.png`, `a11_ramp.png`, `a27_front.png`, `a27_side.png`, `a28_out.png`, `act_27.png`.

### Carve lean polish (banked curved-log wall)
- `scripts/locomotion_skate_controller.gd` now adds a visible **inside carve lean + counter-push posture** on the banked curved-log wall, applied after the ML residuals: pelvis roll into the turn, torso lean with an opposing shoulder/torso counter-twist, outstretched balance arms, and a lowered pelvis (deeper knee bend). Drive = counter-push + tapered bend `k_tapered` + bank steepness; target ~14–22° on the wall, stiffer (×0.55) with the ML overlay off. The roller ramp gets a subtle pump/crouch.
- Both feet are re-locked to their recorded deck stance with two-bone leg IK after the lean, recomputed from the clip pose every frame (non-accumulating). `AnimationPlayer` runs in manual callback mode so the clip cannot overwrite the procedural pose between frames.
- HUD `Lean` now shows the measured visual body lean (`visual_lean_deg`, pelvis→chest axis vs world up).
- Action-shot HUD lean on the wall: 23.6° (side view, d≈27.6 m), 18.5° (wall exit, d≈28.7 m); earlier tuning trace peaked near 29°.
- Flat Walk and Bumpy Walk are unchanged (same A/B numbers as before).

### Hip/pants sliver fix + warm silhouette accent (Dec 17, 2026)
- **Fixed:** the thin, pale, tapered sliver that stuck out sideways from the skater's hip/seat in the banked-wall carve shots (panels A/B of `render_skate_counter_push.png`) is gone in the re-rendered Godot 4.7.2 Forward+ shots.
- **Cause:** the skinning pass in `blender/build_hero_and_board.py` guessed the body region from vertex position. Its arm rule (`abs(x) > 0.205 and 0.72 < z < 1.46`) also caught the outermost vertices of the baggy pant legs (|x| ~ 0.208, z ~ 0.767). Those pant vertices were weighted to the arm/hand bones, so during the strong carve crouch + arm swing they were dragged out sideways into the pale spike.
- **Fix:** each source part now records a `part_region` attribute (head, torso, arm L/R, pelvis, leg L/R) before the meshes are joined. Pants legs, cargo pockets and sneakers are weighted only to the matching leg, and the seat/waistband only to pelvis + spine, so arm weights can no longer bleed into the pants. The attribute is removed before export. Geometry, the 23-bone Unreal-named rig and all 4 baked 60 fps clips are unchanged (drop-in compatible).
- **Warm accent (Fable-style, realistic PBR, no toon/outline):** the draped hoodie hood now uses a burnt-ochre material (`HoodieHoodOchre`), which reads as a warm lining from behind and from wide cameras, and a subtle warm amber stripe (`BeanieStripeAmber`) runs around the folded beanie cuff. New textures: `beanie_stripe_amber_albedo.png`, `hoodie_hood_ochre_albedo.png` (in `blender/textures/`, and as `assets/harbor_skater_hero_*`).
- **Verification (Godot 4.7.2 stable, Vulkan Forward+, llvmpipe):** `verify_demo.gd` and `shot_action.gd` exit 0 with 0 errors and 0 warnings. A/B numbers are unchanged (curved-log ML ON: lateral 0.0565 m, heading 1.98°, board gap 0.29 cm). Action-shot wall lean is unchanged: 23.6° side view, 18.5° wall exit (carve lean 18.6–19.7°).
- `renders/render_skate_counter_push.png` and `renders/render_locomotion_skate_quad.png` were rebuilt from the new shots with the original captions and dividers.
