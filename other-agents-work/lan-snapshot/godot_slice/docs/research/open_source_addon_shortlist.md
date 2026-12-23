# Open-source Godot addons and free assets: shortlist

Research only, Sat Dec 5, 2026 (afternoon PT). Nothing was installed, downloaded into the project, or changed in game code, scenes or data. All links below are real and were opened or queried today.

**Why:** Issac said "whatever is open source we can make better." This is the pick list for the realistic look (Godot 4.7 Forward+, "GTA 4 or better"), the open city, the life sim, skating and the Dive. It supports `docs/design/core_loop.md` phases 1 to 4.

## How each pick was checked

- **License:** read from the repo's own LICENSE file (raw file fetched, grant text checked), not the README or the GitHub badge. Where a repo bundles third-party assets, those licenses are listed too.
- **Allowed:** MIT, Apache-2.0, BSD, zlib, CC0, CC-BY. Excluded: GPL, LGPL, AGPL, NC, SA (including CC-BY-SA), unclear licenses, and ripped game assets.
- **4.7 status:** one of **Verified** (the repo or its release notes name 4.7, or a newer build, in a release, README or commit), **Likely** (4.x addon with recent commits but no explicit 4.7 statement), or **Unverified** (stale or no statement; needs a test before we rely on it). Godot itself: 4.7.2-stable was released 2026-08-18 (`godotengine/godot` releases).
- **Not tested by me:** I did not run any of these. "Verified" means the maintainers say so, not that I ran it on the box. The box's software renderer (lavapipe) covers low and medium only; anything heavy (terrain, clouds, grass) must be measured on Issac's GTX 1660 Ti (6 GB) for High.
- Dates are UTC converted to calendar days; "last commit" is the default branch tip.

## Compact table (picks)

| Category | Pick | Link | License (from LICENSE file) | 4.7 status | Why it fits |
|---|---|---|---|---|---|
| Terrain | Terrain3D | https://github.com/TokisanGames/Terrain3D | MIT (`LICENSE.txt`) | **Verified.** v1.1.0-stable (2026-10-30) "Supports Godot 4.5–4.8+". Last commit 2026-11-21 | Editable heightmap terrain, up to 32 textures, foliage instancing, wetness painting; v1.1.0 adds an ocean mesh with a default shader. Fits the Cedar Ridge outskirts and any hills. GDExtension, works with official builds |
| Scatter | ProtonScatter | https://github.com/HungryProton/scatter (mirror of codeberg.org/hungryproton/proton_scatter) | MIT (`LICENSE.md`) | **Likely.** Commit 2026-07-26 "fix compatibility issue with 4.7"; last commit 2026-09-27. Latest tagged release is old (4.0, 2023-10-23), so use the main branch | Non-destructive prop scattering (trees, rocks, street clutter, trash piles). Good for the "dense small town" and basement clutter |
| Road building | Road Generator | https://github.com/TheDuckCow/godot-road-generator | MIT (`LICENSE`) | **Verified.** 0.9.5 (2026-10-13) "Godot 4.4+, tested on 4.4 and 4.8 beta 7"; 0.9.2/0.9.3 "tested on 4.4 and 4.7 official builds" | Roads, intersections and lane-following traffic. Directly serves the open-city phase (bus, bike, car, scooter) |
| Vehicle physics | Godot-Easy-Vehicle-Physics | https://github.com/DAShoe1/Godot-Easy-Vehicle-Physics | MIT (`LICENSE`, © 2024 David Shoemaker, © 2021 Dechode) | **Unverified.** README "Godot 4.2 and above", project saved in 4.3, works with Godot Physics and Jolt. Last commit 2025-08-17, no releases | Raycast car with assists and an arcade preset (forgiving, keyboard-friendly), right for a beat-up car. Test on 4.7 first. Fallback: Godot's built-in `VehicleBody3D` |
| Vehicle physics (2nd) | Godot-Advanced-Vehicle (Dechode) | https://github.com/Dechode/Godot-Advanced-Vehicle | MIT (`LICENSE`) | **Unverified.** Project saved in 4.1. Last commit 2023-11-27 | More sim-like drivetrain; reference for tuning only. Stale |
| Cameras | Phantom Camera | https://github.com/ramokz/phantom-camera | MIT (`LICENSE`) | **Verified.** v0.12.1.1 (2026-12-02), README "Godot 4.4+"; v0.11.0.3 notes name a Godot 4.7.1 fix | Cinemachine-style follow, look-at, damping, priority blends. Fits the third-person Dive camera (3.8 m arm, fov 58), skate cam, film-a-line cam |
| Dialogue | Dialogue Manager | https://github.com/nathanhoad/godot_dialogue_manager | MIT (`LICENSE`) | **Verified.** v4.2.0 (2026-10-30) titled "for Godot 4.7"; last commit 2026-12-05 | Script-like branching dialogue with conditions and mutations that can read `kind_cold` and `rule_rebel`. Light, no heavy UI to fight our own |
| Dialogue (2nd) | Dialogic 2 | https://github.com/dialogic-godot/dialogic | MIT (`LICENSE`) | **Verified, but alpha.** 2.0-alpha-20 (2026-07-21) "fixes things that broke in Godot 4.7"; README requires 4.5+ | Visual-novel style timeline editor, portraits. Heavier; fits cutscenes if we want them, but still alpha |
| NPC behavior trees | LimboAI | https://github.com/limbonaut/limboai | MIT (`LICENSE.md`) | **Verified.** v1.8.0 (2026-06-19) "Support Godot 4.7"; v1.8.1 (2026-08-20) built on 4.7.2-stable. GDExtension needs no custom engine build; the C++ module does | Behavior trees plus state machines with an in-editor debugger. Good for Dive enemies (tells, phases) and town routines |
| NPC behavior trees (2nd) | Beehave | https://github.com/bitbrain/beehave | MIT (`LICENSE`) | **Verified.** v2.9.3 (2026-08-18) "compatible with latest Godot 4.7"; pure GDScript | Simple and scriptable on every platform (including web). Lower risk than LimboAI if we want zero native binaries |
| Needs / utility AI | **Build in-house** (reference: Pennycook/godot-utility-ai) | https://github.com/Pennycook/godot-utility-ai | MIT (`LICENSE`) | **Unverified.** Project saved in 4.2. Last commit 2024-04-21 | Needs plus object "advertisements" are small and must obey our no-follow rule. The existing `addons/agentic_npc` already has a needs/drives model with that rule built in. Use Pennycook's repo as a design reference only |
| Skate / board | **Build in-house** (reference: 3deric/GodotSkate) | https://github.com/3deric/GodotSkate | MIT (`LICENSE`, © 2024 Eric Schubert) | **Verified for 4.5 only.** README "compatible with Godot 4.5"; last commit 2026-08-24; a game project, not an addon | `player.gd` already has the board, ollie, grinds, manuals and bails. Read their grind and trick code for ideas; don't import |
| Ragdoll | Godot built-in `PhysicalBoneSimulator3D` / `PhysicalBone3D` | https://github.com/godotengine/godot (engine) | MIT (`LICENSE.txt`) | **Verified.** It is the engine: 4.7.2-stable (2026-08-18) | Needs no extra addon. Skate bails, Dive de-res knock-down and slapstick. Works with the MakeHuman rig |
| Ragdoll (2nd, optional) | Active Ragdoll | https://github.com/DanilKhmyrov/godot-active-ragdoll | MIT (`LICENSE`, © 2026 Danil Khmyrov) | **Likely.** README "Godot 4.4+, Jolt or Godot Physics". v0.2.0 (2026-11-05). Brand new, 9 stars | Hit reactions, stagger, get-up for any humanoid skeleton. Try only if the built-in version feels stiff. Young project, treat as experimental |
| Human models | MPFB2 (Blender add-on, **tool only**) | https://github.com/makehumancommunity/mpfb2 | Code **GPLv3**; bundled assets **CC0 1.0** (`LICENSE.md` sections B, C, D; `LICENSE.ASSETS.md`) | n/a (Blender 4.2+). v2.0.18 (2026-10-11), last commit 2026-12-05 | See the MPFB section below. The add-on is never shipped. Output meshes and rigs are CC0 per the MakeHuman team's stated license. Our current Jules, Mara and Theo already use the MakeHuman game-engine rig |
| Animation library | Quaternius Universal Animation Library 1 and 2 | https://quaternius.com/packs/universalanimationlibrary.html and https://quaternius.itch.io/universal-animation-library-2 | **CC0** (stated on the official pack pages; there is no repo LICENSE file) | n/a (glTF/FBX clips). UAL2 v2.2 (2026-09-28); pages say tested in Godot | 120+ and 130+ clips on one humanoid rig, including 3 and 4 hit sword combos, parkour and 8-way locomotion. Retargets to our rig with Godot's BoneMap. Needs Issac's OK as an animation library (see open questions) |
| Textures / HDRI | Poly Haven | https://polyhaven.com/license | **CC0** (stated on the site license page) | n/a | PBR materials, HDRIs, props with no credit needed. Fits the realistic look |
| Textures | ambientCG | https://docs.ambientcg.com/license/ | **CC0 1.0** (stated on the site license page) | n/a | PBR surfaces; Terrain3D's own demo uses them |
| Inventory / loot (bonus) | GLoot | https://github.com/peter-kish/gloot | MIT (`LICENSE`) | **Verified.** v3.0.2 (2026-07-05) "Update to Godot 4.7"; README "4.4 and newer" | Grid inventories for Dive loot and basement furniture/materials |

## Optional outdoors extras (all allowed, none required)

| Pick | Link | License (LICENSE file) | 4.7 status | Note |
|---|---|---|---|---|
| Sky3D | https://github.com/TokisanGames/Sky3D | MIT (`LICENSE.txt`, also © 2021 J. Cuéllar). **Bundled star texture `Milkyway.jpg` is CC BY 4.0 (ESO/S. Brunier): credit it.** Moon map is MIT | **Likely.** v2.1.0 (2026-05-19) "Supports Godot 4.3+"; last commit 2026-12-05 | We already have a custom sky and fixed clock in `day_night.gd`. Only worth it if we want a real star field and moon. Check `addons/sky_3d/assets/thirdparty` before shipping |
| SunshineClouds2 | https://github.com/Bonkahe/SunshineClouds2 | MIT (`LICENSE`) | **Likely.** README "Godot 4.4+"; merged PR #37 `godot-4.7-camera-fix` (2026-09-06) | Volumetric clouds are costly. High tier only, and measure on the 1660 Ti before adopting |
| GodotGrass | https://github.com/2Retr0/GodotGrass | MIT (`LICENSE`) | **Unverified.** Project saved in 4.3; last commit 2024-08-16 | Per-blade grass. Beautiful but stale, and heavy for a 6 GB card. Alternative: Terrain3D's example particle grass (in the v1.1.0 notes) or our own multimesh grass |
| godot-demo-projects | https://github.com/godotengine/godot-demo-projects | MIT (`LICENSE.md`) | **Verified.** Release `4.7-6ad6167` (2026-07-07) | Reference for official 4.7 techniques. Individual demos may bundle assets under their own licenses: check per demo before reusing art |
| godot-motion-matching | https://github.com/GuilhermeGSousa/godot-motion-matching | MIT (`LICENSE.md`) | **Unverified.** README "Godot 4.4"; C++ GDExtension built from source (godot-cpp submodule); last commit 2026-11-10 | Motion matching would be the biggest realism jump for locomotion, but it needs lots of clips and a build step. Later, and it depends on the mocap question |

## Notes on the sensitive picks

### Human models: MPFB2 (verified from its LICENSE.md)

- `LICENSE.md` section B: the **source code is GPLv3**. Section C: the bundled assets (base mesh, targets, textures, clothes, rigs, poses) are **CC0 1.0** (`LICENSE.ASSETS.md`). Section D: the MakeHuman team's stated opinion is that output (FBX, OBJ, DAE, saved models, renders) contains no program logic, and they make no claim over it.
- Our rule: the add-on and its code live in `art-work/vendor` and **never ship**; only exported meshes, rigs and textures do. Use only the add-on's bundled system assets. **Community-contributed clothes or hair downloaded separately carry their own licenses (some are CC-BY or SA): check each one before use.**
- This is a statement from the MakeHuman team, not legal advice. It is also the same pipeline that made the current 55-bone Jules rig, so it adds no new risk for Jules, Mara or Theo. Any new extra characters built this way still go through Issac's approval.

### Animation and mocap

- Quaternius's Universal Animation Library is CC0 and hand-keyed (not mocap), and it contains the sword combos we want for Dive melee and parkour. It is the only animation set I could verify under an allowed license today. Retarget through Godot's BoneMap onto the MakeHuman rig; reviewers note stylized proportions and some bent upper-chest bones, so budget polish time.
- **Mixamo (Adobe):** not on the allowed license list. Its FAQ allows use in games and forbids redistributing raw character or animation files, and it forbids use for training machine-learning models. Flagged for **Issac's decision**; not picked.
- No mocap dataset was verified under an allowed license. Large research datasets are usually non-commercial or custom-licensed; none is picked and none should be assumed free.

## Rejected, and why

| Candidate | Reason |
|---|---|
| GDQuest third-person controller art (`gdquest-demos/godot-4-3d-third-person-controller`) | Repo `LICENSE`: code MIT, art **CC-BY-NC-SA 4.0** (NC and SA excluded). The GDQuest blog page says "CC-By 4.0", which conflicts with the repo, so the art is excluded entirely. Code alone would be allowed, but it adds nothing over our own `player.gd` |
| ssebs/moto-player-controller-godot | **AGPL-3.0** (`LICENSE`) |
| ShadowBlip/godot-opensd | GPLv3+ per its README (and a Linux Steam Deck driver, irrelevant) |
| MPFB2 / MakeHuman application **code** | GPLv3 (MPFB2) and AGPL (the MakeHuman app, as described in MPFB's `LICENSE.md`). Use as a Blender/art tool only; never bundle |
| Platinguin/Godot-Water-Shader-Prototype | MIT, but the project is `config_version=4` (a Godot 3 project) and untouched since 2020-06-03. Use Terrain3D's ocean mesh or our own shader instead |
| Kurtzmusch/kv-vehicle | Code MIT, meshes CC0, icons CC-BY 3.0 (all allowed, GitHub shows it as "Other" because the file mixes three licenses). Not picked: last commit 2024-04-23 and a 24-star project. Fine as a reference |
| jreo03/g-rcp2 (VitaVehicle) | MIT, but the last commit is 2022-11-24 on a beta branch |
| JarkkoPar/Utility_AI_GDExtension | MIT, but v1.6 is from 2024-01-23 and ships Windows and Linux binaries only. 4.7 unverified |
| gamespice-platform/player-controller | MIT and says "Needs Godot 4.7 or newer", but it is days old with 15 stars; not vetted. Watch only |
| Mixamo | Not an allowed license; flagged for Issac (see above) |
| Anything ripped from games, asset stores with "personal use only" terms, or Sketchfab models without a clear CC0/CC-BY label | Excluded by rule |

## Build it in-house where nothing fits

| Need | Plan |
|---|---|
| Needs and utility AI (energy, hunger, social, fun) | Small `Needs` class in GDScript: decaying 0 to 100 values, objects that advertise what they restore, and a scoring step that picks among places already on an NPC's schedule. Never a "seek Jules" goal. Build on `addons/agentic_npc` |
| Skate controller | Extend the existing board code in `player.gd` (ollie, grind, manual, bail already exist): flick tricks, a trick scorer, spots, bail ragdoll, and a clip recorder |
| Heat / security system | A heat meter, a few security NPC states on LimboAI or Beehave, and a cooldown timer. No addon needed |
| Basement home | The data-driven room/condition/comfort model from `docs/research/basement_home_system_spec.md`; GLoot can hold materials and furniture |
| Film-a-line replay | A ring buffer of the player's transform and animation state, replayed with a Phantom Camera cut. No addon needed |

## What I could not verify

- No pick was run on Godot 4.7 by me. "Verified" always means the maintainers' own release notes, README or commits.
- ProtonScatter has no 4.7 release tag; the only evidence is its 2026-07-26 commit message. Vehicle addons (Easy Vehicle Physics, Advanced Vehicle) have no 4.7 statement.
- Whether Terrain3D, SunshineClouds2 or GodotGrass hold frame rate on a GTX 1660 Ti at 1080p is unmeasured. The box can't test High.
- The MakeHuman team's CC0 statement is their own license text. I did not check the licenses of individual community assets, and I did not find a verified CC0 mocap dataset.

## Questions for Issac (license approvals)

1. May we use Quaternius's CC0 Universal Animation Library (sword combos, parkour) and retarget it to our MakeHuman rig?
2. Mixamo: allowed, or rejected? (Its terms forbid redistributing raw files and ML training use; not on the allowed list.)
3. May we author extra realistic characters in MPFB2 with only its bundled CC0 assets (add-on kept in `art-work/vendor`, never shipped)?
4. Is any mocap source wanted at all? None is verified yet. Without one, motion matching stays off the table.
5. OK to credit CC-BY items (Sky3D's star texture is CC BY 4.0) in the game's credits if we use them?
