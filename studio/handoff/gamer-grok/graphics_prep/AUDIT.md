# Graphics-upgrade prep: audit of godot_slice and the art pipeline (Codet, Dec 16 2026)

Read-only audit for Issac's ask [pt30u]: "Do whatever clean up and coding need done to prep for the improved graphics and stuff."
Nothing in godot_slice/ was changed. Tool reports behind these findings:
- reports/asset_lint/report.md and report.json (godot_asset_lint)
- reports/scene_budget/report.md and report.json (scene_budget, static only; see #7)
- reports/faces_passes.md, reports/faces_p4_vs_p5.md and sheets/*.png (pass_sheet)

Sizes are decimal MB. Paths are relative to /workspace/college-hacker-game unless absolute.

## Ranked findings

### 1. HIGH: none of the skin, face or movement passes are in the live game
- Live godot_slice/assets/characters/{jules,mara,theo}/*.glb (dated Dec 13) do not match any staged pass.
  The staged passes are studio/handoff/gamer-grok/skin_mesh_movement_fix/files (passes 1-3),
  .../pass4_jules_mara/files and .../pass5_jules_mara/files.
- godot_slice/scripts/hero_skin.gd, godot_slice/scripts/loco_blend.gd, godot_slice/scripts/loco_feel.gd,
  godot_slice/shaders/hero_*.gdshader and godot_slice/assets/characters/shared/ are all absent.
- So the pass 3/4/5 faces Issac reviewed were rendered in scratch copies (/workspace/slice-skinfix-check, 1.8 GB, and
  /workspace/slice-skinfix-merge, 1.8 GB). The shipped slice still shows the pre-pass look.
- Prep impact: settle which pass is approved before more graphics work stacks on top. pass_sheet can then confirm the
  applied result matches the approved renders (see note.md).

### 2. HIGH: the hero models carry their textures twice, and the normal maps are very large on disk
- godot_slice/assets/characters/jules/jules.glb 35.9 MB, mara.glb 39.1 MB, theo.glb 43.7 MB. About 31-34 MB of each is embedded textures.
- Beside each GLB are PNG files that are byte-identical to the embedded textures: 22 for Jules (31.3 MB), 21 for Mara (34.1 MB),
  20 for Theo (32.0 MB). That is about 97 MB stored twice. Godot writes these when gltf/embedded_image_handling=1 (extract) in the .import files.
- The face normal maps are 2048x2048 and about 11.7 MB each as PNG: jules_jules_face_normal.png, mara_mara_face_normal.png,
  theo_theo_face_normal.png. The shoes normals are about 4.75 MB at 1024. The pixels carry low-bit noise, which PNG cannot compress well.
- In VRAM the imports are fine: compress/mode=2 and the .bptc/.astc files are about 5.6 MB each with mips. This is a disk, clone and export-size cost, not a runtime cost.
- Options for Gamer Grok and Graphy 2: keep the extracted PNGs only where code loads them (hero_model.gd loads *_hair_cards_flow.png and *_face_sss.png,
  which are not embedded), or switch embedded image handling so the GLB references the external PNGs. Check visually after any change.

### 3. MEDIUM: the import cache is 1.3 GB, and about 257 MB of it is leftovers
- godot_slice/.godot/imported is 1.3 GB (1,378 MB).
- 299 cached files (256.8 MB) are plain .ctex files sitting beside the current .bptc/.astc VRAM variants and are not referenced by any .import.
  They look like leftovers from before VRAM compression was switched on. Examples: leafy_grass_nor_2k (8.8 MB), asphalt_02_nor_2k (8.5 MB).
- 15 cached outputs (2.9 MB) belong to older versions or removed sources, e.g. preview_reel.mp3 (2.2 MB), mara_skateboard.glb, theo_brow_rgba.png.
- Safe to reclaim: delete godot_slice/.godot/imported and re-run the import. Only Gamer Grok should do this, and only when no Godot is running.
  Nothing breaks, because the cache is rebuilt.

### 4. MEDIUM: 195 MB of logs and run output inside the project
- godot_slice/logs is 195 MB, and 194 MB of that is godot_slice/logs/agent_runs (244 entries).
  The largest are day2_try1_godot.log (71 MB) and arcade_check.jsonl / arcade_check_b.jsonl (23 MB each).
- Across the project there are 262 log files (189.7 MB counted by extension). Several are byte-identical re-runs.
- godot_slice/renders is 41 MB of status screenshots. renders/gadgets has no .import files yet, so Godot has not imported it.
- logs/ is gitignored, so this is local clutter, but it slows copies and scratch builds. Archive it outside the project if Gamer Grok agrees.

### 5. MEDIUM: the Dive (Lampwell) 3D textures are imported lossless, with no mipmaps, and their normal maps are not flagged
- godot_slice/assets/dive/textures/*.jpg: all 18 have compress/mode=0 and mipmaps/generate=false.
- ashlar_normal_1k.jpg, block_normal_1k.jpg, bronze_normal_1k.jpg and paving_normal_1k.jpg also have compress/normal_map=0.
- Without mipmaps, these surfaces will shimmer at distance, which works against a photoreal pass. Suggested fix: mode 2, mipmaps on,
  and normal_map=1 on the *_normal_* files. Then re-render and compare with pass_sheet.
- assets/harbor_end_map.png (1070x1150) is also lossless with no mipmaps. It is probably a 2D map, so this is likely fine.

### 6. LOW: license log does not name the shipped Dive asset paths
- The linter flags assets/dive/enemies/ (4 files), assets/dive/lampwell/ (10) and assets/dive/textures/ (18) as not covered.
- They are covered in substance: art-work/LICENSES.md lines 169-176 list the Lampwell kit, Dive enemies and textures as ours or Poly Haven CC0,
  but under art-work paths (dive/lampwell/...). Add rows for the godot_slice paths to godot_slice/docs/art_assets_and_licenses.md.

### 7. LOW-MEDIUM: scene budgets cannot be read from .tscn files, because the world is built in code
- Every game scene is a single root node: scenes/main.tscn, intro.tscn, skatepark/skatepark.tscn, dive_lampwell.tscn and interiors/*.tscn.
- Scripts contain 27 light constructors (18 Omni, 5 Spot, 4 Directional), many inside loops, e.g. scripts/town_builder.gd,
  scripts/day_night.gd:205 and scripts/skatepark/skatepark.gd. There are 85 MeshInstance3D and 8 MultiMeshInstance3D constructors.
- Real per-scene counts need a runtime capture. scene_budget/capture_counts.gd does this, but it was not run: another agent's Godot
  was running, and a capture would write the project's .godot cache. Gamer Grok can run it on a copy (see note.md).
- day_night.gd already scales quality: SSAO/SSIL/SDFGI depend on the tier and on software_gpu(). The directional shadow map is 4096 (project.godot).

### 8. LOW: non-power-of-two and oversized textures
- 21 NPOT textures in 3D folders, mostly UI-like labels on props: assets/posters/poster_*_1024x1408.png (10),
  assets/props/quiet/notebook_name_log_open_inspect_nb_page_blank_2k.png (1448x2048), model-kit art 1024x704, and RAM labels 512x96.
  NPOT is acceptable for Godot VRAM compression, but mip chains are less regular. Low priority.
- 6 backdrops are 4096x512: assets/backdrops/mountains_{far,mid,near}_4096x512.png and the *_rim_ versions. These are wide panoramas, so they are probably intentional.

### 9. LOW: duplicates and optional missing references
- Exact duplicates: assets/props/quiet/notebook_name_log_{closed,open}_inspect_nb_cover_2k.png (2.0 MB) and the matching _normal.png (1.0 MB);
  assets/harbor_end_map.png = docs/harbor_end_map.png; small shared textures (mouth albedo across the three leads, and others). About 6.6 MB in total.
- Missing but optional: res://assets/characters/skate/skate_clips.json (the code checks file_exists and falls back to the procedural pose),
  res://world_kit (optional kit mount for player_build) and res://cabinets (arcade lab default).
- No orphan .import files. No broken hard references. No unused assets detected by name.
- All 66 GLB imports have meshes/generate_lods=true, so imported meshes get LODs. Runtime LOD use was not measured.

### 10. LOW: art pipeline clutter outside the game
- art-work is 4.0 GB. The face-pass renders are small (art-work/renders_skinfix_dec16*: 18 + 7.4 + 9.6 MB).
- The scratch copies /workspace/slice-skinfix-check and /workspace/slice-skinfix-merge take 1.8 GB each. Keep them until the passes are applied, then archive.
- art-work/vehicles/src/__pycache__ is a small cache folder.
- The repo root holds many godot_slice.bak-* snapshots (kept on purpose; never delete .bak files).

## What is already in good shape
- 3D textures outside Dive are VRAM-compressed with mipmaps, and normal maps are flagged correctly.
- Surface materials ship 512 / 1K / 2K tiers that follow the quality setting (scripts/pbr_lib.gd).
- Forward+ is set, with occlusion culling on and MSAA 2x.
