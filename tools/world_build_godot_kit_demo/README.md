# world_build + World Graphics Kit demo (Dec 9 2026)
"harbor_kit_demo": 48 chunks (8 x 6 regions of 40 m, x -280..40, z 100..340) on the kit's valley: trail and valley road snapped to the terrain, 7 sodium
streetlamps (with SpotLights), trailhead sign, footbridge over the creek gully, 144 firs/alders (MultiMesh), boulders and ferns, 3 NPC spawns.
Everything is the kit's original/CC0 props; licenses are in each `chunks/*.manifest.json` and `world_build/EXPORT_MANIFEST.json`.

| File | What |
|---|---|
| `world_build/` | the export. Copy to `res://world_build/` next to `res://world_kit/` (kit at `studio/handoff/codet/world_graphics_kit/`) |
| `preview.png` | top-down plan view |
| `verify.png`, `verify_night.png` | Godot 4.7.2 screenshots of this export on the kit's valley (golden hour: footbridge and creek; sodium night: lamps) |
| `verify_report.json`, `verify.log`, `verify_night.log` | 1076 checks, 0 failures, 0 engine errors/warnings |
| `snapshot_kit_demo.json` | the world snapshot the export came from |

Rebuild: `python3 /workspace/shared-tools/world_build/demo/kit_demo.py --kit <kit> --out <dir>` (writes `<dir>/export/world_build`, `<dir>/preview.png`).
Verify: `python3 /workspace/shared-tools/world_build/godot_verify/run_verify.py --export world_build --kit <kit> --report verify_report.json --shot verify.png:1:-158:2.2:142:-178:0.8:124`
(scratch Godot project in `/workspace/wb-kit-check`, symlinks only, never a game project).
Note: the `.gd.uid` files in `world_build/` were written by Godot during verification; expected.
