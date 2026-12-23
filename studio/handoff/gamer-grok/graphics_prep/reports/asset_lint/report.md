# godot_asset_lint report

Project: /workspace/college-hacker-game/godot_slice  
Findings: **0 errors**, **94 warnings**, 190 info

| Check | Count |
|---|---|
| duplicate_file | 20 |
| embedded_texture_duplicate | 32 |
| giant_file | 10 |
| import_cache_extra_variants | 1 |
| junk_file | 1 |
| license_unlogged | 3 |
| log_files | 1 |
| missing_reference_example | 4 |
| missing_reference_optional | 3 |
| normal_map_flag | 4 |
| stale_import_cache | 1 |
| texture_no_mipmaps | 19 |
| texture_not_vram_compressed | 19 |
| texture_npot | 21 |
| texture_oversized | 6 |
| ui_mipmaps | 139 |

## Stats

- images: 548
- images_mb: 272.01
- orphan_imports: 0
- res_references: 206
- dynamic_references_skipped: 25
- missing_references: 7
- duplicate_groups: 20
- duplicate_wasted_mb: 6.58
- possibly_unused: 0
- log_files: 262
- log_mb: 189.69
- junk_files: 1
- backup_files_kept: 16
- import_cache: {"outputs": 1298, "referenced": 984, "stale_mb": 2.89, "stale_old_versions": 15, "total_mb": 1377.58, "unreferenced_current_mb": 256.84, "unreferenced_current_variants": 299}
- license_logs: /workspace/college-hacker-game/art-work/LICENSES.md, CREDITS.txt, docs/art_assets_and_licenses.md

## Models (GLB)

| Model | MB | Tris | Prims | Morph targets | Anims | Embedded imgs | Embedded MB | Dup sibling PNG | LODs |
|---|---|---|---|---|---|---|---|---|---|
| assets/characters/jules/costumes/jules_knight.glb | 1.7 | 18374 | 20 | 0 | 0 | 4 | 1.07 | 4 | true |
| assets/characters/jules/costumes/jules_scifi.glb | 0.81 | 23072 | 30 | 0 | 0 | 1 | 0.03 | 1 | true |
| assets/characters/jules/costumes/jules_zeus.glb | 1.23 | 31324 | 13 | 0 | 0 | 2 | 0.19 | 2 | true |
| assets/characters/jules/jules.glb | 35.89 | 61066 | 29 | 342 | 24 | 22 | 31.29 | 22 | true |
| assets/characters/jules/jules_skateboard.glb | 0.07 | 2528 | 4 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/characters/mara/mara.glb | 39.08 | 67770 | 31 | 342 | 22 | 21 | 34.14 | 21 | true |
| assets/characters/theo/theo.glb | 43.7 | 63360 | 32 | 342 | 21 | 20 | 32.02 | 20 | true |
| assets/dive/enemies/banner_kite.glb | 0.1 | 536 | 5 | 0 | 6 | 0 | 0.0 | 0 | true |
| assets/dive/enemies/plinth_guard.glb | 0.26 | 3376 | 6 | 0 | 7 | 0 | 0.0 | 0 | true |
| assets/dive/enemies/seneschal.glb | 0.35 | 5132 | 8 | 0 | 9 | 0 | 0.0 | 0 | true |
| assets/dive/enemies/wickrunner.glb | 0.16 | 1948 | 4 | 0 | 7 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_banner.glb | 0.02 | 624 | 4 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_beam_8m.glb | 0.05 | 780 | 5 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_channel_4m.glb | 0.05 | 708 | 3 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_column_8_5m.glb | 0.27 | 6764 | 9 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_court_edge_4m.glb | 0.07 | 1044 | 7 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_lamp_bowl.glb | 0.08 | 1868 | 6 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_lampwell_16m.glb | 0.71 | 18068 | 13 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_paving_4x4.glb | 0.03 | 456 | 3 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_threshold_arch.glb | 0.24 | 3688 | 8 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/dive/lampwell/lw_wall_4m.glb | 0.06 | 912 | 6 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_bar_towel.glb | 0.37 | 3600 | 3 | 0 | 0 | 1 | 0.28 | 1 | true |
| assets/props/cafe/cafe_cup_saucer.glb | 0.07 | 2888 | 6 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_menu_card.glb | 0.43 | 176 | 4 | 0 | 0 | 2 | 0.42 | 2 | true |
| assets/props/cafe/cafe_milk_pitcher.glb | 0.03 | 1324 | 3 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_napkin_holder.glb | 0.04 | 1016 | 14 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_serving_tray.glb | 0.54 | 2000 | 5 | 0 | 0 | 1 | 0.49 | 1 | true |
| assets/props/cafe/cafe_stir_sticks.glb | 0.1 | 1400 | 23 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_sugar_jar.glb | 0.05 | 1964 | 4 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_tip_jar.glb | 0.13 | 3788 | 51 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_togo_cup.glb | 0.06 | 2412 | 4 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/cafe/cafe_wipe_cloths.glb | 0.08 | 3600 | 3 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/box_ifixit_M00IL8P50.glb | 0.03 | 170 | 7 | 0 | 0 | 1 | 0.01 | 1 | true |
| assets/props/dorm/box_sonnet_GNZEZ75PF.glb | 0.03 | 170 | 7 | 0 | 0 | 1 | 0.02 | 1 | true |
| assets/props/dorm/case-fractal-north-xl.glb | 0.7 | 3352 | 49 | 0 | 0 | 1 | 0.5 | 1 | true |
| assets/props/dorm/case-fractal-north-xl_side_panel.glb | 0.01 | 120 | 2 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/cpu-ryzen9-9950x.glb | 0.33 | 1154 | 13 | 0 | 0 | 1 | 0.27 | 1 | true |
| assets/props/dorm/cpu-ryzen9-9950x_aio240.glb | 0.15 | 5476 | 35 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/crucial-ddr4-16gb.glb | 0.05 | 474 | 14 | 0 | 0 | 2 | 0.01 | 2 | true |
| assets/props/dorm/gpu-msi-rtx5080.glb | 0.24 | 8384 | 56 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/ifixit-antistatic-strap.glb | 0.12 | 3464 | 9 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/ifixit-essential-toolkit.glb | 0.08 | 1900 | 32 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/kingston-nv3-2tb.glb | 0.03 | 172 | 6 | 0 | 0 | 2 | 0.01 | 2 | true |
| assets/props/dorm/mobo-asus-proart-x870e.glb | 0.18 | 2492 | 48 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/planned_price_tag.glb | 0.01 | 228 | 3 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/psu-corsair-rm1000x-shift.glb | 0.13 | 2538 | 27 | 0 | 0 | 1 | 0.01 | 1 | true |
| assets/props/dorm/ram-klevv-64gb-ddr5.glb | 0.04 | 712 | 12 | 0 | 0 | 2 | 0.01 | 2 | true |
| assets/props/dorm/ram-klevv-64gb-ddr5_module.glb | 0.03 | 356 | 6 | 0 | 0 | 2 | 0.01 | 2 | true |
| assets/props/dorm/ruggard-case.glb | 0.05 | 1698 | 7 | 0 | 0 | 1 | 0.01 | 1 | true |
| assets/props/dorm/sandisk-portable-ssd-2tb.glb | 0.03 | 1088 | 5 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/dorm/ssd-samsung-990pro-2tb.glb | 0.02 | 172 | 6 | 0 | 0 | 2 | 0.01 | 2 | true |
| assets/props/gull/gull.glb | 0.14 | 1412 | 22 | 0 | 4 | 0 | 0.0 | 0 | true |
| assets/props/hobby/guitar_case_acoustic.glb | 0.31 | 8720 | 24 | 0 | 0 | 1 | 0.08 | 1 | true |
| assets/props/hobby/guitar_case_electric.glb | 0.95 | 8656 | 24 | 0 | 0 | 1 | 0.73 | 1 | true |
| assets/props/hobby/knight_figurine.glb | 0.1 | 2806 | 29 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/hobby/model_kit_iron_kestrel.glb | 0.04 | 154 | 3 | 0 | 0 | 1 | 0.03 | 1 | true |
| assets/props/hobby/model_kit_moonhop.glb | 0.04 | 154 | 3 | 0 | 0 | 1 | 0.03 | 1 | true |
| assets/props/hobby/model_kit_starhawk.glb | 0.04 | 154 | 3 | 0 | 0 | 1 | 0.03 | 1 | true |
| assets/props/hobby/model_ship_built_starhawk.glb | 0.05 | 1384 | 14 | 0 | 0 | 0 | 0.0 | 0 | true |
| assets/props/hobby/practice_amp.glb | 0.8 | 4002 | 33 | 0 | 0 | 3 | 0.67 | 3 | true |
| assets/props/hobby/work_caps_stack.glb | 0.35 | 10962 | 51 | 0 | 0 | 1 | 0.02 | 1 | true |
| assets/props/quiet/carved_bird.glb | 0.45 | 692 | 20 | 0 | 0 | 1 | 0.39 | 1 | true |
| assets/props/quiet/carved_bird_inspect.glb | 3.99 | 1484 | 20 | 0 | 0 | 3 | 3.91 | 3 | true |
| assets/props/quiet/notebook_name_log_closed.glb | 0.3 | 690 | 7 | 0 | 0 | 2 | 0.27 | 2 | true |
| assets/props/quiet/notebook_name_log_closed_inspect.glb | 3.49 | 910 | 12 | 0 | 0 | 3 | 3.45 | 3 | true |
| assets/props/quiet/notebook_name_log_open_inspect.glb | 5.68 | 372 | 6 | 0 | 0 | 4 | 5.66 | 4 | true |

## Findings

### [warn] duplicate_file (9)

- assets/characters/jules/costumes/jules_knight_tee_slate.png: 2 identical copies, 0.03 MB duplicated (assets/characters/jules/costumes/jules_knight_tee_slate.png, assets/characters/jules/costumes/jules_zeus_tee_slate.png)
- assets/characters/jules/jules_jules_brow_strand_rgba.png: 2 identical copies, 0.02 MB duplicated (assets/characters/jules/jules_jules_brow_strand_rgba.png, assets/characters/theo/theo_theo_brow_strand_rgba.png)
- assets/characters/jules/jules_jules_mouth_albedo.png: 3 identical copies, 0.01 MB duplicated (assets/characters/jules/jules_jules_mouth_albedo.png, assets/characters/mara/mara_mara_mouth_albedo.png, assets/characters/theo/theo_theo_mouth_albedo.png)
- assets/harbor_end_map.png: 2 identical copies, 0.08 MB duplicated (assets/harbor_end_map.png, docs/harbor_end_map.png)
- assets/props/cafe/cafe_menu_card_wood_light.png: 2 identical copies, 0.39 MB duplicated (assets/props/cafe/cafe_menu_card_wood_light.png, assets/props/quiet/carved_bird_wood_light.png)
- assets/props/dorm/ram-klevv-64gb-ddr5_lbl_ram.png: 2 identical copies, 0.01 MB duplicated (assets/props/dorm/ram-klevv-64gb-ddr5_lbl_ram.png, assets/props/dorm/ram-klevv-64gb-ddr5_module_lbl_ram.png)
- assets/props/hobby/guitar_case_acoustic_tolex_black.png: 2 identical copies, 0.08 MB duplicated (assets/props/hobby/guitar_case_acoustic_tolex_black.png, assets/props/hobby/practice_amp_tolex_black.png)
- assets/props/quiet/notebook_name_log_closed_inspect_nb_cover_2k.png: 2 identical copies, 2.04 MB duplicated (assets/props/quiet/notebook_name_log_closed_inspect_nb_cover_2k.png, assets/props/quiet/notebook_name_log_open_inspect_nb_cover_2k.png)
- assets/props/quiet/notebook_name_log_closed_inspect_nb_cover_normal.png: 2 identical copies, 0.97 MB duplicated (assets/props/quiet/notebook_name_log_closed_inspect_nb_cover_normal.png, assets/props/quiet/notebook_name_log_open_inspect_nb_cover_normal.png)

### [warn] giant_file (10)

- assets/characters/jules/jules.glb: 35.89 MB model, 31.29 MB of it embedded textures
- assets/characters/jules/jules_jules_face_normal.png: 11.7 MB image (2048x2048 RGB)
- assets/characters/jules/jules_jules_shoes_normal.png: 4.75 MB image (1024x1024 RGB)
- assets/characters/mara/mara.glb: 39.08 MB model, 34.14 MB of it embedded textures
- assets/characters/mara/mara_mara_apron_normal.png: 5.51 MB image (1024x1024 RGB)
- assets/characters/mara/mara_mara_face_normal.png: 11.68 MB image (2048x2048 RGB)
- assets/characters/mara/mara_mara_shoes_normal.png: 4.76 MB image (1024x1024 RGB)
- assets/characters/theo/theo.glb: 43.7 MB model, 32.02 MB of it embedded textures
- assets/characters/theo/theo_theo_face_normal.png: 11.7 MB image (2048x2048 RGB)
- assets/characters/theo/theo_theo_shoes_normal.png: 4.75 MB image (1024x1024 RGB)

### [warn] license_unlogged (3)

- assets/dive/enemies/: 4 asset file(s) not covered by folder or file name in the license logs
- assets/dive/lampwell/: 10 asset file(s) not covered by folder or file name in the license logs
- assets/dive/textures/: 18 asset file(s) not covered by folder or file name in the license logs

### [warn] missing_reference_optional (3)

- res://assets/characters/skate/skate_clips.json: not found, but the code checks that it exists first (optional content) (from scripts/skate_clip_player.gd)
- res://cabinets: not found, but the code checks that it exists first (optional content) (from scripts/arcade/arcade_session.gd)
- res://world_kit: folder or extension-less path not found (optional mount, lab path or generated folder?) (from addons/player_build/pb_pieces.gd, addons/player_build/player_build_controller.gd)

### [warn] normal_map_flag (4)

- assets/dive/textures/ashlar_normal_1k.jpg: looks like a normal map but compress/normal_map=0
- assets/dive/textures/block_normal_1k.jpg: looks like a normal map but compress/normal_map=0
- assets/dive/textures/bronze_normal_1k.jpg: looks like a normal map but compress/normal_map=0
- assets/dive/textures/paving_normal_1k.jpg: looks like a normal map but compress/normal_map=0

### [warn] texture_no_mipmaps (19)

- assets/dive/textures/ashlar_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/ashlar_normal_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/ashlar_orm_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/block_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/block_normal_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/block_orm_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/bronze_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/bronze_normal_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/bronze_orm_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/electrum_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/electrum_orm_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/linen_pale_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/linen_teal_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/paving_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/paving_normal_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/paving_orm_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/wood_spar_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/dive/textures/wood_staff_albedo_1k.jpg: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)
- assets/harbor_end_map.png: mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)

### [warn] texture_not_vram_compressed (19)

- assets/dive/textures/ashlar_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/ashlar_normal_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/ashlar_orm_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/block_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/block_normal_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/block_orm_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/bronze_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/bronze_normal_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/bronze_orm_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/electrum_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/electrum_orm_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/linen_pale_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/linen_teal_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/paving_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/paving_normal_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/paving_orm_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/wood_spar_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/dive/textures/wood_staff_albedo_1k.jpg: compress/mode=0 (3D textures should use 2 = VRAM Compressed)
- assets/harbor_end_map.png: compress/mode=0 (3D textures should use 2 = VRAM Compressed)

### [warn] texture_npot (21)

- assets/harbor_end_map.png: 1070x1150 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_athena_study_hall_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_atlas_fitness_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_bike_amnesty_night_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_demeter_harvest_swap_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_joust_night_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_knights_of_the_keyboard_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_lost_dragon_small_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_odyssey_express_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_prometheus_fire_safety_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/posters/poster_starhawk_open_mic_1024x1408.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/cafe/cafe_menu_card_menu_card.png: 420x592 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/dorm/crucial-ddr4-16gb_lbl_sodimm.png: 512x160 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/dorm/ram-klevv-64gb-ddr5_lbl_ram.png: 512x96 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/dorm/ram-klevv-64gb-ddr5_module_lbl_ram.png: 512x96 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/hobby/model_kit_iron_kestrel_kit_art_mech.png: 1024x704 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/hobby/model_kit_moonhop_kit_art_lander.png: 1024x704 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/hobby/model_kit_starhawk_kit_art_starhawk.png: 1024x704 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/quiet/notebook_name_log_closed_notebook_label.png: 400x200 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/quiet/notebook_name_log_open_inspect_nb_page_blank_2k.png: 1448x2048 is not power-of-two (mipmaps/VRAM compression less effective)
- assets/props/quiet/notebook_name_log_open_inspect_nb_page_name_log_1k.png: 1024x1408 is not power-of-two (mipmaps/VRAM compression less effective)

### [warn] texture_oversized (6)

- assets/backdrops/mountains_far_4096x512.png: 4096x512 exceeds 2048px on the long side
- assets/backdrops/mountains_far_rim_4096x512.png: 4096x512 exceeds 2048px on the long side
- assets/backdrops/mountains_mid_4096x512.png: 4096x512 exceeds 2048px on the long side
- assets/backdrops/mountains_mid_rim_4096x512.png: 4096x512 exceeds 2048px on the long side
- assets/backdrops/mountains_near_4096x512.png: 4096x512 exceeds 2048px on the long side
- assets/backdrops/mountains_near_rim_4096x512.png: 4096x512 exceeds 2048px on the long side

### [info] duplicate_file (11)

- logs/agent_runs/char_marlow_quince_first.png: 3 identical copies, 1.0 MB duplicated (logs/agent_runs/char_marlow_quince_first.png, logs/agent_runs/char_marlow_quince_first_seed11.png, logs/agent_runs/char_marlow_quince_first_seed7.png)
- logs/agent_runs/char_marlow_quince_second.png: 2 identical copies, 0.53 MB duplicated (logs/agent_runs/char_marlow_quince_second.png, logs/agent_runs/char_marlow_quince_second_seed11.png)
- logs/agent_runs/char_marlow_quince_third.png: 3 identical copies, 1.34 MB duplicated (logs/agent_runs/char_marlow_quince_third.png, logs/agent_runs/char_marlow_quince_third_seed11.png, logs/agent_runs/char_marlow_quince_third_seed7.png)
- logs/agent_runs/day1_arcade_final_actions.json: 5 identical copies, 0.02 MB duplicated (logs/agent_runs/day1_arcade_final_actions.json, logs/agent_runs/day1_arcade_seed1_actions.json, logs/agent_runs/day1_phase1_seed1_actions.json, logs/agent_runs/day1_skate_hooks_actions.json, logs/agent_runs/lan_mp_day1_actions.json)
- logs/agent_runs/day2_arcade_final_actions.json: 6 identical copies, 0.03 MB duplicated (logs/agent_runs/day2_arcade_final_actions.json, logs/agent_runs/day2_arcade_seed1_actions.json, logs/agent_runs/day2_phase1_seed1_actions.json, logs/agent_runs/day2_seed1_actions.json, logs/agent_runs/day2_skate_hooks_actions.json, logs/agent_runs/lan_mp_day2_actions.json)
- logs/agent_runs/skate_hooks/run_a.log: 2 identical copies, 0.01 MB duplicated (logs/agent_runs/skate_hooks/run_a.log, logs/agent_runs/skate_hooks/run_b.log)
- logs/gad_day1_acts.json: 2 identical copies, 0.0 MB duplicated (logs/gad_day1_acts.json, logs/gad_day1_acts2.json)
- logs/gad_loop.log: 2 identical copies, 0.01 MB duplicated (logs/gad_loop.log, logs/gad_loop3.log)
- logs/gad_loop_day1.log: 2 identical copies, 0.0 MB duplicated (logs/gad_loop_day1.log, logs/gad_loop_day1b.log)
- logs/gad_park.log: 2 identical copies, 0.01 MB duplicated (logs/gad_park.log, logs/gad_park2.log)
- logs/gadgets_check8.log: 2 identical copies, 0.0 MB duplicated (logs/gadgets_check8.log, logs/gadgets_check9.log)

### [info] embedded_texture_duplicate (32)

- assets/characters/jules/costumes/jules_knight.glb: 4 embedded textures are byte-identical to PNG files beside the model (1.07 MB stored twice on disk)
- assets/characters/jules/costumes/jules_scifi.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.03 MB stored twice on disk)
- assets/characters/jules/costumes/jules_zeus.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.19 MB stored twice on disk)
- assets/characters/jules/jules.glb: 22 embedded textures are byte-identical to PNG files beside the model (31.29 MB stored twice on disk)
- assets/characters/mara/mara.glb: 21 embedded textures are byte-identical to PNG files beside the model (34.14 MB stored twice on disk)
- assets/characters/theo/theo.glb: 20 embedded textures are byte-identical to PNG files beside the model (32.02 MB stored twice on disk)
- assets/props/cafe/cafe_bar_towel.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.28 MB stored twice on disk)
- assets/props/cafe/cafe_menu_card.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.42 MB stored twice on disk)
- assets/props/cafe/cafe_serving_tray.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.49 MB stored twice on disk)
- assets/props/dorm/box_ifixit_M00IL8P50.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/box_sonnet_GNZEZ75PF.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.02 MB stored twice on disk)
- assets/props/dorm/case-fractal-north-xl.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.5 MB stored twice on disk)
- assets/props/dorm/cpu-ryzen9-9950x.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.27 MB stored twice on disk)
- assets/props/dorm/crucial-ddr4-16gb.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/kingston-nv3-2tb.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/psu-corsair-rm1000x-shift.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/ram-klevv-64gb-ddr5.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/ram-klevv-64gb-ddr5_module.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/ruggard-case.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/dorm/ssd-samsung-990pro-2tb.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.01 MB stored twice on disk)
- assets/props/hobby/guitar_case_acoustic.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.08 MB stored twice on disk)
- assets/props/hobby/guitar_case_electric.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.73 MB stored twice on disk)
- assets/props/hobby/model_kit_iron_kestrel.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.03 MB stored twice on disk)
- assets/props/hobby/model_kit_moonhop.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.03 MB stored twice on disk)
- assets/props/hobby/model_kit_starhawk.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.03 MB stored twice on disk)
- assets/props/hobby/practice_amp.glb: 3 embedded textures are byte-identical to PNG files beside the model (0.67 MB stored twice on disk)
- assets/props/hobby/work_caps_stack.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.02 MB stored twice on disk)
- assets/props/quiet/carved_bird.glb: 1 embedded textures are byte-identical to PNG files beside the model (0.39 MB stored twice on disk)
- assets/props/quiet/carved_bird_inspect.glb: 3 embedded textures are byte-identical to PNG files beside the model (3.91 MB stored twice on disk)
- assets/props/quiet/notebook_name_log_closed.glb: 2 embedded textures are byte-identical to PNG files beside the model (0.27 MB stored twice on disk)
- assets/props/quiet/notebook_name_log_closed_inspect.glb: 3 embedded textures are byte-identical to PNG files beside the model (3.45 MB stored twice on disk)
- assets/props/quiet/notebook_name_log_open_inspect.glb: 4 embedded textures are byte-identical to PNG files beside the model (5.66 MB stored twice on disk)

### [info] import_cache_extra_variants (1)

- .godot/imported/: 299 cached files (256.84 MB) sit beside current imports but are not referenced (usually the plain .ctex left from before VRAM compression was switched on)

### [info] junk_file (1)

- tools/agent_client/__pycache__/: temp/cache file (0.01 MB)

### [info] log_files (1)

- logs/: 262 log files (189.69 MB) in the project tree

### [info] missing_reference_example (4)

- res://assets/characters/skate/clips/jules_grind_50.res: referenced only by an example file (from assets/characters/skate/skate_clips.example.json)
- res://assets/characters/skate/clips/jules_land.res: referenced only by an example file (from assets/characters/skate/skate_clips.example.json)
- res://assets/characters/skate/clips/jules_manual.res: referenced only by an example file (from assets/characters/skate/skate_clips.example.json)
- res://assets/characters/skate/clips/jules_ollie.res: referenced only by an example file (from assets/characters/skate/skate_clips.example.json)

### [info] stale_import_cache (1)

- .godot/imported/: 15 cached outputs (2.89 MB) belong to older versions or removed sources

### [info] ui_mipmaps (139)

- assets/ui/controls/badge_double.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/badge_hold.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_board.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_bubble.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_chair.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_check.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_cog.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_diamond.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_door.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_gamepad.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_grab.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_keyboard.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_lock.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_map.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_pause.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_phone.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_plus.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_reset.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_smile.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/icon_swap.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_0.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_1.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_2.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_3.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_4.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_5.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_6.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_7.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_8.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_9.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_a.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_alt.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_apostrophe.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_b.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_backslash.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_backspace.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_blank.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_bracketleft.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_bracketright.png: UI texture has mipmaps on (harmless, slightly more memory)
- assets/ui/controls/kbd_c.png: UI texture has mipmaps on (harmless, slightly more memory)
- ... 99 more (see JSON)
