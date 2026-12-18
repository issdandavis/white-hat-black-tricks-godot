# Cafe Row / Harbor End Skatepark — Status (Dec 17, 2026)

"A Day at the Skatepark" vertical slice is integrated in godot_slice/ with all studio handoffs wired and verified:

## Integrated Systems
1. **Harbor End Coastal Environment & Lighting (Graphy 2):**
   - Weathered concrete, asphalt, cedar, and steel PBR materials applied to the park slab, bowl, ramps, and coping while preserving all tested collision/physics contracts (rails_local, lips_local, HALF_X=24, Z_N=-20, Z_S=18.5, SPAWN=(0, 0.1, 15.5)).
   - Harbor End Welcome Sign & Community Flyer Kiosk (with dusk canopy lantern), 3 cedar benches, resting skateboard, 6 mixed-temperature coastal streetlamps (warm amber-sodium + warm-white), timber seawall, 60 GPU-instanced PNW foliage assets (MultiMeshInstance3D), animated Strait of Juan de Fuca water (coastal_water.gdshader), Wooded Headland, and snow-capped Olympic Mountain ridge.
   - SkateparkTimeController (AgX tonemapping, Forward+ SSIL/SSR, warm pale-gold moon) wired to set_day_phase('morning' | 'golden' | 'dusk') and L key alongside the 6 perimeter floodlight towers.
   - Refreshed banked-wall carve-lean helper (carve_lean_pose.gd, terrain_foot_ik.gd, manual AnimationPlayer callback mode).
2. **ML Skate Policy, Blend Bridge & 8-Skater NPC Cast (Codet):**
   - ml_path_bend_policy_skatepark.json loaded as default in MLPathBender with live A/B switching (set_ml_policy('skatepark' | 'baseline')).
   - 10-state / 32-transition SkateparkBlendBridge (20 DOFs) driven in _physics_process.
   - 8-skater deterministic SkateparkNpcDirector + SkateparkNpcCast (seed 7) synced to day phase (morning -> golden_hour -> dusk) and player.park_event (trick landings, combo milestones, bails), with harbor_skater_hero.glb on Marisol and HUD reaction barks.
3. **31-Clip Skatepark Audio Pack (MELON DIABLO):**
   - All 31 Ogg Vorbis streams in assets/audio/skatepark/ wired via headless-safe SkateparkAudio (scripts/skatepark/skatepark_audio.gd): speed-scaled concrete/wood wheel roll loops, metal/stone grind loops, push/pop/land/bail/grind-lock one-shots, 6 combo chimes, equal-power morning/golden/dusk coastal ambience crossfade, and 32-bar music loop (M key to mute/unmute).

## Known Notes
- harbor_skater_hero.glb has a minor pale hip-seam sliver under extreme banked-wall carve lean (Graphy 2 weight-paint note).
- Audio pack awaits Issac's live ear check (verified offline via LUFS/true-peak/seam QA and Godot stream loading).

## Clean-Room HUSKY-Inspired Skateboard Physics & Articulated Truck Rig (Dec 17, 2026)

Implemented 100% clean-room original GDScript in `scripts/skatepark/husky_skate_physics.gd` (`HuskySkatePhysics`) and `scripts/skatepark/husky_skate_rig.gd` (`HuskySkateRig`), wired into `scripts/player.gd`, `scripts/person.gd`, `scripts/hero_model.gd`, `scripts/skatepark/skatepark.gd`, and `scripts/main.gd`.

### Physics & Presets
- **Lean-to-turn steering:** `psi_dot = (v_eff / L) * tan(lambda) * sin(deck_lean)` with wheelbase `L = 0.56 m`, truck kingpin rake `lambda = 30 deg` (`tan(lambda) = 0.57735`), and low-speed floor `v_floor = 2.2 m/s` so carving stays responsive at low speed and matches `CarveLeanPose`.
- **Spring-damper deck tilt:** Damped harmonic oscillator (`I = 0.01 kg*m^2`, 4 fixed sub-steps/tick) clamped to `+-11.5 deg` (`+-0.2007 rad`).
  - **Stiff preset (default):** `Kp = 34.835`, `Kd = 0.540` — tighter turn resistance, snappier return, cyan bushings.
  - **Soft preset:** `Kp = 14.677`, `Kd = 0.402` — deeper carve lean (up to `+-11.5 deg`), looser turn response, livelier post-bump settle wobble, amber bushings.
  - **Controls & API:** Press `U` (`truck_preset` action) to toggle Stiff/Soft with toast + HUD readout (`TRUCKS: STIFF|SOFT [U]`); script API `player.set_truck_preset("stiff" | "soft")`, `player.toggle_truck_preset()`, `player.get_truck_preset()`.
- **Smooth pose transitions & bump balance recovery:** Cubic Bézier easing + `Quaternion.slerp` transitions across `mount`, `push`, `ride`, `dismount`, and `recover` phases; feet stay aligned over `FrontTruckPivot` (`z = +0.26`) and `RearTruckPivot` (`z = -0.26`) while steering. Moderate wall brushes / hard landings trigger a damped settle wobble and counter-balance recovery (`bump_recover` event) before severe impacts (`>= 6.0`) escalate to a full bail.

### Articulated Rig Hierarchy & Graphy 2 Drop-In Contract
Graphy 2's articulated PBR preset GLBs (`harbor_board_stiff.glb`, `harbor_board_soft.glb`), UI icons, and `ArticulatedBoardRig` helper landed in `studio/handoff/gamer-grok/husky_skate_meshes/` and are imported into `assets/skatepark/husky_skate/` and wired live into `HuskySkateRig` (automatically swapping stiff 95A vs. soft 82A visuals on `U` toggle, with procedural fallback preserved).

**Node hierarchy (Board local frame: `+Z` forward, `+X` left, `+Y` up):**
```
Board (Node3D)                        # aligned to surface normal
├── DeckPivot (Node3D)                # pos (0, 0.085, 0), rotation.z = -deck_lean
│   ├── DeckVisual (Node3D)           # auto-loads deck.glb / deck.gltf / deck.tscn
│   ├── FrontBushing (MeshInstance3D) # pos (0, -0.018, +0.28), color-coded by preset
│   └── RearBushing (MeshInstance3D)  # pos (0, -0.018, -0.28)
├── FrontTruckPivot (Node3D)          # pos (0, 0.055, +0.28), rotation.y = +truck_yaw (+sigma)
│   ├── FrontTruckVisual (Node3D)     # auto-loads truck_front.glb or truck.glb
│   ├── WheelFL (Node3D)              # pos (+0.09, -0.015, 0), rotation.x = wheel_spin
│   └── WheelFR (Node3D)              # pos (-0.09, -0.015, 0), rotation.x = wheel_spin
└── RearTruckPivot (Node3D)           # pos (0, 0.055, -0.28), rotation.y = -truck_yaw (-sigma)
    ├── RearTruckVisual (Node3D)      # auto-loads truck_rear.glb or truck.glb
    ├── WheelRL (Node3D)              # pos (+0.09, -0.015, 0), rotation.x = wheel_spin
    └── WheelRR (Node3D)              # pos (-0.09, -0.015, 0), rotation.x = wheel_spin
```
- **Drop-in path:** `res://assets/skatepark/husky_skate/` (`deck.glb`, `truck_front.glb` / `truck_rear.glb` / `truck.glb`, `wheel.glb`). All meshes should author in meters with `+Z` forward, `+Y` up, centered on their respective pivot origin; wheel radius `0.035 m`, wheelbase `0.56 m`.
- **Truck coupling:** `tan(sigma) = tan(30 deg) * sin(deck_lean)` (front `+sigma`, rear `-sigma`); wheel spin `v / 0.035` rad/s around local `+X`.

### Verification (Dec 17, 2026)
- `tools/husky_skate_check.gd`: **PASS 31/31** (2x deterministic, 0 script errors)
- `tools/skatepark_check.gd`: **PASS 60/60** (`SKATEPARK_HASH 87c1bb9840aa48c62d8bf1af076407d8`, 0 script errors)
- `tools/loop_check.gd -- --loop`: **PASS 71/71** (`LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe`, 0 script errors)
- Visual proof stills: `renders/skatepark/husky_carve_proof.png`, `renders/skatepark/husky_trucks_closeup.png`

---

## Polish Pass 2, Fixed Hero Rig, Audio v2 & Rescore (Dec 17, 2026)

### Integrated Handoffs
1. **Graphy 2 Pass 2 (`day_at_the_skatepark_env/`):**
   - **Bowl cutaway fix:** Split `CoastalAsphaltApron` in `skatepark_coastal_env.gd` into 4 outer strips outside `[-24..24, -20..18.5]` so nothing slices across `BOWL_CUTOUT_BOUNDS = Rect2(-17, -13, 14, 10)`.
   - **PBR skate surfaces:** Applied weathered Baltic-birch `plywood_ramp_*` PBR to all `prism()` ramps and `concrete_scuffed_*` PBR + clearcoat `0.65` coastal teal rim tile to `_bowl()`.
   - **Living-town edge & dusk warmth:** Added `harbor_skate_shack.glb` (with 2700K emissive `ShackWindowGlass` + porch/window spill lights, offset cleanly west of the cedar roller ramp at `(-26.6, 0.0, 10.2)`), `bike_rack_coastal.glb`, `cedar_trash_bin.glb`, 3-span 25-bulb overhead 2700K festoon string lights, deeper 2650K amber-sodium dusk streetlamps, upgraded layered-bough `douglas_fir.glb` & `blossom_alder.glb`, and craggy faceted Olympic Mountain ridge with 26 distant `HarborShoreLight_*` beacons.
   - **4 PBR 23-bone crowd NPCs:** Wired `npc_skater_flannel.glb`, `npc_skater_hoodie.glb`, `npc_spectator_rainjacket.glb`, and `npc_spectator_beanie.glb` + `harbor_skater_hero.glb` into `skatepark_npc_cast.gd` (`8/8` articulated 23-bone rigs with staggered `Idle_Hangout` loops, `0` capsule fallbacks).
2. **Graphy 2 Pass 1 (`ml_path_locomotion_skate/`):**
   - Swapped in fixed `assets/skatepark/harbor_skater_hero.glb` (hip/pants seam sliver 100% gone + burnt-ochre hood & amber beanie stripe).
3. **MELON DIABLO v2 (`skatepark_audio/` + `PLAYTEST_AUDIT_v2.md`):**
   - Replaced `skate_grind_metal_loop.ogg` (seamless 3.00s) and `skate_ollie_pop_03.ogg` (full 0.44s tail).
   - Fixed all 6 wiring bugs: `surface = "wood"` meta on cedar GLB colliders + live `on_wood` routing; `push` event emitted in `player.gd`; pre-clear `combo` count passed on `bail` so `skate_combo_drop` plays; `_park_land_score()` runs before `land` event and combo chimes only fire at `combo >= 2` with `+1 dB/step` lift; 2.5s equal-power ambience crossfade; `Music`/`Ambience`/`SFX` bus routing + `-4 dB` bail ducking + smoothed roll/grind envelopes + `±4%` pitch variation.
4. **HUSKY Rig Audit (`husky_skate_rig.gd` vs `husky_skate_meshes/HANDOFF.md`):**
   - Verified all 4 points: `MeshRoot.rotation.y = PI` (`-Z` -> `+Z`), pivots driven via `ArticulatedBoardRig.set_roll_rad(-deck_lean)` + `set_wheel_spin(wheel_spin)` preserving 30° kingpin tilt & level axles, left-carve sign verified, and `husky_skate_check.gd` passes `31/31`.

### Verification & Scorecard (Dec 17, 2026)
- `tools/husky_skate_check.gd`: **PASS 31/31** (0 errors)
- `tools/skatepark_check.gd`: **PASS 60/60** (`SKATEPARK_HASH 87c1bb9840aa48c62d8bf1af076407d8`, 0 errors)
- `tools/skatepark_playtest.gd`: **EXIT 0** (`8/8` articulated NPCs, `0` capsule fallbacks, all 6 audio v2 checks verified)
- `tools/loop_check.gd -- --loop`: **PASS 71/71** (`LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe`, 0 errors)
- **Peyton 6-Pillar Scorecard:** **29.2 / 37.5** (up from `23.0 / 37.5`, **demo-ready bar ≥ 28.0 & no pillar < 3.0 MET** — see `docs/playtest/SKATEPARK_PLAYTEST_REPORT_DEC17.md`).
- **Fresh Vulkan Forward+ Stills:** `renders/skatepark/day_01_morning.png`, `day_02_golden_hour.png`, `day_03_dusk_lights.png`.

## Moldable Trick Animation System & 23-Bone Hero Rig Integration (Dec 17, 2026)

Wired the live 23-bone `harbor_skater_hero.glb` skeleton onto the skatepark player rig with Codet's v2 ML/NPC drops and a data-driven, runtime-moldable trick animation system:

1. **Data-Driven Moldable Tricks (`scripts/skatepark/moldable_trick_anim.gd` + `data/skatepark/trick_molds.json`):**
   - Phase-based procedural/layered trick curves (`windup → pop → apex → tweak → catch → land`) for `ollie`, `kickflip`, `heelflip`, `indy_grab`, `manual`, `grind_5050`, `lip_stall`, and `revert`, reloadable at runtime via `player.reload_trick_molds()`.
   - Live molding parameters: `tweak` (`-1.0..+1.0`), `pop_scale` (`0.5..1.6`), `tempo` (`0.6..1.6`) + dynamic airtime stretch (`apex_hold`), `style_lean` (`-1.0..+1.0`) + mid-air steer body English + landing shock, and independent `bone_masks` (`legs`, `torso`, `arms`, `head`) supporting upper-body overlays (e.g., `indy_grab` over `ollie`/`kickflip` legs).
   - 4 built-in presets (`clean`, `steezy`, `boned`, `tech`) cyclable live with `Y` (`trick_mold_preset`) or `player.set_trick_mold_preset()` / `player.set_trick_mold_param()`, displayed in HUD as `STYLE: CLEAN|STEEZY|BONED|TECH [Y]`.
2. **Live 23-Bone Hero Rig & Codet v2 ML/NPC Drops:**
   - `player.gd` swaps `harbor_skater_hero.glb` onto `HeroSkaterPivot` when riding in `park_mode` (keeping `PersonModel` intact off-board/in town for zero regressions) and drives its 23-bone `Skeleton3D` via Codet v2 `SkateparkBlendBridge.apply_to_skeleton_with_additive_lean()` + `ml_path_bend_policy_skatepark.json` + `MoldableTrickAnim`.
   - Wired Codet v2 `SkateparkNpcDirector.tick_ambient()` peer banter and `session_reputation()` into `skatepark_npc_cast.gd`.
3. **Verification (0 Script Errors):**
   - `tools/moldable_tricks_check.gd`: **PASS 36/36** (2× deterministic, `MOLDABLE_TRICKS_HASH=7576e605dc7aa01e793f055a769d026e`)
   - `tools/husky_skate_check.gd`: **PASS 31/31**
   - `tools/skatepark_check.gd`: **PASS 60/60** (`SKATEPARK_HASH 87c1bb9840aa48c62d8bf1af076407d8`)
   - `tools/loop_check.gd -- --loop`: **PASS 71/71** (`LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe`)
   - **Visual Proof:** `renders/skatepark/moldable_tricks_proof.png`
