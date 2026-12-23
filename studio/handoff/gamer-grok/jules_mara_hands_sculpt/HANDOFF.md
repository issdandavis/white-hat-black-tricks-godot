# Jules & Mara hands: v10h sculpt + v10 posed clips (staging)

Updated 11:50 AM PT, Dec 20, 2026. The previous handoff (v9 sculpt + v9c clips, 09:05 PT) is kept as HANDOFF_v9c.md.

## Which pose is used in which clip (v10)
| clip | Jules | Mara |
|---|---|---|
| type_laptop_desk | typing d8 (v10/poses/pose_d8.json, same as v9c) | typing d11 (v10/poses/pose_type_d11.json) |
| talk_excited_explain | gesture j10 (v10/poses/pose_gest_j10.json) | gesture m10 (v10/poses/pose_gest_m10.json) |
| check_phone_stand | phone j8 (v10/poses/pose_phone_j8.json, same as v9c) | phone m5 (v10/poses/pose_phone_m5.json) |
| all other 11 clips | unchanged from v9c / the original | unchanged |

v10/poses/bake_jules_v10.json and bake_mara_v10.json are the bake maps.
v10/poses/baked_render_cfg/*.json are the camera/prop configs used to render the baked clips, not pose data.

## Files (all under v10/ unless noted)
Sculpt (v10h, adopted 11:06 PT):
- sculpt/jules_v10hns.blend, sculpt/mara_v10hns.blend: final sculpt sources (nails regenerated, custom normals synced). sculpt/*_v10h.blend: before nails.
- meshes/jules_v10.glb, meshes/mara_v10.glb: character GLB exports with the v10h hands.
- renders/*v10hn_{dorsal,palm,side,tip}.png, renders/cmp_v10hn.png: v10h sculpt views and comparison sheet.
- verify/checker_SUMMARY.md: mesh checker table through v10hns.

Animations (baked 11:26 PT):
- animations/jules_tasks_cutscenes_v10.glb, animations/mara_tasks_cutscenes_v10.glb

Renders of the baked clips (v10/renders/baked/, with logs):
- Jules phone j8: jules_phone__{screen,side,under,thumbside}.png
- Jules gesture j10: jules_gest__{front,side,wide}.png
- Jules typing d8: jules_type__{close_side,close_top}.png (jules_type__over.png misses the hands: it shows the torso and chair)
- Mara phone m5: mara_phone_{screen,side,under,thumbside}.png
- Mara gesture m10: mara_gest_{front,side,wide}.png
- Mara typing d11: mara_type_{close_side,close_top}.png (mara_type_over.png is inside the head, not useful)
- mara_phone_interrupted.log is the log of the render that was cut off at 11:36; the re-render is mara_phone.log.

Verification:
- verify/tips.txt: baked v10 fingertip positions vs the preview poses at 25/50/75% of each clip; max difference <= 0.0005 m in all 18 checks.
- verify/cmp.txt: v9c vs v10 per clip. All non-target clips differ by 0. Jules typing differs by 0.02 mm and Jules phone by 0 (d8 and j8 unchanged). Jules gesture and Mara typing, phone and gesture changed.
- The baked renders match the preview poses numerically: Mara phone placement is identical to the m5 preview, and the Mara gesture and typing tip positions are identical to the m10 and d11 previews.
- godot_verify/: Godot 4.7.2 run of the v10 clips on the v10 meshes at 11:29 PT. Jules 14 clips, 756/756 tracks; Mara 14 clips, 728/728 tracks; 0 errors, 0 missing bones. Note: the Godot hand close-ups look faceted and show the nails as flat white patches, while the Blender renders are smooth. This looks like a Godot import/material difference, not the sculpt; it has not been investigated yet.

v10_wip/ holds the interim v10d/v10g/v10h staging from earlier today. PROGRESS.md (copy in v10/) is the work log.

## Judgment of the baked clips
- Jules phone (j8): the grip reads well, with the thumb along the left edge and the fingers along the right. The middle fingertip still pokes about 3 mm past the bottom end of the phone (screen view, bottom centre). Unchanged from v9c.
- Mara phone (m5): clean. Nothing pokes above the screen, no fingertip passes the bottom end, and only a little finger shows on the pinky side (about 2 mm). The thumb on the left edge reads as a short, blunt pad.
- Jules gesture (j10): the background (left) hand is relaxed, with the fingers nearly straight and pointing slightly down, not clawed. It looks a bit flat and paddle-like. The gesturing palm-up hand still has lumpy knuckle bumps and sausage-like fingers.
- Mara gesture (m10): same as Jules. The background hand is relaxed but flat, and the gesturing palm-up hand has lumpy knuckles and sausage fingers.
- Jules typing (d8): from the side, the fingertips reach the keys. From above, the fingers read as short, rounded nubs and the thumbs are tucked inward.
- Mara typing (d11): from the side, the fingertips land on the keys (fixed from d8, where they landed on the palm rest). From above, the fingers are longer and more separated than before but still fairly short and rounded. The pinky tips hover about 15 mm above the keys, and the near thumb hangs down beside the keys.

## Remaining flaws
1. Jules phone j8: middle fingertip about 3 mm past the bottom end of the phone.
2. Mara v10h sculpt: from the palm side, the fingers still slim gradually toward the tips. The ring-tip pinch is mostly gone (now a small rounded end).
3. Gesturing palm-up hands (j10/m10): lumpy knuckle bumps and sausage-like fingers on both characters.
4. Gesture background hands: relaxed, but fairly straight and flat (paddle-like).
5. Mara typing d11: pinky hovers about 15 mm above the keys. From above the fingers still look short, and the near thumb hangs down.
6. Typing from above (both characters): fingers read as short, rounded nubs, and Jules's thumbs are tucked.
7. Godot hand close-ups look faceted with white nail patches (see Verification).

All assets are original (derived from the project's own character meshes). No reference images, private photos or real likenesses are included. Nothing from compare_DO_NOT_SHIP is staged.
