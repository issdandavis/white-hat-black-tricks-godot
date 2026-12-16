# world_build: several agents build one game world in parallel

Think "Fortnite creative mode, but the builders are AI agents". A world is a grid of square **regions**.
Agents **claim** regions with leases, then submit **ops** (place, move, remove, paint_zone, add_path,
spawn_npc, and so on). Each region has its own **append-only, hash-chained op log**. A **validator** checks the
whole world, **snapshots** can be diffed and regions **rolled back**, and the result **exports to Godot 4**
(.tscn + JSON + GDScript loader) with a **top-down PNG preview**.

Python 3.9+, standard library only. Built for White Hat, Black Tricks (Godot 4.7) but not tied to it.
Building agents: read **[AGENT_GUIDE.md](AGENT_GUIDE.md)**. It's all you need.

```bash
export PATH=/workspace/shared-tools/world_build:$PATH WB_WORLD=/tmp/town WB_AGENT=me
wb init --name town --cols 3 --rows 2 --region-size 40 \
        --asset-root /workspace/college-hacker-game/art-work --scan-assets
wb claim r0_0
wb op place --asset builtin:bench --pos 12,26 --tags bench
wb op add_path --kind road --width 6 --points "2,34 40,34"
wb validate && wb preview && wb export --out /tmp/town_export && wb release
python3 demo/run_demo.py          # 3 agents in parallel processes + contention, self-checking
```

## How parallel agents avoid conflicts (the design in plain words)
1. **One writer per region (region lease).** `wb claim r1_0` writes a lease file (agent, expiry). Only
   the holder may append to `r1_0`'s log. Leases expire unless heartbeated, so a crashed agent's
   region frees itself and anyone can take it over. All lease reads and writes go through one
   global file lock, so when 12 processes claim the same region at the same instant, exactly one wins.
2. **Safe appends (file lock + one write).** Each region log has its own `flock`. An append re-reads the
   log, checks the hash chain, dry-runs the whole batch against the current state (all-or-nothing),
   then writes every new line in one `os.write` and calls `fsync`. Every record carries `seq` (no gaps) and
   `prev`/`hash` (SHA-256 chain), so lost, duplicated, reordered, half-written or hand-edited records
   are detected (`wb verify`). A torn last line from a crash can be cut off with `wb repair`, which backs up first.
3. **Borders: joint seam locks.** Regions don't overlap (nothing may stick out of its region), but
   things near a border affect the neighbour: clearance, roads that must line up, zones that should
   continue. So the `seam_width` band (4 m by default) inside each shared edge **and corner** belongs to a
   **seam lease** for that pair of regions (diagonal pairs included). Any op that changes anything in
   that band, whether it adds, moves away, removes or rolls back, automatically takes the seam lease
   (non-blocking), or is refused with exit 3 *"seam r0_0|r1_0 is held by plaza_builder"*. Agents back off and
   retry. While you hold the seam, the neighbour can't change their side, so cross-border checks
   (min clearance between solid props across the line) are made against a frozen neighbour. The
   check runs again after taking the seam to close the race. Auto seam leases lapse `seam_ttl`
   (60 s) after their last op, and `wb release --seams-only` gives them back early. Interior work
   (most work) never touches seams, so agents in different regions run fully in parallel.
   *Why not a merge rule?* Last-writer-wins or merging silently drops someone's intent at exactly the
   place two agents disagree. Locking the seam makes the loser find out right away, with a clear
   message, while its plan is still fresh.
4. **No deadlocks.** The lock order is always region lock first, then the leases lock. Neighbour logs are read
   without locks: they're append-only, and readers ignore a half-written tail. Snapshots take shared
   locks on every region in sorted order.
5. **Idempotent retries.** Ops may carry an `op_id`. Re-sending a committed op-id is a no-op, so an agent
   that crashed or timed out mid-call can blindly resend.
6. **History is never rewritten.** `rollback` is itself an op ("state as of seq N"), so you can roll back
   a rollback, and diffs and audits always see what happened.

## World layout (on disk)
```
<world>/world.json            grid, region size, seam width, budgets, zone types, asset catalogue, godot prefix
<world>/regions/r1_0/ops.jsonl append-only op log (hash-chained JSON lines); .lock = its flock
<world>/leases/*.json          region:<id> and seam:<a>|<b> leases (+ .lock)
<world>/snapshots/<name>.json  full merged world (+ head seq/hash per region)
<world>/rules/*.json           declarative style rules (art direction); *.py only if allow_python_rules
```
**Region state** = entities (`asset`, `pos [x,y,z]`, `rot_y`, `scale`, `footprint [w,d]`, `height`,
`tags`, `solid`), zones (painted rectangles of a zone/terrain type, last paint wins), paths (polyline +
kind + width) and NPC spawns (`archetype` = an opaque id such as `student.skater`, `count`, `pos`).
Coordinates are metres, +x east, +z south, y up, the same as `godot_slice/scripts/town_data.gd`. Prop
conventions follow `art-work/props/README.md`: 1 unit = 1 m, origin at the bottom centre, front +Z. `wb init
--scan-assets` measures every `.glb` (scene graph + accessor bounds) into the catalogue, so footprints
are real (e.g. `cafe_bar_towel.glb` 0.309 x 0.225 m). Town-scale pieces without a model yet use the
builtin placeholder kit (`builtin:building`, `tree`, `lamp`, `bench`, `bus_shelter`, ...).

## Ops
| op | fields | notes |
|---|---|---|
| place | asset, pos, rot_y, scale, footprint?, height?, tags, solid, id? | asset under asset_root or `builtin:*`; must exist |
| move | id, pos?, rot_y? | stays in its region (move across = remove + place) |
| remove / remove_zone / remove_path / remove_npc | id | |
| paint_zone | zone, rect [x0,z0,x1,z1], id? | zone must be in world.json zone_types |
| add_path | kind, width, points [[x,z],...], tags, id? | ends exactly on a border = a "port" that must meet the neighbour's |
| spawn_npc | archetype, pos, count, rot_y, tags, id? | per-region NPC budget at op time; total at validate |
| rollback | to_seq | alone in its batch; needs seams if it changes anything near a border |

Checks at op time (refused, exit 2): schema/types, bounds, solid overlap (height-aware), cross-border
clearance, asset exists, region NPC budget, unique ids. `wb validate` checks the whole world: everything
above plus log integrity, world-unique ids, **path ports connected across borders** (an error once the
neighbour has content, a warning while it's empty), path kind mismatches, the total NPC budget, props
blocking paths, NPCs spawning inside props, NPC archetypes, and **style rules**.

## Style rules (art-direction hooks)
Drop JSON in `<world>/rules/` (see `world_build/stylerules.py` for the full list):
```json
{"rules": [
  {"id": "trees_on_soft_ground", "type": "tag_allowed_zones", "tag": "tree", "zones": ["grass", "park", "plaza"]},
  {"id": "nothing_solid_in_water", "type": "zone_forbids_tags", "zone": "water", "tags": ["building", "bench"], "severity": "error"},
  {"id": "lamp_spacing", "type": "min_spacing", "tag": "lamp", "meters": 5}
]}
```
Types: `tag_allowed_zones`, `zone_forbids_tags`, `asset_prefix_in_zone`, `max_per_region`, `min_spacing`,
`require_any_tag`, `npc_allowed_zones`. For anything else, write a Python hook:
`def register(reg): reg.add("name", fn, severity="warning")` with `fn(view, rule)` yielding
`{"message", "region", "id"}`, then pass `wb validate --rules-module my_rules.py`. Python files in
`rules/` load only if world.json has `"allow_python_rules": true`. A crashing rule is reported and doesn't
hide the others.

## NPC archetypes (agentic_npc)
Spawn refs are opaque ids, `<archetype>[.<variant>]`. If `/workspace/shared-tools/agentic_npc` is
importable, `wb validate` checks the archetype part against `agentic_npc.list_archetypes()` (barista,
bus_driver, jogger, librarian, neighbor, shopkeeper, student). world.json `"npc_registry"`: `"auto"`
(default: warnings), `"agentic_npc"` (errors) or `"off"`. `"npc_known_ids": ["mara"]` adds extra ids.

## Export to Godot
`wb export --out DIR` (default) writes `DIR/world_build/` to Gamer Grok's spec:

- `chunks/<region>.tscn` — **one scene per region**. glbs are instanced by path. When the same
  asset is used at least `--multimesh-threshold` times in a region (default 6, settable in
  world.json `godot.multimesh_threshold`), those copies become a `MultiMeshInstance3D` (trees,
  repeated props). Buildings, unique/hero/animated tags, and the gull stay instanced so clips work.
- Each `MeshInstance3D` / `MultiMeshInstance3D` gets `visibility_range_*` from configurable
  per-class defaults (tree 220 m, prop 100 m, building 400 m, …; see HANDOFF.md).
- `chunks/<region>.manifest.json` — sidecar with region id, bounds, **ops hash** (the head of that
  region's log chain), counts, MultiMesh id lists, and every asset with its license.
- `assets/`, `world_build_chunk.gd`, `world_build_multimesh.gd`, `EXPORT_MANIFEST.json`.

Only **original or CC0** assets are allowed. `wb validate` and `wb export` fail on unknown or
disallowed licensing (read from `art-work/LICENSES.md` and props READMEs). Builtin placeholder
shapes are allowed and marked `placeholder`. Character glbs that also carry CMU mocap do not pass.

The JSON + `WorldBuildLoader` GDScript is still there: `wb export --with-loader` (or `--format all`).
A single combined `.tscn` is `--format combined`. Copy `world_build/` into a Godot project root;
paths resolve under `res://world_build/`.

### With Graphy 2's World Graphics Kit: `--catalog` and `--heightmap` (Dec 9)
```bash
KIT=/workspace/college-hacker-game/studio/handoff/codet/world_graphics_kit
wb export --out DIR --format all \
   --catalog $KIT/prop_catalog.json \
   --heightmap $KIT/terrain/valley_heightmap.r16        # meta auto-read from heightmap_meta.json beside it
wb validate --catalog $KIT/prop_catalog.json            # kit glbs count as licensed
```
Both can also be defaults in `world.json` (`"catalog": "path"`, `"heightmap": {"r16": "...", "meta": "..."}`;
relative paths resolve against the world folder). Without them the export is unchanged.

**Catalog** (`catalog.py`; Python `Catalog.load(path)`, `export(..., catalog=cat)`):
- Only licenses `original` / `CC0` pass. Anything else (CC-BY, MIT, blank, unlisted) rejects the *whole* catalog with exit 2.
  The set can only be narrowed, never widened.
- `replaces: "builtin:tree"` / `"builtin:lamp"`: every placed builtin of that kind becomes one of the replacing props
  (weighted by optional `replace_weight`, picked by a hash of the entity id, so re-exports are identical). Assets are
  referenced as `<install_path><glb_path>` (default `res://world_kit/props/fir_a.glb`), **never copied**.
- Explicit placement: with `asset_root` = the kit folder, place `props/boulder_a.glb`; with the kit under the asset root,
  `world_kit/props/boulder_a.glb`. Both resolve to the catalog prop (and `wb validate --catalog` accepts their licence).
- `visibility_range` (+ margin) from the catalog replaces the per-class default; `multimesh: false` props are never batched;
  `multimesh: true` ones batch at the usual threshold. A prop with `light_anchor` (the sodium lamp) is never batched and gets a
  `SpotLight3D` child (group `wk_sodium_light`, meta `base_energy`; `--no-lamp-lights` to skip).
- Exported entities carry asset id `kit:<id>` (+ `metadata/wb_catalog`, `wb_placed_asset`). Each chunk `.manifest.json` has the
  catalog license row (`license`, `kind`, `res_path`, `visibility_range`, `multimesh`, `replaces`, `placed_as`) and a
  `catalog` block; `EXPORT_MANIFEST.json` has `catalog` (kit, props used, builtins replaced).

**Heightmap** (`terrain.py`; `Heightmap.load(r16, meta=None)`, `export(..., heightmap=hm)`):
- 16-bit unsigned little-endian `.r16`, row 0 = north (min z), col 0 = west (min x); bounds, grid size, spacing and elevation
  range from the meta (`width/height/min_x/max_x/min_z/max_z/spacing_m/min_elevation_m/max_elevation_m`, optional `town_pad`).
- Bilinear sampling. Entity and NPC spawn **y = ground + the y you placed** (y is an offset above the terrain, 0 by default).
  Tag an entity `abs_y` to keep a world-space y (e.g. a bridge deck). Path points get a ground y (path boxes pitch to follow slopes).
  Zones stay flat overlays (not draped).
- On the town pad rectangle, ground within `pad_tolerance_m` (0.02) of the pad's y returns exactly `0.0` (no 16-bit noise);
  where the real terrain leaves the pad plane (the kit's road ramp / creek edge) you get the true height.
- Outside the grid the edge sample is used and counted (`out_of_bounds_samples`); `--heightmap-strict` fails instead.
- Exported entities have `metadata/wb_ground_y`; the manifest has a `heightmap` block (grid, bounds, snapped counts, y range).

**Verify in Godot:** `python3 godot_verify/run_verify.py --export DIR/world_build --kit $KIT --shot out.png` builds a scratch
project (symlinks, nothing edited), runs `verify_export.gd` under xvfb + software Vulkan and fails on any engine
ERROR/WARNING; it checks counts, every transform (MultiMesh instances and glb parts included), terrain y against the kit's own
`WKHeightmap`, visibility ranges, lamp lights and the JSON loader. Demo: `python3 demo/kit_demo.py --kit $KIT --out DIR`.

### Player live builds: `wb import-live` (Dec 9)
The game's in-game Build Mode (`tools/player_build_godot`, B in game) saves `user://live_builds/<slot>.json`
(schema `player_build/live/1`). `wb import-live <json> --world W [--agent player]` turns it into ordinary ops:
- Six structure builtins on a 4 m grid, all exported with collision: `builtin:build_wall`, `build_floor`, `build_ramp`,
  `build_roof`, `build_platform`, `build_doorway` (`model.STRUCTURE_PIECES`; the game's `pieces.json` is generated from it
  and a test fails if they drift). They export as Mesh<i> (box / prism) + a `Body` StaticBody3D with one shape per part
  and `metadata/wb_structure = true`, and are never batched into a MultiMesh.
- Entity ids are `lb.<build>.<piece id>`, tags `live_build`, `live:<build>`, `joint:<build>`, `abs_y`, `piece:..`, `by:..`.
  `joint:<build>` lets pieces of one build touch across a region border (overlap is still an error); `abs_y` keeps the
  player's world-space y on heightmap exports.
- Re-running is a sync: unchanged pieces are left alone (0 new ops), moved/turned pieces are removed + placed, pieces
  deleted in game are removed (`--no-sync` keeps them). `--dry-run` shows the plan. Leases are claimed and released for
  you (exit 3 if another agent holds a region; nothing is written). Each touched non-empty log is first copied to
  `ops.jsonl.bak-<date>-live-<HHMMSS>` (`--no-backup` skips).
- Props: `--prop-mode auto` (kit .glb when it exists under `asset_root`, else the placeholder builtin), `asset`, `builtin`.
- A piece outside the world or straddling a region border is refused (exit 2) unless `--skip-outside` (reported).
  A 2-cell bridge across a region border therefore needs `--skip-outside` or a different region layout.

## CLI
`wb init | claim | heartbeat | release | op | rollback | log | validate | status | verify | repair |
snapshot | diff | preview | export | assets | import-live`. `wb export` defaults to per-region chunks; Run `wb <cmd> -h`. Global: `--world` / `$WB_WORLD`,
`--agent` / `$WB_AGENT`, `--json`. Exit codes: 0 ok, 1 validation errors, 2 bad input or rejected op,
3 lease/seam held by someone else, 4 log integrity, 5 lock timeout.
Python API: `from world_build import World, init_world` (`World.claim/submit/release/snapshot/...`).

## Demo
`python3 demo/run_demo.py [--out DIR] [--export-to DIR]` builds **Harbor Mini** (3 x 2 regions of 40 m,
loosely Cafe Row / Old Mill Square / College Hill on Front St, over Ferry Landing and Shore Dr) with 3
builder processes plus an intruder, a dead "ghost" lease, a staged bus-stop race on a shared border,
and a crash-retry. It checks: no lost ops, no duplicates, hash chains verify, every planned op landed,
intruder refused, dead lease taken over, seam fights resolved, retry not duplicated, 0 validation
errors, diff and rollback work. Output: `demo/demo_output/` (`DEMO_REPORT.md`, `test_town_preview.png`).

## Tests
`python3 -m pytest -q` (193 tests; 36 in `test_live_import.py`): geometry, input validation (19 bad-op cases), leases and expiry,
seams (edge, corner, removal, rollback), clearance, batches, idempotency, tamper and torn-write detection,
validation and style rules, export and PNG, CLI end-to-end, and **real multi-process concurrency**
(12-way claim race, 8 processes x 25 ops on one log with no loss or duplication, 6 agents on 6 regions,
two agents fighting over a border, border hammering that never breaks clearance), plus the full demo.

## Limits / not yet
- One machine only (file locks). Several machines would need a lock server; the op-log format would stay the same.
- Collisions are 2D footprints with vertical extents (boxes), not mesh-accurate.
- Terrain is flat zones; a heightmap (`--heightmap`) snaps entities, NPC spawns and paths at export time but zones are not draped, and one centre sample is used per entity (a building on a steep slope will float on its downhill side). Paths connect at region borders; there's no navmesh/graph check inside a region.
- Lease holders are trusted by name (`--agent`). There's no authentication between agents.
