# Gamedev Center — /workspace/gamedev

Portable, free/open-source game dev toolkit for Issac's projects (Spiral Forge RPG: Godot 4 + GridMap + Python backend; ChoiceScript interactive fiction).
Everything lives under `/workspace/gamedev`, so it survives a full computer update. No accounts are signed in.

**Other bots (e.g. Gamer Grok): start here**
```bash
/workspace/gamedev/setup.sh              # once after a box update (PATH, apt libs, launchers, git-lfs). Idempotent.
export PATH=/workspace/gamedev/bin:$PATH # or open a new shell
/workspace/gamedev/docs/verify.sh        # prints every tool's version (GUI apps run under xvfb-run)
```
This box has **no GPU/Vulkan**, so the `godot` and `godot43` wrappers add `--rendering-driver opengl3` automatically for GUI runs. They don't add it for `--headless`, `--version` or `--export-*`. GUI apps need a display: use `DISPLAY=:2` (bot desktop) or `xvfb-run -a <cmd>` for headless runs.

## Tools

| Tool | Version | Install path | Launch command |
|---|---|---|---|
| Godot (self-contained, `._sc_`) | 4.7.2.stable.official.ed1daf0bf | `tools/godot/Godot_v4.7.2-stable_linux.x86_64` | `godot` (editor: `godot -e --path <proj>`) |
| Godot 4.3 (self-contained, `._sc_`) | 4.3.stable.official.77dcf97d8 | `tools/godot43/Godot_v4.3-stable_linux.x86_64` | `godot43` — **use this to open Spiral Forge** so its project files stay on 4.3 and are not upgraded by 4.7.2 |
| Godot export templates (all platforms) | 4.7.2.stable | `tools/godot/editor_data/export_templates/4.7.2.stable/` | used by `godot --headless --export-release` |
| Blender (portable, `portable/` config dir) | 5.3.0 | `tools/blender/blender-5.3.0-linux-x64/` | `blender` (`blender -b ...` headless) |
| Krita (extracted AppImage) | 6.0.5 | `tools/krita/squashfs-root/AppRun` | `krita` |
| Pixelorama (self-contained, `._sc_`) | 1.2.4 (Godot 4.7.1) | `tools/pixelorama/Pixelorama-Linux-64bit/` | `pixelorama` |
| GIMP (extracted official AppImage) | 3.2.8 | `tools/gimp/squashfs-root/AppRun` | `gimp` |
| Audacity (extracted AppImage) | 4.0.2 | `tools/audacity/squashfs-root/AppRun` | `audacity` |
| LMMS (extracted AppImage) | 1.2.2 | `tools/lmms/squashfs-root/AppRun` | `lmms` |
| Tiled (extracted AppImage) | 1.12.2 | `tools/tiled/squashfs-root/AppRun` | `tiled` |
| VSCodium (portable `data/`) | 1.143.17232 | `tools/vscodium/` (extensions+settings in `tools/vscodium/data/`) | `codium` |
| └ godot-tools extension | geequlim.godot-tools 2.7.1 | `tools/vscodium/data/extensions/` | preconfigured `godotTools.editorPath.godot4=/workspace/gamedev/bin/godot` |
| Twine 2 (portable Electron) | 2.12.1 | `tools/twine/` (prefs: `tools/twine/data/`; library: `~/Twine -> projects/twine-library`) | `twine` |
| ChoiceScript (git clone dfabulich/choicescript) | commit 60a6c3e (2026-05-29) | `tools/choicescript/` | `choicescript serve\|quicktest\|randomtest\|compile [out.html]` |
| itch.io butler (NOT logged in) | v15.32.0 | `tools/butler/butler` | `butler` (`butler login` is up to Issac) |
| Python venv (pygame-ce, pytest) | Python 3.13.5, pygame-ce 2.5.8, pytest 9.2.0 | `venv/` | `gamedev-python`, `gamedev-pip`, or `source /workspace/gamedev/venv/bin/activate` |
| Node.js (system, LTS "Krypton") | v24.22.1 / npm 11.21.1 | `/usr/local/bin/node` | `node`. `setup.sh` installs portable Node LTS to `tools/node` if it's missing |
| git / git-lfs / gh (apt/system) | git 2.47.3, git-lfs 3.6.1, gh 2.103.0 | `/usr/bin`, `/usr/local/bin/gh` | `git`, `git lfs`, `gh` (`setup.sh` reinstalls via apt) |

Settings for extracted AppImages are stored in `tools/<tool>/config` (the wrappers set `XDG_CONFIG_HOME`), so they persist across box updates.

## Layout
```
bin/        launch wrappers (put on PATH by setup.sh)
tools/      portable installs
projects/   _template + symlinks to existing games + twine-library
assets/     shared art/audio/model assets
builds/     export output (builds/smoke-test = proof build)
docs/       verify.sh, verify-output.txt, desktop/*.desktop + icons
venv/       Python venv
setup.sh    restore script after a box update
```

## Godot starter template — projects/_template
GL Compatibility renderer, with `scenes/main.tscn`, `scripts/main.gd`, `tests/test_smoke.gd`, and `export_presets.cfg` presets for **Linux**, **Web** and **Windows**. It includes a Godot `.gitignore` and a `.gitattributes` that puts binary assets in Git LFS (png/jpg/webp/wav/ogg/mp3/glb/gltf/fbx/blend/kra/xcf/pxo/ttf/otf/zip/mmpz). It's a git repo on `main` with LFS hooks.
```bash
cp -r /workspace/gamedev/projects/_template /workspace/gamedev/projects/my-game
cd /workspace/gamedev/projects/my-game && rm -rf .git && git init -b main && git lfs install --local
godot --headless --path . --import                                  # first import
godot --headless --path . -s res://tests/test_smoke.gd             # smoke test
godot --headless --path . --export-release "Linux" ../../builds/my-game/linux/game.x86_64
godot --headless --path . --export-release "Web"   ../../builds/my-game/web/index.html
godot --headless --path . --export-release "Windows" ../../builds/my-game/windows/game.exe
```
For a Web build to run in a browser, serve it over http (e.g. `gamedev-python -m http.server -d ../../builds/my-game/web`). The template's Web preset uses the no-threads variant, so it doesn't need COOP/COEP headers.

## Projects (symlinks; the originals were not moved)
| Link | Target | Notes |
|---|---|---|
| `projects/spiral-forge` | `/workspace/scbe/game/godot` | "Spiral Forge" Godot project, made in **Godot 4.3 / Forward+**. Open it with `godot43 -e --path /workspace/gamedev/projects/spiral-forge` (or the "Godot 4.3 (Spiral Forge)" launcher) so 4.7.2 does not upgrade its project files. Do **not** open it with `godot` (4.7.2). The `godot43` wrapper already adds `--rendering-driver opengl3` on this box (no Vulkan). Forward+ still needs Vulkan, so switch the project to Compatibility in the 4.3 editor if the 3D view is blank. |
| `projects/spiral-engine` | `/workspace/scbe/game/spiral-engine` | Vite/React Spiral Engine front end |
| `projects/college-hacker-game` | `/workspace/college-hacker-game` | Unreal project (`.uproject`). Unreal isn't installed, per the ground rules |
| `projects/twine-library` | real folder | Twine 2 story library (`~/Twine` points here) |

## ChoiceScript
`choicescript` works in `tools/choicescript/web/mygame/scenes/*.txt`. `quicktest` checks that every branch compiles, `randomtest` runs random playthroughs, `serve` starts a local http server, and `compile` writes a single HTML file to `builds/choicescript/output.html`.

## Desktop launchers
Canonical copies are in `docs/desktop/gamedev-*.desktop` (Godot 4.7.2, Godot 4.3 (Spiral Forge), Blender, Krita, Pixelorama, GIMP, Audacity, LMMS, Tiled, VSCodium, Twine). `setup.sh` installs them to `~/.local/share/applications/`, and to `~/Desktop/` if that folder exists.

## setup.sh does
1. Adds `/workspace/gamedev/bin` to PATH in `~/.bashrc` and `~/.profile` (guarded, so it's only added once).
2. Installs apt packages: git, git-lfs, gh, xz/unzip/zstd, xvfb, and the GL/X11/xcb/GTK/NSS/ALSA/Pulse/JACK/FUSE runtime libs. It skips anything already installed or unavailable. Use `--no-apt` to skip this step.
3. Runs `git lfs install`.
4. Installs a portable Node LTS fallback if the system Node is missing.
5. Installs the desktop launchers.
6. Links `~/Twine` and restores the self-contained markers.

## Proof (2026-12-03)
Headless exports of `_template` are in `builds/smoke-test/{linux,web,windows}`. The Linux binary ran headless and printed `Template v0.1.0 running on Godot 4.7.2-stable (official)`. The ChoiceScript `QUICKTEST PASSED`, and Blender headless `bpy` loaded. The full version log is in `docs/verify-output.txt`.
