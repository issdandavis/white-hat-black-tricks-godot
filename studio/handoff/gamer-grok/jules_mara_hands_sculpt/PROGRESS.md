# Hands sculpt progress (resumed Dec 20 ~03:00 PT)

## Done before resume
- Jules sculpt v1..v5n (nails added in v5n). Knuckles light, fingers tube-like.
- Typing pose v1..v4 (fingertips hover above keys).

## Done now
- (in progress) stronger sculpt pass

## Next
- Mara sculpt, poses (typing, phone cradle, palm-up gesture), checker, Godot verify, renders, stage, HANDOFF.md

## Resumed Dec 20 ~04:37 PT (after interruption)
- v8 sculpt pass: scripts/sculpt_hands_v8.py applied on v7 (rounded dome fingertips, fuller palm-side tip pads, stronger soft MCP/PIP/DIP knuckles, thenar/hypothenar pads, palm creases). Candidates v8a (square tips, rejected), v8b, v8c (chosen).
- Thumb nails were broken shards in v7n (thumb frame used hand dorsal normal). Fixed in scripts/nails_v8.py (thumb dorsal from PCA of distal thumb).
- v8 finals: jules_sculpt_v8.blend, mara_sculpt_v8.blend, exports/jules_v8.glb, exports/mara_v8.glb. Renders preview/v8/{jules,mara}_v8_*.png
- Next: Mara phone cradle, Jules gesture tighten, bake/patch, checker, Godot verify, comparison image, stage pack.

## Resumed Dec 20 ~05:30 PT (new worker, after interruption at 05:27)
- Read state: v8 dorsal still has bead knuckles; v8 palm has pointed tips + flat palm; phone c12 and gest g7 confirmed not good. Nothing staged yet (handoff dir absent).
- Reference viewed (via copy in /tmp). Plan v9: smooth bead knuckles into low joint definition, dome tips, gentle taper, fuller palm.
- v9a (scripts/sculpt_hands_v9.py): per-finger cross-section profile smoothing (removes bead bulges) + superellipse tip dome + palm pads; old nails removed and regenerated with scripts/nails_v9.py (nails_v8 + fix for nail_col undefined). Result: beads reduced but ring-like corrugation/creases across fingers remained (v9b without laplacian worse).
- Found: corrugation is geometry. Added longitudinal smoothing along each finger (angular-windowed average of radial offsets). v9d (V9_ls_it=6): dorsal fingers now smooth, gently tapering, beads gone. Still to fix: palm-view fingertips still taper to narrow/pointed ends; palm still fairly flat; palm-side joint creases visible.
- 05:38 PT: v9e checked: dorsal good (smooth, rounded tips, nails OK) but palm view shows thin, spindly fingers narrowing to tips; palm pads modest. Profiles: v8 index half-width ~11.4mm at t=0.35, v9a ~11.1, v9e ~9.0 -> longitudinal smoothing shrank fingers ~18% (it averaged u,v of angular neighbours, a chord effect).
- Fix: added V9_ls_mode=rad (smooth only the radial distance along each vertex's own radial direction). v9f = v9e params + rad mode. index t=0.35 now 9.7 (partly recovered; laplacian+profile smoothing still reduce vs v8).
- 05:41 PT: checked mesh vs basis: glTF export uses shape-key Basis (glb matches basis), so stale mesh data is harmless.
- v9f renders: smooth but fingers still slim in palm view (index w 9.8 vs v8 11.4 at t=0.35). Added V9_restore (scale smoothed sections back toward smoothed v8 section size). v9g restore=0.85: volume back (10.7) but joint ring bands returned -> restore needs a second smoothing pass. Added V9_ls2_it (radius-mode longitudinal smoothing after restore).
- 05:47 PT: v9h (restore + ls2 radius-mode) shrank again (index 9.3). Root cause found: radius-mode used hypot of the AVERAGED neighbour u,v, which is <= mean radius. Fixed to use the weighted mean of neighbour radii. v9i = same params with fix.
- 05:52 PT: first v9i run had a bug (per-vertex mean radius 'ar' overwritten -> fingers became cylinders); fixed by storing AR per vertex. v9i re-run looked blocky ONLY because of stale custom split normals; after scripts/clear_normals.py (-> jules_sculpt_v9inc.blend) dorsal is smooth, full, gently tapering, rounded tips with nails. Palm view: fuller than v9e/f, tips rounded but slightly narrow; palm pads visible but modest. NOTE: always clear custom normals after sculpting.

## Resumed Dec 20 ~06:18 PT (new worker, after interruption at 06:17)
- Inspected dbg/*v9k*, *v9kn*: Mara fingers smooth; fingertips still blunt; Mara index/pinky nails small in red render.
- 06:30 PT: nail geometry measured: v9kn nail meshes are ~same size as v8 (Mara index 5.1mm wide x 13.8mm), seated on skin similarly -> "small" look may be a render/normal artifact or finger-side placement; will re-check with standard preview renders after finishing sculpt.
- 06:33 PT: finish_v9.py pass (v10b) on v9k for both: F_wide=1.16 F_thick=1.10 F_tipend=0.45 thenar 3.2mm hypo 2.6mm midpad 1.2mm -> dbg/{mara,jules}_v10b.blend. Stretch vs v9k: only ~6 edges >1.8x.
- 06:34 PT: nails re-added with nails_v9.py -> dbg/*_v10bn.blend. Red-nail render preview/v10/red_mara_v10bn_dorsal.png: Mara index/middle/ring nails consistent, pinky proportionally smaller.
- 06:38 PT: finals jules_sculpt_v9.blend / mara_sculpt_v9.blend (syncmesh: basis=mesh, no custom normals), exports/{jules,mara}_v9.glb; GLB renders preview/v10/*_v9glb_*.png match blends.
- 06:40 PT: STAGED draft 1 to studio/handoff/gamer-grok/jules_mara_hands_sculpt/ (GLBs, blends, renders, HANDOFF.md). Note: parallel background renders get killed when a shell call ends; run sequentially.
- Next: poses (phone cradle, gesture, typing check).

## Resumed Dec 20 ~07:10 PT (new worker, after interruption at 07:08)
- State: v9 staged draft 1; phone d4b fingertips no longer through screen but thumb under phone, tips past far edge; gesture h1/h2 curled. Phone previews use check_phone_stand tn=0.5.
- Added scripts/phone_measure.py (fingertip/thumb position vs phone box).
- e1 (d2 fingers, slide 0.042): fingertips now end at far edge (screen view good). Thumb beside phone, visible gap, not touching. Tried lateral phone offsets e4..e7 toward thumb.
- e4 (e1 + phone shifted 10mm toward thumb): thumb side appears to meet phone edge from side view; render e8 = e4 + thumb (0,10,0,14).
- 07:27 PT: e8 judged: thumb overlaps phone side (62 thumb verts inside), fingers poke past pinky-side edge due to 10mm lateral phone shift. e1 screen view is clean (tips at far edge, nothing through screen) but thumb 1.5mm off side. New candidates g1..g8: g1 = e1 + thumb(0,20,0,14), 6 thumb verts inside. Rendering g1.
- 07:32 PT: rendered g1 (pose_phone_g1.json = e1 + thumb [0,20,0,14]): side view thumb tip rests against phone side edge; screen view clean, tips at far edge; under view fingers along back. Candidate phone pose. Next: gesture.
- 07:47 PT: gesture k1..k3 from g7 with straightened distal joints. Side views k1/k2/k3 look relaxed open palm-up, tips mostly straight, thumb out. Front view is foreshortened (fingers point toward camera). Rendering k1 with extra top + 3/4 cams. Note: stray pose_preview runs with outprefix '-' wrote ./ -_*.png; moved to /tmp/junkrenders and killed leftover loops.
- 07:50 PT: gesture k1 top/3-4 views: open palm-up, fingers gently spaced, tips straight, thumb out. k1 accepted as gesture (pose_gest_k1.json). Phone candidate g1. Next: typing check + bake.
- 07:51 PT: baked d8 typing + k1 gesture + g1 phone into type_laptop_desk, talk_excited_explain, check_phone_stand for both chars: anim_out/{jules,mara}_baked_v9.glb; patched into originals -> anim_out/{jules,mara}_tasks_cutscenes_v9.glb (patch_channels needs Blender's python; system numpy broken by scripts/inspect.py shadowing).
- 07:52 PT: baked v9 clips verified: fingertip/wrist positions in anim_out/*_tasks_cutscenes_v9.glb match the preview poses exactly for phone g1, gesture k1, typing d8 on both characters. Other clips unchanged (diff 0).
- 08:01 PT: resumed (new worker). Confirmed Jules baked phone (g1) is bad: fingertips 12-23mm past far edge, index/pinky past side edges; Jules fingers ~18-22% longer than Mara's (middle 98 vs 83mm). Mara g1 baked matches preview.
- 08:31 PT: Jules phone candidates j1..j6 (preview/v14). j1 = g1 + adduct 26 + phone slide 0.065: fingers no longer past far end/sides in screen view. j4 = j1 + thumb [10,10,0,24]: thumb lowered to lie along phone side. Mara m1 = g1 + thumb [5,5,0,24]: thumb no longer sticks up above screen from thumbside. Chosen: Jules j4, Mara m1 (pending bake).
- 08:43 PT: rebaked v9b at 08:31 with Jules j4 + Mara m1 (typing d8, gesture k1 unchanged). Judged renders: j4 thumb still rises 8mm above screen beside phone (rise thumb_03 maxh 16.3). New thumb sweep j_thumb_s3 -> j8 = j5 fingers (adduct 26, slide 0.065) + thumb [20,0,0,32]: thumb below screen plane (maxh 3.1mm), touches side edge, 2 verts inside, screen view left-side thumb protrusion gone. Mara m1: nothing above screen (rise 0). Rebaking Jules with j8 as v9c.
- 08:49 PT: resumed (new worker, after interruption at 08:49). STAGED EARLY: anim_out/*_v9c.glb -> staging/animations, pose j8/m1/k1/d8 + bake cfg -> staging/poses, preview/v14,v15 pngs -> staging/renders/poses.
- 08:59 PT: rendered baked Mara v9c (preview/v16): phone side/screen/under/thumbside match m1 preview (pixel maxdiff <=0.035, 0 px >0.05 -> identical); gesture front/side/wide; typing close_side/close_top/over ('over' cam is inside head, useless). Staged to staging/renders/poses.
- 09:00 PT: numeric verify v9c: baked fingertip/thumb/wrist positions vs preview poses (j8/m1 phone, k1 gesture, d8 typing) at tn 0.25/0.5/0.75 for both chars: max diff <=0.0005 m (rounding of clip_tips to 3 decimals). orig tasks_cutscenes vs v9c: all non-target clips diff 0; target clips changed as intended, except Jules type_laptop_desk diff 0.01mm because the original Jules typing clip already equals d8. baked_v9c vs tasks_cutscenes_v9c: all 14 clips diff 0. v9 vs v9c: only check_phone_stand differs (Jules fingers+thumb, Mara thumb only).
- 09:00 PT: mesh checker re-run on final v9 blends (identical to toolkit inputs): Jules pip 0.005 dip -0.010(LOW) bead_w 0.008 shaft 0.002 tip_full 0.793 taper 0.665(LOW) pads ok; Mara pip 0.002 dip -0.011(LOW) bead_w 0.004 shaft 0.003 tip_full 0.806 taper 0.670(LOW) pads ok.
- 09:03 PT: Godot 4.7.2 Forward+ (Vulkan llvmpipe via /workspace/hand-joint-ml/vk/lvp_abs.json; default run fell back to GL Compatibility) on copy godot_v9c with staged v9 meshes + staged v9c clips: Jules 14 clips, 756/756 tracks, 0 errors, 0 missing bones; Mara 14 clips, 728/728, 0 errors, 0 missing bones. Staged godot renders/logs + numeric verify + checker reports to staging/godot_verify.
- 09:05 PT: final staging: sheets (renders/sheets), Jules baked typing close_top, HANDOFF.md rewritten (tip wording corrected, file list, pose-per-clip table, honest flaws). Reference compare sheet kept in workspace compare_DO_NOT_SHIP only.
