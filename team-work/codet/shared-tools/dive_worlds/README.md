# dive_worlds (`dive-gen`): seeded Dive worlds from anime/manhwa level patterns

White Hat, Black Tricks has a VR mode called **Dive**. `dive-gen` builds Dive worlds as a **graph of floors and rooms**
using structural patterns from SAO-style floors, Solo-Leveling-style gates and ranks, Tower-of-God-style floor tests,
ORV-style scenario windows, .hack-style three-keyword gates and more (research and links:
`/workspace/college-hacker-game/studio/design-research/DIVE_WORLDS_ANIME_MANHWA_DEC11.md`).
**Patterns only:** every name, monster, boss and line of text is original, and a test-enforced ban list keeps names from
those works out of the data, the output and any LLM flavour text.

Python 3.9+, standard library + Pillow (PNG maps only). Deterministic: same arguments = byte-identical `world.json`.

```bash
DG=/workspace/shared-tools/dive_worlds/dive-gen
$DG generate --seed 7 --rank B --theme cyber_ruin --out /tmp/dive1                # world.json, maps/*.png, report.md/json
$DG generate --keywords rusted,boiling,giant --out /tmp/dive2 --wb-build          # .hack-style gate code + world_build world
$DG generate --seed 2026 --rank C --theme campus_mirror --out /tmp/d3 --godot-export   # + Godot chunk scenes via world_build
$DG keywords purple quiet dragon        # what a gate code maps to (unknown words hash onto a slot entry)
$DG list themes | ranks | archetypes | keywords
$DG validate world.json                 # structure, solvability, canon rules, originality
$DG map world.json --out maps/          # PNG floor maps + world card
$DG wb world.json --layout plan.json --world /tmp/wbw --preview p.png --godot-export /tmp/exp
$DG flavor world.json --provider grok --out world.flavored.json    # optional LLM pass (mock in tests)
$DG demo --out /tmp/dive_demo           # showcase set: 5 core themes + a keyword world
```
Global `--json` gives one machine-readable line. **Exit codes: 0** ok | **1** validation/build failure | **2** bad input
(also a missing or rejected API key) | **3** environment (no Pillow, world_build/llm_playtest not importable, network/API down).

## What a world contains (`dive_worlds/1`)
| part | what it is | pattern it borrows |
|---|---|---|
| `rank` E→S | floors, grid size, rooms per floor, enemy level band, boss phases, loot odds, red-gate odds, overflow timer | gate/hunter rank ladders |
| `theme` | `cyber_ruin`, `floating_archipelago`, `tower_floor`, `campus_mirror` (Harbor State reflected wrong), `neon_night_market`, `data_forest` | |
| `floors[]` | grid of rooms; room 0 is the **safe town**; the **boss gate** is the deepest leaf; the stair to the next floor is beyond it | floating-castle floors, labyrinth floors linked by stairs/circles |
| room archetypes | `safe_town`, `trial`, `puzzle`, `code_lock`, `mob_arena`, `boss_gate`, `hidden` | root towns, floor tests, hidden scenarios |
| boss-gate rule | gate opens only while you hold **every sigil** on the floor (trials, puzzles and off-path code caches grant sigils) | floor tests, guardian rooms |
| `code_lock` | a terminal with a tiny program to write (`unlock(nums)`, `unlock(word, k)`, ...), examples checked against a reference solution, CampusOS shell commands and the related CampusOS lab; on the critical path it opens the door toward the boss | the game's own hacking hook |
| `red_gate` (B+ only) | exits sealed until the guardian falls, Dive clock 4x; **log-out still works** (design-doc canon) | red gates |
| `overflow` (C+) | if the gate stays uncleared N in-game days, harmless glitch mobs leak into a real Harbor End spot as an AR mini-event | dungeon breaks |
| `watchers` + bounties | three original audience titles; hidden rooms carry a Watcher bounty | constellations / sponsors |
| `messages[]` | system-window script: `{trigger, style, text, color}`; triggers `on_enter_world`, `on_enter_floor:N`, `on_enter_room:<id>`, `on_clear:<id>`, `on_discover:<id>`, `on_gate_locked:<id>`, `on_boss_phase:<id>:<n>`, `on_world_clear`, `on_logout`; styles `window`, `warning`, `scenario` (a full scenario window), `watcher`, `levelup` | status windows, scenario windows |
| `palette`, `lighting` | theme palette (sky, ground, accents, UI window colours) and a Godot WorldEnvironment-ready preset per room (safe rooms warmer, boss rooms rim-lit, red gate red) | neon system UI |
| `music` | stable cue tags for MELON DIABLO: `dive/<theme>/<role>[_p<phase>]/i<1-3>` + bpm, mood and stems | |
| `cutscenes` / `intro_panels` | manhwa panel scripts: shot (`impact_frame`, `extreme_closeup_eyes`...), fx (`speed_lines_radial`, `screen_tone`...), caption, sfx, hold, scroll px | webtoon vertical scroll, speed lines |
| enemies / loot | per-theme original families (grunt, ranged, tank, swarm, elite; defeated = **de-res**), rarity tables, Dive Credits, carry-back cosmetics for Jules | |

**Keyword mode (.hack-style):** three words make a world. Slot 1 picks the field/theme (`rusted`, `drifting`, `climbing`,
`mirrored`, `lanternlit`, `mossy`...), slot 2 the mood (level, population, light, loops), slot 3 the twist (enemy bias +
a rule such as `giant_boss`, `extra_lock`, `timed_floors`). Level deltas add up to the rank. Without `--seed` the seed
comes from the words, so the same gate code always opens the same world. Any word works: unknown words are hashed onto a
slot entry and flagged `known: false`.

## world_build export
`dive-gen wb` / `generate --wb-build` maps **one room to one 40 m world_build region**; floors sit side by side with one
empty column between them. Each room paints its archetype zone, adds a path from its centre to the border midpoint for
every edge (both halves meet on the border, so world_build's port check passes), places a placeholder prop kit in its four
quadrants (outside the centre cross and the seam bands) and spawns NPCs (`dive_npc.vendor`, `dive_mob.<slug>`,
`dive_boss.<slug>`). Tags: `dive`, `room:f1-r03`, `arch:<archetype>`, `kit:<kit>` plus `terminal`, `lock_door`,
`boss_gate`, `stair`, `waypoint`, `plate`, `loot_chest`. Only world_build **builtin placeholder** shapes are used.
The built world validates with 0 errors and 0 warnings, and `--godot-export` writes world_build's per-region `.tscn`
chunks. The plan file (`wb_layout.json`, `dive_worlds/wb_layout/1`) holds the `init_world` arguments and every op per
region, so other agents can rebuild or edit it with the world_build Python API.

## LLM flavour pass (optional)
`--flavor PROVIDER` on `generate`, or `dive-gen flavor`, asks a model for short room titles and blurbs. Providers and keys
come from `/workspace/shared-tools/llm_playtest` (`grok` uses `XAI_API_KEY`, plus `hf`, `openrouter`, `together`,
`fireworks`, `groq`, `local`) and `mock` (offline, deterministic). The **key is never printed, logged or written**: only
the variable name shows up, and error text is scrubbed. Every suggestion is checked (known room id, length caps, ban list)
before it lands in `room.flavor`. Mechanics are never touched; the tests prove `strip_flavor(flavoured) == original`.
The flavour pass is the only part that isn't deterministic.

## Python API
```python
import sys; sys.path.insert(0, "/workspace/shared-tools/dive_worlds")
from dive_worlds import generate, validate, keyword_profile
from dive_worlds.export_wb import layout, build
from dive_worlds.floormap import render_all
w = generate(seed=7, rank="B", theme="cyber_ruin")      # or generate(keywords=["mirrored", "restless", "clock"])
assert not [i for i in validate(w) if i["level"] == "error"]
render_all(w, "/tmp/maps"); build(layout(w), "/tmp/wbw", preview_png="/tmp/wbw.png")
```

## Tests
`python3 -m pytest -q -p no:cacheprovider` (also run by `/workspace/shared-tools/run_all_tests.sh`): determinism, every
theme x rank x 3 seeds validates, rank rules, keyword mode, bad inputs, code-puzzle reference checks, solver (unsolvable and
unreachable floors are caught), canon rules, originality, world_build build/ports/tags/Godot export, PNG determinism,
flavour pass (mock, a loopback fake OpenAI server, key scrubbing, 401, garbage replies), and the CLI end to end with exit
codes. No test needs a network, an API key or Godot.

## Files
`dive-gen` (launcher) | `dive_worlds/{data,generator,validate,originality,export_wb,floormap,flavor,report,cli}.py` | `tests/` | `examples/`
