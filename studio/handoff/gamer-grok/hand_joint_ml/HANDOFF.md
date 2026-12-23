# Hand joint ML: finger poses learned from reference videos (Jules / Mara)

Prepared Dec 20, 2026 (PT) for White Hat, Black Tricks (Godot 4.7.2). Working folder: /workspace/hand-joint-ml/.
Issac asked to "run a machine learning algorithm on bending joints and fingers using reference videos", and said there were none on hand, so the videos were found online.

## 1. Sources and licenses (details in SOURCES.md)
- 37 Wikimedia Commons clips were downloaded (typing, sign language, Bharatanatyam mudras, counting, handwashing, waves, finger snaps, touch gestures, phone cleaning). 27 of them gave usable tracked hands.
- Licenses of the clips that contributed hands: public domain (CDC ASL series, 2,186 hands), CC0 (278), CC BY 3.0/4.0 (1,881), CC BY-SA 3.0/4.0 (2,095). Every clip is listed with its URL, license and author.
- Fingertip (DIP) correction: Quaternius Universal Animation Library 1 and 2, CC0. This is hand-keyed animation, not video.
- Not used: FreiHAND (research only), InterHand2.6M and AssemblyHands (CC BY-NC 4.0), DexYCB/HO-3D/H2O/HanCo (non-commercial or license not confirmed). The CMU BVH and 100STYLE skeletons have no per-joint finger data.
- No private photos or videos, and no attachments, were used. Source clips and frames are NOT in this handoff. Only derived numbers, the model, scripts, plots of landmark skeletons, and renders of the game characters are included.

## 2. Tracking and angles
- Frames: 6,947 sampled frames. MediaPipe HandLandmarker (Tasks API, 21 landmarks, metric world landmarks) found 8,580 hands in 5,284 frames.
- Filtering kept 6,440 hands in 4,333 frames. Rejected: 754 low handedness score (<0.8), 898 PIP/DIP out of range, 331 implausible bone lengths, 98 MCP out of range, 59 temporal spikes.
- Kept hands by category: typing 2,818, sign language 2,483, mudra 697, counting 169, handwashing 109, wave 57, phone 33, hand motion 28, gesture 24, snap 22.
- Angles per hand (degrees): MCP, PIP and DIP flexion and spread for index/middle/ring/pinky, plus thumb MCP, IP, CMC palmar and CMC across. Left hands are mirrored to right-hand convention.
- Phone data is thin: only 33 hands, all from one BBC phone-cleaning clip.

## 3. Model
- Each finger gets a curl control: the first PCA component of that finger's MCP/PIP/DIP, scaled to 0..1 (explained variance 0.63-0.68 per finger).
- 12 controls: 4 finger curls, 4 spreads, 4 thumb angles. The decoder is quadratic polynomial features + Ridge(alpha=1), with 20 output angles. Spread and thumb controls pass straight through.
- Learned joint limits are the 0.5-99.5 percentiles of the tracked angles (stored in hand_pose_model.json "limits"). KMeans with 10 pose clusters is stored in "clusters".
- Named poses come from tracked exemplars: the median of the tracked hands matching each pose category (or the most-closed hands for the fist). Their controls are decoded by the model.

## 4. Evaluation (held-out frames, split by whole video)
Held-out videos: Touch Typing Monkeytype 160WPM, ASL Managing Stress and Anxiety, Bharatanatyam double-hand gestures, Woman counting on fingers, Clean hands short, HandWaveExample. Train 3,853 hands from 21 videos, test 2,587 hands from 6 videos.

| Model | Held-out finger flexion MAE (deg) |
|---|---|
| Quadratic decoder, 12 controls (shipped) | 8.40 |
| Quadratic decoder, 4 curl controls only | 8.31 |
| Linear decoder, 12 controls | 8.76 |
| Small MLP, 12 controls | 8.27 |
| Training-mean baseline | 16.15 |
| PCA reconstruction, 7 components (oracle, not a control mapping) | 7.02 |
| PCA reconstruction, 12 components (oracle) | 4.34 |
| Leave-one-video-out, mean (range 5.09-15.9) | 8.51 |

- Held-out flexion MAE by category: typing 10.17, mudra 9.34, handwashing 7.34, sign language 7.21, counting 7.14, wave 5.50.
- Honest caveat: in the 12-control model, spread and thumb errors are 0 by construction because they are inputs. Predicting spread from the 4 curls gives MAE 14.8 deg (mean baseline 15.9), and predicting the thumb gives 9.9 deg (baseline 9.8). So spread and thumb are not learned from curl; they are separate controls the animator sets.
- The model roughly halves the error of the mean-pose baseline. Most of the remaining error is DIP and the variation between fingers that curl alone does not capture.

### Learned poses vs current hand-keyed presets (Jules; Mara is within 1 deg)
Error against the tracked exemplar medians, MCP+PIP flexion MAE in degrees:

| Pose | Learned (recommended) | Current preset |
|---|---|---|
| typing | 0.81 | 6.03 |
| phone | 1.69 | 9.90 |
| relaxed | 2.79 | 30.73 |
| open palm (preset gesture) | 3.26 | 32.71 |
| fist (preset grip) | 2.89 | 7.57 |
| wave | 2.73 | 8.47 |

Caveat: the learned poses were built from those same exemplar medians, so this mainly shows that the rig reaches the learned targets and that the presets sit far from typical tracked hands (the presets add curl on top of an already bent rest pose). It is not an independent accuracy test. DIP is listed separately in pose_vs_tracked_eval_v2.json: the recommended poses deliberately bend the DIP more than the tracked values for typing, phone and fist (see section 5).

## 5. Fingertip (DIP) correction
- In the tracked video data, DIP flexion stops rising once PIP passes about 50-60 deg (index DIP median about 16-22 deg at PIP 60-90). MediaPipe's fingertip landmarks under-read the bend, so the video-only fist is a hook with straight fingertips.
- The CC0 Quaternius finger animation shows the expected coupling: DIP grows with PIP, reaching about 60-80 deg in closed fists. A quadratic DIP = f(PIP) was fitted per finger (R^2 0.68-0.77).
- Recommended poses use DIP = max(video-model DIP, UAL coupling DIP), capped at 85 deg. This changes typing, phone and fist, and leaves relaxed, open palm and wave unchanged. The video-only versions are kept as ml_<pose>_video.

## 6. Pose library
Files: pose_library_jules.json, pose_library_mara.json.
- Recommended: ml_relaxed, ml_typing, ml_phone, ml_open_palm, ml_fist, ml_wave.
- Video model only: ml_<pose>_video.
- Current presets for comparison: preset_relaxed, preset_gesture, preset_wave, preset_typing, preset_phone, preset_grip. rig_rest is the unposed rig.
- Each pose stores bones{name: {quat_xyzw, euler_xyz_deg}}, which are local rotations relative to rest, plus the target anatomical angles and the angles the rig achieved.

Godot:
    var lib := HandPoseLibrary.new()
    lib.load_library("res://pose_library_jules.json")
    lib.apply_pose(skeleton, "ml_typing")          # weight optional, e.g. 0.5 to blend from the current pose
Apply after the AnimationPlayer has posed the skeleton, or disable the player, otherwise the animation overwrites the finger pose.

New poses from controls:
    python generate_pose_from_controls.py --curl 0.6 0.6 0.7 0.6 --like relaxed --rig jules
This writes generated/pose_jules.json with bone rotations. --dip video turns the DIP correction off.

## 7. Renders and plots
- renders/godot/: 126 close-ups (jules/mara x 19 poses x palm/side/dorsal, plus left-palm views of the recommended poses), rendered in Godot 4.7.2 Forward+ with AgX. The box has no GPU or Vulkan driver, so Mesa lavapipe (software Vulkan, unpacked into the work folder) was used. render_report.json shows all 30 finger bones applied for every pose.
- renders/godot_pose_sheet_jules.jpg, renders/godot_pose_sheet_mara.jpg: labelled comparison sheets.
- plots/tracked_landmarks_sheet.png: tracked hand skeletons with MCP/PIP/DIP labels, drawn from landmark coordinates only.
- plots/joint_coupling_curves.png: DIP vs PIP and PIP vs MCP, with video medians and the UAL coupling fit.

## 8. What the poses look like (from inspecting the renders)
- ml_relaxed and ml_open_palm: natural, open hands with a slight relaxed curve and gently separated fingers. Clear improvement over the presets, which are noticeably curled.
- ml_wave: open, slightly curved fingers, close to the open palm.
- ml_typing: relaxed curl with fingertips bending toward the keys. Better than the video-only version, whose index fingertip stayed straight. The fingers are a bit splayed (tracked typing spread), and there is no laptop in these renders, so contact with the keys is not checked here.
- ml_phone: a loose cradle curl, fingers slightly more open than typing. It sets fingers only: palm-up depends on the wrist and arm pose from the animation. Based on only 33 tracked phone hands.
- ml_fist: closed, with fingertips curled in toward the palm. The thumb stays out to the side rather than wrapping over the fingers, and the fingers are not perfectly even. The video-only fist is a hook.
- Mesh caveat: renders use the jules_mara_mesh_upgrade meshes. The fingers are still fairly smooth tubes; the separate hand-sculpt work is improving knuckles and nails.

## 9. Known limits
- MediaPipe world landmarks are estimated, not measured, and DIP is the weakest angle. The DIP correction relies on CC0 animation rather than video.
- Spread estimates are noisy; unreliable spread values were imputed with the training median.
- Phone and gesture categories are small. Sign-language and typing clips dominate the data.
- Poses are static. Nothing here animates finger motion over time, and wrist/arm orientation is not part of the library.
- About a third of the kept hands come from CC BY-SA clips. Only derived angles are shipped (see SOURCES.md).
