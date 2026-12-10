# White Hat, Black Tricks — Research Notes and Implementation Roadmap

**Project:** *White Hat, Black Tricks* (working title; alternatives in the design doc: Harbor State, or Punches Up)  
**Date:** 3 December 2026, Pacific Time  
**Purpose:** Cross-reference the saved design doc against the existing `/workspace/college-hacker-game` starter kit, then record a $0 / open-source, sandbox-only technical plan for CampusOS / HarborNet, data-driven NPC and reputation systems, and the Unreal Engine 5 first-party stack.  
**Method:** Compared the unmodified design doc with the files already in the project tree. Consulted official documentation and primary technical pages on 3 December 2026, Pacific Time. Did not invent implementation that is not in the repo, and did not add real exploits, real targets, or live attack steps.

These notes are research and a roadmap, not a build and not a license or partnership.

---

## Files saved (this pass)

| File | Path |
|---|---|
| Design doc (complete, unmodified bytes of the attached export) | `/workspace/college-hacker-game/docs/designs/white-hat-black-tricks-design-doc.md` |
| Same design doc, symlink for other bots | `/workspace/gamedev/docs/designs/white-hat-black-tricks-design-doc.md` |
| These research notes | `/workspace/college-hacker-game/docs/designs/white-hat-black-tricks-research-notes.md` |
| Same notes, symlink | `/workspace/gamedev/docs/designs/white-hat-black-tricks-research-notes.md` |
| Folder index (new) | `/workspace/college-hacker-game/docs/designs/README.md` |

The design doc is 54,065 bytes, 361 newline-separated lines, no trailing newline, SHA-256 `bb2a9530f70017036373eaa8b0d253beade36e064dc0c1d1eb4f5d5f34a16d66`. That hash matches the attached source file. No existing project file was moved, overwritten, or deleted. Nothing was pushed. The project still has no git repository (no `.git`, no remote).

A live Page version of the same design also exists in the library as "White Hat, Black Tricks: Design Doc" (`https://cursor.com/canvas/store-ee4f8ab6-bacf-453c-a849-b030b1c204d0/55cac1c7-9983-4e3a-8176-90db27dc41ea`). The file saved above is the attached text export, not a re-export of the canvas source.

---

## What already exists versus what is new in the design doc

### Already in `/workspace/college-hacker-game`

This folder is an **unbuilt Unreal Engine 5.4 C++ starter kit** for Chapter 1, *Arrival*. The project README states it was not compiled on the authoring machine (no GPU, not enough RAM for the editor) and should be opened on Issac's Windows laptop (GTX 1660 Ti, i7-10750H, 12 GB RAM) after installing Visual Studio and UE 5.4+ on the 2 TB drive, not on C: (`README.md`; `CollegeHacker.uproject` has `"EngineAssociation": "5.4"`).

Present today:

- Working title, setting, and protagonist already match the design doc: *White Hat, Black Tricks*, Harbor State College, Jules.
- A chaptered Chapter 1 packet under `Chapters/01_Arrival/` (overview through the CSSID / "well, actually…" chief reveal), plus `PROLOGUE_AND_DORM_SPEC.md` as the index. The index already points at the broader design doc canvas.
- Sandbox rule already written into the chapter overview and the hack manager: every hack stays on fictional HarborNet; no real exploits, no real targets, no live attack teaching.
- Habits no-stalking rule already encoded on `ACHTourGuideNPC` (Ski never seeks, follows, or stalks; tours are player-requested and authored).
- Unbuilt C++ module `CollegeHacker` with these classes (source only; no `Binaries/`, no cooked maps):

  | Class | Role already stubbed |
  |---|---|
  | `ACHPrologueGameMode` | Chapter 1 beat list and context swaps |
  | `ACHProloguePlayerController` | Enhanced Input, including QTE X / Y / B |
  | `ACHHackMinigameManager` | Timed **switch-and-prompt** housing-server puzzle, score, bonus tiers, fictional CSSID plant flag |
  | `UCHCharacterSeedGenerator` | Face / height / build / hobby seed from minigame form choices |
  | `UCHCyberspaceColorFillController` | Black-green to full color by distance |
  | `UCHQTESequenceComponent` | Fence QTE windows |
  | `ACHTourGuideNPC` | Recruitable tour guide (Ski) |
  | `ACHFightGauntletManager` | Fight-club waves; final wave is a scripted loss |

- Config already turns **Lumen off**, leaves **Nanite on**, disables ray tracing and virtual shadow maps, and targets TAA (`Config/DefaultEngine.ini`). Plugins enabled in the `.uproject` are **Enhanced Input** and the editor-only Modeling Tools. The game module depends on Core, Engine, Enhanced Input, UMG, and Slate — not Gameplay Abilities, Common UI, Pose Search, Control Rig, StateTree, or Smart Objects.
- `Content/Input/` and `Content/Maps/` are placeholders only. There are no maps, no Input Action assets, no CampusOS service, no Python labs, and no tests.
- Supporting material already on disk, left untouched: `lore/issac_lore.txt` and `lore/issac_lore.pdf`, plus `/workspace/college-hacker-game.zip`. `/workspace/gamedev/projects/college-hacker-game` is already a symlink to this tree.

### New in the attached design doc (not implemented in the repo)

The design doc's own status line is "Design only, as of 3 Dec 2026, Pacific Time. This is not a build and not a licensed partnership." The systems below exist as design, not as code:

- Campaign spine: a four-quarter first year that can continue into later years of work and home life; class mini-games with real grades; an in-game degree as a campaign flag, not a credential.
- Class roster and grade-scaling table: Intro to Python, Shell and Systems, Networking (HarborNet traces), Discrete Math, Accounting, and Gym / Composition, each with Normal / New Game+ / Hardcore rules.
- The **out-of-process CampusOS** service: a diegetic PC whose interpreter runs outside the Unreal process, "ideally inside a WASM sandbox with no host filesystem and no real network," talking over a local named pipe or localhost socket. "Do not embed CPython in the Unreal process." Player scripts live only on a fake volume and in a SaveGame snapshot, and may be bound as a Gameplay Ability only after course tests pass.
- Punch-up / punch-down **faction reputation** (no single good-evil bar) across service staff, first-years, prestige cliques, faculty, campus security, the curiosity club, and the Act II unit.
- **Habits and Relationships** tiers (Scripted 0–2 visits, Familiar 3–7, Adaptive 8+), compact SaveGame memory, and a hard rule that NPCs never gain a "seek Jules" goal.
- The **AI-defense loop**: a logged, replayable Widrow-Hoff / LMS linear defender trained only on sandboxed HarborNet features, never on real networks or working exploits.
- Act I–II beat sheet and the last-bus essay, with Mara as the coffee-regular example.
- MVP vertical slice: one World Partitioned, fully enterable block; Sims-like schedules; Motion Matching locomotion; a real Python lab on the sandboxed PC; the bag-on-the-railing confrontation; Mara through the Familiar tier; a lingerable last-bus ride; a tiny HarborNet diagnosis; a defender toy. No Act II and no degree track in the slice.
- Touchstone research (Bully, Project Zomboid, The Sims, The Darkness, Life is Strange, Conker, Magna Cum Laude, Dog's Life, GTA IV/V) and open-licensed pedagogy notes (Ohio State argument lesson; Software Carpentry Python lesson).

### Opening-beat tension (do not silently merge)

The **Arrival kit** and the **design-doc vertical slice** share the setting, Jules, HarborNet, the sandbox rule, Bully-readable art, and the Habits no-stalking guardrail. They do **not** share the same first-playable plot.

- Arrival (already written and stubbed in C++): first-person car-ride hack, fictional CSSID faculty-chief plant, cyberspace flight, cafe, hat-chase QTE, Ski's tour, roof sneak-in, underground fight club, scripted-loss gauntlet, "well, actually…" reveal.
- Design-doc Fall slice: orientation and first campus PC login, first Python lab, Mara at the union cafe, bag-on-the-railing punch-up, last-bus essay, lingerable hangouts.

Treat this as an open story question, not as a bug in either document. A reasonable later split is Arrival as a cinematic Chapter 1 path and the design-doc slice as the systems-proving vertical slice. This pass does not rewrite either narrative.

---

## CampusOS / HarborNet sandbox

### What the design doc requires

The in-game PC is a teaching environment, not Unreal's editor Python and not a real OS. HarborNet hosts must never resolve on the public internet. The recommended shape is:

1. Unreal (or, on this Linux box, a test harness) launches a **separate CampusOS process**.
2. The two sides talk over a **localhost socket** now, and a **named pipe** later on Windows.
3. The student interpreter lives in that process, inside a **WASM sandbox with no host filesystem and no real network**, or in a tightly jailed teaching runtime.
4. Messages in: keystrokes and editor state. Messages out: terminal output plus structured events (`lab passed`, `tool unlocked`, `defender alert`, `grade written`).
5. If CampusOS crashes, the game stays up and can restart the jail.
6. An in-process WASM runtime with the same isolation rules is an acceptable MVP fallback if a second process is too heavy.
7. Scripts are stored only in the fake volume and its SaveGame snapshot.

### Recommended interpreter: CPython-as-WASI guest under Wasmtime

This is the closest official, $0 match to "real Python in a WASM sandbox."

CPython documents WASI as a supported platform. PEP 11 currently lists `wasm32-unknown-wasip3` (WASI SDK, Wasmtime) in the **Tier 2** table, and the WASI notes in that PEP say WASI became Tier 2 starting with Python 3.13 (von Löwis and Cannon, PEP 11). PEP 816, which records WASI/SDK targets, lists Python 3.13 and 3.14 as WASI 0.1 with WASI SDK 24, notes that WASI 0.2 was skipped in favor of going on to WASI 0.3, and warns that WASI SDK 26 and 27 should be skipped because of a hang bug (Cannon, PEP 816). Those two PEPs should be read together: the current Tier 2 triple is the wasip3 path, while 3.13/3.14 release branches are recorded against WASI 0.1 / SDK 24.

The official Python Developer's Guide tells you how to cross-compile a WASI guest and names **Wasmtime** as the example host. The convenience commands, quoted from that guide, are:

- Python 3.15+: `python Platforms/WASI build --quiet -- --config-cache --with-pydebug`
- Python 3.14: `python Tools/wasm/wasi build --quiet -- --config-cache --with-pydebug`
- Python 3.13: `python Tools/wasm/wasi.py build --quiet -- --config-cache --with-pydebug`

(Python Software Foundation, "Setup and Building"). There is not, in the pages consulted for this pass, a python.org *installer* of `python.wasm`. A WASI guest is something you build from CPython source with the WASI SDK, or obtain from a clearly labeled community CI of that official source. Either way, student code must run as the **guest**, never as this box's host CPython.

Wasmtime is the right host because its defaults already match the design's isolation rules:

- "WebAssembly is inherently sandboxed by design (must import all functionality, etc)." All interaction with the outside world is through explicitly linked imports; there is no raw syscall access (Bytecode Alliance, "Security").
- `WasiCtxBuilder::new()` defaults include **no preopens**, so the guest has **no host filesystem** until the host opts in. `preopened_dir` is the API that would grant a directory, and Wasmtime still blocks `..` escapes from that grant (Wasmtime WASI tutorial; `WasiCtxBuilder` docs, version 51.0.0).
- Network is also denied in practical terms: "TCP/UDP are allowed but all addresses are denied by default" and `wasi:sockets/ip-name-lookup` is denied by default. Do **not** call `inherit_network()` (same `WasiCtxBuilder` page).

CampusOS should therefore start Wasmtime with: no preopens of the project tree or `$HOME`; no `inherit_network`; stdin/stdout captured by the host; a wall-clock timeout around each run. The **fake volume** should be implemented in the CampusOS host and either (a) exposed only through a custom import API, or (b) if a WASI preopen is unavoidable for CPython's `open()`, pointed at a dedicated, disposable jail directory that is a serialization of the fake volume and is never a view of `/workspace`. Option (a) is cleaner. Player files then snapshot into the same structure the design doc wants in the Unreal SaveGame.

On this Linux box, a Python CampusOS host can drive Wasmtime through the official `wasmtime` PyPI package (64-bit Python 3.9+ on Linux; `pip install wasmtime`) from the Bytecode Alliance (`wasmtime-py` README). This box already has Python 3.13.5, Node v24.22.1, and rustc 1.85.1. It does **not** currently have the `wasmtime` CLI or a prebuilt `python.wasm`. Installing the PyPI package or the Wasmtime CLI, and building or obtaining a CPython WASI guest, are $0 open-source steps for a later implementation pass — they were not done here.

### Pyodide: usable teaching runtime, not a default-deny jail

Pyodide is CPython compiled to WebAssembly with a solid teaching stdlib. Its **default** filesystem is Emscripten's in-memory MEMFS, which is a good stand-in for a fake volume and does not touch the host disk unless someone mounts more (Pyodide, "Dealing with the File System," v314.0.8). Official compatibility notes, however, say that `urllib3` and `requests` are included and that "all network calls are done via the browser," and they document `pyodide.http.pyfetch` / `pyxhr`. Sockets are listed as importable but not functional. In Node, `NODEFS` can mount the native filesystem (Pyodide, "Python Compatibility"; "Dealing with the File System").

So Pyodide is a reasonable **in-process MVP fallback** only if CampusOS never mounts `NODEFS` or a native directory, and if HTTP helpers are removed or stubbed so student code cannot reach the public internet. It is not, out of the box, "no real network." Prefer Wasmtime + CPython-WASI for the out-of-process service.

### RustPython: lighter WASI option, not production-ready

RustPython's official README documents a `wasm32-wasip1` build (`cargo build --target wasm32-wasip1 --no-default-features --features freeze-stdlib,stdlib --release`) and an in-browser WASM demo. The same README states that "RustPython is not totally production-ready" (RustPython, README, MIT license). It is a legitimate $0 experiment if a smaller guest is needed, but it should not be the primary "classes teach real Python" runtime until its stdlib coverage is checked against the Intro to Python lab list (variables, control flow, functions, lists, and file I/O against the fake filesystem).

### Protocol to implement first (engine-agnostic)

A versioned, newline-delimited JSON (or JSON-RPC) protocol is enough for both pytest and a later Unreal client:

- `run_lab` / `repl_exec` / `fs_snapshot` / `fs_restore`
- events: `lab_passed`, `tool_unlocked`, `defender_alert`, `grade_written`, `jail_crash`
- HarborNet puzzles as **authored JSON traces** (invented hosts such as `registrar.harbor.campus`), never as a resolver on the public internet
- Autograder: hidden tests, retry counters, honesty flags, mode tables from the design doc
- Defender toy: feature vectors only (command-family histogram, timing, fictional service class, success/fail, authored harm-proxy). No raw payloads, no real CVEs, no copy-pasteable exploits. Updates logged and replayable; a held-out set must pass before a difficulty modifier is "shipped" even in the toy

Do not execute student submissions with this box's host `exec` or `subprocess` Python. A temporary "trace player" backend is acceptable for protocol tests until the WASM guest is wired.

---

## Data-driven NPC routines, boundaries, and faction reputation

These systems are **data plus deterministic rules**. They can be fully specified and unit-tested in Python on this box, then later bound to Unreal assets.

**Habits (from the design doc, not yet in code except Ski's no-stalk flag):**

- Authored schedule id that the AI cannot edit; place, shift, commute, hangout, sleep.
- Qualifying visit: one real interaction during scheduled hours at that place; at most one per shift.
- Tiers: Scripted (0–2), Familiar (3–7, at least two interaction types), Adaptive (8+, rapport floor, no active boundary break).
- Compact per-NPC SaveGame record: rapport scalar, tone vector, topic tags, favor ledger, boundary state (`open`, `caution`, `withdrawn`), last few interaction summaries, schedule id.
- Adaptive may change dialogue, offers, and refusals **inside** the window. It may not change where the person is allowed to be, and it may not add a seek-player goal. "The game should not even offer a 'follow them off shift' action."
- Mara (design doc) is the first fixture: union cafe, Tuesday–Saturday including close, last bus already on her schedule. Ski (Arrival kit) is a separate authored recruitable, already stubbed.

**Reputation:**

- No single good-evil bar. Score *who* was targeted, *who saw it*, and punch-up vs punch-down, using the faction table in the design doc.
- Public cruelty and private kindness do not cancel.

**UE5 mapping, when the Windows editor is available:**

- A World Subsystem owns game time (design doc).
- **StateTree** is the official hierarchical state machine for day-and-night routines: tree-arranged states, enter conditions, concurrent tasks, and on-demand transitions (Epic Games, "StateTree Overview," UE 5.9). Fixed-clock classes, work shifts, and buses should override utility picks, as the design doc already says.
- **Smart Objects** are "a set of activities in the level that can be used through a reservation system." Official docs are explicit that "**Smart Objects do not contain execution logic**"; they expose slots and data, and the interactor performs the behavior. Flow is Find → Claim → approach slot → Use → Release. Streamed Smart Object actors disappear unless they are in a loaded **SmartObject Persistent Collection**, which keeps a runtime instance in the simulation (Epic Games, "Smart Objects Overview," UE 5.9). Harbor State must use persistent collections for cafe counters, benches, PCs, and bus stops, or off-screen townspeople will vanish with their cells.
- Store Maxis-style utility ads (need, score, attenuation, who may use this) on Smart Object Definitions or a data asset, as the design doc already proposes, but do not ship a "seek Jules" advertisement.

None of Gameplay Tags, StateTree, Smart Objects, or Mass are in the current `.uproject`. The Python simulation should use the same identifiers (schedule id, slot id, faction id, tag names) so the Unreal data assets can be a thin binding later.

---

## UE5 first-party stack (Windows editor later)

The design doc is right that these are first-party systems. They cannot be compiled or play-tested on this Linux box. The current starter kit also has not enabled the plugins yet.

| System | Official role (pages consulted 3 Dec 2026, PT) | Relevance to Harbor State | In the current kit? |
|---|---|---|---|
| World Partition | Automatic, distance-based streaming of one persistent level split into grid cells; works with One File Per Actor, Data Layers, and HLODs (Epic Games, "World Partition," UE 5.9) | Compact campus and town as one place; Data Layers for day/night, term vs break, Act I vs Act II security | No maps at all; World Partition not configured |
| Motion Matching | Query-based pose selection from a Pose Search database; plugin is **Pose Search** (Epic Games, "Motion Matching," UE 5.9) | Walk, run, starts, stops, vaults, climbs | Plugin not enabled; no animation database |
| Control Rig | In-engine rigging and runtime/animation-Blueprint control of characters (Epic Games, "Control Rig," UE 5.9) | Foot IK, hands on counters and keyboards, sit/lean at the PC | Not enabled |
| Chaos Physics | Unreal's built-in physics simulation, including rigid-body dynamics and ragdoll (Epic Games, "Physics," UE 5.9) | Cartoon knockbacks, sliding trays, chairs, get-up | Referenced in chapter text only; no gameplay physics setup |
| Common UI | Built for complex, layered, cross-platform UI. Official guideline: **"CommonUI is not recommended for use with widgets placed using WidgetComponents"** and "does not work with widgets placed in your game's world." It can still handle a 2D HUD (Epic Games, "Design Guidelines for Using CommonUI," UE 5.9) | Use Common UI for the seated PC *overlay / HUD*. If the screen is a world WidgetComponent, use ordinary UMG, which the design doc already allows ("or in-world widget") | Not enabled; module currently uses UMG only |
| Gameplay Ability System | Framework for abilities, attributes, and gameplay effects on an Ability System Component (Epic Games, "Gameplay Ability System," UE 5.9) | Bind a lab-passed script as an ability / mission action only after hidden tests pass | Not enabled |

Motion Matching's production-ready date in UE 5.4 is stated in the design doc (which cites Epic's 5.4 availability post). This pass independently confirmed the system in current 5.9 documentation and that the starter kit targets 5.4; confirm the Pose Search plugin is available in the 5.4 editor on the laptop before depending on it. Look-dev (custom toon materials, Lumen on vs off) also belongs on that machine. The kit's existing scalability advice — 1080p Medium, Lumen off for everyday work on a 1660 Ti — still applies.

Epic's engine is free to start; the design doc already restates the royalty terms and tells Issac to re-read the current license before shipping. This roadmap does not change those terms.

---

## Buildable now on this Linux box versus UE5-only

**Build and unit-test now (Python / Node / WASM, $0, no Unreal, no GPU):**

1. CampusOS host service and protocol, with crash isolation and a fake-volume snapshot format.
2. Intro to Python autograder and a first lab set (including a fictional last-bus ridership table for the essay path).
3. Teaching-shell prototype over the same fake volume (`ls`, `cat`, `grep`, and a short recover-the-coursework task). No host paths.
4. HarborNet diagnosis puzzles as authored JSON (unreachable fictional service, packet-story fields). Defensive diagnosis only.
5. Faction ledger and Habits state machine, with Mara and a generic regular as fixtures; tests for visit caps, boundary withdrawal, punch-up vs punch-down, and "no seek-player" invariants.
6. Logged linear defender toy on scripted traces, with quarantine when a held-out high-harm set regresses.
7. A WASM interpreter backend behind the same protocol (Wasmtime + CPython-WASI preferred; Pyodide only with HTTP and NODEFS locked down).

**UE5-only, on the Windows laptop, after the 2 TB drive install described in `README.md`:**

- Generate project files, compile `CollegeHacker`, create the missing Input Actions and maps, and greybox the Arrival locations *or* the systems-slice block (or both, once the opening-beat question is decided).
- Enable World Partition, Pose Search, Control Rig, Chaos gameplay, Common UI and/or UMG for the PC, GAS, StateTree, and Smart Objects (plus Persistent Collections).
- Motion Matching locomotion, sit/lean rigs, Chaos brawl, day/night Data Layers, and look-dev.
- A thin Unreal client that launches CampusOS and speaks the already-tested protocol.

This box still should not try to run the Unreal editor.

---

## Best concrete next step

Start a **headless CampusOS prototype** under a new directory such as `/workspace/college-hacker-game/tools/campusos/` (do not move existing files). Keep it independent of Unreal.

Minimum first milestone, all covered by pytest:

1. Protocol server on localhost (newline-delimited JSON), plus a CLI client.
2. In-memory fake volume with snapshot / restore.
3. One Intro to Python lab with hidden tests, retry limits, and a `lab_passed` event.
4. Habits + faction unit tests for Mara-style visits and a punch-up / punch-down incident.
5. An interpreter backend interface whose first implementation is a safe trace player, followed immediately by a Wasmtime guest once a CPython WASI build is available — never host `exec` of student code.

That milestone proves the design doc's core loop — "time you spend learning real syntax becomes a shortcut in the world, and still cannot touch a real machine" — on this computer, and leaves a stable socket for Unreal to call later.

---

## Works Cited

Bytecode Alliance. "Security." *Wasmtime Documentation*, docs.wasmtime.dev/security.html. Accessed 3 Dec. 2026.

Bytecode Alliance. "WASI Tutorial." *Wasmtime* GitHub repository, github.com/bytecodealliance/wasmtime/blob/main/docs/WASI-tutorial.md. Accessed 3 Dec. 2026.

Bytecode Alliance. "WasiCtxBuilder in wasmtime_wasi." *Docs.rs*, version 51.0.0, docs.rs/wasmtime-wasi/latest/wasmtime_wasi/struct.WasiCtxBuilder.html. Accessed 3 Dec. 2026.

Bytecode Alliance. "wasmtime-py." GitHub repository README, github.com/bytecodealliance/wasmtime-py. Accessed 3 Dec. 2026.

Cannon, Brett. "PEP 816 – WASI Support." *Python Enhancement Proposals*, 5 Nov. 2025, peps.python.org/pep-0816/. Accessed 3 Dec. 2026.

Epic Games. "Design Guidelines for Using CommonUI in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/design-guidelines-for-using-commonui-in-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Gameplay Ability System for Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Motion Matching in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Overview of State Tree in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-state-tree-in-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Physics in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Control Rig in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/control-rig-in-unreal-engine. Accessed 3 Dec. 2026.

Epic Games. "Smart Objects in Unreal Engine - Overview." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview. Accessed 3 Dec. 2026.

Epic Games. "World Partition in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine. Accessed 3 Dec. 2026.

Pyodide Contributors. "Dealing with the File System." *Pyodide Documentation*, version 314.0.8, pyodide.org/en/stable/usage/file-system.html. Accessed 3 Dec. 2026.

Pyodide Contributors. "Pyodide Python Compatibility." *Pyodide Documentation*, version 314.0.8, pyodide.org/en/stable/usage/wasm-constraints.html. Accessed 3 Dec. 2026.

Python Software Foundation. "Setup and Building." *Python Developer's Guide*, devguide.python.org/getting-started/setup-building/. Accessed 3 Dec. 2026.

RustPython Contributors. "README." *RustPython/RustPython*, github.com/RustPython/RustPython/blob/main/README.md. Accessed 3 Dec. 2026.

von Löwis, Martin, and Brett Cannon. "PEP 11 – CPython Platform Support." *Python Enhancement Proposals*, peps.python.org/pep-0011/. Accessed 3 Dec. 2026.
