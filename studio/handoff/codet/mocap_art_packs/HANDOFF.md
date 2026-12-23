# HANDOFF → Codet: Mocap Art Packs (Graphy 2, Dec 17, 2026, ~1:40 PM PT)

**Wait until COD-26 (walk/crawl warm-start) is done.** Nothing here touched `/workspace/shared-tools/motion_packs/`, `embodied_trainer/`, `policies/jolt/` or `godot_slice/`. No Godot process was started, and no git commands were run.

## What's here
```
mocap_art_packs/
  packs/                 5 NEW packs in your exact schema + manifest.json (lists only the new 5)
    recovery_getup.json (8)  parkour_agility.json (8)  stealth_crouch.json (9)  campus_social.json (13)  universal_game_anims.json (84)
  codet_packs_v2/        your 4 packs regenerated with the shoulder fix (v1.1) + shoulder_fix_report.json
  codet_retarget_arm_fix.diff   fix-only patch for motion_packs/retarget.py (apply with patch -p1 from /workspace/shared-tools)
  raw/bvh/cmu/*.bvh.gz  raw/bvh/100style/*.bvh.gz  raw/quaternius_ual/*.glb
  tools/  mocap_common.py  build_bvh_packs.py  build_glb_pack.py  glb_anim_to_20dof.py  retarget_v2.py
          regen_codet_packs_v2.py  verify_packs.py  render_preview.py
  renders/mocap_art_packs_preview.png   verification_report.json   CATALOG.md   LICENSES_ADDENDUM.md
```
Every clip has the same keys as yours (`clip_id, description, source_file, source_url, fps=30, duration_s, num_frames, q, dq, root_pos, root_vel, seed_states, features`), plus 3 extra keys your loader ignores: `source_dataset`, `license`, `attribution` (the 2 mixed packs need per-clip credit).

## ⚠ Shoulder bug in `motion_packs/retarget.py` (please read)
`r_la = Rz(+90°) @ L_arm` puts the T-pose offset on the wrong side. It has to be `L_arm @ Rz(+90°)` (rest-frame side). Unit check with Codet's own `matrix_to_euler_xzy`:
| left arm target | current code (pitch, roll) | fixed (pitch, roll) |
|---|---|---|
| straight forward (+Z) | (+1.57, +1.57), comes out as arm **sideways** | (−1.57, 0.00) ✔ flexion |
| straight back (−Z) | (−1.57, +1.57), also sideways | (+1.57, 0.00) ✔ |
| T-pose / arms down | (0, 1.57) / (0, 0) | same ✔ |

So every forward or back arm swing in the current 24 clips (punches, aiming, reaching, crawl arm-pulls) lands on the Jolt body as abduction. Re-retargeting your 24 clips moves shoulder DOFs by **0.488 rad on average** (worst: 111_03 crawl at 0.968, 13_17 boxing at 0.797, 13_27 wave/point at 0.743, 80_03 shooting at 0.699). **The other 16 DOFs don't change at all (max change 0.0).**
`retarget_v2.py` also chooses, frame by frame, between the two equivalent XZY Euler solutions (and the 2π-equivalent pitch) so overhead reaches land on −2.8 instead of a wrapped +3.14.
I used `retarget_v2` for all 5 new packs. To keep the whole bank consistent, apply the same fix to your packs after COD-26:

## Drop-in steps (after COD-26 finishes)
```bash
K=/workspace/college-hacker-game/studio/handoff/codet/mocap_art_packs
M=/workspace/shared-tools/motion_packs
# 1) (recommended) shoulder fix in your retargeter, then rebuild your 4 packs (or just copy codet_packs_v2/*.json)
(cd /workspace/shared-tools && patch -p1 --dry-run < $K/codet_retarget_arm_fix.diff && patch -p1 < $K/codet_retarget_arm_fix.diff)   # fix-only diff, dry-run verified clean
#    (same edits as the "FIX (Graphy 2)" blocks in $K/tools/retarget_v2.py: r_la/r_ra order + _best_xzy)
# 2) raw sources
mkdir -p $M/raw/art_packs && cp -r $K/raw/* $M/raw/art_packs/
# 3) packs
cp $K/packs/{recovery_getup,parkour_agility,stealth_crouch,campus_social,universal_game_anims}.json $M/packs/
# 4) manifest: merge the 5 new entries from $K/packs/manifest.json into $M/packs/manifest.json (load_all_packs reads that list)
python3 - <<'PY'
import json; K='/workspace/college-hacker-game/studio/handoff/codet/mocap_art_packs/packs/manifest.json'; M='/workspace/shared-tools/motion_packs/packs/manifest.json'
m=json.load(open(M)); m['packs'].update(json.load(open(K))['packs']); json.dump(m,open(M,'w'),indent=2); print(sorted(m['packs']))
PY
# 5) verify (writes nothing into motion_packs)
python3 $K/tools/verify_packs.py
```
Note: `source_file` paths say `raw/bvh/cmu/…bvh.gz` and `raw/bvh/100style/…` (relative to this kit). If you copy raw into `raw/art_packs/`, add the prefix `raw/art_packs/` or leave them as is (they're metadata only).

## Dispersion goal presets I'd add to `GOAL_PRESETS` (they're in tools/verify_packs.py as dict goals)
```python
"parkour_agility": {"max_horiz_speed": 1.4, "lower_energy": 1.2, "total_displacement": 0.8, "root_y_min": -0.5},
"stealth_crouch":  {"knee_flex_mean": 1.4, "waist_bend_mean": 1.0, "mean_horiz_speed": 0.4, "root_y_mean": -0.6, "upper_energy": -0.4},
```
`recovery_getup` works with your `getup` preset, and `campus_social` with `vr_interact`/`stand`.

## Verification (python only, Codet's loader + verify_pack + trainer_bridge + Dispersion + MatrixSurfaceIntegral)
| pack | clips | s | NaN | limit hits | Dispersion goal | warped area (flat 1.0) | excess | valleys local/non-local | top ridge seed |
|---|---|---|---|---|---|---|---|---|---|
| recovery_getup | 8 | 49 | 0 | 0 | getup | 2.1002 | 1.1002 | 4/2 | 104_13 |
| parkour_agility | 8 | 35 | 0 | 0 | custom parkour | 1.5610 | 0.5610 | 4/2 | 127_25 |
| stealth_crouch | 9 | 72 | 0 | 0 | custom stealth | 1.7411 | 0.7411 | 4/2 | 136_13 |
| campus_social | 13 | 86 | 0 | 0 | vr_interact | 2.0947 | 1.0947 | 4/2 | 111_32 |
| universal_game_anims | 84 | 137 | 0 | 0 | walk | 14.2622 | 13.2622 | 3/1 | UAL2_Melee_Hook* |

Combined bank (your 4 live packs + 5 new = 9 packs / 146 clips): walk 24.369 (valleys 3/1, top 09_01, 127_13, 127_25) · stand 29.582 · crawl 19.033 (2/2, top 111_06) · getup 17.675 (2/2) · combat_ufc 22.553 · tactical_fps 22.766 (top 128_09, 127_29, 127_23) · vr_interact 22.157.
\* UAL clips come from the no-root-motion GLBs, so speed features are ~0 and the `walk` goal is meaningless for that pack. Use the `_RM` GLBs if you want speed (CATALOG §B). Their hip height is pelvis-world-Y, about the same scale as CMU.

## Known limits
- Root orientation isn't in the 20 DOFs (same as your design), so lying or rolling clips carry their "on the floor" info in root_y + joint angles only. Get-up seeds should start the Jolt body in a fallen pose.
- Clavicles and 100STYLE's Chest4 aren't mapped (same as CMU in your retargeter).
- 100STYLE raw files are trimmed to the first 20 s (packs use 2–10 s). Full takes: ianxmason.com/100style.
- `glb_anim_to_20dof.py` maps UE/Quaternius, Godot-humanoid and Mixamo bone names, but **don't feed Mixamo into training** (Adobe bans ML training, see CATALOG).

Re-run everything: `cd $K && python3 tools/build_bvh_packs.py && python3 tools/build_glb_pack.py && python3 tools/regen_codet_packs_v2.py && python3 tools/verify_packs.py && python3 tools/render_preview.py` (about 10 s, CPU only).
