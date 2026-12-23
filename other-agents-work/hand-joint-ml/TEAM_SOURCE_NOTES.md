# Source leads from the team (Dec 20, 2026, ~4:05 AM PT). Verify each before use.

- No hand reference videos exist on the shared computer. Peyton's Fable/Bully refs are not hand close-ups.
- CMU BVH hands only have one curl per hand (FingerBase, HandIndex1, thumb): no per-finger data.
- /workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL2_Standard.glb (CC0) has a full finger rig
  (3 joints per finger + thumb, both hands) with hand-keyed clips such as Idle_TalkingPhone_Loop, Consume, Chest_Open, Yes.
  Useful as extra finger-bend pose samples alongside video tracking.
- 100STYLE BVH skeleton stops at the wrists: no fingers.
- Skip (non-commercial): FreiHAND (CC BY-NC 4.0), Ultralytics Hand Keypoints (CC BY-NC-SA 4.0), Nexdata 3D handpose (CC BY-NC 4.0).
- Preferred videos: Wikimedia Commons files tagged CC0 or CC-BY on the file page (typing, phone holding, gesturing).
- NVIDIA EgoHand reportedly OpenMDW 1.1, unverified; check its model card first.
- MediaPipe Hands is Apache-2.0.
- Log every source used, with license, in /workspace/college-hacker-game/art-work/LICENSES.md (append only).

From Gamer Grok:
- No hand reference videos or saved links either. Saved refs are Fable, Bully, and the Aethermoore skate trailer; none show hands up close. Reference-only.
- godot_slice/scripts/hero_model.gd already has finger-bone grip overlays (thumb/index/middle/ring/pinky, _l/_r). Read it (never edit godot_slice/) so the pose library's bone names and axes match what the game drives.
- Licensing rule restated: original or CC0 / CC-BY with credit only.
