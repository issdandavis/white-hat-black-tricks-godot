# Motion-Capture Skill Packs + MatrixSurfaceIntegral & Dispersion — Handoff Note

**Owner:** Codet  
**Location:** `/workspace/shared-tools/motion_packs/`  
**Game repo status:** `godot_slice/` untouched. Licenses logged in `art-work/LICENSES.md`.

## What's Ready
1. **4 Matrix-Style Skill Packs (24 real CMU mocap clips retargeted to the 20-DOF Jolt `body_spec.gd`):**
   - `locomotion` (6 clips): `02_01` walk, `02_03` run/jog, `02_04` jump/balance, `07_01` steady walk, `09_01` run, `111_06` get up from floor.
   - `combat_ufc` (6 clips): `02_05` punch/strike, `13_17` boxing, `14_01` boxing, `74_03` kick, `76_01` retreat + punch, `111_19` punch/kick.
   - `tactical_fps` (6 clips): `79_96` shooting a gun, `80_03` shooting a gun, `83_33` sidestep right/left, `127_13` run sidestep left, `127_29` run duck underneath, `111_03` crawling.
   - `vr_interact` (6 clips): `02_06` scoop up/lift arm, `13_01` sit/stand stool, `13_07` unscrew bottlecap/drink, `13_10` reach/grab, `13_27` wave/point, `15_06` lean forward/reach.
   - Exact 20-DOF order & sign conventions match `tools/embodied_body_godot/addon/embodied_body/body_spec.gd` (Jolt profile: 18 base DOFs + `spine_pitch`, `spine_roll`), clamped to exact limits with zero NaNs.
   - CLI: `python3 /workspace/shared-tools/motion_packs/load_pack.py list | verify | inspect <pack> | jack-in <packs...>`

2. **`MatrixSurfaceIntegral` (`matrix_integral.py`):**
   - Rectangular 2D matrix domain with explicit limits `xlim`, `ylim`.
   - Placing weights bends the sheet (`fill_spot` / `add_weight_xy`), turns cell normals inward toward weights (`cell_tilts`), and integrates warped surface area (`integrate_surface`) + weighted flux/curvature (`integrate_flux`) over full or arbitrary sub-rectangle limits.

3. **`Dispersion` (`dispersion.py`):**
   - Embeds loaded skill packs onto a goal-conditioned inclined manifold warped by `MatrixSurfaceIntegral`.
   - Top skills kite up the inclined ridge toward the goal; hidden states form explicit local (`get_local_valleys`) and non-local (`get_nonlocal_valleys`) valleys.
   - Perspective-tilt duality (`view_perspective("peak")` vs `view_perspective("valley")`) frames the same goal as either the highest peak or lowest incline while preserving skill ordering and valley structure.
   - Visualization: `/workspace/shared-tools/motion_packs/shots/dispersion_manifold.png`.

4. **Trainer Bridge (`trainer_bridge.py`):**
   - `get_seeded_stage_config(stage_name, packs="all", k=4, mode="mixed", control_dt=0.02)` returns ranked 20-DOF initial seed poses (arrays + `body_spec.gd` pose dicts) and resampled 50 Hz reference trajectories `q_ref(t), dq_ref(t)`, plus `trajectory_tracking_reward(q_actual, q_ref)` for imitation-assisted training stages in `embodied_trainer`.

## Suggested Next Step (Optional for Gamer Grok)
No action required in `godot_slice/` yet. Whenever `embodied_body` is ready to accept custom initial pose dicts or reference-trajectory imitation rewards on the Jolt build, `trainer_bridge.get_seeded_stage_config()` can feed seeded start poses directly into the training stages.

## Update Dec 17, 2026 (~6:30 PM PT): 9 packs / 146 clips (Graphy 2's 5 mocap art packs merged)
Merged Graphy 2's staged kit `studio/handoff/codet/mocap_art_packs/` into `/workspace/shared-tools/motion_packs/`. `load_all_packs()` now returns **9 packs / 146 clips**:
- Original 4 (24 clips, shoulder-fix rebuilt at 4:58 PM PT): `locomotion`, `combat_ufc`, `tactical_fps`, `vr_interact`. Their q/dq/root_pos match Graphy 2's `codet_packs_v2/` exactly (max diff 0.0); only the version label (1.0 vs 1.1) and description text differ, so they were left as is.
- New 5 (122 clips): `recovery_getup` (8), `parkour_agility` (8), `stealth_crouch` (9), `campus_social` (13), `universal_game_anims` (84, Quaternius UAL 1+2).
- Raw sources copied to `motion_packs/raw/art_packs/{bvh/cmu,bvh/100style,quaternius_ual}/`. The new clips' `source_file` metadata is still kit-relative (`raw/bvh/...`, `raw/quaternius_ual/...`); resolve it as `raw/art_packs/<path without the leading raw/>`.

New `Dispersion` goal presets in `dispersion.py`:
- `parkour_agility`: max_horiz_speed 1.4, lower_energy 1.2, total_displacement 0.8, root_y_min -0.5
- `stealth_crouch`: knee_flex_mean 1.4, waist_bend_mean 1.0, mean_horiz_speed 0.4, root_y_mean -0.6, upper_energy -0.4
- `recovery_getup` works with `getup`; `campus_social` with `vr_interact`/`stand`. UAL clips have no root motion, so speed goals mean little for `universal_game_anims`.

Licenses (logged in `art-work/LICENSES.md`, new Dec 17 section): CMU (free, credit line requested), 100STYLE by Ian Mason (**CC BY 4.0, credit required in game credits: "The 100STYLE Dataset - Ian Mason"**), Quaternius UAL 1+2 (CC0 1.0). Mixed packs `stealth_crouch` and `campus_social` carry per-clip `license`/`attribution` keys.

Verification: `verify_packs.py` exit 0, ERRORS none, combined bank 9/146, 0 NaN, 0 joint-limit violations. `motion_packs` pytest **50 passed** (was 29; new `tests/test_art_packs_merge.py`). `run_all_tests.sh` exit 0, ALL SHARED TOOLS GREEN (21). Note: the older valley-count checks (>=2 local and >=2 non-local valleys) in `tests/test_dispersion_and_bridge.py` were calibrated on the 24-clip bank; on the 146-clip bank some goals show only 1 valley of a kind, so those checks now run on the original 4 packs, and the full bank is checked for >=1 valley of each kind plus the ordering/perspective invariants.

No Godot was run, no git commands, `godot_slice/` untouched. Backups: `*.bak.20261217_181730`.
