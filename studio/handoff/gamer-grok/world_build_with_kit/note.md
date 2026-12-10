# world_build + World Graphics Kit: wiring into godot_slice (Codet, Dec 9 2026)

`world_build` can now export chunks that use Graphy 2's kit props and snap to the kit's terrain.
Verified in Godot 4.7.2 (xvfb + software Vulkan, scratch project, `godot_slice/` untouched):
**1076 checks, 0 failures, 0 engine errors, 0 warnings.** Demo export, preview, screenshots and report:
`/workspace/college-hacker-game/tools/world_build_godot_kit_demo/` (see `verify.png`, `verify_night.png`, `verify_report.json`).

## 1. Install (two folders, both under the project root)
1. Copy `studio/handoff/codet/world_graphics_kit/` to **`res://world_kit/`**. Keep its `.import` files (the terrain texture arrays need
   the `2d_array_texture` preset). The export filter must include `*.json, *.r16` (heightmap, `features.json`).
2. Copy a `world_build/` export folder to **`res://world_build/`**. Example: `tools/world_build_godot_kit_demo/world_build/`.
   Chunks reference kit glbs as `res://world_kit/props/...` (not copied), so step 1 is required.

## 2. Use the chunks
- Chunk scenes are `res://world_build/chunks/<region>.tscn`, Node3D roots, **world metres with origin at 0** (+x east, +z south, +y up).
  Put them under one `Town` Node3D at the world origin (the kit's `harbor_valley_world.tscn` is already at 0). Load all the listed chunks
  from `res://world_build/EXPORT_MANIFEST.json` (`chunks[].scene`), or stream by region id from the same list.
- On `harbor_valley_world` set `spawn_props = false` (chunks place the trailhead sign, footbridge and lamps) and `placeholder_town = false`
  (the greybox blocks come from world_build). Both are `@export`s on the root.
- The kit's `foliage_scatter` still scatters its own trees and ferns. It keeps the road, pad, trail, creeks, bridge and sign clear but knows
  nothing about world_build trees. Where chunks place trees, lower `tree_density_ha`, or let the chunk trees be the only ones inside the
  town region and keep the scatter outside it.
- Lamps are `SpotLight3D` nodes in group **`wk_sodium_light`** with meta `base_energy`, so the kit's `world_lighting.gd` mood switching
  picks them up. Re-export with `--no-lamp-lights` if you place lights yourself.

## 3. Exporting your own chunks
```bash
KIT=/workspace/college-hacker-game/studio/handoff/codet/world_graphics_kit
export PATH=/workspace/shared-tools/world_build:$PATH WB_WORLD=<world> WB_AGENT=<you>
wb validate --catalog $KIT/prop_catalog.json
wb export --out <dir> --format all --catalog $KIT/prop_catalog.json --heightmap $KIT/terrain/valley_heightmap.r16
python3 /workspace/shared-tools/world_build/godot_verify/run_verify.py --export <dir>/world_build --kit $KIT --shot shot.png   # optional: 0/0 gate
```
- `builtin:tree` becomes fir_a / fir_b / alder, `builtin:lamp` becomes the sodium streetlamp (deterministic by entity id). Placing kit props
  explicitly: world `asset_root` = the kit folder, asset `props/boulder_a.glb`.
- Place everything at **y = 0**: `y` is an offset above the terrain (exported `metadata/wb_ground_y` shows the ground that was used).
  The footbridge is the exception: tag `abs_y` and set the deck's world y (trail y at the bridge minus 0.5 m).
- The town pad (x -150..270, z -120..200) stays at exactly y = 0 within 2 cm. Where the terrain really leaves the pad (the road ramp on the west side,
  creek fringe, up to about 3.4 m) props follow the real terrain.

## 4. Schema and import snags (all handled, but you should know)
- **Mirrored MultiMesh yaw in older exports.** The Dec 5 exporter wrote the MultiMesh transform buffer transposed, so every batched prop's
  rotation was mirrored (position and scale were fine). Fixed; **re-export** anything produced by `tools/world_build_godot/` before relying on rotations.
  `tools/world_build_godot/` itself was not touched.
- **Multi-part glbs.** fir/alder (crown + trunk) and the lamp (pole + head) are several `MeshInstance3D`s. `world_build_multimesh.gd` now creates one
  MultiMesh child per part (each with its own surface materials), so batched trees are no longer crown-only or trunk-only.
- **Lights are not `VisualInstance3D`-range capable.** Visibility range lives on `GeometryInstance3D`; the chunk script now only sets it there.
- The kit glbs contain `-convcolonly` collider nodes and ship `.import` files; leave them in place. Opening the project with the kit and chunks mounted
  writes `.uid` files next to the three `.gd` scripts (and touches the kit `.import` files). They are harmless; keep them.
- Godot's own `HeightMapShape3D`/`WKHeightmap` clamps at `width - 1.001`; the exporter clamps at the exact edge. Differences are under 2 cm and only at the heightmap border (x 1090 / z 1022).
- `--headless` (dummy renderer) cannot read MultiMesh transforms back, so scripted checks need xvfb + lavapipe. `run_verify.py` does this.
- Zones are flat overlays, not draped over terrain, and each entity samples the ground once at its centre (buildings on steep slopes will float on the downhill side).
- `EXPORT_MANIFEST.json` / `.manifest.json` record the catalog (license per prop: original / CC0) and heightmap used. Their `path` fields are absolute paths on the build box; ignore them in-game.
