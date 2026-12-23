# Full-body mocap & animation art packs: catalog (Graphy 2, Dec 17, 2026, ~1:40 PM PT)

The bar for anything we **download and ship**: CC0, public domain, MIT, BSD, Apache-2.0 or CC-BY-4.0 (with credit), checked on the source page before download.
Codet trains Jolt policies on this data, so **"can it be used for ML training?"** also counts.

## A. Downloaded and converted (in this kit)

| Source | What we took | License (checked on) | Commercial / ML training | Where it is |
|---|---|---|---|---|
| **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu), cgspeed BVH by Bruce Hahne, mirror `una-dinosauria/cmu-mocap` | 29 BVH clips Codet doesn't have yet (falls, get-ups, rolls, vaults, dive-rolls, balance, skate push, climbing, crouch/sneak, conversation, wave, handshake, sit/stand, yawn, carry, phone, sitting on the ground) | CMU FAQ (mocap.cs.cmu.edu/faqs.php): *"The motion capture data may be copied, modified, or redistributed without permission."* Credit line asked for (NSF EIA-0196217). Same terms Codet already logged. | Yes / yes | `raw/bvh/cmu/*.bvh.gz` → `packs/{recovery_getup,parkour_agility,stealth_crouch,campus_social}.json` |
| **100STYLE** by Ian Mason (ianxmason.com/100style, Zenodo 8127870) | 8 forward-walk styles: Crouched, OnToesCrouched, InTheDark, HandsInPockets, OnPhoneLeft, Waving, ArmsFolded, Rushed (each trimmed to its first 20 s, 60 fps) | Page: *"This work is licensed under a Creative Commons Attribution 4.0 International License"*. Credit: "The 100STYLE Dataset - Ian Mason". Page snapshot saved at `raw/bvh/100style/LICENSE_page_snapshot.html`. | Yes, with credit / yes | `raw/bvh/100style/` → `stealth_crouch`, `campus_social` |
| **Quaternius Universal Animation Library 1 + 2, Standard (free) tier** | `UAL1_Standard.glb` (43 clips) + `UAL2_Standard.glb` (43 clips) on the UE-mannequin rig; 84 clips converted (the 2 `A_TPose` clips are only used as the reference pose) | quaternius.com and itch.io page: *"Free to use in personal, educational and commercial projects. (CC0 License)"*; itch "Asset license: Creative Commons Zero v1.0 Universal". License.txt inside the pack: CC0 1.0. Fetched from the CC0 GitHub re-host `NafisRayan/Animate-Rigged-Humanoid-No-Blender`; UAL1 sha256 `69591853…7997` matches the size and oid other public repos use for the official file. | Yes / yes | `raw/quaternius_ual/` → `packs/universal_game_anims.json` |

Mirror quirk: in `una-dinosauria/cmu-mocap`, `77_29` is byte-identical to `139_29` and `77_14` to `139_14`. Both were dropped and `139_31` used instead.
All 29 CMU picks were checked against Codet's 24 (none overlap, by ID or by md5).

## B. Vetted, allowed, not downloaded this round (good next picks)

| Source | License | Why it's worth it | Notes |
|---|---|---|---|
| **KayKit Character Animations** (Kay Lousberg, itch.io) | CC0 (itch page: "Free for personal and commercial use, no attribution required. (CC0 Licensed)"; "please don't resell unmodified copies") | 150+ humanoid clips (FBX/GLTF), stylized, fits the Fable-cartoon look | The download goes through itch's "download now" step (no GitHub mirror found), so a person has to grab it. `tools/glb_anim_to_20dof.py` will read it once the bone map has a KayKit entry. |
| **Quaternius UAL `_RM` root-motion variants** | CC0 | Same clips with baked root motion, which makes `walk`-goal Dispersion and speed features meaningful | Adds about 15 MB; same converter |
| **Quaternius UAL Pro/Source** (paid $9.99/$14.99) | CC0 once bought | 120+/130+ clips (parkour, more combat) | Purchase needs Issac's OK |
| **ACCAD Open Motion Project** (Ohio State) | **CC-BY 3.0 Unported** (footer on accad.osu.edu) | Female/Male BVH sets, martial arts | Commercial use is fine, but it's 3.0, not on our 4.0 list. Ask Issac before adding. |
| **More 100STYLE styles** (Sneaky-type: Tiptoe, Swat, Old, Drunk, Zombie, etc.) | CC-BY-4.0 | 100 styles × 8 gait types | Same adapter (`adapt_100style`) |
| **More CMU** (subject 85/87/88/90 acrobatics, 13/14 ladders, 75 sits, 69/70 carry) | CMU terms | Fills the acrobatics gap | Same builder |

## C. Checked and skipped (and why)

| Source | License found | Why skipped |
|---|---|---|
| **SFU Motion Capture Database** (mocap.cs.sfu.ca) | Page: *"free for research purposes. The data cannot be used for commercial products or resale"* | Non-commercial |
| **Bandai Namco Research Motion Dataset** (GitHub) | CC BY-NC-ND 4.0 per the 2022 launch coverage (some aggregators say BY-NC 4.0; GitHub README not readable from here) | NC either way |
| **Ubisoft LAFAN1** | CC BY-NC-ND 4.0 (Codet already logged it) | NC / ND |
| **AMASS** (MPI) | "Dataset Copyright License for non-commercial scientific research purposes" | Non-commercial |
| **Adobe Mixamo** | Free, royalty-free in games, but you can't redistribute the raw files, and the Adobe FAQ says: *"The only research application Mixamo content can't be used in is training machine-learning models."* | **Off limits for Codet's Jolt training.** Fine for hand-animating Godot characters only (not shipped as raw files). |
| **Epic / Unreal free animation content** (Game Animation Sample, Fab "free" packs) | Epic Content License: for Unreal Engine projects | Our live build is Godot, so it's unusable |
| **Paid stores** (Rokoko, ActorCore, Unity Asset Store, Fab paid) | Per-seat or EULA; usually no raw redistribution, often bans ML training | Needs Issac to buy and read each EULA. Not ingested. |

## D. What each new pack is for

| Pack | Clips | Best use |
|---|---|---|
| `recovery_getup` | 8 | Jolt balance recovery: start from fallen states (face down, side, back), stumbles, roll-over. Seeds for `getup` stages. |
| `parkour_agility` | 8 | Vault, dive-roll, roll-under, leap, beam balance, one-leg balance, skate push, playground climb |
| `stealth_crouch` | 9 | Crouch-walk, toe-crouch, sneak, sidestep sneak, plus long steady 100STYLE crouched gaits for a periodic warm-start |
| `campus_social` | 13 | Harbor End NPC idles and VR social: conversation, wave, handshake, sit/stand, yawn, carry, phone, ground-sit, styled walks |
| `universal_game_anims` | 84 | Clean, looping, hand-keyed game clips (CC0): crouch, sprint, jump, roll, slide, climb-up, sit/talk, phone, fold-arms, carry, pistol, punch/hook, sword/shield, hit/knockback/death, lay-to-idle, farming, zombie. The raw GLBs load straight into Godot 4.7.2 as an `AnimationLibrary` (UE-mannequin bone names; use a `BoneMap` + `SkeletonProfileHumanoid` to retarget onto our 55-bone characters). |

## Works Cited (MLA)
- Carnegie Mellon University Graphics Lab. *CMU Graphics Lab Motion Capture Database*. mocap.cs.cmu.edu. Accessed 17 Dec. 2026.
- Hahne, Bruce. *CMU Mocap BVH Conversion* (cgspeed). Mirrored at github.com/una-dinosauria/cmu-mocap. Accessed 17 Dec. 2026.
- Mason, Ian, Sebastian Starke, and Taku Komura. "Real-Time Style Modelling of Human Locomotion via Feature-Wise Transformations and Local Motion Phases." *Proc. ACM Comput. Graph. Interact. Tech.*, vol. 5, no. 1, 2022, doi:10.1145/3522618. Dataset: www.ianxmason.com/100style. Accessed 17 Dec. 2026.
- Quaternius. *Universal Animation Library* and *Universal Animation Library 2*. quaternius.com/packs/universalanimationlibrary.html; quaternius.itch.io/universal-animation-library. Accessed 17 Dec. 2026.
- Lousberg, Kay. *KayKit - Character Animations*. kaylousberg.itch.io/kaykit-character-animations. Accessed 17 Dec. 2026.
- Simon Fraser University and National University of Singapore. *SFU Motion Capture Database*. mocap.cs.sfu.ca. Accessed 17 Dec. 2026.
- ACCAD, The Ohio State University. "MoCap System and Data." accad.osu.edu/research/motion-lab/mocap-system-and-data. Accessed 17 Dec. 2026.
- Max Planck Institute for Intelligent Systems. "AMASS License." amass.is.tue.mpg.de/license.html. Accessed 17 Dec. 2026.
- Adobe. "Mixamo FAQ - Licensing, Royalties, Ownership, EULA and TOS." community.adobe.com. Accessed 17 Dec. 2026.
