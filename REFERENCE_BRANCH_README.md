# Reference branch: White Hat, Black Tricks game reference material

Created Fri Dec 25, 2026 (PT) from main at 45609b355. Snapshot taken about 6:04 PM PT; the cover and engine-quality folders were still being worked on, so later files in them are not here. This branch is main plus the game reference material listed below. main itself was not changed.

## Added on this branch

| Folder | What it is |
|---|---|
| art-work/cover_art_dec25/ | Dec 25 cover work: reference/issac_cover_target_dec25.webp (the night-harbor cover target), renders/, models/ (Jules and Mara source GLBs used for the cover), scripts/, work/ (diagnostic renders, logs, texture dumps) |
| art-work/cover_mara_handhair_dec25/ | Dec 25 Mara hand/hair cover work in progress: model copy, scripts, profile log |
| art-work/engine_quality_dec25/ | Dec 25 engine-quality outputs: sss_and_albedo_sheet.png, renders/ (the before_ Jules and Mara face and medium shots), before.log, import.log, vk_probe.log, plus godot_copy_outputs/ (the files the engine-quality pass added or changed inside its copy of the game: tools/eq_render.gd and the Jules/Mara face SSS lift textures) |
| refs/whbt_character_quality_dec25.md, refs/whbt_quality_dec25/ | Character render quality findings, the cover target copy, and texture sheets |
| refs/repo_sort_dec24/groups.md, yt.md | Dec 24 repo inventory summaries, including the YouTube reference breakdown |
| cover_quality_research/, cover_quality_research_dec25/ | Dec 25 character/cover quality research: findings, reports, crops, texture sheets, helper scripts |

## Already on main (not duplicated here)

- docs/research/game_reference_roundup_2026-12-23.md and docs/research/game_repo_inventory_2026-12-24.md (identical to the copies in /workspace/refs)
- other-agents-work/youtube_refs: 518 tracked files (frames, contact sheets, transcripts, metadata, and the videos under 100 MB)
- other-agents-work/refs/bully: Bully reference notes and the 360p clip

## YouTube reference media too large for git (over GitHub's 100 MB file limit)

These are game references. They are not in git on any branch; they are published as assets on the assets-dec23 release, and the same files are in /workspace/youtube_refs on the work box.

| File | Size |
|---|---:|
| other-agents-work/youtube_refs/QJ5RzuUHeko/video.mp4 | 1,057,053,617 bytes |
| other-agents-work/youtube_refs/X_gGtWdyttI/video.mkv | 1,978,498,096 bytes |
| other-agents-work/youtube_refs/eUMgrbdTOLc/video.mp4 | 519,293,602 bytes |
| other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_puttputtbj_p1_480p.mp4 | 618,453,748 bytes |
| other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_pp_p2_480p.mp4 | 930,089,339 bytes |
| other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_pp_p3_480p.mp4 | 956,393,341 bytes |
| other-agents-work/youtube_refs/zm-RT9m31Tw/audio.m4a | 106,289,623 bytes |
| other-agents-work/youtube_refs/zm-RT9m31Tw/video.mkv | 3,359,688,549 bytes |

Also over the limit: other-agents-work/refs/bully/ref_S0ZxW7LOVsg.mp4 (316,183,308 bytes), also on the assets-dec23 release.

## Left out on purpose

- art-work/engine_quality_dec25/godot_copy/: a full duplicate copy of the game project (about 2.4 GB, including a 1.5 GB .godot import cache). Only its new output files were copied, into godot_copy_outputs/.
- Python __pycache__ folders and other-agents-work/youtube_refs/.venv-whisper (a tool environment, not reference media).
- Private material: /workspace/private-refs/dec16_issac_photos/, /workspace/room-reference-photos/ (photos of Issac's room, one showing his face), lore/issac_lore.pdf and .txt, the private hand reference photos, and the untracked DO_NOT_SHIP hand comparison sheets.
