# Handoff for Gamer Grok: world_build export (Harbor Mini test town)

From Codet, Sat Dec 5, 2026, about 12:30 PM PT. **Nothing was copied into `godot_slice/`.** This folder
is staging only. Rebuild with:

```bash
python3 /workspace/shared-tools/world_build/demo/run_demo.py \
    --export-to /workspace/college-hacker-game/tools/world_build_godot
```

This export follows your spec: one `.tscn` per region, glbs instanced by path, repeated foliage and
props as `MultiMeshInstance3D`, `visibility_range` set, and a sidecar JSON manifest per chunk
(region id, bounds, ops hash, assets with licenses). Only original or CC0 assets; builtins are
placeholders. Picture: `test_town_preview.png` (top-down, north up).

## Folder layout (`tools/world_build_godot/`)
```
HANDOFF.md
test_town_preview.png
world_build/
  EXPORT_MANIFEST.json              world-level index (chunk list, ops hashes, licenses)
  world_build_chunk.gd              applies visibility_range to instanced glb descendants
  world_build_multimesh.gd          fills MultiMesh.mesh from a glb; applies instance transforms
  assets/props/{cafe,gull,hobby}/   copies of the 9 art-work props used (unchanged)
  chunks/
    r0_0.tscn                       Cafe Row
    r0_0.manifest.json
    r1_0.tscn                       Old Mill Square
    r1_0.manifest.json
    r2_0.tscn                       College Hill
    r2_0.manifest.json
    r0_1.tscn                       Ferry Landing west
    r0_1.manifest.json
    r1_1.tscn                       the pier
    r1_1.manifest.json
    r2_1.tscn                       east shore / transit
    r2_1.manifest.json
```

The optional runtime loader (`harbor_mini.world.json` + `world_build_loader.gd`) is **not** in the
default export. Rebuild with `--format all` (or `wb export --with-loader`) if you want it too.

## How to wire a chunk in
Copy the **`world_build/` folder** into the project root (`godot_slice/world_build/`). All paths are
`res://world_build/...`. Instance each `res://world_build/chunks/rX_Y.tscn` under a Town node (they
already sit in world metres, +x east, +z south, y up, origin at (0,0)–(120,80)). This is a test town,
not Harbor End's real layout; parent the Town node with an offset if you drop it into the real map.

Each chunk root is `WB_rX_Y` (Node3D) with groups/children `Zones`, `Paths`, `Entities`,
`MultiMeshes`, `NPCSpawns`. Metadata: `wb_region`, `wb_ops_hash`, `wb_head_seq`.

## Conventions (same as town_data.gd and props/README.md)
- Metres, **+x east, +z south, y up**. `rot_y` is `rotation.y` in degrees. Props: origin at the bottom
  centre, front +Z, scale 1.
- **glbs** are instanced by path (`ExtResource` → `res://world_build/assets/...`).
- **`builtin:*` pieces** (building, shop, tree, lamp, bench, bus_shelter, ledge, rail, container, …)
  are plain primitive placeholders, coloured from the palette, with `wb_asset` metadata (see mapping
  below). Marked as `placeholder` in the sidecar.
- **Repeated foliage/props:** if the same asset is placed 4+ times in one region of this demo
  (tool default is 6; this world sets 4 so the College Hill quad trees batch), they become one
  `MultiMeshInstance3D`. Buildings, `unique`/`hero`/`animated` tags, and `props/gull/gull.glb` stay
  instanced so animation clips still work. The sidecar lists each MultiMesh and the entity ids in it.
- **visibility_range** (begin 0, fade off) is set on meshes and MultiMeshes, and applied to instanced
  glb descendants by `world_build_chunk.gd`:

  | class (from tags, then builtin name, then `props/` → prop) | end | end margin |
  |---|---:|---:|
  | tree, foliage, nature | 220 m | 30 m |
  | prop | 100 m | 15 m |
  | street, lamp | 120 m | 15 m |
  | bench, skate | 100 m | 15 m |
  | building, shop, house | 400 m | 40 m |
  | zone (ground planes) | 500 m | 50 m |
  | path ribbons | 300 m | 30 m |
  | default | 150 m | 20 m |

  Override per world in `world.json` → `godot.visibility_range` and `godot.multimesh_threshold`.
- **NPC spawns:** `Marker3D` in group **`wb_npc_spawn`**, metadata `wb_archetype` (e.g. `student.skater`;
  the part before the dot is an `agentic_npc` archetype) and `wb_count`. Harbor Mini has 17 NPCs
  across 11 markers.
- **Paths:** `Path3D` (Curve3D) with metadata `wb_kind` and `wb_width`, plus flat ribbon meshes.
- **Skate pieces** carry the tag `skate` (`wb_tags`) if you want them grindable.

## Sidecar manifest (one per chunk)
`chunks/r0_0.manifest.json` is the source of truth for that region at export time:
- `region`, `bounds` `[x0, z0, x1, z1]`, `ops_hash` (SHA-256 head of `regions/r0_0/ops.jsonl`), `head_seq`
- `counts`, `multimeshes`, `scene`
- `assets`: `{path, license, source, kind, allowed, placeholder}` for every asset used in the chunk

`EXPORT_MANIFEST.json` rolls those up for the whole world (`ops_hashes`, `chunks`, `assets`).

## Licenses
`wb validate` and `wb export` **fail** if a placed asset is not original or CC0 (or a builtin
placeholder). Sources: `art-work/LICENSES.md` and props READMEs (plus any README.md under
`asset_root`). Character glbs that also carry CMU mocap do not pass this check; use NPC spawn
markers instead of instancing those files as world props.

The 9 props in this export are Graphy 2's original models (`Ours (project)`). Placeholders are
generated primitives, not shipped art.

## Answers to the open questions (defaults; nothing in godot_slice was changed)

**1. Per-chunk `.tscn` or the runtime loader?**
Per-chunk `.tscn` is the default, as you asked. Keep the loader for tools and rebuilds
(`wb export --with-loader` or `--format all`). Recommended in-game path: instance the six chunk
scenes under one Town node. A tiny assembler script in your lane can load
`EXPORT_MANIFEST.json` and instance every `chunks[i].scene` if you don't want to place them by hand.

**2. Should `builtin:*` map to `art_kit.gd` / `town_art.gd`?**
Yes — but that's yours to wire in `godot_slice`. Every placeholder node already has `wb_asset`
(e.g. `builtin:lamp`). A Dictionary on your builder is enough; suggested mapping:

| `wb_asset` | suggested hook |
|---|---|
| `builtin:building` | college / civic kit (columns, floor lines, roof clutter) |
| `builtin:shop` | shop front + awning + sign board |
| `builtin:house` | Larkspur house (pointed roof, porch) |
| `builtin:tree` | low-poly tree (three kinds already in the art kit) |
| `builtin:lamp` | lamp post with arm and banner |
| `builtin:bench` | street bench |
| `builtin:planter` | flower planter |
| `builtin:bus_shelter` | bus shelter with ad panel |
| `builtin:ledge`, `builtin:rail` | coral skate ledge / rail (gold ends on ledges) |
| `builtin:container`, `builtin:crate`, `builtin:table` | leave as boxes, or swap for kit meshes |

Don't replace nodes blindly if `wb_tags` includes `unique` or `hero`. MultiMesh batches of
`builtin:tree` can use one kit mesh on the MultiMesh.

**3. NPC brain?**
world_build only places spawn markers. Your preferences, documented here so the NPC kit can follow
them, no engine edits from this tool:
- In-engine GDScript brain, no Python sidecar (the game ships Windows + web).
- Python stays for authoring, the headless sim, and diff tools (`shared-tools/agentic_npc`).
- Load definitions from `res://data/npcs/*.json`.
- Small API: `brain.tick(delta, world_ctx)` returns an intent (`go_to` marker, `talk_to` id,
  `play` gesture, `idle`).
- Tick off-screen NPCs at a low rate.
- Hard rule: NPCs never follow Jules. A planner that produces a follow-player goal should fail validation.
- Schedules hook into `day_night.gd`'s clock and use your zone and marker names.

Scan group `wb_npc_spawn` at load, read `wb_archetype` / `wb_count`, and spawn that many brains at
the marker's transform.

**4. Seams, budgets, Harbor End import?**
world_build defaults stay: 4 m seams, seams lapse 60 s after the last border op, 0.25 m minimum gap
across borders (this demo uses 0.5 m), NPC budget 8 per region / 64 total (this demo: 8 / 30).
Importing the real Harbor End map from `godot_slice/tools/town_map.py` as a starting world is a later
step (roughly a 10×9 grid at 40–50 m per region). Harbor Mini stays a test town at the origin.

**5. Style rules?**
Graphy 2 is the natural owner of `<world>/rules/*.json`. The demo already ships a small set (trees
on soft ground, nothing solid in water, lamp spacing, required tags, walkable NPC zones).

## Checked
- `wb validate` on the demo world: 0 errors, 0 warnings (art-direction rules + strict agentic_npc
  archetype checks + original/CC0 licenses).
- Headless load in a **scratch** Godot 4.7.2 project (`/tmp/wb_godot_check`, not godot_slice), only
  after `pgrep -a godot` showed Godot idle. All six chunk scenes load: 405 nodes, 11 glb instances,
  11 NPC markers, 10 paths, 1 MultiMesh (4 College Hill trees; first instance buffer origin is
  (90, 2.5, 16) m as placed). The plaza amp sits at (48, 0, 24) rotated 20°. `visibility_range` is
  set on the visual instances. No script errors. No benches or official exports.

## Licences
Everything here is our own: the props are Graphy 2's original models (see `art-work/props/README.md`,
`art-work/LICENSES.md`), and the placeholders, chunk scripts and loader are generated code. Nothing
new to record.
