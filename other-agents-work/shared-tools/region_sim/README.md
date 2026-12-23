# region_sim — agents grow a region (terrain + towns + people)

Cities: Skylines zoning and roads + The Sims needs + Stronghold resources, run by **agents** on a seeded
landscape that other agents shaped first. Built for *White Hat, Black Tricks* (Harbor End region), usable for
any project. Stdlib-only Python 3.10+ (PNG maps reuse `../world_build`'s painter).

```
region-sim run --seed 7 --out /tmp/region7                 # rule agents, 160x160 cells x 32 m, 30 days
region-sim run --seed 7 --size 96 --days 10 --no-wb --out /tmp/r   # quick (~3 s)
region-sim run --seed 7 --policy llm --provider mock --mock-scenario hash --out /tmp/rm   # offline LLM stand-in
region-sim run --seed 7 --policy llm --provider grok --llm-roles site_scout,mayor --llm-max-calls 40 --out /tmp/rg
region-sim run --seed 7 --corridor-profile olympic_101 --out /tmp/r7o   # real-highway side roads + street presets
region-sim corridor build-profile        # rebuild profiles/olympic_101.json from the cached OpenStreetMap data
region-sim roles        # who decides what
region-sim providers    # presets + whether their key env var is set (never prints keys)
```

Same seed + same options + rule policy (or the mock) ⇒ byte-identical `region.json` digest.

## What happens in a run

**Day 0 — the land (terrain agents).** Value-noise fBm + ridged mountains + domain warp give a coast with a
harbor bay, ranges behind it and valleys. Then, in order:

| role | decides | effect |
|---|---|---|
| `ridge_shaper` | ridge style (cascade / rolling / twin_peaks) | mountain shape + height |
| `rain_eroder` | erosion (light / medium / heavy) | droplet hydraulic erosion (Beyer-style) carves gullies |
| `lake_keeper` | lakes (none / some / many) | Priority-Flood fills pits; the deepest basins stay lakes |
| `river_carver` | river density (sparse / normal / dense) | D8 flow + rain-weighted flow accumulation, streams and rivers carved where accumulation passes a threshold, beds forced downhill |
| `forest_warden` | forest (sparse / normal / dense) | valley + slope woodland (logging depletes it later) |

**Day 0 — the towns (city agents).** `site_scout` picks a site per settlement from kind-specific scores
(harbor town at the biggest river mouth, big city inland up the river, crossroads inland and dry, river/highway
town far out on a river, logging town in the forest, fishing hamlet on the water). Hard rules (room to build,
flat enough) and soft rules (e.g. "on the coast") reject sites; if nothing fits, soft rules and then hard rules
become penalties. `highway_dept` routes highways with A* (grade, bridge and "follow existing road" costs) and the
crossroads also gets an interstate to the map edge. `street_layout` picks grid / radial / organic / strip /
main_street. Founders zone their first blocks and move in.

**Days 1..N — the living region.** Each day: markets → job matching → residents live their day (needs decay;
they pick among the top-3 "advertisements" nearby, Sims-style) → commute traffic loads roads → town economies
produce/consume into a shared Stronghold-style stockpile (wood, stone, food, goods, fuel, knowledge) →
popularity decides arrivals/departures → RCI-style demand → each town's `mayor` zones the block that best
answers demand × suitability (zoning only within one cell of a street/arterial, never along a highway) →
building (costs wood + stone, density 1–3) → `road_engineer` upgrades congested streets or extends streets
into new land.

## Settlements (defaults; names are placeholders until Issac OKs them)

| id | kind | economy / mood |
|---|---|---|
| Harbor End | college_town (core) | campus, harbor, knowledge + goods; the game's home town |
| Spirewater | big_city (core) | downtown, industry, the big job market |
| Gantry Ridge | crossroads ("gas-station town") | roadside fuel/diners, truck stop, interstate junction |
| Coldwater Bend | river_highway_town (Omak-style) | highway strip, one main street, rodeo grounds, farms by the river |
| Hemlock Hollow | logging_town | timber + stone for the cities, quiet and remote |
| Saltgrass Landing | fishing_hamlet | food from the water |

`--satellites 2..4` keeps the first N satellites. Each settlement carries `economy`, `faction`, `mood`, `links`
(GTA V-style peripheral towns: own economy, own faction, own mood, tied to the cores by highways).

## Outputs (`--out DIR`)

| file | what |
|---|---|
| `region.json` | schema `region-sim/1`: grid, terrain stats, rivers (polylines + kind), lakes, settlements (cell, x/z metres, kind, economy, faction, mood, layout, population, links), roads (polylines + kind + name), zones (columns `x,z,kind,level,town`), final stockpile, digest |
| `heightmap/region.r16` + `heightmap_meta.json` | 16-bit little-endian heightmap in world_build's format (`--heightmap`-ready) |
| `maps/height.png rivers.png zones.png roads.png overview.png` | PNG maps (legend, labels, scale bar) |
| `growth_log.jsonl` / `growth_log.md` | one row per day: population, per-town people/zones/happiness/produced/consumed, stockpile, agent actions |
| `decisions.jsonl` | every agent decision: role, options, choice, source (`rule` / `llm` / `fallback`), reason |
| `report.md` / `report.json` | verdict, settlement table, highway links, 9 checks, world_build results |
| `wb_world/` | a world_build world (regions of `--wb-region-size` m) with zones, roads, rivers, buildings, trees, NPC spawns |
| `wb_export/world_build/` | `wb export --format all`: Godot `.tscn` chunks + JSON + GDScript loader; `maps/wb_preview.png` |

Checks: rivers flow downhill, rivers reach an outlet, some river reaches the sea, every town linked by road,
no zones on water, zones have street frontage (cramped-site roadside homesteads excepted), 2–4 distinct
satellites, every town has people, highways link satellites.

## Corridor profile: side roads and street presets measured on real US 101

`--corridor-profile NAME_OR_PATH` (default off; without it nothing changes and the seed-7 digest stays
`5251315184b4b407`) loads a JSON of numbers measured on a real highway and does two things:

1. **Branch-road agent** (`branch.py`, role `branch_engineer`). Each highway link between towns gets a *plan*
   decision through the usual policy (`olympic` = the measured mix, `working_forest`, `rural_homes`, `scenic`).
   Junctions are placed with the measured spacing (median ~320 m in the open, ~190 m near a town, with a long tail),
   and each gets a kind: logging spur, farm lane, driveway, trailhead road, resort lane, connector, subdivision
   street. Lanes follow the ground, fork, loop back or dead-end at the measured rates, and never enter water,
   steep ground, zoned land or a town core. Gas stops, roadside hamlets and lake-resort clusters appear at
   measured spacing (gas/hamlet spacing is divided by 8 because a map link stands for several real miles). The lanes
   are a separate layer (`R.branches`, `region.json` `branches[]`), not part of the traffic network, and are exported
   to world_build as `track`, `lane` and `driveway` paths.
2. **Town street presets** (`presets.py`) per settlement type: `olympic_grid_city` (Port Angeles),
   `olympic_highway_strip` (Forks), `olympic_lake_hamlet` / `olympic_crossing_hamlet` (Amanda Park, Queets),
   `olympic_river_mill_town` (Hoquiam). They are offered to `street_layout` as one more option.

Three more checks run when a profile is on: `branches_stay_dry`, `branches_attach_to_roads`, `branches_present`.

The profile comes from OpenStreetMap, used **only as a statistical reference**: `region-sim corridor fetch` pulls the
corridor from the Overpass API (polite, resumable, cached in `data/osm_us101/`, never re-downloads what is cached),
`corridor analyze --out stats.json` measures it, `corridor build-profile` writes `profiles/olympic_101.json`,
`corridor list` shows the profiles. Everything after `fetch` is offline. No OSM geometry goes into the profile or
the game. Data (c) OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright); the cached raw
files keep that notice (`data/osm_us101/LICENSE_OSM.md`). The findings, charts and the real corridor map:
`college-hacker-game/studio/design-research/US101_ROAD_PATTERNS_DEC11.md`. Before/after for seed 7:
`examples/seed7` (before) and `examples/seed7_olympic_101` (after).

## LLM policy

`--policy llm` sends each decision as a short JSON prompt (role goal + scored options) and expects
`{"choice": "<option id>", "reason": "..."}`. One repair prompt on bad JSON / unknown id, then the rule pick
(`fallback`). `--llm-roles` limits which roles ask the LLM; `--llm-max-calls` caps calls (then rule-based);
auth errors switch the LLM off for the rest of the run. Providers are the `../llm_playtest` presets
(`REGION_SIM_LLM_PLAYTEST` overrides the path). Keys come from env vars (`XAI_API_KEY` for `grok`) or
`--api-key-file`, and are never printed. The `mock` provider is offline and deterministic (scenarios: best,
contrarian, hash, malformed, bad-id, fenced) and is what the tests use.

## Exit codes

0 PASS · 1 a check failed / runtime error · 2 bad input (flags, missing API key) · 3 environment
(world_build missing — `REGION_SIM_WORLD_BUILD` overrides its path — or a wb step failed to run).

## Python API

```python
from region_sim.sim import Region
from region_sim.export import region_doc, checks
R = Region(seed=7, size=96, days=10).run()     # policy=LLMPolicy(...) optional
doc = region_doc(R)                             # what region.json holds
```

## Tests

`python3 -m pytest -q -p no:cacheprovider` (97 tests, ~2 min): terrain (downhill rivers, lakes, erosion,
determinism), city (site rules, highways, zoning rules, layouts, satellites' economies), policy (rule, every
mock scenario, budget, role filter, a fake local OpenAI-compatible server, key never printed), sim (determinism,
Sims needs, jobs never overfilled, growth, Stronghold resource flow, an 8-seed robustness sweep), export + CLI
(r16 round-trip through world_build, PNGs, world_build validate/export, exit codes 0/1/2/3), and corridor
(profile loads and rejects garbage, branch agent deterministic by seed, generated spacing/kind mix near the profile, no
branches in water or zones, analysis + `build-profile` on the offline fixture `tests/fixtures/osm_mini`, CLI flag).
Rebuild the fixture from a full cache with `python3 tests/make_osm_fixture.py`.
`../run_all_tests.sh` picks it up automatically.

## Limits

- Grid sim, not a traffic sim: commutes load road cells along shortest paths; no vehicles.
- Buildings are footprints per zoned cell (world_build boxes), not modelled houses.
- The map is a few km across at the default size (5.1 km); bigger maps (`--size 256`) take longer (~1–2 min).
- Factions and the two new town names are placeholders.
- The corridor profile is one snapshot of OSM (Dec 11, 2026) of one highway; OSM over-represents logging tracks and
  the analysis caps side-road reach at 5 km. Branch lanes are coarse (32 m cells), so a driveway is a short stub.

## Assets / licenses

No third-party assets in the game. All code, names and generated maps are original (MIT, see `LICENSE`).
The only third-party data is the OpenStreetMap cache and its test fixture, used for statistics (ODbL, see above).
The research behind it: `college-hacker-game/studio/design-research/REGION_CITY_SIM_DEC11.md`.
