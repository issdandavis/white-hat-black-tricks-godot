# White Hat, Black Tricks — Chapter 1 starter kit

Unbuilt Unreal Engine 5 source and a chaptered design spec for the Harbor State College prologue. This project was **not compiled on the machine that authored it** (no GPU, not enough RAM for the UE5 editor). Open it in **UE 5.4 or later** on Issac's Windows laptop.

Working title: **White Hat, Black Tricks**. First playable chapter: **Arrival** — car-ride hack (including a fictional CSSID faculty-chief plant), cyberspace flight, a Final Fantasy-quality curb cinematic that blends into Watch Dogs-style gameplay (Bully art), a cafe stop, a hat-chase QTE, a campus tour, a roof sneak-in, an underground fight club with a scripted-loss gauntlet, and a 'well, actually…' reveal.

## What is in this folder

- [PROLOGUE_AND_DORM_SPEC.md](PROLOGUE_AND_DORM_SPEC.md) — index of the chaptered spec.
- [Chapters/01_Arrival/](Chapters/01_Arrival/) — numbered section files (Overview, Intro, Prologue, Character Design, Arrival Action, Cafe and Hat Chase, Gym Basement Dorm, Cutscenes and Assets, Campus Tour, Roof Sneak-In, Fight Club, Chief Reveal).
- `CollegeHacker.uproject` plus `Source/` and `Config/` — a minimal C++ game module. **It has never been built.** There is no `Binaries/` folder, no Visual Studio solution, and no cooked content.
- `Content/Input/` and `Content/Maps/` — placeholders. You create the Input Action assets and maps in the editor (the names are listed in `Config/DefaultInput.ini` and in [Chapters/01_Arrival/07_Cutscenes_and_Assets.md](Chapters/01_Arrival/07_Cutscenes_and_Assets.md)).

Do not push this kit to GitHub unless you decide to later. Nothing here has been published.

## Target machine

Issac's Windows laptop:

- GPU: **NVIDIA GTX 1660 Ti** (laptop)
- CPU: **Intel i7-10750H**
- RAM: **12 GB** (tight for the UE5 editor — close browsers and other apps, and consider a larger Windows page file)
- Display target: **1080p Medium**, 30–60 fps in the Chapter 1 block

## Disk space (read this first)

A usable UE 5.4 install plus Visual Studio, this project, shaders, and a Derived Data Cache typically wants **60–100 GB** free.

- Engine itself: roughly 40–50 GB.
- Visual Studio 2022 with the Game development with C++ workload: roughly 10–20 GB, depending on optional SDKs.
- Intermediates, DDC, and compiled shaders will grow after the first open and the first play.

**The C: drive is nearly full. Do not install the engine to C:.**

After the **2 TB drive upgrade**, install the Epic Games Launcher library and Unreal Engine 5.4+ on that new drive (for example `D:\EpicGames` and `D:\UE\UE_5.4`). Put this project there too.

The **SanDisk external** is only a temporary option until the 2 TB internal drive is in. USB externals are slower and more prone to editor hitching, long shader compiles, and flaky builds. If you have to use it, plug it into a stable USB 3 port, do not let the drive sleep, and move the engine and project onto the 2 TB drive as soon as you can.

## 1. Install Visual Studio 2022

1. Install [Visual Studio 2022](https://visualstudio.microsoft.com/) Community (or any paid SKU you already have).
2. In the installer, enable the workload **Game development with C++**.
3. Confirm the optional pieces that workload offers for Unreal: the latest **MSVC v143** toolset, the **Windows 10/11 SDK**, and **.NET desktop** if listed. You do not need the full Unity or Azure extras.
4. Reboot if the installer asks.

UE 5.4's Visual Studio setup notes live in Epic's current documentation: [Setting Up Visual Studio](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine).

## 2. Install Epic Games Launcher and UE 5.4+

1. Install the [Epic Games Launcher](https://store.epicgames.com/download).
2. Open **Unreal Engine** → **Library** → **Engine Versions** → **Install**.
3. Choose **5.4** or newer (5.4 is the version this `.uproject` associates with). 5.5 or 5.6 should open it after a one-time project upgrade prompt.
4. Set the install path to the **2 TB drive** (or, temporarily, the SanDisk). Do not use C: if it is out of space.
5. In the options panel, you can skip Android, iOS, and Linux if you only need a Windows editor for this slice. Keep **Editor** and **Win64** target support.

The first engine launch will still compile a lot of shaders. Plug in the laptop.

## 3. Open this project (unbuilt)

1. Copy or unzip this folder onto the 2 TB drive (preferred) or another fast disk.
2. Right-click `CollegeHacker.uproject` → **Generate Visual Studio project files** if that item is present (it appears after the engine is installed and the `.uproject` file type is associated).
3. Or just double-click `CollegeHacker.uproject`. The editor will offer to compile the `CollegeHacker` module the first time. Let it. The first compile on an i7-10750H can take several minutes.
4. If Windows asks which Engine version to use, pick 5.4 or later.
5. After the editor opens, it may warn that `L_Prologue` (or the startup map) is missing. That is expected. Create the maps listed below, then set them in **Project Settings → Maps & Modes**, or edit `Config/DefaultEngine.ini`.

If compile fails, the usual causes are: Visual Studio workload not installed, the project sitting on a disconnected external drive, or C: filling up with intermediates. Move `Intermediate/` and the engine's DDC onto the 2 TB drive if needed (Editor Preferences → General → Global → Derived Data).

## 4. First-time editor setup

1. Create a Blueprint subclass of `CHPrologueGameMode` named `BP_PrologueGameMode`, and a subclass of `CHProloguePlayerController` named `BP_ProloguePlayerController`. Set the GameMode's player controller class to that controller.
2. Under `Content/Input/`, create the Input Mapping Contexts and Input Actions listed in `Config/DefaultInput.ini`. Assign them on `BP_ProloguePlayerController`.
3. Create `Content/Maps/L_Prologue`, `L_HarborBlock`, and `L_FratBasement` (the frat house basement; was `L_GymBasement`) (or one map with sublevels). Greybox the basement from [Chapters/01_Arrival/06_Gym_Basement_Dorm.md](Chapters/01_Arrival/06_Gym_Basement_Dorm.md).
4. Create a Material Parameter Collection `MPC_Cyberspace` with a scalar `ColorFill` and a vector `PhosphorTint`. Assign it on a `UCHCyberspaceColorFillController`.
5. Place or spawn `ACHHackMinigameManager` as needed. The GameMode already spawns one at BeginPlay and already has a `UCHQTESequenceComponent`. Place `ACHTourGuideNPC` (Ski) near the quad fence when you dress the hat-chase path.

## 5. Suggested scalability for a GTX 1660 Ti

Use these as Project Settings and editor viewport defaults while you greybox. The repo already turns **Lumen off** and leaves **Nanite on** in `Config/DefaultEngine.ini`.

| Setting | Suggestion |
|---------|------------|
| Resolution | 1080p in PIE and in a packaged test |
| Scalability | **Medium** (or High shadows only if you still have 30+ fps) |
| Lumen | **Off** for everyday work. Software Lumen is an optional look-dev toggle only; it is heavy on this GPU and on 12 GB of system RAM. Hardware Lumen is not recommended on a 1660 Ti. |
| Reflections | Screen Space (already set) |
| Nanite | **On** for static campus and basement meshes. Fine on this GPU. Check foliage, outlines, and animated meshes per asset. |
| Virtual Shadow Maps | Off |
| Ray tracing | Off (already set) |
| Anti-aliasing | TAA (already set) or FXAA if you need frames |
| Editor viewport | 1080p, uncheck realtime when you are not looking, and close extra viewports |
| RAM hygiene | Close Chrome and other heavy apps before compiling. 12 GB is enough to work if the page file is healthy; it is not enough to leave everything open. |

If the editor is unstable, start the project with `-dx11` once to compare, still at 1080p Medium.

## C++ module map

All of this is source only. It is meant to look and compile like ordinary UE 5.4 game code once you open it on the laptop.

| Class | File | Role |
|-------|------|------|
| `ACHPrologueGameMode` | `Source/CollegeHacker/CHPrologueGameMode.*` | Chapter 1 beats, context swaps, hat-chase QTE start |
| `ACHProloguePlayerController` | `CHProloguePlayerController.*` | Enhanced Input, including QTE X / Y / B |
| `ACHHackMinigameManager` | `CHHackMinigameManager.*` | Timer, switches, score, bonus tier |
| `UCHCharacterSeedGenerator` | `CHCharacterSeed.*` | Seeded face / height / build / hobby |
| `UCHCyberspaceColorFillController` | `CHCyberspaceColorFillController.*` | Black-green to full color by distance |
| `UCHQTESequenceComponent` | `CHQTESequenceComponent.*` | Fence QTE windows (jump, vault, kick) |
| `ACHTourGuideNPC` | `CHTourGuideNPC.*` | Recruitable tour guide (Ski). Never stalks. |
| `ACHFightGauntletManager` | `CHFightGauntletManager.*` | Fight-club waves; final wave is a scripted loss. |

## License and tone notes

Unreal Engine is free to start under Epic's standard terms. A 5% royalty applies only after **$1 million** USD of lifetime gross revenue for a product that ships UE code (and other terms can apply; re-read [Epic's license](https://www.unrealengine.com/en-US/license) before you ship).

Every hack scene in this kit is a fictional HarborNet puzzle. Do not add real exploits, real targets, or live attack steps.

Reference games (Bully, Watch Dogs, Assassin's Creed, Final Fantasy cinematics, Saints Row 2, COD Mobile's touch layout) are feel references only. They are not crossovers or partnerships.

## Vertical-slice backend (Python, no UE5 needed)

Pure Python 3 standard library; runs on the bot computer. Everything is fictional and defensive. (An older prototype lives in `tools/campusos/`; this backend is separate and does not touch it.)

```bash
cd /workspace/college-hacker-game
python3 -m campus_os byte 72                 # many views of one byte (binary, balanced ternary, hex, ASCII)
python3 -m campus_os inspect 484e010568656c6c6fb0   # fictional HarborNet frame + anomaly tags
python3 -m campus_os run my_code.py --entry analyze  # run a file in the sandbox
python3 -m campus_os serve --port 8765       # JSON/HTTP bridge for UE5 (127.0.0.1 only)
                                             #   GET /health, POST /byte /inspect /run /lab/submit
python3 -m labs.last_bus_lab --starter       # Lab 1 starter code (last-bus ridership)
python3 -m labs.last_bus_lab --solve         # reference solution: grades, prints receipt, unlocks tool
python3 -m labs.last_bus_lab --file mine.py  # grade your own analyze(rows)
python3 -m campus_os tool transit [--profile p.json] [--night 2026-09-02] [--json]
                                             # Transit Log Parser; locked until the last-bus lab is passed
python3 -m defender                          # normalized-LMS defender demo with hashed receipts
python3 -m pytest tests -q                   # or: python3 -m unittest discover -s tests -t .
```

- `campus_os/`: in-memory fake FS with consent tokens (`vfs.py`), byte/frame inspector, AST-allowlist sandbox run in a `-I -S` subprocess with timeout and rlimits (`sandbox.py`, `_runner.py`), CLI and HTTP bridge.
- `labs/`: `last_bus_lab.py` plus `data/last_bus_ridership.csv` (regenerate with `labs/data/make_dataset.py`). Passing writes a hash-chained evidence receipt and unlocks `harbornet_transit_log_parser` in `.harbor_state/profile.json`.
- `defender/`: `nlms.py` (`w <- w + mu*e*x/(eps+||x||^2)`), seeded `events.py`, `gate.py` (high-harm recall must not drop, then precision floor, F2 reported), `receipts.py` (append-only SHA-256 chain with parent hashes; promoted and rejected candidates are both kept).
- `campus_os/transit.py`: the **HarborNet Transit Log Parser** tool. It makes seeded fictional nightly logs in the in-memory VFS, reads them with a read-only consent token (revoked afterward, receipt returned), counts riders per stop per night, flags sensor dropouts, silent gaps and garbled lines, and prints a short summary with a small mystery hook (the dropouts line up with a registrar sync ping and an odd Wi-Fi name). Also available as `POST /tool/transit` on the bridge.
