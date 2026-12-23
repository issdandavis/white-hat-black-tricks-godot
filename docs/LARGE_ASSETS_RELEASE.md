# Game assets too large for git (Dec 22, 2026)

GitHub does not accept files over 100 MB in git, so these three game files are attached to the
[assets-dec22 release](https://github.com/issdandavis/white-hat-black-tricks-godot/releases/tag/assets-dec22)
instead of being committed. Download them from there and put them back at the paths below.

| File (path in this repo) | Size | What it is |
|---|---|---|
| `art-work/research/deep_dive_dec22/gta6_work/Noj01-ScLv8.mp4` | 255 MB | GTA 6 research video used for the Dec 22 art deep dive |
| `audio-work/third_party/kokoro-onnx/kokoro-v1.0.onnx` | 326 MB | Kokoro TTS voice model used by the audio work |
| `studio/handoff/gamer-grok/bend_wrinkles_growth/growth/real_refs/bodyparts3d/isa_BP3D_4.0_obj_99.zip` | 143 MB | BodyParts3D 4.0 anatomy reference meshes (growth reference) |

These paths are listed in `.gitignore` so the local copies are not committed by accident.
