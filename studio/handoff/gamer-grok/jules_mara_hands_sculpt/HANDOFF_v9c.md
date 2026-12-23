# Jules & Mara hands: v9 sculpt + v9c posed clips (staging, final draft)

Updated 09:10 AM PT, Dec 20, 2026. The earlier draft-1 text is kept as HANDOFF_draft1.md.

## Which pose is used in which clip (v9c)
| clip | Jules | Mara |
|---|---|---|
| type_laptop_desk | typing d8 (poses/pose_d8.json) | typing d8 (poses/pose_d8.json) |
| talk_excited_explain | open palm-up gesture k1 (poses/pose_gest_k1.json) | gesture k1 (same file) |
| check_phone_stand | phone j8 (poses/pose_phone_j8.json) | phone m1 (poses/pose_phone_m1.json) |
| all other 11 clips | unchanged from the original tasks/cutscenes GLB | unchanged |

poses/bake_jules_v9c.json and poses/bake_mara_v9c.json are the bake maps.
Note: poses/baked_cfg/*.json are the camera/prop configs used for preview renders, not the pose data.

## Files
Meshes (v9 sculpt, staged 6:41 AM PT):
- jules_v9.glb, mara_v9.glb: characters with the v9 hand sculpt (55-bone rigs, weights and UVs unchanged)
- jules_sculpt_v9.blend, mara_sculpt_v9.blend: Blender sources

animations/ (baked 8:43 AM PT):
- jules_baked_v9c.glb, mara_baked_v9c.glb: the baked clip set
- jules_tasks_cutscenes_v9c.glb, mara_tasks_cutscenes_v9c.glb: the full task/cutscene GLBs with the v9c poses patched in (identical clip data to *_baked_v9c.glb)

poses/: pose_d8.json, pose_gest_k1.json, pose_phone_j8.json, pose_phone_m1.json, bake_{jules,mara}_v9c.json, baked_cfg/ (render configs)

renders/: v9 sculpt views (dorsal, palm, tip, side), v8 views, compare_v8_v9_*.png, red-nail debug of Mara
renders/poses/: baked v9c renders
- Jules: baked_jules_phone_{screen,side,thumbside,under}.png, baked_jules_gest_{front,side,wide}.png, baked_jules_type_{close_top,close_side}.png
- Mara: baked_mara_phone_{screen,side,thumbside,under}.png, baked_mara_gest_{front,side,wide}.png, baked_mara_type_{close_top,close_side,over}.png (the 'over' camera sits inside the head and is not useful)
- Phone try history: phone_j1..j6, j8, j10 (Jules) and phone_m1..m3 (Mara)
renders/sheets/: sheet_baked_jules_v9c.png, sheet_baked_mara_v9c.png, sheet_phone_preview_vs_baked_v9c.png (our own renders only)

godot_verify/: Godot 4.7.2 Forward+ (Vulkan, llvmpipe) run of the v9c clips on the v9 meshes
- verify_report.json, verify.log: Jules 14 clips, 756/756 tracks, 0 errors, 0 missing bones; Mara 14 clips, 728/728 tracks, 0 errors, 0 missing bones
- cutscene_hero.png, face_{jules,mara}.png, hand_1_jules_gesture.png, hand_2_mara_wave.png, hand_3_jules_relaxed.png, hand_4_mara_curled.png
- tips.txt, cmp.txt: numeric checks of the baked poses
- mesh_check/: checker reports for the final v9 meshes (SUMMARY.md, *_sculpt_v9*.txt)

PROGRESS.md: work log.

## Verification
- Baked v9c fingertip, thumb and wrist positions match the chosen preview poses (j8/m1 phone, k1 gesture, d8 typing) on both characters, at 25/50/75% of each clip. The largest difference is 0.0005 m, which is the rounding in the measuring script.
- Original tasks/cutscenes GLB vs v9c: every non-target clip differs by 0. The target clips changed as intended, except Jules type_laptop_desk, which differs by only 0.01 mm because the original Jules typing clip already used d8.
- *_baked_v9c.glb vs *_tasks_cutscenes_v9c.glb: all 14 clips differ by 0.
- v9 vs v9c: only check_phone_stand differs (Jules fingers and thumb, Mara thumb only).
- Mara baked phone renders match the m1 preview renders (pixel max difference <= 0.035).

## Sculpt notes (corrected)
- v8's bead-like knuckles were smoothed into subtle, low knuckle definition.
- Correction to draft 1: the fingertips are NOT rounded into domes. On both characters the tips are still blunt and slightly squared at the ends, and seen from the palm side the fingers narrow toward the tips. The mesh checker agrees: taper is LOW (Jules 0.665, Mara 0.670; target 0.72-0.90). tip_fullness is within range (0.793 / 0.806), but that measures tip width, not rounding.
- Fingers were widened about 16% laterally and about 10% dorsal-palmar after the v9 smoothing thinned them.
- Palm pads (thenar, hypothenar) are within range.
- Nails were regenerated on the new tips.

## Known remaining flaws
1. Fingertips are blunt or squared on both characters, and fingers taper too much toward the tips (checker taper LOW). No tip-rounding pass was done, because reshaping the tips would also mean rebuilding the nails.
2. DIP joint is slightly thinner than the shaft around it (dip_bead LOW: Jules -0.010, Mara -0.011).
3. Mara phone (m1): from above, her fingers still show along both sides of the phone, and one fingertip shows at the bottom end. From the thumb side nothing rises above the screen.
4. Jules phone (j8): good overall. The thumb lies along the left edge, the fingers along the right, and nothing rises above the screen. From underneath, the fingers are still a little spread.
5. Mara typing (d8): from the side, her fingertips land on the palm rest just in front of the bottom key row rather than on the keys. Jules's fingertips reach the keys.
6. Gesture k1: the gesturing hand is an open palm facing up. On both characters the other hand in the background droops, with its fingers curling downward.
7. The palm-side fingers look somewhat mitten-like in the top-down typing views.

All assets are original (derived from the project's own character meshes). No reference images, private photos or real likenesses are included.
