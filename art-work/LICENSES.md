# Licenses for everything in art-work/ (Graphy 2)

Rule: only original work or free, openly licensed sources (CC0 first). Each file gets a row **before**
Gamer Grok brings it into the game. Fable, Bully, Mirror's Edge, PANLINE, Skate, The Sims and Project
Zomboid are written mood references only. No assets, names or logos come from them.

| File / folder | What it is | Source | License |
|---|---|---|---|
| `ART_DIRECTION.md`, `ART_PUNCH_LIST.md`, `LICENSES.md` | Docs | Written by Graphy 2 | Ours (project) |
| `proposed_for_gamer_grok/v6_art_pass.patch` | Proposed code and shader changes | Written by Graphy 2 | Ours (project) |
| `proposed_for_gamer_grok/files/scripts/art_direction.gd` | Palette, lighting moods, colour-grade lookup built in code, scale and physics numbers | Written by Graphy 2 | Ours (project) |
| `proposed_for_gamer_grok/files/shaders/town_water.gdshader` | Procedural harbour water | Written by Graphy 2 | Ours (project) |
| `proposed_for_gamer_grok/files/tools/scale_audit.py`, `files/docs/*.md` | Scale checker and its report | Written by Graphy 2 | Ours (project) |
| `JULES_OUTFIT_SHEET.png`, `characters/*.png` | Jules outfit sheet and single views and costumes | Drawn in code by Graphy 2 (`src/*.py`, Python + Pillow). No outside images | Ours (project) |
| `posters/*.png` (13 signs, posters and boards, including the room 'ZEUS: Chief Lightning Officer' portrait) and `posters/CONTACT_SHEET.png` | Themed jokes plus three quiet pieces | Drawn in code by Graphy 2 (`src/posters_*.py`). All shapes and the paper and grain are generated. No outside images or photos | Ours (project) |
| `src/*.py` | The scripts that draw all of the above | Written by Graphy 2 | Ours (project) |
| `ART_DIRECTION.md` section 0A | Tone section built on `docs/research/darkness_tone_guide.md` (Peyton) | Written by Graphy 2 from Peyton's guide | Ours (project) |
| `../screenshots-art/*.png` | Before and after captures of our own game | Rendered from the project | Ours (project) |
| `notes/` | Run logs | Ours | Ours |
| `characters/3d/jules.glb`, `jules_build.blend`, `characters/3d/textures/*` | 3D Jules: body, face shape keys, rig, clothes, eyes, brows | Body mesh, rig and facial expression units from **MakeHuman / MPFB 2** system data (base mesh hm08, targets, "game_engine" rig), which the MakeHuman team released as **CC0** (Sept 2020). Shaping, clothes, cap, backpack, eyes, brows, textures and all shape-key mixes are ours (`src/char3d/*.py`). | CC0 base + ours (project) |
| `characters/3d/jules.glb` animations `jules_idle/walk/run/skate_push`, `vendor/cmu_bvh/*.bvh` | v2 body animation (mocap retargeted by `src/char3d/s10_anim.py`) | **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu), BVH conversion by Bruce Hahne (cgspeed), downloaded from github.com/una-dinosauria/cmu-mocap. Clips 137_28, 82_11, 09_01, 134_10 used (82_08, 134_02, 134_12, 02_03, 16_35 downloaded, not used). `vendor/cmu_bvh/READMEFIRST.txt`: "CMU places no restrictions on the use of the original dataset, and I (Bruce) place no additional restrictions." CMU asks for credit: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Put that line in the game credits. | Free use, no restrictions (credit line requested) |
| `characters/3d/jules_build_v2.blend`, v2 hair cards, brow strands, face sculpt, folds, shoes; `characters/3d/textures/jules_hair_cards_rgba.png`, `jules_brow_strand_rgba.png` | 3D Jules v2 | Made by Graphy 2 in code (`src/char3d/s7*`, `s8_hair.py`, `gen_hair_textures.py`, `s9*`, `s4b_export_v2.py`, `s12_glb_alpha_fix.py`) on the CC0 MakeHuman base above. No outside textures or scans | CC0 base + ours (project) |
| `characters/renders/JULES_3D_BEFORE_AFTER.png`, `jules_walk_cycle.mp4`, `jules_walk_cycle.gif`, `characters/renders/v1_before/`, `characters/3d/v1_before/` | v1 vs v2 renders, walk loop, and the kept v1 files | Rendered in Blender Cycles from the files above | Ours (project) |
| `characters/3d/jules.glb` (v3), `jules_build_v3.blend`, `characters/3d/textures/jules_face_*.png`, `jules_hair_cards_rgba/normal/flow.png`, `jules_skateboard.glb/.json` | 3D Jules v3: 2K face texture set (albedo, normal, roughness, SSS/redness), strand hair texture + flow map, foot-locked clips, relaxed idle, skateboard | Made by Graphy 2 in code (`src/char3d/s10_anim.py` v3, `s14_skateboard.py`, `s15_face_texture.py`, `s16_hair_mat_v3.py`, `gen_hair_textures_v3.py`, `hair_edge_fade.py`, `s4c_export_v3.py`) on the CC0 MakeHuman base. The board is our own model (no brand, no graphics). No outside textures or scans | CC0 base + ours (project) |
| `jules_idle_relaxed` and `mara_*` clips, `vendor/cmu_bvh/40_10.bvh` (+ `140_06`, `140_07`, `111_28`, `77_02` downloaded, not used) | v3 relaxed idle (CMU 40_10 "wait for bus", 1–6 s); Mara uses the same 5 CMU clips as Jules | **CMU Graphics Lab Motion Capture Database**, cgspeed BVH conversion, same terms and credit line as the row above | Free use, no restrictions (credit line requested) |
| `characters/3d/mara.glb`, `mara_glb_info.json`, `mara_build.blend`, `mara_skateboard.glb/.json`, `characters/3d/textures/mara_*.png`, `characters/renders/mara/*`, `characters/renders/MARA_*` | 3D Mara v1 (cafe worker): body, face shapes, rig, clothes, apron, hair cards + bun, textures, renders | Body mesh, rig and facial expression units (caucasian set) from **MakeHuman / MPFB 2** system data, **CC0**. Design, shaping, clothes, apron, hair, eyes, brows, textures and shape-key mixes are ours (`src/char3d/s2m_build_mara.py`, `s7m_sculpt_mara.py`, `s8m_hair_mara.py`, `gen_textures_mara.py`, `runfor.py`, `s2m_fix_*.py`, `s7c/s7d/s7e_*.py`). Colours follow Gamer Grok's `npc_roster.gd` entry, toned down | CC0 base + ours (project) |
| `characters/3d/theo.glb`, `theo_glb_info.json`, `theo_build.blend`, `characters/3d/textures/theo_*.png`, `characters/renders/theo/*`, `characters/renders/THEO_*` | 3D Theo* v1 (landing bard, PEYTON TO REVIEW): body, face shapes, rig, clothes, long hair cards, gold wrist cord and laces, textures, renders | Body mesh, rig and facial expression units from **MakeHuman / MPFB 2** system data, **CC0**. Design, shaping, clothes, hair generator (`s8t_hair_theo.py`), eyes, brows, textures and shape-key mixes are ours (`src/char3d/s2t_build_theo.py`, `s7t_sculpt_theo.py`, `s9t_folds_theo.py`, `s9t_laces_theo.py`, `gen_textures_theo.py`, `build_theo.sh`). Clips are the same CMU takes as Jules/Mara (credit line above). No outside textures or scans. | CC0 base + ours (project) |
| `characters/renders/JULES_3D_BEFORE_AFTER_V3.png`, `characters/renders/closeup_face.png`, `characters/renders/v2_before/`, `characters/3d/v2_before/`, `proposed_for_gamer_grok/characters_3d/ingame_check/GODOT_V3_SHEET_*.png`, `shots/` | v2 vs v3 sheet, kept v2 files, Godot 4.7 check shots | Rendered in Blender Cycles / Godot 4.7.2 from the files above | Ours (project) |
| `characters/renders/*.png` | Turnaround, expression sheet, hero render | Rendered in Blender Cycles from the files above | Ours (project) |
| `vendor/mpfb-2.0.18.zip`, `vendor/mpfb_src/` | MPFB 2 Blender add-on (tool only, used to build the body) | makehumancommunity.org / extensions.blender.org | Add-on **code is GPL-3**. It is a tool, **not shipped** in the game. Only its CC0 data output goes into `jules.glb`. Don't copy the add-on code into godot_slice. |
| `src/char3d/*.py`, `src/city/*.py` | Build, render, export and texture scripts | Written by Graphy 2 | Ours (project) |
| `proposed_for_gamer_grok/characters_3d/*`, `proposed_for_gamer_grok/fidelity_push/*` | Handoffs, face driver script, wet road shader | Written by Graphy 2 | Ours (project) |
| `city/textures_2k/asphalt_02/` | Road PBR set 2K | Poly Haven, "Asphalt 02", Rob Tuytel | CC0 |
| `city/textures_2k/concrete_pavement/` | Sidewalk PBR set 2K | Poly Haven, "Concrete Pavement", Charlotte Baglioni | CC0 |
| `city/textures_2k/red_brick_03/` | Brick PBR set 2K | Poly Haven, "Red Brick 03", Rob Tuytel | CC0 |
| `city/textures_2k/white_stucco_02/` | Stucco PBR set 2K | Poly Haven, "White Stucco 02", Dimitrios Savva | CC0 |
| `city/textures_2k/painted_metal_shutter/` | Metal shutter PBR set 2K | Poly Haven, "Painted Metal Shutter", Dario Barresi, Rico Cilliers, Charlotte Baglioni | CC0 |
| `city/textures_2k/asphalt_02_wet/`, `storefront_glass/`, `city/decals/`, `city/CITY_TEXTURES_CONTACT.png` | Wet road, glass, decals | Ours (procedural; the wet road is made from the CC0 asphalt_02) | Ours (project) |

## Fonts baked into the PNGs (text is part of the pictures; the font files are not shipped)
Checked in each font file's own license field on this box. If Gamer Grok uses any of these fonts as live text in the game, ship the font file with its license text.

| Font | Used for | License |
|---|---|---|
| Fraunces | titles on the outfit sheet, "We deliver. Eventually." and similar | SIL Open Font License 1.1 |
| Sen | labels, small print | SIL OFL 1.1 |
| Cinzel | Zeus mural, Joust night, Quest Board title | SIL OFL 1.1 |
| Bangers | big comic titles (ZEUS, ATLAS, HERMES EXPRESS, JOUST NIGHT, ROCKET RIDE, quest notes) | SIL OFL 1.1 |
| Caveat | handwriting (Name Log, margin notes, chalkboard) | SIL OFL 1.1 |
| Patrick Hand | quest-board note text | SIL OFL 1.1 |
| Bebas Neue | HARBOR TRANSIT | SIL OFL 1.1 |
| Courier Prime | hex codes on the outfit sheet, record numbers | SIL OFL 1.1 |
| Permanent Marker | "Name Log" and "TODAY" headings, reward lines | Apache License 2.0 |
| Special Elite | typewriter text on the printed write-up and the RECORD stamp | Apache License 2.0 |
| Fredoka | loaded by the helper but not used in any shipped picture yet | SIL OFL 1.1 |

The SIL OFL allows use and embedding in games and pictures. The Apache 2.0 license allows the same. Neither lets us sell the font by itself.

## Props (Dec 4, evening): Mara's cafe set and the dorm rig corner
All files under `art-work/props/` (`cafe/*.glb`, `dorm/*.glb`, `*.json`, `rig_slots.json`, `ghost_outline.gdshader`, `textures/`, `renders/`) and their scripts in `art-work/src/props/` are **our own work**, free to use in the game, no attribution needed.
- **Models:** built from scratch in Blender 5.3 by `src/props/plib.py`, `cafe_props.py`, `dorm_small.py`, `dorm_big.py`. Real-world sizes come from the maker pages listed in `/workspace/dorm-sim-assets/HANDOFF.md` (facts, not art). Where a size is not published it is a labelled estimate. No maker logo, no product photo, no traced outline.
- **Textures:** generated by `src/props/gen_prop_textures.py` (numpy + Pillow noise, stripes, plain label text). Not derived from any photo, not from `dorm-sim-assets/images` or `reference`, and **never from `room-reference-photos`**.
- **Label font:** DejaVu Sans / Bold (Bitstream Vera licence, free to use and embed) for the plain words on the menu card, boxes and part stickers.
- **Ghost shader:** `props/ghost_outline.gdshader` is our own short shader (fresnel glow); no third-party shader code.
- **Scratch Godot checks:** `props_check.gd`, `cafe_scale.gd`, `rig_assembly.gd` are our own code and are not game code. They loaded `mara.glb` (our own, see the Mara v1 section) for the scale shot.
- **Maker photos:** looked at for shape and colour only, never copied into `art-work/`. They are not licensed for redistribution (see below).

## Not allowed in art-work/ or the game
- `/workspace/dorm-sim-assets/images/` and `reference/`: maker and store product photos. `SOURCES.md` says they are **not licensed for redistribution**. They're modelling reference only, and our props get our own models with no logos.
- `/workspace/room-reference-photos/`: Issac's private room photos (one shows his face). Reference only. Never copy or publish them.

## Approved sources for later assets (check each file's page when downloading)
- Poly Haven (polyhaven.com): textures, HDRIs, models. CC0.
- ambientCG (ambientcg.com): textures. CC0.
- Kenney (kenney.nl): models and UI. CC0.
- Quaternius (quaternius.com): low-poly models. CC0.
- MakeHuman / MPFB 2 system data (base mesh, targets, rigs): CC0. Their add-on code is GPL (tool only).

## Quiet props and mountain backdrop (Dec 4, evening)
- `props/quiet/` (carved bird, notebooks): our own Blender models. The notebook cover, page and label textures are our own procedural art (numpy + Pillow); the right page is our own Name Log poster (`posters/quiet_name_log_page_1024x1408.png`).
- Label handwriting font on `notebook_label.png`: Caveat, SIL Open Font License 1.1 (the font is only used to draw the word "names" into our own PNG).
- `backdrops/mountains_*.png` and `*_rim_*.png`: our own procedural art (`src/mountains.py`, numpy + Pillow). No photo or outside image is used.

## Hobby props, shop-window cards, and the mountain banding fix (Dec 4, evening)
- `props/hobby/` (two guitar cases, a STORMFRONT practice amp, a stack of five work caps, a knight figurine, three model-kit boxes, a built Starhawk on a stand): our own Blender models (`src/props/hobby_props.py`). Textures in `props/textures/` (tolex, tweed, amp grille and plate, Night Owl Diner cap logo, kit-box art) are our own procedural art (`src/props/gen_hobby_textures.py`). The amp brand name "STORMFRONT" and the Night Owl Diner owl badge are original. Fonts on those textures: Bangers, Cinzel, Sen (all SIL OFL 1.1, already listed above; baked into the PNGs only).
- `posters/poster_zeus_chief_lightning_officer_1024x1408.png`: our own portrait of the same Zeus character as the laundromat mural (`src/hobby_zeus_poster.py`). No outside images.
- `city/interiors/interior_*.png` (laundromat, cafe, arcade, noodle bar, 1024×512) and `INTERIORS_SHEET.png`: our own painted shop-window cards (`src/interiors.py`, Pillow + numpy). Fonts: Bangers, Cinzel, Sen (SIL OFL 1.1, baked in). The espresso machine plate says "HEPHAESTUS" (our own joke name). `city/interiors/interior_card.gdshader` is our own short unshaded + optional parallax shader.
- `backdrops/mountains_*.png`: still our own procedural art (`src/mountains.py`). The far-layer vertical banding (slope-shading cusps from `abs(sin)` ridges) was fixed the evening of Dec 4 by wrapping a blur on the ridge and on the slope before shading. No photo is used.

## Reference research (Dec 5, 2026)
- `research/REFERENCE_LOOKS.md`, `research/palette_audit.py`, `research/screenshot_check.py`: written by Graphy 2. Links and short quotes only, each with its source. **No images, art, text blocks or data from Bully, Fable, Mirror's Edge, GTA, Final Fantasy or The Sims are saved in the repo.** The scripts read only our own `proposed_for_gamer_grok/` palette and our own `screenshots-art/` captures. License: ours (project).
- `ART_DIRECTION.md` §16 and `ART_PUNCH_LIST.md` items 20–37: written by Graphy 2 from that research. License: ours (project).
- Backups of the two docs from just before this edit: `research/.ART_DIRECTION.bak-before-16`, `research/.ART_PUNCH_LIST.bak-before-20`.


## Dec 5, 2026 additions (Graphy 2)
No new third-party sources. New generated files (inspect-view wood/cloth/page textures, route-colour strips, six Mill Square interior cards) are our own procedural art from code (numpy + Pillow). Caveat (SIL OFL 1.1) again only draws the word "names" into `props/textures/nb_label_1k.png`. The inspect-view page art reuses our own `posters/quiet_name_log_page_1024x1408.png`. Fonts used on the new interior cards come from the already logged Google Fonts set (Bangers, Bebas Neue, Cinzel: SIL OFL 1.1).

## Dec 5, 2026, second batch (Graphy 2)
No new third-party sources. The three Jules event outfits (`characters/3d/costumes/`, `src/char3d/s17_*.py`) are our own procedural meshes skinned to the existing rig; their textures (`characters/3d/textures/outfits/`: bedsheet, foam, cuirass, shield face, suit weave) are generated from code (numpy + Pillow). Brow fill (`brow_fill.py`), the Mara fringe change and the caps-stack recolour are edits of our own files. The rig and base mesh remain MakeHuman/MPFB CC0 as listed above.
The gull (`props/gull/`, `src/gull.py`) is our own procedural model and animation; no third-party assets.

## Dec 5, 2026, movement and animation batch (Graphy 2, ~12:05 PM PT)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `characters/3d/{jules,mara,theo}.glb` clips `walk_brisk, jog, sprint, walk_start, walk_stop, run_stop, turn_l90, turn_r90, pivot_180, vault, jump, fidget_yawn, laugh, talk_explain, talk_angry`; `vendor/cmu_bvh/` new files 82_12, 35_17, 127_06, 82_08 (already had), 16_33, 127_05, 69_16, 69_18, 127_25, 16_05, 56_07, 13_14, 18_08, 18_10 (+ downloaded, not used: 16_08, 16_57, 104_06, 104_09, 36_02, 13_11, 40_07, 42_01, 77_05, 49_04, 91_12, 91_23, 07_12, 127_03, 127_04, 127_15, 127_21, 127_33, 141_01, 141_02, 141_03, 16_55) | Mocap retargeted by `src/char3d/s19_anim_extra.py` | **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu; "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."), BVH conversion by Bruce Hahne (cgspeed), downloaded from github.com/una-dinosauria/cmu-mocap | Free to use, no restrictions; credit line requested (same as above) |
| clips `grip_r, grip_l, zeus_raise, zeus_hold` (`src/char3d/s19_pose_clips.py`) | Keyframed poses | Our own | Ours |
| `proposed_for_gamer_grok/movement_animation/*` (proposal, `clip_speeds.json`, `locomotion_sample.gd`, check scripts, previews) | Proposal and measurements | Our own. Renders are of our own characters | Ours |
| `research/MOVEMENT_ANIMATION_RESEARCH_DEC5.md` | Cited research notes | Facts quoted from the cited articles, manuals and papers (Works Cited in the file). **No assets, names or logos** from Fable, Bully, Mirror's Edge, GTA or The Sims | Our text; written references only |

## Dec 5, 2026, Moving Day style test (Graphy 2)
`cutscenes/moving_day_test/` and `src/cutscenes/md_*.py`: Blender 5.3 blockouts + a numpy/Pillow paint-over. **No new third-party sources.** Reused, already logged: our own interior cards (`city/interiors/`), our own mountain backdrops, our own gull, the jules/mara/theo glbs (MakeHuman/MPFB CC0 base as listed above), and the CC0 Poly Haven textures already listed (asphalt_02, concrete_pavement, red_brick_03, white_stucco_02). The shop signs, ugly-couch fabric, toad insert, bubbles and facade grids are our own procedural art (`md_signs.py`, `md_lettering.py`). Fonts baked into the PNGs: Bangers, Patrick Hand, Sen, Special Elite, Cinzel, Bebas Neue (all SIL OFL 1.1). Webtoon/manhwa stills were read as reference only and nothing from them is in the repo. Krita was not available; Pillow/numpy used instead.

## Dec 5, 2026, Moving Day round 2 + Last Bus beat (Graphy 2)
**No new third-party sources.** Tool added to the pipeline: **Krita 6.0.5** (free software, GPL-3.0; already on the box as an extracted AppImage at `/workspace/gamedev/tools/krita/`, wrapper `/workspace/gamedev/bin/krita`), run headless under Xvfb to composite each panel's OpenRaster layer stack and export the final PNG plus a layered `.kra` (`src/cutscenes/md_krita.py`). The tool is not shipped in the repo; only our own output files are. New art in `cutscenes/moving_day_test/` (panels 2, 3, 4, 5, 7, new 6, face insets) and `cutscenes/last_bus_stop/` is our own Blender render + procedural paint-over of our own set, props and the jules/mara/theo glbs (MakeHuman/MPFB CC0 base, logged above). New procedural textures from `src/cutscenes/md_signs.py` (rider counter "000", last-bus timetable, Mara's basket tag) are our own Pillow drawings. New props (duffel bag, laundry basket, see-through bus interior) are our own geometry in `md_render.py`. Fonts baked into images: Bangers, Patrick Hand, Sen, Bebas Neue, Special Elite, Cinzel (SIL OFL 1.1, as above). Poly Haven CC0 textures reused as already logged (asphalt_02, concrete_pavement, red_brick_03, white_stucco_02). Webtoon/manhwa references were read only; nothing copied.

## Dec 5, 2026, core-loop visual notes (Graphy 2, ~2:50 PM PT)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` | Art notes for the daily-loop meters, Lampwell Threshold, enemies, and day-summary screen | Our own | Ours |
| `proposed_for_gamer_grok/core_loop_visuals/DAY_SUMMARY_MOCKUP.png` (`src/core_loop/day_summary_mockup.py`) | Phone UI mockup. Portraits are crops of our own Godot Forward+ checks (`proposed_for_gamer_grok/characters_3d/ingame_check/shots/v3_{jules,mara,theo}_face.png`) | Our own art. Fonts baked into the PNG: **Inter** (variable) and **IBM Plex Serif** / **IBM Plex Mono**, from the box Google Fonts set at `/usr/share/fonts/truetype/sand-box/google/` | Inter and IBM Plex: SIL Open Font License 1.1 |

## Dec 5, 2026, first-day looks pass: PBR materials and decals (Graphy 2, ~3:30 PM PT)
All **CC0 1.0** (public domain, no attribution required; credits given anyway). Downloaded at 1K to `art-work/materials/harbor_end/`. Nothing from any game. Full list with use and tiling in `proposed_for_gamer_grok/first_day_looks_pass/LOOKS_PASS_FIRST_DAY.md` section 2 and 3.

| File / folder | What it is | Source | License |
|---|---|---|---|
| `materials/harbor_end/concrete_floor_damaged_01/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Concrete Floor Damaged 01", Rob Tuytel, https://polyhaven.com/a/concrete_floor_damaged_01 | CC0 |
| `materials/harbor_end/concrete_floor_worn_001/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Concrete Floor Worn 001", Dimitrios Savva, Rico Cilliers, https://polyhaven.com/a/concrete_floor_worn_001 | CC0 |
| `materials/harbor_end/cotton_jersey/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Cotton Jersey", colormass, Rico Cilliers, https://polyhaven.com/a/cotton_jersey | CC0 |
| `materials/harbor_end/denim_fabric_03/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Denim Fabric 03", colormass, Rico Cilliers, https://polyhaven.com/a/denim_fabric_03 | CC0 |
| `materials/harbor_end/dirty_carpet/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Dirty Carpet", Rohit Seervi, https://polyhaven.com/a/dirty_carpet | CC0 |
| `materials/harbor_end/dry_mud_field_001/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Dry Mud Field 001", Rob Tuytel, Rico Cilliers, https://polyhaven.com/a/dry_mud_field_001 | CC0 |
| `materials/harbor_end/grass_path_3/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Grass Path 3", Rob Tuytel, https://polyhaven.com/a/grass_path_3 | CC0 |
| `materials/harbor_end/jogging_melange/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Jogging Melange", colormass, Rico Cilliers, https://polyhaven.com/a/jogging_melange | CC0 |
| `materials/harbor_end/leafy_grass/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Leafy Grass", Charlotte Baglioni, https://polyhaven.com/a/leafy_grass | CC0 |
| `materials/harbor_end/rectangular_parquet/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Rectangular Parquet", Jenelle van Heerden, Sergej Majboroda, https://polyhaven.com/a/rectangular_parquet | CC0 |
| `materials/harbor_end/roof_slates_03/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Roof Slates 03", Rob Tuytel, https://polyhaven.com/a/roof_slates_03 | CC0 |
| `materials/harbor_end/roof_tiles_14/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Roof Tiles 14", Rob Tuytel, https://polyhaven.com/a/roof_tiles_14 | CC0 |
| `materials/harbor_end/rough_linen/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Rough Linen", colormass, Rico Cilliers, https://polyhaven.com/a/rough_linen | CC0 |
| `materials/harbor_end/sparse_grass/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Sparse Grass", Amal Kumar, https://polyhaven.com/a/sparse_grass | CC0 |
| `materials/harbor_end/white_plaster_02/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "White Plaster 02", Rob Tuytel, https://polyhaven.com/a/white_plaster_02 | CC0 |
| `materials/harbor_end/withered_grass/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Withered Grass", Charlotte Baglioni, https://polyhaven.com/a/withered_grass | CC0 |
| `materials/harbor_end/wood_floor_deck/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Wood Floor Deck", Dimitrios Savva, https://polyhaven.com/a/wood_floor_deck | CC0 |
| `materials/harbor_end/wood_floor_worn/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Wood Floor Worn", Dimitrios Savva, https://polyhaven.com/a/wood_floor_worn | CC0 |
| `materials/harbor_end/wooden_planks/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Wooden Planks", Dario Barresi, Charlotte Baglioni, https://polyhaven.com/a/wooden_planks | CC0 |
| `materials/harbor_end/wool_boucle/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Wool Boucle", colormass, Rico Cilliers, https://polyhaven.com/a/wool_boucle | CC0 |
| `materials/harbor_end/worn_asphalt/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Worn Asphalt", Amal Kumar, https://polyhaven.com/a/worn_asphalt | CC0 |
| `materials/harbor_end/worn_brick_wall/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Worn Brick Wall", Amal Kumar, https://polyhaven.com/a/worn_brick_wall | CC0 |
| `materials/harbor_end/worn_corrugated_iron/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Worn Corrugated Iron", Jenelle van Heerden, Dimitrios Savva, https://polyhaven.com/a/worn_corrugated_iron | CC0 |
| `materials/harbor_end/worn_plaster_wall/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Worn Plaster Wall", Dimitrios Savva, https://polyhaven.com/a/worn_plaster_wall | CC0 |
| `materials/harbor_end/yellow_plaster_02/` | PBR set 1K (diffuse, normal GL, rough, ao) | Poly Haven, "Yellow Plaster 02", Rob Tuytel, https://polyhaven.com/a/yellow_plaster_02 | CC0 |
| `materials/harbor_end/decals/AsphaltDamage001/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Asphalt Damage 001", https://ambientcg.com/a/AsphaltDamage001 | CC0 |
| `materials/harbor_end/decals/ManholeCover009/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Manhole Cover 009", https://ambientcg.com/a/ManholeCover009 | CC0 |
| `materials/harbor_end/decals/ChewingGum001/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Chewing Gum 001", https://ambientcg.com/a/ChewingGum001 | CC0 |
| `materials/harbor_end/decals/Leaking004/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Leaking 004", https://ambientcg.com/a/Leaking004 | CC0 |
| `materials/harbor_end/decals/Leaking001/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Leaking 001", https://ambientcg.com/a/Leaking001 | CC0 |
| `materials/harbor_end/decals/PavingEdge002/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Paving Edge 002", https://ambientcg.com/a/PavingEdge002 | CC0 |
| `materials/harbor_end/decals/RoadLines007/` | Decal set 1K PNG (color, normal GL, opacity, rough/AO where present) | ambientCG, "Road Lines 007", https://ambientcg.com/a/RoadLines007 | CC0 |
| `proposed_for_gamer_grok/first_day_looks_pass/` (brief, `previews/*`) | Brief + mock renders. Mocks use the CC0 sets above, our own jules.glb and props, our own posters | Our own | Ours |

**Credits line:** "Textures: Poly Haven (polyhaven.com) and ambientCG (ambientcg.com), CC0." Individual authors are in each set's `<id>.json`.
`/workspace/room-reference-photos/` was not used or copied.

## Dec 5, 2026, Moving Day + Last Bus round 3 (Graphy 2)
No new third-party textures, models, fonts or tools. New in-game pictures are all our own: the driver's clipboard texture (`md_signs.py` → `clipboard.png`, tally marks + coffee ring drawn in Pillow, no names), the round wicker basket (Blender primitives), cut-in frames and sunbursts (`md_lettering.py`). Tools unchanged: Blender 5.3 (GPL, not shipped), Krita 6.0.5 (GPL, not shipped; `.kra` files are kept out of git by `art-work/cutscenes/.gitignore`). Fonts as logged above (SIL OFL). Webtoon / game stills named in the research brief were reference only and were not copied in.
- `research/DETROIT_ZOMBOID_DEC5.md`: written by Graphy 2, Sat Dec 5, 2026. Links and short quotes only, each with its source. Japanese Famitsu and IGN Japan lines are our translation, marked in the doc. **No images, art, UI, maps or data from Detroit: Become Human or Project Zomboid are saved in the repo.** License: ours (project).

## Dec 5, 2026, Lampwell Threshold kit, Dive enemies, wear masks (Graphy 2)
| Path | What | Source | License |
|---|---|---|---|
| `vendor/polyhaven/large_sandstone_blocks_01_*` (2K diff, nor_gl, rough, ao, disp) | Source scan, re-toned to our palette in `dive/lampwell/textures/block_*` | Poly Haven, "Large Sandstone Blocks 01", Rob Tuytel, https://polyhaven.com/a/large_sandstone_blocks_01 | CC0 |
| `vendor/polyhaven/white_sandstone_blocks_02_*` | Source scan, re-toned to `ashlar_*` | Poly Haven, "White Sandstone Blocks 02", Rob Tuytel, https://polyhaven.com/a/white_sandstone_blocks_02 | CC0 |
| `vendor/polyhaven/seaworn_stone_tiles_*` | Source scan, re-toned to `paving_*` | Poly Haven, "Seaworn Stone Tiles", Dimitrios Savva, https://polyhaven.com/a/seaworn_stone_tiles | CC0 |
| `dive/lampwell/textures/bronze_*`, `electrum_*`, `linen_teal_*`, `dive/enemies/textures/*` | Procedural textures made by `src/dive/tex_prep.py` (noise, no third-party images) | Our own | Ours |
| `dive/lampwell/*.glb`, `dive/enemies/*.glb`, `shaders/*.gdshader` | Modelled and rigged in Blender by `src/dive/*.py` | Our own | Ours |
| `characters/3d/textures/wear/*.png` | Wear masks rasterised from Jules's own UVs and noise | Our own | Ours |
| `jules.glb` meter clips (`jules_meter_*`) | Hand-keyed pose offsets by `src/char3d/s21_meter_poses.py` | Our own | Ours |
No other third-party assets. Blender is a tool only. `/workspace/room-reference-photos/` was not used or copied.

## Dec 9, 2026, control-facing UI: prompts, HUD, Controls screens, glyphs (Graphy 2)
| Path | What | Source | License |
|---|---|---|---|
| Fredoka (variable), `Fredoka-VariableFont_wdth,wght.ttf` | Prompt verbs, HUD "Day N", tab labels, button text. Now used in shipped-style mockups | Google Fonts, https://fonts.google.com/specimen/Fredoka (box copy under `/usr/share/fonts/truetype/sand-box/google/Fredoka/`) | SIL OFL 1.1 |
| Inter (variable) | Values, target lines, Controls screen body; also the letters in the key glyphs, converted to outlines in the SVGs | Google Fonts, Rasmus Andersson | SIL OFL 1.1 (already listed; outlines derived from it are covered by the OFL) |
| IBM Plex Serif (Medium, Italic) and IBM Plex Mono (Medium) | Screen titles, choice echo, Dive timer | Google Fonts, IBM | SIL OFL 1.1 (already listed) |
| `ui/controls/glyphs/svg|png/*` (121 glyphs plus 18 `icon_*`), `src/ui/controls/glyphs.py`, `icons.py` | Keycaps, Xbox-style and PlayStation-style button glyphs, mouse, touch, badges, UI icons. Drawn by us from generic shapes and letters; not traced from or copied from any console maker's artwork | Our own | Ours |
| `ui/controls/mockups/*.png`, `glyph_sheet_*.png` (`src/ui/controls/*.py`) | UI mockups and glyph sheets, drawn with PIL | Our own | Ours |
| `src/ui/controls/backdrops/lw_ui_*.png` | Lampwell court backdrops, our own Godot Forward+ renders of our own kit | Our own | Ours |
| Town backdrops in mockups 01, 04, 06 to 09 | Upscaled copies of our own game screenshots (`screenshots-art/05_*`, `09_*`) as placeholders | Our own | Ours |
No other third-party assets. `/workspace/room-reference-photos/` was not used or copied.

## Dec 9, 2026: new character Gus* (Graphy 2, ~12:05 PM PT)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `characters/3d/gus.glb`, `gus_glb_info.json`, `gus_build.blend`, `characters/3d/textures/gus_*.png`, `characters/renders/gus/*`, `studio/handoff/gamer-grok/gus/*` | 3D Gus* v1 (the last-bus driver, PEYTON TO REVIEW): body, 38 face shapes, 55-bone rig, clothes, cap, mustache, watch, textures, renders, sheets, palette, spec | Body mesh, "game_engine" rig, macro/face targets and expression units from **MakeHuman / MPFB 2** system data, **CC0** (MPFB is a tool only, as above). Design, shaping, clothes, cap, visor, braid, brass pin, mustache, watch, eyes, brows, textures and shape-key mixes are ours (`src/char3d/s2g_build_gus.py` made by `_gus/mk_s2g.py` from `_gus/*_block.py`, `s7g_sculpt_gus.py`, `s7c_skin_rough_gus.py`, `s5g_sole_colour.py`, `gen_textures_gus.py`, `build_gus.sh`, `_gus/export_gus.sh`, `_gus/palette_gus.py`, `_gus/sheets_gus.py`). Character concept from our own docs (`docs/writing/*`, lore bible). **No photo of anyone was used; `/workspace/room-reference-photos` was not used.** | CC0 base + ours (project) |
| `gus.glb` clips `gus_idle`, `gus_idle_relaxed`, `gus_walk`, `gus_run` | Mocap retargeted by `src/char3d/s10_anim.py` (CMU 137_28, 40_10, 82_11, 09_01) | **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu; "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."), BVH by Bruce Hahne (cgspeed) | Free to use, no restrictions; credit line requested |
| `studio/handoff/gamer-grok/gus/GUS_MATERIALS_SPEC.md`: **spec references only, not downloaded** | Optional High-tier detail maps | Poly Haven (colormass, Rico Cilliers): Stretch Poplin https://polyhaven.com/a/stretch_poplin, Knitted Fleece https://polyhaven.com/a/knitted_fleece, Poly Wool Herringbone https://polyhaven.com/a/poly_wool_herringbone. ambientCG: Leather026 https://ambientcg.com/a/Leather026, Fabric034 https://ambientcg.com/a/Fabric034, Plastic006 https://ambientcg.com/a/Plastic006, Metal048A https://ambientcg.com/a/Metal048A, Metal009 https://ambientcg.com/a/Metal009 | CC0 (add a files row if any are downloaded) |

## Dec 9, 2026: round 4 (Graphy 2, Moving Day branches, sit action, micro-loops)
No new outside assets. `art-work/cutscenes/anim/{mara,jules,theo}_sit_flop.glb` are exports of our own rig and a hand-keyframed FK action (no mocap, no third-party motion); meshes are the existing project characters. Panels and loop frames are Blender/PIL renders from project-owned scenes; webtoon stills were reference only and not copied.

## Dec 9, 2026: world / skate / trails research + Issaquah terrain study (Graphy 2, ~12:45 PM PT)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `research/WORLD_ART_SKATE_TRAILS_DEC9.md` | Cited research (Fable 2/new Fable, Bully 1/2, THPS animation, KCD terrain, Issaquah) | Our writing; links only, no images copied | Ours |
| `research/issaquah_topo/topo_analysis.py` | Analysis script | Our own | Ours |
| `research/issaquah_topo/data/issaquah_3dep_10m_utm10n.tif`, `issaquah_heightmap_10m.r16/.json` | Elevation, ~10.1 m, 18.3 × 18.0 km around Issaquah, WA | **USGS 3D Elevation Program (3DEP)**, 3DEPElevation ImageServer | **Public domain** (U.S. Government work). Credit appreciated: "USGS 3DEP" |
| `research/issaquah_topo/data/nlcd2021_issaquah.png` | Land-cover classes (forest, developed, wetland, water) | **USGS / MRLC NLCD 2021** WMS | **Public domain** |
| `research/issaquah_topo/data/osm_issaquah.json` | Roads, trails, streams, land use (Overpass extract, 9 Dec 2026) | **OpenStreetMap** | **ODbL 1.0**. Credit "© OpenStreetMap contributors". Analysis/reference only. Do not ship this file or a database derived from it in the game without keeping it ODbL |
| `research/issaquah_topo/issaquah_topo_map.png`, `issaquah_profiles.png`, `issaquah_stats.json` | Our map, profiles and statistics from the above | Derived from USGS (PD) + OSM (ODbL) | Ours, with the credit line on the map: "USGS 3DEP & NLCD 2021 (public domain); streams/roads/trails © OpenStreetMap contributors, ODbL" |
| Tools referenced (not bundled) | Terrain3D 1.1.0 (Godot plugin), QGIS, Blender | TokisanGames; QGIS.org; Blender Foundation | MIT; GPL; GPL |
The final game map will be fictional, compressed and re-graded. We copy no real place names or buildings.

## Dec 9, 2026: World Graphics Kit (Graphy 2, ~2:20 PM PT), `art-work/world_kit/` (handoff copy in `studio/handoff/codet/world_graphics_kit/`)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `world_kit/terrain/valley_heightmap.r16`, `terrain_valley.glb`, `water.glb`, masks, moisture, scatter_fields, `data/features.json` | Compressed, re-graded valley terrain, creeks, trail | Derived from **USGS 3DEP** 10 m DEM (public domain), processed by our `tools/terrain_build.py`. No OSM data used | Ours (project), from public-domain USGS data. Credit: "USGS 3DEP" |
| `world_kit/shaders/*.gdshader`, `world_kit/scripts/*.gd`, `world_kit/scenes/*.tscn`, `world_kit/tools/*` | Splat, water and billboard shaders; lighting, scatter, terrain and world scripts; build tools | Our own code | Ours (project) |
| `world_kit/props/*.glb` (fir_a, fir_b, alder, fern_cluster, boulder_a, boulder_b, trailhead_sign, footbridge, sodium_streetlamp) | Procedural Blender 5.3 props | Our own geometry | Ours (project). Sign lettering uses Blender's built-in font converted to mesh |
| `world_kit/textures/foliage/*`, `world_kit/props/textures/{fir_spray,alder_leaves,fern_frond}*.png`, `*_billboard.png` | Needle, leaf and fern cards; far-LOD billboards rendered from our props | Our own (PIL-generated, Blender renders) | Ours (project) |
| `world_kit/textures/src/gravel_floor_02` | Gravel Floor 02 | Poly Haven, Jenelle van Heerden & Dimitrios Savva, https://polyhaven.com/a/gravel_floor_02 | CC0 |
| `world_kit/textures/src/stony_dirt_path` | Stony Dirt Path | Poly Haven, eye-candy.xyz, https://polyhaven.com/a/stony_dirt_path | CC0 |
| `world_kit/textures/src/forest_floor` | Forest Floor | Poly Haven, eye-candy.xyz, https://polyhaven.com/a/forest_floor | CC0 |
| `world_kit/textures/src/rock_pitted_mossy` | Rock Pitted Mossy | Poly Haven, Dimitrios Savva & Rico Cilliers, https://polyhaven.com/a/rock_pitted_mossy | CC0 |
| `world_kit/textures/src/brown_mud_leaves_01` | Brown Mud Leaves 01 | Poly Haven, Rob Tuytel, https://polyhaven.com/a/brown_mud_leaves_01 | CC0 |
| `world_kit/textures/src/pine_bark` | Pine Bark | Poly Haven, Dimitrios Savva, https://polyhaven.com/a/pine_bark | CC0 |
| `world_kit/textures/src/bark_willow` | Bark Willow | Poly Haven, Dario Barresi & Dimitrios Savva, https://polyhaven.com/a/bark_willow | CC0 |
| `world_kit/textures/src/weathered_planks` | Weathered Planks | Poly Haven, Dario Barresi & Dimitrios Savva, https://polyhaven.com/a/weathered_planks | CC0 |
| `world_kit/textures/src/mossy_rock` | Mossy Rock | Poly Haven, Rob Tuytel, https://polyhaven.com/a/mossy_rock | CC0 |
| `world_kit/textures/src/forest_leaves_02` | Forest Leaves 02 (downloaded, not used yet) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/forest_leaves_02 | CC0 |
| `world_kit/textures/src/worn_asphalt` | Worn Asphalt (copy of the set already logged for harbor_end) | Poly Haven, https://polyhaven.com/a/worn_asphalt | CC0 |
| `world_kit/textures/packed/*`, `world_kit/props/textures/*_1k.*` | Packed or re-exported copies of the CC0 sets above | CC0 base + ours | CC0 |

## Dec 9, 2026: PNW aerial photos, Zomboid B42/43 and Unreal-vs-Godot research (Graphy 2, ~2:55 PM PT)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `research/PNW_AERIALS_PZ42_43_UE5_DEC9.md` | Cited research (PNW biome transects, Zomboid Build 42/43, Unreal vs Godot) | Our writing; links only, no images copied from games or sites | Ours |
| `research/pnw_aerials/tiles/E1..E8.jpg`, `N1..N8.jpg`, `tiles/*.tif` (git-ignored), `tiles/meta.json`, `sheet_stats.json`, `elev_center_m.json` | 16 aerial photos, each 5 km x 5 km, about 2.8 m/pixel, flown 16 Jul - 16 Oct 2017 | **USGS The National Map NAIP imagery service** (aerial photography by USDA Farm Service Agency, https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer); tile-centre elevations from **USGS 3DEP Elevation Point Query Service** | **Public domain** (U.S. Government work). Credit appreciated: "USGS The National Map, NAIP (USDA FSA)" |
| `research/pnw_aerials/pnw_east_north_aerial_sheet.png`, `..._preview.jpg` | Labelled contact sheet of the 16 tiles with scale bars, dates, elevations and colour swatches | Derived from the tiles above | Public domain imagery; our layout. Credit line is printed on the sheet. **Reference only, not game art.** |
| `research/pnw_aerials/fetch_tiles.py`, `build_sheet.py` | Scripts that download and assemble the tiles | Our own | Ours |
Facts quoted from NPS, WDFW, EPA, USGS, Epic and Godot docs are short quotes with links in the doc's Works Cited. No game art, screenshots or text from Project Zomboid or Unreal was copied. The aerial photos are real places; the game map stays fictional.

## Dec 9, 2026: World Graphics Kit districts (Graphy 2, ~6:45 PM PT), `art-work/world_kit/` (and the handoff copy)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `world_kit/props/{campus_banner_post,industrial_utility_shed,wetland_boardwalk_reeds,ridge_lantern_cairn}.glb` | Four district props, procedural in Blender 5.3 (`tools/props_build.py`) | Our own geometry | Ours (project), `"original"` in prop_catalog.json |
| `world_kit/textures/district/*.png` and copies in `world_kit/props/textures/{sandstone_ashlar,corrugated_paint,weathered_cedar,granite_lichen}{,_nrm}.png`, `reed_card.png`, `banner_cloth.png` | Sandstone ashlar, corrugated painted steel, weathered cedar, lichen granite (+ normal maps), reed/cattail card, crimson/gold banner | Our own, PIL-generated by `tools/gen_district_textures.py` (no photos, no outside textures) | Ours (project) |
| `world_kit/districts/district_map.json`, `tools/district_map_build.py`, `tools/district_query.py`, `scripts/{wk_district_map,district_zone_manager,district_dressing,route_glint}.gd`, `shaders/glint.gdshader`, district edits to `terrain_splat.gdshader`, `foliage_scatter.gd`, `world_lighting.gd`, `harbor_valley_world.gd` | District data, query, blending, dressing, glints | Our own code | Ours (project) |
| `world_kit/previews/godot_districts_comparison.png`, `godot_district_props_lineup.png` | Godot renders of our scene | Our renders | Ours (project) |
| `research/SINGLE_LANDSCAPE_DISTRICTS_DEC9.md` | Cited research on Night City district methods mapped to our valley | Our writing; short quotes with links (CDPR talks and interviews, Lynch, Disney "weenie", lamp physics). No game art copied | Ours |
No new third-party textures were added for the districts. The "HARBOR END" marquee and gantry text use Godot's built-in default font via Label3D (part of the Godot engine, MIT).

## Dec 10, 2026: Main St town shells + PNW micro-paths (Graphy 2, ~1:50 AM PT), `art-work/world_kit/` (and the handoff copy)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `world_kit/props/{town_storefront_brick,town_corner_shop_clapboard,town_walkup_apartments,town_utility_shopfront}.glb` | Four PBR building shells, procedural in Blender 5.3 (`tools/props_build.py`) | Our own geometry | Ours (project), catalog license "original" |
| `world_kit/props/{hillside_stair_flight,timber_path_steps,alley_lane_segment,alley_dumpster,utility_box_pair,alley_lamp,dead_end_barrier,sidewalk_segment,sidewalk_end_ramp}.glb` | Nine modular micro-path props | Our own geometry | Ours (project), "original" |
| `world_kit/textures/town/*.png` (brick, clapboard, cast and sidewalk concrete, patched asphalt, gravel, awnings, shop and sash windows, sign boards, road signs) and copies in `world_kit/props/textures/`; `world_kit/textures/town_decals/*.png` | Procedural textures (`tools/gen_town_textures.py`, numpy + Pillow). Sign lettering (our own business names) is rendered with the DejaVu fonts that ship with the OS | Our own; DejaVu fonts are under the Bitstream Vera / DejaVu free license, which allows embedding rendered text | Ours (project) |
| `world_kit/districts/town_layout.json`, `tools/town_layout_build.py`, `scripts/town_builder.gd`, edits to `scripts/harbor_valley_world.gd` and `scenes/harbor_valley_world.tscn` | Main St layout, micro-path placement and window glow by mood | Our code | Ours (project) |
| `world_kit/previews/godot_town_main_street_golden.png`, `godot_town_alley_and_night.png`, `godot_town_micropaths_sheet.png` | Godot renders of our scene | Our renders | Ours (project) |
| `research/PA_SEATTLE_TOWN_MICROPATHS_DEC10.md`, `research/pa_seattle_micropaths/*.py`, `micropath_stats.json` | Cited design study and the scripts behind it | Our writing and code | Ours |
| `research/pa_seattle_micropaths/pa_seattle_micropaths_sheet.png` | Reference map sheet of Port Angeles and Seattle footways, stairs, alleys and dead ends | **Map data © OpenStreetMap contributors, ODbL** (https://www.openstreetmap.org/copyright), fetched with the OSM API 0.6 | ODbL-derived. Reference and design study only; never shipped |
| `research/pa_seattle_micropaths/osm_cache/*.osm` (git-ignored) | Raw OSM extracts | © OpenStreetMap contributors, ODbL | Reference only; do not ship or commit |
No OSM geometry, coordinates or datasets went into the game: the town layout is our own design, informed by the patterns in the study. No photos were used.

## Dec 10, 2026: academy screens, Godfather backroom, seeded origins (Graphy 2, ~10:30 AM PT), `art-work/world_kit/` (and the handoff copy)
| File(s) | What | Source | License |
|---|---|---|---|
| `world_kit/props/{tv_news_monitor,arcade_cabinet_spy,backroom_booth_lamp,origin_locker_trunk}.glb` | News TV, spy arcade cabinet, backroom booth + banker's pendant, origin footlocker; procedural in Blender 5.3 (`tools/props_build.py`) | Our own geometry | Ours (project), catalog license "original" |
| `world_kit/textures/academy/*.png` (news frame + ticker, arcade attract screen, marquee, side art, origin trims atlas, tufted leather, walnut + normals) and copies in `world_kit/props/textures/` | Procedural textures (`tools/gen_academy_textures.py`, numpy + Pillow). Text rendered with the OS DejaVu fonts. "HARBOR NEWS 7", "Dead Drop: Daybreak", Spirewater and the emblems are our own names/art; no IO Interactive, EA, BioWare or Lucasfilm marks or assets | Our own; DejaVu fonts under the Bitstream Vera / DejaVu free license | Ours (project) |
| `world_kit/shaders/news_screen.gdshader`, `scripts/{academy_setpiece,godfather_cutscene_rig}.gd`, `districts/origin_seeds.json`, `tools/origin_seeds_build.py`, edits to `scripts/harbor_valley_world.gd`, `scenes/harbor_valley_world.tscn`, `prop_catalog.json` | Screen shader, setpiece builder, cutscene rig, seeded-origin data | Our code (staging ideas from cited research in `research/ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md`; no code or assets from those games) | Ours (project) |
| `world_kit/previews/godot_academy_news_arcade_props.png`, `godot_godfather_backroom_cutscene.png` | Godot renders of our scene. The cutscene proof uses our own Jules and Mara sit-pose models (`art-work/cutscenes/anim/*_sit_flop.glb`) as stand-in actors; they are not added to the kit | Our renders | Ours (project) |
| `characters/3d/textures/shared/{skin_pores_n,skin_micro_r,cloth_knit_n,cloth_denim_n,cloth_jersey_n,cloth_canvas_n,cloth_leather_n}.png` (+ copies in the skin/mesh/movement handoff) | Procedural pore, micro-roughness and fabric-weave detail maps (`src/skinfix_dec11/gen_pores.py`, `gen_cloth_detail.py`, numpy + Pillow), Dec 11 2026 | Our own | Ours (project) |
| `src/skinfix_dec11/*.py`, re-exported `jules/mara/theo/gus.glb` (welds, weights, collar tuck, Theo head sculpt, COLOR_0 skin masks) | Blender 5.3 fix scripts run on our own character glbs (backups in `backups/before_skinfix_dec11/`) | Our code and our models | Ours (project) |
| Handoff `skin_mesh_movement_fix/files/` shaders (`hero_skin*`, `hero_cloth`), scripts (`hero_skin.gd`, `loco_blend.gd`, `loco_feel.gd`, edits to `player.gd`, `hero_model.gd`), `tools/skinfix/*` | Skin/cloth shaders, locomotion blend, stick/camera feel, test harnesses | Our code (numbers from Peyton's `controls_spec.md`) | Ours (project) |
| `renders_skinfix_dec11/**`, handoff `previews/*.png` | Godot renders of our scene and matplotlib graphs. `compare_moodboard_bully_refs.png` shows Issac's 4 Bully fan-remake screenshots as reference only (third-party, internal comparison; nothing from them is used in the game) | Our renders; refs third-party | Ours (project); refs not ours, not for release |
| `src/skinfix_dec11_p2/{fix_p2.py,graph_p2.py,slide2.py}`, pass 2 re-exports of `jules/mara/theo/gus.glb` (cloth under-layer trim, Theo p2 sculpt, Gus clips retargeted from our own Jules clips), skin/hair shader and script edits in the skin/mesh/movement handoff | Blender 5.3 and GDScript, Dec 11 2026 (backups in `backups/before_skinfix_p2_dec11/`) | Our code and our models | Ours (project) |
| `renders_skinfix_dec11/{after_p2,p1_hair}/*.png`, handoff `previews/p2_*.png`, `world_kit/proposals/night_lighting_p2.md` | Godot renders of our own characters and our own lighting proposal | Our renders | Ours (project) |


## Pass 5 heads (Dec 16, 2026): Jules and Mara
- **MakeHuman hm08 base mesh, modelling targets and expression units (via MPFB 2.0.18 data, vendored at `art-work/vendor/mpfb_src/data/`)**. License: **CC0 1.0** (https://static.makehumancommunity.org/makehuman/faq/license.html; MPFB2: https://github.com/makehumancommunity/mpfb2). Used to generate the new Jules/Mara head shapes (`src/skinfix_dec16_p5/gen_heads.py`, `variants_p5.json`). No MPFB add-on code ships.
- Painted face/scalp albedo, the brow textures, `hero_hair_p5.gdshader`, the `lid_shadow` eye change and all scripts in `src/skinfix_dec16_p5/` are **our own work**.


| IBM Plex Mono Regular (bundled copy) | In-game IDE editor font: `tools/ingame_ide_godot/addon/ingame_ide/fonts/IBMPlexMono-Regular.ttf` (licence text beside it in `OFL.txt`) | Google Fonts, IBM (box font set) | SIL OFL 1.1 (already listed) |

## Dec 17, 2026, Motion-Capture Skill Packs (Codet)
| File / folder | What it is | Source | License |
|---|---|---|---|
| `/workspace/shared-tools/motion_packs/raw/cmu_bvh/*.bvh` & `/workspace/shared-tools/motion_packs/packs/{locomotion,combat_ufc,tactical_fps,vr_interact}.json` (24 retargeted 20-DOF clips) | Real human motion-capture clips retargeted to our 20-DOF Jolt embodied body across 4 Matrix-style skill packs (6 clips each: locomotion, combat_ufc, tactical_fps, vr_interact). | **Carnegie Mellon University Graphics Lab Motion Capture Database** (http://mocap.cs.cmu.edu/, funded by NSF EIA-0196217), MotionBuilder-friendly BVH conversion (2010) by Bruce Hahne (cgspeed.com), mirrored at https://github.com/una-dinosauria/cmu-mocap. Required acknowledgment: *"The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."* | Free for use in research and commercial projects worldwide (CMU places no restrictions on use in commercial products; direct resale of raw dataset not permitted; Bruce Hahne places no additional restrictions on the BVH conversion). Note: Ubisoft LAFAN1 was inspected and explicitly skipped due to its CC-BY-NC-ND-4.0 license. |
| `/workspace/shared-tools/motion_packs/*.py` & `/workspace/shared-tools/motion_packs/shots/dispersion_manifold.png` | BVH parser, 20-DOF Jolt retargeter, Matrix-style pack loader/CLI, `MatrixSurfaceIntegral`, `Dispersion` manifold, `trainer_bridge`, and visualization plot. | Our own original code (Codet) | MIT |

## Dec 17, 2026: Mocap Art Packs merged into motion_packs (Graphy 2 staged, Codet merged, ~6:20 PM PT)
Source kit: `studio/handoff/codet/mocap_art_packs/` (see its `LICENSES_ADDENDUM.md`). Merged into `/workspace/shared-tools/motion_packs/`, which now holds 9 packs / 146 clips.
| File / folder | What it is | Source | License |
|---|---|---|---|
| `/workspace/shared-tools/motion_packs/raw/art_packs/bvh/cmu/*.bvh.gz` (30 CMU clips) and their 20-DOF retargets in `/workspace/shared-tools/motion_packs/packs/{recovery_getup,parkour_agility,stealth_crouch,campus_social}.json` | Real human mocap (falls, get-ups, vaults, balance, crouch/sneak, everyday campus actions) | **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu; NSF EIA-0196217), cgspeed BVH by Bruce Hahne, via github.com/una-dinosauria/cmu-mocap. Credit: *"The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."* | CMU FAQ: "may be copied, modified, or redistributed without permission"; commercial OK; don't resell the raw dataset |
| `/workspace/shared-tools/motion_packs/raw/art_packs/bvh/100style/*.bvh.gz` (Crouched, OnToesCrouched, InTheDark, HandsInPockets, OnPhoneLeft, Waving, ArmsFolded, Rushed; forward-walk takes, trimmed to the first 20 s) and their 20-DOF retargets (`100STYLE_*` clips in `stealth_crouch` and `campus_social`) | Styled walking mocap | **100STYLE Dataset** by Ian Mason (www.ianxmason.com/100style; Mason, Starke, Komura 2022, doi:10.1145/3522618). Credit: **"The 100STYLE Dataset - Ian Mason"**. Changes made: trimmed, joints renamed, retargeted to 20 DOFs. | **CC BY 4.0** (credit required in game credits) |
| `/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL1_Standard.glb`, `UAL2_Standard.glb` (+ License/README txt) and `/workspace/shared-tools/motion_packs/packs/universal_game_anims.json` (84 clips) | Hand-keyed humanoid game animations on the UE-mannequin rig, Godot-ready GLB | **Quaternius**, Universal Animation Library 1 + 2 (Standard), quaternius.com / quaternius.itch.io; file fetched from the CC0 re-host github.com/NafisRayan/Animate-Rigged-Humanoid-No-Blender (UAL1 sha256 69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997) | **CC0 1.0** (credit appreciated, not required) |
| `studio/handoff/codet/mocap_art_packs/tools/*.py`, `codet_packs_v2/`, `renders/mocap_art_packs_preview.png`, docs | Converters, the shoulder-fix fork of Codet's retargeter, regenerated v1.1 of Codet's 4 packs, preview sheet | Graphy 2's own code (`retarget_v2.py` is derived from Codet's MIT `retarget.py`) | MIT |

Skipped on purpose by Graphy 2: SFU Mocap (non-commercial), Bandai Namco Research Motion Dataset (CC BY-NC-ND 4.0), LAFAN1 (CC BY-NC-ND 4.0), AMASS (non-commercial research license), Mixamo (Adobe FAQ bans ML-model training and raw redistribution), Epic/Unreal content (UE-only). ACCAD is CC-BY 3.0: allowed commercially, but ask before adding.
