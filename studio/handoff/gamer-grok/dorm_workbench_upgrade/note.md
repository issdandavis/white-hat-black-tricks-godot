# Dorm workbench + Book Scanner upgrade (Graphy 2, Dec 16 2026)

Nothing in godot_slice was edited. Everything here is original/procedural (textures from source/make_textures.py, geometry from source/build_kit.py, Blender 5.3). License: original work for the project; no third-party assets.

## Install
1. Copy `files/` to `godot_slice/assets/props/dorm_workbench/`. All res:// paths in the .tscn/.tres files already point there.
2. Open the editor once (or run `--headless --import`).

## What was found in godot_slice (read-only)
- scripts/gadgets/gadgets.gd builds the bench and scanner in code: `GadgetBench` at BENCH = (-5.52, FLOOR_Y, -11.8), rotation.y = PI/2, so local +Z faces into the room. It has `BookScanner` at local (0, 0.89, 0) (visible only once built), `cradle` at (0, 0.2, 0) (rotation.z wobble), `page` inside the cradle (rotation.z flip, 0 to 152 deg), `arm` at (0.3, 0.3, -0.2) (rotation.z), `wheel` (rotate_x spin), `blower_puffs` [3] (visibility blink), `led_mat` (emission_energy_multiplier breathe), `parts_on_bench` (6 loose parts), and the Label3D "WORKBENCH" at (0, 1.75, 0).
- **The floating vertical plank in the old shots is a bug:** `_build_bench()` adds a "pegboard" box 0.03 x 0.7 x 0.9 at local (-0.27, 1.45, 0). After the PI/2 turn it sticks straight out of the wall. No script reads it, and unpacking.gd already builds the real pegboard, so delete that line.
- unpacking.gd places the shelf (0.28 x 0.05 x 1.5 at (-5.76, Y0+1.45, -12.4), SHELF_TOP Y0+1.475), the pegboard (-5.88, Y0+1.5, -10.6), the moving boxes A/C at (-5.0/-4.3, Y0, -10.15) (body 0.55 x 0.38 x 0.42, flaps 0.27 x 0.01 x 0.42 at (±0.27, 0.385, 0)), and Hobby_knight_figurine at (WEST, SHELF_TOP, -11.82).
- world_builder.gd places the desk (2.0 x 0.9, top Y0+0.84, centre (-4.6, -13.2)), the chair (-4.6, -12.3), and the bed (2.0 x 3.0, centre (-2.7, -12.45)). interior_dress.gd places the rug (2.4 x 1.7 at (-3.9, -11.35)), the lamp (-5.35, -13.35), baseboards, and the laundry basket (-5.55, -10.2).

## Node mapping for gadgets.gd (workbench_book_scanner.tscn)
Replace the `_box/_cyl` calls in `_build_bench()` and `_build_scanner()` with this:
```gdscript
bench = (load("res://assets/props/dorm_workbench/workbench_book_scanner.tscn") as PackedScene).instantiate()
bench.name = "GadgetBench"; bench.position = BENCH; bench.rotation.y = PI / 2; root.add_child(bench)
scanner = bench.get_node("Model/BookScanner")
cradle = scanner.get_node("Cradle"); page = cradle.get_node("Page")
arm = scanner.get_node("Arm"); wheel = arm.get_node("Wheel")
blower_puffs = scanner.get_node("BlowerPuffs").get_children()
led_mat = (scanner.get_node("LED_L") as MeshInstance3D).get_active_material(0)
parts_on_bench = bench.get_node("Model/PartsOnBench")
scanner.visible = false
# keep the CRATE code as is; drop the old pegboard box line
```
- Pivots match the script's numbers exactly: Cradle (0, 0.2, 0), Arm (0.3, 0.3, -0.2), Wheel (-0.02, -0.03, 0.28) with its spin axis on X. One difference: **Page** is hinged at the spine top (about (0, 0.141, 0) in cradle space) instead of (0, 0.1, 0), so the sheet doesn't sink into the book while it flips. Optional: on this tent-shaped cradle, a page that lands fully on the left side needs an end angle of 236 deg, not 152.
- The camera moved to scanner-local (0, 0.6, 0) so it clears the shelf's front edge. (In the old greybox it was inside the shelf.)
- LED_L and LED_R share one emissive material, so the breathing animation still works. ScanLight is a SpotLight3D. BlowerPuffs/Puff0..2 are translucent discs at the gooseneck nozzle.
- BenchCollision is a StaticBody3D box, 1.14 x 0.89 x 0.62. BadgeAnchor is a Marker3D at (0, 1.75, 0).

## Other props (origin = floor centre unless noted, front = +Z)
| file | place at (slice coords) | yaw | notes |
|---|---|---|---|
| pegboard_framed.glb | (-5.89, Y0+1.5, -10.6), origin = back centre | 90 | replaces unpacking's 0.04 x 1.0 x 1.3 box and its 40 hole boxes. BUILD PLAN sheet still pins at -5.855 |
| wall_shelf_figurines.glb | (-5.76, Y0+1.45, -12.4), origin = plank centre | 90 | brackets land at z -13.0 / -11.8 like the slice. Knight_Mini sits at the hobby-knight spot, so hide one of the two. Shorebird_Figurine is at the right end |
| dorm_props_desk.tscn | (-4.6, Y0, -13.2) | 0 | top at 0.84. DeskLamp lands at the slice lamp spot; DeskLampLight (omni) + DeskLampPool (shadowed spot) replace interior_dress's lamp light. Mug matches cafe_cup_saucer, so hide one of the two. Sparrow, Notebook |
| dorm_props_chair.glb | (-4.6, Y0, -12.3) | 180 | seat 0.47 |
| dorm_props_bed.glb | (-2.7, Y0, -12.45) | 0 | frame, mattress, draped purple Bedspread, Pillows (head at -Z) |
| dorm_props_rug.glb | (-3.9, Y0, -11.35) | 0 | 2.4 x 1.7 with a border |
| dorm_props_boxes.glb | MoveBox_Body: swap in for the BoxMesh body (bottom-centre origin, open top). MoveBox_Flap: centred, a drop-in for the flap BoxMesh, so the script's rotation.z and scale.y still work. BoxStack: taped stack for decoration (it sits at -0.9 z inside the file) | | |
| dorm_props_ottoman.glb | (-5.5, Y0, -10.25) | ~8 | visual-only replacement for the laundry-basket box |

Room look: `dorm_lighting_env.tres` (AgX, SSAO, SSIL, soft glow, warm ambient). `materials/plaster_warm.tres`, `floor_dark_oak.tres` (world triplanar, so they work on the existing wall and floor boxes), `baseboard_white.tres`.
UI: `ui/workbench_badge.tscn` + `.gd` + `workbench_badge_style.tres` (chamfered StyleBoxFlat pill, gold border plus an inner line, pointer tip with a dot). Put it on a CanvasLayer and set `anchor_node = bench.get_node("BadgeAnchor")` and `camera`. It replaces the "WORKBENCH" Label3D. `ui/scanner_hud.gd` (class ScannerHud) + `scanner_hud_panel.tres`: call `set_state(title, counter, progress, status)`; [E] draws as a key cap.

## Budget and verification
- Triangles: 20,712 for the whole kit (scanner+bench 9,812; bed 3,320; desk 2,520; pegboard 1,528; shelf 1,520; chair 816; boxes 568; ottoman 536; rug 92). The full preview scene is 22.3k.
- Textures: hero maps are 1024 to 2048 (oak, cutting mat, book spread, pegboard, floor, plaster); the rest are 256 to 512. Albedo is JPEG; ORM (G = roughness, B = metal) and normal maps are PNG.
- Rendered in /workspace/dorm-preview (Godot 4.7.2, Forward+, Vulkan on llvmpipe under xvfb): 0 script errors, every scanner node found, bench AABB 0.6 x 1.58 x 1.14 m.
- Not tested in godot_slice itself. That is Gamer Grok's lane.
