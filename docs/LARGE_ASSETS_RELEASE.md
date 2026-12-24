# Game assets too large for git

GitHub does not accept files over 100 MB in git, so large game files are attached to GitHub releases
instead of being committed. Download them from the release and put them back at the paths listed below.
In the asset names, two underscores stand for a slash in the repo path.

## assets-dec23 release (Dec 23, 2026)

Release: [assets-dec23](https://github.com/issdandavis/white-hat-black-tricks-godot/releases/tag/assets-dec23)

It holds 62 assets: the 8 large youtube_refs media files (7 whole files plus the 3.36 GB
zm-RT9m31Tw/video.mkv, which is split into 2 parts), the cleaned big backup archives from
cleaned-backups/, the three Dec 22 files listed further down, and other large game and tool files.

### Split file: other-agents-work/youtube_refs/zm-RT9m31Tw/video.mkv

This file is 3,359,688,549 bytes, over the 2 GB limit for one release asset, so it was split with
split -b 1900M -d -a 2 into two parts. To rejoin them after downloading both parts:

    cat zm-RT9m31Tw_video.mkv.part00 zm-RT9m31Tw_video.mkv.part01 > video.mkv
    sha256sum video.mkv   # should be 8a3466b037d48a6fa58ab80dbbaf6ec72c3c500394b780b5f0c38bc6c61e5fb8

Then put video.mkv at other-agents-work/youtube_refs/zm-RT9m31Tw/video.mkv.

### Cleaned backup archives

The original backup archives contain the private data/dorm_items.json parts list, so they are not
uploaded. cleaned-backups/ holds copies of those archives with only dorm_items.json removed; the
originals are untouched and stay on the local disk only. Each cleaned archive was checked again before
upload and none contains dorm_items.json or any private reference file.

### Asset list

| Release asset | Size (bytes) | Put back at (path in repo) | Category |
|---|---|---|---|
| other-agents-work__youtube_refs__QJ5RzuUHeko__video.mp4 | 1,057,053,617 (1.06 GB) | other-agents-work/youtube_refs/QJ5RzuUHeko/video.mp4 | youtube_refs large media |
| other-agents-work__youtube_refs__X_gGtWdyttI__video.mkv | 1,978,498,096 (1.98 GB) | other-agents-work/youtube_refs/X_gGtWdyttI/video.mkv | youtube_refs large media |
| other-agents-work__youtube_refs__eUMgrbdTOLc__video.mp4 | 519,293,602 (519.3 MB) | other-agents-work/youtube_refs/eUMgrbdTOLc/video.mp4 | youtube_refs large media |
| other-agents-work__youtube_refs__inzoi_kaneva_dec22__inzoi_pp_p2_480p.mp4 | 930,089,339 (930.1 MB) | other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_pp_p2_480p.mp4 | youtube_refs large media |
| other-agents-work__youtube_refs__inzoi_kaneva_dec22__inzoi_pp_p3_480p.mp4 | 956,393,341 (956.4 MB) | other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_pp_p3_480p.mp4 | youtube_refs large media |
| other-agents-work__youtube_refs__inzoi_kaneva_dec22__inzoi_puttputtbj_p1_480p.mp4 | 618,453,748 (618.5 MB) | other-agents-work/youtube_refs/inzoi_kaneva_dec22/inzoi_puttputtbj_p1_480p.mp4 | youtube_refs large media |
| other-agents-work__youtube_refs__zm-RT9m31Tw__audio.m4a | 106,289,623 (106.3 MB) | other-agents-work/youtube_refs/zm-RT9m31Tw/audio.m4a | youtube_refs large media |
| cleaned-backups__godot_slice.bak-2026-12-09-arcade.tgz | 354,605,972 (354.6 MB) | cleaned-backups/godot_slice.bak-2026-12-09-arcade.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-09-phase1.tgz | 351,094,353 (351.1 MB) | cleaned-backups/godot_slice.bak-2026-12-09-phase1.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-09-r2.tgz | 350,351,823 (350.4 MB) | cleaned-backups/godot_slice.bak-2026-12-09-r2.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-09-skate-hooks.tgz | 354,636,716 (354.6 MB) | cleaned-backups/godot_slice.bak-2026-12-09-skate-hooks.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-09-ui-controls.tgz | 350,361,779 (350.4 MB) | cleaned-backups/godot_slice.bak-2026-12-09-ui-controls.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-10-lan-mp.tgz | 354,659,824 (354.7 MB) | cleaned-backups/godot_slice.bak-2026-12-10-lan-mp.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-10-marlow-quince.tgz | 1,232,983,906 (1.23 GB) | cleaned-backups/godot_slice.bak-2026-12-10-marlow-quince.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-10-pacing-p1.tgz | 355,812,729 (355.8 MB) | cleaned-backups/godot_slice.bak-2026-12-10-pacing-p1.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-10-touch-controls.tgz | 1,239,941,923 (1.24 GB) | cleaned-backups/godot_slice.bak-2026-12-10-touch-controls.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-11-systems-pass.tgz | 1,282,169,918 (1.28 GB) | cleaned-backups/godot_slice.bak-2026-12-11-systems-pass.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-11-traffic.tgz | 1,265,180,356 (1.27 GB) | cleaned-backups/godot_slice.bak-2026-12-11-traffic.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-12-loop.tgz | 1,285,806,149 (1.29 GB) | cleaned-backups/godot_slice.bak-2026-12-12-loop.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-12-skatepark.tgz | 1,294,682,216 (1.29 GB) | cleaned-backups/godot_slice.bak-2026-12-12-skatepark.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-12-skatepark2.tgz | 1,296,672,575 (1.30 GB) | cleaned-backups/godot_slice.bak-2026-12-12-skatepark2.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.bak-2026-12-16-gadgets.tgz | 406,112,272 (406.1 MB) | cleaned-backups/godot_slice.bak-2026-12-16-gadgets.tgz | cleaned backup archive |
| cleaned-backups__godot_slice.wip-2026-12-11-systems-pass.tgz | 1,285,806,157 (1.29 GB) | cleaned-backups/godot_slice.wip-2026-12-11-systems-pass.tgz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_gadgets_hifi_2026-12-17T22-08-50.tar.gz | 409,466,320 (409.5 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_gadgets_hifi_2026-12-17T22-08-50.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_charm_20261221.tgz | 572,991,598 (573.0 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_charm_20261221.tgz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_dec17_sprint.tar.gz | 413,279,189 (413.3 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_dec17_sprint.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_fp_body_edit_dec20.tar.gz | 1,579,764,900 (1.58 GB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_fp_body_edit_dec20.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_husky_dec17.tar.gz | 485,612,253 (485.6 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_husky_dec17.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_m1_integration_dec18.tar.gz | 511,156,559 (511.2 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_m1_integration_dec18.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_milestone1_dec18.tar.gz | 511,081,348 (511.1 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_milestone1_dec18.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_moldable_tricks_dec17.tar.gz | 510,835,190 (510.8 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_moldable_tricks_dec17.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_polish_v2_dec17.tar.gz | 494,220,603 (494.2 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_polish_v2_dec17.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_studio_skatepark_dec17.tar.gz | 449,717,017 (449.7 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_studio_skatepark_dec17.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__workspace-backups__godot_slice_pre_visual_upgrade_dec18.tar.gz | 552,113,503 (552.1 MB) | cleaned-backups/other-agents-work/workspace-backups/godot_slice_pre_visual_upgrade_dec18.tar.gz | cleaned backup archive |
| cleaned-backups__other-agents-work__transfer__white_hat_black_tricks_godot_slice_2026-12-05.zip | 288,815,661 (288.8 MB) | cleaned-backups/other-agents-work/transfer/white_hat_black_tricks_godot_slice_2026-12-05.zip | cleaned backup archive |
| art-work__research__deep_dive_dec22__gta6_work__Noj01-ScLv8.mp4 | 255,284,515 (255.3 MB) | art-work/research/deep_dive_dec22/gta6_work/Noj01-ScLv8.mp4 | Dec 22 large file |
| audio-work__third_party__kokoro-onnx__kokoro-v1.0.onnx | 325,532,387 (325.5 MB) | audio-work/third_party/kokoro-onnx/kokoro-v1.0.onnx | Dec 22 large file |
| studio__handoff__gamer-grok__bend_wrinkles_growth__growth__real_refs__bodyparts3d__isa_BP3D_4.0_obj_99.zip | 142,717,267 (142.7 MB) | studio/handoff/gamer-grok/bend_wrinkles_growth/growth/real_refs/bodyparts3d/isa_BP3D_4.0_obj_99.zip | Dec 22 large file |
| other-agents-work__gra50_bend_wrinkles_growth__growth__real_refs__bodyparts3d__isa_BP3D_4.0_obj_99.zip | 142,717,267 (142.7 MB) | other-agents-work/gra50_bend_wrinkles_growth/growth/real_refs/bodyparts3d/isa_BP3D_4.0_obj_99.zip | large game/tool file |
| other-agents-work__gra51_skin_layer__data__jules_anim.npz | 168,343,406 (168.3 MB) | other-agents-work/gra51_skin_layer/data/jules_anim.npz | large game/tool file |
| other-agents-work__gra51_skin_layer__data__mara_anim.npz | 206,342,400 (206.3 MB) | other-agents-work/gra51_skin_layer/data/mara_anim.npz | large game/tool file |
| other-agents-work__hand-joint-ml__videos__Henle_Tutorial_Beethoven_Piano_Sonata_op_13_Pathetique_Tutorial_on_the_Technique.webm | 157,503,194 (157.5 MB) | other-agents-work/hand-joint-ml/videos/Henle_Tutorial,_Beethoven-_Piano_Sonata_op._13_“Pathétique”,_Tutorial_on_the_Technique.webm | large game/tool file |
| other-agents-work__intro-cine-logs__movie__intro.avi | 174,340,014 (174.3 MB) | other-agents-work/intro-cine-logs/movie/intro.avi | large game/tool file |
| other-agents-work__intro-cine-logs__movie_v1__intro.avi | 174,299,130 (174.3 MB) | other-agents-work/intro-cine-logs/movie_v1/intro.avi | large game/tool file |
| other-agents-work__refs__bully__ref_S0ZxW7LOVsg.mp4 | 316,183,308 (316.2 MB) | other-agents-work/refs/bully/ref_S0ZxW7LOVsg.mp4 | large game/tool file |
| other-agents-work__voice-scratch__crowd_source.npz | 256,778,394 (256.8 MB) | other-agents-work/voice-scratch/crowd_source.npz | large game/tool file |
| other-agents-work__gamedev__builds__smoke-test__windows__game.exe | 109,268,480 (109.3 MB) | other-agents-work/gamedev/builds/smoke-test/windows/game.exe | large game/tool file |
| other-agents-work__gamedev__tools__blender__blender-5.3.0-linux-x64__blender | 196,737,184 (196.7 MB) | other-agents-work/gamedev/tools/blender/blender-5.3.0-linux-x64/blender | large game/tool file |
| other-agents-work__gamedev__tools__gimp__squashfs-root__usr__lib__x86_64-linux-gnu__libLLVM.so.19.1 | 134,739,977 (134.7 MB) | other-agents-work/gamedev/tools/gimp/squashfs-root/usr/lib/x86_64-linux-gnu/libLLVM.so.19.1 | large game/tool file |
| other-agents-work__gamedev__tools__godot__Godot_v4.7.2-stable_linux.x86_64 | 146,414,384 (146.4 MB) | other-agents-work/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__android_debug.apk | 127,260,725 (127.3 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/android_debug.apk | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__android_source.zip | 214,418,211 (214.4 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/android_source.zip | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__ios.zip | 202,976,946 (203.0 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/ios.zip | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__macos.zip | 123,597,580 (123.6 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/macos.zip | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__windows_debug_x86_32.exe | 113,264,640 (113.3 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/windows_debug_x86_32.exe | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__windows_release_x86_32.exe | 122,176,000 (122.2 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/windows_release_x86_32.exe | large game/tool file |
| other-agents-work__gamedev__tools__godot__editor_data__export_templates__4.7.2.stable__windows_release_x86_64.exe | 109,268,480 (109.3 MB) | other-agents-work/gamedev/tools/godot/editor_data/export_templates/4.7.2.stable/windows_release_x86_64.exe | large game/tool file |
| other-agents-work__gamedev__tools__godot43__Godot_v4.3-stable_linux.x86_64 | 111,880,592 (111.9 MB) | other-agents-work/gamedev/tools/godot43/Godot_v4.3-stable_linux.x86_64 | large game/tool file |
| other-agents-work__gamedev__tools__twine__twine | 221,097,208 (221.1 MB) | other-agents-work/gamedev/tools/twine/twine | large game/tool file |
| other-agents-work__gamedev__tools__vscodium__codium | 224,550,136 (224.6 MB) | other-agents-work/gamedev/tools/vscodium/codium | large game/tool file |
| zm-RT9m31Tw_video.mkv.part00 | 1,992,294,400 (1.99 GB) | other-agents-work/youtube_refs/zm-RT9m31Tw/video.mkv | youtube_refs large media (split part) |
| zm-RT9m31Tw_video.mkv.part01 | 1,367,394,149 (1.37 GB) | other-agents-work/youtube_refs/zm-RT9m31Tw/video.mkv | youtube_refs large media (split part) |

## Dec 22 large files

These three files were set aside on Dec 22 for an assets-dec22 release, which was never created.
They are now attached to [assets-dec23](https://github.com/issdandavis/white-hat-black-tricks-godot/releases/tag/assets-dec23) instead (see the asset list above):

| File (path in this repo) | Size | What it is |
|---|---|---|
| art-work/research/deep_dive_dec22/gta6_work/Noj01-ScLv8.mp4 | 255 MB | GTA 6 research video used for the Dec 22 art deep dive |
| audio-work/third_party/kokoro-onnx/kokoro-v1.0.onnx | 326 MB | Kokoro TTS voice model used by the audio work |
| studio/handoff/gamer-grok/bend_wrinkles_growth/growth/real_refs/bodyparts3d/isa_BP3D_4.0_obj_99.zip | 143 MB | BodyParts3D 4.0 anatomy reference meshes (growth reference) |

All of these paths are listed in .gitignore so the local copies are not committed by accident.
