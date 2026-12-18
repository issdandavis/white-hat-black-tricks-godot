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
